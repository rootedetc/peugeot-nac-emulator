#!/bin/sh
# EMU-ONLY: REAL AA FULLSCREEN RESEARCH CANDIDATE (emulator-safe harness).
#
# Bind-mounts ONE file — the byte-reproducible revision-3 candidate
# libAAutoHMILib.so (sha256 416c2547...) — over the stock
# /usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0, and writes the candidate's plan
# /home/root/cfg profile (1920x1080, 360 total vertical margin) from the staged
# bundle at /nac/aa-candidate/<rev>/cfg.candidate.
#
# NOTHING here is a vehicle procedure and nothing is claimed to work on a car:
#   no NAND/eMMC/UBIFS write, no SWL/USB installer, no bootloader/OCOTP,
#   no unionfs over /usr, no root remount, no reboot. The candidate only exists
#   in the disposable guest (initramfs payload + tmpfs + a single-file bind
#   mount) and disappears when the emulator exits.
#
# No visible Android Auto frame is expected in QEMU: there is no phone, no
# decoder and no USB session. This proves the *payload mechanics* (verification,
# bind, cfg, markers, instant revert), not the AA rendering.
#
# Markers: /run/nac-menu/aa-fullscreen-real.on | .status | .log
#          /run/nac-menu/defs/aa-fullscreen-real.env   (pins from the bundle)
ID=aa-fullscreen-real
MARK=/run/nac-menu/$ID.on
STATUS=/run/nac-menu/$ID.status
LOG=/run/nac-menu/$ID.log
DEFS=/run/nac-menu/defs/$ID.env
CFG=/home/root/cfg
CFG_BACKUP=/run/nac-menu/$ID.cfg.backup
TARGET=/usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0
HOLD=/run/nac-menu/aa-real
BOUND=$HOLD/aa-real-candidate.so
BOUND_CFG=$HOLD/cfg.candidate

# Reviewed pins (also written into /run/nac-menu/defs/$ID.env at boot from the
# staged bundle; the values here are the fail-closed fallback).
STOCK_SHA=729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585
CAND_SHA=416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f
CAND_SIZE=518940

mkdir -p /run/nac-menu "$HOLD" 2>/dev/null
log() { echo "[$ID] $*" >> "$LOG"; }
say() { echo "$*" > "$STATUS"; log "$*"; }

sha_file() {
    [ -f "$1" ] || return 1
    /bin/busybox sha256sum "$1" 2>/dev/null | /bin/busybox awk '{ print $1 }'
}
size_file() { /bin/busybox wc -c < "$1" 2>/dev/null | /bin/busybox tr -d ' '; }

[ -f "$DEFS" ] && . "$DEFS" 2>/dev/null

