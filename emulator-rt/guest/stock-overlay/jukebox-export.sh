#!/bin/sh
# jukebox-export.sh --- guest half of tools/native_jukebox_verify.py.
#
# Opt-in observer + exporter for the DB the shipped Native Media indexer writes
# at /var/lib/mms/jukebox.db. The stock rootfs has no sqlite3 CLI (see
# notes/STATUS-2026-12-20.md line 40), so the guest cannot count rows; what it
# can do is (a) prove the writer holding the DB has gone quiet and (b) copy the
# bytes out over the console. Those are exactly the two contracts the host tool
# parses:
#
#   NAC_MMS_INDEX_QUIESCENT path=<db> reason=writer_exited|writer_alive|timeout \
#       pid=<writer pid or -> [observed_sha256=<64 hex>] [observed_bytes=<n>]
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
# Writer detection. The shipped indexer is /usr/bin/media-player (console alias
# jukebox-player), but a reaper or a writer thread may hold the DB under another
# name, so every process holding an fd whose target resolves to the DB (or its
# -journal/-wal/-shm sidecar) counts as a live writer, plus any comm containing
# "media-player". `pidof` is deliberately NOT used: it globs its argument as a
# regex and the shell busyboxes differ.
#
# Portable on purpose (host dash + guest busybox ash): POSIX sh, `sha256sum`,
# `wc`, `cp`, `base64` (busybox applet, `openssl base64` as the fallback), no
# sqlite3, no python, no `date`. Never exports while a writer is visible: an
# interrupted copy would be a half-written DB.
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
# missing-DB / held-writer paths fast; settle is clamped to >= 1s so the
# stability loop always advances (a 0 would spin without progress).
wait_budget=${NAC_JUKEBOX_EXPORT_WAIT:-120}
settle=${NAC_JUKEBOX_EXPORT_SETTLE:-1}
case $wait_budget in ''|*[!0-9]*) wait_budget=120 ;; esac
case $settle in ''|*[!0-9]*) settle=1 ;; esac
# A non-numeric limit would make the oversize guard a no-op, so it falls back to
# the default instead of silently exporting an unbounded body.
case $max_bytes in ''|*[!0-9]*) max_bytes=67108864 ;; esac
[ "$settle" -ge 1 ] || settle=1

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

# quiescent <reason> <pid> [observed_sha] [observed_bytes]
# A '-' means "not sampled"; the parser treats an absent field as unproven
# evidence rather than a mismatch, which is why a live writer still reports.
quiescent() {
    _line="NAC_MMS_INDEX_QUIESCENT path=$db reason=$1 pid=$2"
    if [ "${3:--}" != - ] && [ "${3:-}" != "" ]; then
        _line="$_line observed_sha256=$3"
    fi
    if [ "${4:-}" != "" ]; then
        _line="$_line observed_bytes=$4"
    fi
    echo "$_line"
}

# First live writer of $db: prints its pid, or nothing. Read-only scan of $proc.
writer_pid() {
    for fd in "$proc"/[0-9]*/fd/*; do
        [ -e "$fd" ] || continue
        target=$(readlink "$fd" 2>/dev/null) || continue
        case "$target" in
            "$db" | "$db"-journal | "$db"-wal | "$db"-shm)
                pid=${fd#"$proc"/}
                echo "${pid%%/*}"
                return 0 ;;
        esac
    done
    for task in "$proc"/[0-9]*/comm; do
        comm=$(cat "$task" 2>/dev/null) || continue
        case "$comm" in
            *media-player*)
                pid=${task#"$proc"/}
                echo "${pid%%/*}"
                return 0 ;;
        esac
    done
    return 0
}

# The base64 encoder is resolved before the header is printed: emitting BEGIN
# and then failing over to a second full body would corrupt the frame.
encoder=
if base64 /dev/null >/dev/null 2>&1; then
    encoder=base64
elif openssl base64 </dev/null >/dev/null 2>&1; then
    encoder=openssl
fi

