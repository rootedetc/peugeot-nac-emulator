#!/bin/sh
# swl-probe.sh - guest entry for the ONE-slot SWL verifier probe.
#
# WHY
#   The stock SWL verifier (SwlProdValidateMedia in /usr/lib/libswlprodext.so)
#   is only reachable from a process that loads the library. In the stock lane
#   swl-manager is started by systemd and discovers media through udev, which a
#   staged directory never satisfies (notes/re/swl-verifier-2026-12-07.md §6.1,
#   U4 closed). The runtime question needs the VERIFIER, not the daemon, so this
#   entry boots the plain RT lane (no tile, no app work) and calls the helper.
#
# HOW IT IS DELIVERED (retry4, 2026-12-07)
#   Either typed into the initramfs window (retry1-3, tools/swl_validate_session.py)
#   or, now preferred, posted through the extra.cmd mailbox after a witness-lane
#   boot (tools/swl_validate_session2.py). Both run this SAME script; the
#   mailbox path reaches it from inside `chroot /mnt/root`, i.e. against the
#   real firmware rootfs where libswlprodext.so lives.
#
# WHAT IT DOES (all guest-local, nothing written outside tmpfs + /Data tmpfs)
#   1. mounts the SWL transport image READ-ONLY (ext4, label NAC_SWL_PKG) at
#      /media/swl-pkg and verifies /proc/mounts says `ro` before anything runs;
#   2. runs /tmp/nac/nac-swl-validate-probe (the opt-in helper built by
#      emulator-rt/guest-src/build_swl_validate_probe.sh), which dlopen()s the
#      shipped library and calls SwlProdValidateMedia(<media>/001315031692686757)
#      once;
#   3. prints NAC_SWL_ENTRY_* markers so the readout can tell a harness failure
#      (image missing, mount failed or not ro) from a verifier verdict.
#
# SAFETY
#   * The package image is opened read-only by the guest mount and read-only by
#     QEMU (snapshot=on for the SD slot; a readonly=on drive for the mailbox
#     lane). Nothing under firmware/ is ever written; the helper writes nothing.
#   * Disabled unless NAC_SWL_VALIDATE_PROBE=1: a boot without it merely says so
#     and exits, so a mis-scheduled lane cannot fake a probe.
#   * A guard file (/tmp/nac-swl-probe.running, tmpfs) makes a RE-DELIVERED
#     probe say so instead of calling the stock verifier a second time.
#
# Marker grammar (parsed by tools/swl_validate_readout.py):
#   NAC_SWL_ENTRY_REDELIVER stage=probe already_running=1 guard=<p>  (retry4)
#   NAC_SWL_ENTRY_BEGIN probe=<0|1> media=<path>
#   NAC_SWL_ENTRY_IMAGE label=<l> dev=<d> mount=<p> ro=<0|1>
#   NAC_SWL_ENTRY_IMAGE_DEV source=hint dev=<d>        (retry4: lane hint)
#   NAC_SWL_ENTRY_MEDIA file=<path> bytes=<n> sha256=<hex>   (read-only)
#   NAC_SWL_ENTRY_LAUNCH helper=<path>
#   NAC_SWL_ENTRY_END helper_rc=<n> mount_ro=<0|1>
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export HOME=/home/root

MEDIA=${NAC_SWL_MEDIA_PATH:-/media/swl-pkg/001315031692686757}
MOUNT=${NAC_SWL_GUEST_MOUNT:-/media/swl-pkg}
LABEL=${NAC_SWL_IMAGE_LABEL:-NAC_SWL_PKG}
PROBE=${NAC_SWL_VALIDATE_PROBE:-0}
GUARD=${NAC_SWL_GUARD_FILE:-/tmp/nac-swl-probe.running}
# Optional HOST-SUPPLIED device (retry4 mailbox delivery): inside the chroot
# (chroot /mnt/root) udev is not running, so a LABEL lookup through blkid can
# find nothing. When the lane attaches the transport image itself it knows the
# device node and passes it; it is a HINT only -- the mount still has to come
# back `ro` from /proc/mounts or the probe fails closed below.
DEV_HINT=${NAC_SWL_MEDIA_DEVICE:-}
# retry4d: what the HELPER process (only) gets in its own environment. Both are
# empty by default, so a lane that does not set them runs exactly as before.
#   NAC_SWL_HELPER_PRELOAD=<colon list>  -> LD_PRELOAD for the helper
#        (e.g. /tmp/nac/libNacCrash.so, the SIGSEGV PC/LR reporter, which the
#        lane-wide NAC_RT_CRASH_PRELOAD never applied to this helper)
#   NAC_SWL_HELPER_LD_DEBUG=<list>        -> LD_DEBUG for the helper
#        (e.g. libs: every DT_NEEDED/dlopen resolved, the dlopen dependency read)
# A requested preload path that does not exist fails closed BEFORE the
# verifier is called: a run must never read as preload-armed when it was not.
HELPER_PRELOAD=${NAC_SWL_HELPER_PRELOAD:-}
HELPER_LD_DEBUG=${NAC_SWL_HELPER_LD_DEBUG:-}

