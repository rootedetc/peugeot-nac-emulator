# Startup variant A replication (lane r4) — PASS for one boot

2026-12-06, owner Mac (24 GiB / 10 cores), QEMU 11.1.4. Gated boot on its own
gate slot (slot 3, `stream_port=5755`); the gate released the slot when the run
ended and no QEMU from this lane remains. This is the fourth replication of
variant A (`zeron/orch-spec-startup-a` `ea1cc7a`): `NAC_RT_AFW_NATIVE=1` with
the fixed AFW init default-list contract and `NAC_RT_AEC_DEBUG=0`.

- **Lane:** `zeron/orch-startup-replica4`, HEAD `2abd6c5` (= `origin/main` at
  spawn: the merged AFW default-contract fix and later non-AFW merges).
- **Target:** one boot only, stopped at the first `NAC_MASTER_WAIT` verdict.
- **Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/
  eMMC/SWL writes; QEMU ran through `tools/qemu_gate.sh` with the normal
  `snapshot=on` rootfs; no `GOALS.md`/`notes/STATUS-*.md`/`notes/INDEX.md`
  edits.

## Exact run

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 NAC_QEMU_MAX_HOST_SLOTS=9 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 \
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence "$PWD/evidence/startup-afw-native-2026-12-06/spec-startup-r4-run1" \
  --timeout 1200
```

Gate log (`gate.log`): `qemu-gate: acquired slot 3 (pid 77478)`;
`master-stall-probe slot=3 stream_port=5755`. The probe stopped at the first
`NAC_MASTER_WAIT` verdict, as designed; attempt 1 is the observation.

## Build verified before boot

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (no other build was running).

| Artifact | SHA-256 |
|---|---|
| `emulator-rt/guest/libNacAfwInit.so` | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| `emulator-rt/images/rt.cpio.gz` | `ddb293996eff2a74c0e91e823dd07ecf893db8dfe712e0b838bb7be0e2df55e4` |

- The shim hash is **byte-identical to variant A's rebuilt shim**
  (`d0245bdd…`) and to replicas r2/r3, and is the artifact embedded in the
  initrd (`gzip -dc rt.cpio.gz | bsdtar -xOf - nac/libNacAfwInit.so` → same
  hash).
- Signature: `0× mvn r0,#1` (old `RTLD_NEXT=-2` absent) and `7× mvn r0,#0`
  (`RTLD_NEXT=-1`), matching variant A's post-build signature.
- `rt.cpio.gz` is byte-identical to r2/r3 (`ddb29399…`), so the guest payload is
  the same treatment on this lane's newer tree base.
- Offline contract tests: `tests/test_afw_init.py` 17/17 and
  `tests/test_master_stall_probe.py` 26/26 → **43 tests, OK**.
- Firmware read-only inputs: `rootfs-sd.img`
  `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`,
  `zImage` `6b20aa706a3d155c95b538c8e9d58c6b178ff6819c8b7db995c706612648c852`.

## Observed markers (raw: `guest-console.log`, index: `MARKERS.txt`)

AFW channel, two complete passes (live stream + post-master dump):

```
NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)
NAC_RT_AFW_INIT_ENV=1
NAC_RT_AFW_INIT_PRELOADED
NAC_AFW_INIT_CTOR_BEGIN
NAC_AFW_INIT_BEGIN trigger=constructor mode=default
NAC_AFW_INIT_LIB i=1/8 path=/usr/lib/ovip/AppFwk/Core/private/Extensions/libPersistenceAccessManagement.so
...
NAC_AFW_INIT_LIB i=8/8 path=/usr/lib/ovip/AppFwk/Core/private/Extensions/libSEMAppFwExtention.so
NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite present=0 tmp_writable=1
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_AFW_INIT_CTOR_END
```

Counts: 2× `NAC_RT_AFW_LOG_BEGIN`/`END`, 16× `NAC_AFW_INIT_LIB_DONE` and
`NAC_AFW_INIT_DLOPEN_OK` (8 libraries × 2 passes), 2× `libs=8`.
Absent in every evidence file: `34f49eac`, `NAC_RT_CRASH`, `DLOPEN_FAIL`,
`INST_MISSING`, `NAC_MASTER_START_FAILED` (all 0).

Master guard (`guest-console.log:437,439,592,596`):

```
NAC_MASTER_START attempt=1 t=525 fake_unit=ovip-sys-hmi-uifwkmasterprocess.service argv=/usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess -platform offscreen
NAC_MASTER_PID attempt=1 pid=834
NAC_MASTER_WAIT owned=1 wait=29s attempt=1 pid=834 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=834
```

`probe.json`: `master_owned_attempt1=true`, `harness_confirmed=true`,
`qemu_broken_pipe=false`, `stall_point=null`. (The `master_wait` array repeats
the same attempt-1 observation because the live stream and the post-master
dump both carry it.)

## Verdict

Per the variant A decision table: default-mode markers, all eight libraries
attempted, `libs=8`, no `34f49eac`, **and** `owned=1` on attempt 1 → **PASS for
one boot** of the AFW default-list runtime contract plus master ownership.

Replication count: **1/1 owned in this lane**; this is the sixth separately
recorded owned boot of the variant A configuration (the board records 5/5
before this run), now **6/6 known owned**. This is not a statistical reliability
claim, and no HOME/nav/UI/carousel/pixel result is claimed; the probe stops at
the master verdict.

Next discriminating observation (not run here, one boot only): the remaining
replicate lanes should use the same gate/capture path so the no-master rate can
be compared against the contrast configuration (AFW native off).

`vehicle_tested=false`; `installable=false`.
