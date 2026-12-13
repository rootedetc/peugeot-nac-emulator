# P0 native stock LVDS runs — sanitized evidence summaries (2026-12-13)

Seventeen P0 stock-OS witness runs (`tools/native_p0_witness.py`, mode
`stock-os-p0`, headless QMP + `snapshot=on`), preserved here as SANITIZED
SUMMARIES ONLY — the raw consoles/PNGs stay in `/tmp` (not committed; no raw
logs in the repo). Every summary carries the witness + launcher SHA-256 the
run actually used, cross-checked against the commit under test.

vehicle_tested=false · installable=false · installability_verified=false ·
all runs `snapshot=on` · QEMU SIGTERMed and verified child-free at the end
of every run.

## Runs

| Summary | Run dir (source) | Commit | Launcher SHA-256 (match) | Outcome |
|---|---|---|---|---|
| `p0-lvds-slot3.json` | /tmp/w61-native-lvds-slot3 | fe7105cb | `28d8f237…` (yes) | no-report |
| `p0-lvds-repeat-slot3.json` | /tmp/w61-native-lvds-repeat-slot3 | fe7105cb | `28d8f237…` (yes) | no-report (reproduces run 1) |
| `p0-lvds-default-A-slot3.json` | /tmp/w61-lvds-default-slot3 | c5cf0eca | `08feaa35…` (yes) | no-report |
| `p0-lvds-off-B-slot4.json` | /tmp/w61-lvds-off-slot4 | c5cf0eca | `08feaa35…` (yes) | no-report |
| `p0-scoped-gal-slot3.json` | /tmp/w61-p0-verify-slot3 | 9306d6a4 | `9d8db6f0…` (yes) | frame-dimensions / input no-claim |
| `p0-scoped-gal-diag-slot4.json` | /tmp/w61-p0-diag-slot4 | 9306d6a4 | `9d8db6f0…` (yes) | frame-dimensions / input no-claim (diag lane) |
| `p0-mesa-wayland-slot3.json` | /tmp/w62-p0-mesa-slot3 | 5cbadd51 | `1c7e968a…` (yes) | **p0-genuine-compositing** (sidebars lit) / input no-claim |
| `p0-mesa-wayland-diag-slot4.json` | /tmp/w62-p0-mesa-diag-slot4 | 5cbadd51 | `1c7e968a…` (yes) | **p0-genuine-compositing** (replicate, same frame) / input no-claim |
| `p0-vsync-carousel-slot3.json` | /tmp/w63-p0-carousel-vsync-slot3 | e8c8b3d8 | `1c7e968a…` (yes) | **p0-genuine-compositing** / input no-claim · **0** vsync timeouts · DateTimeDisp ok=1 · HOME 0x20 |
| `p0-input-fast-slot3.json` | /tmp/w63-p0-input-fast-slot3 | 9dbf1388 | `e8e06762…` (yes) | **p0-genuine-compositing** / input no-claim (seat-bound, content target) · 58.3 s report · 0 vsync timeouts |
| `p0-homefifo-slot3.json` | /tmp/w64-p0-homefifo-slot3 | caa61162 | `e8e06762…` (yes) | **p0-genuine-compositing** (HOME chrome: 19 °C, 12:14, both icons, both sidebars; nonblack=338098) / input no-claim · HOME FIFO reply type=2 · 0 vsync timeouts |
| `p0-homefifo-diag-slot4.json` | /tmp/w64-p0-homefifo-diag-slot4 | caa61162 | `e8e06762…` (yes) | **p0-genuine-compositing** (diag lane: 1280×720 centre surfaces blitted but black; nonblack=4256) / input no-claim · HOME FIFO reply type=2 · 0 vsync timeouts |
| `p0-touch-slot3.json` | /tmp/w68-p0-touch-slot3 | d1b14a05 | `46f508ee…` (yes) | **p0-genuine-compositing** / input no-claim · MT press+release reached seat 1 · 1 978 px change, all in the left status line, none at the click target · 0 failed units · 0 vsync timeouts |
| `p0-touch-diag-slot4.json` | /tmp/w68-p0-touch-diag-slot4 | d1b14a05 | `46f508ee…` (yes) | **p0-genuine-compositing** / input no-claim · MT press+release reached seat 1 · **50 900 px one-frame stock UI response** (apps-bar highlight + `LOADING…` dialog), gone by post-2 · 0 failed units · 0 vsync timeouts |
| `p0-w70-slot4-apps.json` | /tmp/w70-p0-slot4-apps | 121f658a | `b34df4d5…` (yes) | **p0-genuine-compositing** / input no-claim · MT press+release reached seat 1 · **sustained stock Notification Center** in post-1..3 (`24/11/2026` + blue divider + `Empty list`, 19 °C + apps icon) · `post_click_max_px=46 218` / `post_click_min_px=12 615` → `reaction_class=transient-reaction`, `causal=false`, `pass=false` · 0 failed units · 0 vsync timeouts |
| `p0-w70-slot3-settings.json` | /tmp/w70-p0-slot3-settings | 121f658a | `b34df4d5…` (yes) | **p0-genuine-compositing** / input no-claim · MT press+release reached seat 1 · localized **2 213 px** (witness) / 1 978 px (PIL) left status-line de-render, centre 0, click target unchanged → `localized-reaction`, `causal=false`, `pass=false` · `NAC_SHMSHOW_NO_MATCH name=HMI_2115 slots=0` · run-up marker absent both phases · 0 failed units · 0 vsync timeouts |
| `p0-w70-slot5-vuc.json` | /tmp/w70-p0-slot5-vuc | 121f658a | `b34df4d5…` (yes) | **no-report** (`report_timeout=true`, `frames_lit=false`) · persist lane: `sda` attached on usb-bus.0 + `ntw.ko` init, but **no `/dev/persist`** (`vuc_persist.ready=false`) · HMI clients failed (`uifwksurfacemanager` 11/SEGV), `NAC_FULLOS_BROKER_MASTER owner=0 wait=45s` · `pass=false` |

