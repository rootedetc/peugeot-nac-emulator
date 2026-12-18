# Objective 3c — complete 7-marker cold-boot bench with NAC_PROFILE_DET=1 (Slot 8)

Run: `../run-bench-det-smp4.sh` (verbatim, one directory up), executed
2026-12-18 ~04:29–04:30 local, gated slot 8, unified binary
`/tmp/w90-qemu-unified/bin/qemu-system-arm` sha256 `8692bc87…`
(`qemu-sha256.txt`), env per task: `NAC_PROFILE_DET=1 NAC_RT_FAST_BOOT=1
NAC_RT_SMP=4 NAC_RT_STREAM_PARK=0 NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=8`.

Command: `sh tools/qemu_gate.sh python3 tools/bench_boot.py --label
w90-unified-det-smp4 --deadline 2400` (the bench reuses the held gate).
Tool-native result: `evidence/boot-bench/w90-unified-det-smp4.json` +
`.witness.log`, copied verbatim here as `w90-unified-det-smp4.json` /
`w90-unified-det-smp4.witness.log`; the raw guest serial console is preserved
as `guest-console.log`.

## Result — 7/7 markers, complete cold boot

`all_markers_seen: true`, `wall_seconds: 78.3`, `gate_wait_seconds: 0.0`,
`rc: 130` (the bench's own SIGTERM after the last marker — recorded by the
tool, not a failure), tool exit 0 (`exit.txt`):

| marker | wall seconds |
|---|---|
| NAC_RT_NET_READY | 13.6 |
| NAC_HMI_START_BEGIN | 13.6 |
| NAC_RT_MASTER_READY_FOR_COMBINED | 50.0 |
| NAC_RT_COMBINED_PORTS | 51.5 |
| NAC_RT_COMBINED_HMI_PID | 54.0 |
| NAC_RT_COMBINED_HMI_READY | 64.1 |
| NAC_RT_COMBINED_CAROUSEL_READY | **73.2** |

73.2 s to the carousel marker beats the old 90 s D0 floor (GOALS.md G1) on
this run; the ≤45 s stage-1 owner target remains unmet (honest note). The
master came up with no ownership stall — consistent with NAC_PROFILE_DET=1
being active.

**The knob is in the evidence**: the result JSON `env` block records
`"NAC_PROFILE_DET": "1"` (plus `NAC_RT_FAST_BOOT: "1"`, `NAC_RT_SMP: "4"`)
— the W90 `bench_boot.env_snapshot` bare-knob allowlist
(`bench_boot.BARE_ENV_KEYS`), pinned by `tests/test_bench_boot.py`.
`host.qemu_version` records `QEMU emulator version 11.1.4 (v11.1.4-dirty)` —
the unified binary.

**Concurrent host load (honest note)**: `host-load-before.txt` load 5.28,
`host-load-after.txt` load 6.12 on the 10-core host, with sibling waves
holding slots 1/2/5/7 during the run; gate wait was 0 s.

**Integrity**: rootfs-sd.img sha256 identical before/after
(`rootfs-sha256-before.txt` / `rootfs-sha256-after.txt`), snapshot=on lane,
slot 8 lock released, no QEMU of this run remains, sibling slots untouched.
The bench console (`guest-console.log`, 594 lines) shows 0 addr:21 probes —
the bench terminates the guest at the carousel marker (~78 s), before the
shipped capture stack probes the absent adv7182; the live clean-NACK A/B
proof is in `../i2c-ab/`.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
