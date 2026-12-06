#!/bin/sh
# ONE gated post-HOME exit-139 observation for a single app tile.
#
# Purpose (deadline discriminator 1c): capture the exact HMI fault PC/LR/tid
# after the stock HOME input command reaches the shipped carousel slot.  The
# instrumented path is the already-merged one:
#   - NAC_RT_CRASH_PRELOAD=1 preloads libNacCrash.so first in the HMI;
#   - NAC_HOME_VUC=1 delivers the faithful 5-byte vehicle frame
#     0f 01 24 05 01 through CommandManager::commandReceived;
#   - NAC_HOME_TRACE=1 prints the hmi_sig_in / hmi_restart_timer markers.
#
# Fail-closed: a crash PC/LR is observation only.  It is not a HOME pass; only
# a strictly larger counted MenuPopup_GeneralMenuLogic.qml requestShow total
# would pass HOME.
#
# Usage: APP=media SLOT=1 RUN=media-run1 sh run-home139.sh
#
# vehicle_tested=false, installable=false.  QEMU boots with snapshot=on; no
# firmware/QML/shipped byte is written; the slot and QEMU are released.
set -eu

APP=${APP:?set APP=media|apps|settings|drive}
SLOT=${SLOT:?set SLOT=1..10}
RUN=${RUN:-$APP-run1}
cd "$(dirname "$0")/../.."

EV="$PWD/evidence/home-139-2026-12-06/$RUN"
ROOTFS="$PWD/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
DEADLINE=${DEADLINE:-1800}
mkdir -p "$EV"

{
    echo "date=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "branch=$(git rev-parse --abbrev-ref HEAD)"
    echo "head=$(git rev-parse HEAD)"
    echo "app=$APP"
    echo "slot=$SLOT"
    echo "run=$RUN"
    echo "guest_smp=1"
    echo "guest_mem=$([ "$APP" = media ] && echo 512M || echo 1G)"
    echo "evidence=$EV"
    echo "status:"
    git status --short
} >"$EV/git-state.txt"

shasum -a 256 "$ROOTFS" >"$EV/rootfs-sha256-before.txt"
shasum -a 256 \
    emulator-rt/guest/libNacAfwInit.so \
    emulator-rt/guest/libNacCrash.so \
    emulator-rt/guest/libNacHomeTrace.so \
    emulator-rt/images/rt.cpio.gz >"$EV/payload-sha256.txt"
pgrep -fl qemu-system >"$EV/qemu-before.txt" 2>/dev/null || true
find /tmp -maxdepth 1 -name 'nac-qemu-gate.lock*' -print \
    >"$EV/gate-state-before.txt" 2>/dev/null || true

# Common: variant-A startup, light guest, gated one boot, HOME via the
# faithful vehicle frame, crash reporter armed first.
set -- \
    NAC_QEMU_SLOTS=10 \
    NAC_QEMU_SLOT_PREF="$SLOT" \
    NAC_RT_STREAM_PARK=0 \
    NAC_RT_SMP=1 \
    NAC_RT_AEC_DEBUG=0 \
    NAC_RT_AFW_NATIVE=1 \
    NAC_RT_CRASH_PRELOAD=1 \
    NAC_RT_STATUSLINE_FORCE=0 \
    NAC_MASTER_OWN_WAIT_SECS=180 \
    NAC_HOME_TRACE=1 \
    NAC_HOME_HKS=1 \
    NAC_HOME_VUC=1 \
    NAC_HOME_FILTER_LOG=1 \
    NAC_HOME_SSW=1,0x24,5 \
    NAC_HOME_PROBE=0 \
    NAC_HOME_SSW_AUTO=0 \
    NAC_HOME_EMIT=0 \
    NAC_HOME_CMD_RETRIES=1 \
    SIX_TILES="$APP" \
    SIX_HOME_TRACE=1 \
    SIX_BOOT_RETRIES=0 \
    SIX_TILE_RETRIES=0 \
    SIX_APP_WAIT=300 \
    SIX_HOME_WAIT=45 \
    SIX_OPEN_SETTLE=25 \
    SIX_PREFLIGHT_WAIT=300 \
    SIX_DEADLINE="$DEADLINE" \
    SIX_EVIDENCE="$EV"

