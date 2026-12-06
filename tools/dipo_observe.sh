#!/bin/sh
# dipo_observe.sh - observe the DIPO / CarPlay / persistence D-Bus names and
# the mDNS socket state of one guest, in one gated boot. OFFLINE-SAFE: it never
# starts QEMU unless it is given an explicit `GO slot=<n>`.
#
# What it observes (all readings are taken INSIDE the guest)
# ----------------------------------------------------------
# Well-known system-bus names (the emulator runs one dbus-daemon on
# /run/dbus/system_bus_socket and points DBUS_SYSTEM/SESSION at it):
#   com.contiautomotive.cedc            DIPO service (conn_DigitalIPodOut),
#                                       object /com/contiautomotive/cedc,
#                                       ifaces .System/.ServiceControl/
#                                       .CEDevice/.Configuration/
#                                       .ResourceSynchronization
#   com.ovip.carplay.CarPlayQtService   shipped CarPlay app service
#   com.contiautomotive.WIFI.MgrService wifimgr
#   org.genivi.persistence.admin        PAS (prerequisite for every PCL read)
#   com.ovip.uifwk                      HMI master (prerequisite for the app)
#   com.contiautomotive.Multimedia      mms (DIPO Requires=)
#
# Bonjour is NOT a D-Bus service: the Apple mDNSResponder (`mdnsd`) has no bus
# name. The script records that negative explicitly and adds process/socket
# diagnostics (mdnsd / conn_DigitalIPodOut / :5353 / 7000-7100) that are
# labelled as NOT D-Bus. `_carplay-ctrl._tcp` / `_airplay._tcp` / `_raop._tcp`
# / `_mfi-config._tcp` live in libNmeCarPlay.so; seeing them on the wire is the
# wireless-harness lane's job, not this observer's.
#
# Output markers (guest console):
#   NAC_DIPO_OBS_BEGIN secs=<n>
#   NAC_DIPO_OBS t=<t> name=<name> owned=<0|1>
#   NAC_DIPO_OBS_END
#   NAC_DIPO_OBS_LIST / NAC_DIPO_OBS_NAME <name>
#   NAC_DIPO_OBS_PROCS / NAC_DIPO_OBS_PROC <ps line>
#   NAC_DIPO_OBS_SOCKETS / NAC_DIPO_OBS_SOCKET <line>
#   NAC_DIPO_OBS_START pid=<n>          (only with --start-dipo)
#
# vehicle_tested=false, installable=false. Snapshot-only boot; nothing persists.
#
# Usage:
#   sh tools/dipo_observe.sh --go slot=1
#   sh tools/dipo_observe.sh --go slot=2 --secs 180 --start-dipo
#   sh tools/dipo_observe.sh --go slot=1 --attach /tmp/nac-visible-XXXX
#   sh tools/dipo_observe.sh                    # prints READY + exact command, no QEMU
#
# Without --go (or NAC_DIPO_GO="slot=<n>") the script exits 3.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)

GO=""
ATTACH=""
SECS=120
START_DIPO=0
EVIDENCE=""

say() { printf '%s\n' "$*"; }
die() { printf 'dipo_observe: %s\n' "$*" >&2; exit 1; }

usage() { sed -n '2,48p' "$0" | sed 's/^# \{0,1\}//'; }

while [ $# -gt 0 ]; do
    case "$1" in
        --go)
            shift
            [ $# -gt 0 ] || die "--go needs slot=<1|2|3>"
            GO=$1
            ;;
        --go=*) GO=${1#--go=} ;;
        --attach)
            shift
            [ $# -gt 0 ] || die "--attach needs a run directory"
            ATTACH=$1
            ;;
        --attach=*) ATTACH=${1#--attach=} ;;
        --secs)
            shift
            [ $# -gt 0 ] || die "--secs needs a number"
            SECS=$1
            ;;
        --secs=*) SECS=${1#--secs=} ;;
        --start-dipo) START_DIPO=1 ;;
        --evidence)
            shift
            [ $# -gt 0 ] || die "--evidence needs a directory"
            EVIDENCE=$1
            ;;
        --evidence=*) EVIDENCE=${1#--evidence=} ;;
        -h|--help) usage; exit 0 ;;
        *) die "unknown argument: $1 (try --help)" ;;
    esac
    shift
done

[ -n "$GO" ] || GO=${NAC_DIPO_GO:-}
case "$SECS" in ''|*[!0-9]*) die "--secs must be an integer" ;; esac

