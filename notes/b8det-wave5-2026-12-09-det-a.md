# B8 v2 det arm, runs D1–D2 (wave 5, det-a)

**Lane:** `zeron/w4-b8det-d1`, worktree `/private/tmp/nac-w4/b8det-d1`, QEMU slot 2
(`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2`), agent `b8det-det-a`, 2026-12-09.
**Arm:** treatment `NAC_PROFILE_DET=1` (deterministic single-client stub,
`notes/b8-det-2026-12-08.md`). **Runs:** D1 `/tmp/w5/b8-d1`, D2 `/tmp/w5/b8-d2`,
sequential, one lane, `NAC_RT_MEM=1G NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0`.
**Image rebuilt in this worktree:** `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`
(`tools/zig` is gitignored and was symlinked from the main checkout to build).
`emulator-rt/images/rt.cpio.gz` sha256 =
`aefdb63b060d6c03e3ba4bf09e5fa88018a2f180ab09e07b90a98e49a6a60a97`;
`emulator-rt/guest/libNacProfileMock.so` sha256 =
`c60a5455f8d091ee8ab7b9bfe09f43fcd4926b5c4242d5e36b24712f5a22ae02`
(the det marker strings are present in it, so the arm is not inert by binary).

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. This note is about the guest-side stub and
master ownership only; the witness's tile verdicts are a separate no-claim.

## Verdict

- D1 and D2 are **LIVE det-arm runs** (both arm-live markers present) and both
  end with **`NAC_MASTER_WAIT owned=1`** (no `START_FAILED`).
- det-arm subtotal in this lane: **owned 2/2**. The full det arm is 4 runs
  across two agents (D3–D4 in `b8det-d2`); I do not claim the arm aggregate
  or the treatment verdict — the lead fills that from both halves plus the
  control arm (`b8det-c1..c4`).
- Both witness runs ended `tag=exception` (`IndexError('list index out of
  range')`) with media `open=False home=False` despite `pixels=10712 >
  threshold=8000`. **No G2 claim** from these runs.

## Per-run markers

| marker | D1 (`/tmp/w5/b8-d1`) | D2 (`/tmp/w5/b8-d2`) |
|---|---|---|
| arm-live (hmi-start) | `NAC_RT_PROFILE_MOCK_DET det=1 single_client=1` | same |
| arm-live (stub) | `NAC_PROFILE_MOCK_READY det=1 single_client=1 user=1 op1_ticks=15 op2_ticks=45` | same |
| first REGISTER | `NAC_PROFILE_MOCK_REGISTER det=1 n=1 client=1 seat=0 order=before_notify` | same |
| first NOTIFY op=1 | `NAC_PROFILE_MOCK_NOTIFY op=1 det=1 n=1 client=1 seat=0 user=1 since_register=15` | same |
| NOTIFY op=2 | `n=1` then `n=2`, both `client=1 … since_register=45` | same |
| `NAC_PROFILE_MOCK_SKIPPED` count | 0 | 0 |
| master outcome | `NAC_MASTER_WAIT owned=1 wait=14s attempt=1 pid=1019 lived=0 comm=UIFwkMasterProc` | `NAC_MASTER_WAIT owned=1 wait=17s attempt=1 pid=1017 lived=0 comm=UIFwkMasterProc` |
| START_FAILED | absent | absent |
| `SIX_PROFILE_STUB_COUNT` | `register=0 det_register=3 skipped=0 promote=0` / `notify_op1=0 notify_op2=0 det_notify_op1=2 det_notify_op2=2` | same |
| witness tag | `exception`, `pass=False`, media `open=False home=False` | same |
| boot_time_s | 78.5 | 79.8 |

Edge check per boot: the first `REGISTER` (`n=1`, `client=1`) precedes
`NOTIFY op=1` (`n=1`, `client=1`), and `since_register=15` proves the notify
post-dates that registration. The second registration is the same client
(`dup=1`, then `n=2`), and det mode re-arms exactly one more pair for it
(`n=2` op=1/op=2) as designed; no `SKIPPED`/`PROMOTE`, one client throughout.

## Decision-table reading (`b8-det-2026-12-08.md` §5)

What these two runs fill in: the **det arm** shows owned=1 with the
`NAC_PROFILE_MOCK_*` edge evidence (REGISTER before NOTIFY op=1, same client
id, equal `n=`, exactly the pair counts above).

- If the full det arm is owned ≥3/4 **and** the control arm is owned 0–1/4 →
  "accept the treatment" (the stub's timing was the lost `[0xf5]`).
- If the control arm is owned ≥3/4 → the lane was healthy; no statement about
  the treatment, repeat with more boots.
- If a det boot stalls with `NOTIFY op=1` present to the right id → next target
  is the user-switch service leg, not the provider.

I supply only the det half (2 of 4); no aggregate verdict is claimed here.

## No-claim items

- **Witness/G2:** both runs `tag=exception`; the `IndexError` aborts the tile
  verdict after the media frame was captured. Next discriminating observation:
  the exception stack in `console-exception-end.log` and a clean-verdict rerun.
- **Causation:** owned=1 in these two boots does not by itself show the det
  stub removed a stall; that needs the control arm's stall rate.
- `/tmp/w5` is ephemeral; the console logs and summaries are copied under
  `evidence/b8det-wave5-det-a/{d1,d2}/`.