Runs 1–2 are the native stock LVDS boots at fe7105cb; runs A/B are the
NAC_STOCK_LVDS default-vs-opt-out pair at c5cf0eca (A: LVDS platform match
default-on via the GAL lane; B: `NAC_STOCK_LVDS=0`). The witness assigned
**Slot 3 to both A and B** (B's Slot-4 preference was clamped by the gate;
the run dir keeps the requested name — gate slot assignment is not
persisted, recorded as orchestrator-reported).

## Shared outcome (all four runs)

- **Verdict `no-report`** (`report_timeout=true`, `pass=false`): the stock
  report never ran; last confirmed stage `NAC_FULLOS_HMI_ASSETS_DONE`.
  Root cause chain (independently reviewed, see below): `nac-report.service`
  is `After=nac-broker.service`; the broker's oneshot was still inside its
  240 s HMI-wait loop when the witness budget (90.6–110.9 s wall) SIGTERMed
  QEMU; the 240 s `nac-report.timer` fallback also never fired.
- **White fill, cause UNRESOLVED:** after the 640×480 boot splash
  (#aaaaaa-on-black) and two uniform black 1920×720 frames, every
  pre/control/post frame is a uniform **#ffffff** fill (1,382,400/1,382,400
  px non-black, exactly 1 distinct colour, zero UI content). Identical with
  LVDS on and off, so the fill is not the LVDS platform match; what writes
  it is unbound (c5cf0eca adds tracing for exactly this).
- **Input zero delta ≠ delivery:** the QMP click at (960,360) produced a
  **zero-pixel** frame delta (`post_click_min_px=0`, `causal=false`) in all
  runs — recorded as a separate fact from delivery, which stays
  **`no-claim`** (QMP accepted the event with no errors; whether it reached
  the guest HID stack is unproven). Notably the A/B flips the tablet's
  input index: with LVDS on, the Continental gesture devices take
  input0/1/2 and the tablet lands on input3 (`kernel_bind_input0=false`);
  with LVDS off the tablet is input0 (`kernel_bind_input0=true`).
- **A/B display-stack contrast:** with LVDS on, the stock stack gets much
  further — `/dev/lvds_ts` (char 10:57) and the `lvds_display_driver` module
  appear, DispMgrDaemon stays alive and watchdog-pinging (monotonic
  22.7→47.1 s) and `DisplayManager` is bus-owned from the second observer
  sample on. With LVDS off, `/dev/lvds_ts` never appears, DispMgr never
  pings (WatchdogTimestampMonotonic=0 in every sample) and
  `ovip-core-ssw-display-manager.service` enters failed state.
  `DisplayConfigurationService` stays unowned in every sample of every run.
- In all runs the HMI app unit (stock ExecStart `-platform wayland`, the W5
  substitutions skipped on GAL boots) enters failed state with `status=127`
  after its wayland client disconnects; the OnFailure enqueue fails with
  "Cannot assign requested address" (`recovery@` masked in this lane).
- The late (~90–110 s) witness readback finds no live
  winston/DispMgrDaemon/SurfaceManager processes in any run, while the early
  passive observer saw DispMgr alive — exit times/causes are not in the
  consoles (unknown).

## Readiness times

Per-run guest-kernel-second readiness tables (boot splash → initrd → rootfs
→ stage → bus → GAL stub/bind → HMI assets → broker) are in each JSON under
`readiness_times_guest_s`. They are lower bounds: each is the last kernel
timestamp before the marker, and the kernel goes quiet after ~25 s, so late
markers are unbounded above in these consoles. Repeat run 2 tracks run 1
within ~1–2 s per stage; the A/B pair likewise.

## Reviews carried out with this evidence (independent)

1. **Default/opt-out offline tests:** all green at c5cf0eca —
   `tests.test_native_gal_shim` 28/28 (includes the LVDS default-on,
   `NAC_STOCK_LVDS=0` opt-out and diag-keeps-LVDS-off pins),
   `tests.test_run_real_defaults` + `tests.test_stock_startup_order` +
   `tests.test_stock_masks` 50/50, `tools/stock_full_boot.py --check` PASS.
   `tools/test_qemu_rt3_stock.py` is 23/23 only with `NAC_RT_STREAM_PARK=0`
   in the environment (the fleet-brief default); without it the park
   hostfwd changes the pinned diagnostic argv — environment-sensitive, not
   a regression.
2. **report-service blocked prerequisites:** `nac-report.service`
   (`After=multi-user.target nac-prepare.service nac-broker.service`,
   `DefaultDependencies=no`) was blocked by `nac-broker.service`: the
   broker oneshot (`broker.sh`) never left its
   `NAC_FULLOS_BROKER_HMI_SECS` (default 240 s) wait loop because the HMI
   app died (status=127) and never owned its internal service — no
   `NAC_FULLOS_BROKER_HMI` line ever printed. multi-user.target and
   nac-prepare.service were reached/done in every run. The 240 s
   `nac-report.timer` fallback exceeds the witness budget, so the report
   could not have run inside these budgets even without the broker block.
   No fix applied here (review only).

## W62 follow-up — scoped libGAL bind runs (9306d6a4)

