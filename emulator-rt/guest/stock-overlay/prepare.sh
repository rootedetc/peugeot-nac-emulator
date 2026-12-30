#!/bin/sh
# prepare.sh --- W5 full-OS lane: mount the RAM-only data roots and start the
# REAL stock system D-Bus on its canonical address.
#
# Why this unit exists: the stock rootfs' /usr/bin/early-init.sh is missing
# from this artifact set (only the *variants* early-init.sh_NAND-eMMC /
# _eMMC-only / _NAND-only are shipped). The stock early-init binary therefore
# logs `EarlyInit:system failed 127`, and dbus.service's
# `ExecStart=/usr/bin/poll-for-path 100 /tmp/system_bus.pid` never completes.
# On the vehicle, that shell script is what starts dbus-daemon and writes the
# pid file. This unit reproduces exactly those two facts (bus on
# unix:path=/run/dbus/system_bus_socket + /tmp/system_bus.pid) with the stock
# dbus-daemon and the stock /etc/dbus-1/system.conf, then lets the stock
# dbus.service adopt the pid exactly as it does on the car.
#
# It also mounts tmpfs over /var, /Data, /media and /dev/shm and recreates the
# stock persistence directory tree. On the vehicle those come from the NAND
# (ubi0_17, /Data) and eMMC partitions; under QEMU -M sabrelite neither device
# exists, and the SD rootfs is mounted read-only. The diagnostic lane
# (hmi-start.sh) uses the identical tmpfs tree; this is the same disposable
# RAM-only state, just installed by systemd before any unit needs it.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

# This unit is the boot's early oracle; put its markers on the serial console,
# not only in the journal (the host witness reads the console).
exec >/dev/console 2>&1

echo "NAC_FULLOS_PREPARE_BEGIN pid=$$"

# Interactive TCG only: avoid piping every crash into stock wd_trigger/report
# compression. The kernel rejects non-regular core destinations, so a plain
# path (not a `|helper`) is the only value that keeps the reporter out of the
# loop. The boot evidence has to say which policy won, hence the markers:
# stage.sh also masks wd_trigger@.service and stages
# /run/sysctl.d/99-nac-interactive.conf, because systemd-sysctl ("Apply Kernel
# Variables") starts after this unit in the same transaction and re-applied the
# stock crash compressor over this write (nac-headed-v5: 34.8 MB sem_cfg core,
# ~86 s of packaging).
if /bin/busybox grep -qw 'nac[.]interactive=1' /proc/cmdline ||
   /bin/busybox grep -qw 'nac[.]core_null=1' /proc/cmdline; then
    if echo /dev/null > /proc/sys/kernel/core_pattern 2>/dev/null; then
        echo "NAC_CORE_POLICY core=null pattern=$(cat /proc/sys/kernel/core_pattern 2>/dev/null)"
    else
        echo NAC_CORE_POLICY_FAILED
    fi
fi

# Boot-splash milestone (interactive lanes only): run-native-qemu.sh creates
# /run/nac-boot/milestones only when it packed nac-boot-splash.service, so this
# is a no-op on every headless lane. Best-effort, never a gate.
nac_milestone() {
    [ -d /run/nac-boot/milestones ] || return 0
    : > "/run/nac-boot/milestones/$1" 2>/dev/null || true
}
nac_milestone 10-prepare
mount_one() {
    # mount_one <mountpoint> [options]
    point=$1
    shift
    mkdir -p "$point" 2>/dev/null
    if grep -q " $point tmpfs " /proc/mounts 2>/dev/null; then
        echo "NAC_FULLOS_PREPARE_TMPFS path=$point state=already"
        return 0
    fi
    if mount -t tmpfs -o "${1:-mode=0755}" tmpfs "$point" 2>/dev/null; then
        echo "NAC_FULLOS_PREPARE_TMPFS path=$point state=mounted"
    else
        echo "NAC_FULLOS_PREPARE_TMPFS path=$point state=FAILED"
        return 1
    fi
}

