# W85 engine ownership and filter window

## Live observation

One strict slot 3 snapshot on 782803a8 used the W83 probe.py and a temporary
shim source copy with probe.diff applied. command.sh records the invocation
with out pointing to the private directory containing trace.c and probe.py.
No production source changed. From this directory run analyze.py with that
directory as its argument. Calls use Linux ARM gettid, return PC minus four
relative to plugin base inferred from the unique Get2DEngine site, and
handle equality. Raw addresses and thread IDs are omitted. Each B records
the first rectangle only. No raw firmware or frames are included.

All 65 records decoded. One acquisition at 0x16160 (non-null output cell),
then exactly two SetClipping/Blit pairs at 0x5718/58fc targeting page 1
then 0, then 60 FilterBlitEx2 at 0x6a60. All used one thread and handle.
The plugin writes context+0x34 at acquisition and reloads that field for
both paths (W84). Stock Get2DEngine reads TLS+0x14 at acquisition.
The shim always returns its singleton, but only one acquisition was seen,
so there is no evidence for aliasing two acquired engines here. This does
not measure stock engine pointers on hardware.

Every filter inherited [0,1920) x [0,720). All 31 bounded markers were on
page 0. None of the 29 page-one calls produced one. At console byte 195313
the page-one centre request carried relative [0,960) x [0,720).
Control 1 showed LOADING on page 0. Control 2 switched to black on page 1
before input. Post 1/2/3 showed black / Empty list / black on pages 1/0/1.
The bridge emitted one press and release at (1861,6471), no QMP errors.
The witness failed with input no-claim and two HOME signals. No carousel.

Slot 3 ran 18:09:04–18:12:42 UTC on Dec 15 including hash checks. Three-slot
cap, no prepare_rt seen at preflight or three-second samples. Live argv
showed snapshot=on. Independent before/after base hashes matched W84.
The shim hash matched the separate cross-build. No descendants, slot lock
or host qemu-system-arm remained. Vehicle and installation flags stay false.

## Stock ARM differential experiment

Run unoptimized Python (assertions enabled) with Unicorn 2.1.4 via
`uv run --no-project --with unicorn==2.1.4 python emit.py /path/to/libGAL.so`.
The script checks the shipped image hash and executes selected ARM ranges
in memory. It runs the setter, the ordinary clip call at 0x362a57a4,
the relative translation block at 0x36289b1c and the type-2 filter helper
at 0x36288d64 with its internal calls. These are isolated entries with
constructed buffers, format 211/212, linear tiling and synthetic capabilities.
The script intercepts state writes at 0x3628f984/8fa88 and returns success
for debug status, buffer reservation (local scratch) and 0x3628faa8.
It does not execute full dispatch, submission, GPU rasterization or scanout.

For both damage inputs the three clips (disjoint, partial, containing)
changed ordinary 0x1260 values. The filter neither read nor changed the
two clip copies (engine+0x25b8 and source zero +0x434 relative to engine).
All captured filter writes were equal across clips for each input.
Changing damage changed 0x12a8 as predicted, including the observed
[320,1280) x [720,1440) window. No 0x1260/1264 rewrite was observed.

The tested software path retains the ordinary clip and programs a separate
filter window. Preserve ordinary disjoint rejection and intersect translated
damage with the destination and allocation using the original scaling.
A disjoint explicit damage rectangle yields no writes. Never infer staleness
from geometry. Whether a previously programmed 0x1260 constrains 0x12a8 in
hardware still needs a pixel readback comparison across those three clips.
Until then keep strict rejection of valid engine clips and leave mode 1
experimental. The shim observation cannot resolve that hardware question.