`p0-scoped-gal-slot3.json` (/tmp/w61-p0-verify-slot3) and
`p0-scoped-gal-diag-slot4.json` (/tmp/w61-p0-diag-slot4) are the first runs in
this directory whose stock report stack completes: `NAC_FULLOS_REPORT_BEGIN`
at ~62–65 s, `NAC_FULLOS_REPORT_DONE` at ~304 s (slot 3) / ~320 s (slot 4),
`report_timeout=false`, **0 failed units**. The status=127 defect documented
above is gone because `build_gal_shim_overlay.py` now scopes the software
libGAL only to `wayland.service`
(`LD_LIBRARY_PATH=/tmp/nac/gal-shim`) instead of bind-mounting it over
`/usr/lib/libGAL.so` for every process, so the HMI keeps resolving the real
symbols and `ovip-sys-hmi-uifwkappprocess.service` stays active/running.

Rendering is unchanged in kind: every 1920x720 pre/control/post frame is
exact-dims and uniformly dark (`frames_lit=false`, `nonblack=0`), so the
witness stops at `verdict="frame-dimensions"` and `pass=false`; the only lit
frame is the 640x480 boot splash. Input stays `no-claim` (zero-delta click).
`rootfs_integrity.sha_match=true` in both runs (`snapshot=on`).

Both runs also carry the pre-fix stall this branch fixes: the mock
net/nav hook waited `240 s` for `/tmp/.X11-unix/X0` even though this lane
condition-skips `nac-xvfb.service` on purpose
(`NAC_MOCK_NET_ENV_READY xvfb=0 net=1 wait=240s`, twice per boot because
`nac-mock-net.service` and `nac-mock-nav.service` both source
`40-nav-internet.sh`). `nac_mock_w4_env_wait` now skips the X half when the
`/run/nac-full/with-gal-shim` marker is present (marker `xvfb=n/a`) and the
legacy Xvfb lane keeps the exact original contract; offline coverage is in
`tests/test_native_gal_shim.py::MockNetEnvWaitShimAware`.
The separate `NAC_MOCK_NAV_NET_HMI_WAIT` loop in the same worker (it looks for
`NAC_RT_HOOK_eglSwapBuffers` in `/tmp/nac-combined-hmi.log`, which this lane
never writes) is unchanged: nothing is ordered on it and it only bounds how
late the optional app autostart/nav staging runs.

## Milestone #3 — Mesa Wayland client stack renders stock chrome (5cbadd51)

`p0-mesa-wayland-slot3.json` (/tmp/w62-p0-mesa-slot3) and
`p0-mesa-wayland-diag-slot4.json` (/tmp/w62-p0-mesa-diag-slot4) are the first
runs in this directory that put **real UI pixels** on `/dev/fb0` from the
unmodified stock stack: the witness reports
`rendering.verdict=p0-genuine-compositing`, `frames_lit=true`: 15 of the 21
frames are exact-dims 1920x720 with `nonblack=335891`, 5 more full-size frames
are dark (the pre-report window) and the last one is the 640x480 boot splash.

vehicle_tested=false · installable=false · installability_verified=false ·
`snapshot=on`, rootfs `sha_match=true` (`6c83c8b1…`), 0 tracked failed units
(`bluetooth.service` still fails 7x and is in `KNOWN_FAILED_UNITS`), QEMU
SIGTERMed and verified child-free. Note the witness keeps `pass=false`: its
gate also needs a causal input response, which this lane does not have.

What changed vs the `p0-scoped-gal-*` runs (9306d6a4): the HMI client units
(`uifwkappprocess`, `systemapp`, `uifwkmasterprocess`) now get a Mesa 13.0.6
softpipe client stack (`LD_LIBRARY_PATH=/tmp/nac-mesa-client`,
`LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so`, `EGL_PLATFORM=wayland`,
`GALLIUM_DRIVER=softpipe`, `LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri`) while
`wayland.service` keeps the stock compositor plus the scoped 32-symbol libGAL
shim. Buffer path is Mesa softpipe → `wl_shm` → Winston
(`libwlxs-viv-output.so`) → `/dev/fb0`. Neither run created `winston`.

### Committed frame

