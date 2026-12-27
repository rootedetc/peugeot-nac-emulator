#!/bin/sh
# jukebox-export.sh --- guest half of tools/native_jukebox_verify.py.
#
# Opt-in observer + exporter for the DB the shipped Native Media indexer writes
# at /var/lib/mms/jukebox.db. The stock rootfs has no sqlite3 CLI (see
# notes/STATUS-2026-12-20.md line 40), so the guest cannot count rows; what it
# can do is (a) prove the on-disk bytes have gone quiet and (b) copy the
# bytes out over the console. Those are exactly the two contracts the host tool
# parses:
#
#   NAC_MMS_INDEX_QUIESCENT path=<db> reason=writer_exited|stable|timeout \
#       pid=<writer pid or none> [observed_sha256=<64 hex>] [observed_bytes=<n>]
#   NAC_JUKEBOX_DB_BEGIN path=<db> bytes=<n> sha256=<64 hex>
#   <base64 of the raw DB, wrapped; the parser joins the lines back>
#   NAC_JUKEBOX_DB_END path=<db> bytes=<n> sha256=<64 hex>
#
# Only the marker lines are evidence; the base64 body is the transport. The DB
# is only ever read: the frame is built from a RAM copy ($scratch, removed on
# exit) so the bytes hashed and the bytes printed are one consistent snapshot.
# Nothing here writes the DB, the indexer, a stock file, a unit or the persist
# medium.
#
# Opt-in, gated twice:
#   * host side: tools/stock_full_boot.py packs this script only for
#     NAC_NATIVE_JUKEBOX_EXPORT=1, under /run/nac-full/jukebox-export.sh, with
#     the marker /run/nac-full/with-jukebox-export and a unit whose
#     ConditionPathExists= is that same marker;
#   * guest side: this script re-checks the same opt-in (env or marker) before
#     it reads anything, so a manual run on the default image is inert and the
#     stock lane's unit/console set is unchanged.
#
# Quiescence matches nac-jukebox-observe.sh: the on-disk digest/size stay
# stable and no SQLite -journal/-wal sidecar exists. Stock mms keeps the DB
# open after indexing and the resident jukebox-player/media-player process
# does not by itself mean a write is in flight, so a live holder is reported
# (writer_alive / resident_pid) and does not block the export. A sidecar or a
# changing digest still refuses the frame: that is the half-write guard.
#
# Portable on purpose (host dash + guest busybox ash + macOS): POSIX sh,
# `sha256sum`, `wc`, `cp`, stdin `base64` (busybox/GNU/BSD; `openssl base64`
# as the fallback), no sqlite3, no python, no `date`. BSD `base64 FILE` is
# rejected, so the encoder is always fed on stdin.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

db=${NAC_JUKEBOX_DB_PATH:-/var/lib/mms/jukebox.db}
# /tmp is the RAM tmpfs in every lane; the persist medium is never touched.
scratch=/tmp/nac-jukebox-export.$$
# Test-only seam, same shape as NAC_NATIVE_ASOUND_ROOT in nac-native-audio.sh:
# the guest default is the real /proc, a fixture tree is used by the offline
# test so a host with thousands of fds does not turn one scan into seconds.
proc=${NAC_JUKEBOX_PROC_ROOT:-/proc}
# Normalize a trailing slash: the pid split below is a prefix removal against
# "$proc"/, and with '//' it would yield an empty pid and silently hide a live
# writer (the half-write guard would then export a held DB).
proc=${proc%/}
max_bytes=${NAC_JUKEBOX_EXPORT_MAX_BYTES:-67108864}

# Wait budget and sample spacing. Tests shorten the budget to keep the
# missing-DB / sidecar paths fast; settle is clamped to >= 1s so the
# stability loop always advances (a 0 would spin without progress).
wait_budget=${NAC_JUKEBOX_EXPORT_WAIT:-120}
settle=${NAC_JUKEBOX_EXPORT_SETTLE:-1}
required=${NAC_JUKEBOX_EXPORT_STABLE:-2}
case $wait_budget in ''|*[!0-9]*) wait_budget=120 ;; esac
case $settle in ''|*[!0-9]*) settle=1 ;; esac
case $required in ''|*[!0-9]*) required=2 ;; esac
# A non-numeric limit would make the oversize guard a no-op, so it falls back to
# the default instead of silently exporting an unbounded body.
case $max_bytes in ''|*[!0-9]*) max_bytes=67108864 ;; esac
[ "$settle" -ge 1 ] || settle=1
[ "$required" -ge 2 ] || required=2

