# Startup variant A replication #10 (lane r10) — PASS for one boot

2026-12-07, owner Mac (24 GiB / 10 cores), QEMU 11.1.4. One gated boot on its
own gate slot (slot 10, `stream_port=6455`, light guest `NAC_RT_MEM=512M`
`NAC_RT_SMP=1`); the gate released the slot when the run ended and no QEMU from
this lane remains. This replicates variant A (`zeron/orch-spec-startup-a`
`ea1cc7a`): `NAC_RT_AFW_NATIVE=1` with the fixed AFW init default-list contract
and `NAC_RT_AEC_DEBUG=0`.

- **Lane:** `zeron/orch-d7-startup-replica10`, HEAD `b63c1eda` (fast-forwarded
  to `origin/main`; no local commits before the run).
- **Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/NAND/
  eMMC/SWL writes; QEMU ran through `tools/qemu_gate.sh` with the lane's normal
  `snapshot=on` rootfs; no `GOALS.md`/`notes/STATUS-*.md`/`notes/INDEX.md`
  edits. `firmware/` and `tools/zig` are read-only symlinks to the main
  checkout so the ignored inputs build in this worktree.

## Exact run

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=10 NAC_QEMU_MAX_HOST_SLOTS=10 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 \
NAC_RT_HMI_TAIL=0 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_PORT=6455 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence "$PWD/evidence/startup-afw-native-2026-12-06/spec-startup-r10-run1" \
  --timeout 1200
```

Gate log: `qemu-gate: acquired slot 10 (pid 80025)`. `NAC_RT_PORT=6455` is the
slot-10 window (`5555 + 100*(10-1)`), passed explicitly because
`master_stall_probe.lane_slot()` only accepts slots 1..9; the gate still
assigned slot 10 and no sibling lane used 6455 (replica9 held slot 9 / the 6355
window during part of this lane). The probe stopped at the first
`NAC_MASTER_WAIT` verdict, as designed; attempt 1 is the observation.

Three preflight invocations were refused by the probe's own harness checks
before any QEMU started (non-empty evidence dir, shell stderr redirect creating
`gate.log` inside the dir, then the slot-10 port refusal). They are preserved in
`../spec-startup-r10-build/gate-preflight-refused-{1,2,3}.log`; no boot
occurred in them and they are not counted.

## Build verified before boot

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (no other build in this
worktree).

| Artifact | SHA-256 |
|---|---|
| `emulator-rt/guest/libNacAfwInit.so` | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| `emulator-rt/images/rt.cpio.gz` | `f6ea054441f8128c2ccda92bf8828b0a153d20f0cc3f254eb62b2364d844aeab` |

- The shim is **byte-identical to variant A's fixed artifact and to r1–r8**
  (`d0245bdd…`), so this boot ran the same AFW treatment.
- The initrd differs from r8's `ddb29399…` because `main` advanced: the entry
  list differs by exactly one added file, `nac/libNacNavHolderBind.so`
  (741 → 742 entries, nothing removed), from the later `orch-nav-holder-runtime`
  merge. That is the only difference; this is not a different AFW build.
- The initrd entry is the same shim:
  `gzip -dc rt.cpio.gz | bsdtar -xOf - nac/libNacAfwInit.so | shasum -a 256`
  → `d0245bdd…`.
- Offline contract tests: `tests/test_afw_init.py` 17/17 OK;
  `tests/test_master_stall_probe.py` 26/26 OK (43 total, same count as the
  variant A preflight).

## Observed markers (raw: `guest-console.log`, index: `MARKERS.txt`)

AFW opt-in and live default-list constructor pass:

```
NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)
NAC_RT_AFW_INIT_ENV=1
NAC_RT_AFW_INIT_PRELOADED
NAC_AFW_INIT_BEGIN trigger=constructor mode=default
NAC_AFW_INIT_LIB i=1/8 path=.../libPersistenceAccessManagement.so
...
NAC_AFW_INIT_LIB i=6/8 path=.../libProfileManager.so
...
NAC_AFW_INIT_LIB i=8/8 path=.../libSEMAppFwExtention.so
NAC_AFW_INIT_AEC_DB path=/tmp/aec.db.sqlite present=0 tmp_writable=1
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_AFW_INIT_CTOR_END
```

The live pass attempted all 8 libraries, each with `DLOPEN_OK`, `INST` and
`LIB_DONE`, and ended `libs=8`. The console also carries one bounded
`/tmp/nac-hmi-framework.log` replay from `hmi-start.sh`'s `nac_aec_dump` after
`NAC_RT_AEC_DB_CHECK=FOUND` (plus an empty first dump before the live pass had
logged). That is why the raw counts are `CTOR_BEGIN=2`/`CTOR_END=2`,
`LIB(i=)=16`, `DLOPEN_OK=16`, `INST=16`, `LIB_DONE=16` with two `libs=8`
lines; it is one live default-list pass plus one verbatim replay, not two live
passes. (r8 had an additional partial replay; this run did not.)

Absent in every evidence file: `34f49eac`, `NAC_RT_CRASH`, `DLOPEN_FAIL`,
`INST_MISSING`, `NAC_MASTER_START_FAILED`, and any `owned=0` verdict (all 0).

Master guard:

```
NAC_MASTER_START attempt=1 ... fake_unit=ovip-sys-hmi-uifwkmasterprocess.service
NAC_MASTER_PID attempt=1 pid=830
NAC_MASTER_WAIT owned=1 wait=34s attempt=1 pid=830 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=830
NAC_MASTER_WATCH alive at=0s name=ApplicationFwkCore pid=629
```

`probe.json`: `master_owned_attempt1=true`, `harness_confirmed=true`,
`qemu_broken_pipe=false`, `stall_point=null`, `stream_port=6455`, and
`vehicle_tested=false`/`installable=false`. Its `slot` is `null` only because
the probe's slot parser caps at 9; the gate log and `NAC_RT_PORT` record
slot 10. The two identical `master_wait` entries are the probe's console+lane
double-read of the same single verdict (same shape as r8), not two verdicts.

## Verdict

Per the variant A decision table: default-mode markers, all eight libraries
attempted, `libs=8`, no `34f49eac`, **and** `owned=1` on attempt 1 → **PASS for
one boot** of the AFW default-list runtime contract plus master ownership.

Replication count in this lane: **1/1 owned**. This adds one more
independently gated owned boot to the variant A series (the requested gated
boot 10); it is not a statistical reliability claim beyond that, and no
HOME/nav/UI/carousel/pixel result is claimed — the probe stops at the master
verdict. The light 512M guest owned at 34 s versus 25 s in r8's 1G boot; the
single observation does not establish a memory effect.

Next discriminating observation: compare the no-master rate against the
contrast configuration (AFW native off) on the same gate/capture path, or land
a functional follow-up on a master-owning boot. A rerun is only warranted with
a discriminating change, not as a blind retry.

`vehicle_tested=false`; `installable=false`.
