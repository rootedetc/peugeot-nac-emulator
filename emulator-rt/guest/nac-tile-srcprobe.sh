#!/bin/sh
# nac-tile-srcprobe.sh - opt-in (NAC_TILE_SRCPROBE=1) reporter for WHICH copy of
# nac-tile-apps.sh the running shell actually executed.
#
# Why: data-fleet-3 established by source reading AND by an offline call that
# start_media_provider() prints NAC_MMS_PROVIDER_ENV as its very first action,
# yet three boots produced no NAC_MMS_PROVIDER_* line at all. Two things fit
# that and only one is true:
#   A. the function never ran (a stale/older launcher body), or
#   B. it ran but its stdout never reached the console.
# data-fleet-3 proved B is possible for a *command* (`NAC_MMS_QUEUED` made it,
# the echo of the sent command did not), and says nothing about a *function*'s
# echo - so A and B are still both open. This probe separates them by hashing
# the launcher copies the shell can see.
#
# It only OBSERVES: it reads and hashes; it never writes the rootfs.
#
# usage: NAC_TILE_SRCPROBE=1 sh /tmp/nac/nac-tile-srcprobe.sh
#
# Markers (every one explicit; a hash alone claims nothing):
#   NAC_TILE_SRCPROBE_BEGIN mode=on nac_dir=<dir>
#   NAC_TILE_SRCPROBE_ABSENT path=<p>
#   NAC_TILE_SRCPROBE_FILE path=<p> size=<bytes> md5=<hex|error:...>
#   NAC_TILE_SRCPROBE_HOOKS path=<p> fn=start_media_provider defs=<n> marker=<n>
#   NAC_TILE_SRCPROBE_PATH resolved=<p> located=<0|1>
#   NAC_TILE_SRCPROBE_SHIPPED path=/nac/<t> md5=<hex>      (the payload's copy)
#   NAC_TILE_SRCPROBE_BUILDTREE path=/tmp/<t> md5=<hex>    (witness-written ref)
#   NAC_TILE_SRCPROBE_END
#
# Verdict it feeds: /tmp/nac/nac-tile-apps.sh is what the tile start executes.
# Compare its md5 with `md5sum emulator-rt/guest/nac-tile-apps.sh` on the host
# for the SAME commit the payload was built from:
#   equal   -> the running body carries the hook; silence is DELIVERY (B).
#   differ  -> the payload carries an older launcher (A); env work cannot help.
#
# PORTABILITY: the shipped busybox applet table here has md5sum, grep, wc, head
# but NOT cut/tr/od/awk (verified against the binary in the read-only rootfs),
# so this script uses only the applets that exist. `command -v` is a dash/ash
# builtin, not an applet.
NAC_DIR=${NAC_TILE_NAC_DIR:-/tmp/nac}
BB=${NAC_TILE_CALL_EXE:-/bin/busybox}
TARGET=nac-tile-apps.sh

if [ "${NAC_TILE_SRCPROBE:-0}" != "1" ]; then
    echo "NAC_TILE_SRCPROBE_BEGIN mode=off"
    echo "NAC_TILE_SRCPROBE_END"
    exit 0
fi

# md5sum writes "<hex>  <path>"; strip the filename with parameter expansion so
# no cut/awk is needed.
hash_one() {   # path -> hex | absent | error:<reason>
    p=$1
    [ -f "$p" ] || { echo absent; return; }   # dash aborts on a bare command substitution
    out=$($BB md5sum "$p" 2>/dev/null) || { echo "error:md5sum_failed"; return; }
    echo "${out%% *}"
}

echo "NAC_TILE_SRCPROBE_BEGIN mode=on nac_dir=$NAC_DIR"

for p in /tmp/nac/$TARGET "$NAC_DIR/$TARGET" /nac/$TARGET /nac-full/$TARGET; do
    if [ -f "$p" ]; then
        size=$($BB wc -c < "$p" 2>/dev/null); size=${size##* }
        echo "NAC_TILE_SRCPROBE_FILE path=$p size=$size md5=$(hash_one "$p")"
        # Does this body actually contain the hook and its first echo?
        # grep -c emits "<path>:<n>" with some builds and a bare "<n>" with
        # others; normalise to the last field rather than assume either.
        defs=$($BB grep -c 'start_media_provider()' "$p" 2>/dev/null); defs=${defs##*:}
        marker=$($BB grep -c 'NAC_MMS_PROVIDER_ENV' "$p" 2>/dev/null); marker=${marker##*:}
        defs=${defs:-?}; marker=${marker:-?}
        echo "NAC_TILE_SRCPROBE_HOOKS path=$p fn=start_media_provider defs=$defs marker=$marker"
    else
        echo "NAC_TILE_SRCPROBE_ABSENT path=$p"
    fi
done

onpath=$(command -v "$TARGET" 2>/dev/null)
if [ -n "$onpath" ]; then
    echo "NAC_TILE_SRCPROBE_PATH resolved=$onpath located=1"
else
    echo "NAC_TILE_SRCPROBE_PATH resolved= located=0"
fi

# The decisive datum: does the RUNNING launcher equal the file this payload was
# built from? /nac/<t> is the packed copy (the one /tmp/nac/<t> is staged from);
# $NAC_TILE_SRCPROBE_REF, when the witness supplies it, is the same file from the
# host build tree, shipped into /tmp by a separate, short command. Both carry a
# full md5 so nothing is compared by eye.
echo "NAC_TILE_SRCPROBE_SHIPPED path=/nac/$TARGET md5=$(hash_one "/nac/$TARGET")"
echo "NAC_TILE_SRCPROBE_STAGED path=$NAC_DIR/$TARGET md5=$(hash_one "$NAC_DIR/$TARGET")"
echo "NAC_TILE_SRCPROBE_BUILDTREE path=${NAC_TILE_SRCPROBE_REF:-/tmp/nac-tile-apps.sh} md5=$(hash_one "${NAC_TILE_SRCPROBE_REF:-/tmp/nac-tile-apps.sh}")"

echo "NAC_TILE_SRCPROBE_END"
