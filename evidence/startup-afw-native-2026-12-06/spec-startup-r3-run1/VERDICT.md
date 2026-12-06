# Startup variant A replication (lane r3) — PASS for one boot

2026-12-06, owner Mac (24 GiB / 10 cores), QEMU 11.1.4. Gated boot on its own
gate slot (slot 1, `stream_port=5555`); the gate released the slot when the run
ended and no QEMU remains. This is a replication of variant A
(`zeron/orch-spec-startup-a` `ea1cc7a`): `NAC_RT_AFW_NATIVE=1` with the fixed
AFW init default-list contract and `NAC_RT_AEC_DEBUG=0`.

- **Lane:** `zeron/orch-spec-startup-r3`, branch base `73964a3` (origin/main at
  spawn). `main` advanced to `d6503d0` after this lane started; this lane did
  not rebase, so the tree below is what was booted.
- **Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/
  eMMC/SWL writes; QEMU ran through `tools/qemu_gate.sh`; no
  `GOALS.md`/`notes/STATUS-*.md`/`notes/INDEX.md` edits.

## Exact run

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_MAX_HOST_SLOTS=9 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 \
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence "$PWD/evidence/startup-afw-native-2026-12-06/spec-startup-r3-run1" \
  --timeout 1200
```

Gate log: `qemu-gate: acquired slot 1 (pid 61659)`;
`master-stall-probe slot=1 stream_port=5555`. The probe stopped at the first
`NAC_MASTER_WAIT` verdict, as designed; attempt 1 is the observation.

## Build verified before boot

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (no other build was running).

| Artifact | SHA-256 |
|---|---|
| `emulator-rt/guest/libNacAfwInit.so` | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| `emulator-rt/images/rt.cpio.gz` | `ddb293996eff2a74c0e91e823dd07ecf893db8dfe712e0b838bb7be0e2df55e4` |

- The shim hash is **byte-identical to variant A's rebuilt shim**
  (`d0245bdd…`) and is the artifact embedded in the initrd
  (`gzip -dc rt.cpio.gz | bsdtar -xOf - nac/libNacAfwInit.so | shasum -a 256`
  → same hash).
- Signature: `0× mvn r0,#1` (old `RTLD_NEXT=-2`) and `7× mvn r0,#0`
  (`RTLD_NEXT=-1`), matching variant A's post-build signature.
- `rt.cpio.gz` differs from variant A's recorded `db05ab86…` because `main`
  advanced between `4716761` and this lane's `73964a3` in non-AFW guest files.
  The AFW source (`nac_afw_init.c`, `nac_afw_init_env.h`) and the AFW branch of
  `hmi-start.sh` are unchanged across that range (`git diff 4716761..73964a3`
  has no AFW/afw lines), so the treatment is faithful.
- Offline contract tests: `tests/test_afw_init.py` 17/17 OK;
  `tests/test_master_stall_probe.py` 26/26 OK (43 total, same count as the
  variant A preflight).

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

Master guard:

```
NAC_MASTER_START attempt=1 ... fake_unit=ovip-sys-hmi-uifwkmasterprocess.service
NAC_MASTER_PID attempt=1 pid=835
NAC_MASTER_WAIT owned=1 wait=28s attempt=1 pid=835 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=835
NAC_MASTER_WATCH alive at=0s name=ApplicationFwkCore pid=629
```

`probe.json`: `master_owned_attempt1=true`, `harness_confirmed=true`,
`qemu_broken_pipe=false`, `stall_point=null`.

## Verdict

Per the variant A decision table: default-mode markers, all eight libraries
attempted, `libs=8`, no `34f49eac`, **and** `owned=1` on attempt 1 → **PASS for
one boot** of the AFW default-list runtime contract plus master ownership.

Replication count in this lane: **1/1 owned**. Combined with the original
variant A evidence: **2/2 known owned** under this configuration. This is not a
statistical reliability claim, and no HOME/nav/UI/carousel/pixel result is
claimed; the probe stops at the master verdict.

Next discriminating observation: finish the remaining replicate lanes and
compare the no-master rate against the contrast configuration (AFW native off),
using the same gate/capture path.

`vehicle_tested=false`; `installable=false`.
