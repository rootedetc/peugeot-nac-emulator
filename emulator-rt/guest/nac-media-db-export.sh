#!/bin/sh
# nac-media-db-export.sh - bounded guest->host transport for ONE Media DB.
#
# Why: SIX_EVIDENCE is a HOST path. The guest cannot `cp` the indexer's SQLite
# DB into it; the only guest->host evidence channel in this lane is the serial
# console (stdout). This script streams the named DB as framed base64 records
# with a per-chunk digest and a whole-file size/sha256 trailer. The host side
# (tools/media_db_transport.py) reassembles the LAST attempt, verifies every
# layer, and writes nothing unless all of them pass (fail closed).
#
# Read-only: the DB is only read (dd/sha256sum/od). No file is written, no
# process is touched, and nothing here ever mentions or writes SIX_EVIDENCE.
#
# Usage: nac-media-db-export.sh <db-path> <db-name>
#
# Env (all optional; the defaults are the run values):
#   NAC_TILE_BUSYBOX             busybox path (offline tests use a shim)
#   NAC_TILE_MEDIA_DB_CHUNK       raw bytes per record (default 384, 48..3072,
#                                multiple of 3 so a full chunk is whole base64)
#   NAC_TILE_MEDIA_DB_EXPORT_MAX  hard size cap in bytes (default 1048576)
#   NAC_TILE_MEDIA_DB_EXPORT_COPIES  records per chunk, 1|2 (default 2: a
#                                single corrupted console line is survivable)
#
# Protocol (one record per line, every value space-free):
#   SIX_MEDIA_DB_BEGIN v=1 name=<n>.db size=<n> chunk=<n> count=<n> copies=<n> sha256=<hex>
#   SIX_MEDIA_DB seq=<4d> sha=<8hex> data=<base64>
#   SIX_MEDIA_DB_END v=1 name=<n>.db size=<n> count=<n> sha256=<hex>
#   SIX_MEDIA_DB_REFUSED name=<n>.db reason=<token> [detail=...]
#   SIX_MEDIA_DB_ABORT seq=<4d> reason=<token>
#
# Exit: 0 = BEGIN..END emitted; 1 = refused/aborted (the host reports no-claim).

bb=${NAC_TILE_BUSYBOX:-/bin/busybox}

db=${1:-}
name=${2:-}
chunk=${NAC_TILE_MEDIA_DB_CHUNK:-384}
max=${NAC_TILE_MEDIA_DB_EXPORT_MAX:-1048576}
copies=${NAC_TILE_MEDIA_DB_EXPORT_COPIES:-2}

refuse() {   # reason [detail tokens]
    r=$1
    shift
    echo "SIX_MEDIA_DB_REFUSED name=${name:-none} reason=$r $*"
    exit 1
}

[ -n "$db" ] && [ -n "$name" ] || refuse usage

# The name is the SQLite device DB basename, never a path. Same alphabet the
# CAS fixture tool accepts for a device id, plus the .db suffix.
case "$name" in
    ''|*[!A-Za-z0-9_.-]*) refuse bad_name ;;
esac
case "$name" in
    *.db) ;;
    *) refuse bad_name ;;
esac
[ "${#name}" -le 67 ] || refuse bad_name

# Exactly the named DB: absolute path, no dot-dot component, basename == name.
case "$db" in
    /*) ;;
    *) refuse relative_path ;;
esac
case "$db" in
    */"$name") ;;
    *) refuse path_name_mismatch ;;
esac
case "/$db/" in
    */../*) refuse dotdot_path ;;
esac
[ -e "$db" ] || refuse missing
[ -L "$db" ] && refuse symlink
[ -f "$db" ] || refuse not_regular

case "$chunk" in ''|*[!0-9]*) refuse bad_chunk ;; esac
[ "$chunk" -ge 48 ] && [ "$chunk" -le 3072 ] || refuse bad_chunk
[ $((chunk % 3)) -eq 0 ] || refuse bad_chunk
case "$copies" in 1|2) ;; *) refuse bad_copies ;; esac
case "$max" in ''|*[!0-9]*) refuse bad_max ;; esac
# Same hard ceiling as the host reassembler: an unbounded console frame is
# never trusted, whatever the caller sets.
[ "$max" -le 8388608 ] || refuse bad_max

size=$($bb wc -c <"$db" 2>/dev/null | $bb tr -d ' \n')
case "$size" in ''|*[!0-9]*) refuse unreadable ;; esac
[ "$size" -gt 0 ] || refuse empty
[ "$size" -le "$max" ] || refuse too_large size=$size max=$max
count=$(( (size + chunk - 1) / chunk ))
[ "$count" -le 9999 ] || refuse too_many_chunks count=$count

# Only a real SQLite DB is exported. The 16-byte magic is compared in hex so
# the NUL byte survives the shell pipeline.
magic=$($bb dd if="$db" bs=16 count=1 2>/dev/null | $bb od -An -tx1 | $bb tr -d ' \n')
[ "$magic" = 53514c69746520666f726d6174203300 ] || \
    refuse not_sqlite magic=${magic:-none}

# A hot WAL/journal means the named file alone is not the whole DB. Refuse
# instead of exporting a snapshot that would silently miss rows.
for side in "$db-wal" "$db-journal"; do
    [ -e "$side" ] || [ -L "$side" ] || continue
    ssize=$($bb wc -c <"$side" 2>/dev/null | $bb tr -d ' \n')
    case "$ssize" in
        ''|*[!0-9]*) refuse hot_sidecar file=${side##*/} size=unknown ;;
    esac
    [ "$ssize" -gt 0 ] && refuse hot_sidecar file=${side##*/} size=$ssize
done

sha=$($bb sha256sum "$db" 2>/dev/null | $bb awk '{print $1}')
case "$sha" in ''|*[!0-9a-f]*) refuse hash_failed ;; esac
[ "${#sha}" -eq 64 ] || refuse hash_failed

echo "SIX_MEDIA_DB_BEGIN v=1 name=$name size=$size chunk=$chunk count=$count copies=$copies sha256=$sha"

i=0
while [ "$i" -lt "$count" ]; do
    seq=$(printf '%04d' "$i")
    data=$($bb dd if="$db" bs="$chunk" skip="$i" count=1 2>/dev/null | \
        $bb base64 | $bb tr -d '\n\r')
    [ -n "$data" ] || { echo "SIX_MEDIA_DB_ABORT seq=$seq reason=encode_failed"; exit 1; }
    csha=$(printf '%s' "$data" | $bb sha256sum | $bb cut -c1-8)
    [ -n "$csha" ] || { echo "SIX_MEDIA_DB_ABORT seq=$seq reason=digest_failed"; exit 1; }
    j=0
    while [ "$j" -lt "$copies" ]; do
        echo "SIX_MEDIA_DB seq=$seq sha=$csha data=$data"
        j=$((j + 1))
    done
    i=$((i + 1))
done

# Defense in depth: the launcher gates this hook on /proc (writer not alive,
# zombie counts as dead), but mms or anything else in the image may still
# touch the file. A changed file is not the DB that was announced, so the
# host gets no trailer instead of a mixed snapshot. What this proves is a
# stable snapshot at this moment - not that indexing finished.
sha2=$($bb sha256sum "$db" 2>/dev/null | $bb awk '{print $1}')
[ "$sha2" = "$sha" ] || { echo "SIX_MEDIA_DB_ABORT seq=$seq reason=changed_during_export"; exit 1; }

echo "SIX_MEDIA_DB_END v=1 name=$name size=$size count=$count sha256=$sha"
exit 0
