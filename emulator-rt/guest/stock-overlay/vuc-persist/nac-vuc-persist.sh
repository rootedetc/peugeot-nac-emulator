#!/bin/sh
# RAM-only setup for the snapshot-backed stock persist medium and shipped VUC.
set -eu

if [ -d /run/nac-full ] && [ -w /dev/console ]; then
    exec >/dev/console 2>&1
fi

DEVICE=${NAC_VUC_PERSIST_DEVICE:-sda}
DEVICE_PATH=/dev/$DEVICE
WAIT=${NAC_VUC_PERSIST_WAIT:-30}
RULE_SRC=/run/nac-full/nac-vuc-persist.rules
RULE_DST=/run/udev/rules.d/60-nac-vuc-persist.rules

echo "NAC_VUC_PERSIST_BEGIN device=$DEVICE_PATH snapshot=on"

if [ ! -r "$RULE_SRC" ]; then
    echo "NAC_VUC_PERSIST_FAIL reason=udev-rule-missing path=$RULE_SRC"
    exit 1
fi
mkdir -p /run/udev/rules.d
cp "$RULE_SRC" "$RULE_DST"
if [ -x /usr/bin/udevadm ]; then
    /usr/bin/udevadm control --reload-rules || :
    /usr/bin/udevadm trigger --action=add --subsystem-match=block \
        --sysname-match="$DEVICE" || :
    if ! /usr/bin/udevadm settle --timeout=10; then
        echo "NAC_VUC_PERSIST_SETTLE state=timeout device=$DEVICE_PATH"
    fi
fi

i=0
while [ ! -b "$DEVICE_PATH" ] && [ "$i" -lt "$WAIT" ]; do
    sleep 1
    i=$((i + 1))
done
if [ ! -b "$DEVICE_PATH" ]; then
    echo "NAC_VUC_PERSIST_FAIL reason=block-device-absent path=$DEVICE_PATH waited=${i}s"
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
