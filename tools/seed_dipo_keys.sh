#!/bin/sh
# seed_dipo_keys.sh - write the DIPO/CarPlay wireless gate keys through the
# REAL persistence client, in one gated boot. OFFLINE-SAFE: this script never
# starts QEMU unless it is given an explicit `GO slot=<n>`.
#
# Why this exists
# ---------------
# The shipped `CarPlayApplication` evaluates its gate once per process:
#
#   CCarPlayDiagnosis::onStartApplication            (libCarPlayAL.so.1.0.0)
#    -> readCarPlayAvailability()            @0x37d869f0
#       -> appFwk_scGetFeatureCapValue("DIPO", 0)
#            -> scGetFeatureCapValue()       @0x37956828 (libSystemConfiguration.so)
#               -> pclKeyReadData(0, "ERG_OVIP_LOADING_SETUP_VARIANTS", ..., 10)
#               -> bit 4 of byte 2 of that 10-byte value (table @0x379644fc)
#    -> readCarPlayAvailabilityKeyFromPersistency()  @0x37d8630c
#       -> readSingleByteKeyFromPCL(0, "ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000")
#          -> pclKeyGetSize/pclKeyReadData (ldbid 0)
#    -> this[8] = (cap == 1 && byte != 0)
#
# Both reads use ldbid 0, which resolves to
#   /Data/mnt-wt/<app>/shared_public/resource-table-cfg.itz
# (format string @0x3563e60c in libpersistence_client_library.so.7). PCL
# refuses to create a *non-0xff* resource that the RCT does not declare
# ("resource not in PRCT - not allowed to create shared resource", -1001), so
# this script first installs a generated RCT row for both keys, then writes
# the payload with the shipped libNacPclSeed.so (pclKeyWriteData, ldpid 0).
#
# Data honesty
# ------------
# The RCT row + the two values are an EMULATOR FIXTURE, not car data:
#   * ERG_OVIP_LOADING_SETUP_VARIANTS is not in any shipped factory document;
#     only bit 4 of byte 2 (DIPO) is asserted, every other bit is 0 because the
#     real unit's remaining bits are unknown.
#   * ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 ships `00`; this fixture writes `01`.
# Nothing here is a claim that the unit's keys are, or should be, these values.
#
# vehicle_tested=false, installable=false. Snapshot-only boot; the write lands
# in the QEMU overlay and dies with it.
#
# Usage (offline prep, no QEMU):
#   sh tools/seed_dipo_keys.sh --prepare
#   python3 tools/prepare_rt.py          # packs the fixture into rt.cpio.gz
#
# Gated run (ONLY after the orchestrator's explicit `GO slot=<n>`):
#   sh tools/seed_dipo_keys.sh --go slot=1
#   sh tools/seed_dipo_keys.sh --go slot=2 --start-app
#   sh tools/seed_dipo_keys.sh --go slot=1 --attach /tmp/nac-visible-XXXX
#
# Without --go (or NAC_DIPO_GO="slot=<n>") the script prints the exact READY
# line + command and exits 3. It never takes a slot on its own.
#
# Markers (guest console): NAC_DIPO_SEED_RCT, NAC_DIPO_SEED_PERSADMIN,
# NAC_PCL_SEED_INIT/WRITE/READ/DONE, NAC_DIPO_SEED_END, optionally
# NAC_DIPO_APP_LAUNCH/NAC_DIPO_APP_PID.
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
ASSETS="$ROOT/emulator-rt/guest/assets"
RCT="$ASSETS/rct-dipo-carplay.itz"
KEYS="$ASSETS/pcl-carplay-dipo.txt"
APP_ID="ovip-sys-conn-carplay"
DIPO_KEY="ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000"
CAP_KEY="ERG_OVIP_LOADING_SETUP_VARIANTS"
# DIPO cap = bit 4 of byte 2 -> 0x10 in the third byte of the 10-byte value.
CAP_HEX="00001000000000000000"

MODE=run
GO=""
ATTACH=""
START_APP=0
EVIDENCE=""

say() { printf '%s\n' "$*"; }
die() { printf 'seed_dipo_keys: %s\n' "$*" >&2; exit 1; }

usage() {
    sed -n '2,52p' "$0" | sed 's/^# \{0,1\}//'
}

while [ $# -gt 0 ]; do
    case "$1" in
        --prepare) MODE=prepare ;;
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
        --start-app) START_APP=1 ;;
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

# ---------------------------------------------------------------- prepare ----
prepare() {
    [ -f "$ROOT/tools/make_rct_fixture.py" ] || die "missing tools/make_rct_fixture.py"
    mkdir -p "$ASSETS"
    python3 "$ROOT/tools/make_rct_fixture.py" \
        --out "$RCT" \
        --app "$APP_ID" \
        --data "$DIPO_KEY=00" \
        --data "$CAP_KEY=$CAP_HEX"
    # One KEY<TAB><hex> line per value; libNacPclSeed.so writes each with
    # pclKeyWriteData(0, key, 0, 0, data, len) and reads it back.
    {
        printf '%s\t%s\n' "$CAP_KEY" "$CAP_HEX"
        printf '%s\t01\n' "$DIPO_KEY"
    } > "$KEYS"
    say "seed_dipo_keys: generated"
    say "  $RCT"
    say "  $KEYS"
    say "Both are EMULATOR FIXTURES (only DIPO asserted; not car data)."
    say "Now build the guest image (expensive; <=2 guests, never at the 3-guest ceiling):"
    say "  NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py"
    exit 0
}

