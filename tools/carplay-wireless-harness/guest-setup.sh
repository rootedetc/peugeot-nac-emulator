#!/bin/sh
# guest-setup.sh — guest-side setup for the wireless-CarPlay protocol harness.
#
# Runs as root INSIDE the stock-systemd lane (rt-stock-full.cpio.gz, systemd 204
# PID 1) when the image was built with NAC_FULLOS_CARPLAY_HARNESS=1; the packed
# copy is /run/nac-full/scripts/carplay-wireless-harness.sh and the unit that
# runs it is carplay-wireless-harness.service (see this directory's README).
#
# Everything here is RAM-only: /run (tmpfs), the RAM copy of /etc/systemd/system
# that stage.sh bind-mounts, a runtime /etc/airplay.conf, and runtime systemd
# actions. QEMU runs with snapshot=on, so a reboot is a complete revert. No
# firmware/QML/binary byte is modified.
#
# What it does:
#   0. report the environment it actually got (systemd up? eth0 addressed?);
#   1. unmask mdnsd.service (the stock overlay masks it) and reload systemd;
#   2. point the NME wifi transport at the emulated eth0 via /etc/airplay.conf
#      (absent from the RO rootfs; NME's built-in default is eth3);
#   3. start mdnsd (Apple mDNSResponder), then oip-pi-dipo (conn_DigitalIPodOut
#      -> libNmeCarPlay: AirPlay receiver + CarPlayBonjourService), falling back
#      to the unit's own ExecStart if the shipped unit cannot start (its
#      Requires=wayland/mms/firewall cannot hold in the emulator);
#   4. best-effort start of ovip-sys-conn-carplayapplication (GUI shell; its
#      Requires=hfc.service and wayland cannot hold here — recorded, no claim);
#   5. settle, then report listeners, processes, D-Bus names and the raw
#      dipo log so the host can tell "advertised" from "NME refused the iface".
#
# Markers (grep-able, host driver waits on them):
#   CWH_BEGIN / CWH_STEP / CWH_* evidence lines / CWH_READY / CWH_DONE
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

RUNDIR=/run/carplay-wireless
say() { echo "CWH $*"; }

mkdir -p "$RUNDIR" 2>/dev/null
echo "CWH_BEGIN pid=$$"

# ------------------------------------------------------------------ 0. env
if [ -d /run/systemd/system ] && [ "$(cat /proc/1/comm 2>/dev/null)" = "systemd" ]; then
    say "STEP env systemd=1 pid1=$(cat /proc/1/comm 2>/dev/null)"
else
    say "STEP env systemd=0 pid1=$(cat /proc/1/comm 2>/dev/null) (harness expects the stock-systemd lane)"
fi
if [ -e /sys/class/net/eth0 ]; then
    say "NET eth0_present=1 addr=$(ifconfig eth0 2>/dev/null | sed -n 's/.*inet addr:\([0-9.]*\).*/\1/p' | head -n 1)"
else
    say "NET eth0_present=0"
fi

# ------------------------------------------------------- 1. unmask mdnsd
# The mask is a symlink to /dev/null in the RAM copy of /etc/systemd/system
# (stage.sh bind-mounts it); removing it writes only to tmpfs.
for p in /etc/systemd/system/mdnsd.service /run/systemd/system/mdnsd.service; do
    if [ -L "$p" ]; then
        tgt=$(readlink "$p" 2>/dev/null)
        if [ "$tgt" = "/dev/null" ]; then
            rm -f "$p" && say "STEP unmask path=$p result=removed"
        else
            say "STEP unmask path=$p result=not-a-mask target=$tgt"
        fi
    fi
done
systemctl daemon-reload 2>/dev/null || true

