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
            route_rc=1
            if /sbin/ip route replace default via 10.0.2.2 dev eth0 2>/dev/null ||
                    /bin/busybox ip route replace default via 10.0.2.2 dev eth0 2>/dev/null ||
                    {
                        /sbin/route del default 2>/dev/null || /bin/busybox route del default 2>/dev/null || :
                        /sbin/route add default gw 10.0.2.2 dev eth0 2>/dev/null ||
                            /bin/busybox route add default gw 10.0.2.2 dev eth0 2>/dev/null
                    }; then
                route_rc=0
            fi
            dns_rc=1
            if [ -L /var/run ] && [ ! -d /var/run ]; then
                var_run_target=$(readlink /var/run 2>/dev/null || :)
                case "$var_run_target" in
                    /*) mkdir -p "$var_run_target" 2>/dev/null || : ;;
                    ?*) mkdir -p "/var/$var_run_target" 2>/dev/null || : ;;
                esac
            fi
            if mkdir -p /var/run 2>/dev/null &&
                    printf 'nameserver 10.0.2.3\n' >/var/run/resolv.conf 2>/dev/null &&
                    chmod 0644 /var/run/resolv.conf 2>/dev/null; then
                dns_rc=0
            fi
            echo "NAC_FULLOS_NET_READY iface=eth0 addr=10.0.2.15 gateway=10.0.2.2 waited=${i}s"
            echo "NAC_FULLOS_NET_EGRESS route_rc=$route_rc dns_rc=$dns_rc gw=10.0.2.2 dns=10.0.2.3"
            exit 0
        fi
    fi
    i=$((i + 1))
    sleep 1
done

echo "NAC_FULLOS_NET_FAIL iface=eth0 waited=${i}s"
/bin/busybox ifconfig -a 2>/dev/null | head -n 20
exit 1