echo "NAC_JUKEBOX_EXPORT state=begin path=$db wait=${wait_budget}s settle=${settle}s max_bytes=$max_bytes encoder=${encoder:-none}"

if [ -z "$encoder" ]; then
    echo "NAC_JUKEBOX_EXPORT state=no-base64 path=$db reason=no_encoder"
    exit 1
fi

# ---- 1. wait for the DB, then for the writer to go quiet ------------------
elapsed=0
while [ ! -s "$db" ]; do
    if [ "$elapsed" -ge "$wait_budget" ]; then
        quiescent timeout -
        echo "NAC_JUKEBOX_EXPORT state=no-db path=$db waited=${elapsed}s reason=db_missing"
        exit 1
    fi
    sleep 1
    elapsed=$((elapsed + 1))
done

quiesced=0
writer=-
last_sha=
while [ "$elapsed" -le "$wait_budget" ]; do
    pid=$(writer_pid)
    if [ "${pid:-}" != "" ]; then
        # A live writer: drop the stability sample and keep waiting, so the
        # marker that finally binds this export says writer_exited.
        writer=$pid
        last_sha=
        quiescent writer_alive "$pid" "$(digest "$db" || true)" "$(byte_count "$db" || true)"
        echo "NAC_MMS_INDEX_OBSERVE t=${elapsed}s writer=$pid state=alive"
        sleep 1
        elapsed=$((elapsed + 1))
        continue
    fi

    sha=$(digest "$db") || sha=
    if [ "${sha:-}" = "" ]; then
        last_sha=
        echo "NAC_MMS_INDEX_OBSERVE t=${elapsed}s state=unreadable"
        sleep 1
        elapsed=$((elapsed + 1))
        continue
    fi
    if [ "${last_sha:-}" = "$sha" ]; then
        # Two identical samples with no visible writer: quiescent. The marker
        # carries the digest and size the frame must also carry, so a writer
        # that wakes during the copy is a hard FAIL in the host tool, never a
        # pass: the observer's claim is checkable, not asserted.
        quiescent writer_exited "$writer" "$sha" "$(byte_count "$db" || true)"
        quiesced=1
        break
    fi
    last_sha=$sha
    sleep "$settle"
    elapsed=$((elapsed + settle))
done

if [ "$quiesced" != 1 ]; then
    still=$(writer_pid)
    if [ "${still:-}" != "" ]; then
        # The writer outlived the budget: the half-write guard, not a timeout.
        quiescent writer_alive "$still"
        echo "NAC_JUKEBOX_EXPORT state=writer-alive path=$db pid=$still waited=${elapsed}s"
    else
        quiescent timeout -
        echo "NAC_JUKEBOX_EXPORT state=timeout path=$db waited=${elapsed}s"
    fi
    exit 1
fi

# ---- 2. read-only RAM copy, so the frame bytes are one consistent snapshot -
if ! cp "$db" "$scratch" 2>/dev/null; then
    echo "NAC_JUKEBOX_EXPORT state=no-copy path=$scratch source=$db"
    exit 1
fi
bytes=$(byte_count "$scratch")
sum=$(digest "$scratch")
if [ "${bytes:-}" = "" ] || [ "${sum:-}" = "" ]; then
    echo "NAC_JUKEBOX_EXPORT state=unreadable path=$scratch"
    exit 1
fi
if [ "$bytes" -gt "$max_bytes" ]; then
    echo "NAC_JUKEBOX_EXPORT state=oversize path=$db bytes=$bytes limit=$max_bytes"
    exit 1
fi

# ---- 3. the transport frame (the parser joins the wrapped body lines) ------
echo "NAC_JUKEBOX_DB_BEGIN path=$db bytes=$bytes sha256=$sum"
if [ "$encoder" = base64 ]; then
    base64 "$scratch" 2>/dev/null
else
    openssl base64 < "$scratch" 2>/dev/null
fi
echo "NAC_JUKEBOX_DB_END path=$db bytes=$bytes sha256=$sum"
echo "NAC_JUKEBOX_EXPORT state=exported path=$db bytes=$bytes sha256=$sum"
exit 0