# Two spellings of the same opt-in, so a test can arm it per invocation and the
# packed image can arm it with a marker file instead of an Environment= line.
enabled=${NAC_NATIVE_JUKEBOX_EXPORT:-0}
if [ -e /run/nac-full/with-jukebox-export ]; then
    enabled=1
fi
if [ "$enabled" != 1 ]; then
    echo "NAC_JUKEBOX_EXPORT state=disabled reason=no-opt-in env=NAC_NATIVE_JUKEBOX_EXPORT marker=/run/nac-full/with-jukebox-export"
    exit 0
fi

cleanup() {
    rm -f "$scratch" 2>/dev/null
}
trap cleanup EXIT INT TERM HUP

# ---- helpers --------------------------------------------------------------
digest() {
    sha256sum "$1" 2>/dev/null | cut -d' ' -f1
}

byte_count() {
    wc -c < "$1" 2>/dev/null | tr -d ' '
}

# quiescent <reason> <pid> [observed_sha] [observed_bytes] [writer_alive] [resident]
# A '-' / empty optional field is omitted; the parser treats an absent field as
# unproven evidence rather than a mismatch.
quiescent() {
    _line="NAC_MMS_INDEX_QUIESCENT path=$db reason=$1 pid=$2"
    if [ "${3:--}" != - ] && [ "${3:-}" != "" ]; then
        _line="$_line observed_sha256=$3"
    fi
    if [ "${4:-}" != "" ]; then
        _line="$_line observed_bytes=$4"
    fi
    if [ "${5:-}" != "" ]; then
        _line="$_line writer_alive=$5"
    fi
    if [ "${6:-}" != "" ]; then
        _line="$_line resident_pid=$6"
    fi
    echo "$_line"
}

fd_holder_pid() {
    for fd in "$proc"/[0-9]*/fd/*; do
        [ -e "$fd" ] || [ -L "$fd" ] || continue
        target=$(readlink "$fd" 2>/dev/null) || continue
        case "$target" in
            "$db"|"$db-journal"|"$db-wal"|"$db-shm")
                pid=${fd#"$proc"/}
                echo "${pid%%/*}"
                return 0 ;;
        esac
    done
    return 0
}

fd_is_writable() {
    pid=$1
    fdno=${2##*/}
    flags=$(awk '/^flags:/ {print $2}' "$proc/$pid/fdinfo/$fdno" 2>/dev/null)
    if [ -z "$flags" ]; then
        # No fdinfo (for example a fixture proc tree): be conservative.
        return 0
    fi
    last=${flags#${flags%?}}
    [ -n "$last" ] || last=$flags
    case "$last" in
        1|2|3|5|6|7) return 0 ;;
        *) return 1 ;;
    esac
}

# First writable holder of $db, or nothing. Read-only scan of $proc.
writer_pid() {
    for fd in "$proc"/[0-9]*/fd/*; do
        [ -e "$fd" ] || [ -L "$fd" ] || continue
        target=$(readlink "$fd" 2>/dev/null) || continue
        case "$target" in
            "$db"|"$db-journal"|"$db-wal"|"$db-shm")
                pid=${fd#"$proc"/}
                pid=${pid%%/*}
                if fd_is_writable "$pid" "$fd"; then
                    echo "$pid"
                    return 0
                fi ;;
        esac
    done
    return 0
}

resident_pid() {
    for task in "$proc"/[0-9]*/comm; do
        [ -r "$task" ] || continue
        comm=$(cat "$task" 2>/dev/null) || continue
        case "$comm" in
            media-player*|jukebox-player*)
                pid=${task#"$proc"/}
                echo "${pid%%/*}"
                return 0 ;;
        esac
    done
    return 0
}

sidecar_present() {
    [ -e "$db-journal" ] || [ -e "$db-wal" ]
}

# The base64 encoder is resolved before the header is printed: emitting BEGIN
# and then failing over to a second full body would corrupt the frame.
# Probe stdin, not a FILE argument: macOS/BSD base64 rejects `base64 FILE`.
encoder=
if base64 </dev/null >/dev/null 2>&1; then
    encoder=base64
elif openssl base64 </dev/null >/dev/null 2>&1; then
    encoder=openssl
fi

echo "NAC_JUKEBOX_EXPORT state=begin path=$db wait=${wait_budget}s settle=${settle}s max_bytes=$max_bytes encoder=${encoder:-none}"

if [ -z "$encoder" ]; then
    echo "NAC_JUKEBOX_EXPORT state=no-base64 path=$db reason=no_encoder"
    exit 1
fi

