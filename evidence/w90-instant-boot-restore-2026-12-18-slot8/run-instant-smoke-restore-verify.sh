#!/bin/sh
# W90 Wave 3I — Slot 8 instant-boot smoke on the UNIFIED QEMU with the
# post-loadvm stream-reconnect fix:
#   * tools/instant_boot.py: smoke post-load poll no longer finishes while the
#     interaction is still waiting (146319e1 regression that ended the W90
#     w90-det-smoke run one poll after loadvm), and the input-independent
#     release transports (probe port 0x01; in-band CLI when
#     NAC_INSTANT_RELEASE_DIAG=1) are driven every waiting poll, post-load AND
#     post-reload -- exactly like resume mode already did.
#   * emulator-rt/guest-src/nac_stream_bridge.c: a probe-byte/timer release now
#     unlinks /tmp/nac/stream-park so the release is permanent without the
#     restored UART (the input loop re-parks whenever the marker file exists).
#     Rebuilt into emulator-rt/images/rt.cpio.gz (full prepare_rt build,
#     NAC_RT_ASSETS_STAGED=1; churn on untouched tracked binaries reverted).
#
# tools/instant_boot.py --mode smoke: cold boot on the stock snapshot=on graph,
# QMP savevm, host restore barrier, loadvm in the SAME process, then fresh
# post-restore carousel frame + input-ready, a real tile click + app frame, the
# stock HOME input command 0x20 with counted requestShow proof, and one more
# loadvm after the interaction (rollback contamination check). Genuine
# savevm -> loadvm -> fresh frame + stream recovery, nothing faked.
# rootfs-sd.img sha256 recorded before/after (snapshot=on; the tool also
# records base_sha256 itself for smoke).
#
# Env per the Wave 3I dispatch: NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8
# NAC_RT_STREAM_PARK=0 NAC_ASSETS=... NAC_PROFILE_DET=1
# NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm. NOTE: the instant-boot
# lane pins NAC_RT_STREAM_PARK=1 in PINNED_PROFILE (lane_env forces the pinned
# profile, not setdefault), so the exported NAC_RT_STREAM_PARK=0 is inert here
# and the capture runs in PARKED mode -- the evidence env snapshot records the
# effective value. NAC_RT_SMP=2 (not the lane default 4): multi-slot window
# courtesy per notes/FLEET-BRIEF-2026-11-29.md (sibling lanes hold slots 2/6
# during this run); smoke verifies no manifest, so the pinned SMP is free.
# NAC_RT_HMI_TAIL stays at the pinned default 0 (HMI_TAIL=1 can flood the
# emulated UART and starve the extra.cmd mailbox channel, hmi-start.sh:1267).
# vehicle_tested=false, installable=false, installability_verified=false.
set -u
cd /Users/marko/orca/workspaces/peugeot/w90-instant-boot-restore
out=$PWD/evidence/w90-instant-boot-restore-2026-12-18-slot8
mkdir -p "$out"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
shasum -a 256 "$f" > "$out/rootfs-sha256-before.txt"
shasum -a 256 /tmp/w90-qemu-unified/bin/qemu-system-arm > "$out/qemu-sha256.txt"
shasum -a 256 emulator-rt/guest/libNacStreamBridge.so > "$out/bridge-sha256.txt"
shasum -a 256 emulator-rt/images/rt.cpio.gz > "$out/rt-cpio-gz-sha256.txt"

env NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
  NAC_RT_STREAM_PARK=0 \
  NAC_RT_SMP=2 \
  NAC_PROFILE_DET=1 \
  NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm \
  sh tools/qemu_gate.sh python3 tools/instant_boot.py --mode smoke \
    --label w90-restore-verify --evidence "$out" \
    > "$out/launcher.log" 2>&1
rc=$?
echo "instant_boot exit=$rc" | tee "$out/exit.txt"
shasum -a 256 "$f" > "$out/rootfs-sha256-after.txt"
exit 0
