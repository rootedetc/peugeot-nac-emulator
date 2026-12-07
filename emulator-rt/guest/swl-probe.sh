#!/bin/sh
# swl-probe.sh - guest entry for the ONE-slot SWL verifier probe.
#
# WHY
#   The stock SWL verifier (SwlProdValidateMedia in /usr/lib/libswlprodext.so)
#   is only reachable from a process that loads the library. In the stock lane
#   swl-manager is started by systemd and discovers media through udev, which a
#   staged directory never satisfies (notes/re/swl-verifier-2026-12-07.md §6.1,
#   U4 closed). The runtime question needs the VERIFIER, not the daemon, so this
#   entry boots the plain RT initramfs lane (no HMI stack) and calls the helper.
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
#     QEMU (snapshot=on for the SD slot, a plain read on the transport image).
#   * Nothing under firmware/ is ever written; the helper writes nothing.
#   * Disabled unless NAC_SWL_VALIDATE_PROBE=1: a boot without it merely says so
#     and exits, so a mis-scheduled lane cannot fake a probe.
#
# Marker grammar (parsed by tools/swl_validate_readout.py):
#   NAC_SWL_ENTRY_BEGIN probe=<0|1> media=<path>
#   NAC_SWL_ENTRY_IMAGE label=<l> dev=<d> mount=<p> ro=<0|1>
#   NAC_SWL_ENTRY_LAUNCH helper=<path>
#   NAC_SWL_ENTRY_END helper_rc=<n> mount_ro=<0|1>
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export HOME=/home/root

# Located in whichever payload/rootfs shape the running lane has: the initramfs
# payload is /nac (diagnostic lane) and a chrooted lane sees /tmp/nac. Nothing
# is executed from an unexpected directory: only an existing executable counts.
NAC_DIR=
for d in /nac /tmp/nac /mnt/root/nac /mnt/root/tmp/nac; do
    [ -x "$d/nac-swl-validate-probe" ] && { NAC_DIR=$d; break; }
done

MEDIA=${NAC_SWL_MEDIA_PATH:-/media/swl-pkg/001315031692686757}
MOUNT=${NAC_SWL_GUEST_MOUNT:-/media/swl-pkg}
LABEL=${NAC_SWL_IMAGE_LABEL:-NAC_SWL_PKG}
PROBE=${NAC_SWL_VALIDATE_PROBE:-0}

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
    i=0
    while [ -z "$dev" ] && [ "$i" -lt 30 ]; do
        for d in /dev/mmcblk*; do
            [ -b "$d" ] || continue
            lab=$(/bin/busybox blkid /dev/null "$d" 2>/dev/null | sed -n 's/.*LABEL="\([^"]*\)".*/\1/p')
            [ "$lab" = "$LABEL" ] && { dev=$d; break; }
        done
        [ -n "$dev" ] || { i=$((i + 1)); sleep 1; }
    done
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

# --- one call ---------------------------------------------------------------
echo "NAC_SWL_ENTRY_LAUNCH helper=$NAC_DIR/nac-swl-validate-probe"
NAC_SWL_VALIDATE_PROBE=1 \
NAC_SWL_MEDIA_PATH="$MEDIA" \
NAC_SWL_CALLS="${NAC_SWL_CALLS:-1}" \
NAC_SWL_DLT_PROBE="${NAC_SWL_DLT_PROBE:-1}" \
    "$NAC_DIR/nac-swl-validate-probe"
helper_rc=$?
echo "NAC_SWL_ENTRY_END helper_rc=$helper_rc mount_ro=$mount_ro"
# Absence of a verifier verdict here is never a pass: the readout classifies the
# ladder and the complements (rootCA found / validated / status = 1).
return 0 2>/dev/null || exit 0