# Locate the staged candidate bundle: canonical /nac/aa-candidate/r3 (a symlink
# inside the payload) or its resolved revision directory. Fail closed if the
# file is missing or does not match the reviewed pin.
candidate_dir() {
    for base in /tmp/nac/aa-candidate/r3 /tmp/nac/aa-candidate /nac/aa-candidate/r3 /nac/aa-candidate; do
        [ -d "$base" ] || continue
        for dir in "$base"/*/ "$base"/; do
            [ -f "${dir}aauto_geometry_and_crop.offline.so" ] || continue
            echo "${dir%/}"
            return 0
        done
    done
    return 1
}

mounted_on() {
    # /proc/mounts: device mountpoint fstype ...; busybox awk is enough.
    # This script runs inside the HMI's chroot (/mnt/root), so /proc/mounts
    # reports the mountpoint as the *namespace* path (/mnt/root/usr/...), not
    # the chroot-relative one this function is given (/usr/...). Match an exact
    # entry OR the chroot-prefixed suffix; matching only $1 made the revert take
    # the "NOT APPLIED" branch, leave the bind mounted and still report success
    # (observed as TARGET_SHA=<candidate> MOUNT=1 after a "REVERTED" status).
    /bin/busybox awk -v p="$1" '
        $1 == p { found = 1 }
        length(p) > 0 && length($2) >= length(p) &&
            substr($2, length($2) - length(p) + 1) == p { found = 1 }
        END { exit found ? 0 : 1 }' /proc/mounts
}

preflight_apply() {
    [ "$(id -u)" = "0" ] || { say "REFUSED NOT ROOT (EMU)"; return 1; }
    if [ -e /run/nac-menu/reboot-test.on ]; then
        say "REFUSED REBOOT-TEST SELECTED (EMU)"; return 1
    fi
    [ -f "$TARGET" ] || { say "FAILED STOCK LIB MISSING (EMU)"; return 1; }
    stock_now=$(sha_file "$TARGET")
    if [ "$stock_now" != "$STOCK_SHA" ]; then
        if [ "$stock_now" = "$CAND_SHA" ] && mounted_on "$TARGET"; then
            return 0   # already bound by a previous run; idempotent
        fi
        say "REFUSED TARGET SHA MISMATCH (EMU)"
        log "target sha: $stock_now"
        return 1
    fi
    dir=$(candidate_dir) || { say "FAILED CANDIDATE NOT STAGED (EMU)"; return 1; }
    CAND=$dir/aauto_geometry_and_crop.offline.so
    [ -f "$CAND" ] || { say "FAILED CANDIDATE MISSING (EMU)"; return 1; }
    cand_now=$(sha_file "$CAND")
    if [ "$cand_now" != "$CAND_SHA" ]; then
        say "REFUSED CANDIDATE SHA MISMATCH (EMU)"
        log "candidate sha: $cand_now"
        return 1
    fi
    cand_size=$(size_file "$CAND")
    if [ "$cand_size" != "$CAND_SIZE" ]; then
        say "REFUSED CANDIDATE SIZE MISMATCH (EMU)"; return 1
    fi
    src_cfg=$dir/cfg.candidate
    [ -f "$src_cfg" ] || { say "FAILED CFG.CANDIDATE MISSING (EMU)"; return 1; }
    /bin/busybox grep -q '^screenHeight=1080$' "$src_cfg" || {
        say "REFUSED CFG PROFILE MISMATCH (EMU)"; return 1; }
    /bin/busybox grep -q '^heigthMargin=360$' "$src_cfg" || {
        say "REFUSED CFG PROFILE MISMATCH (EMU)"; return 1; }
    # The hold directory must be empty (no stale/other mountpoint in the way).
    if /bin/busybox ls -A "$HOLD" 2>/dev/null | /bin/busybox grep -q .; then
        say "REFUSED HOLD DIRECTORY NOT EMPTY (EMU)"; return 1
    fi
    return 0
}

apply() {
    if [ -f "$MARK" ] && mounted_on "$TARGET"; then
        say "ALREADY APPLIED (EMU)"
        exit 0
    fi
    preflight_apply || exit 1
    dir=$(candidate_dir)
    CAND=$dir/aauto_geometry_and_crop.offline.so
    # 1. stage on tmpfs (RAM) — never writes into /usr or the rootfs
    if ! /bin/cp "$CAND" "$BOUND"; then
        say "FAILED COPY TO TMPFS (EMU)"; exit 1
    fi
    bound_sha=$(sha_file "$BOUND")
    if [ "$bound_sha" != "$CAND_SHA" ]; then
        /bin/rm -f "$BOUND"
        say "FAILED TMPFS COPY SHA MISMATCH (EMU)"; exit 1
    fi
    # 2. single-file bind mount over the stock library
    if ! /bin/mount --bind "$BOUND" "$TARGET" 2>>"$LOG"; then
        /bin/rm -f "$BOUND"
        say "FAILED BIND MOUNT (EMU)"; exit 1
    fi
    visible_sha=$(sha_file "$TARGET")
    if [ "$visible_sha" != "$CAND_SHA" ]; then
        /bin/umount "$TARGET" 2>>"$LOG"
        /bin/rm -f "$BOUND"
        say "FAILED BIND SHA VERIFY (EMU)"; exit 1
    fi
    # 3. plan cfg bytes (1080p / 360 margin profile, NOT the older 1920x720 emu cfg)
    mkdir -p /home/root 2>/dev/null
    [ -f "$CFG_BACKUP" ] || { [ -f "$CFG" ] && /bin/cp "$CFG" "$CFG_BACKUP"; }
    /bin/cp "$dir/cfg.candidate" "$CFG" || { say "FAILED CFG WRITE (EMU)"; exit 1; }
    cfg_sha=$(sha_file "$CFG")
    cfg_src_sha=$(sha_file "$dir/cfg.candidate")
    if [ "$cfg_sha" != "$cfg_src_sha" ]; then
        say "FAILED CFG SHA VERIFY (EMU)"; exit 1
    fi
    /bin/cp "$dir/cfg.candidate" "$BOUND_CFG" 2>/dev/null
    /bin/echo "$CAND_SHA" > "$HOLD/candidate.sha" 2>/dev/null
    : > "$MARK"
    say "AA-REAL BOUND SO SHA ${CAND_SHA%????????????}"
    log "marker=$MARK target_sha=$visible_sha cfg_sha=$cfg_sha bundle=$dir scope=EMU-ONLY vehicle_tested=false"
    echo "NAC_PAYLOAD_VERIFY id=$ID bound_sha=$visible_sha candidate_sha=$CAND_SHA cfg_sha=$cfg_sha"
    echo "NAC_PAYLOAD id=$ID action=apply result=ok scope=emu-only no_vehicle_claim=true vehicle_tested=false bind=file"
    exit 0
}

revert() {
    rc=0
    was_mounted=0
    if ! mounted_on "$TARGET"; then
        was_mounted=0
    else
        was_mounted=1
        if ! /bin/umount "$TARGET" 2>>"$LOG"; then
            say "FAILED UMOUNT (EMU)"; exit 1
        fi
        restored=$(sha_file "$TARGET")
        if [ "$restored" != "$STOCK_SHA" ]; then
            say "FAILED STOCK SHA NOT RESTORED (EMU)"
            log "after umount sha: $restored"
            exit 1
        fi
    fi
    if [ -f "$CFG_BACKUP" ]; then
        /bin/cp "$CFG_BACKUP" "$CFG" || rc=1
        /bin/rm -f "$CFG_BACKUP"
    else
        /bin/rm -f "$CFG"
    fi
    /bin/rm -f "$BOUND" "$BOUND_CFG" "$HOLD/candidate.sha" "$MARK"
    if [ "$rc" = "0" ] && [ "$was_mounted" = "1" ]; then
        say "AA-REAL REVERTED (EMU)"
        log "revert ok: stock sha restored"
        echo "NAC_PAYLOAD id=$ID action=revert result=ok scope=emu-only stock_sha_restored=true"
        exit 0
    fi
    if [ "$rc" = "0" ]; then
        # Never claim a revert we did not perform: nothing was mounted.
        say "NOT APPLIED (EMU)"
        log "revert: target was not mounted; nothing to restore"
        echo "NAC_PAYLOAD id=$ID action=revert result=noop scope=emu-only stock_sha_restored=unchanged"
        exit 0
    fi
    say "CFG RESTORE FAILED (EMU)"
    exit 1
}

case "$1" in
    apply) apply ;;
    revert) revert ;;
    status)
        sha_now=$(sha_file "$TARGET")
        echo "target_sha=$sha_now stock=$STOCK_SHA candidate=$CAND_SHA marked=$([ -f "$MARK" ] && echo 1 || echo 0)" ;;
    *) echo "usage: $0 apply|revert|status" >&2; exit 1 ;;
esac
exit 0
