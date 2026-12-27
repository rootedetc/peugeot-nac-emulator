#!/bin/sh
# nac-jukebox-observe.sh --- read-only quiescence and row-count observer for
# the shipped MMS jukebox database (/var/lib/mms/jukebox.db).
#
# Contract (one marker line each):
#   NAC_MMS_INDEX_QUIESCENT path=<db> reason=<writer_exited|stable|timeout> \
#       pid=<writer pid|none> observed_bytes=<n> observed_sha256=<hex> \
#       stable_samples=<n> writer_alive=<0|1> holder_pid=<pid|none> \
#       resident_pid=<pid|none>
#   NAC_MMS_INDEX_ROWS rows=<n> total=<n> class=0x100 source=db path=<db> \
#       bytes=<n> sha256=<hex>
#   NAC_MMS_INDEX_TRACK track=<id> class=0x<hex> filename=<name>
#   NAC_JUKEBOX_DB_BEGIN/END (opt-in: NAC_JUKEBOX_OBSERVE_EXPORT=1)
#
# It never writes the DB: hashes are read with sha256sum; the frame is encoded
# from a RAM copy under /tmp (removed on exit); row counting goes through
# /run/nac-full/nac-jukebox-count (rootfs libsqlite3 via dlopen, read-only).
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

db=${NAC_JUKEBOX_DB_PATH:-/var/lib/mms/jukebox.db}
proc=${NAC_JUKEBOX_PROC_ROOT:-/proc}
count_bin=${NAC_JUKEBOX_COUNT_BIN:-/run/nac-full/nac-jukebox-count}
sqlite_lib=${NAC_SQLITE3_LIB:-/usr/lib/libsqlite3.so.0}
wait_budget=${NAC_JUKEBOX_EXPORT_WAIT:-180}
settle=${NAC_JUKEBOX_EXPORT_SETTLE:-2}
required=${NAC_JUKEBOX_EXPORT_STABLE:-3}
export_db=${NAC_JUKEBOX_OBSERVE_EXPORT:-0}
max_bytes=${NAC_JUKEBOX_EXPORT_MAX_BYTES:-67108864}

case $wait_budget in ''|*[!0-9]*) wait_budget=180 ;; esac
case $settle in ''|*[!0-9]*) settle=2 ;; esac
case $required in ''|*[!0-9]*) required=3 ;; esac
case $max_bytes in ''|*[!0-9]*) max_bytes=67108864 ;; esac
[ "$settle" -ge 1 ] || settle=1
[ "$required" -ge 2 ] || required=2

scratch=/tmp/nac-jukebox-export.$$
cleanup() {
    rm -f "$scratch" 2>/dev/null
}
trap cleanup EXIT INT TERM HUP

digest() {
    sha256sum "$1" 2>/dev/null | awk '{print $1}'
}