# ---- 1. wait for the DB, then for a stable digest with no sidecar ---------
elapsed=0
while [ ! -s "$db" ]; do
    if [ "$elapsed" -ge "$wait_budget" ]; then
        quiescent timeout none
        echo "NAC_JUKEBOX_EXPORT state=no-db path=$db waited=${elapsed}s reason=db_missing"
        exit 1
    fi
    sleep 1
    elapsed=$((elapsed + 1))
done

stable=0
last=
sum=
bytes=
quiesced=0
while [ "$elapsed" -le "$wait_budget" ]; do
    if sidecar_present; then
        stable=0
        last=
        echo "NAC_MMS_INDEX_OBSERVE t=${elapsed}s state=sidecar"
        sleep "$settle"
        elapsed=$((elapsed + settle))
        continue
    fi
    sha=$(digest "$db") || sha=
    cur_bytes=$(byte_count "$db") || cur_bytes=
    if [ "${sha:-}" = "" ]; then
        stable=0
        last=
        echo "NAC_MMS_INDEX_OBSERVE t=${elapsed}s state=unreadable"
        sleep "$settle"
        elapsed=$((elapsed + settle))
        continue
    fi
    if [ -n "${last:-}" ] && [ "$last" = "$sha" ]; then
        stable=$((stable + 1))
    else
        stable=1
        last=$sha
    fi
    sum=$sha
    bytes=$cur_bytes
    echo "NAC_MMS_INDEX_OBSERVE t=${elapsed}s state=sample bytes=${bytes:-0} sha256=${sum:-none} stable=${stable}"
    if [ -n "$sum" ] && [ "$stable" -ge "$required" ]; then
        check_sum=$(digest "$db")
        if [ "$check_sum" = "$sum" ] && ! sidecar_present; then
            quiesced=1
            break
        fi
        stable=0
        last=$check_sum
    fi
    sleep "$settle"
    elapsed=$((elapsed + settle))
done

writer=$(writer_pid)
holder=$(fd_holder_pid)
resident=$(resident_pid)
writer_alive=0
[ -n "$writer" ] && writer_alive=1

if [ "$quiesced" != 1 ]; then
    if sidecar_present; then
        quiescent timeout "${writer:-none}" "${sum:--}" "${bytes:-}" "$writer_alive" "${resident:-none}"
        echo "NAC_JUKEBOX_EXPORT state=sidecar path=$db waited=${elapsed}s"
    else
        quiescent timeout "${writer:-none}" "${sum:--}" "${bytes:-}" "$writer_alive" "${resident:-none}"
        echo "NAC_JUKEBOX_EXPORT state=timeout path=$db waited=${elapsed}s"
    fi
    exit 1
fi

reason=stable
if [ -z "$writer" ] && [ -z "$holder" ] && [ -z "$resident" ]; then
    reason=writer_exited
fi
quiescent "$reason" "${writer:-none}" "$sum" "$bytes" "$writer_alive" "${resident:-none}"

# ---- 2. read-only RAM copy, so the frame bytes are one consistent snapshot -
if ! cp "$db" "$scratch" 2>/dev/null; then
    echo "NAC_JUKEBOX_EXPORT state=no-copy path=$scratch source=$db"
    exit 1
fi
copy_bytes=$(byte_count "$scratch")
copy_sum=$(digest "$scratch")
if [ "${copy_bytes:-}" = "" ] || [ "${copy_sum:-}" = "" ]; then
    echo "NAC_JUKEBOX_EXPORT state=unreadable path=$scratch"
    exit 1
fi
if [ "$copy_sum" != "$sum" ] || [ "$copy_bytes" != "$bytes" ]; then
    echo "NAC_JUKEBOX_EXPORT state=race path=$db bytes=$copy_bytes sha256=${copy_sum:-none}"
    exit 1
fi
if [ "$copy_bytes" -gt "$max_bytes" ]; then
    echo "NAC_JUKEBOX_EXPORT state=oversize path=$db bytes=$copy_bytes limit=$max_bytes"
    exit 1
fi

# ---- 3. the transport frame (the parser joins the wrapped body lines) ------
echo "NAC_JUKEBOX_DB_BEGIN path=$db bytes=$copy_bytes sha256=$copy_sum"
if [ "$encoder" = base64 ]; then
    base64 < "$scratch" 2>/dev/null
else
    openssl base64 < "$scratch" 2>/dev/null
fi
echo "NAC_JUKEBOX_DB_END path=$db bytes=$copy_bytes sha256=$copy_sum"
echo "NAC_JUKEBOX_EXPORT state=exported path=$db bytes=$copy_bytes sha256=$copy_sum"
exit 0
