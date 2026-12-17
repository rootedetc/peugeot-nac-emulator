#!/bin/sh
# W88 Slot 7 gated live verification, two lean runs (serial entry-line cap
# 1015 bytes forced the split; the combined env was 1053 bytes).
# Run A: Apps/Internet G6. Run B: Drive ICE OBC (Drive3515PanelID).
cd /Users/marko/orca/workspaces/peugeot/w88-vibe-apps-internet || exit 1

# ---- Run A: apps tile -------------------------------------------------------
EV=/tmp/w88s7a; mkdir -p "$EV"
env -u NAC_STOCK_GAL_FILTER_DAMAGE -u NAC_GAL_FILTER_DAMAGE \
  NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 \
  NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
  NAC_RT_PCL_FIXTURE=1 \
  NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app \
  NAC_RT_DLT=1 \
  NAC_WIFI_MOCK=1 NAC_WIFI_MOCK_VERBOSE=1 \
  SIX_TILES=apps SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 \
  SIX_APP_WAIT=420 SIX_HOME_WAIT=45 SIX_DEADLINE=3600 SIX_DUMP_WAIT=120 \
  SIX_DUMP_RETRY_WAIT=60 \
  SIX_EVIDENCE="$EV" \
  sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py \
  > "$EV/launcher.log" 2>&1
echo "W88_RUN_A_RC=$?" | tee -a "$EV/launcher.log"

# ---- Run B: drive tile (ICE OBC) --------------------------------------------
EV=/tmp/w88s7b; mkdir -p "$EV"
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
  NAC_RT_DLT=1 \
  NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_RT_DRIVE_OBC=1 \
  NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 \
  NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_OBSERVE=1 \
  NAC_MOCK_VEHICLE_SIGNALS='368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' \
  NAC_PROFILE_DET=1 \
  SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 \
  SIX_APP_WAIT=420 SIX_HOME_WAIT=45 SIX_DEADLINE=3600 SIX_DUMP_WAIT=120 \
  SIX_DUMP_RETRY_WAIT=60 \
  SIX_EVIDENCE="$EV" \
  sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py \
  > "$EV/launcher.log" 2>&1
echo "W88_RUN_B_RC=$?" | tee -a "$EV/launcher.log"
