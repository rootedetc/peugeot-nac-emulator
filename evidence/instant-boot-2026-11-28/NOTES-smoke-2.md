# smoke-2 — interaction-incomplete, preserved 2026-11-28

Mode `smoke`, label `smoke-2` (first run on the fixed harness, commit `6b4727a`).
No interaction claim; the run is kept as evidence of the remaining blocker.

## What passed

- Cold boot: first real carousel frame **t=76.57 s** (nonblack=13983),
  `NAC_RT_COMBINED_CAROUSEL_READY` t=78.38 s.
- `savevm smoke` valid (**0.33 s**, VM state 423,624,704 B per
  `info snapshots`), `query-status: running`.
- Restore barrier: epoch=36 (pre-bump semantics now correct), router reset.
- `loadvm smoke` **0.18 s**, return text clean, `query-status: running`.

## What failed

- `t_input_ready_s` never set → no tile click, no app frame, no HOME.
  `reason: interaction-incomplete`, `load_to_input_ready_s: null`.
- The HMI stream cycled through generations 0–6 after the barrier
  (`hmi_generations` in the JSON) — the guest reconnected repeatedly instead
  of settling on one fresh connection.
- **`Guest launcher exited (1)`** — the guest tile launcher
  (`nac-tile-apps.sh`) exited rc=1 during the interaction window. This is the
  next diagnostic lead: the click path reached the guest but the launcher
  failed before any app stream could reconnect.

## Harness fixes confirmed working in this run

- `save_png: no composited frame yet; nothing to save` printed instead of
  raising (fix 1).
- Evidence JSON written on the incomplete path with all fields intact, sets
  serialised (fix 2).
- Barrier epoch returned pre-bump, fresh connection generation epoch+1
  observed (fix 3).

## Next

Diagnose the guest launcher rc=1 (`/tmp/nac-visible-vnv12v3y` logs are gone
with the tmpdir; rerun with the launcher log captured into the evidence dir)
and why the HMI stream churns generations instead of holding one post-restore
connection.