mount_one /var mode=0755
mount_one /Data mode=0755
mount_one /media mode=0755
# The stock root is read-only. hmi-assets.sh also extracts ./opt, whose
# mount point is empty in the shipped SD tree.
if [ -e /run/nac-full/with-gal-shim ] && [ -d /tmp/nac/assets ]; then
    mount_one /opt mode=0755
fi
mkdir -p /dev/shm 2>/dev/null
mount_one /dev/shm mode=1777

# The diagnostic payload (only packed with --with-display) carries the stock
# HMI data tarballs. Extract the same trees hmi-start.sh extracts so the real
# HMI QML can find /var and /media/datastore when the display lane is on.
#
# readwrite-data.tar.gz is decompressed ONCE, here, for both consumers: the
# ./var data tree this unit needs and the ./opt welcome/ambiance art
# nac-hmi-assets.service needs (it is After=nac-prepare.service and reuses the
# extraction through /run/nac-full/rw-data-tar.scope below). Under ARM TCG a
# second gzip+tar pass over the same archive costs minutes of guest time, so
# the duplicate extraction is gone; the extracted bytes, permissions and
# destination roots are unchanged.
if [ -d /tmp/nac/assets ]; then
    rw_data_scope="./var"
    # ./opt only exists as a writable tmpfs when the software compositor path
    # is on (mount_one /opt above); elsewhere it is on the read-only root, so
    # extracting it there would fail exactly as before, just noisily.
    [ -w /opt ] && rw_data_scope="$rw_data_scope ./opt"
    # shellcheck disable=SC2086
    tar -xzf /tmp/nac/assets/readwrite-data.tar.gz -C / $rw_data_scope >/dev/null 2>&1
    rw_data_rc=$?
    echo "NAC_FULLOS_PREPARE_TAR file=readwrite-data rc=$rw_data_rc scope=$(echo $rw_data_scope | tr ' ' ',') state=$( [ "$rw_data_rc" = 0 ] && echo extracted || echo partial)"
    # Stamp for nac-hmi-assets.service: which members are already on disk.
    mkdir -p /run/nac-full 2>/dev/null
    if [ "$rw_data_rc" = 0 ]; then
        echo "$rw_data_scope" >/run/nac-full/rw-data-tar.scope 2>/dev/null
    fi
    tar -xzf /tmp/nac/assets/ui-app-data-resource.tar.gz -C / ./media >/dev/null 2>&1
    echo "NAC_FULLOS_PREPARE_TAR file=ui-app-data-resource rc=$?"
else
    echo "NAC_FULLOS_PREPARE_TAR state=absent reason=no-display-payload"
    rm -f /run/nac-full/rw-data-tar.scope 2>/dev/null
fi

# HMI language catalogue. readLanguageList scans this directory for .qm files
# (decomp/hmimaster-full.c @ 0x37776448); getFinalLanguageList @ 0x37775b90
# asks getDefaultLanguage for a fallback when the vehicle list is empty.
# getDefaultLanguage reads the default.qm link to determine the language name.
# The stock archive has default.qm -> /media/datastore/ui/HMILanguages/en-EN.qm.
# Staging en-EN.qm alone leaves that fallback empty. Preserve existing files and
# links, and recreate the stock alias only when the English catalogue is present.
if [ -s /run/nac-full/lang/en-EN.qm ] || [ -s /media/datastore/ui/HMILanguages/en-EN.qm ]; then
    mkdir -p /media/datastore/ui/HMILanguages 2>/dev/null
    if [ ! -e /media/datastore/ui/HMILanguages/en-EN.qm ] && [ ! -L /media/datastore/ui/HMILanguages/en-EN.qm ]; then
        if cp /run/nac-full/lang/en-EN.qm /media/datastore/ui/HMILanguages/en-EN.qm 2>/dev/null; then
            echo "NAC_FULLOS_PREPARE_LANG path=/media/datastore/ui/HMILanguages file=en-EN.qm state=staged"
        else
            echo "NAC_FULLOS_PREPARE_LANG path=/media/datastore/ui/HMILanguages state=FAILED"
        fi
    fi
    if [ -s /media/datastore/ui/HMILanguages/en-EN.qm ] && [ ! -e /media/datastore/ui/HMILanguages/default.qm ] && [ ! -L /media/datastore/ui/HMILanguages/default.qm ]; then
        if ln -s /media/datastore/ui/HMILanguages/en-EN.qm /media/datastore/ui/HMILanguages/default.qm 2>/dev/null; then
            echo "NAC_FULLOS_PREPARE_LANG_DEFAULT state=staged"
        else
            echo "NAC_FULLOS_PREPARE_LANG_DEFAULT state=FAILED"
        fi
    fi
