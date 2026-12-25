#!/bin/sh
# RAM-only setup for the snapshot-backed stock persist medium and shipped VUC.
set -eu

if [ -d /run/nac-full ] && [ -w /dev/console ]; then
    exec >/dev/console 2>&1
fi

DEVICE=${NAC_VUC_PERSIST_DEVICE:-}
LABEL=${NAC_VUC_PERSIST_LABEL:-persist}
WAIT=${NAC_VUC_PERSIST_WAIT:-90}
DEVICE_PATH=
if [ -n "$DEVICE" ]; then DEVICE_PATH=/dev/$DEVICE; fi
RULE_SRC=/run/nac-full/nac-vuc-persist.rules
RULE_DST=/run/udev/rules.d/60-nac-vuc-persist.rules

echo "NAC_VUC_PERSIST_BEGIN device=${DEVICE_PATH:-label:$LABEL} snapshot=on"

if [ ! -r "$RULE_SRC" ]; then
    echo "NAC_VUC_PERSIST_FAIL reason=udev-rule-missing path=$RULE_SRC"
    exit 1
fi
mkdir -p /run/udev/rules.d
cp "$RULE_SRC" "$RULE_DST"
if [ -x /usr/bin/udevadm ]; then
    /usr/bin/udevadm control --reload-rules || :
    if [ -n "$DEVICE" ]; then
        /usr/bin/udevadm trigger --action=add --subsystem-match=block \
            --sysname-match="$DEVICE" || :
    else
        /usr/bin/udevadm trigger --action=add --subsystem-match=block || :
    fi
    if ! /usr/bin/udevadm settle --timeout=10; then
        echo "NAC_VUC_PERSIST_SETTLE state=timeout device=${DEVICE_PATH:-label:$LABEL}"
    fi
fi

# ext4_label <device> -- print the ext4 volume label, nothing else.
# The superblock sits at byte 1024 of the medium: magic 0xEF53 at +56, the
# 16-byte volume label at +120. Reading it costs two small reads and needs no
# guest tool beyond busybox dd/od/tr (the stock rootfs has no blkid binary).
ext4_label() {
    _magic=$(dd if="$1" bs=1 skip=1080 count=2 2>/dev/null \
        | od -An -tx1 2>/dev/null | tr -d ' \n')
    [ "$_magic" = "53ef" ] || return 1
    dd if="$1" bs=1 skip=1144 count=16 2>/dev/null | tr -d '\000'
}

# resolve_device -- find the persist medium, in order of authority:
#   1. the udev alias /dev/persist (what the shipped mount unit consumes),
#   2. the ext4 label over the block devices this lane can see,
#   3. the explicit kernel name (NAC_VUC_PERSIST_DEVICE).
# Step 2 is what makes the lane independent of the sdX letter: combined USB
# storage LUNs may place persist on sda, sdb, or sdc depending on attach order.
resolve_device() {
    if [ -b /dev/persist ]; then
        DEVICE_PATH=/dev/persist
        return 0
    fi
    for _dev in /dev/sd? /dev/sd?? /dev/mmcblk?p?; do
        [ -b "$_dev" ] || continue
        [ "$(ext4_label "$_dev")" = "$LABEL" ] || continue
        DEVICE_PATH=$_dev
        return 0
    done
    if [ -n "$DEVICE" ] && [ -b "/dev/$DEVICE" ]; then
        DEVICE_PATH=/dev/$DEVICE
        return 0
    fi
    return 1
}

i=0
while ! resolve_device; do
    [ "$i" -lt "$WAIT" ] || break
    sleep 1
    i=$((i + 1))
done
if ! resolve_device; then
    echo "NAC_VUC_PERSIST_FAIL reason=block-device-absent label=$LABEL device=${DEVICE_PATH:-none} waited=${i}s"
    exit 1
fi
if [ ! -e /dev/persist ] && [ ! -L /dev/persist ]; then
    # udev may win during ln. Only the resulting alias determines readiness.
    ln -s "$DEVICE_PATH" /dev/persist || :
fi
if [ ! -b /dev/persist ]; then
    echo "NAC_VUC_PERSIST_FAIL reason=persist-alias-absent"
    exit 1
fi
if [ ! -L /dev/persist ] || ! [ /dev/persist -ef "$DEVICE_PATH" ]; then
    echo "NAC_VUC_PERSIST_FAIL reason=persist-alias-wrong-target expected=$DEVICE_PATH"
    exit 1
fi

echo "NAC_VUC_PERSIST_DEVICE path=/dev/persist target=$DEVICE_PATH fs=ext4"
echo "NAC_VUC_PERSIST_READY"

# Mount the snapshot-backed ext4 persist volume at /Data/mnt-wt, recreate the
# expected persistence subtrees on it, and publish /run/data_mnt_wt_mounted so
# Data-mnt-wt.service (poll-for-path 50 /run/data_mnt_wt_mounted) and
# Data-mnt\x2dwt.mount complete immediately without blocking or failing.
MOUNT_POINT=${NAC_VUC_PERSIST_MOUNT_POINT:-/Data/mnt-wt}
MOUNT_MARKER=${NAC_VUC_PERSIST_MOUNT_MARKER:-/run/data_mnt_wt_mounted}
mkdir -p "$MOUNT_POINT"
if grep -q " $MOUNT_POINT " /proc/mounts 2>/dev/null; then
    echo "NAC_VUC_PERSIST_MOUNT path=$MOUNT_POINT state=already"
else
    if mount -t ext4 /dev/persist "$MOUNT_POINT"; then
        echo "NAC_VUC_PERSIST_MOUNT path=$MOUNT_POINT state=mounted"
    else
        echo "NAC_VUC_PERSIST_FAIL reason=mount-failed path=$MOUNT_POINT"
        exit 1
    fi
fi
mkdir -p \
    "$MOUNT_POINT/public/efs" \
    "$MOUNT_POINT/shared/public" \
    "$MOUNT_POINT/shared/group" \
    "$MOUNT_POINT/msgManager/node" \
    "$MOUNT_POINT/opkg"
: >"$MOUNT_MARKER"
echo "NAC_VUC_PERSIST_MARKER path=$MOUNT_MARKER state=present"

if [ -c /dev/vuc_key ] || [ -p /dev/vuc_key ]; then
    if [ ! -d /sys/module/ntw ]; then
        if [ -x /sbin/modprobe ]; then
            /sbin/modprobe ntw || :
        elif [ -x /bin/kmod ]; then
            /bin/kmod modprobe ntw || :
        fi
        if [ ! -d /sys/module/ntw ] && [ -r /run/nac-full/modules/ntw.ko ]; then
            if [ -x /sbin/insmod ]; then
                /sbin/insmod /run/nac-full/modules/ntw.ko
            elif [ -x /bin/busybox ]; then
                /bin/busybox insmod /run/nac-full/modules/ntw.ko
            fi
        fi
    fi
    if [ -d /sys/module/ntw ]; then
        echo "NAC_VUC_PERSIST_NTW loaded=1 module=ntw.ko"
    else
        echo "NAC_VUC_PERSIST_VUC state=unavailable reason=ntw-not-loaded"
    fi
    if [ -c /dev/vuc_can ]; then
        echo "NAC_VUC_PERSIST_VUC key=/dev/vuc_key can=/dev/vuc_can state=ready"
    else
        echo "NAC_VUC_PERSIST_VUC state=unavailable reason=vuc-can-absent"
    fi
else
    echo "NAC_VUC_PERSIST_VUC state=unavailable node=/dev/vuc_key"
fi