# ---------------------------------------------------------------- helpers ----
gate_busy() {
    # Any live gate lock is another lane's slot. Refuse to add a guest unless
    # the caller explicitly attached to a run dir.
    ls -d /tmp/nac-qemu-gate.lock* >/dev/null 2>&1
}

wait_marker() {
    file=$1; pattern=$2; deadline=$3; label=$4
    i=0
    while [ "$i" -lt "$deadline" ]; do
        if [ -f "$file" ] && grep -qE "$pattern" "$file" 2>/dev/null; then
            return 0
        fi
        if [ -n "${DRV_PID:-}" ] && ! kill -0 "$DRV_PID" 2>/dev/null; then
            say "seed_dipo_keys: driver exited while waiting for $label"
            return 1
        fi
        i=$((i+1))
        sleep 1
    done
    say "seed_dipo_keys: timeout waiting for $label ($pattern)"
    return 1
}

mailbox() {
    run=$1; cmd=$2
    tmp="$run/extra.cmd.new.$$"
    printf '%s\n' "$cmd" > "$tmp"
    mv "$tmp" "$run/extra.cmd"
}

# -------------------------------------------------------------- guest cmd ----
# Single line: < 1015 serial bytes after qemu_rt3 wraps it in
# `chroot /mnt/root /bin/sh -c '<cmd>'`.
guest_seed_cmd() {
    cat <<'EOS'
export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket; [ -f /tmp/nac/assets/rct-dipo-carplay.itz ] || { echo NAC_DIPO_SEED_ABORT reason=no_rct_asset; exit 3; }; s=/Data/mnt-wt/ovip-sys-conn-carplay/shared_public; mkdir -p $s; cp /tmp/nac/assets/rct-dipo-carplay.itz $s/resource-table-cfg.itz; echo NAC_DIPO_SEED_RCT app=ovip-sys-conn-carplay; i=0; while [ $i -lt 90 ]; do /usr/bin/dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:org.genivi.persistence.admin 2>/dev/null | grep -q true && break; i=$((i+1)); sleep 1; done; echo "NAC_DIPO_SEED_PERSADMIN wait=$i"; [ $i -lt 90 ] || { echo NAC_DIPO_SEED_ABORT reason=no_persadmin; exit 3; }; LD_PRELOAD=/tmp/nac/libNacPclSeed.so NAC_PCL_SEED_APP=ovip-sys-conn-carplay NAC_PCL_SEED_FILE=/tmp/nac/assets/pcl-carplay-dipo.txt NAC_PCL_SEED_READBACK=1 /bin/busybox sleep 2; echo NAC_DIPO_SEED_END
EOS
}

guest_app_cmd() {
    cat <<'EOS'
echo NAC_DIPO_APP_LAUNCH; /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform offscreen >/tmp/nac-dipo-capp.log 2>&1 & echo NAC_DIPO_APP_PID=$!
EOS
}

# ------------------------------------------------------------------- main ----
[ "$MODE" = prepare ] && prepare

if [ -z "$GO" ]; then
    [ -f "$RCT" ] && [ -f "$KEYS" ] || say "PREPARE FIRST: sh tools/seed_dipo_keys.sh --prepare"
    slot=${NAC_QEMU_SLOT_PREF:-1}
    cat <<EOF
READY P5a dipo-seed cmd=NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=$slot NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_UNITS=$APP_ID sh tools/seed_dipo_keys.sh --go slot=$slot eta=8
seed_dipo_keys: NO GO -- not starting QEMU.
The only command this script will run after an explicit GO slot=<n> is:
  NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n> NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \\
  NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_UNITS=$APP_ID \\
  sh tools/qemu_gate.sh python3 -u tools/run_visible_emu.py \\
     --mode combined --console-commands --headless --skip-build --run-dir <evidence>/run-slot<n>
Guest side waits for org.genivi.persistence.admin, then pclKeyWriteData for:
  $CAP_KEY = $CAP_HEX   (DIPO = byte 2 bit 4)
  $DIPO_KEY = 01
EOF
    exit 3
fi

slot=${GO#slot=}
case "$slot" in 1|2|3) ;; *) die "GO must be slot=1|2|3, got: $GO" ;; esac

[ -f "$RCT" ] || die "missing $RCT; run: sh tools/seed_dipo_keys.sh --prepare"
[ -f "$KEYS" ] || die "missing $KEYS; run: sh tools/seed_dipo_keys.sh --prepare"

if [ -z "$EVIDENCE" ]; then
    stamp=$(date -u +%Y%m%dT%H%M%SZ)
    EVIDENCE="$ROOT/evidence/dipo-seed-2026-12-06/run-slot$slot-$stamp"