# Located in whichever payload/rootfs shape the running lane has: the initramfs
# payload is /nac (diagnostic lane) and a chrooted lane sees /tmp/nac. Nothing
# is executed from an unexpected directory: only an existing executable counts.
NAC_DIR=
for d in /nac /tmp/nac /mnt/root/nac /mnt/root/tmp/nac; do
    [ -x "$d/nac-swl-validate-probe" ] && { NAC_DIR=$d; break; }
done

# Retry4 delivery is the extra.cmd mailbox, and the mailbox re-delivers a
# command whose text changed: a second delivery while the verifier is still
# running must NOT call SwlProdValidateMedia twice. The guard file makes the
# second run say so and stop (the first run owns the console output).
if [ "$PROBE" = "1" ]; then
    if [ -f "$GUARD" ]; then
        echo "NAC_SWL_ENTRY_REDELIVER stage=probe already_running=1 guard=$GUARD"
        echo "NAC_SWL_ENTRY_END helper_rc=none mount_ro=na"
        return 0 2>/dev/null || exit 0
    fi
    echo "start=$$" >"$GUARD" 2>/dev/null || true
fi

echo "NAC_SWL_ENTRY_BEGIN probe=$PROBE media=$MEDIA mount=$MOUNT label=$LABEL"
if [ "$PROBE" != "1" ]; then
    echo "NAC_SWL_ENTRY_SKIPPED reason=NAC_SWL_VALIDATE_PROBE_not_1"
    echo "NAC_SWL_ENTRY_END helper_rc=none mount_ro=na"
    return 0 2>/dev/null || exit 0
fi
if [ -z "$NAC_DIR" ]; then
    echo "NAC_SWL_ENTRY_FAIL reason=helper_missing nac_dir=candidates_none"
    echo "NAC_SWL_ENTRY_END helper_rc=none mount_ro=na"
    return 0 2>/dev/null || exit 0
fi
echo "NAC_SWL_ENTRY_HELPER path=$NAC_DIR/nac-swl-validate-probe sha256=$(/bin/busybox sha256sum "$NAC_DIR/nac-swl-validate-probe" 2>/dev/null | /bin/busybox awk '{print $1}')"

# --- mount the package image read-only -------------------------------------
mkdir -p "$MOUNT" 2>/dev/null
mount_ro=0
dev=
if awk -v p="$MOUNT" '$2 == p { found = 1 } END { exit !found }' /proc/mounts 2>/dev/null; then
    # Already mounted (a previous entry): accept only a ro mount.
    if awk -v p="$MOUNT" '$2 == p && $4 ~ /(^|,)ro(,|$)/ { f = 1 } END { exit !f }' /proc/mounts; then
        mount_ro=1
        echo "NAC_SWL_ENTRY_IMAGE label=$LABEL dev=already-mounted mount=$MOUNT ro=1"
    else
        echo "NAC_SWL_ENTRY_IMAGE label=$LABEL dev=already-mounted mount=$MOUNT ro=0"
    fi
else
    /bin/busybox modprobe ext4 2>/dev/null
    /bin/busybox modprobe mmc_block 2>/dev/null
    # retry4c: the package may arrive on the opt-in USB mass-storage medium
    # (NAC_RT_EXTRA_SD) instead of a second sd-card, which this machine cannot
    # address (all four usdhc buses are named sd-bus).  Harmless when absent.
    /bin/busybox modprobe sd_mod 2>/dev/null
    /bin/busybox modprobe usb-storage 2>/dev/null
    # The SCSI scan finishes asynchronously AFTER modprobe returns, so a
    # one-shot device check can miss the node it just created (2026-12-09 run
    # C: [sda] attached 1.3 s later). The hint is therefore re-checked inside
    # the retry loop below, and the block-device state is printed once so a
    # failure is diagnosable from the console alone.
    i=0
    while [ -z "$dev" ] && [ "$i" -lt 30 ]; do
        if [ -n "$DEV_HINT" ] && [ -b "$DEV_HINT" ]; then
            dev=$DEV_HINT
            echo "NAC_SWL_ENTRY_IMAGE_DEV source=hint dev=$dev"
            break
        fi
        for d in /dev/mmcblk* /dev/sd*; do
            [ -b "$d" ] || continue
            lab=$(/bin/busybox blkid /dev/null "$d" 2>/dev/null | sed -n 's/.*LABEL="\([^"]*\)".*/\1/p')
            [ "$lab" = "$LABEL" ] && { dev=$d; break; }
        done
        [ -n "$dev" ] || { i=$((i + 1)); sleep 1; }
    done
    if [ -z "$dev" ]; then
        echo "NAC_SWL_ENTRY_DEVS $(/bin/busybox ls -l /dev/sd* /dev/mmcblk* 2>&1 | tr '\n' '|')"
        echo "NAC_SWL_ENTRY_PARTITIONS $(/bin/busybox cat /proc/partitions 2>/dev/null | tail -n +2 | tr '\n' '|')"
        echo "NAC_SWL_ENTRY_BLKID hint=$DEV_HINT $(/bin/busybox blkid /dev/sda 2>&1)"
    fi
    if [ -z "$dev" ]; then
        echo "NAC_SWL_ENTRY_IMAGE label=$LABEL dev=none mount=$MOUNT ro=0"
        echo "NAC_SWL_ENTRY_FAIL reason=transport_image_not_found label=$LABEL"
        echo "NAC_SWL_ENTRY_END helper_rc=none mount_ro=0"
        return 0 2>/dev/null || exit 0
    fi
    if mount -t ext4 -o ro,noload "$dev" "$MOUNT" 2>/dev/null ||
       mount -t ext4 -o ro "$dev" "$MOUNT" 2>/dev/null; then
        if awk -v p="$MOUNT" '$2 == p && $4 ~ /(^|,)ro(,|$)/ { f = 1 } END { exit !f }' /proc/mounts; then
            mount_ro=1
        fi
    fi
    echo "NAC_SWL_ENTRY_IMAGE label=$LABEL dev=$dev mount=$MOUNT ro=$mount_ro"