wait_marker() {
    file=$1; pattern=$2; deadline=$3; label=$4
    i=0
    while [ "$i" -lt "$deadline" ]; do
        if [ -f "$file" ] && grep -qE "$pattern" "$file" 2>/dev/null; then
            return 0
        fi
        if [ -n "${DRV_PID:-}" ] && ! kill -0 "$DRV_PID" 2>/dev/null; then
            say "dipo_observe: driver exited while waiting for $label"
            return 1
        fi
        i=$((i+1))
        sleep 1
    done
    say "dipo_observe: timeout waiting for $label ($pattern)"
    return 1
}

mailbox() {
    run=$1; cmd=$2
    tmp="$run/extra.cmd.new.$$"
    printf '%s\n' "$cmd" > "$tmp"
    mv "$tmp" "$run/extra.cmd"
}

# One line: the name poll loop. 6 names every 5 s keeps the console block
# bounded (SECS/5 * 6 lines).
guest_observe_cmd() {
    cat <<EOS
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket; echo NAC_DIPO_OBS_BEGIN secs=$SECS; t=0; while [ \$t -lt $SECS ]; do for n in com.contiautomotive.cedc com.ovip.carplay.CarPlayQtService com.contiautomotive.WIFI.MgrService org.genivi.persistence.admin com.ovip.uifwk com.contiautomotive.Multimedia; do o=\$(/usr/bin/dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:\$n 2>/dev/null | tail -1); case "\$o" in *true*) v=1;; *) v=0;; esac; echo "NAC_DIPO_OBS t=\$t name=\$n owned=\$v"; done; t=\$((t+5)); sleep 5; done; echo NAC_DIPO_OBS_END
EOS
}

# Second line: bus inventory + non-D-Bus diagnostics, sent only after the loop
# ended (the mailbox shell is synchronous, so this cannot interleave).
guest_inventory_cmd() {
    cat <<'EOS'
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket; echo NAC_DIPO_OBS_LIST; /usr/bin/dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>/dev/null | grep -oE '"[^"]+"' | grep -E 'cedc|arPlay|carplay|WIFI|persistence|uifwk|Multimedia' | sed 's/^/NAC_DIPO_OBS_NAME /'; echo NAC_DIPO_OBS_PROCS; ps 2>/dev/null | grep -E 'conn_DigitalIPodOut|mdnsd|CarPlayApplication' | grep -v grep | sed 's/^/NAC_DIPO_OBS_PROC /'; echo NAC_DIPO_OBS_SOCKETS; grep -E ':14E9|:1B[5-9A-F]' /proc/net/udp /proc/net/tcp 2>/dev/null | sed 's/^/NAC_DIPO_OBS_SOCKET /'; echo NAC_DIPO_OBS_DONE
EOS
}

guest_start_dipo_cmd() {
    cat <<'EOS'
mkdir -p /tmp/nac-observe; /usr/bin/conn_DigitalIPodOut debug >/tmp/nac-observe/dipo.log 2>&1 & echo NAC_DIPO_OBS_START pid=$!
EOS
}

if [ -z "$GO" ]; then
    slot=${NAC_QEMU_SLOT_PREF:-1}
    cat <<EOF
READY P5a dipo-observe cmd=NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=$slot NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_APP_SERVICES=1 sh tools/dipo_observe.sh --go slot=$slot --secs $SECS eta=10
dipo_observe: NO GO -- not starting QEMU.
The only command this script will run after an explicit GO slot=<n> is:
  NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \\
  NAC_RT_APP_SERVICES=1 sh tools/qemu_gate.sh python3 -u tools/run_visible_emu.py \\
     --mode combined --console-commands --headless --skip-build --run-dir <evidence>/run-slot<n>
Observed names: com.contiautomotive.cedc, com.ovip.carplay.CarPlayQtService,
  com.contiautomotive.WIFI.MgrService, org.genivi.persistence.admin,
  com.ovip.uifwk, com.contiautomotive.Multimedia.
EOF
    exit 3
fi

slot=${GO#slot=}
case "$slot" in 1|2|3) ;; *) die "GO must be slot=1|2|3, got: $GO" ;; esac

if [ -z "$EVIDENCE" ]; then
    stamp=$(date -u +%Y%m%dT%H%M%SZ)
    EVIDENCE="$ROOT/evidence/dipo-observe-2026-12-06/run-slot$slot-$stamp"