fi

# Persistence write-through tree. Exact paths from notes/BOOT-LANE.md §1
# (libpersistence_client_library / libpers_common / ovip-sys-rw-mount-points).
mkdir -p /Data/mnt-wt /Data/mnt-rd 2>/dev/null
[ -e /Data/mnt-c ] || ln -s mnt-wt /Data/mnt-c 2>/dev/null
mkdir -p \
    /Data/mnt-wt/public/efs \
    /Data/mnt-wt/shared/public \
    /Data/mnt-wt/shared/group \
    /Data/mnt-wt/msgManager/node \
    /Data/mnt-wt/opkg \
    /Data/public/efs \
    /Data/shared/public \
    /var/persistency/recovery \
    /var/lib/node-startup-controller \
    /var/lib/dbus \
    /var/log \
    /var/tmp \
    /media/datastore_rw \
    /mnt/mmc_ovip_rw/media/datastore_rw/var/local/sem/spy \
    /tmp/dltoffline \
    /tmp/volatile 2>/dev/null
chmod 1777 /tmp /var/tmp /tmp/volatile 2>/dev/null
[ -e /var/volatile ] || ln -s /tmp/volatile /var/volatile 2>/dev/null

# DLT's TCP listener binds 127.0.0.1:3490; no stock unit brings lo up.
/sbin/ifconfig lo 127.0.0.1 up 2>/dev/null || /bin/busybox ifconfig lo 127.0.0.1 up 2>/dev/null
echo "NAC_FULLOS_PREPARE_LO rc=$?"