| File | Source frame | Size | SHA-256 | Content |
|---|---|---|---|---|
| `p0-mesa-wayland-slot3-pre1.png` | `/tmp/w62-p0-mesa-slot3/pre-1.png` (byte-identical to pre-2/3, control-1/2/3, post-1/2/3 and diag-07..12, and to the Slot 4 run's frames) | 1920x720, 304 984 B | `5d6a6b5da00ab5208b8144db334ce6c53ae211834634123b5b7d80a4e433d086` | left + right stock sidebars (dark-blue gradient panels with accent separator lines and small icon marks), centre black |

It is an in-emulator QMP screendump of `/dev/fb0` (no host-side drawing, no
pre-rendered asset). Independently recounted here: 335 891 non-black px —
168 178 in x≤318 (left sidebar), 167 526 in x≥1602 (right sidebar), 187 px in
the centre strip (edge anti-aliasing of the separators); 320 px brighter than
RGB-sum 300, peak pixel RGB(4,142,229). All 9 pre/control/post frames are the
same image, i.e. the display is a **static** composite in this window.

### Still open (do not over-read this evidence)

- **Left/right sidebars render; the centre carousel / centre UI is black.**
  Nothing in these runs shows a centre surface being committed.
- **Input causality is open.** The QMP click at (960,360) changed no pixel
  (`anim_floor_px=0`, `post_click_min_px=0`), so `input.verdict=no-claim`
  stands; delivery to the guest HID stack is still unproven.
- **Per-client surface lifecycle is not observable here** — these consoles
  carry no `UISM Surf` / `zones.uifwk` records, so three live client processes
  plus one static composite is what is proven, not three clients each
  presenting.
- The two runs predate `87599a35`, so they still show the `240 s`
  mock net/nav `xvfb=0` X-wait twice per boot.
- Client-side loader detail: the diag lane's `LD_DEBUG=bindings` output for the
  three HMI clients goes to per-pid `/tmp/nac/gal-diag-ld.*` files that the
  run dir does not capture; the clean console is therefore not proof of a
  clean client bind. See `notes/re/w63-mesa-client-audit-2026-12-13.md`.

## W63 wave — LCDIF VSYNC model, fast report, seat-bound input (e8c8b3d8 / 9dbf1388)

Two further Slot-3 runs, both `snapshot=on`, both
`verdict=p0-genuine-compositing`. The frame they produce is still the W62
image (byte-identical to `p0-mesa-wayland-slot3-pre1.png`, nonblack=335891,
black centre), so no new PNG is committed; what is new is the vsync wait path,
the timing, and the input path.

vehicle_tested=false · installable=false · installability_verified=false ·
rootfs `sha_match=true` (`6c83c8b1…`), 0 tracked failed units
(`bluetooth.service` still fails 6x and is in `KNOWN_FAILED_UNITS`), QEMU
SIGTERMed and verified child-free in both runs.

### What each run adds

- **`p0-vsync-carousel-slot3.json`** (e8c8b3d8, wall 346.1 s) — QEMU now
  models the LCDIF VSYNC-edge interrupt mxsfb waits on (`aa7fd015`,
  `tools/patches/qemu-11.1.4-lcdif-vsync.patch`): **0**
  `mxsfb 2400000.lcdif: mxs wait for vsync timeout` lines in the whole boot,
  down from the patch header's **303x slot 3 / 318x slot 4** (the W62 Mesa run
  in this directory still shows 7). The stock DateTimeDisp PCL is fully seeded
  (`NAC_DATETIMEDISP_DONE ok=1`, `SettingsSharedMemory::getDateTimeDisp : TRUE`
  in 28 shm rows) and the stock LUC/HOME wiring is present
  (`NAC_STOCK_WAYLAND_LUC_ENABLE=1`, `NAC_STOCK_WAYLAND_HOME_CMD=0x20`) —
  presence only: this run does not exercise the 0x20 HOME path. 0 failed units,
  `NAC_FULLOS_REPORT_DONE`, derived ~174 s report window (no
  `NAC_FULLOS_REPORT_SPAN` line existed yet).
- **`p0-input-fast-slot3.json`** (9dbf1388, wall 236.2 s) — three changes with
  numbers behind them. **Fast report:** `NAC_FULLOS_REPORT_SPAN begin=121.95
  end=180.29 mode=shim` = **58.3 s** guest seconds (vs the derived ~174 s
  above and ~180 s on the W62 lane), with every remaining wait bounded
  (`max_wait_s=26`, broker master owner; the rest 0 s). **Mock net/nav:**
  `NAC_MOCK_NET_ENV_READY xvfb=n/a net=1 wait=0s` twice, i.e. the **240 s**
  X-wait is gone. **Input:** seat 1 is bound to the emulated tablet
  (`NAC_INPUT_SEAT seat=1 device=/dev/input/nac-tablet0 state=bound`, sysfs
  `devnode=/dev/input/event3`, `NAC_STOCK_INPUT seat=1 … members=3`), the click
  target is rendered content (pixel RGB 1,28,46 at 120,150,
  `click_target.on_content=true`), `client_seat_filter_ignored=[]`, and 0 vsync
  timeouts.

### Still no-claim — do not over-read

- **Input delivery is not proven.** The abs-move pointer probe changed nothing
  (`delta_px=0`, "no compositor-owned pointer yet") and every
  pre/control/probe/post frame is byte-identical (`anim_floor_px=0`,
  `post_click_min_px=0`), so `input.verdict=no-claim` stands in both runs even
  though seat binding and a content click target are now measured facts.
- **The centre carousel is still black** in both runs (left/right sidebars
  only), and the frames are static, so the **fps effect of the VSYNC model is
  not measurable here** — only the absence of the 1 s waits is.
- The carousel run still spends the old `wait=240s` twice: its `gal.cpio.gz`
  came from the cached mock hooks (`mask_src=overlay-source`, stale
  `40-nav-internet.sh`), and the refresh is `18ad492e`, after that content. The
  fast run rebuilds the cpio (`mask_src=base`, `refreshed=6`) and shows
  `xvfb=n/a wait=0s`.
- Per-client surface lifecycle is still not observable (no `UISM Surf` /
  `zones.uifwk` lines).

### Provenance of these two runs

The run dirs record no git SHA, so `commit_under_test` is derived from the two
blobs the witness pins plus the guest markers; each summary's
`provenance.commit_boundary_note` states exactly how. Carousel = `e8c8b3d8`
(witness `0d36c819…`, launcher `1c7e968a…`, pre-refactor cpio builder
`mask_src=overlay-source members=26`, no `NAC_FULLOS_REPORT_SPAN` and no
`NAC_INPUT_SEAT` markers). Fast = `9dbf1388` (witness `0a0be87a…`, launcher
`e8e06762…` — identical at 9dbf1388/f934016e/590f06d4/caa61162, narrowed by
the refactored builder output `mask_src=base members=29 refreshed=6`, the
pre-`caa61162` libGAL `7949d644…`, and the absence of any `590f06d4`
stock-home marker; f934016e is docs-only). Both shims the runs built match the
W62 values (`libGAL` `7949d644…`, `libNacWaylandEgl` `a71f2032…`).