# ------------------------------------------- 2. /etc/airplay.conf -> eth0
# NME reads /etc/airplay.conf (literal in libNmeCarPlay.so). Its built-in
# default transport is eth3, which does not exist here. /etc is READ-ONLY in
# this lane and the file is absent, so pointing NME at eth0 is the only hard
# part. Two rules learned the hard way (run-1):
#   * busybox ash treats a redirection error on the special builtin ':' as
#     FATAL - ": > /etc/airplay.conf" on a read-only /etc killed the whole
#     harness before mdnsd/dipo/capture. Every write here is therefore wrapped
#     in a subshell and guarded.
#   * the run must always continue to the capture, even with no conf at all:
#     the shipped stack's Bonjour registration is still measurable without it.
conf_state=absent
[ -e /etc/airplay.conf ] && conf_state=present
say "STEP airplay_conf state=$conf_state etc_writable=$([ -w /etc ] && echo 1 || echo 0)"
cat > /run/airplay.conf <<'EOF'
# carplay-wireless harness: NME wifi transport on the emulated ethernet.
# Slash-key namespace taken from libNmeBaseClasses.so defaults.
CarPlay/WifiTransportName=eth0
CarPlay/Bonjour/ZeroconfType=DNSResponder
EOF
airplay_bound=0
if [ "$conf_state" = "present" ]; then
    if mount --bind /run/airplay.conf /etc/airplay.conf 2>/dev/null; then
        airplay_bound=1
        say "AIRPLAY_CONF bind=1 iface=eth0 target=existing"
    else
        say "AIRPLAY_CONF bind=0 note=existing-target-bind-failed"
    fi
else
    created=0
    if [ "${CWH_ALLOW_ROOT_REMOUNT:-0}" = "1" ]; then
        # The lane runs with snapshot=on: QEMU opens the firmware SD image
        # read-only and sends guest writes to a throwaway overlay file, so this
        # cannot write a firmware byte. Recorded either way.
        if mount -o remount,rw / 2>/dev/null; then
            if ( : > /etc/airplay.conf ) 2>/dev/null; then created=1; fi
            mount -o remount,ro / 2>/dev/null
            say "STEP airplay_conf remount_rw=1 created=$created snapshot_backed=1"
        else
            say "STEP airplay_conf remount_rw=0 note=remount-failed"
        fi
    else
        say "STEP airplay_conf remount_rw=skipped note=CWH_ALLOW_ROOT_REMOUNT!=1"
    fi
    if [ "$created" = "1" ] && mount --bind /run/airplay.conf /etc/airplay.conf 2>/dev/null; then
        airplay_bound=1
        say "AIRPLAY_CONF bind=1 iface=eth0 target=created"
    else
        say "AIRPLAY_CONF bind=0 note=no-conf; NME keeps builtin default transport (eth3)"
    fi
fi

# ------------------------------------------------------------ 3. mdnsd
systemctl start mdnsd.service 2>/dev/null
say "UNIT mdnsd.service state=$(systemctl is-active mdnsd.service 2>/dev/null)"
if [ -f /var/run/mdnsd.pid ]; then
    say "MDNSD pid=$(cat /var/run/mdnsd.pid 2>/dev/null)"
fi

# ------------------------------------------------- 4. dipo -> libNmeCarPlay
dipo_state=inactive
systemctl start oip-pi-dipo.service 2>/dev/null
dipo_state=$(systemctl is-active oip-pi-dipo.service 2>/dev/null)
say "UNIT oip-pi-dipo.service state=${dipo_state:-unknown}"
if [ "$dipo_state" != "active" ] && [ "$dipo_state" != "activating" ]; then
    # The shipped unit Requires=mdnsd wayland mms oip-pi-dynamicfirewall
    # iptables; wayland is masked in this lane and the rest are absent in the
    # emulator. Run the unit's own ExecStart directly so the network path can
    # still be observed. This is a runtime action, not a unit/firmware edit.
    say "STEP dipo_unit_failed=1 fallback=direct_exec exec='/usr/bin/conn_DigitalIPodOut debug'"
    ( /usr/bin/conn_DigitalIPodOut debug >"$RUNDIR/dipo.log" 2>&1 & echo $! >"$RUNDIR/dipo.pid" )
    sleep 1
    if [ -s "$RUNDIR/dipo.pid" ]; then
        say "DIPO direct pid=$(cat "$RUNDIR/dipo.pid" 2>/dev/null)"
    fi
fi

# ------------------------------------- 5. CarPlayApplication (GUI, best effort)
systemctl start ovip-sys-conn-carplayapplication.service 2>/dev/null
say "UNIT ovip-sys-conn-carplayapplication.service state=$(systemctl is-active ovip-sys-conn-carplayapplication.service 2>/dev/null)"

# ------------------------------- 6. capture + settle, then report
# The AF_PACKET capture must run while the stack settles, so it starts here and
# is read after the settle window below. cwh_capture is staged by stage.sh via
# /nac-full/helpers -> /tmp/nac; the rootfs has no tcpdump.
CAPTURE_SECS=${CWH_CAPTURE_SECS:-15}
capture_started=0
if [ -x /tmp/nac/cwh_capture ]; then
    /tmp/nac/cwh_capture --iface eth0 --secs "$CAPTURE_SECS" \
        --tcp-portrange 7000 7100 >"$RUNDIR/mdns.cap" 2>&1 &
    capture_started=1
    say "CAPTURE af_packet=1 bin=/tmp/nac/cwh_capture secs=$CAPTURE_SECS out=$RUNDIR/mdns.cap"
