# W83 follow-up — GAL clip / store / page-offset analysis (2026-12-15)

- Lane: offline analysis + host regression tests only. **No QEMU run, no
  firmware/QML/binary bytes touched, no render or acceptance claim.**
- `vehicle_tested=false` · `installable=false` ·
  `installability_verified=false`
- Inputs read: `emulator-rt/guest-src/nac_gal_soft2d.c` (the 32-symbol software
  libGAL), `tests/test_nac_gal_soft2d.{c,py}`, the W73 page-offset commit
  `60ecd639`, `evidence/w83-pan-2026-12-15/` (`README.md`, `centre.csv`,
  `guest-pan.csv`) and the stock plugin disassembly
  `decomp/viv-shim/wlxs-viv-output.asm` (clip build @0x569c–0x5718, second
  `gco2D_SetClipping` callsite @0x771c).
- The W83 note left two items open: "check `g_2d.clip` against `dr.top=720` and
  effective write bounds in `blit_region`" and "clip state and actual store
  counts were not measured". This note answers what can be answered offline
  and encodes each item as a host test; it does **not** name a cause.
- **Reviewed against the 2026-12-17 tree.** The note was written at
  `ac56a79047` (2026-12-15) and the shim has moved since: W86
  (`6293e112`) added the generic `FilterBlitEx2` damage window
  (`filter_window()`, default `NAC_GAL_FILTER_DAMAGE` WINDOW) *after* it, and
  this review added the `store_px`/`fetch_px` column bound the note lists as a
  candidate (§4). Both are recorded below (§1aW, §1bW) and pinned by
  `test_filter_damage_clip_matrix` (34) and
  `test_store_write_bounds_are_clamped` (32). The `nac_gal_soft2d.c:NNNN`
  offsets in this note are the 2026-12-15 ones; symbol names did not change,
  line numbers did.

## 1. Observations in the shim (code facts)

**O1 — clip is engine state and is sticky.** `gco2D_SetClipping`
(`nac_gal_soft2d.c:1456`) stores `g_2d.clip`/`has_clip` when `rect_ok` passes,
and otherwise clears `has_clip`. Nothing else in the shim sets or clears it.
`gco2D_Blit` (1546) and `gco2D_FilterBlitEx2` (1588) both apply the same
`g_2d.clip`, so a clip established by an earlier `Blit` also applies to every
later `FilterBlitEx2` until someone calls `SetClipping` again. **Since W86 this
holds only for the `DstSubRect == NULL` path — see O1aW.**

**O1aW — W86 `filter_window()` changes which clip a scaled `FilterBlitEx2`
sees.** With a non-NULL `DstSubRect` (the real plugin call @0x6a60 passes a
damage rectangle) `FilterBlitEx2` no longer intersects `dr` with `g_2d.clip`:
`filter_damage_mode()` picks WINDOW by default (unset / `"1"`), which builds a
separate window from `DstRect + DstSubRect` intersected only with `DstRect` and
the destination view bounds. `"strict"` additionally intersects the engine clip;
`"0"`/unknown and a NULL `DstSubRect` keep the legacy ordinary-clip path.
Consequence for the W83 inference in §2: **with the current default a stale
page-local clip cannot by itself suppress a scaled filter blit that carries a
damage rect**, so mechanism 1 now only applies to `Blit` and to
`FilterBlitEx2` calls without a damage rect. Pinned by
`test_filter_damage_clip_matrix` (34): identical call, four modes, four
outcomes.

**O1bW — `store_px` and `fetch_px` bound the column to the registered view
(this review, superseding O4).** Both reject `x >= s->w` when the surface
records a width; a wrapper surface records none (`w == 0`), so nothing is
bounded there. **Rows are deliberately not bounded:** a page offset is always a
whole number of rows (`filter_view` requires `rows * stride == offset`), so a
page-1 view legitimately starts at row 0 of its own page and an `h` bound would
drop every legitimate page-1 store. So the over-wide spill in O4 is closed, the
over-tall/`fetch_px`-row cases are not, and the 1:1 `memcpy` fast path still
bypasses `store_px` entirely. `test_store_write_bounds_are_clamped` (32) pins
the clamped column behaviour.

**O2 — the stock plugin's Blit helper sets the clip to the destination rect.**
At `wlxs-viv-output.asm` 0x569c–0x5718 the helper builds
`clip = {dstX, dstY, dstX+w, dstY+h}` (`r12`, `r2`, `r12+r9`, `r6+r2`) and
calls `gco2D_SetClipping` before `gco2D_SetSource`/`gco2D_Blit`. The
`FilterBlitEx2` callsite @0x6a60 issues **no** `SetClipping`, so the
`FilterBlitEx2` path runs with whatever clip the previous `Blit` left behind.
This is the only plugin callsite that sets a clip; there is a second
`SetClipping` @0x771c in the scaled `Blit` helper with the same shape.

