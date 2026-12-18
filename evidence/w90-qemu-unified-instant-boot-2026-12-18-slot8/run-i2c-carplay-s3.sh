#!/bin/sh
# W90 Wave 3E — live I2C-1 clean-NACK proof in the lane that reaches the
# adv7182 probe (Slot 8), unified binary vs today's contemporary control.
#
# Lane choice (evidence-driven): the native lanes compose their dtb from
# tools/native-lcdif.dtsi, which since commit 45ec615e (2026-12-12) DISABLES
# i2c@021a4000 — the adv7182 bus — so no native-lane run can probe addr:21
# anymore (verified live in i2c-ab/: unified 0 probes, and the bus simply does
# not register). The combined/full-OS lane boots the UNMODIFIED
# board-rt.dtb (i2c-1 @ 021A4000 active — verified in this wave's smoke and
# bench consoles) and is the lane of evidence/w88-carplay-s3-2026-12-18-slot4,
# which probed addr:21 at guest 37-138 s TODAY 00:38 with 29
# "i2c i2c-1: Timeout!" on /opt/homebrew/bin/qemu-system-arm (stock homebrew
# QEMU, no repo patches — see its boot/qemu-argv.txt). That run is the
# contemporary control; this script re-runs the SAME witness lane with the
# unified binary (qemu-vuc-sync + imx-i2c-clean-nack) selected via NAC_QEMU
# (qemu_rt3 contract).
#
# Patch contract expectation: the addr:21 probe transfers still happen (the
# slave is absent either way) but each NACK completes immediately via the
# raised IIF interrupt instead of stalling ~3.6 s to "i2c i2c-1: Timeout!" —
# so the unified run should show addr:21 probe lines with 0 Timeout! lines.
# Counts are reported exactly as observed, whatever they are.
#
# Deviations from the reference invocation, documented honestly:
#   - slot 8 instead of 4 (this wave's slot; ports shift by 100/slot)
#   - NAC_RT_SMP=2 instead of 1 (multi-slot window courtesy per
#     notes/FLEET-BRIEF-2026-11-29.md; i2c probe behavior is SMP-independent)
#   - NAC_QEMU points at the unified binary (the variable under test)
# The witness itself (tools/carplay_s3_witness.py -> tools/stock_full_boot.py
# --timeout 600) is unchanged; it records rootfs sha before/after itself.
#
# vehicle_tested=false, installable=false, installability_verified=false.
set -u
cd /Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot
out=$PWD/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/i2c-ab/carplay-s3-unified
mkdir -p "$out"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
shasum -a 256 "$f" > "$out/rootfs-sha256-before.txt"
shasum -a 256 /tmp/w90-qemu-unified/bin/qemu-system-arm > "$out/qemu-sha256.txt"
uptime > "$out/host-load-before.txt"

env NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
  NAC_RT_STREAM_PARK=0 NAC_RT_SMP=2 \
  NAC_FULLOS_CARPLAY_DIPO=1 \
  NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm \
  sh tools/qemu_gate.sh python3 tools/carplay_s3_witness.py \
    --out "$out/witness" > "$out/launcher.log" 2>&1
rc=$?
echo "carplay_s3_witness exit=$rc" | tee "$out/exit.txt"
uptime > "$out/host-load-after.txt"
shasum -a 256 "$f" > "$out/rootfs-sha256-after.txt"
c=$out/witness/boot/console.log
[ -f "$c" ] || c=$out/witness/boot/console.txt
if [ -f "$c" ]; then
  cp "$c" "$out/console.log"
  echo "addr21=$(grep -c 'addr:21' "$c") timeouts=$(grep -c 'i2c i2c-1: Timeout' "$c") adv7182=$(grep -c adv7182 "$c") lines=$(wc -l < "$c")" | tee "$out/probe-counts.txt"
  grep -n 'addr:21\|i2c i2c-1: Timeout' "$c" | head -40 > "$out/probe-lines.txt"
fi
exit 0