fi
mkdir -p "$EVIDENCE"

[ -f "$ROOT/emulator-rt/images/rt.cpio.gz" ] \
    || die "no emulator-rt/images/rt.cpio.gz; build first: NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py"

DRV_PID=""
cleanup() {
    if [ -n "$DRV_PID" ] && kill -0 "$DRV_PID" 2>/dev/null; then
        kill -TERM "$DRV_PID" 2>/dev/null || true
    fi
}
trap cleanup INT TERM

if [ -n "$ATTACH" ]; then
    [ -f "$ATTACH/console.log" ] || die "--attach dir has no console.log: $ATTACH"
    RUN_DIR=$ATTACH
    say "dipo_observe: attaching to $RUN_DIR (no new boot)"
else
    if ls -d /tmp/nac-qemu-gate.lock* >/dev/null 2>&1; then
        die "a gate lock exists; refusing to add a guest (use --attach if this is your run)"
    fi
    RUN_DIR="$EVIDENCE/run-slot$slot"
    mkdir -p "$RUN_DIR"
    say "dipo_observe: booting slot $slot via tools/qemu_gate.sh"
    (
        cd "$ROOT" || exit 1
        NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF="$slot" \
        NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
        NAC_RT_APP_SERVICES=1 NAC_RT_SKIP_BUILD=1 \
        sh tools/qemu_gate.sh python3 -u tools/run_visible_emu.py \
            --mode combined --console-commands --headless --skip-build \
            --run-dir "$RUN_DIR"
    ) >"$EVIDENCE/driver.out" 2>&1 &
    DRV_PID=$!
fi

CONSOLE="$RUN_DIR/console.log"
if ! wait_marker "$CONSOLE" 'NAC_RT_COMBINED_CAROUSEL_READY|NAC_RT_PERSIST_START persadm|NAC_MASTER_START_FAILED' 600 guest-ready; then
    say "dipo_observe: NO-CLAIM (guest never reached a usable marker)"
    [ -f "$CONSOLE" ] && cp "$CONSOLE" "$EVIDENCE/console-snapshot.log" 2>/dev/null || true
    exit 4
fi

if [ "$START_DIPO" = 1 ]; then
    say "dipo_observe: starting the shipped DIPO service (/usr/bin/conn_DigitalIPodOut debug)"
    mailbox "$RUN_DIR" "$(guest_start_dipo_cmd)"
    wait_marker "$CONSOLE" 'NAC_DIPO_OBS_START pid=' 30 dipo-start || true
    sleep 5
fi

say "dipo_observe: polling D-Bus names for ${SECS}s"
mailbox "$RUN_DIR" "$(guest_observe_cmd)"
wait_marker "$CONSOLE" 'NAC_DIPO_OBS_END' $((SECS + 120)) observe-end || true

mailbox "$RUN_DIR" "$(guest_inventory_cmd)"
VERDICT=no-claim
if wait_marker "$CONSOLE" 'NAC_DIPO_OBS_DONE' 120 observe-done; then
    VERDICT=observed
fi

mailbox "$RUN_DIR" 'sync; poweroff -f' 2>/dev/null || true
i=0
while [ -n "$DRV_PID" ] && kill -0 "$DRV_PID" 2>/dev/null && [ "$i" -lt 60 ]; do
    i=$((i+1)); sleep 1
done
if [ -n "$DRV_PID" ] && kill -0 "$DRV_PID" 2>/dev/null; then
    say "dipo_observe: poweroff did not end the guest; terminating the driver"
    kill -TERM "$DRV_PID" 2>/dev/null || true
    wait "$DRV_PID" 2>/dev/null || true
fi

{
    printf 'host_class=owner-mac qemu=%s slot=%s secs=%s\n' \
        "$(qemu-system-arm --version 2>/dev/null | head -1 | awk '{print $4}')" "$slot" "$SECS"
    printf 'verdict=%s\n' "$VERDICT"
    if [ -f "$CONSOLE" ]; then
        grep -E 'NAC_DIPO_OBS' "$CONSOLE" || true
    fi
} > "$EVIDENCE/summary.txt" 2>&1

say "dipo_observe: evidence $EVIDENCE (verdict=$VERDICT)"
grep -E 'NAC_DIPO_OBS_(BEGIN|END|NAME|PROC|SOCKET|DONE|START)' "$EVIDENCE/summary.txt" || true
[ "$VERDICT" = observed ] || exit 5
exit 0
