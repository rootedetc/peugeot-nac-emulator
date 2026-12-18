#!/bin/sh
# W90 Wave 3E Objective 3c — Slot 8 complete 7-marker cold-boot bench on the
# UNIFIED QEMU with NAC_PROFILE_DET=1 + NAC_RT_FAST_BOOT=1 + NAC_RT_SMP=4.
#
# tools/bench_boot.py boots the combined lane headless through the gate and
# timestamps the seven DEFAULT_MARKERS (NAC_RT_NET_READY, NAC_HMI_START_BEGIN,
# NAC_RT_MASTER_READY_FOR_COMBINED, NAC_RT_COMBINED_PORTS,
# NAC_RT_COMBINED_HMI_PID, NAC_RT_COMBINED_HMI_READY,
# NAC_RT_COMBINED_CAROUSEL_READY). Result JSON lands at
# evidence/boot-bench/w90-unified-det-smp4.json (copied verbatim next to this
# script); its env snapshot records NAC_PROFILE_DET=1 (W90 env_snapshot
# allowlist) so the knob the run claims is visible in its own evidence.
# Concurrent host load from sibling waves is noted honestly in the report.
#
# vehicle_tested=false, installable=false, installability_verified=false.
set -u
cd /Users/marko/orca/workspaces/peugeot/w90-qemu-unified-instant-boot
out=$PWD/evidence/w90-qemu-unified-instant-boot-2026-12-18-slot8/bench-det-smp4
mkdir -p "$out"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
shasum -a 256 "$f" > "$out/rootfs-sha256-before.txt"
shasum -a 256 /tmp/w90-qemu-unified/bin/qemu-system-arm > "$out/qemu-sha256.txt"
uptime > "$out/host-load-before.txt"

env NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8 \
  NAC_RT_STREAM_PARK=0 \
  NAC_PROFILE_DET=1 NAC_RT_FAST_BOOT=1 NAC_RT_SMP=4 \
  NAC_QEMU=/tmp/w90-qemu-unified/bin/qemu-system-arm \
  sh tools/qemu_gate.sh python3 tools/bench_boot.py --label w90-unified-det-smp4 \
    --deadline 2400 > "$out/launcher.log" 2>&1
rc=$?
echo "bench_boot exit=$rc" | tee "$out/exit.txt"
uptime > "$out/host-load-after.txt"
shasum -a 256 "$f" > "$out/rootfs-sha256-after.txt"
# verbatim copy of the tool's own result + witness log next to this script
cp evidence/boot-bench/w90-unified-det-smp4.json "$out/" 2>/dev/null
cp evidence/boot-bench/w90-unified-det-smp4.witness.log "$out/" 2>/dev/null
exit 0
