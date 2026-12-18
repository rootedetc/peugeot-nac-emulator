#!/bin/sh
# W90 Wave 3E — live I2C-1 clean-NACK A/B proof (Slot 8), plain stock lane.
#
# Why this run exists: the Objective 2 stock-lane run (stock-vuc-i2c/) staged
# the CURRENT emulator-rt/guest/stock-overlay/mask.list via the VUC persist
# hook; that mask list masks ovip-core-ssw-sensorframework.service, so the
# shipped capture stack never started and the absent adv7182 (i2c-1 addr 0x21)
# was never probed there (0 probes, 0 timeouts — no-claim). The plain
# --stock-os lane boots the main checkout's rt-stock-full.cpio.gz (built
# 2026-11-27, before those masks) and DOES reach the adv7182 probe — that is
# the lane of evidence/native-stock-os-2026-12-12-slot2/console.log (29
# "i2c i2c-1: Timeout!", probes at guest 19.7-122.8 s, stock binary).
#
# A/B design (one variable only — the clean-NACK patch):
#   A unified:  NAC_VUC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm
#               (qemu-vuc-sync + imx-i2c-clean-nack, sha 8692bc87…)
#   B control:  NAC_VUC_QEMU=$HOME/nac-qemu-native-vuc/qemu-system-arm
#               (qemu-vuc-sync ONLY, no clean-nack, sha 768e7664…; its
#               imx_i2c_write is instruction-identical to the 2026-12-13 stock
#               build — see ../binary-verification/README.md)
# Both runs: NAC_NATIVE_VUC_SYNC=1 (selects NAC_VUC_QEMU in
# run-native-qemu.sh and activates the ECSPI1 peer in both binaries), plain
# `run-native-qemu.sh --stock-os` via tools/native_qemu_smoke.py
# (--stock-os --deadline 180, headless, QEMU killed on exit), gated slot 8.
# Expected per the patch contract: A shows addr:21 probe transfers with 0
# "i2c i2c-1: Timeout!"; B shows the same probes with the full-timeout
# stalls (~29 in the references). Counts are reported as observed.
#
# The control binary is only executed, never written (Wave 3G may be running
# it concurrently on slot 1; concurrent exec of the same file is read-only).
#
# vehicle_tested=false, installable=false, installability_verified=false.
set -u
cd /Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot
base=$PWD/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab
mkdir -p "$base"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img

run_one() { # $1=name $2=binary
  name=$1; bin=$2
  out=$base/$name
  mkdir -p "$out"
  shasum -a 256 "$f" > "$out/rootfs-sha256-before.txt"
  shasum -a 256 "$bin" > "$out/qemu-sha256.txt"
  env NAC_ASSETS=/Users/marko/Documents/peugeot \
    NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
    NAC_RT_STREAM_PARK=0 \
    NAC_NATIVE_VUC_SYNC=1 \
    NAC_VUC_QEMU="$bin" NAC_QEMU="$bin" \
    sh tools/qemu_gate.sh python3 tools/native_qemu_smoke.py --stock-os \
      --out "$out/smoke" --deadline 180 > "$out/launcher.log" 2>&1
  echo "$name exit=$?" | tee "$out/exit.txt"
  shasum -a 256 "$f" > "$out/rootfs-sha256-after.txt"
  c=$out/smoke/console.log
  [ -f "$c" ] && {
    echo "$name addr21=$(grep -c 'addr:21' "$c") timeouts=$(grep -c 'i2c i2c-1: Timeout' "$c") adv7182=$(grep -c adv7182 "$c")" | tee "$out/probe-counts.txt"
  }
}

run_one unified /tmp/w90-qemu-unified/bin/qemu-system-arm
run_one control-vuc-only /Users/marko/nac-qemu-native-vuc/qemu-system-arm
exit 0
