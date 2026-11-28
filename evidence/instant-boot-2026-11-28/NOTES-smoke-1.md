# smoke-1 — failed run, preserved 2026-11-28

Mode `smoke`, label `smoke-1`. No interaction claim comes from this run.

## What passed

- Cold boot on the stock `snapshot=on` graph, all markers.
- `savevm nacready`: **0.17 s** loadvm (load-request → return), validated by
  `info snapshots` (VM_SIZE 404 MiB, nonzero) — QEMU-level restore OK.

## What failed

- **Post-restore interaction: no fresh post-epoch frame within 90 s.** The
  input-ready deadline expired with `hmi.generation` still at the barrier
  epoch, so no tile click, no app frame, no HOME — the run is a **no-claim**
  for tile-open/HOME.

## Root causes found (3, all fixed on this branch)

1. `rt_viewer.save_png`/`save_ppm` raised
   `RuntimeError("no composited frame to save yet")` when `composited_frame`
   was still None after the barrier; the interaction paths only caught
   `OSError`, so the exception escaped, killed the witness loop, and the
   evidence JSON was then lost in `finish()`. Fixed: both now return quietly
   (stderr note) when there is no frame yet.
2. `json.dumps(result)` in `finish()` crashed on the `hmi_generations` **set**
   inside `phases` → `TypeError: Object of type set is not JSON serializable`
   → the evidence JSON was silently lost. Fixed: `finish()` writes through
   `write_evidence()` (never raises) and `json_safe()` converts sets to
   sorted lists recursively.
3. Smoke epoch off-by-one: `drop_all_streams` returned the **post-bump**
   generation, but the fresh-check is `generation > epoch` — the first
   post-barrier frame lands exactly at `epoch` and was rejected, starving the
   interaction. Fixed: the barrier returns the **pre-bump** generation; the
   test contract now asserts `assertGreaterEqual(epoch, gen_before)`.

## Retry

v2 (`--label smoke-2`) queued with the fixed harness. Evidence for v2 lands
in this directory as `instant-smoke-smoke-2.json` etc. This file stays as the
record of the v1 failure.