else
    say "CAPTURE af_packet=0 note=cwh_capture-not-staged"
fi

sleep 20

say "PROCS $(ps 2>/dev/null | grep -E 'conn_DigitalIPodOut|mdnsd|CarPlayApplication' | grep -v grep | tr '\n' '|')"

if command -v netstat >/dev/null 2>&1; then
    say "LISTEN_BEGIN"
    netstat -lnup 2>/dev/null | grep -E ':5353|:7000|udp|tcp' | head -n 20
    say "LISTEN_END"
elif command -v ss >/dev/null 2>&1; then
    say "LISTEN_BEGIN"
    ss -lnup 2>/dev/null | head -n 20
    say "LISTEN_END"
else
    say "LISTEN_UNAVAILABLE no=netstat,ss"
fi

names=$(dbus-send --system --print-reply --reply-timeout=3000 \
    --dest=org.freedesktop.DBus /org/freedesktop/DBus \
    org.freedesktop.DBus.ListNames 2>/dev/null |
    grep -oE 'com\.contiautomotive\.cedc|com\.ovip\.carplay\.CarPlayQtService' | sort -u | tr '\n' ',')
if [ -n "$names" ]; then
    say "DBUS_NAMES $names"
else
    say "DBUS_NAMES none"
fi

# ------------------------------------------------ 6b. mDNS membership + wire
# Authoritative readout of the guest itself. The host CANNOT reach the guest's
# UDP/5353: slirp forwards TCP hostfwd only and rejects udp hostfwd, so "no
# answer from the host" is never evidence about the shipped stack. These dumps
# are: membership lines are what mdnsd added to 224.0.0.251, and mdns.cap is
# the raw wire seen between the shipped stack and mdnsd.
if [ -e /proc/net/igmp ]; then
    say "MDNS_MEMBERSHIP_BEGIN"
    grep -E '224\.0\.0\.251' /proc/net/igmp 2>/dev/null | head -n 5 || true
    say "MDNS_MEMBERSHIP_END"
else
    say "MDNS_MEMBERSHIP na=1 note=/proc/net/igmp-absent"
fi

# Listeners over /proc/net/tcp* (no ss/netstat dependency): :5353 and 7000-7100.
say "SOCK_BEGIN"
for proto in tcp tcp6 udp udp6; do
    [ -r "/proc/net/$proto" ] || continue
    awk -v P="$proto" 'NR>1 {
        split($2, a, ":");
        port = strtonum("0x" a[2]);
        if (port == 5353 || (port >= 7000 && port <= 7100))
            printf "%s %s state=%s\n", P, a[2], $4;
    }' "/proc/net/$proto" 2>/dev/null | head -n 10
done
say "SOCK_END"

if [ "$capture_started" = "1" ]; then
    # The capture sleeps CAPTURE_SECS; give it that long, then report it whole.
    sleep "$CAPTURE_SECS"
    say "CAPTURE_RESULT_BEGIN"
    cat "$RUNDIR/mdns.cap" 2>/dev/null | head -n 40
    say "CAPTURE_RESULT_END"
fi

if [ -f "$RUNDIR/dipo.log" ]; then
    # The first lines are where DIPO says whether it even got past its
    # libraries and the Cinemo handler; the tail alone can hide that.
    say "DIPO_HEAD_BEGIN lines=12"
    head -n 12 "$RUNDIR/dipo.log" 2>/dev/null
    say "DIPO_HEAD_END"
    say "DIPO_LOG_BEGIN lines=40"
    tail -n 40 "$RUNDIR/dipo.log" 2>/dev/null
    say "DIPO_LOG_END"
    say "DIPO_SIZE bytes=$(wc -c <"$RUNDIR/dipo.log" 2>/dev/null | tr -d ' ')"
else
    say "DIPO_SIZE bytes=0 note=no-log-file"
fi

if [ -d /run/systemd/system ]; then
    say "JOURNAL_BEGIN"
    journalctl -u mdnsd.service -u oip-pi-dipo.service -n 20 --no-pager 2>/dev/null |
        tail -n 25
    say "JOURNAL_END"
fi

say "READY iface=eth0 guestside=1 radio=absent claim=none"
say "DONE"
exit 0
