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
#   1. confirm the RAM-staged receiver configuration;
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
# CWH DONE marks completion. CWH READY marks observed prerequisites only.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

RUNDIR=/run/carplay-wireless
say() { echo "CWH $*"; }

unit_diagnostics() (
    unit=$1
    props=$(timeout -t 3 systemctl show "$unit" -p LoadState -p ActiveState \
        -p SubState -p Result -p MainPID -p ExecMainCode -p ExecMainStatus 2>&1)
    say "UNIT_SHOW $unit rc=$?"
    printf '%s\n' "$props" | head -n 8 | cut -c 1-240 | while IFS= read -r line; do
        [ -z "$line" ] || say "UNIT_PROPERTY $unit $line"
    done
    journal=$(timeout -t 3 journalctl -b -u "$unit" -n 6 --no-pager 2>&1)
    say "UNIT_JOURNAL_STATUS $unit rc=$?"
    printf '%s\n' "$journal" | head -n 8 | cut -c 1-240 | while IFS= read -r line; do
        [ -z "$line" ] || say "UNIT_JOURNAL $unit $line"
    done
)

eth0_address() {
    ifconfig eth0 2>/dev/null | sed -n 's/.*inet addr:\([0-9.]*\).*/\1/p' | head -n 1
}

mkdir -p "$RUNDIR" 2>/dev/null
echo "CWH_BEGIN pid=$$"

# ------------------------------------------------------------------ 0. env
if [ -d /run/systemd/system ] && [ "$(cat /proc/1/comm 2>/dev/null)" = "systemd" ]; then
    say "STEP env systemd=1 pid1=$(cat /proc/1/comm 2>/dev/null)"
else
    say "STEP env systemd=0 pid1=$(cat /proc/1/comm 2>/dev/null) (harness expects the stock-systemd lane)"
fi
if [ -e /sys/class/net/eth0 ]; then
    say "NET eth0_present=1 addr=$(eth0_address)"
else
    say "NET eth0_present=0"
fi

# ------------------------------------------- 2. /etc/airplay.conf -> eth0
# The early stage mounts the RAM copy before systemd starts. Compare what
# the receiver will read to the staged config; missing evidence stays false.
airplay_bound=0
if cmp -s /run/nac-airplay.conf /etc/airplay.conf &&
    grep -q '^CarPlay/WifiTransportName=eth0$' /etc/airplay.conf; then
    airplay_bound=1
    say "AIRPLAY_CONF bind=1 iface=eth0 target=staged"
else
    sha256sum /run/nac-airplay.conf /etc/airplay.conf 2>&1
    say "AIRPLAY_CONF bind=0 note=ram-config-unverified"
fi

# Include startup announcements in the observation window.
CAPTURE_SECS=${CWH_CAPTURE_SECS:-15}
capture_started=0
if grep -qw 'nac[.]interactive=1' /proc/cmdline; then
    say "CAPTURE af_packet=0 note=interactive-boot"
elif [ -x /tmp/nac/cwh_capture ]; then
    # Record the exit code alongside output. No wait on the background job:
    # a missing exit line at the existing readout means completion is unknown.
    (
        /tmp/nac/cwh_capture --iface eth0 --secs "$CAPTURE_SECS" --tcp-portrange 7000 7100
        printf '\nCAPTURE_EXIT pid=%s rc=%s\n' "$$" "$?"
    ) >"$RUNDIR/mdns.cap" 2>&1 &
    capture_started=1
    say "CAPTURE af_packet=1 bin=/tmp/nac/cwh_capture secs=$CAPTURE_SECS out=$RUNDIR/mdns.cap"
else
    say "CAPTURE af_packet=0 note=cwh_capture-not-staged"
    say "CAPTURE_STATUS state=not-staged"
fi

# ------------------------------------------------------------ 3. mdnsd
systemctl start mdnsd.service 2>/dev/null
say "UNIT_START mdnsd.service rc=$?"
say "UNIT mdnsd.service state=$(systemctl is-active mdnsd.service 2>/dev/null)"
unit_diagnostics mdnsd.service
if [ -f /var/run/mdnsd.pid ]; then
    say "MDNSD pid=$(cat /var/run/mdnsd.pid 2>/dev/null)"
fi