## W64 wave — stock HOME frame through a RAM FIFO (caa61162)

Two further runs (Slot 3 default, Slot 4 diag), both `snapshot=on`, both
`commit_under_test=caa61162`, both `verdict=p0-genuine-compositing` and both
`input.verdict=no-claim`. Under test: `590f06d4` feeds the stock
CommandReader a **complete vehicle HOME frame through a RAM FIFO** (no disk
write, no firmware byte changed), and `caa61162` adds the Soft2D source-colour
measurement the diag lane prints. Both consoles carry the same handshake —
`NAC_STOCK_HOME_HK REPLY ok type=2` and `NAC_STOCK_HOME_WRITE=0f01240501`.

vehicle_tested=false · installable=false · installability_verified=false ·
rootfs `sha_match=true` (`6c83c8b1…`) in both runs, 0 tracked failed units
(`bluetooth.service` still fails 6x and is in `KNOWN_FAILED_UNITS`), **0**
`mxs wait for vsync timeout` lines, `NAC_MOCK_NET_ENV_READY xvfb=n/a net=1
wait=0s` twice (no 240 s X-wait), QEMU SIGTERMed and verified child-free.

### Committed frame (Slot 3)

| File | Source frame | Size | SHA-256 | Content |
|---|---|---|---|---|
| `p0-homefifo-slot3-pre1.png` | `/tmp/w64-p0-homefifo-slot3/pre-1.png` (byte-identical to pre-2/3, control-1/2/3, post-1/2/3 and probe-1) | 1920×720, 309 334 B | `599233fcaa4d8df0c638d79171ba83e3af75844c1bd9ca6773d51d362900f1c5` | **19 °C** outside temperature + apps/cards icon in the left blue-gradient sidebar, **12:14** clock + Settings gears icon in the right sidebar; centre black |

`nonblack=338098`, recounted here independently: **169 202** px in x 0–319,
**0** px in x 320–1599, **168 896** px in x 1600–1919. So the lit pixels are
exactly the two sidebars — both panels are a blue vertical gradient with accent
separator lines (peak sample RGB(4,142,229)) — and nothing in the centre. It is
an in-emulator QMP screendump of `/dev/fb0` (no host-side drawing). It differs
from the W62/W63 frame (`nonblack=335891`, `5d6a6b5d…`), so it is committed as a
new PNG rather than reused. The rendered clock is the stock time source, not
decoration: the `SettingsSharedMemory::getDateTimeDisp : TRUE` rows are stamped
`2026/11/24 12:14:00`.

### Slot 4 diag lane — why the centre is black

With `diag=1` the Soft2D shim logs the blit path (8 `gal: construct`,
15 `gal: blit`, 18 `gal: filterblit`). Two **1280×720** surfaces are built at
`0x60a90000` and `0x61199000` (with four 320×720 sidebar strips at
`0x618a2000`/`0x61a65000`/`0x61c28000`/`0x61deb000`) and all of them are
filterblitted to the `/dev/fb0` target `0x45700000` — the pipeline runs end to
end. The centre stays black because those surfaces are **already opaque black
when they are composited** (`cpu-unlock pixel0=0xff000000`,
`gal: centre-rgb=0x00000000`, `gal: whd-rgb=0x00000000`): the failure is
client-side content, not blitting. Its frame carries only `nonblack=4256` —
status-line glyphs (53 °C, 12:14, faint apps/cards and Settings gears marks),
no blue panels, centre 0 px. **No PNG is committed for this run**: the diag
build's composite is sparser than Slot 3's and must not be read as a rendering
replicate; only the Slot-3 PNG carries the lit evidence.

### Still open / do not over-read

- **Input stays `no-claim` in both runs, for two different reasons.** Slot 3:
  the click at (960,360) samples the black centre (`click_target.on_content=false`).
  Slot 4: the click at (120,150) samples black too, and its console carries 2
  "seat #2 not in filter, ignoring" lines (empty in Slot 3). The seat path
  itself is bound in both (`NAC_INPUT_SEAT seat=1 device=/dev/input/nac-tablet0
  state=bound`, sysfs `devnode=/dev/input/event3`), the abs-move probe changes
  nothing (`delta_px=0`) and all 10 pre/control/probe/post frames are
  byte-identical in each run.
- **`sgnShowInternalPanel(0)` is observed in Slot 3 only.** The Slot-3 console
  has `NAC_SNIFF_SIGNAL … member=sgnShowInternalPanel … arg0=i:0`; the Slot-4
  sniff windows do not, so its summary records the marker as **absent** rather
  than copying it.
- **The centre is still black** in both runs, so the HOME frame reaching the
  CommandReader and the shipped chrome compositing are two separate facts; the
  client-side content gap shown above is the next thing to fix.
- **The report window grew to ~69 s** (Slot 3 `begin=145.37 end=214.79` =
  69.42 s, Slot 4 69.56 s) versus 58.3 s on the W63 fast lane. Recorded as
  measured; the ~11 s difference is not isolated by this evidence.
- Slot 3 and Slot 4 disagree on the outside temperature (19 °C vs 53 °C). Both
  are mock-fed values; the difference is not explained here.
- Per-client surface lifecycle is still not observable (no `UISM Surf` /
  `zones.uifwk` lines), and the frames are byte-identical within each run, so
  repaint rate is still not measurable.

### Provenance of these two runs