**O3 — clipping happens only in destination space, before sampling.**
`blit_region` (707) clamps `dr` to `g_2d.clip`, recomputes `dw`/`dh`, and then
maps each surviving destination pixel back through the **original** `dr_in`
(`orig_dw`/`orig_dh`). A clipped pixel therefore keeps its source coordinate;
the clip does not shift or rescale the image. The 1:1 fast path (same format,
no alpha) does the same with `sx0/sy0` offsets and a `dw`-wide row memcpy.

**O4 (historical, see O1bW) — neither `store_px` (551) nor `blit_region`
clamps to the destination surface's own `w`/`h`.** `store_px` only rejects negative coordinates. A
destination rectangle wider than the surface therefore writes past the row and
into the next row (the stride is still honoured), and a rectangle taller than
the surface runs past its byte range. The 1:1 fast path bypasses `store_px`
entirely (`memcpy` per row), so the same gap applies there. Symmetrically,
`fetch_px` (467) has no upper x/y bound; an over-wide source rectangle reads
past the surface's logical range (only `count_src_nonblack` clamps).

**O5 — invalid clips disable clipping instead of drawing nothing.** Because
`SetClipping` clears `has_clip` when `rect_ok` fails, an empty rect
(`left == right` or `top == bottom`), an inverted rect, any negative
coordinate, a coordinate above 32768, or `Clip == NULL` all mean "no clip",
i.e. the next blit is drawn **unclipped**. Stock galcore's empty-clip
semantics are not verified by this repo.

**O6 — page offsets are byte deltas on the surface pointer, not coordinates.**
`SetTarget` (1426), `SetGenericSource` (1466), `SetBuffer` (1186) and
`FilterBlitEx2` compute `offset = addr - physical` only when `addr > physical`;
equality yields 0 and an address below the base also yields 0 (silent alias to
page 0). `Blit`/`FilterBlitEx2` advance the logical pointer by the offset but
leave the clip rectangle, the source rect and the destination rect in their
original coordinate spaces. A destination expressed as an **address** offset
with a page-local rect, or as a **rect** offset with an absolute clip, both
work; a rect offset combined with a page-local clip intersects to empty.

**O7 — the real-memory resolver covers two pages plus 64 bytes.**
`resolve_surface` (414) bounds a real-memory surface by
`stride·(2·h) + 64` (`3·720` rows when `h` is still 0). For a 1920×720 fb that
admits the page-0 and page-1 bases and also the page-2 base (the 64-byte
slack), but not `page2 + 64` and not page 3. A `SetTarget` for an unresolvable
address is kept in `pending_target_addr` and the **previous** target stays
bound with its old offset, so a following `Blit` silently writes the old page
(rect coordinates are unchanged).

