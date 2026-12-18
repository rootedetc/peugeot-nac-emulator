#!/bin/sh
# W90 Wave 3E Objective 3b — Slot 8 instant-boot smoke on the UNIFIED QEMU
# with NAC_PROFILE_DET=1 (B8 deterministic ProfileManagement stub, the knob
# that avoids the intermittent master-ownership stall; run-real.sh defaults
# it on, but the instant-boot lane builds its env itself, so it is exported
# explicitly here and recorded in the evidence env snapshot).
#
# tools/instant_boot.py --mode smoke: cold boot on the stock snapshot=on
# graph, QMP savevm, host restore barrier, loadvm in the SAME process, then
# fresh post-restore carousel frame + input-ready, a real tile click + app
# frame, the stock HOME input command 0x20 with counted requestShow proof,
# and one more loadvm after the interaction (rollback contamination check).
# Genuine savevm -> loadvm -> fresh frame + UART/stream recovery, nothing
# faked. rootfs-sd.img sha256 recorded before/after (snapshot=on; the tool
# also records base_sha256 itself for smoke).
#
# NAC_RT_SMP=2 (not the lane default 4): multi-slot window courtesy per
# notes/FLEET-BRIEF-2026-11-29.md (sibling waves hold slots 1/2/5/7 during
# this run); smoke mode verifies no manifest, so the pinned SMP is free.
# vehicle_tested=false, installable=false, installability_verified=false.
set -u
cd /Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot
out=$PWD/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/instant-smoke
mkdir -p "$out"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
shasum -a 256 "$f" > "$out/rootfs-sha256-before.txt"
shasum -a 256 /tmp/w90-qemu-unified/bin/qemu-system-arm > "$out/qemu-sha256.txt"

env NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
  NAC_RT_STREAM_PARK=0 \
  NAC_RT_SMP=2 \
  NAC_PROFILE_DET=1 \
  NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm \
  sh tools/qemu_gate.sh python3 tools/instant_boot.py --mode smoke \
    --label w90-det-smoke --evidence "$out" \
    > "$out/launcher.log" 2>&1
rc=$?
echo "instant_boot exit=$rc" | tee "$out/exit.txt"
shasum -a 256 "$f" > "$out/rootfs-sha256-after.txt"
exit 0
