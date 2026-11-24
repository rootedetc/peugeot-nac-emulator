#!/bin/sh
# net.sh --- W5 slirp network for the stream bridge and the W2-W4 mocks.
#
# prepare.sh tries this early as a best effort, but the FEC driver/eth0 can
# appear only after udev has loaded the module. This unit runs after
# systemd-udevd.service and retries until the interface is configurable.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

echo "NAC_FULLOS_NET_BEGIN pid=$$"

insmod /lib/modules/*/kernel/drivers/net/ethernet/freescale/fec.ko 2>/dev/null

i=0
while [ "$i" -lt 30 ]; do
    if [ -e /sys/class/net/eth0 ]; then
        if /sbin/ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up 2>/dev/null ||
                /bin/busybox ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up 2>/dev/null; then
            echo "NAC_FULLOS_NET_READY iface=eth0 addr=10.0.2.15 gateway=10.0.2.2 waited=${i}s"
            exit 0
        fi
    fi
    i=$((i + 1))
    sleep 1
done

echo "NAC_FULLOS_NET_FAIL iface=eth0 waited=${i}s"
/bin/busybox ifconfig -a 2>/dev/null | head -n 20
exit 1
