# P0 witness interruption record — slot 3 stale-lock recovery (2026-12-12)

**Sanitized evidence record, per the recovery request. No runtime verdict is
claimed for any run named here. `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Raw traces stay local under /tmp; nothing
raw is committed.**

## What happened (observed sequence)

1. The lead ran the gated P0 witness (`tools/native_p0_witness.py`, commit
   lineage `3961739f` on the lead branch) at lead commit `9f08daec` on
   **Slot 3** (`NAC_QEMU_SLOT_PREF=3`), output root
   `/tmp/w61-native-gal-target-slot3/` (context-only; NOT copied into the
   repo). The run reached the GAL-shim stock-wayland compose lane, the two
   previously-known Winston crashes were passed after the GAL ABI fixes
   (`0ab26d11`/`f8ec47e3`/`9b1fd882`/`9f08daec`), and the unmodified
   `wayland-viv-compositor` (pid 1496) loaded its full stock plugin set.
2. The witness's execution session then **disappeared** before
   finalization: no `result.json` was finalized in that output root, the
   witness process (and its executor) was gone, and the guest QEMU it had
   spawned was no longer running.
3. **Console only survived** as the durable artifact
   (`/tmp/w61-native-gal-target-slot3/console.log`): the run's raw evidence
   of what the guest reached. No frame/screendump was captured for that run
   (the pre-diagnostic-frame hardening in
   `notes/re/native-p0-witness-2026-12-12.md` §6 exists exactly to prevent
   this class of evidence loss next time).
4. The gate's Slot-3 lock dir was left stale: its recorded owner PID
   **16098** was dead (no live holder process). The **lead** performed the
   recovery manually and removed **only that exact dead owner's lock**
   (`/tmp/nac-qemu-gate.lock.slot3`, owner pid 16098), after verifying no
   QEMU and no owner process remained. No other slot's lock, and no live
   holder, was touched.

## Verdict claims

- **None.** The interrupted run is labelled a no-claim run: it produced no
  finalized `result.json`, no frame evidence, and no acceptance state. The
  witness's durable-partial design (explicit `not-measured` verdicts,
  `finalized=false`, `pass=false`) now guarantees this even when an executor
  is SIGKILLed mid-run.
- The stale-lock removal is **gate-ownership recovery**, not witness
  cleanup: the witness itself never removes or signals gate locks (enforced
  by `tools/test_native_p0_witness.py::LockSafety` offline checks and the
  ancestry-scoped `qemu_descendants()` implementation).

## Discipline going forward

- Witness cleanup = stop own process group + verify own descendants gone;
  nothing else.
- A dead gate lock (holder PID gone, no live QEMU) is recovered manually by
  the lead only, removing exactly that dead owner's lock, and is recorded as
  a sanitized note like this one.
- Raw console/frame traces stay in /tmp under the run's output root and are
  committed only as curated evidence with a verdict label; this record
  intentionally quotes only marker names and PIDs, no trace content.
