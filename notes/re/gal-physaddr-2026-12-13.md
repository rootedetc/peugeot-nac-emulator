# GAL synthetic address space — overlap/review fix (Wave 61, 2026-12-13)

- Lane: `zeron/fleet-w61-gal-physaddr` (fresh from `ccb6b172`) ·
  **Offline only: no QEMU run, no push, no firmware bytes touched.**
- `vehicle_tested=false` · `installable=false` ·
  `installability_verified=false`
- Follow-up to the white-producer fix (branch `zeron/fleet-w61-gal-physaddr`,
  based on the integrated `a85ac1b3` + `ccb6b172`). Runtime status from the
  lead: the re-run slot 3 witness now reports the init composite's source as
  **matched** — the white producer is gone. This note reviews the address
  allocator that fix introduced and corrects it before real multi-surface
  compositing starts.

## 1. Review findings on the 1 MiB step allocator

The white-producer fix assigned synthetic GPU addresses with a fixed
1 MiB-per-surface bump step. Three defects, all confirmed by review and
reproduced in host regressions:

1. **Under-sized steps (the real bug).** A 1920×720 X8R8G8B8 surface spans
   1920·4·720 ≈ 5.3 MiB per page; the resolution range covers the
   double-buffered span (stride·2·h + slack ≈ 11 MiB). With a 1 MiB step,
   the addresses of the 6th-and-later fb-sized surfaces fall INSIDE earlier
   surfaces' ranges, and first-match iteration resolved them to the wrong
   (earliest, range-covering) surface — `SetGenericSource`/`SetTarget`/
   `FilterBlitEx2` would bind and write the wrong surface as soon as real
   multi-surface compositing starts (fb-sized client buffers, more than one
   output page). The slot 3 re-run did not hit this only because its init
   pass creates a single synthetic surface.
2. **No reuse.** Addresses were never recycled after `gcoSURF_Destroy`, so
   long compositor sessions creep toward the 32-bit synthetic ceiling.
3. **Wrap/exhaustion.** The bump guard stopped advancing at the top of the
   32-bit space but kept returning stale bases near the ceiling — a
   wraparound alias hazard rather than a clean "no address" answer.

A second review pass also exposed an allocator-state hazard in the test
harness (and, by symmetry, any future reset path): rewinding the bump
pointer while stale block records persisted allowed duplicate bases across
block slots. The production path (bump only ever advances) did not have
this, but the invariant now holds everywhere by construction.

## 2. Corrected design (this branch)

- **Size-adaptive blocks**: every synthetic allocation reserves the
  surface's full addressing range — `stride · (2·h) + 64` bytes (the
  double-buffered span the resolver may address; h still unknown after a
  bare `SetBuffer` falls back to three 720-line pages), with a 4 KiB
  minimum. Live ranges are therefore **disjoint by construction**.
- **Reuse**: `gcoSURF_Destroy` releases the block; the allocator reuses
  freed blocks first-fit (whole block) before bumping.
- **Exhaustion**: the bump is 4 KiB-aligned under a `0xF0000000` ceiling
  (2.25 GiB of synthetic space, far from the real fb CMA observed at
  runtime); allocation refusal returns address 0 = an **address-less
  surface**, which degrades to the existing honest paths (recency source
  binding, unbound-source no-op blit) — never to a wraparound alias.
- **Overlap defence in the allocator**: a fresh bump skips past any
  recorded block that would overlap, so a stale/rewound state cannot alias.
- **Exact-first resolution**: `resolve_surface` now matches an exact
  surface base (what the plugin's cached address cells hold) in a first
  pass, before any range pass — a real bus address that happens to fall
  inside another surface's range resolves to its owner, and range matching
  remains only for offset addressing (fb page pans, plane offsets).
- Real-address surfaces keep the computed double-buffer range
  (`phys_size == 0` marks "real memory"); synthetic surfaces bound their
  range by the reserved block.
- A real address handed in later (e.g. `SetBuffer` with the fb
  `smem_start`) releases the surface's synthetic block, keeping the block
  table and the address space coherent.

## 3. Regression tests (offline, all green)

`tests/test_nac_gal_soft2d.c` — **670 checks, 0 failures** — adding:

- `test_phys_nonoverlap_regression`: three fb-sized Construct'd surfaces
  must get pairwise-disjoint addresses, each at least one page (5.3 MiB)
  beyond the previous base; each surface's address and its page-1 offset
  must resolve to the owning surface (this is the test that failed against
  the 1 MiB step); exact cell values still win over covering ranges.
- `test_phys_reuse_after_destroy`: a destroyed surface's block is reused
  first-fit by the next same-size allocation.
- `test_phys_exhaustion_no_wrap`: with the bump at the ceiling and no free
  block, allocation returns 0 (no wraparound alias); the address-less
  surface still composites honestly through its real CPU backing via the
  recency-binding path.
- `test_resolve_exact_beats_range`: a real bus address inside another
  surface's range resolves to its own surface.
- The earlier white-producer replay and no-fill tests are unchanged and
  green; `test_noblit_switch` now fully unsets its environment override
  (an empty value is a non-NULL `getenv` hit and silently disabled every
  later blit in the test process).

`tests/test_nac_gal_soft2d.py` — 8/8 OK (host suite, ARM build through
`build_gal_soft2d.sh` to the gitignored delivered artifact, ELF ABI
contract, plugin 32-import cross-check, artifact-not-committed check,
descriptor-table `--verify` 72/72 in `tools/extract_gal_fmt_table.py`).

## 4. Remaining runtime-verify items

1. Gated P0 witness with multi-surface compositing: with several fb-sized
   surfaces live, `gal: settarget/setgenericsource` must keep reporting
   `source matched`/`addr=` values that resolve to distinct surfaces (the
   trace prints each construct's `phys=` for correlation).
2. Watchdog/throughput with fb-sized CPU blits (unchanged from the
   white-producer note's queue).

Findings only; no runtime run, no render claims.
