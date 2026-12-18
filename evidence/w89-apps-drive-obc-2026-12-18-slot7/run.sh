#!/bin/sh
# W89 Wave 2C Slot 7 gated live run (drive tile, ICE OBC + PCL OBC fixture + TabView probe).
# Base: W88 run B (evidence/w88-apps-drive-2026-12-18-slot7/run.sh) plus:
#   NAC_RT_PCL_OBC=1        stage drive RCT unit (rct-factory-drive.itz) so
#                           CDriveDiagnosisServer::getValue(33) reads 01 ->
#                           CObcBusinessApp ctor takes the present path and
#                           initObcParam registers the 4 OBC sensor-id lists.
#   signals +753=40.0,754=50.0  complete the 752/753/754/755 list values.
#   SIX_TAB_CLICKS          host-side TabView click probe (Trip1, Trip2, Instant).
cd /Users/marko/orca/workspaces/peugeot/w89-apps-drive-live || exit 1

EV=/tmp/w89s7c; mkdir -p "$EV"
shasum -a 256 firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img > "$EV/rootfs-sha256.before.txt"

env -u NAC_STOCK_GAL_FILTER_DAMAGE -u NAC_GAL_FILTER_DAMAGE \
  NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 \
  NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_TCG_THREAD=multi \
  NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_RT_STATUSLINE_FORCE=0 \
  NAC_MASTER_OWN_WAIT_SECS=180 \
  NAC_RT_APP_SERVICES=1 NAC_RT_FAKE_UNITS=1 \
  NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 \
  NAC_RT_PCL_FIXTURE=1 \
  NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app \
  NAC_RT_PCL_OBC=1 \
  NAC_RT_DLT=1 \
  NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_RT_DRIVE_OBC=1 \
  NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 \
  NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_OBSERVE=1 \
  NAC_MOCK_VEHICLE_SIGNALS='368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,753=40.0,754=50.0,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' \
  NAC_PROFILE_DET=1 \
  SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 \
  SIX_APP_WAIT=420 SIX_HOME_WAIT=45 SIX_DEADLINE=3600 SIX_DUMP_WAIT=120 \
  SIX_DUMP_RETRY_WAIT=60 \
  SIX_TAB_CLICKS='1040,670;1420,670;670,670' SIX_TAB_CLICK_DELAY=3.0 \
  SIX_EVIDENCE="$EV" \
  sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py \
  > "$EV/launcher.log" 2>&1
echo "W89_RUN_RC=$?" | tee -a "$EV/launcher.log"

shasum -a 256 firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img > "$EV/rootfs-sha256.after.txt"
ls /tmp/nac-qemu-gate.lock.slot7 > "$EV/slot7-lock-after.txt" 2>&1
pgrep -fl qemu-system-arm > "$EV/slot7-qemu-after.txt" 2>&1
echo "W89_RUN_SCRIPT_DONE" | tee -a "$EV/launcher.log"
