# Startup variant A replication #9 (lane r9) — PASS for one boot

2026-12-07, owner Mac (24 GiB / 10 cores), QEMU 11.1.4. One gated boot on its
own gate slot (slot 9, `stream_port=6355`); the gate released the slot when the
run ended and no QEMU from this lane remains. This replicates variant A
(`zeron/orch-spec-startup-a` `ea1cc7a`): `NAC_RT_AFW_NATIVE=1` with the fixed
AFW init default-list contract and `NAC_RT_AEC_DEBUG=0`. This run used the light
guest profile (`NAC_RT_MEM=512M`, `NAC_RT_SMP=1`).

- **Lane:** `zeron/orch-d7-startup-replica9`, branch base `d4e4bdc5` (`main` at
  spawn). No rebase; the tree below is what was booted.
- **Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/
  eMMC/SWL writes; QEMU ran through `tools/qemu_gate.sh` with the lane's normal
  snapshot rootfs; no `GOALS.md`/`notes/STATUS-*.md`/`notes/INDEX.md` edits.

## Exact run

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 NAC_QEMU_MAX_HOST_SLOTS=10 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 \
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence "$PWD/evidence/startup-afw-native-2026-12-06/spec-startup-r9-run1" \
  --timeout 1200
```

Gate log: `qemu-gate: acquired slot 9 (pid 78387)`;
`master-stall-probe slot=9 stream_port=6355`. The probe stopped at the first
`NAC_MASTER_WAIT` verdict, as designed; attempt 1 is the observation. One boot
only in this lane.

## Build verified before boot

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (no other build in this
worktree). Build log: `../spec-startup-r9-build/build.log`.

| Artifact | SHA-256 |
|---|---|
| `emulator-rt/guest/libNacAfwInit.so` | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| `emulator-rt/images/rt.cpio.gz` | `f6ea054441f8128c2ccda92bf8828b0a153d20f0cc3f254eb62b2364d844aeab` |

- The shim hash is **byte-identical to variant A's fixed artifact and to
  replicas r1–r8** (`d0245bdd…`), so this is a faithful replication of the same
  treatment.
- `rt.cpio.gz` differs from r8's `ddb29399…` because this tree contains later
  merged work (same situation as r3/r4); the booted initrd entry is the same
  shim:
  `gzip -dc rt.cpio.gz | bsdtar -xOf - nac/libNacAfwInit.so | shasum -a 256`
  → `d0245bdd…`.
- Signature: `0× mvn r0,#1` (old `RTLD_NEXT=-2`) and `7× mvn r0,#0`
  (`RTLD_NEXT=-1`), matching the fixed post-build signature.
- Offline contract tests: `tests/test_afw_init.py` 17/17 OK;
  `tests/test_master_stall_probe.py` 26/26 OK (43 total, same count as the
  variant A preflight).

## Observed markers (raw: `guest-console.log`, index: `MARKERS.txt`)

AFW opt-in and live default-list constructor pass:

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

The live pass attempted all 8 libraries, each with `DLOPEN_OK`, `INST` and
`LIB_DONE`, and ended `libs=8`. Unlike r8, this capture has a clean one-pass
count: `CTOR_BEGIN=1`, `CTOR_END=1`, `LIB(i=)=8`, `DLOPEN_OK=8`, `INST=8`,
`LIB_DONE=8`. The two `NAC_RT_AFW_LOG_BEGIN/END` pairs are the empty pre-run
replay and the one live pass, not two passes.

Absent in every evidence file: `34f49eac`, `NAC_RT_CRASH`, `DLOPEN_FAIL`,
`INST_MISSING`, `NAC_MASTER_START_FAILED` (all 0).

Master guard:

```
NAC_MASTER_START attempt=1 ... fake_unit=ovip-sys-hmi-uifwkmasterprocess.service
NAC_MASTER_WAIT owned=1 wait=54s attempt=1 pid=830 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=830
NAC_MASTER_WATCH alive at=0s name=ApplicationFwkCore pid=629
```

`probe.json`: `master_owned_attempt1=true`, `harness_confirmed=true`,
`qemu_broken_pipe=false`, `stall_point=null`, `slot=9`,
`stream_port=6355`.

## Verdict

Per the variant A decision table: default-mode markers, all eight libraries
attempted, `libs=8`, no `34f49eac`, **and** `owned=1` on attempt 1 → **PASS for
one boot** of the AFW default-list runtime contract plus master ownership.

Replication count in this lane: **1/1 owned**, under the light 512M/SMP1 guest
profile. This adds one more independently gated owned boot to the variant A
series; it is not a statistical reliability claim and no HOME/nav/UI/carousel/
pixel result is claimed — the probe stops at the master verdict. The board's
series total remains lead-owned and is not edited by this lane.

Next discriminating observation: compare the no-master rate against the
contrast configuration (AFW native off) on the same gate/capture path, or land
a functional follow-up on a master-owning boot. A rerun is only warranted with
a discriminating change, not as a blind retry.

`vehicle_tested=false`; `installable=false`.
