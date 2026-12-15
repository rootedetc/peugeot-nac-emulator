# W86 gated FilterBlitEx2 window witness (default WINDOW vs strict)

Branch `rootedetc/w86-filter-generic` at `b045f64d`. Both runs used the
W83 `probe.py` copied into each fresh private output directory and the
unmodified branch shim (no probe.diff). The click was (109,142), deadline
360 s, timing uncontrolled. Run `analyze.py` from this directory with the
window then strict raw directories; it reuses the W83 decoded-RGB
measurements and the W84 per-call damage/destination pairing
(`frames.csv`, `filters.csv`, `comparison.json`). Raw logs and frames are
retained locally outside Git.

Slot discipline: a factorial lane held slot 4 during the first launch, so
both runs pinned `NAC_QEMU_SLOT_PREF=5` with `NAC_QEMU_SLOTS=10` (the gate
clamps a preference above its slot count, so a `MAX_HOST_SLOTS=3` ceiling
would have forced slot 3; the ≤3-lane limit was instead held by actual
count — two QEMUs maximum, one during each run's own boot after the
factorial lane ended). No `prepare_rt` appears in either launcher log;
the gal block only zig-builds helpers and packs the RAM overlay. QEMU ran
only through `tools/qemu_gate.sh`; observed argv carried `snapshot=on` in
both runs.

Built shim (both runs, from this worktree's
`emulator-rt/guest-src/nac_gal_soft2d.c`):
`NAC_GAL_SOFT2D_BUILD ... bytes=77000
sha256=7267622884b650c87182aba4078de03138101f83ee7e064f99d4b0c01ab0f090`.
Overlay `gal.cpio.gz`: window run 77 members / 121775 bytes (no damage
drop-in; guest default WINDOW), strict run 78 members / 121824 bytes
(extra `zz-gal-damage.conf`), same `libgal_sha256`.

## Results

Window (default, damage env unset) **passed the P0 witness** at slot 5
(wall 217.6 s, finalized 18:40:58 UTC): rendering
`p0-genuine-compositing`, input `causal`, QMP errors none, `pass=true`.
All 60 FilterBlitEx2 destinations had bounded damage markers — 31 on
page 0 and all 29 on page 1 — including the narrowed centre window
[320,720)→[1280,1440) variant (`320 720 1280 1440`, 1 call). Zero
invalid-view markers. Pre/control/probe frames were byte-identical
(centre 14,112 lit pixels, LOADING) on both pages; post-1/2/3 had
identical centre hashes with 7,175 lit pixels (Empty list) on pages
0/1/0. Independent decoded-RGB differences against control-3 (and
identically against probe-1) were 55,619 / 20,988 / 20,988 pixels with
zero drift in every pre/control/probe frame. One press and release at
(1861,6471), two HOME signals. This verifies the generic WINDOW default
at runtime for the P0 touch witness; it does not show the six-tile
carousel, as in W83/W84.

Strict control **failed** at slot 5 (wall 212.7 s, finalized 18:44:51
UTC): rendering still classified `p0-genuine-compositing` but input was
`no-claim` and `pass=false`. Only 19 of 34 destinations had bounded
markers (9 of 18 page-one calls; the full-width centre windows under
the opposite page's clip were rejected). Control frames had black
centres (0 lit pixels); post frames stayed at LOADING (14,112 lit
pixels) on page 0 and never reached Empty list. Independent RGB
differences against control-3 were 48,736 / 14,112 / 14,112 (POST-1
already differed by the page presentation flip). One press/release,
two HOME signals, zero QMP errors. Same shim bytes as the window run —
the difference is solely the clip-intersection mode.

Independent `shasum -a 256` of `rootfs-sd.img` before and after each run
matched (`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`),
as did the witness-internal checks. Both witnesses verified descendant
cleanup; the slot-5 lock cleared after each run and the final host
check found no `qemu-system-arm`. The pre-existing slot-4 lock was
never touched. Vehicle and installation flags remain false
(`vehicle_tested=false`, `installable=false`,
`installability_verified=false`); no firmware/NAND/eMMC/SWL writes.

Remaining open item from W85/W86 stands: whether a programmed ordinary
clip (engine+0x1260) constrains the filter window (engine+0x12a8) in
real hardware rasterization. This differential shows the emulator's
observable stock-plugin behaviour requires the separate-window
semantics (strict reproduces the black page-one failure), but the
hardware pixel-readback comparison across partial clips remains the
settling experiment for silicon behaviour.
