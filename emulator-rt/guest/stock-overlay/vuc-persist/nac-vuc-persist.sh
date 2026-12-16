#!/bin/sh
# RAM-only setup for the snapshot-backed stock persist medium and shipped VUC.
set -eu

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