# QEMU slirp host alias + default route + DNS resolver. The diagnostic lane
# configures eth0 by hand before it starts the HMI; the stock systemd lane has
# no connman/network unit in this target, so do the same here. 10.0.2.2 is the
# slirp gateway and 10.0.2.3 is the slirp DNS forwarder (/etc/resolv.conf is a
# symlink to /var/run/resolv.conf in the stock rootfs, hidden by tmpfs /var).
insmod /lib/modules/*/kernel/drivers/net/ethernet/freescale/fec.ko 2>/dev/null
/sbin/ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up 2>/dev/null ||
    /bin/busybox ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up 2>/dev/null
eth_rc=$?
route_rc=1
if [ "$eth_rc" = 0 ]; then
    if /sbin/ip route replace default via 10.0.2.2 dev eth0 2>/dev/null ||
            /bin/busybox ip route replace default via 10.0.2.2 dev eth0 2>/dev/null ||
            {
                /sbin/route del default 2>/dev/null || /bin/busybox route del default 2>/dev/null || :
                /sbin/route add default gw 10.0.2.2 dev eth0 2>/dev/null ||
                    /bin/busybox route add default gw 10.0.2.2 dev eth0 2>/dev/null
            }; then
        route_rc=0
    fi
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
echo "NAC_FULLOS_PREPARE_NET eth0_rc=$eth_rc host=10.0.2.2"
echo "NAC_FULLOS_PREPARE_NET_EGRESS route_rc=$route_rc dns_rc=$dns_rc gw=10.0.2.2 dns=10.0.2.3"

# ---- stock system bus ------------------------------------------------------
# Same command line the shipped early-init.sh_NAND-eMMC uses. --nofork keeps
# dbus-daemon as a child of this unit's cgroup (RemainAfterExit=yes keeps the
# unit and its cgroup alive); the config file itself carries <fork/>.
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket
mkdir -p /run/dbus 2>/dev/null
rm -f /tmp/system_bus-tmp.pid /tmp/system_bus.pid 2>/dev/null
echo "NAC_FULLOS_DBUS_START addr=unix:path=/run/dbus/system_bus_socket"
/usr/bin/dbus-daemon --system --nofork \
    --address=unix:path=/run/dbus/system_bus_socket \
    --systemd-activation \
    </dev/null >/tmp/nac-fullos-dbus.log 2>&1 &
dbus_pid=$!
echo "NAC_FULLOS_DBUS_PID pid=$dbus_pid"

i=0
while [ "$i" -lt 60 ]; do
    if [ -S /run/dbus/system_bus_socket ]; then
        break
    fi
    kill -0 "$dbus_pid" 2>/dev/null || break
    i=$((i + 1))
    sleep 1
done
if [ -S /run/dbus/system_bus_socket ]; then
    echo "NAC_FULLOS_DBUS_SOCKET present=1 waited=${i}s"
else
    echo "NAC_FULLOS_DBUS_SOCKET present=0 waited=${i}s"
    tail -n 20 /tmp/nac-fullos-dbus.log 2>/dev/null
fi

# dbus 1.8 writes the pid to the config's <pidfile>/tmp/system_bus-tmp.pid.
# dbus.service's Type=forking PIDFile= contract is /tmp/system_bus.pid.
if [ -s /tmp/system_bus-tmp.pid ]; then
    cat /tmp/system_bus-tmp.pid >/tmp/system_bus.pid
    echo "NAC_FULLOS_DBUS_PIDFILE source=/tmp/system_bus-tmp.pid pid=$(cat /tmp/system_bus.pid)"
else
    busy_pid=$(pidof dbus-daemon 2>/dev/null | awk '{print $1}')
    if [ -n "$busy_pid" ]; then
        echo "$busy_pid" >/tmp/system_bus.pid
        echo "NAC_FULLOS_DBUS_PIDFILE source=pidof pid=$busy_pid"
    else
        echo "NAC_FULLOS_DBUS_PIDFILE state=missing"
    fi
fi

# Prove the bus answers. dbus-send 1.8 prints the reply value on an indented
# second line (`   string "..."`), so match the value, not the line start.
# The daemon can need a few TCG seconds to accept clients; retry bounded.
bus_ok=0
i=0
while [ "$i" -lt 30 ]; do
    if /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
            --dest=org.freedesktop.DBus /org/freedesktop/DBus \
            org.freedesktop.DBus.GetId 2>/dev/null | grep -q 'string'; then
        bus_ok=1
        break
    fi
    i=$((i + 1))
    sleep 1
done
if [ "$bus_ok" = 1 ]; then
    echo "NAC_FULLOS_BUS_READY addr=unix:path=/run/dbus/system_bus_socket waited=${i}s"
    nac_milestone 30-dbus
else
    echo "NAC_FULLOS_BUS_FAIL addr=unix:path=/run/dbus/system_bus_socket waited=${i}s"
    echo "NAC_FULLOS_DBUS_LOG_BEGIN"
    tail -n 30 /tmp/nac-fullos-dbus.log 2>/dev/null
    echo "NAC_FULLOS_DBUS_LOG_END"
    /usr/bin/dbus-send --system --print-reply --reply-timeout=3000 \
        --dest=org.freedesktop.DBus /org/freedesktop/DBus \
        org.freedesktop.DBus.GetId 2>&1 | head -n 5
fi

# The software compositor path (bridge NAC_RT_COMPOSE) is the QEMU substitute
# for winston: the stock wayland zone/display units cannot run without
# /dev/galcore and the Vivante compositor. Mark the selection so their
# drop-ins can condition-skip cleanly.
if [ -e /run/nac-full/with-gal-shim ]; then
    echo "NAC_FULLOS_SOFTWARE_COMPOSITOR=0 gal=1"
elif [ -e /nac-full/with-display ] || [ -e /run/nac-software-compose ]; then
    : > /run/nac-software-compose
    echo "NAC_FULLOS_SOFTWARE_COMPOSITOR=1 marker=/run/nac-software-compose"
fi

echo "NAC_FULLOS_PREPARE_DONE"
exit 0
