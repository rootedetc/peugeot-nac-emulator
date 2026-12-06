# Startup variant A replication #7 (lane r7) — PASS for one boot

2026-12-06, owner Mac (24 GiB / 10 cores), QEMU 11.1.4. One gated boot on its
own gate slot (slot 7, `stream_port=6155`); the gate released the slot when the
run ended and no QEMU from this lane remains. This replicates variant A
(`zeron/orch-spec-startup-a` `ea1cc7a`): `NAC_RT_AFW_NATIVE=1` with the fixed
AFW init default-list contract and `NAC_RT_AEC_DEBUG=0`.

- **Lane:** `zeron/orch-startup-replica7`, branch base `4838f13d` (`main` at
  spawn). No rebase; the tree below is what was booted.
- **Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/
  eMMC/SWL writes; QEMU ran through `tools/qemu_gate.sh` with the lane's normal
  snapshot rootfs; no `GOALS.md`/`notes/STATUS-*.md`/`notes/INDEX.md` edits.

## Exact run

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 NAC_QEMU_MAX_HOST_SLOTS=9 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 \
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence "$PWD/evidence/startup-afw-native-2026-12-06/spec-startup-r7-run1" \
  --timeout 1200
```

Gate log: `qemu-gate: acquired slot 7 (pid 28713)`;
`master-stall-probe slot=7 stream_port=6155`. The probe stopped at the first
`NAC_MASTER_WAIT` verdict, as designed; attempt 1 is the observation.

**Pre-boot tooling refusal (not a boot):** the first invocation of this exact
command aborted before QEMU started because the evidence path still held
`build.log` (`probe: evidence dir ... already has files`). The gate had
acquired and immediately released slot 7; no guest ran (preserved at
`../spec-startup-r7-build/gate-refusal.log`). After moving the build log to
`../spec-startup-r7-build/`, the single boot above ran into a clean path. There
was exactly one boot.

## Build verified before boot

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (one build, no other build in
this worktree). The fresh worktree's pre-existing shim was the stale pre-fix
artifact (`535bdc57…`, 7× `mvn r0,#1` / `RTLD_NEXT=-2`), so it was rebuilt.

| Artifact | SHA-256 |
|---|---|
| `emulator-rt/guest/libNacAfwInit.so` | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| `emulator-rt/images/rt.cpio.gz` | `ddb293996eff2a74c0e91e823dd07ecf893db8dfe712e0b838bb7be0e2df55e4` |

- Both hashes are **byte-identical to variant A's fixed artifacts and to
  replicas r1–r5**, so this is a faithful replication of the same treatment.
- The initrd entry is the same shim:
  `gzip -dc rt.cpio.gz | bsdtar -xOf - nac/libNacAfwInit.so | shasum -a 256`
  → `d0245bdd…`.
- Signature: `0× mvn r0,#1` (old `RTLD_NEXT=-2`) and `7× mvn r0,#0`
  (`RTLD_NEXT=-1`), matching the fixed post-build signature.
- Offline contract tests: `tests/test_afw_init.py` +
  `tests/test_master_stall_probe.py` → 43/43 OK.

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
`LIB_DONE`, and ended `libs=8`. The console also carries two bounded
`/tmp/nac-hmi-framework.log` dumps from `hmi-start.sh`'s `nac_aec_dump`: an
empty early dump (`NAC_RT_AFW_LOG_BEGIN`/`END` at lines 440–441) and one
complete replay after `NAC_RT_AEC_DB_CHECK=FOUND` (lines 513–568). The replay
repeats the same constructor lines with identical object addresses
(`inst=0x1fb0888`, …), so the raw counts `CTOR_BEGIN=2`, `CTOR_END=2`,
`DLOPEN_OK=16`, `LIB_DONE=16` are one live pass plus one log replay, not two
live passes. `NAC_AFW_INIT_REGTYPE=12` = 6 per pass.

Absent in every evidence file: `34f49eac`, `NAC_RT_CRASH`, `DLOPEN_FAIL`,
`INST_MISSING`, `NAC_AFW_INIT_BAD_VALUE`, `NAC_AFW_INIT_DISABLED`,
`NAC_RT_AFW_NATIVE_DISABLED`, `NAC_MASTER_START_FAILED`,
`NAC_MASTER_OWN_TIMEOUT` (all 0).

`Cannot relay signal … CallerReference` appears 3× in the console and every
`NAC_AFW_INIT_INST` shows `CallerReference -1 -> -1`; this is unchanged from
replica r5 (also 3×, same `-1 -> -1`) and is the known QtDBus registration
observation, not a regression introduced by this boot.

Master guard:

```
NAC_MASTER_START attempt=1 ... fake_unit=ovip-sys-hmi-uifwkmasterprocess.service
NAC_MASTER_WAIT owned=1 wait=31s attempt=1 pid=831 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=831
NAC_MASTER_WATCH alive at=0s name=ApplicationFwkCore pid=629
```

`owned=1` is the guard's `org.freedesktop.DBus.NameHasOwner
string:org.ovip.uifwk` check (`hmi-start.sh:247`). `probe.json`:
`master_owned_attempt1=true`, `harness_confirmed=true`,
`qemu_broken_pipe=false`, `stall_point=null`, `slot=7`, `stream_port=6155`.

## Verdict

Per the variant A decision table: default-mode markers, all eight libraries
attempted, `libs=8`, no `34f49eac`, **and** `owned=1` on attempt 1 → **PASS for
one boot** of the AFW default-list runtime contract plus master ownership.

Replication count: **1/1 owned in this lane**. Committed prior evidence holds
six distinct owned boots in this series — `spec-startup-a-run1` (`ea1cc7a`),
`r1` (`b8c6112`), `r2` (`ad2be17`), `r3` (`df1402d`), `r4` (`af9194e`), `r5`
(`e60e3ae`) — so this is the **seventh distinct committed gated boot**. The
board's inline 7/7 tally at spawn additionally counts an r3 console observation
that is recorded in the board text but has no separate evidence commit. This
run is one more independently gated owned boot, not a statistical reliability
claim, and no HOME/nav/UI/carousel/pixel result is claimed — the probe stops at
the master verdict.

Next discriminating observation: continue the remaining replicate lanes and
compare the no-master rate against the contrast configuration (AFW native off)
on the same gate/capture path. A rerun is only warranted with a discriminating
change, not as a blind retry.

`vehicle_tested=false`; `installable=false`.