`commit_under_test=caa61162` is derived, not read: the pinned blobs
(witness `0a0be87a…`, launcher `e8e06762…`) are byte-identical at 9dbf1388,
f934016e, 590f06d4 and caa61162. The run is narrowed by content — its libGAL is
built from the post-`caa61162` `nac_gal_soft2d.c` (`bytes=69252`, sha256
`1e8f22f8…`, the build that prints `gal: whd-rgb` / `centre-rgb`) rather than
the pre-`caa61162` `7949d644…`, and it carries the `590f06d4`
stock-CommandReader HOME markers. Both shims match the W62 values on the EGL
side (`libNacWaylandEgl` `a71f2032…`).

## Wave 68 — End-to-End Touch Response (d1b14a05)

Two further runs (Slot 3 default, Slot 4 diag), both `snapshot=on`, both
`commit_under_test=d1b14a05`, both `verdict=p0-genuine-compositing`,
`report_timeout=false`, `0` tracked failed units, `0`
`mxs wait for vsync timeout` lines, `NAC_MOCK_NET_ENV_READY xvfb=n/a net=1
wait=0s` twice. What they add is a **measured input path end to end**: a QMP
`usb-tablet` click, translated by the RAM-only MT bridge into a real
multitouch point on the seat the shipped compositor reads.

vehicle_tested=false · installable=false · installability_verified=false ·
rootfs `sha_match=true` (`6c83c8b1…`) in both runs. Committed PNGs are
in-emulator QMP screendumps of `/dev/fb0` — no host-side drawing, no
pre-rendered assets, no host compositing.

### The path that is now proven

`/dev/input/event3` (`NAC MT Touch`, the kernel-bound usb-tablet node,
`tablet_device_index=3`) → uinput **`/dev/input/nac-touch0`** (static
RAM-only bridge, identity `0..32767` map, no rescaling) → seat 1
(`NAC_INPUT_SEAT seat=1 device=/dev/input/nac-touch0 state=bound`,
`input[1] = /dev/input/nac-touch0`) → **`NAC_MT_TOUCH_EMIT press` and
`NAC_MT_TOUCH_EMIT release` with the exact QMP abs coordinates**
(30889,6426 in Slot 3; 1861,6471 in Slot 4). Up to the seat's evdev node,
delivery is a measured fact on this lane, not an inference.

### Slot 3 — touch delivered, no UI response

Click at `(1809, 141)` (right Settings sidebar, target pixel RGB 237,237,255,
`on_content=true`). The 7 baseline frames are byte-identical
(`anim_floor_px=0`) and the 3 post frames are byte-identical to each other,
so the only motion is a single 1 978 px change (2 213 px on the witness's own
raw-byte-triplet metric) confined to bounding box x 60–151, y 25–163 — i.e.
**the left status line**: the outside-temperature glyphs (935 px) and the
apps/cards icon (1 043 px) are cleared to black or to the panel colour. The
right sidebar, where the click landed, is byte-identical. So the change is
spatially unrelated to the click *and* under the 20 000 px floor:
`causal=false`, `pass=false`, `input.verdict=no-claim`. Honest reading: a
coincident de-render of two stock status-line widgets in a static composite,
not a touch reaction.

### Slot 4 diag — touch delivered, and the stock UI answers once

Click at `(109, 142)` (left apps bar). `post-1` differs from the
byte-identical baseline by **50 900 px**, partitioned exactly:

| Region | Changed px | What it is |
|---|---:|---|
| left apps bar, x 0–319 | 34 625 | a dark-blue highlighted panel appears behind the existing glyphs (the same region holds 35 559 non-black px in `post-1`; 934 px of glyph edges are unchanged in place) |
| centre, x 320–1599 | 14 112 | a **genuine stock dialog**: bordered 989×586 box at x 465–1453, y 67–652, title bar separated at y 153, title `LOADING...`, body `The module is loading.` |
| right status, x 1600–1919 | 2 163 | the clock/gears glyphs of the baseline are *cleared* and not redrawn in this frame |

Here the response is spatially consistent — the click is inside the apps bar
that lights up, and the same frame opens a stock dialog in the centre. It is
still **not** counted as causal, for a reason in the data rather than a
caveat: the response lasts exactly one frame. `post-2` and `post-3` are back
to the 4 130-non-black baseline composite (dialog auto-dismissed, highlight
cleared), and the witness takes the **minimum** diff over baseline × post
pairs, which is `1` px. `causal=false`, `pass=false`,
`input.verdict=no-claim` stay as they are, and the 50 900 px effect is
recorded as measured.

### Committed frames

| File | Source frame | Size | SHA-256 | Content |
|---|---|---|---|---|
| `p0-touch-slot3-post1.png` | `/tmp/w68-p0-touch-slot3/post-1.png` (byte-identical to post-2/post-3) | 1920×720, 307 874 B | `2b316a4a739a88d4…` | post-click composite: both sidebars lit, left status-line `19` digits and apps icon cleared; centre black; `nonblack=337163` (recount 168 267 / 0 / 168 896) |
| `p0-touch-diag-slot4-post1.png` | `/tmp/w68-p0-touch-diag-slot4/post-1.png` (the only response frame) | 1920×720, 33 147 B | `fac8bd21fa9202dd…` | left apps bar highlighted + centre `LOADING… / The module is loading.` dialog; right status empty; `nonblack=49671` (recount 35 559 / 14 112 / 0) |

The Slot-3 PNG differs from the already-committed
`p0-homefifo-slot3-pre1.png` by exactly those 1 978 px, so it is committed as
a new frame rather than reused; the Slot-4 baseline frames are byte-identical
to each other and are **not** committed (only the response frame is).

### Still open — do not over-read

- **The two runs disagree**: Slot 3 shows no reaction to a delivered touch,
  Slot 4 shows a one-frame reaction. Only `diag=0/1` and the click target
  differ between them; that is not enough to explain the difference.
