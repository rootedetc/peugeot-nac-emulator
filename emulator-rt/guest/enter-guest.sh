mount -t proc proc /proc
mount -t sysfs sysfs /sys
[ -c /dev/null ] || mount -t devtmpfs devtmpfs /dev
modprobe mmc_block
modprobe sdhci-esdhc-imx
modprobe ext4
# wait for the SD card to finish probing (CMD5 retries take guest-seconds under TCG)
i=0
while [ $i -lt 120 ]; do
    for disk in /dev/mmcblk[0-9]; do
        [ -b "$disk" ] && break 2
    done
    i=$((i+1)); sleep 1
done
for disk in /dev/mmcblk[0-9]; do mount -t ext4 -o "${NAC_ROOTFS_MODE:-rw}" "$disk" /mnt/root && break; done
/mnt/root/bin/busybox test -r /mnt/root/usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess && echo NAC_ROOTFS_OK
mount --bind /dev /mnt/root/dev
mount --bind /proc /mnt/root/proc
mount --bind /sys /mnt/root/sys
mount -t tmpfs tmpfs /mnt/root/tmp
mount -t tmpfs tmpfs /mnt/root/run
/mnt/root/bin/busybox cp -r /nac /mnt/root/tmp/nac
/mnt/root/bin/busybox chroot /mnt/root /bin/sh /tmp/nac/${NAC_GUEST_ENTRY:-diagnose.sh}
