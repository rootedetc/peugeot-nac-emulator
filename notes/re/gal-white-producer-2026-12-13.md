# GAL white producer — root cause and fix (Wave 61, 2026-12-13)

- Lane: `zeron/fleet-w61-libgal-whitefix` (fresh from `c5cf0eca`) ·
  Offline only: **no QEMU run, no push, no firmware bytes touched**.
- `vehicle_tested=false` · `installable=false` ·
  `installability_verified=false`
- Runtime input (read-only): `/tmp/w61-lvds-default-slot3/console.log` +
  `result.json` (preserved in `evidence/gal-whitefix-2026-12-13/`; the diag
  PPMs were cleaned from /tmp before this analysis — their pixel stats are
  quoted from `result.json`: diag-04..07 = 1,382,400/1,382,400 non-black at
  1920×720, i.e. the white page reached scanout).

## 1. Symptom (slot 3, `--stock-os` + `NAC_STOCK_GAL_SHIM=1`)

The physical framebuffer went from black to uniform white at 1920×720. The
serial `gal:` trace (Sol's diagnostic, commit `c5cf0eca`) captured the shim's
complete runtime activity — 19 lines, one init pass:

```
gal: setbuffer          fmt=0x000000d4 (212)  stride=0x00001e00 (7680)   <- fb wrap
gal: construct          w=0x00000780 (1920)   h=0x000002d0 (720)
gal: settarget          addr=0x45700000                                  <- real fb smem, matched
gal: setgenericsource   fmt=0x000000d3 (211)
gal:   src-addr=0x00000000
gal:   source unmatched
gal: fill no-bound-source
gal:   color=0xffffffff
gal:   dst-phys=0x45700000
gal:   left=0 top=0x2d0 right=0x780 bottom=0x5a0                        <- fb page 1
```

The composite pass ran during plugin init (before `sd_notify`), targeted the
fb's back page (0,720)–(1920,1440), and the shim's no-source fallback filled
it with the recorded global color (white); the plugin then panned to that
page — the uniform-white scanout. The fill was **fabricated pixels**, a D8
violation introduced by the shim's fallback, not stock behavior.

## 2. Stock intended semantics (static RE, `decomp/appshow/dis/wlxs-viv-output.asm`)

1. **Every surface has a bus address from Lock.** The plugin's
   buffer-resolve helper `0x44c8` (called at `0x12168` right before
   `SetGenericSource`) checks the cached address cell `obj+0x1c`; when it is
   zero it calls `gcoSURF_Lock(surf, &Physical=&sp+0x1c, &Logical=&sp+0x24)`
   (`0x4508`) and on success stores the **Physical output** back into the
   cell and sets the locked flag (`0x4608: strb r2=1,[r4,#0x20]; 0x460c:
   str r0,[r4,#0x1c]`). The cell is cached until it goes zero again
   (`0x44e0..0x44e8`).
2. **The 2D pipeline addresses surfaces through that cell**: `SetTarget`
   reads it as a value (`0x50f0: ldr r1,[r2,#0x1c]`), `SetGenericSource`
   (`0x12184: add r1,r6,#28`) and `FilterBlitEx2` (`0x6a20` block) pass its
   address as the plane-address array. In stock, galcore supplies the
   address at allocation (`gcoSURF_Construct`) or user-memory mapping
   (`gcoSURF_MapUserSurface` — called by the plugin at `0xd2f8` right after
   `Construct` at `0xd24c`, with `Physical = -1` = "map it").
3. **The white global color is a source multiplier, not a fill.** Both
   `gco2D_SetSourceGlobalColorAdvanced` call sites (`0x11ff4`, `0x12a1c`)
   load `mvn r1,#0` (0xffffffff) and sit inside composite passes that always
   bind a real source via `SetGenericSource` (the repaint callback
   `0x174b4 → 0x11c50` path per the STATUS audit). White × source =
   identity; the plugin imports no `gco2D_Clear`. **A Blit with no bound
   source never occurs in stock** — the fill fallback was reachable only
   because of the shim's own defect.

## 3. Root cause (confirmed shim defect)

`gcoSURF_Construct` allocated a CPU backing but no bus address;
`gcoSURF_Lock` therefore reported `Physical = 0`; the plugin cached 0 into
its address cell; `SetGenericSource` read `Addresses[0] = 0`;
`resolve_surface(0) = NULL`; the source went unbound; the fallback filled
white. **The first missing real surface** was the Construct'd 1920×720
X8R8G8B8 (211) source of the init composite.

## 4. Fix (this branch)

1. **Synthetic GPU address space** (`gal_phys_alloc`): a 1 MiB-per-surface
   bump allocator at `0x60000000` — far from the real fb bus address
   observed at runtime (mxsfb CMA at `0x45700000`). `surf_bind_address()`
   implements the stock invariant "every surface with pixels has an
   address": a real bus address handed in wins (fb `smem_start`, GPU
   handles), otherwise a synthetic one is assigned once and kept stable
   across re-buffers so an already-cached plugin cell stays valid.
   Assigned in `gcoSURF_Construct` (allocated backing), `gcoSURF_Lock`-fed
   unchanged, `gcoSURF_MapUserSurface` (`Physical == -1` = map → assign),
   and `gcoSURF_SetBuffer` (`Physical == 0` → assign; a later real physical
   still replaces it).
