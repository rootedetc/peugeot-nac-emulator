# W86 generic FilterBlitEx2 damage window (offline candidate)

Branch `rootedetc/w86-filter-generic` on base `c9036432` (W85).
Code `6293e112`, tests `fbb1a35f`. No QEMU run, no runtime claim:
`vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

## Implemented semantics (observations from W83–W85, applied generically)

`emulator-rt/guest-src/nac_gal_soft2d.c`: a separate `filter_window()`
helper computes the FilterBlitEx2 destination window for an explicit
`DstSubRect`:

1. Translate: `window = (DstRect.left + DstSubRect.left,
   DstRect.top + DstSubRect.top, DstRect.left + DstSubRect.right,
   DstRect.top + DstSubRect.bottom)` — the stock fallback addition at
   libGAL `0x36289b1c` (W85 `emit.py` reproduces this translation).
2. Intersect with `DstRect`, then with the destination view bounds
   `[0,w) x [0,h)` of the offset-adjusted view. Any empty intersection
   (including an explicitly disjoint damage rectangle) yields zero
   writes and `GCVSTATUS_OK`.
3. Sample through the original `DstRect` scaling, never renormalized
   to the window: the 1:1 memcpy fast path applies only when source
   and original destination extents match; the scaled path maps each
   window pixel by its offset inside the full `DstRect`.
4. View/allocation gate (unchanged from the W83 comparison, now the
   default for explicit damage): whole-row offsets only, source rect
   inside the source view, declared storage limits; failure rejects
   the whole call with zero writes and no fallback binding.

Engine-clip interaction is mode-selected, never inferred from
geometry (the W83/W84 mode-1 disjoint exception is removed):

| Guest `NAC_GAL_FILTER_DAMAGE` | Explicit `DstSubRect` | Engine clip |
|---|---|---|
| unset or `1` (WINDOW, default) | separate filter window per steps 1–4 | not applied |
| `strict` | same window, additionally intersected with `g_2d.clip` | disjoint clip ⇒ zero writes |
| `0` or any other value (legacy) | ignored entirely, loose views + bound fallback | ordinary clip strictly applies |

A NULL `DstSubRect` and ordinary `gco2D_Blit` keep the exact
pre-existing behaviour in every mode (verified by tests below).

Basis and its limit: W85 executed the shipped software filter path
(libGAL `0x36288d64` via `0x36289b1c`) under disjoint/partial/
containing ordinary clips — it neither read nor changed the
engine-clip copies (engine+0x25b8, source-zero+0x434 rel. engine) and
programmed the translated damage into the separate window at
engine+0x12a8, while the ordinary clip path (`0x362a57a4`) programs
engine+0x1260. Whether a previously programmed 0x1260 also constrains
0x12a8 in real hardware rasterization is **not** established by that
software trace; WINDOW is therefore the software-verified default
with explicit `=0` (legacy) and `=strict` opt-outs, pending the gated
pixel-readback comparison listed under Open questions.

Overlay (`tools/build_gal_shim_overlay.py`): unset
`NAC_STOCK_GAL_FILTER_DAMAGE` packs no drop-in (guest default
WINDOW); any set value (`0`, `1`, `strict`) is propagated into
`wayland.service.d/zz-gal-damage.conf` so the `0` opt-out survives;
other values fail closed with `SystemExit`.

## Offline tests (exact commands and results)

Host C suite (includes the shim source; new `test_filter_damage`
fixture covers default/WINDOW vs strict vs legacy across
full/partial/disjoint/containing clips, scaled and unscaled
partial-edge damage (left/top/right/bottom), downscaling, oversize
clamping, explicit disjoint damage ⇒ zero writes, NULL unchanged,
ordinary Blit still strictly clipped, view/allocation rejection
(non-row offsets, past-last-row offset, source rect beyond view,
unresolved addresses without fallback, valid row offsets), invalid
damage rectangles, and legacy fallback binding):

```
cc -O2 -o $TMP/test_gal tests/test_nac_gal_soft2d.c && $TMP/test_gal
# nac_gal_soft2d: 7229 checks, 0 failures   (baseline c9036432: 2856)

cc -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all \
  -o $TMP/test_gal_asan tests/test_nac_gal_soft2d.c && $TMP/test_gal_asan filter
# nac_gal_soft2d filter: 5073 checks, 0 failures   (isolated, ASan/UBSan clean)

python3 -m unittest tests.test_nac_gal_soft2d tests.test_native_gal_shim
# Ran 72 tests — OK  (8 soft2d incl. native host run + ARM ELF contract;
# 64 native shim incl. overlay drop-in propagation/validation)
```

The full-suite ASan run still stops at the pre-existing
double-destroy heap-use-after-free in `test_surface_metadata`
(`gcoSURF_Destroy` on an already-freed handle), reproduced unchanged
on the base commit before this branch; the `filter` argv selector
exists so the new damage cases are ASan/UBSan-clean in isolation.

## Open questions / remaining witness

1. Hardware interaction: does a previously programmed ordinary clip
   (engine+0x1260) constrain the filter window (engine+0x12a8) during
   rasterization? Needs the gated pixel-readback comparison W85
   specifies (same frames under disjoint/partial/containing clips).
2. Engine identity across threads (W84/W85): the shim keeps its
   singleton; only one acquisition was observed live. Unchanged here.
3. Pre-existing ignored FilterBlitEx2 parameters (tiling, rotation,
   declared width/height arguments) remain ignored; surface
   geometry from `SetBuffer`/`SetWindow` is authoritative, as before.

## Recommended next gated run (not performed here)

Same W83/W84 P0 probe and click (109,142) in Slot 3, twice on this
branch: (a) default — no `NAC_STOCK_GAL_FILTER_DAMAGE` (WINDOW), expect
the W84 mode-1 result (LOADING → Empty list on both pages, all
page-one bounded markers present) but now also with partial-clip
windows written in full; (b) `NAC_STOCK_GAL_FILTER_DAMAGE=strict`
control, expect the W84 strict result (page-one markers absent,
black scanout). Compare per-call bounded markers and independent RGB
diffs as in W84; snapshot hashes and slot cleanup as usual. A passing
(a) still does not prove question 1 for partial clips — the
readback comparison in question 1 remains the settling experiment.