case "$APP" in
media)
    # media-run1 stopped at broker_entry with no force_input. The earlier
    # crashing media run (923b928b run4) had the W1 broker hook and the
    # capture/sources settle; add the hook and the same settle here. These
    # are host/witness options, not a filter or HMI change.
    set -- "$@" \
        NAC_RT_MEM=512M \
        NAC_W1_BROKER_HOOK=1 \
        NAC_TILE_MMS_MODE=mock \
        NAC_MMS_MOCK_DEVICE=jukebox \
        SIX_MEDIA_CAPTURE=1 \
        SIX_MEDIA_CAPTURE_SETTLE=20 \
        SIX_MEDIA_SOURCES=1
    ;;
apps)
    set -- "$@" \
        NAC_RT_MEM=1G \
        NAC_RT_APP_SERVICES=1 \
        NAC_W1_BROKER_HOOK=1 \
        NAC_RT_SEED_RCT=1 \
        NAC_RT_SEED_RCT_FACTORY=1 \
        NAC_RT_PCL_FIXTURE=1 \
        NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app \
        NAC_RT_DLT=1
    ;;
phone)
    # Phone opens its shipped disconnected screen without the phone mock; the
    # HOME path is the same stock ladder. One boot only.
    set -- "$@" \
        NAC_RT_MEM=512M \
        NAC_W1_BROKER_HOOK=1
    ;;
settings)
    set -- "$@" \
        NAC_RT_MEM=1G \
        NAC_W1_BROKER_HOOK=1 \
        NAC_RT_PCL_FIXTURE=1 \
        NAC_RT_PCL_FIXTURE_APPS=ovip-sys-hmi-settings
    ;;
drive)
    # Drive opens a real shipped frame with the factory RCT/PCL fixture (run3/
    # run8 on zeron/orch-app-drive). The W1 broker hook is required for the
    # stock HOME force path; without it drive-run3 stopped before force_input.
    set -- "$@" \
        NAC_RT_MEM=512M \
        NAC_W1_BROKER_HOOK=1 \
        NAC_RT_APP_SERVICES=1 \
        NAC_RT_SEED_RCT=1 \
        NAC_RT_SEED_RCT_FACTORY=1 \
        NAC_RT_PCL_FIXTURE=1 \
        NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app
    ;;
*)
    echo "unknown APP=$APP" >&2
    exit 2
    ;;
esac

# Record the exact environment without shell-expanding secrets (there are none).
: >"$EV/command.txt"
for item in "$@"; do
    printf '%s\n' "$item" >>"$EV/command.txt"
done
printf '%s\n' 'sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py' \
    >>"$EV/command.txt"

rc=0
env "$@" sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py \
    >"$EV/runner.log" 2>&1 || rc=$?

# Keep the crash/HOME markers even when the witness times out mid-run.
: >"$EV/markers.txt"
for f in "$EV"/console-final.log "$EV"/console-final-end.log "$EV"/runner.log; do
    [ -f "$f" ] || continue
    echo "### $(basename "$f")" >>"$EV/markers.txt"
    grep -aE \
        'NAC_RT_HMI_CRASH_PRELOAD|NAC_RT_CRASH_HANDLER_ARMED|NAC_RT_CRASH sig=|NAC_RT_CRASH pc|NAC_RT_CRASH_LR|NAC_RT_CRASH_STACK|NAC_RT_CRASH_TAG|NAC_HOME_VUC SHIM|NAC_HOME_TRACE (hmi_sig_in|hmi_restart_timer|carousel_cmd|filter_ret|trigger_filters)|NAC_RT_COMBINED_EXIT|SIX_HMI_(BASE|HOME)_COUNT|SIX_HMI_CRASH|Segmentation fault|SIX PREFLIGHT' \
        "$f" >>"$EV/markers.txt" 2>/dev/null || true
done

shasum -a 256 "$ROOTFS" >"$EV/rootfs-sha256-after.txt"
pgrep -fl qemu-system >"$EV/qemu-after.txt" 2>/dev/null || true
find /tmp -maxdepth 1 -name 'nac-qemu-gate.lock*' -print \
    >"$EV/gate-state-after.txt" 2>/dev/null || true
echo "witness_rc=$rc" >>"$EV/runner.log"
echo "witness_rc=$rc"
exit "$rc"