- **The dialog's dismissal is unexplained.** Whether the stock module times
  the dialog out, or the client drops the surface, is not in these consoles —
  there is no panel/surface lifecycle marker for it.
- **`post-1` is not an additive repaint**: it loses the right status glyphs,
  which the single "50 900 px" number hides.
- The run predates HEAD: the pinned launcher blob (`46f508ee…`) is the
  `e6a64c61..e0d0008f` state and is `b34df4d5…` at HEAD, so W69 is not
  covered here. `commit_under_test=d1b14a05` is derived, not read — see each
  summary's `provenance.commit_boundary_note` (the pair is byte-identical at
  `e6a64c61`, `d1b14a05`, `78fab6c5`, `e0d0008f`; the `d1b14a05` broker with
  0 `NAC_FULLOS_BROKER_SKIP` lines excludes `e6a64c61`, the surviving
  `NAC_STOCK_HOME_RUNUP_MARKER` excludes `e0d0008f`, `78fab6c5` is docs-only).
- **Per-client surface lifecycle is still not observable** (no `UISM Surf` /
  `zones.uifwk` lines), and no frame cadence is measurable from 3 post
  frames, so "the touch reached seat 1 and the stock UI answered once" is the
  strongest claim this evidence supports.

## Wave 70 — a sustained stock Notification Center frame (121f658a)

Three runs (Slot 4 apps, Slot 3 settings, Slot 5 VUC persist), all `snapshot=on`, all
`commit_under_test=121f658a`, all `vehicle_tested=false · installable=false ·
installability_verified=false`, rootfs `sha_match=true` (`6c83c8b1…`), **0** `mxs wait for
vsync timeout` lines in every console, QEMU SIGTERMed and verified child-free. Slots 3 and 4
run the same lane flags (`NAC_STOCK_LVDS=1`, scoped libGAL shim, `diag=0`, seat-1 `mt_touch=1`
bridge) and the byte-identical sanitized QEMU argv; Slot 5 is that argv plus the persist drive
(`NAC_STOCK_VUC_PERSIST=1`). Both pinned blobs (`ac80fc35…` witness, `b34df4d5…` launcher) are
the HEAD blobs, and each result.json carries the `input_causality.reaction_class` field that
121f658a adds — that field is what pins these runs to the commit (see each summary's
`provenance.commit_boundary_note`).

### Slot 4 — the stock UI answers, and stays answered

Click at `(109, 142)` (left apps bar; target pixel RGB 1,29,48, `on_content=true`), pressed and
released by the bridge at abs `1861,6471`. Unlike the W68 diag run, the response is **not** one
frame: `post-1`, `post-2` and `post-3` all carry the stock Notification Center — `19 °C`
top-left, `24/11/2026` centred with the blue divider under it, `Empty list` in the middle of the
panel, the apps/cards icon in the left status line — and `post-2`/`post-3` are byte-identical to
each other (`0592fcd0…`). The panel's date matches the seeded stock `DateTimeDisp` value
(`2026/11/24 12:14` rows in the same console), so it is reading the guest's own time source.

| Frame | SHA-256 (16) | nonblack | left / centre / right |
|---|---|---:|---|
| baseline (pre-1..3, control-1..3, probe-1) | `2b316a4a739a88d4` | 337 163 | 168 267 / 0 / 168 896 |
| post-1 | `b8743404aa06260f` | 344 010 | 169 211 / 7 175 / 167 624 |
| post-2 = post-3 | `0592fcd05d210061` | 344 001 | 169 202 / 7 175 / 167 624 |

The witness still answers honestly: `post_click_max_px=46 218`, `post_click_min_px=12 615`,
`reaction_class=transient-reaction`, `causal=false`, **`pass=false`** — the sustained state
measures 12 615 px on its metric, under the 20 000 px floor the rule requires, and 12 615 is
below 46 218 because `post-1` is the larger transitional repaint. In `post-1` the left apps-bar
band x 0–317, y 86–199 is highlighted (mean RGB (0.5,29.4,47.9) vs the baseline's
(0.5,21.6,35.2)); by `post-2`/`post-3` it is back to baseline colour and the apps/cards icon is
drawn instead. A PIL pixel-wise recount of `post-3` against the byte-identical baseline gives
**11 375** changed px = 1 978 left (**935 added**: the icon) + 7 175 centre (**all added**: the
panel text and divider) + 2 222 right (**1 272 cleared**: the clock and Settings gears).

### Committed frame

| File | Source frame | Size | SHA-256 | Content |
|---|---|---|---|---|
| `p0-w70-slot4-apps-post3.png` | `/tmp/w70-p0-slot4-apps/post-3.png` (byte-identical to `post-2.png`) | 1920×720, 314 271 B | `0592fcd05d210061fe34d89cd6d519d537b07ea2631cab0fd71aea91795b9c6c` | sustained stock Notification Center: `19 °C`, `24/11/2026` + blue divider, `Empty list`, apps/cards icon; right status line cleared |

`nonblack=344 001`, recounted here independently with PIL: **169 202** px in x 0–319,
**7 175** px in x 320–1599, **167 624** px in x 1600–1919. It is an in-emulator QMP screendump
of `/dev/fb0` (no host-side drawing, no pre-rendered asset, no host compositing). `post-1`
(the transitional highlight frame) stays in `/tmp`; no other PNG from any of the three runs is
committed.

### Slot 3 — delivered touch, unrelated 2 213 px de-render

