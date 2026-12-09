# B8 v2 A/B treatment (det) arm — runs D3–D4, wave 5

**Lane:** `b8det-det-b` · worktree `/private/tmp/nac-w4/b8det-d2` · branch
`zeron/w4-b8det-d2` · QEMU slot 3 · date 2026-12-09.
**Mode:** two gated QEMU witness boots (D3, D4), sequential, same image.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Emulator-side only; no firmware/NAND/eMMC/SWL
byte written; normal `snapshot=on` lane.

This is the treatment half of the B8 v2 A/B in
[`b8-det-2026-12-08.md`](b8-det-2026-12-08.md) §5: `NAC_PROFILE_DET=1` on a
rebuilt image. Control runs C1–C4 belong to the `b8det-control` lane; det runs
D1–D2 belong to `b8det-det-a`. This note covers only D3–D4.

## 1. Build (this worktree)

`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (host build, no QEMU; one
`prepare_rt` build counts as 2 gate slots during its window).

- `emulator-rt/images/rt.cpio.gz` **sha256
  `3198cca7944c7b225d4acacd8caa2321ee949050b424f3b56be472ab9176589c`**
  (49,787,495 bytes) — this image carries the det stub.
- `emulator-rt/guest/libNacProfileMock.so` rebuilt to 12,064 B; it contains the
  `NAC_PROFILE_DET` string and the marker format
  `NAC_PROFILE_MOCK_READY det=1 single_client=1 user=%d op1_ticks=%ld op2_ticks=%ld`,
  so the arm-live check below is meaningful rather than an old-binary artifact.
- `tools/zig` is gitignored and only exists in the owner's main worktree; it was
  symlinked in for the build. Rebuilt tracked build outputs (`emulator-rt/build/*.o`,
  regenerated guest `.so`/asset files) were left uncommitted and are regenerable.

## 2. Commands (one line each, sequential, slot 3)

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AEC_DEBUG=1 NAC_RT_PROFILE_MOCK=1 NAC_RT_PROFILE_PROVIDER_MULTI=0 NAC_PROFILE_DET=1 SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_PREFLIGHT_WAIT=300 SIX_EVIDENCE=/tmp/w5/b8-d3 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_AEC_DEBUG=1 NAC_RT_PROFILE_MOCK=1 NAC_RT_PROFILE_PROVIDER_MULTI=0 NAC_PROFILE_DET=1 SIX_TILES=media SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 SIX_PREFLIGHT_WAIT=300 SIX_EVIDENCE=/tmp/w5/b8-d4 sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Each run finished before the next; no QEMU and no slot-3 lock were left behind
(the gate lock `.slot3` was gone after each run). Other QEMUs seen during the
window belong to the c1/d1 lanes in their own slots.

Durable copy of the logs/frames:
`evidence/b8det-wave5-d3d4-2026-12-09/d{3,4}/` (`console-exception.log`,
`console-exception-end.log`, `summary.json`, `00-carousel.png`,
`01-media-open.png`).

## 3. Per-run markers

| marker | D3 | D4 |
|---|---|---|
| arm-live `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` | **present** | **present** |
| `NAC_PROFILE_MOCK_READY det=1 single_client=1` | `user=1 op1_ticks=15 op2_ticks=45` | `user=1 op1_ticks=15 op2_ticks=45` |
| first `NAC_PROFILE_MOCK_REGISTER det=1` | `n=1 client=1 seat=0 order=before_notify` | `n=1 client=1 seat=0 order=before_notify` |
| first `NAC_PROFILE_MOCK_NOTIFY op=1 det=1` | `n=1 client=1 seat=0 user=1 since_register=15` | `n=1 client=1 seat=0 user=1 since_register=15` |
| `NAC_PROFILE_MOCK_NOTIFY op=2 det=1` | `n=1 … since_register=45` and `n=2 … since_register=45` | same (`n=1`, `n=2`) |
| `NAC_PROFILE_MOCK_SKIPPED` count | 0 | 0 |
| outcome | `NAC_MASTER_WAIT owned=1 wait=12s attempt=1 pid=1035` | `NAC_MASTER_WAIT owned=1 wait=14s attempt=1 pid=1019` |
| `NAC_MASTER_START_FAILED attempts=2` | absent | absent |
| `SIX_PROFILE_STUB_COUNT` | `register=0 det_register=3 skipped=0 promote=0` · `notify_op1=0 notify_op2=0 det_notify_op1=2 det_notify_op2=2` | same |
| media frame | `pixels=10712`, real frame seq 11 | `pixels=10712`, real frame seq 13 |
| witness verdict tag | `SIX DONE pass=False` (`SIX_HOME_WITNESS_SUMMARY … "pass": false`) | same |

Preflight in both: `SIX PREFLIGHT master_owned=yes after 8s (probes=1)`.

Sequence per run (both identical in shape): `REGISTER n=1` → `NOTIFY op=1 n=1` →
`NOTIFY op=2 n=1` → `REGISTER n=2` → `NOTIFY op=1 n=2` → `NOTIFY op=2 n=2`,
with a `REGISTER … dup=1` between the first and second pair (`EDGES` ends
`register=2 notify1=2 notify2=2 target=1`).

The pair count is 2 per boot, not 1: the master registered more than once
(first `registerMe`, a duplicate, then a second edge), and each registration
re-armed exactly one anchored pair (`since_register=15` / `=45` on both). This
is the documented re-registration semantics, not a replay: no pair appears
without a registration, and `SKIPPED`/`PROMOTE` are 0. The §5 line "exactly one
pair per boot" assumes a single registration.

## 4. Aggregate and decision-table reading

**This lane: det arm owned 2/2** (D3, D4). The full det arm is 4 boots across
two agents (D1–D2 from `b8det-det-a`); I make no claim about those.

Against the §5 accept markers, per boot:

1. Arm-live: `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` **and**
   `NAC_PROFILE_MOCK_READY det=1 single_client=1` → the treatment actually ran
   (not INERT).
2. Edge: `REGISTER` before `NOTIFY op=1`, `client=1` and `n=1` equal on both,
   `since_register=15` → the op=1 provably postdates the registrant's own
   `registerMe` (the stock stub cannot print this).
3. Outcome: `NAC_MASTER_WAIT owned=1` in both → the master completed
   initialization, i.e. the plugin's own-id op=1 path did set `[0xf5]`
   (per §1 the plugin drops a foreign id, so ownership is end-to-end evidence
   that op=1 reached the master's id, even without a `NAC_MASTER_PRELOAD` probe
   of its `registerMe` argument).

Reading rows of the §5 decision table: both runs are in "det arm healthy". The
A/B conclusion itself (control stall rate vs this) needs the control arm's
C1–C4, which is not this lane. Nothing here is a stock-lane or vehicle claim.

## 5. No-claim: witness tile verdict

Both runs crashed in the **host witness** with
`SIX witness exception: IndexError('list index out of range')` right after the
media open frame was captured and the HOME-injection script was staged
(`HOME_WIT_STAGE_INJ_OK`; the guest was executing the `HOMEZ` baseline block
when the log ends). Run summaries therefore say `open=False home=False` even
though the shipped MediaApp frame is real (`pixels=10712`, PNG above). The
tile open/HOME verdicts are **no-claim**, not failures of the B8 stub.

Exact next discriminating observation: fix the witness's HOME-injection output
parser to tolerate the empty fields it receives (`spec=`, `cmd=`, `vuc=`,
`missing=` empty → the `one()` helper indexes an empty list), then rerun the
same line; the B8 markers above are already decisive and need no rerun.

## 6. Exact marker lines (from `console-exception-end.log`)

D3:

```
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_PROFILE_MOCK_READY det=1 single_client=1 user=1 op1_ticks=15 op2_ticks=45
NAC_PROFILE_MOCK_REGISTER det=1 n=1 client=1 seat=0 order=before_notify
NAC_PROFILE_MOCK_REGISTER det=1 n=1 client=1 seat=0 order=before_notify dup=1
NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=1 client=1 seat=0 user=1 since_register=15
NAC_PROFILE_MOCK_NOTIFY op=2 det=1 n=1 client=1 seat=0 user=1 since_register=45
NAC_PROFILE_MOCK_REGISTER det=1 n=2 client=1 seat=0 order=before_notify
NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=2 client=1 seat=0 user=1 since_register=15
NAC_PROFILE_MOCK_NOTIFY op=2 det=1 n=2 client=1 seat=0 user=1 since_register=45
NAC_MASTER_WAIT owned=1 wait=12s attempt=1 pid=1035 lived=0 comm=UIFwkMasterProc
SIX_PROFILE_STUB_COUNT register=0 det_register=3 skipped=0 promote=0
SIX_PROFILE_STUB_COUNT notify_op1=0 notify_op2=0 det_notify_op1=2 det_notify_op2=2
```

D4:

```
NAC_RT_PROFILE_MOCK_DET det=1 single_client=1
NAC_PROFILE_MOCK_READY det=1 single_client=1 user=1 op1_ticks=15 op2_ticks=45
NAC_PROFILE_MOCK_REGISTER det=1 n=1 client=1 seat=0 order=before_notify
NAC_PROFILE_MOCK_REGISTER det=1 n=1 client=1 seat=0 order=before_notify dup=1
NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=1 client=1 seat=0 user=1 since_register=15
NAC_PROFILE_MOCK_NOTIFY op=2 det=1 n=1 client=1 seat=0 user=1 since_register=45
NAC_PROFILE_MOCK_REGISTER det=1 n=2 client=1 seat=0 order=before_notify
NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=2 client=1 seat=0 user=1 since_register=15
NAC_PROFILE_MOCK_NOTIFY op=2 det=1 n=2 client=1 seat=0 user=1 since_register=45
NAC_MASTER_WAIT owned=1 wait=14s attempt=1 pid=1019 lived=0 comm=UIFwkMasterProc
SIX_PROFILE_STUB_COUNT register=0 det_register=3 skipped=0 promote=0
SIX_PROFILE_STUB_COUNT notify_op1=0 notify_op2=0 det_notify_op1=2 det_notify_op2=2
```