fi
mkdir -p "$EVIDENCE"

[ -f "$ROOT/emulator-rt/images/rt.cpio.gz" ] \
    || die "no emulator-rt/images/rt.cpio.gz; build first: NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py"
# A stale image will not contain the fixture; the guest would abort with
# NAC_DIPO_SEED_ABORT reason=no_rct_asset. Fail early instead.
if [ "$RCT" -nt "$ROOT/emulator-rt/images/rt.cpio.gz" ]; then
    die "guest image is older than the fixture; rebuild: NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py"
fi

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
    say "seed_dipo_keys: attaching to $RUN_DIR (no new boot)"
else
    gate_busy && die "a gate lock exists; refusing to add a guest (use --attach if this is your run)"
    RUN_DIR="$EVIDENCE/run-slot$slot"
    mkdir -p "$RUN_DIR"
    say "seed_dipo_keys: booting slot $slot via tools/qemu_gate.sh"
    (
        cd "$ROOT" || exit 1
        NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF="$slot" \
        NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
        NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 \
        NAC_RT_SEED_RCT_UNITS="$APP_ID" NAC_RT_SKIP_BUILD=1 \
        sh tools/qemu_gate.sh python3 -u tools/run_visible_emu.py \
            --mode combined --console-commands --headless --skip-build \
            --run-dir "$RUN_DIR"
    ) >"$EVIDENCE/driver.out" 2>&1 &
    DRV_PID=$!
fi

CONSOLE="$RUN_DIR/console.log"
# The combined lane prints NAC_RT_COMBINED_CAROUSEL_READY once the shipped HMI
# has a frame; PAS is started before the master (app_services), so the guest
# wait for org.genivi.persistence.admin will normally already be satisfied.
if ! wait_marker "$CONSOLE" 'NAC_RT_COMBINED_CAROUSEL_READY|NAC_RT_PERSIST_START persadm|NAC_MASTER_START_FAILED' 600 guest-ready; then
    say "seed_dipo_keys: NO-CLAIM (guest never reached a usable marker)"
    [ -f "$CONSOLE" ] && cp "$CONSOLE" "$EVIDENCE/console-snapshot.log" 2>/dev/null || true
    exit 4
fi

say "seed_dipo_keys: posting the guest seed command"
mailbox "$RUN_DIR" "$(guest_seed_cmd)"

VERDICT=no-claim
if wait_marker "$CONSOLE" 'NAC_PCL_SEED_DONE|NAC_DIPO_SEED_ABORT' 180 seed-done; then
    if grep -qE 'NAC_PCL_SEED_DONE app=.* ok=2 fail=0' "$CONSOLE" 2>/dev/null; then
        VERDICT=seed-stored
        say "seed_dipo_keys: PCL write + readback OK (seed-stored; not a CarPlay claim)"
    else
        say "seed_dipo_keys: NO-CLAIM (seed ran but ok/fail does not match 2/0)"
    fi
else
    say "seed_dipo_keys: NO-CLAIM (seed markers absent; see console)"
fi

if [ "$START_APP" = 1 ]; then
    say "seed_dipo_keys: starting the shipped CarPlayApplication (gate read once)"
    mailbox "$RUN_DIR" "$(guest_app_cmd)"
    wait_marker "$CONSOLE" 'NAC_DIPO_APP_PID=' 60 app-launch || true
    sleep 25
fi

# Stop the guest cleanly; the gate releases the slot when the child exits.
mailbox "$RUN_DIR" 'sync; poweroff -f' 2>/dev/null || true
i=0
while [ -n "$DRV_PID" ] && kill -0 "$DRV_PID" 2>/dev/null && [ "$i" -lt 60 ]; do
    i=$((i+1)); sleep 1
done
if [ -n "$DRV_PID" ] && kill -0 "$DRV_PID" 2>/dev/null; then
    say "seed_dipo_keys: poweroff did not end the guest; terminating the driver"
    kill -TERM "$DRV_PID" 2>/dev/null || true
    wait "$DRV_PID" 2>/dev/null || true
fi

{
    printf 'host_class=owner-mac qemu=%s slot=%s\n' \
        "$(qemu-system-arm --version 2>/dev/null | head -1 | awk '{print $4}')" "$slot"
    printf 'app_id=%s\n' "$APP_ID"
    printf 'rct=%s sha256=%s\n' "$RCT" "$(shasum -a 256 "$RCT" 2>/dev/null | awk '{print $1}')"
    printf 'keys=%s\n' "$KEYS"
    printf 'verdict=%s\n' "$VERDICT"
    if [ -f "$CONSOLE" ]; then
        grep -E 'NAC_DIPO_SEED|NAC_PCL_SEED|NAC_DIPO_APP' "$CONSOLE" || true
    fi
} > "$EVIDENCE/summary.txt" 2>&1

say "seed_dipo_keys: evidence $EVIDENCE (verdict=$VERDICT)"
grep -E 'NAC_DIPO_SEED|NAC_PCL_SEED|NAC_DIPO_APP' "$EVIDENCE/summary.txt" || true
[ "$VERDICT" = seed-stored ] || exit 5
exit 0