**O8 — out-of-scope ASan findings (pre-existing, not introduced here).** Running
the host suite under `-fsanitize=address` reports (a) a heap-use-after-free read
in `surf_valid` (`gcoSURF_Destroy` on an already-freed handle, exercised
deliberately by `test_surface_metadata`'s double-destroy check) and (b) that an
undersized source allocation lets `fetch_px` read past its buffer (this was a
test-buffer bug in the new tests and is fixed; the shim side is O4). The
new clip/store/page tests alone run clean under ASan+UBSan (2320 checks,
0 failures) once the known double-destroy check is excluded.

## 2. W83 correlation — observation vs inference

- **Observed (evidence `w83-pan-2026-12-15/centre.csv`):** 13 centre
  `FilterBlitEx2` calls with source and destination byte offsets 0 and
  destination `left=320,right=1600`. Calls with `dst_top=720` left page 1
  black (0 RGB); calls with `dst_top=0` left 14,112 coloured pixels on page 0.
  Source RGB was 14,112 (then 7,175) in both groups, all with nonzero alpha.
- **Not measured:** `g_2d.has_clip`, `g_2d.clip`, `g_2d.target_offset` and the
  actual per-call store counts, exactly as the W83 note says.
- **Inference (unproven, two independent mechanisms fit the symptom):**
  1. a page-local clip (`bottom=720`) left from an earlier `Blit` intersects
     the absolute `dst_top=720` rectangle to empty (O1/O2/O3/O6);
  2. a clip and a destination rect expressed in different page spaces even
     when the clip is refreshed for the centre pass (O6).
  Both are reproduced offline (§3, tests 28/29). Neither is claimed as the
  cause: the page-0 calls succeeding only shows that the clip admitted `y=0`,
  not when the clip was set.

## 3. Regression tests added (offline, green)

`tests/test_nac_gal_soft2d.c` — **12819 checks, 0 failures** (2321 at this
note's own commit; the W86 damage-window tests and test 34 landed after it).
The same binary is clean under
`-fsanitize=address,undefined -fno-omit-frame-pointer
-fno-sanitize-recover=undefined`.
`python3 -m unittest tests.test_nac_gal_soft2d` — **8/8 OK** (host suite, ARM
build through `build_gal_soft2d.sh`, ELF ABI contract, plugin 32-import
cross-check).

Each test is labelled in-source:

- **CONTRACT** (behaviour the verified stock call sites/W83 trace support):
  - `test_clip_edge_intersections` (26): clip on each dest edge, clip inside
    the dest, clip == dest, disjoint clip; surviving pixels keep their exact
    source coordinate (no shift, no squeeze).
  - `test_clip_scaled_mapping` (27): nearest-neighbour `FilterBlitEx2` with a
    clip still samples with the original dest rect (`(4,4)←src(2,2)`,
    `(19,19)←src(9,9)`), clipped rows/columns untouched.
  - `test_clip_multi_rect` (31): one clip applies to every rect in a
    multi-rect `Blit`; a rect outside the clip writes nothing.
  - page-offset writes in `test_clip_page_space_mismatch` (28b/28c) and the
    existing `test_double_buffer_page1_offset` (25).
- **CHARACTERIZATION** (current shim behaviour where stock semantics are
  unproven; deliberate tripwires, not correct-behaviour claims):
  - `test_clip_page_space_mismatch` (28): page-local clip + absolute page-1
    rect stores nothing; the same page-1 destination as an address offset or
    with an absolute clip stores pixels.
  - `test_clip_sticky_across_paths` (29): `FilterBlitEx2` neither sets nor
    clears the clip; a page-local clip from a prior `Blit` suppresses an
    absolute page-1 `FilterBlitEx2`.
  - `test_clip_invalid_disables_clipping` (30): empty/inverted/negative/
    oversized/`NULL` clip clears clipping and lets the blit draw unclipped.
  - `test_store_write_bounds_are_clamped` (32, was ..._characterization):
    an 8-pixel rect on a 4-pixel-wide surface is clamped to its columns and no
    longer spills into the next row. The clamp is the verified decision O4
    asked for, so the assertion is inverted, not dropped.
  - `test_page_resolution_and_pending_target` (33): page-2 base resolves
    (64-byte slack), `page2+64` and page 3 do not; an unresolvable
    `SetTarget` leaves the old target bound and a later `Blit` writes page 0.

Added by this review (W86 reconciliation, §1aW/§1bW):

- **CONTRACT**
  - `test_filter_damage_clip_matrix` (34): one `FilterBlitEx2` call with a
    damage rect against a stale page-local clip — default WINDOW writes the
    page, `"strict"` writes nothing, `"0"` keeps ordinary clip semantics, and a
    NULL `DstSubRect` is always the legacy path.

Run offline: `cc -O2 -o /tmp/t tests/test_nac_gal_soft2d.c && /tmp/t`
(or the unittest above; it also runs with `NAC_GAL_SOFT2D_TRACE=1`).

## 4. Candidate next steps (candidates only — no fix is assumed)

1. **Runtime discriminator (lead's call, not done here):** log
   `has_clip`, `clip{l,t,r,b}`, `target_offset`, the pre-clamp `dr` and the
   actual stored x/y range + count for each centre `FilterBlitEx2`. That
   single record separates stale page-local clip (29) from a fresh
   wrong-space clip (28) and would also prove or refute the store-bounds
   question.
2. **Clip-space contract:** if stock galcore clips relative to the addressed
   surface origin, translate the clip by `target_offset` before intersecting
   (or keep the plugin's rect/clip in one space). Unproven — needs stock
   behaviour evidence first.
3. **Destination/source surface bounds:** the column half is done (O1bW:
   `store_px`/`fetch_px` reject `x >= w`). Still open: clamping `dr`/`sr` in
   `blit_region` and on the 1:1 `memcpy` fast path, and any row bound (blocked
   on how stock galcore numbers rows for an offset page).
4. **Invalid-clip semantics:** decide whether an empty/invalid clip must mean
   "draw nothing" (hardware-like) or "no clip" (current). Unverified.
5. **>2-page pans:** decide resolver coverage for `yres_virtual > 2·yres` and
   make an unresolved `SetTarget` fail visibly instead of silently keeping the
   old page.
6. **Source rect bounds:** the column half is done (O1bW); the row half is
   still open, together with the fast path.

## 5. What this note does not establish

No QEMU run, no witness verdict, no `pass`, no cause for the W83 page-1 centre
loss, and no statement about stock galcore's clip or write-bounds behaviour.
The tests above only pin the shim's current behaviour and the parts of the
stock contract this repo has evidence for.
