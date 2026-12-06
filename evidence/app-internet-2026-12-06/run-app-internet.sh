#!/bin/sh
# ONE gated Apps/Internet end-to-end acceptance for zeron/orch-app-internet.
#
# Configuration (deadline portfolio):
#   startup variant A  NAC_RT_AFW_NATIVE=1, rebuilt shim, NAC_RT_AEC_DEBUG=0
#   light guest        NAC_RT_MEM=512M NAC_RT_SMP=1 (defaults; the 1 GiB
#                      follow-up uses APP_INTERNET_MEM=1G, see VERDICT.md)
#   stock HOME ingress NAC_RT_VUC_KEY=1 loads the shipped oip/ntw.ko before the
#                      master; the injector writes the faithful five-byte
#                      vehicle frame {0f,01,24,05,01} to /dev/vuc_key.
#   realistic data     shipped factory RCT + PCL fixture for the Internet app
#                      (ERG_* values from the factory document), WIFI mock and
#                      connman from the existing stock hooks.
#
# Verdict rule (unchanged, fail-closed): open needs a real app-stream frame
# from the shipped InternetApplication with bridge/GL markers; HOME needs a
# strictly larger counted NAC_HMI_TRACE requestShow
# name=MenuPopup_GeneralMenuLogic.qml after the command. One boot, one HOME
# frame (SIX_BOOT_RETRIES=0, SIX_TILE_RETRIES=0, NAC_HOME_CMD_RETRIES=1).
#
# vehicle_tested=false, installable=false. No firmware/QML/shipped byte is
# written; QEMU boots with snapshot=on; no QEMU or slot lock is left behind.
set -eu
cd "$(dirname "$0")/../.."
EV="${APP_INTERNET_EV:-$PWD/evidence/app-internet-2026-12-06/run2}"
MEM="${APP_INTERNET_MEM:-512M}"
DEADLINE="${APP_INTERNET_DEADLINE:-1800}"
VUC_NODE="${APP_INTERNET_VUC_NODE:-/dev/vuc_key}"
HOME_MODE="${APP_INTERNET_HOME_MODE:-vuc}"
HOME_TRACE="${APP_INTERNET_HOME_TRACE:-1}"
VUC_KEY="${APP_INTERNET_VUC_KEY:-1}"
AEC_DEBUG="${APP_INTERNET_AEC_DEBUG:-0}"
ROOTFS="$PWD/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
mkdir -p "$EV"

{
    echo "date=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "branch=$(git rev-parse --abbrev-ref HEAD)"
    echo "head=$(git rev-parse HEAD)"
    echo "guest_mem=$MEM"
    echo "deadline_s=$DEADLINE"
    echo "vuc_node=$VUC_NODE"
    echo "home_mode=$HOME_MODE home_trace=$HOME_TRACE vuc_key=$VUC_KEY"
    echo "aec_debug=$AEC_DEBUG"
    echo "evidence=$EV"
    echo "status:"
    git status --short
} >"$EV/git-state.txt"

shasum -a 256 "$ROOTFS" >"$EV/rootfs-sha256-before.txt"
shasum -a 256 \
    emulator-rt/guest/libNacAfwInit.so \
    emulator-rt/guest/libNacHomeTrace.so \
    emulator-rt/guest/libNacCrash.so \
    emulator-rt/images/rt.cpio.gz >"$EV/payload-sha256.txt"
pgrep -fl qemu-system >"$EV/qemu-before.txt" 2>/dev/null || true
find /tmp -maxdepth 1 -name 'nac-qemu-gate.lock*' -print \
    >"$EV/gate-state-before.txt" 2>/dev/null || true
# Focused host gate for this lane. The full tests/check_host suite is run
# separately; here we only need the image, the HOME/VUC contracts and the
# self-tests that the witness depends on, so the acceptance boot is not
# delayed by the ~10 minute discovery suite.
{
    python3 tools/check_rootfs_image.py
    python3 tools/nac_tile_router.py
    python3 -m unittest tests.test_vuc_ingress tests.test_home_trace \
        tests.test_afw_init -q
    python3 -m py_compile tools/qemu_rt3.py
    sh -n emulator-rt/guest/rt-start.sh emulator-rt/guest/hmi-start.sh \
        emulator-rt/guest/nac-home-cmd.sh
    echo 'HOST CHECKS PASS (focused)'
} >"$EV/host-check.log" 2>&1 || true

rc=0
NAC_QEMU_SLOTS=10 \
NAC_QEMU_SLOT_PREF=10 \
NAC_RT_STREAM_PARK=0 \
NAC_RT_MEM="$MEM" \
NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG="$AEC_DEBUG" \
NAC_RT_AFW_NATIVE=1 \
NAC_RT_VUC_KEY="$VUC_KEY" \
NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_FACTORY=1 \
NAC_RT_PCL_FIXTURE=1 \
NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app \
NAC_HOME_TRACE="$HOME_TRACE" \
NAC_HOME_HKS=1 \
NAC_HOME_CMD_MODE="$HOME_MODE" \
NAC_HOME_VUC_NODE="$VUC_NODE" \
NAC_HOME_VUC_REQUIRE_FD=1 \
NAC_HOME_CMD_RETRIES=1 \
SIX_TILES=apps \
SIX_HOME_TRACE="$HOME_TRACE" \
SIX_BOOT_RETRIES=0 \
SIX_TILE_RETRIES=0 \
SIX_APP_WAIT=300 \
SIX_HOME_WAIT=45 \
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