byte_count() {
    wc -c < "$1" 2>/dev/null | tr -d ' '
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

elapsed=0
while [ ! -s "$db" ]; do
    if [ "$elapsed" -ge "$wait_budget" ]; then
        echo "NAC_MMS_INDEX_QUIESCENT path=$db reason=timeout pid=none observed_bytes=0 observed_sha256=none stable_samples=0 writer_alive=0 resident_pid=$(resident_pid)"
        echo "NAC_JUKEBOX_OBSERVE state=no-db path=$db waited=${elapsed}s"
        exit 1
    fi
    sleep 1
    elapsed=$((elapsed + 1))
done
echo "NAC_JUKEBOX_OBSERVE state=db-present path=$db bytes=$(byte_count "$db") waited=${elapsed}s"

# Quiescence means the on-disk bytes are stable and no SQLite rollback/WAL
# sidecar exists. A resident media-player process does not by itself block
# quiescence: only actual file change or a journal means the writer is active.
# writer_alive=1 reports a writable open fd (stock mms keeps the DB open); the
# quiescent verdict is the stable digest/size across stable_samples samples.
stable=0
last=
sum=
bytes=
quiescent=0
while [ "$elapsed" -le "$wait_budget" ]; do
    if [ -e "$db-journal" ] || [ -e "$db-wal" ]; then
        stable=0
        last=
        echo "NAC_MMS_INDEX_OBSERVE t=${elapsed}s state=sidecar"
    else
        cur_sum=$(digest "$db")
        cur_bytes=$(byte_count "$db")
        if [ -n "$cur_sum" ] && [ "$cur_sum" = "$last" ]; then
            stable=$((stable + 1))
        else
            stable=0
            last=$cur_sum
        fi
        sum=$cur_sum
        bytes=$cur_bytes
        echo "NAC_MMS_INDEX_OBSERVE t=${elapsed}s state=sample bytes=${bytes:-0} sha256=${sum:-none} stable=${stable}"
        if [ -n "$sum" ] && [ "$stable" -ge "$required" ]; then
            check_sum=$(digest "$db")
            if [ "$check_sum" = "$sum" ] && [ ! -e "$db-journal" ] && [ ! -e "$db-wal" ]; then
                quiescent=1
                break
            fi
            stable=0
            last=$check_sum
        fi
    fi
    sleep "$settle"
    elapsed=$((elapsed + settle))
done

if [ "$quiescent" != 1 ]; then
    writer=$(writer_pid)
    holder=$(fd_holder_pid)
    echo "NAC_MMS_INDEX_QUIESCENT path=$db reason=timeout pid=${writer:-none} observed_bytes=${bytes:-0} observed_sha256=${sum:-none} stable_samples=$stable writer_alive=$([ -n "$writer" ] && echo 1 || echo 0) holder_pid=${holder:-none} resident_pid=$(resident_pid)"
    echo "NAC_JUKEBOX_OBSERVE state=not-quiescent path=$db waited=${elapsed}s"
    exit 1
fi

writer=$(writer_pid)
holder=$(fd_holder_pid)
resident=$(resident_pid)
writer_alive=0
[ -n "$writer" ] && writer_alive=1
reason=stable
if [ -z "$writer" ] && [ -z "$holder" ] && [ -z "$resident" ]; then
    reason=writer_exited
fi
echo "NAC_MMS_INDEX_QUIESCENT path=$db reason=$reason pid=${writer:-none} observed_bytes=$bytes observed_sha256=$sum stable_samples=$stable writer_alive=$writer_alive holder_pid=${holder:-none} resident_pid=${resident:-none}"

if [ -x "$count_bin" ]; then
    count_out=$(NAC_SQLITE3_LIB="$sqlite_lib" "$count_bin" --lib "$sqlite_lib" "$db" 2>/tmp/nac-jukebox-count.err)
    count_rc=$?
    if [ "$count_rc" = 0 ]; then
        echo "NAC_MMS_INDEX_ROWS $(printf '%s\n' "$count_out" | sed -n '1p') bytes=$bytes sha256=$sum"
        printf '%s\n' "$count_out" | sed -n '2,12{/^./s/^/NAC_MMS_INDEX_TRACK /p;}'
    else
        echo "NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=db path=$db bytes=$bytes sha256=$sum reason=count-failed"
        sed -n '1,5p' /tmp/nac-jukebox-count.err 2>/dev/null | sed 's/^/NAC_JUKEBOX_COUNT_ERR /'
    fi
else
    echo "NAC_MMS_INDEX_ROWS rows=no-data class=0x100 source=db path=$db bytes=$bytes sha256=$sum reason=no-helper"
fi

if [ "$export_db" = 1 ]; then
    encoder=
    if base64 </dev/null >/dev/null 2>&1; then
        encoder=base64
    elif openssl base64 </dev/null >/dev/null 2>&1; then
        encoder=openssl
    fi
    if [ -z "$encoder" ]; then
        echo "NAC_JUKEBOX_EXPORT state=no-base64 path=$db reason=no_encoder"
    elif [ "$bytes" -gt "$max_bytes" ]; then
        echo "NAC_JUKEBOX_EXPORT state=oversize path=$db bytes=$bytes limit=$max_bytes"
    elif cp "$db" "$scratch" 2>/dev/null; then
        copy_sum=$(digest "$scratch")
        copy_bytes=$(byte_count "$scratch")
        if [ "$copy_sum" = "$sum" ] && [ "$copy_bytes" = "$bytes" ]; then
            echo "NAC_JUKEBOX_DB_BEGIN path=$db bytes=$bytes sha256=$sum"
            # Feed stdin: GNU/busybox base64 take a FILE argument, but macOS /
            # BSD base64 only accepts stdin or -i FILE. The parser joins the
            # body lines, so the encoder difference is transport-only.
            if [ "$encoder" = base64 ]; then
                base64 < "$scratch" 2>/dev/null
            else
                openssl base64 < "$scratch" 2>/dev/null
            fi
            echo "NAC_JUKEBOX_DB_END path=$db bytes=$bytes sha256=$sum"
        else
            echo "NAC_JUKEBOX_EXPORT state=race path=$db bytes=$copy_bytes sha256=${copy_sum:-none}"
        fi
    else
        echo "NAC_JUKEBOX_EXPORT state=no-copy path=$db source=$db"
    fi
fi
exit 0
