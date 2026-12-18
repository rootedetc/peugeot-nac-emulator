#!/bin/sh
# W89 Wave 2C Objective 2 — Apps/Internet WiFi proxy gate re-own discriminator (Slot 7).
# Base: W88 run A (evidence/w88-apps-drive-2026-12-18-slot7/run.sh) plus
#   NAC_WIFI_MOCK_REOWN=1  kill+relaunch the WIFI.MgrService mock once the
#   Internet app owns com.ovip.hmi.internet.InternetDataService, creating the
#   NameOwnerChanged transition the shipped Qt 5.5 QDBusServiceWatcher needs.
# Question: after the transition, does CWifiManagerService::sltServiceRegistered
# run and does the app issue GetStatus/method calls to the mock?
cd /Users/marko/orca/workspaces/peugeot/w89-apps-drive-live || exit 1

EV=/tmp/w89s7wifi; mkdir -p "$EV"
shasum -a 256 firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img > "$EV/rootfs-sha256.before.txt"

env -u NAC_STOCK_GAL_FILTER_DAMAGE -u NAC_GAL_FILTER_DAMAGE \
  NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 \
  NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_TCG_THREAD=multi \
  NAC_RT_PCL_FIXTURE=1 \
  NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app \
  NAC_RT_DLT=1 \
  NAC_WIFI_MOCK=1 NAC_WIFI_MOCK_VERBOSE=1 \
  NAC_WIFI_MOCK_REOWN=1 NAC_WIFI_MOCK_REOWN_WAIT=540 NAC_WIFI_MOCK_REOWN_POLL=5 \
  SIX_TILES=apps SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 \
  SIX_APP_WAIT=420 SIX_HOME_WAIT=45 SIX_DEADLINE=3600 SIX_DUMP_WAIT=120 \
  SIX_DUMP_RETRY_WAIT=60 \
  SIX_EVIDENCE="$EV" \
  sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py \
  > "$EV/launcher.log" 2>&1
echo "W89_WIFI_RUN_RC=$?" | tee -a "$EV/launcher.log"

shasum -a 256 firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img > "$EV/rootfs-sha256.after.txt"
ls /tmp/nac-qemu-gate.lock.slot7 > "$EV/slot7-lock-after.txt" 2>&1
pgrep -fl qemu-system-arm > "$EV/slot7-qemu-after.txt" 2>&1
echo "W89_WIFI_RUN_SCRIPT_DONE" | tee -a "$EV/launcher.log"