fi

if [ "$mount_ro" != "1" ]; then
    echo "NAC_SWL_ENTRY_FAIL reason=transport_not_read_only mount=$MOUNT"
    echo "NAC_SWL_ENTRY_END helper_rc=none mount_ro=$mount_ro"
    return 0 2>/dev/null || exit 0
fi
if [ ! -f "$MEDIA/MediaHeader/MediaVersion.ini" ]; then
    echo "NAC_SWL_ENTRY_FAIL reason=media_version_missing path=$MEDIA/MediaHeader/MediaVersion.ini"
    echo "NAC_SWL_ENTRY_END helper_rc=none mount_ro=$mount_ro"
    return 0 2>/dev/null || exit 0
fi
# Evidence only: the SHA-256 of the MediaVersion.ini the guest is about to hand
# to the verifier, computed through the READ-ONLY mount (nothing is written).
mv_file=$MEDIA/MediaHeader/MediaVersion.ini
echo "NAC_SWL_ENTRY_MEDIA file=$mv_file bytes=$(/bin/busybox wc -c <"$mv_file" 2>/dev/null | /bin/busybox tr -d ' ') sha256=$(/bin/busybox sha256sum "$mv_file" 2>/dev/null | /bin/busybox awk '{print $1}')"

# --- one call ---------------------------------------------------------------
helper_preload=
if [ -n "$HELPER_PRELOAD" ]; then
    missing=
    old_ifs=$IFS; IFS=:
    for p in $HELPER_PRELOAD; do
        [ -f "$p" ] || missing="$missing $p"
    done
    IFS=$old_ifs
    if [ -n "$missing" ]; then
        echo "NAC_SWL_ENTRY_FAIL reason=helper_preload_missing paths=$missing"
        echo "NAC_SWL_ENTRY_END helper_rc=none mount_ro=$mount_ro"
        return 0 2>/dev/null || exit 0
    fi
    helper_preload=$HELPER_PRELOAD
fi
echo "NAC_SWL_ENTRY_LAUNCH helper=$NAC_DIR/nac-swl-validate-probe preload=${helper_preload:-none} ld_debug=${HELPER_LD_DEBUG:-none}"
if [ -n "$HELPER_LD_DEBUG" ]; then
    LD_DEBUG="$HELPER_LD_DEBUG" LD_PRELOAD="$helper_preload" \
    NAC_SWL_VALIDATE_PROBE=1 \
    NAC_SWL_MEDIA_PATH="$MEDIA" \
    NAC_SWL_CALLS="${NAC_SWL_CALLS:-1}" \
    NAC_SWL_DLT_PROBE="${NAC_SWL_DLT_PROBE:-1}" \
        "$NAC_DIR/nac-swl-validate-probe"
else
    LD_PRELOAD="$helper_preload" \
    NAC_SWL_VALIDATE_PROBE=1 \
    NAC_SWL_MEDIA_PATH="$MEDIA" \
    NAC_SWL_CALLS="${NAC_SWL_CALLS:-1}" \
    NAC_SWL_DLT_PROBE="${NAC_SWL_DLT_PROBE:-1}" \
        "$NAC_DIR/nac-swl-validate-probe"
fi
helper_rc=$?
echo "NAC_SWL_ENTRY_END helper_rc=$helper_rc mount_ro=$mount_ro"
# Absence of a verifier verdict here is never a pass: the readout classifies the
# ladder and the complements (rootCA found / validated / status = 1).
return 0 2>/dev/null || exit 0