# ------------------------------------------------- 4. dipo -> libNmeCarPlay
dipo_state=inactive
systemctl start oip-pi-dipo.service 2>/dev/null
say "UNIT_START oip-pi-dipo.service rc=$?"
dipo_state=$(systemctl is-active oip-pi-dipo.service 2>/dev/null)
say "UNIT oip-pi-dipo.service state=${dipo_state:-unknown}"
unit_diagnostics oip-pi-dipo.service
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
say "UNIT_START ovip-sys-conn-carplayapplication.service rc=$?"
say "UNIT ovip-sys-conn-carplayapplication.service state=$(systemctl is-active ovip-sys-conn-carplayapplication.service 2>/dev/null)"
unit_diagnostics ovip-sys-conn-carplayapplication.service

sleep 20

say "PROCS $(ps 2>/dev/null | grep -E 'conn_DigitalIPodOut|mdnsd|CarPlayApplication' | grep -v grep | tr '\n' '|')"

if command -v netstat >/dev/null 2>&1; then
    say "LISTEN_BEGIN"
    netstat -lntup 2>/dev/null | grep -E ':5353|:7000|udp|tcp' | head -n 20
    say "LISTEN_END"
elif command -v ss >/dev/null 2>&1; then
    say "LISTEN_BEGIN"
    ss -lntup 2>/dev/null | head -n 20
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
    # Linux prints the group as a native-endian word on little-endian ARM.
    awk '/^[0-9]/ { iface=$2 } toupper($1)=="FB0000E0" { print iface, $0 }' /proc/net/igmp 2>/dev/null | head -n 5 || true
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
        # Fixed-width hex avoids the GNU-only strtonum extension.
        port = toupper(a[2]);
        if (port == "14E9" || (port >= "1B58" && port <= "1BBC"))
            printf "%s %s state=%s\n", P, a[2], $4;
    }' "/proc/net/$proto" 2>/dev/null | head -n 10
done
say "SOCK_END"

if [ "$capture_started" = "1" ]; then
    # Keep the existing readout timing. The COUNT footer can be beyond head.
    sleep "$CAPTURE_SECS"
    capture_rc=$(sed -n "s/^CAPTURE_EXIT pid=$$ rc=\([0-9][0-9]*\)$/\1/p" \
        "$RUNDIR/mdns.cap" 2>/dev/null | tail -n 1)
    say "CAPTURE_RESULT_BEGIN"
    head -n 40 "$RUNDIR/mdns.cap" 2>/dev/null
    grep -E '^(COUNT|CAPTURE_ERROR) ' "$RUNDIR/mdns.cap" 2>/dev/null | tail -n 4 |
        while IFS= read -r line; do say "$line"; done
    say "CAPTURE_RESULT_END"
    case "$capture_rc" in
        0) say "CAPTURE_STATUS state=complete rc=0" ;;
        '') say "CAPTURE_STATUS state=not-finished" ;;
        *) say "CAPTURE_STATUS state=failed rc=$capture_rc" ;;
    esac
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

# Recheck after the settle window; start requests and a direct DIPO PID are
# not evidence the shipped units are still active. A successful config bind
# does not prove the receiver read it, opened a socket or advertised anything.
mdnsd_final=$(timeout -t 3 systemctl is-active mdnsd.service 2>/dev/null)
mdnsd_rc=$?
dipo_final=$(timeout -t 3 systemctl is-active oip-pi-dipo.service 2>/dev/null)
dipo_rc=$?
eth0_addr=
[ ! -e /sys/class/net/eth0 ] || eth0_addr=$(eth0_address)
say "PREREQUISITES mdnsd=${mdnsd_final:-unknown} mdnsd_rc=$mdnsd_rc dipo=${dipo_final:-unknown} dipo_rc=$dipo_rc eth0_addr=${eth0_addr:-none} airplay_conf_bind=$airplay_bound"
if [ "$mdnsd_rc:$mdnsd_final" = "0:active" ] && [ "$dipo_rc:$dipo_final" = "0:active" ] &&
    [ -n "$eth0_addr" ] && [ "$eth0_addr" != "0.0.0.0" ] &&
    [ "$airplay_bound" = "1" ]; then
    say "READY iface=eth0 guestside=1 radio=absent claim=none prerequisites=1"
fi
say "DONE"
exit 0
