# Startup variant A replication — AFW-native boot #1 of 3: PASS for one boot

2026-12-06, owner Mac (24 GiB / 10 cores), QEMU 11.1.4. Branch
`zeron/orch-spec-startup-r1` at `73964a3` (clean tree except gitignored build
products; only this evidence directory is committed). Gated slot 1,
stream port 5555.

## Configuration (replica of `zeron/orch-spec-startup-a` `ea1cc7a`)

```
NAC_QEMU_SLOTS=10 NAC_QEMU_MAX_HOST_SLOTS=9
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence evidence/startup-afw-native-2026-12-06/spec-startup-r1-run1 \
  --timeout 1200
```

- Runtime built in this worktree with `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`
  (rc=0), immediately before the gated boot.
- `emulator-rt/guest/libNacAfwInit.so` sha256
  `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`
  (byte-identical to variant A; 0× old `mvn r0,#1`, 7× fixed `mvn r0,#0`).
- `emulator-rt/images/rt.cpio.gz` sha256
  `ddb293996eff2a74c0e91e823dd07ecf893db8dfe712e0b838bb7be0e2df55e4`.
  This differs from variant A's `db05ab86…` because HEAD `73964a3` contains
  post-variant-A merges; the shim under test is byte-identical.
- Offline preflight: `tests.test_afw_init` + `tests.test_master_stall_probe`
  43 tests pass.

## Observed markers (verbatim, `guest-console.log`)

```
NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)
NAC_RT_AFW_INIT_ENV=1
NAC_RT_AFW_INIT_PRELOADED
NAC_AFW_INIT_CTOR_BEGIN
NAC_AFW_INIT_BEGIN trigger=constructor mode=default
NAC_AFW_INIT_LIB i=1/8 … i=8/8 (all eight default extension paths)
NAC_AFW_INIT_DLOPEN_OK ×16 (8 per early/late framework-log dump)
NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite present=0 tmp_writable=1
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_AFW_INIT_CTOR_END
NAC_MASTER_WAIT owned=1 wait=30s attempt=1 pid=831 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=831
```

Counts: `NAC_AFW_INIT_DLOPEN_FAIL=0`, `NAC_AFW_INIT_INST_MISSING=0`,
`34f49eac` absent, `NAC_RT_CRASH` absent. Exactly one
`NAC_MASTER_START attempt=1`; no `NAC_MASTER_RETRY` and no
`NAC_MASTER_START_FAILED`.

`lived=0` is not evidence the master died: the guard compares the 15-byte
`/proc/<pid>/comm` (`UIFwkMasterProc`) against a 16-character literal
(`UIFwkMasterProce`), so that field is always 0 for this process. The
`NAC_MASTER_WATCH` line names the same pid 831 alive at 0 s after the verdict.
The same `lived=0` appears in variant A's preserved console.

`probe.json`: `master_owned_attempt1=true`, `harness_confirmed=true`,
`stall_point=null`, `qemu_broken_pipe=false`, `vehicle_tested=false`,
`installable=false`.

## Verdict

**PASS for one boot** of the AFW-native default-list runtime contract plus
master ownership on attempt 1. The AFW path is the same as variant A: all eight
extensions registered, zero loader faults, no old `34f49eac` crash, and
`org.ovip.uifwk` owned without a retry. Repeat count for this configuration is
now **2/2** (variant A `ea1cc7a` 1/1 + this run 1/1).

Scope/limitations: one boot only; not a statistical reliability estimate, not
a HOME/nav/UI verdict. The gate slot was released and no QEMU or slot lock
remains. `vehicle_tested=false`; `installable=false`.
