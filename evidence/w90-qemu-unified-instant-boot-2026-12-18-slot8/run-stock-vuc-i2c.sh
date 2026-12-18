#!/bin/sh
# W90 Wave 3E Objective 2 — Slot 8 stock-lane proof on the UNIFIED QEMU
# (qemu-vuc-sync + imx-i2c-clean-nack, /tmp/w90-qemu-unified/bin/qemu-system-arm,
# sha256 8692bc878ea94f3ffeb9817966f986d6e2e89b4e30e08aefe66d9f6d7ccdc9fa).
#
# Proves, in ONE gated native stock boot:
#   1. VUC-sync non-regression: the ECSPI1 VUC peer still delivers the LC
#      session -> ProductLcSession=32 (home-trace plugin: nsm_set value=32 /
#      lc_convert arg1=32), the result evidence/w88-peer/wire first produced
#      on the vuc-sync-only binary.
#   2. I2C-1 clean-NACK: the console carries 0 "i2c i2c-1: Timeout!" stalls
#      on the absent addr:21 (adv7182) probe, vs 29 in
#      evidence/carplay-stock-1/console.log (stock QEMU waits out the full
#      driver timeout per NACKed transfer).
#
# Modelled on evidence/w88-peer/run.sh (the wire run), re-pointed at slot 8
# and the unified binary. NAC_VUC_QEMU selects the binary for
# NAC_NATIVE_VUC_SYNC=1 (run-native-qemu.sh contract); NAC_QEMU is set to the
# same path for the lanes that read it. NAC_VUC_PERSIST_DIR keeps the staged
# persist image alive after the launcher's exit trap removes its $tmp, so the
# witness's post-exit drive inspection and any later review can resolve it.
# snapshot=on everywhere; rootfs-sd.img sha256 recorded before/after here and
# independently inside the witness (rootfs_integrity).
#
# vehicle_tested=false, installable=false, installability_verified=false.
set -u
cd /Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot
out=$PWD/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/stock-vuc-i2c
mkdir -p "$out"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
shasum -a 256 "$f" > "$out/rootfs-sha256-before.txt"
shasum -a 256 /tmp/w90-qemu-unified/bin/qemu-system-arm > "$out/qemu-sha256.txt"

env -u NAC_STOCK_GAL_FILTER_DAMAGE -u NAC_GAL_FILTER_DAMAGE \
  NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_RT_STREAM_PARK=0 \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
  NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm \
  NAC_VUC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm \
  NAC_NATIVE_VUC_SYNC=1 \
  NAC_STOCK_VUC_PERSIST=1 \
  NAC_VUC_PERSIST_DIR="$out/vuc-persist" \
  NAC_STOCK_AEC_TRACE=1 NAC_STOCK_GAL_TRACE=1 NAC_STOCK_HOME_CALL=1 \
  NAC_STOCK_GAL_SHIM=1 NAC_STOCK_GALCORE_STUB=1 NAC_STOCK_LVDS=1 \
  NAC_STOCK_INPUT=1 NAC_STOCK_MT_TOUCH=1 \
  NAC_STOCK_HOME_PLUGIN=1 NAC_STOCK_HOME_TRACE=1 \
  NAC_STOCK_HOME_BUS=0 NAC_STOCK_HOME_RETRY=1 \
  NAC_STOCK_VUC_WATCH=1 NAC_STOCK_NSM_ADVANCE=0 \
  NAC_RT_SMP=4 \
  sh tools/qemu_gate.sh python3 tools/native_p0_witness.py --out "$out/witness" \
    --deadline 360 --click-x 109 --click-y 142 > "$out/launcher.log" 2>&1
rc=$?
echo "witness exit=$rc" | tee "$out/exit.txt"
shasum -a 256 "$f" > "$out/rootfs-sha256-after.txt"
exit 0
