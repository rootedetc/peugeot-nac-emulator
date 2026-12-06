#!/bin/sh
# ONE gated Apps/HOME discriminator boot for zeron/orch-home-cmdmgr-shim.
#
# Question: does a HOME request delivered through the shipped
# CommandManager::commandReceived(InputCommand const&) with the vehicle's
# five-byte frame {0f,01,24,05,01} produce a NEW counted carousel
# requestShow, on the AFW-native startup baseline?
#
# Baseline (deadline portfolio, same as the accepted Apps/1a lane):
#   startup variant A   NAC_RT_AFW_NATIVE=1, NAC_RT_AEC_DEBUG=0, merged
#                       libNacAfwInit.so d0245bdd… (spec-home-a helper set).
#   HOME instrumentation merged libNacHomeTrace.so (HMI PC/LR markers,
#                       master ladder) + NAC_RT_CRASH_PRELOAD=1.
#   light guest         NAC_RT_MEM=1G NAC_RT_SMP=1.
#   own gate slot       NAC_QEMU_SLOTS=10, slot preference 3; ports come from
#                       tools/qemu_slots.py.
#
# The driver under test (NAC_HOME_VUC=1, shim label on every use):
#   ClientBroker::sltForceInputNotification(0x24) -> HMIMaster
#   -> vuc_inject -> CommandManager::commandReceived(cm, {0f,01,24,05,01})
#   -> the shipped triggerCommand -> the five shipped filters -> the HMI.
#   No output line is emitted by the shim and no carousel call is made here.
#
# Verdict rules (fail-closed, unchanged):
#   open  = real app-stream frame from the shipped binary (bridge + GL swap +
#           stream connect), >=2000 non-black pixels.
#   home  = home_queued (stock command replied) and hmi focus and a strictly
#           larger counted NAC_HMI_TRACE requestShow
#           name=MenuPopup_GeneralMenuLogic.qml after the command.
#
# vehicle_tested=false, installable=false. No firmware/QML/shipped byte is
# written; QEMU boots with snapshot=on; no QEMU or slot lock is left behind.
set -eu
cd "$(dirname "$0")/../.."
EV="${HOME_CMDMGR_EV:-$PWD/evidence/home-cmdmgr-2026-12-06/run1}"
DEADLINE="${HOME_CMDMGR_DEADLINE:-1500}"
ROOTFS="$PWD/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
mkdir -p "$EV"

{
    echo "date=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "branch=$(git rev-parse --abbrev-ref HEAD)"
    echo "head=$(git rev-parse HEAD)"
    echo "guest_mem=1G"
    echo "guest_smp=1"
    echo "deadline_s=$DEADLINE"
    echo "evidence=$EV"
    echo "status:"
    git status --short
} >"$EV/git-state.txt"

shasum -a 256 "$ROOTFS" >"$EV/rootfs-sha256-before.txt"
shasum -a 256 \
    emulator-rt/guest/libNacAfwInit.so \
    emulator-rt/guest/libNacHomeTrace.so \
    emulator-rt/images/rt.cpio.gz >"$EV/payload-sha256.txt"
pgrep -fl qemu-system >"$EV/qemu-before.txt" 2>/dev/null || true
find /tmp -maxdepth 1 -name 'nac-qemu-gate.lock*' -print \
    >"$EV/gate-state-before.txt" 2>/dev/null || true

{
    python3 tools/check_rootfs_image.py
    python3 -m unittest tests.test_afw_init tests.test_qemu_slots \
        tests.test_home_trace tests.test_home_crash_capture -q
    python3 tools/nac_tile_router.py
    python3 -m py_compile tools/qemu_rt3.py tools/six_tile_witness.py \
        tools/qemu_slots.py
    sh -n emulator-rt/guest/rt-start.sh emulator-rt/guest/hmi-start.sh \
        emulator-rt/guest/nac-home-cmd.sh
    echo 'HOST CHECKS PASS (focused)'
} >"$EV/host-check.log" 2>&1

rc=0
NAC_QEMU_SLOTS=10 \
NAC_QEMU_SLOT_PREF=3 \
NAC_RT_STREAM_PARK=0 \
NAC_RT_MEM=1G \
NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 \
NAC_RT_AFW_NATIVE=1 \
NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_APP_SERVICES=1 \
NAC_W1_BROKER_HOOK=1 \
NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_FACTORY=1 \
NAC_RT_PCL_FIXTURE=1 \
NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app \
NAC_RT_DLT=1 \
NAC_HOME_TRACE=1 \
NAC_HOME_HKS=1 \
NAC_HOME_VUC=1 \
NAC_HOME_PROBE=0 \
NAC_HOME_CMD_RETRIES=1 \
SIX_TILES=apps \
SIX_HOME_TRACE=1 \
SIX_BOOT_RETRIES=0 \
SIX_TILE_RETRIES=0 \
SIX_APP_WAIT=300 \
SIX_HOME_WAIT=45 \
SIX_OPEN_SETTLE=25 \
SIX_PREFLIGHT_WAIT=300 \
SIX_DEADLINE="$DEADLINE" \
SIX_EVIDENCE="$EV" \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py \
    >"$EV/runner.log" 2>&1 || rc=$?

shasum -a 256 "$ROOTFS" >"$EV/rootfs-sha256-after.txt"
pgrep -fl qemu-system >"$EV/qemu-after.txt" 2>/dev/null || true
find /tmp -maxdepth 1 -name 'nac-qemu-gate.lock*' -print \
    >"$EV/gate-state-after.txt" 2>/dev/null || true
echo "witness_rc=$rc" >>"$EV/runner.log"
echo "witness_rc=$rc"
exit "$rc"
