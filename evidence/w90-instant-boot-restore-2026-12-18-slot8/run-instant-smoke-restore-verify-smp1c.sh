#!/bin/sh
# W90 Wave 3I — Slot 8 DIAGNOSTIC repeat of the instant-boot smoke with
# NAC_RT_SMP=1 (the reviewed interactive baseline per
# notes/instant-boot-review-2026-11-28.md; every sibling lane runs -smp 1).
#
# Why: the w90-restore-verify run (SMP=2, thread=multi) proved the host-side
# fixes work -- the witness kept polling through the full 90 s input deadline
# instead of ending one poll after loadvm, and the probe byte 0x01 was accepted
# on port 6305 at loadvm+0.055 s -- but the guest produced ZERO console bytes
# for the whole post-loadvm window (the CarInfo mock printed every ~1 s before
# the park) and no new HMI stream connection ever appeared. Prime suspect:
# MTTCG multi-vCPU (thread=multi, SMP=2) not resuming the vCPU after loadvm on
# this QEMU/machine. This run repeats the identical flow at SMP=1 and adds
# read-only HMP `info registers` PC samples (tools/instant_boot.sample_guest_pc)
# at load+2 s and load+5 s to answer "is the restored guest executing" directly.
#
# IB_STALL_S=900 (default 420): a single vCPU under TCG with two sibling lane
# QEMUs on the host boots slower; the stall guard must not mislabel a slow but
# healthy boot. Recorded here and in the evidence env snapshot.
#
# Everything else is identical to ../run-instant-smoke-restore-verify.sh:
# gated slot 8, unified QEMU /tmp/w90-qemu-unified/bin/qemu-system-arm,
# NAC_PROFILE_DET=1, snapshot=on stock graph, rootfs sha256 before/after.
# vehicle_tested=false, installable=false, installability_verified=false.
set -u
cd /Users/marko/orca/workspaces/peugeot/w90-instant-boot-restore
out=$PWD/evidence/w90-instant-boot-restore-2026-12-18-slot8/smp1c
mkdir -p "$out"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
shasum -a 256 "$f" > "$out/rootfs-sha256-before.txt"
shasum -a 256 /tmp/w90-qemu-unified/bin/qemu-system-arm > "$out/qemu-sha256.txt"

env NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
  NAC_RT_STREAM_PARK=0 \
  NAC_RT_SMP=1 \
  NAC_PROFILE_DET=1 \
  IB_STALL_S=900 \
  NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm \
  sh tools/qemu_gate.sh python3 tools/instant_boot.py --mode smoke \
    --label w90-restore-verify-smp1c --evidence "$out" \
    > "$out/launcher.log" 2>&1
rc=$?
echo "instant_boot exit=$rc" | tee "$out/exit.txt"
shasum -a 256 "$f" > "$out/rootfs-sha256-after.txt"
exit 0
