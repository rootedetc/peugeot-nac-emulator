#!/bin/sh
# ONE gated Drive end-to-end acceptance attempt for zeron/orch-app-drive2.
#
# Target: shipped DriveApplication trip computer (DRIVE_3515) opened through
# the stock domain show, realistic on-board-computer values delivered through
# the shipped sensor-framework peer (newSignalNotification), then the stock
# HOME command and a counted HMI carousel requestShow.
#
# Startup baseline: variant A (NAC_RT_AFW_NATIVE=1, rebuilt AFW shim
# d0245bdd...). Light guest on its own slot (512M, SMP=1).
#
# HOME ingress: the stock 0x24 press reaches the master broker; the opt-in
# NAC_HOME_VUC master shim turns it into the faithful five-byte vehicle frame
# and calls the same CommandManager::commandReceived the stock CommandReader
# calls. The five shipped filters then run and emit sgnInputCmdReceived. The
# HMI-side NAC_HOME_HMI_DIRECT shim replaces ONLY the stock QDBusVariant
# demarshal that segfaults in this emulator (media run4) and calls the shipped
# CCarouselHandler::openCarousel, which performs the stock requestShow. Both
# shims are labelled emulator stand-ins; the counted requestShow is real.
#
# vehicle_tested=false, installable=false. No firmware/QML/shipped byte is
# written; QEMU boots with snapshot=on; no QEMU or slot lock is left behind.
set -eu
cd "$(dirname "$0")/../.."
EV="${DRIVE_E2E_EV:-$PWD/evidence/drive-accept-2026-12-06/run-next}"
DEADLINE="${DRIVE_E2E_DEADLINE:-1800}"
ROOTFS="$PWD/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
SIG="${DRIVE_E2E_SIGNALS:-368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0}"
mkdir -p "$EV"

{
    echo "date=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    echo "branch=$(git rev-parse --abbrev-ref HEAD)"
    echo "head=$(git rev-parse HEAD)"
    echo "deadline_s=$DEADLINE"
    echo "signals=$SIG"
    echo "home_mode=broker+NAC_HOME_VUC+HMI_DIRECT home_cmd_retries=1"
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

{
    python3 tools/check_rootfs_image.py
    python3 tools/nac_tile_router.py
    python3 -m unittest tests.test_pcl_fixture_spec tests.test_tile_apps_luc_gate \
        tests.test_afw_init -q
    python3 -m py_compile tools/qemu_rt3.py tools/six_tile_witness.py
    sh -n emulator-rt/guest/rt-start.sh emulator-rt/guest/hmi-start.sh \
        emulator-rt/guest/nac-home-cmd.sh emulator-rt/guest/nac-tile-apps.sh
    echo 'HOST CHECKS PASS (focused)'
} >"$EV/host-check.log" 2>&1 || true

rc=0
NAC_QEMU_SLOTS=10 \
NAC_QEMU_SLOT_PREF=9 \
NAC_RT_STREAM_PARK=0 \
NAC_RT_MEM=512M \
NAC_RT_SMP=1 \
NAC_RT_TCG_THREAD=multi \
NAC_RT_AEC_DEBUG=0 \
NAC_RT_AFW_NATIVE=1 \
NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 \
NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_APP_SERVICES=1 \
NAC_RT_FAKE_UNITS=1 \
NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_FACTORY=1 \
NAC_RT_PCL_FIXTURE=1 \
NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app \
NAC_RT_DRIVE_SHOW_ARG=1 \
NAC_RT_TILE_CONSOLE_TRACE=1 \
NAC_RT_VEHICLE_KIND=ice \
NAC_RT_EV_ENABLED=0 \
NAC_MOCK_VEHICLE_POWERTRAIN=ice \
NAC_MOCK_VEHICLE_DEFAULT=1 \
NAC_MOCK_VEHICLE_LOG_SENDS=1 \
NAC_MOCK_VEHICLE_SIGNALS="$SIG" \
NAC_HOME_TRACE=1 \
NAC_HOME_HKS=1 \
NAC_HOME_VUC=1 \
NAC_HOME_HMI_DIRECT=1 \
NAC_HOME_FILTER_LOG=1 \
NAC_HOME_CMD_RETRIES=1 \
SIX_TILES=drive \
SIX_HOME_TRACE=1 \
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
