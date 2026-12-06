# Startup variant A replication #6 (lane r6) — PASS for one boot

2026-12-06, owner Mac (24 GiB / 10 cores), QEMU 11.1.4. One gated boot on its
own gate slot (slot 6, `stream_port=6055`); the gate released the slot when the
run ended and no QEMU from this lane remains (checked: no `qemu-system-arm`,
no `/tmp/nac-qemu-gate.lock*`, nothing listening on 6055). This replicates
variant A (`zeron/orch-spec-startup-a` `ea1cc7a`): `NAC_RT_AFW_NATIVE=1` with
the fixed AFW init default-list contract and `NAC_RT_AEC_DEBUG=0`.

- **Lane:** `zeron/orch-startup-replica6`, branch base `4838f13d` (`main` at
  spawn). No rebase; the tree below is what was booted.
- **Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/
  eMMC/SWL writes; QEMU ran through `tools/qemu_gate.sh` with the lane's normal
  snapshot rootfs; no `GOALS.md`/`notes/STATUS-*.md`/`notes/INDEX.md` edits.
- **No blind retries:** exactly one boot in this lane; the probe stopped at the
  first `NAC_MASTER_WAIT` verdict, as designed.

## Exact run

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6 NAC_QEMU_MAX_HOST_SLOTS=9 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 \
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence "$PWD/evidence/startup-afw-native-2026-12-06/spec-startup-r6-run1" \
  --timeout 1200
```

Gate log: `qemu-gate: acquired slot 6 (pid 25091)`;
`master-stall-probe slot=6 stream_port=6055`. Attempt 1 is the observation.

## Build verified before boot

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (no other build in this
worktree; the worktree's checked-in/prebuilt shim was stale, so it was rebuilt
before use). Host-side worktree setup only: `firmware` and `tools/zig`
symlinks to the main checkout (both gitignored; firmware is read-only input).

| Artifact | SHA-256 |
|---|---|
| `emulator-rt/guest/libNacAfwInit.so` | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| `emulator-rt/images/rt.cpio.gz` | `ddb293996eff2a74c0e91e823dd07ecf893db8dfe712e0b838bb7be0e2df55e4` |

- Both hashes are **byte-identical to variant A's fixed artifacts and to
  replicas r1–r5** (`d0245bdd…` / `ddb29399…`), so this is a faithful
  replication of the same treatment.
- The initrd entry is the same shim:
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
NAC_AFW_INIT_LIB i=1/8 ... libPersistenceAccessManagement.so
...
NAC_AFW_INIT_LIB i=8/8 ... libSEMAppFwExtention.so
NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite present=0 tmp_writable=1
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_AFW_INIT_CTOR_END
```

The live pass attempted all 8 libraries, each with `DLOPEN_OK`, `INST` and
`LIB_DONE` (plus the extension `REGTYPE` calls), and ended `libs=8`. The
console also carries two bounded `/tmp/nac-hmi-framework.log` replays from
`hmi-start.sh`'s `nac_aec_dump`: one partial replay while the live pass was
still running (logged through library 3) and one complete replay after
`NAC_RT_AEC_DB_CHECK=FOUND`. That is why the raw counts are
`CTOR_BEGIN=3`/`CTOR_END=2`, `LIB=19` (8 live + 3 partial + 8 complete) and
`INST=18`/`LIB_DONE=18` (partial replay only reached INST for libraries 1–2),
with two `libs=8` lines; it is one live default-list pass, not two.

Absent in every evidence file: `34f49eac`, `NAC_RT_CRASH`, `DLOPEN_FAIL`,
`INST_MISSING`, `NAC_MASTER_START_FAILED` (all 0).

Master guard:

```
NAC_MASTER_START attempt=1 ... fake_unit=ovip-sys-hmi-uifwkmasterprocess.service
NAC_MASTER_WAIT owned=1 wait=23s attempt=1 pid=826 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=826
NAC_MASTER_WATCH alive at=0s name=ApplicationFwkCore pid=629
```

`probe.json`: `master_owned_attempt1=true`, `harness_confirmed=true`,
`qemu_broken_pipe=false`, `stall_point=null`, `slot=6`,
`stream_port=6055`.

## Verdict

Per the variant A decision table: default-mode markers, all eight libraries
attempted, `libs=8`, no `34f49eac`, **and** `owned=1` on attempt 1 → **PASS
for one boot** of the AFW default-list runtime contract plus master ownership.

Replication count in this lane: **1/1 owned**. Per the current board the series
stood at 7/7 before this run, so this adds one more independently gated owned
boot (8/8 recorded under this configuration). It is not a statistical
reliability claim, and no HOME/nav/UI/carousel/pixel result is claimed — the
probe stops at the master verdict.

Next discriminating observation: continue the remaining replicate lanes and
compare the no-master rate against the contrast configuration (AFW native off)
on the same gate/capture path. A rerun is only warranted with a discriminating
change, not as a blind retry.

`vehicle_tested=false`; `installable=false`.