Click at `(1809, 141)` (right Settings sidebar; target pixel RGB 237,237,255,
`on_content=true`), press+release at abs `30889,6426`. The only pixel change is
**2 213 px** on the witness's raw-byte-triplet metric (**1 978** px pixel-wise, **935** of them
net-cleared) confined to bounding box x 60–150, y 25–162 — the **left** status line, where the
`19 °C` text and the apps/cards icon de-render. The clicked right sidebar is byte-identical, the
**centre is 0 px**, and the clock/gears survive. So the change is spatially unrelated to the
click *and* two orders of magnitude under the floor: `reaction_class=localized-reaction`,
`causal=false`, `pass=false`, `input.verdict=no-claim`. No PNG is committed — the 7 baseline
frames are byte-identical to the already-committed `p0-homefifo-slot3-pre1.png` (`599233fc…`)
and all 3 post frames to the already-committed `p0-touch-slot3-post1.png` (`2b316a4a…`).

The rest of the run is healthy and is recorded as measured: report completed
(`NAC_FULLOS_REPORT_SPAN begin=153.41 end=219.34` = **65.93 s**, `report_timeout=false`),
`multi-user.target` active, 0 tracked failed units, `sltAlive` and `sltMainScreenActive` replied
`ok type=2`, NSM `GetSessionState('HmiSessionState',1)` returned `int32 3` (and
`GetNodeState` `int32 2`, `ForegroundLUCRegisterSession` `int32 1`),
`NAC_SHMSHOW_NO_MATCH name=HMI_2115 slots=0`, and `NAC_STOCK_HOME_RUNUP_MARKER=absent` in both
the `phase=before` and `phase=after` probe (i.e. run-up never completed, `runup_complete=0`).
There is **no `HmiSessionState=<n>` literal** anywhere in this console, so no session number
beyond the NSM reply is asserted.

### Slot 5 — the persist medium attaches, the userspace publish does not

`NAC_STOCK_VUC_PERSIST=1` stages the disposable 8 MB `mnt-wt.img` and exports it as
`usb-storage,drive=nacvucpersist,bus=usb-bus.0` (bus 0, because `usb-tablet` owns bus 3 —
`c9273ad6` is that collision fix), with `snapshot=on` on **both** the persist image and the
rootfs. The guest side works as far as the kernel: `usb-storage 1-1:1.0: USB Mass Storage device
detected`, `scsi0 : usb-storage 1-1:1.0`, `[sda] 16384 512-byte logical blocks (8.38 MB)`,
`sda: unknown partition table`, `sd 0:0:0:0: [sda] Attached SCSI disk` at +39.55 s — and
`ntw.ko` loads and initialises (`ntw: pers_vuc_init`, `ntw: amp_vuc_init`, `ntw: done init`;
`ntw(O+)` in the kernel "Modules linked in" list).

What is missing is the userspace step: **`/dev/persist` is never created** (0 occurrences of the
string in the whole console, and no `NAC_VUC_PERSIST_DEVICE path=/dev/persist …` line from
`emulator-rt/guest/stock-overlay/vuc-persist/nac-vuc-persist.sh`), so `vuc_persist.ready=false`
(`vuc_persist.failed=false` — it did not fail, it never reported). `nac-vuc-persist.service`
announces itself (`Starting NAC disposable VUC and persist device setup...`) and never prints a
completion or a failure line in this window. `/dev/vuc_pers` (absent in the first observer
sample, `type=char` from the second on) is the VUC **disposable** device, not the persist medium,
and is not counted as readiness.

The UI never came up at all: `ovip-sys-hmi-uifwkmasterprocess.service` (`status=1/FAILURE`),
`ovip-sys-hmi-uifwksurfacemanager.service` (`status=11/SEGV`), `ovip-sys-hmi-uifwkappprocess.service`
(`status=1/FAILURE`) and `nac-broker.service` (crashDump timeout) all failed, so
`NAC_FULLOS_BROKER_MASTER owner=0 wait=45s`, `report_timeout=true`, last confirmed stage
`NAC_FULLOS_REPORT_BEGIN`. Every pre/control/probe/post frame is 1920×720 with **nonblack=0**
(`frames_lit=false`, `verdict=no-report`, `first_genuine_ui_frame=null`), the click target
`(960,360)` samples a black field, `reaction_class=none`, and there are **0** MT markers because
the input phase never ran. `pass=false`.

### Still open — do not over-read

- **The Notification Center frame is a replace, not an additive repaint.** It gains 7 175 centre
  px and 935 left px but *loses* the right status line (1 272 px: clock 12:14 + Settings gears),
  which the single "46 218 px" number hides. Only `post-1` clears the 20 000 px floor; the
  sustained state does not.
- **Which client opened the panel is not proven.** The console carries the broker method
  inventory (`sltAddNotificationPanelGroup`, `sltAddNotificationListItem`) but no per-call
  marker, and per-client surface lifecycle is still not observable (no `UISM Surf` /
  `zones.uifwk` lines).
- **The two runs start from different baselines with identical lane flags**: Slot 3's pre frames
  (`599233fc…`) carry `19 °C` + the apps icon, Slot 4's (`2b316a4a…`) do not. Which stock
  status-line state you get at click time is not deterministic in this evidence — the same
  baseline difference the W68 pair showed.
- **Slot 5 does not separate the persist gap from the HMI failures.** `/dev/persist` is missing
  *and* the clients die in the same window, and nothing in the console ties the two; Slots 3/4
  (same lane minus the persist drive) do not fail that way. Also, that run's late unit/proc/bus
  probe never ran (`units`/`procs`/`names` are all empty), so its display-stack state at the end
  is unknown rather than proven down.
- **Frame cadence is not measurable** from 3 post frames: "sustained" here means "present in all
  three consecutive post frames", not a measured repaint rate.