2. **No fabricated fills**: `fill_region` and the no-source Blit fill
   branch are removed. An unbound-source Blit now no-ops with a
   `gal: blit skipped no-source` trace line — a visible failure, never
   pixels (D8).
3. Trace additions: `construct` reports the assigned `phys=`;
   `mapusersurface` reports `phys=`.

Expected next QEMU behaviour: the init composite now binds the Construct'd
surface and composites its real bytes (fresh allocation = opaque black via
the X8-format alpha rule) — the screen stays black instead of white; when
winston composites real client buffers, real pixels follow the same path.
Whether stock's first frame carries a pattern (the `opaque-surface-pattern`
welcome surfaces) is a runtime question the next gated P0 witness answers;
nothing in this change draws it.

## 5. Regression tests (offline, all passing)

- `tests/test_nac_gal_soft2d.c`: **626 checks, 0 failures**, including the
  rewritten white-producer regression: the replayed stock resolve flow
  (Construct → Lock caches a resolvable synthetic address →
  SetGenericSource matches → Blit composites real bytes) now pins
  `frame != white`, black pixels, opaque alpha — the inverse of the old
  pinned white fill; plus the no-source Blit leaves every pixel untouched.
- Trace contract (`tests/test_nac_gal_soft2d.py`, 8/8): no
  `gal: fill no-bound-source` / `gal: source unmatched` lines may appear;
  `src-addr` must resolve from the synthetic space (range-asserted,
  `0x60……`); `blit skipped no-source` present; `cpu-unlock` pixel-0 sample
  = `0xff000000` (opaque black, was `0xffffffff` white).
- ARM build via `build_gal_soft2d.sh`: exit 0
  (sha256 `62ddf8ce…8027d`, 67,112 bytes, gitignored
  `emulator-rt/guest/libGAL.so`); ELF contract + plugin import cross-check
  green.

## 6. Remaining runtime-verify items

1. The gated P0 witness re-run: white gone, centre stays black until real
   client buffers composite; `gal:` trace shows `source matched` at init.
2. Whether the stock init composite's source surface is expected to carry
   pattern content (WelcomeSurface) — if the next run still shows black
   where stock shows a pattern, the next discriminator is where that
   surface's bytes should come from (the plugin's Lock+memcpy fallback
   vs the compositor's own attachment), NOT a shim-side fill.
3. The zero click-delta (input causality) is a separate lane; untouched.

Evidence: `evidence/gal-whitefix-2026-12-13/` (console.log + result.json
copies of the read-only slot-3 run; this note).
