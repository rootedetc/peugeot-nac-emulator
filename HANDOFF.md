# HANDOFF — Peugeot NAC emulator project (READ THIS FIRST)

> **START HERE (updated 2026-11-29).** Read in
> this order: (1) [`GOALS.md`](GOALS.md) — canonical goals/DoD/rules;
> (2) [`notes/STATUS-2026-11-29.md`](notes/STATUS-2026-11-29.md) — **current
> board**: proven capabilities with evidence, blockers B1–B9 + the next
> observation for each, and the ordered next actions;
> (3) [`notes/FLEET-BRIEF-2026-11-29.md`](notes/FLEET-BRIEF-2026-11-29.md) —
> gate slots (`NAC_QEMU_SLOTS=3`), port map, capacity and evidence rules;
> the 2026-11-27 material below is historical;
> (4) [`notes/HANDOVER-DELTA-2026-11-27.md`](notes/HANDOVER-DELTA-2026-11-27.md) —
> latest session record, **continuation blocks 4–5 at the bottom are the newest**:
> nav -32 root cause fixed, B2 repros, exact next commands, sandbox recipe;
> (5) [`notes/CLOUD-AI-HANDOVER-2026-11-27.md`](notes/CLOUD-AI-HANDOVER-2026-11-27.md)
> — paste-ready cloud handover with the full env bootstrap;
> (6) [`notes/INDEX.md`](notes/INDEX.md) — which notes are current vs historical.
> For a local AI on the owner Mac: the environment is already set up there
> (Homebrew QEMU, firmware tree); boot with `./run-real.sh --scale 2`, witnesses
> via `run-*-test.sh`, one QEMU at a time via `sh tools/qemu_gate.sh`.
>
> **Everything below is historical context (2026-11-23/24).** Its "what works"
> and status claims are superseded by the files above — do not plan from it.

**Workspace:** `/Users/marko/Documents/peugeot` · **Last updated:** 2026-11-23 ·
**Target:** Peugeot 208 NAC Wave 3 HW / Wave 4 SW `44.07.33.32_NAC-r0`,
emulated with Homebrew QEMU 11.1.3 `qemu-system-arm -M sabrelite` (TCG) on macOS.

> **FOR A MODEL HANDOVER (2026-11-23): READ
> [`notes/STATUS-2026-11-23.md`](notes/STATUS-2026-11-23.md) FIRST.** It is
> self-contained and supersedes the "all achieved" TL;DR below for the
> app-launching goal. It contains the verbatim user intent, the exact state at
> handover, the two open blockers, tooling gotchas, queued agent work, and the
> exact first commands. This file (`HANDOFF.md`) is retained for the earlier
> carousel and touch-input work and its detailed §10 notes index.
>
> This document **supersedes** the old blocker described in
> `notes/HANDOFF-PROMPT.md` ("viewer window opens but stays white/empty") —
> that was fixed long ago and the interactive goal is now complete.
> Detailed records are in the `notes/` files indexed in §10; do not re-derive
> them.

> **External bundle reviewed 2026-11-23:** `~/Downloads/NAC_Fullscreen_Lab_44.07.33.32/`
> is a portable subset of the Steprant AA-fullscreen repo already cloned at
> `repos/peugeot-nac-android-auto-fullscreen/` and **already integrated** into
> the emulator's guest-script lane — see
> nac-exploit-lab (private)
> (index) plus the ARM / GitHub / integration notes. Nothing to re-stage;
> it does not address the current blockers.

> **UPDATE 2026-11-24 (after the handover above):** the combined HMI+app lane
> is now working. r20 fixed the two r19 blockers (app capture gate, fontconfig
> first-run), r21/r22 fixed a stock status-line group-plugin SIGSEGV and the
> missing Pixel_hd asset staging. `evidence/r22/03-app-open.png` shows the real
> WHD sidebars **and** the real Media QML in the centre, with both processes
> alive. One command now starts it: **`./run-real.sh`** (add `--build` after
> editing `emulator-rt/**`; `--app` for the simpler single-app lane). The host
> tile router starts the shipped app binary when you click a carousel tile:
> `evidence/r24/02-media-open.png` is the end-to-end click→real-app frame
> (`T21 DONE pass=True`). Read
> [`notes/COMBINED-LANE-FIX.md`](notes/COMBINED-LANE-FIX.md) and
> [`notes/EMULATION-GUIDE.md`](notes/EMULATION-GUIDE.md); evidence r20–r24.
> `vehicle_tested=false`, `installable=false`.

> **⚠ CURRENT WORK STATUS (2026-11-23, supersedes the "all achieved" TL;DR
> below for the app-launching goal): see
> [`notes/STATUS-2026-11-23.md`](notes/STATUS-2026-11-23.md).**
> Short version: the real WHD carousel, sidebars, touch-clicks and the
> guest-script toggles work; **r18 produced the first REAL app QML screen**
> (`evidence/r18/app-live.png`, MediaApp `Sort: Artist / OPTIONS / List /
> SOURCES`) via a DEBUG stand-in for the AEC registration service. The
> **combined HMI+app lane is NOT yet working** (r19: HMI fontconfig crash and
> streams not connecting), and status-bar clock/temperature text and the real
> wayland/winston compositor remain open. The end goal is still *full real OS
> emulation with clickable tile → real app launching*. `vehicle_tested=false`,
> `installable=false`.

---

## 0. TL;DR

The user's goal had three parts, all now achieved **in the emulator**:

1. the firmware boots fully (real kernel + rootfs → genuine Peugeot welcome →
   factory `MenuPopup_GeneralMenuLogic` carousel);
2. a **SETTINGS / PATCHES & PAYLOADS** page reachable from the factory menu lists
   the guest scripts the emulator ships and lets you toggle them (the toggles
   really run them);
3. the host **mouse click in the emulator window is emulated as a touch** and
   the UI responds, even minutes after boot;
4. **factory carousel tiles navigate** through the genuine stock GUI-thread
   chain (`setFocusIndex` / `activateCurrentFocusItem` → `BaseButton::activate`
   → its QTimer → `released`/`clicked` → `CCarouselHandler::
   applicationChanged`), proven by `NAV WITNESS PASS` — see §7;
5. **UiKit resolves the real WHD category (`WHD(2)`)** at the default
   1920x720 geometry — see §6.13;
6. **the real WHD screen is composed from the stock HMI's own windows**:
   the bridge stages the real `Pixel_hd` universe art, asks the **stock
   `ScreenManager::requestShow`** to show the registered `STATUSBAR_LEFT/
   RIGHT` screens, and a software compositor places the real window surfaces
   at the car's `ScreenAreas.ini [WHD]` geometry. This is the real OS UI (no
   drawn stand-in) — see `notes/REAL-COMPOSITOR.md`. The opt-in
   `NAC_RT_WHDSHELL` drawn-shell mode is a diagnostic only and is OFF by
   default.

```sh
cd /Users/marko/Documents/peugeot
./run-emu.sh            # ONE-COMMAND full interactive experience (WHD 1920x720)
./run-emu.sh 800 480    # SD diagnostic (older 800x480 layout)
./run-whd-test.sh       # WHD proof -> "WHD WITNESS PASS", exit 0
./run-menu-test.sh      # automated proof -> "MENU WITNESS PASS", exit 0
./run-nav-test.sh       # native tile navigation -> "NAV WITNESS PASS", exit 0
```

**Display default is now WHD 1920x720** — the car's real geometry: two 320px
status-bar columns around a 1280x720 content area (`ScreenAreas.ini [WHD]`).
The guest pbuffer, the Xvfb screen, the viewer window and the bridge-rendered
script page all follow it; the SD 800x480 layout remains available for
diagnostics via `./run-emu.sh 800 480` (or `NAC_RT_W=800 NAC_RT_H=480`).

**The original complaint was "the emulator boots past the Peugeot logo and gets
to the menu, but I can't click anything". Root-caused and fixed — see §2.**

---

## 1. Goal → current status

| Goal | Status | Where |
|---|---|---|
| Firmware boots fully, past logo to menu | ✅ Done (real `HMIInternalApplication`, Peugeot welcome, genuine carousel) | `run-emu.sh`, `run-carousel.sh` |
| Toggle the emulator's guest scripts from a native settings-like page | ✅ Done — `SETTINGS / PATCHES & PAYLOADS` page reached by clicking the carousel's bottom-left tile; 7 rows, ON/OFF pills, BACK | `nac-exploit-lab (private)` |
| Mouse clicks in emu screen → emulated touches | ✅ Done — real mouse → `NACI` → guest → genuine Qt mouse events (`via=carousel`) + immediate UI response | `emulator-rt/guest-src/nac_stream_bridge.c` |
| **Native carousel tiles actually navigate (stock GUI-thread path)** | ✅ Done & runtime-proven — `./run-nav-test.sh` → **`NAV WITNESS PASS`** (4/4 GUI-thread deliveries, `applicationChanged 0->3`, no crash). The visible app switch is still not expected (see §8) | `nac-exploit-lab (private)` |
| **On-car** deployment (bench and vehicle procedure) | ⏳ Still open; the on-car agent exists and is host-tested, but no bench or car run has happened. Details: nac-exploit-lab repo (private) | `notes/PHASE2.md` |
| Default display geometry = WHD 1920x720 | ✅ Implemented + runtime-verified: pbuffer 1920x720, **UiKit `category=WHD(2)`** (enum corrected — see §6.13), scaled page, witnesses | `run-emu.sh`, `emulator-rt/guest/rt-start.sh`, `tools/whd_witness.py` |
| **Real WHD screen (real-window compositor + real sidebar QML/art)** | ✅ `NAC_RT_COMPOSE=1` (default) composes the stock HMI's own QQuickWindows at `ScreenAreas.ini [WHD]` geometry; `NAC_RT_STATUSBAR_SHOW=1` (default) asks the **stock ScreenManager** to show the real registered `LWHDScreenUILogicZ5`/`RWHDScreenUILogicZ5` QML; the real `Pixel_hd` frame art is staged. No drawn UI by default — see `notes/REAL-COMPOSITOR.md` | `nac_stream_bridge.c`, `nac_hmi_trace.h`, `tools/prepare_rt.py`, `rt-start.sh` |
| WHD sidebar **data** (clock/temperature/climate/nav text) | ❌ Absent: the internal-app group services/D-Bus interfaces are not provisioned in the diagnostic boot and the stock QML hides unavailable groups by design. Real frame art + real QML attach are verified — see §8.7 | `NAC_RT_STATUSBAR_*` markers |

Everything in the emulator is **RAM/disposable** (QEMU `snapshot=on`, tmpfs,
`/run`, bind mounts). No NAND/eMMC, SWL, bootloader or OCOTP writes, ever.

---

## 2. Root cause of "can't click anything" (do not re-diagnose)

The macOS **AppKit viewer was never broken**: a real HID-level mouse click emits
`NACI` packets (verified with a `CGEventPost` probe, AX trusted), and the Python
transport forwards them to the guest socket (verified by
`tools/test_viewer_input.py`).

The bug was **guest-side input delivery**:

- The LD_PRELOAD bridge (`libNacStreamBridge.so` inside `HMIInternalApplication`)
  parsed `NACI` on a socket thread but **delivered clicks only from
  `eglSwapBuffers`**, i.e. on the Qt GUI thread. That design came from the
  earlier fix for a `handleMouseEvent` SIGSEGV (stale cached `QWindow*`).
- The factory HMI **stops swapping within seconds** of showing the static menu
  (no animations under QEMU). A human clicking minutes later therefore queued
  packets that were never delivered.
- The old automated witness (`run-carousel-test.sh`) passed only because it
  clicks ~1.5 s after the carousel frame, while swaps were still flowing.
- Evidence: the user's 18:01 run `/tmp/nac-visible-msm2xvvi/console.log` shows
  the menu streamed and **zero** `NAC_RT_INJECT` lines.

**Fix (`NAC_RT_PAYLOAD_MENU=1`, interactive mode):** clicks are handled on the
socket thread — `QWindowSystemInterface::handleMouseEvent` (designed to be
called from an input thread) with a live-window guard, plus immediate action and
direct frame streaming. No dependency on `eglSwapBuffers`, so clicks work
whenever they arrive. Full rationale: `nac-exploit-lab (private)` §"Why input
is handled on the stream thread".

---

## 3. Architecture of the current build

```
macOS "NAC Viewer" (AppKit, tools/rt_viewer_mac.swift)
   |  real mouseDown/mouseUp/mouseMoved -> "NACI" u8 type(0 move/1 press/2
   |  release) u32 x u32 y   (coordinates already mapped to source pixels)
   v  TCP 10.0.2.2:<free port> over QEMU slirp (FEC ethernet)
tools/run_visible_emu.py  ViewerServer -> tools/qemu_rt3.py -> guest chroot
   v
emulator-rt/guest/rt-start.sh  (diagnostic initramfs/chroot, real rootfs)
   |  stages /etc/nac-payloads/scripts/*.sh, starts the native HMI stack
   v  LD_PRELOAD=/tmp/nac/libNacStreamBridge.so
HMIInternalApplication -platform minimalegl QSG_RENDER_LOOP=basic
   +-- socket thread: NACI -> menu_action() + deliver_input_events(0)
   |     carousel mode: bottom-left tile -> screen_mode=1 (render menu)
   |                    other tiles -> hint toast on cached frame
   |     menu mode: row -> system("/bin/sh /etc/nac-payloads/scripts/<id>.sh
   |               apply|revert") -> read <id>.status -> re-render
   |               BACK -> screen_mode=0 -> stream cached carousel frame
   |     raw touch: handleMouseEvent(validated window, ...)
   +-- GUI thread (eglSwapBuffers): glReadPixels -> cache_frame() -> NACF
   |     (skipped while screen_mode==1 so GL can't overwrite the menu)
   `-- stream_lock serialises both senders on the one socket
```

- **Menu page** is painted into RGB24 with a bundled 5×7 bitmap font
  (`emulator-rt/guest-src/nac_menu_font.h`) — no Qt text/QPainter ABI, no second
  process, no second viewer connection. Frames are the same `NACF` packets
  (`"NACF" u32 seq u32 w u32 h u32 len + RGB24 top-down`).
- **State** lives in guest `/run/nac-menu/<id>.on` markers + `.status` files;
  the page reads markers on every render, so UI and scripts always agree.
- **Emulator-safe guest scripts** (`emulator-rt/guest/nac-payloads/scripts/`)
  are stand-ins for the on-car script set (now in nac-exploit-lab, private):
  they make real runtime changes (e.g. `aa-fullscreen` writes `/home/root/cfg` with
  `screenWidth=1920`) but deliberately avoid HMI restarts, `reboot`, and
  `mount over /usr` that would kill the emulator session. `reboot-test` is
  "ON-CAR ONLY - NOT RUN IN EMU".

---

## 4. Exact commands / how to drive it

```sh
cd /Users/marko/Documents/peugeot
./run-emu.sh                     # full interactive build, WHD 1920x720 (default)
./run-emu.sh 800 480             # SD diagnostic (older 800x480 layout)
./run-emu.sh --scale 1           # 1:1 viewer window (default --scale is 2 = half size)
./run-carousel.sh                # same guest as run-emu.sh (the interactive target)
./run-nav-test.sh                # native tile navigation -> "NAV WITNESS PASS", ~10-20 min TCG
./run-whd-test.sh                # WHD witness -> "WHD WITNESS PASS", ~8-12 min TCG
# interactive defaults: NAC_RT_COMPOSE=1 (real-window compositor) and
# NAC_RT_STATUSBAR_SHOW=1 (real stock sidebar screens). The drawn-shell mode is
# opt-in only (NAC_RT_WHDSHELL=1 + ./run-shell-test.sh, diagnostic).
./run-menu-test.sh               # payload-page witness, WHD by default, ~8-12 min TCG
./run-payload-test.sh            # AA-candidate payload lane -> "PAYLOAD WITNESS PASS (real)"
./run-carousel-test.sh           # OLD stock-activation witness (must still PASS), WHD default
/usr/bin/python3 tools/test_viewer_input.py   # fast host-input regression, no QEMU
./run-visible-emu.sh             # legacy portal mode (offline QtWebKit demo)
./run-visible-emu.sh --mode probe             # EGL/GL colored-bar smoke test
```

Every guest witness derives its clicks from the **frame size it actually
receives**, so the same script works at WHD (default) and at SD without edits.
To run an SD regression explicitly:

```sh
NAC_RT_W=800 NAC_RT_H=480 ./run-menu-test.sh
NAC_RT_W=800 NAC_RT_H=480 ./run-carousel-test.sh
NAC_RT_W=800 NAC_RT_H=480 ./run-nav-test.sh
NAC_RT_W=800 NAC_RT_H=480 ./run-payload-test.sh
```

`run-whd-test.sh` refuses any geometry other than 1920x720 by design.

**Only one QEMU at a time**: the launcher holds
`emulator-rt/images/.qemu-rt.lock` (non-blocking flock). If a session is already
running (e.g. `ps aux | grep qemu-system-arm`), close its viewer window /
Ctrl-C before starting another, or just use the running one.

`run-emu.sh` sets (via `run-carousel.sh`):
```
NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1
NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_PAYLOAD_MENU=1
```
`run-carousel-test.sh` deliberately does **not** set `NAC_RT_PAYLOAD_MENU`, so
the older GUI-thread/stock-activation path is preserved and still passes.

**What to click** — hit tests are computed from the frame size, so the same
clicks work at any geometry. Coordinates below are given in **SD 800x480 space**
and mapped by `x * W / 800`, `y * H / 480` (the script page instead scales its
own geometry in x by width and its rows in y by height):

| Screen | Click (SD space) | At WHD 1920x720 |
|---|---|---|
| Factory carousel | bottom-left tile, x 0..310 / y 320..480 (e.g. 155,400) | x 0..744 / y 480..720 (e.g. 372,600) |
| `SETTINGS / PATCHES & PAYLOADS` row i | x 24..776, y = 78 + i*44 .. +40 (row 1 e.g. 155,95) | rows start y=117, pitch 66, height 60 (row 1 e.g. 372,142) |
| BACK | x >= w-120, y 14..50 (e.g. 740,30) | x >= 1632, y 21..75 (e.g. 1776,45) |

In this firmware build the bottom-left carousel tile is labelled **"Climate"**;
the emulated general menu has **no dedicated Settings tile**. Other tiles show a
hint.

Console markers to look for in the printed `/tmp/nac-visible-*/console.log`:

| Marker | Meaning |
|---|---|
| `NAC_RT_PBUFFER_CREATED=1920x720 screen=N` | bridge created the EGL pbuffer (one line per window surface) |
| `NAC_RT_SCREEN_INFO screen=0 geometry=1920x720 available=...` | what Qt reports to the factory QML (one-shot, again if it changes) |
| `NAC_RT_SCREENINFO stage=... category=WHD(2) resolution=...` | what UiKit's `ScreenInfo` actually resolved (hook; may be absent if the symbol lookup fails — it is then reported, never guessed) |
| `NAC_RT_SCREENAREA zone=0 FULLSCREEN=(x,y,w,h) ...` | zone rectangles handed to `ZoneManager::show` |
| `NAC_RT_STATUSBAR_REGISTER side=LW\|RW` / `NAC_RT_STATUSBAR_ATTACH side=... class=...` | WHD sidebar registration; ATTACH only fires when the attached item's real QMetaObject class is a WHD sidebar (otherwise `NAC_RT_STATUSBAR_ATTACH_MISMATCH`) |
| `NAC_RT_DISPMGR_READY` / `NAC_RT_DISPMGR_TIMEOUT` | DisplayManager bus name appeared (or not) before SurfaceManager |
| `NAC_RT_DISPCFG_READY` / `NAC_RT_DISPCFG_FAIL` | `DisplayConfigurationService` started (or not); both are non-fatal |
| `NAC_PAYLOAD_MENU_ENABLED`, `NAC_RT_NACI_RX`, `NAC_RT_INJECT ... via=carousel` | input chain |
| `NAC_MENU_OPEN`, `NAC_MENU_FRAME mode=1 ...`, `NAC_MENU_TOGGLE ... rc=0`, `NAC_MENU_BACK` | script page |

`--console-commands` lets you write a shell one-liner into
`<run-dir>/extra.cmd` to run in the guest (used by the witnesses).

Evidence PPMs:
- `run-menu-test.sh` → `/tmp/nac-menu-{carousel,settings,toggled,back}.ppm`
- `run-whd-test.sh` → `/tmp/nac-whd-{carousel,settings,toggled,back}.ppm` (+ `-live.ppm`)

---

## 5. File inventory (this session's changes)

| Path | Purpose |
|---|---|
| `HANDOFF.md` | **this file** — authoritative current state |
| `notes/HANDOFF-PROMPT.md` | short paste-ready prompt for another model (current) |
| `nac-exploit-lab (private)` | full architecture, root cause, verification, limitations of the interactive menu |
| `notes/REALTIME-EMU.md` | run/usage + long build history + hard-won gotchas |
| `notes/NAC-CAROUSEL-INPUT-ABI.md` | RE record: exact Qt/ARM addresses, stock input chain, interposition traps |
| `notes/PROJECT-STATUS.md` | status; emulator side done, on-car side open |
| `emulator-rt/guest-src/nac_stream_bridge.c` | **core**: stream-thread input, live-window touch injection, SD-relative menu renderer/actions (shared `menu_geometry()`), frame cache, stream lock, `screen_mode` gate, `NAC_RT_SCREEN_INFO` QScreen dump, native-nav request slot + `QWindow::requestUpdate()` GUI wakeup (`nav_wake_gui`), reconnect-and-resend frame retry |
| `emulator-rt/guest-src/nac_rt_resolution.h` | **new**: single source of truth for the emulated display size (`NAC_RT_W/H` defaults 1920x720 = WHD, `NAC_RT_SCREEN` surface policy) |
| `emulator-rt/guest-src/nac_hmi_trace.h` | trace hooks; `NAC_RT_STATUSBAR_REGISTER` + **class-verified** `_ATTACH`/`_MISMATCH`, `NAC_RT_SCREENAREA`, `NAC_RT_SCREENINFO` (read-only `ScreenInfo` via `RTLD_NOLOAD`; DisplayCategory mapping decoded from the UiKit plugin: SD=0/HD=1/WHD=2/HD9=3) |
| `emulator-rt/guest-src/nac_menu_font.h` | generated 5×7 bitmap font (generator was `/tmp/gen_nac_font.py`; regenerate with `.venv/bin/python`) |
| `emulator-rt/guest/nac-payloads/scripts/*.sh` | 7 emulator-safe guest scripts (apply/revert, idempotent, write `/run/nac-menu/<id>.on` + `.status`) |
| `emulator-rt/guest/rt-start.sh` | stages scripts into `/etc/nac-payloads/scripts/`, passes `NAC_RT_PAYLOAD_MENU` to the HMI env |
| `tools/qemu_rt3.py` | whitelists `NAC_RT_PAYLOAD_MENU` into the guest env |
| `tools/run_visible_emu.py` | fixed `return result or 1` → `return result` so a clean witness exit is 0 |
| `tools/menu_witness.py`, `run-menu-test.sh` | automated end-to-end witness (clicks via `ViewerServer.queue_input`, the same path real clicks take); geometry and pixel thresholds derived from the live frame; per-frame memoised pixel scan |
| `tools/whd_witness.py`, `run-whd-test.sh` | WHD 1920x720 witness: pbuffer/presented surface, **required UiKit `category=WHD`**, scaled page, toggle/BACK, honest sidebar evidence (class-verified attach markers + NOTE that pixels are unproven) |
| `tools/rt_click_witness.py`, `run-carousel-test.sh` | stock-activation witness; tile clicks now mapped from SD space onto the live frame |
| `tools/qemu_rt3.py` | whitelists `NAC_RT_{SCREEN,SCREEN_DEBUG,CLUSTER_W,CLUSTER_H,DISPCFG,DISPMGR_WAIT}`, validates `NAC_RT_SCREEN`, bounds W/H and cluster sizes |
| `tools/run_visible_emu.py` | `--scale` default is now **2** (WHD window fits on screen); `--scale 1` for 1:1 |
| `emulator-rt/guest/rt-start.sh` | W/H defaults 1920x720, `NAC_RT_SCREEN(_DEBUG)` plumbed, boot plan D1 (`DisplayConfigurationService` + `DisplayManager` name wait, both non-fatal) |
| `emulator-rt/guest/software-display.sh` | Xvfb screen `${NAC_RT_W:-1920}x${NAC_RT_H:-720}x24` |
| `tools/rt_viewer_mac.swift` | opt-in `NAC_VIEWER_TEST_INPUT=1` posts a real NSWindow mouseDown/mouseUp (regression hook, inert otherwise) |
| `tools/test_viewer_input.py` | durable host-input regression test |
| `run-emu.sh`, `run-carousel.sh` | one-command interactive entry + env |
| — (moved) | research narrative, PoCs and the on-car lane: nac-exploit-lab repo (private) |
| `emulator-rt/images/rt.cpio.gz`, `emulator-rt/guest/libNacStreamBridge.so` | **built artifacts** — regenerated by `tools/prepare_rt.py` |

Rebuild everything (no QEMU):
```sh
NAC_RT_MINIMAL=1 /usr/bin/python3 tools/prepare_rt.py
```
`run_visible_emu.py` runs that automatically at each launch unless
`--skip-build`.

---

## 6. Hard-won gotchas (DO NOT re-derive / DO NOT break)

These cost hours in earlier sessions. Verified on this exact firmware/Mac.

1. **Never link guest binaries with `-z now`**: lld BIND_NOW output segfaults
   eglibc 2.18's `ld.so` during relocation processing. Link with
   `zig ld.lld -m armelf_linux_eabi -shared --hash-style=both
   --allow-shlib-undefined` (no `-z now`). Exes: `--entry _start
   --dynamic-linker /lib/ld-linux-armhf.so.3 --image-base 0x10000` + firmware
   `libc-2.18.so`/`libdl-2.18.so`. Compile with `tools/zig/zig cc -target
   arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -Os -fno-stack-protector
   -nostdlib -fPIC`, env `ZIG_CACHE_DIR=/tmp/zig-cache
   ZIG_GLOBAL_CACHE_DIR=/tmp/zig-global-cache TMPDIR=/tmp`.
2. **Never interpose `QOpenGLContext::swapBuffers`
   (`_ZN14QOpenGLContext11swapBuffersEP8QSurface`)**: a 1-arg hook on that
   2-arg member crashes the HMI in `QSurface::supportsOpenGL`. Input uses a
   `focusWindow()`/validated-window fallback instead.
3. **initrd**: base `earlyaudio-dynamic-emmc.cpio` ends with `TRAILER!!!` — cut
   it before appending the overlay or the kernel stops there. Base has no
   `/bin` — `prepare_rt.py` adds busybox + applet symlinks. `enter-guest.sh`
   has no shebang (run `/bin/sh /nac/enter-guest.sh`), and must wait for
   `/dev/mmcblk*` (TCG probe is slow). Rootfs must be mounted RW.
4. **Transport**: `-device usb-serial` on sabrelite's ci_hdrc HIGH-SPEED ports
   hard-exits QEMU (speed mismatch). Use FEC ethernet + slirp:
   `-nic user,model=imx.enet` + `board-rt.dtb` (ethernet@02188000 enabled),
   guest `insmod fec.ko`, `ifconfig eth0 10.0.2.15`, gw 10.0.2.2. `usb-tablet`
   is fine on `bus=usb-bus.3` but is not the input path used here.
5. **Serial console**: `-serial stdio` with subprocess pipes; reader thread MUST
   use `os.read(fd)` (BufferedReader stalls at 4096-byte boundaries). Never
   open a second client on a chardev unix socket (steals/kills the first).
6. **QEMU sabrelite has no display device** the guest can use (no PCI in guest
   kernel, no virtio-mmio, IPU/GPU unimplemented). Frames MUST be captured
   guest-side at `eglSwapBuffers` and streamed to a host viewer. FBO-aware
   capture: read `GL_DRAW_FRAMEBUFFER_BINDING`, `glReadPixels` from that FBO,
   capture BEFORE the real swap, restore GL state.
7. **Viewer**: default frontend is native **AppKit** (`swiftc`), not Tk — Aqua
   Tk 8.5 decodes the frame but its window paints white. Use `/usr/bin/python3`
   (system python has tkinter/PhotoImage; Homebrew python3.15 lacks
   `_tkinter`). If Stage Manager groups the window off to the left, select the
   NAC Viewer tile. `ViewerServer` accepts one connection at a time, keeps the
   last frame, and only sends input to the connection that supplied the
   displayed frame (`frame_generation == generation`).
8. **Qt 5.5 ARM32 ABI** (pinned in `notes/NAC-CAROUSEL-INPUT-ABI.md`):
   `QGuiApplication::topLevelWindows()` returns a QList whose `Data` has
   begin at +8, end at +12, elements at +16 (element units); compare entries
   **by address only**, never dereference. `QEvent` type int at offset +8.
   `handleMouseEvent` dereferences its `QWindow*` via `getAndRef` **before**
   queueing — a stale cached pointer SIGSEGVs. The UiKit QML plugin is
   dlopened into **local scope**: `dlsym(RTLD_DEFAULT/RTLD_NEXT)` cannot see
   it; use `dlopen(path, RTLD_LAZY|RTLD_NOLOAD)` for read-only calls, and
   **never interpose its members with RTLD_NEXT pass-throughs** (they silently
   swallow the whole stock chain).
9. **Raw QML mouse events never reach carousel tiles**: the compiled `Screen`
   root consumes them by design. In the car, touch comes from winston →
   `InputEvents` command channel. The old witness completes tile selection
   through the stock knob path (`BaseScreen::setFocusIndex` +
   `BaseButton::activate` → its own ~50 ms QTimer → `onActivationTimeout` →
   `released`/`clicked` → `CCarouselHandler::applicationChanged`). That stock
   completion **must run on the GUI thread** (it starts a QTimer) — in
   interactive mode the socket thread deliberately skips it.
10. **TCG is slow**: boot to shell ~2–5 min wall, HMI several more, swaps
    ~30–60 s apart when idle. Be patient, use long timeouts, and **run only one
    QEMU at a time** (`emulator-rt/images/.qemu-rt.lock`, non-blocking flock;
    `tools/qemu_rt3.py` enforces it). The witness deadline is 900 s.
11. **Env plumbing**: `qemu_rt3.py` passes only a whitelisted set of `NAC_RT_*`
    variables into the guest; `rt-start.sh` must explicitly include any new one
    in the HMI `env` line. Currently plumbed: `W H PORT PROBE SWAPS LOGGER MODE
    TRACE_HMI WELCOME_TEST PEUGEOT_WELCOME CAROUSEL_TEST CAROUSEL_KEEP_OPEN
    SUPPRESS_ONOFF PAYLOAD_MENU SCREEN SCREEN_DEBUG CLUSTER_W CLUSTER_H DISPCFG
    DISPMGR_WAIT` (W/H bounded to 4096x2160; `NAC_RT_SCREEN` validated to
    `primary|cluster|all`). Both `NAC_RT_PAYLOAD_MENU` and `NAC_RT_SCREEN_DEBUG`
    are set in `run-carousel.sh`; `rt-start.sh` passes `NAC_RT_SCREEN` and
    `NAC_RT_SCREEN_DEBUG` to the HMI and derives W/H defaults of 1920x720.
12. **Diagnostics are opt-in and guest-side only**: `NAC_RT_CAROUSEL_KEEP_OPEN=1`
    denies the stock ~5 s menu auto-hide, `NAC_RT_SUPPRESS_ONOFF=1` skips the
    charging popup raised by missing power services,
    `NAC_RT_PEUGEOT_WELCOME=1` points the stock Welcome Image at the genuine
    Peugeot artwork. No firmware file is permanently modified.
13. **Display geometry**: `NAC_RT_W/H` (default **1920x720 = WHD**) sizes the
    pbuffer, the Xvfb screen, the streamed `NACF` frames and the viewer window.
    The **factory QML layout** is chosen by `ScreenInfo::setResolution()`, which
    matches the QScreen size against `UiKitSettings::screenResolutions()`; the
    built-in table (`UiKitSettings::loadDefault`, decompiled) is **SD 800x480,
    HD 1280x768, WHD 1920x720, HD9 1280x720** and the stored
    `ScreenInfo::DisplayCategory` enum is **SD=0, HD=1, WHD=2, HD9=3** (the
    rodata literals `SD/HD/WHD/HD9` at file vaddrs `0x58b9c/0x58ba0/0x58ba4/
    0x58ba8` are compared in that order; decomp addresses are +0x10000 because
    of the Ghidra image base). **At 1920x720 this build therefore resolves
    category `WHD(2)`** — an earlier claim in these notes that it was
    `HD9(2)` was a mislabelled enum in the trace helper and is fixed in
    `nac_hmi_trace.h`. There is **no environment variable** for the category:
    `grep UIFwkTelecoding_` matches no binary/QML in this rootfs, so an env
    override is dead code and is deliberately not shipped. The bridge's own
    script page *does* scale: `px_scale(v)=v*w/800`, `py_scale(v)=v*h/480`,
    and at 800x480 it reproduces the original constants exactly (header 64,
    rows y=78 pitch 44 height 40, BACK (w-120,14) 96x36, pill 88x28, status bar
    h-56/34). `render_menu` and `menu_action` share one `menu_geometry()` so
    they cannot drift.
    **Secondary surfaces**: when this HMI creates more than one window surface,
    `NAC_RT_SCREEN` selects the size policy (`all` = default, one geometry for
    every surface = pre-WHD behaviour; `primary`/`cluster` = opt-in experiment
    giving non-primary surfaces `NAC_RT_CLUSTER_W/H`, default 1280x720). The
    default is `all` on purpose: the UiKit category is decided by whichever
    `ScreenInfo` is constructed last, so unequal surfaces can flip the layout.
    Change it only with `NAC_RT_SCREENINFO` markers in hand.
14. `stream_lock` serialises `send_all` between the GUI thread and the socket
    thread; `system()` for the guest scripts runs on the socket thread (fork+exec
    is fine, but don't add Qt GUI work there).
15. **`--console-commands` must reach `qemu_rt3.py`'s `boot(diagnostics=...)`**:
    it is the diagnostic-lane name for the `extra.cmd` loop (stock lane uses
    `--diagnostics`, no chroot). Until 2026-11-22 the flag was parsed but never
    used, so guest verification commands silently never ran (the guest-script
    witness failed with `guest verification of the apply did not arrive` while
    the bridge-side apply was rc=0). Fixed in `tools/qemu_rt3.py`; the stock
    lane's extra.cmd loop now correctly skips `chroot /mnt/root`.
16. **Stream sends are retried**: a 1920x720 frame is 4.1 MB; the bridge sets
    `SO_SNDTIMEO=3s` and reconnects once per failed frame
    (`NAC_RT_STREAM_LOST attempt=N`). The host witnesses memoise their
    per-frame pixel scan — re-scanning 1.4 M pixels every 15 ms starved the
    TCP poll and made the guest lose its last idle frame (no later swap would
    ever re-send it).
17. **Guest scripts run inside the HMI's chroot** (`/mnt/root`), but
    `/proc/mounts` reports the namespace path (`/mnt/root/usr/...`). Any
    mount check in a guest script must match the chroot-relative path as a
    **suffix** (see `mounted_on()` in `aa-fullscreen-real.sh`), never with
    `$1 == $2`; the strict compare made `revert` take the "NOT APPLIED"
    branch, leave the bind mount in place and still print REVERTED (caught by
    the in-guest revert probe: `TARGET_SHA=<candidate> MOUNT=1` after a
    "successful" revert). Guests hitting an *echoed* command line on the
    serial console must also build witness markers from adjacent quoted pieces
    (`echo "NAC_STATUS""_END"`), or the echo itself satisfies the marker wait
    before any output exists.

---

## 7. Verification evidence (this session, on this Mac)

- **`NAC_RT_W=800 NAC_RT_H=480 ./run-menu-test.sh` → `MENU WITNESS PASS`,
  exit 0** (2026-11-22 23:5x, SD diagnostic; log `/tmp/w-menu2.log`, console
  `/tmp/nac-visible-p5al546f/console.log`): carousel 54,550 nonblack px ->
  settings page 384,000 px changed -> script toggled (3,520 px changed) ->
  BACK restores 54,550 px.
- Historical `./run-menu-test.sh` PASS on an earlier build. Console
  (`/tmp/nac-visible-o50qcswy/console.log`) shows
  `NAC_RT_TOPLIST ... <-WANT` and
  `NAC_RT_INJECT type=1 x=155 y=400 win=0x8d24e8 via=carousel buttons=1
  vis=1 exp=1` — i.e. real touches delivered into the **genuine factory
  carousel window**, no crash. Also `NAC_MENU_TOGGLE id=aa-fullscreen
  action=apply rc=0`, `screenWidth=1920`, `/run/nac-menu/aa-fullscreen.on`,
  `NAC_MENU_BACK`.
- Frame evidence: carousel 54,550 non-black px → menu 384,000 (fully painted)
  → toggled page +3,872 px changed (status line) → back 54,550 px (carousel
  restored). Rendered page visually inspected: dark NAC-style settings screen,
  7 rows, OFF/ON pills, BACK button, status line.
- `./run-carousel-test.sh` → `WITNESS PASS`, exit 0 (no regression).
- **Live human-driven session** (`/tmp/nac-visible-xj_oofme/console.log`, a real
  `./run-emu.sh` run, not the automated witness): real mouse clicks produced
  `NAC_MENU_OPEN x=122 y=451` (bottom-left tile), `NAC_MENU_TOGGLE
  id=aa-fullscreen action=apply rc=0 status=APPLIED AA CFG WRITTEN 1920X720`,
  then a second row click `... action=revert rc=0 status=REVERTED AA CFG
  RESTORED`, `NAC_MENU_BACK x=720 y=27`, and `NAC_MENU_HINT` for two other
  tiles. So apply/revert/BACK and the hint all work with actual human clicks.
  That session logged `NAC_RT_INJECT_NO_WINDOW` for raw Qt injection (no focus
  window was live) — the script page still responded because clicks are handled
  in the bridge; this is the documented §8 limitation, not a failure.
- **`./run-carousel-test.sh` → `WITNESS PASS`, exit 0** (2026-11-22 23:5x,
  WHD; log `/tmp/w-carousel2.log`, console
  `/tmp/nac-visible-e7kb4x14/console.log`): 3 clicks delivered, a real
  AppKit-window ScreenCaptureKit capture at
  `/tmp/nac-carousel-macos-window.png` (window 17622, capture 1920x834),
  `after Media click: 136301 pixels differ`, `applicationChanged_native=1`,
  no crash. The legacy non-interactive stock-activation path is unchanged.
- `tools/test_viewer_input.py` → `PASS`: `[(b'NACI', 1, 100, 165),
  (b'NACI', 2, 100, 165)]`.
- **Real-window compositor + click test PASS** (`/tmp/t2e.log`, console
  `/tmp/nac-visible-5eyxxc4e/console.log`, exit 0):
  `:404` `NAC_RT_WHD_ASSETS_STAGED=12` (real `Pixel_hd` art staged),
  `:483` pbuffer 1920x720, `:524` `category=WHD(2)`,
  `:527` **`NAC_RT_COMPOSE=1 note=software-compositor-real-windows`**,
  `:547` carousel window item size 1280x720, then a click on the composed
  screen: `:564` `NAC_MENU_NAV_DELIVER seq=1 tile=0 px=248 py=120
  age_ms=6609` → `:575` `NAC_MENU_NAV_RESULT seq=1 tile=0 ok=1` (genuine stock
  activation), `:576` `NAC_MENU_OPEN x=568 y=600` (script page),
  `:583` `NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0`,
  `:585` `NAC_MENU_BACK x=1747 y=48`. Zero `NAC_RT_HMI_EXIT=139`/crash.
  Evidence frames `/tmp/nac-real-carousel.{ppm,png}`,
  `/tmp/nac-real-payload.{ppm,png}`, `/tmp/nac-final-live.{ppm,png}`.
- **Real WHD status-bar screens shown through the STOCK ScreenManager**
  (dedicated run `/tmp/nac-visible-ox9mc3a0/console.log`):
  `:563` `NAC_RT_STATUSBAR_ATTACH side=LW
  class=LWHDScreenUILogicZ5_QMLTYPE_7`, `:571` `side=RW
  class=RWHDScreenUILogicZ5_QMLTYPE_33`, `:574`
  `NAC_RT_STATUSBAR_SHOW_REQUEST side=LW id=... call=1 side=RW ... call=1`,
  with `requestShow name=LWHDScreenUILogicZ5.qml` / `...RW...` and
  `zoneShow ... zone=5 result=1`. Real `image://ambiance` art resolution is
  proven by the background window changing from `nonblack=0` to
  `nonblack=335891` once the `Pixel_hd` members are staged
  (`/tmp/nac-visible-f55u4syr/console.log:544`).
- **Final live interactive session** (`NAC_RT_SKIP_BUILD=1 ./run-emu.sh`, WHD
  default, viewer left open for the user): console
  `/tmp/nac-visible-l7p6td3g/console.log` shows
  `:475` `NAC_RT_PBUFFER_CREATED=1920x720`,
  `:511` `NAC_RT_SCREENINFO stage=firstRender category=WHD(2) resolution=1920x720`,
  `:514` `NAC_MENU_NAV_ENABLED tick_ms=60 ttl_ms=1500 payload_menu=1`,
  `:533` `NAC_HMI_TRACE carousel_capture_window`, `:541` factory carousel render
  `nonblack=130864` streamed to the AppKit viewer. Clicks made in that window go
  through the same NACI path the nav/menu/WHD witnesses drive (their automated
  clicks are injected via the viewer's own `queue_input`).
- A real HID-level click was also verified with a `CGEventPost` probe
  (`AXIsProcessTrusted=true`) during development.
- **Native navigation: runtime-proven (2026-11-22 23:5x, WHD default).**
  `NAC_RT_SKIP_BUILD=1 ./run-nav-test.sh` → **`NAV WITNESS PASS`**, exit 0.
  Test log `/tmp/nav-test-oct.log`; guest console
  `/tmp/nac-visible-av9ggkct/console.log`:
  `:549` `NAC_MENU_NAV_REQUEST tile=0 seq=1 px=372 py=120` →
  `:554` **`NAC_MENU_NAV_WAKE seq=1 window=0x12b6a30 via=requestUpdate n=1`** →
  `:555` `NAC_MENU_NAV_DELIVER … age_ms=538` →
  `:566` `NAC_MENU_NAV_RESULT seq=1 tile=0 ok=1` →
  `:604/:607/:633` `applicationChanged count=1/2/3`. The witness summary is
  `requests=4 deliver=4 ok=4 failed=0 stale=0 nav_fail=0 tiles=0,1,2
  applicationChanged 0->3 timer_evidence=True`; every check `ok`; **zero**
  `NAC_RT_HMI_EXIT=139` (grep count 0). The fix is documented in
  `nac-exploit-lab (private)` §3.3: the socket thread posts a stock
  `QWindow::requestUpdate()` so the GUI thread renders once, swaps, and
  drains the nav slot; the null-receiver `QTimer::singleShot` crash stays
  disabled and the worker-thread `sendPostedEvents` fallback is not relied on
  (`NAC_MENU_NAV_NOT_GUI_THREAD` at `:531`).
- **WHD category is proven: `NAC_RT_SCREENINFO stage=firstRender category=WHD(2)
  resolution=1920x720`** (same console `:518`; also `/tmp/nac-visible-zo1aa_p4`
  `:516` and `/tmp/nac-visible-wjgm9wi8/console.log:518`).
- **`./run-whd-test.sh` -> `WHD WITNESS PASS` (exit 0)**, run dir
  `/tmp/nac-visible-wjgm9wi8`, evidence `/tmp/nac-whd-{carousel,settings,
  toggled,back,live}.ppm` (1920x720 each): pbuffer + presented surface
  1920x720, UiKit `category=WHD(2)`, factory carousel 130,864 nonblack px ->
  scaled script page (1,382,400 px changed) -> `NAC_MENU_TOGGLE id=aa-fullscreen
  action=apply rc=0 status=APPLIED AA CFG WRITTEN 1920X720` (10,764 px
  changed) -> BACK restores 130,864 px. The pass prints the honest sidebar
  NOTE described above. The enum was decoded from `libdeclarative_uikitplugin.so.1.0.0`:
  `UiKitSettings::loadDefault` table is SD 800x480 / HD 1280x768 / **WHD
  1920x720** / HD9 1280x720 and `ScreenInfo::setResolution` stores 0/1/2/3 in
  the `SD/HD/WHD/HD9` literal order (see §6.13). The old `HD9(2)` label was a
  trace-helper naming bug.
- **WHD sidebars: registration is real, pixels are not.** `NAC_RT_STATUSBAR_
  REGISTER side=LW`/`RW` appears in every WHD run, but the class-verified
  attach hook reports `NAC_RT_STATUSBAR_ATTACH_MISMATCH side=LW
  class=Image_QMLTYPE_0` (welcome image, not `LWHDScreenUILogicZ5`) — the old
  `ATTACH … name=LWHDScreenUILogicZ5` line was a false attribution and is
  fixed. No status-bar window renders and the stream is a single-window
  surface snapshot, so milestone 2 stays unproven (§8.7).
- **Stream robustness (found by the WHD witness run):** a 1920x720 frame is
  4.1 MB and a stalled host could make the guest's `send()` time out after
  300 ms, losing the idle HMI's last frame for good. Fixed in the bridge: 3 s
  `SO_SNDTIMEO` plus one reconnect-and-resend retry per frame
  (`NAC_RT_STREAM_LOST attempt=N`), and the witnesses memoise their
  per-frame pixel scan (it was re-scanning 1.4 M pixels every 15 ms and
  starving the TCP poll).
- `NAC_RT_MINIMAL=1 /usr/bin/python3 tools/prepare_rt.py` builds clean;
  `python3 -m py_compile` and `sh -n` pass on all changed scripts.
- **Guest-script lane: `NAC_RT_W=800 NAC_RT_H=480 ./run-payload-test.sh` →
  `PAYLOAD WITNESS PASS (real)`, exit 0** (2026-11-22 23:5x; log
  `/tmp/w-payload5.log`, console `/tmp/nac-visible-vb4gh2ie/console.log`,
  PPMs `/tmp/nac-payload-{carousel,menu,applied,reverted,live}.ppm`).
  Apply probe in-guest: `NAC_STATUS_BEGIN` (`:558`),
  `TARGET_SHA=416c2547…` (`:562`), `CFG_SHA=82dd06f7…` (`:563`),
  `MARKER=/run/nac-menu/aa-fullscreen-real.on` (`:573`), `MOUNT=1` (`:574`),
  full cfg bytes (`readFromFile=true … videoResolution=1080p`). Revert probe:
  `TARGET_SHA=729c8f66…` (stock), `MOUNT=0` (`:586-591`) — a **true** in-guest
  unmount + stock restore. `candidate staged at boot` =
  `NAC_AA_CANDIDATE_STAGED … sha=416c2547… vehicle_tested=false` (`:393`).
  Two harness bugs were found and fixed on the way: `--console-commands` was
  parsed but never forwarded to the guest command loop in `tools/qemu_rt3.py`,
  and `aa-fullscreen-real.sh`'s `mounted_on()` compared a chroot-relative path
  against the namespace path in `/proc/mounts`, so revert skipped the umount
  and still reported success (now matches by suffix and reports
  `NOT APPLIED (EMU)` honestly). `NAC_RT_PAYLOAD_RESTART=1` S3 lane remains
  opt-in and unrun.

---

## 8. Honest limitations (do not overstate)

1. This is the factory HMI inside the **diagnostic initramfs/chroot**, not a
   stock systemd boot (`notes/REALTIME-EMU.md` §"Stock boot versus the stock
   display"). Master/SurfaceManager are only partially provisioned; the
   `applicationChanged` master→HMI screen switch is not observed.
2. The `SETTINGS / PATCHES & PAYLOADS` page is **rendered by our bridge**
   (bitmap font) inside the real HMI process, reached by clicking the genuine
   bottom-left carousel tile. It is **not** the vehicle's own settings QML
   plugin. It looks native and is a real in-guest surface.
3. The emulator's script page runs **safe stand-ins only**. The on-car
   variants (nac-exploit-lab, private) are unchanged; `/dev/fb0`, the pcl
   persistence daemons, unionfs mounts and HMI restarts are not exercised in
   QEMU.
4. Raw Qt touch injection uses a validated live window
   (`topLevelWindows()` address-only check, else fresh `focusWindow()`, else
   safe drop with `NAC_RT_INJECT_NO_WINDOW`). When no factory window is live the
   script page still responds because its clicks are handled in the bridge.
5. Tile **icon art** via `image://ambiance/` is unverified; the carousel shows
   labels + pressed-state backgrounds, not the full Pixel icon set.
6. All offsets/addresses (CCarouselHandler at `+0x15c`, literal vaddr
   `0x37937230`, moc signal indices, QList layout) are pinned to
   **44.07.33.32** and must be re-derived for any other firmware.
7. **WHD sidebars: the REAL stock path now runs; the data is what is missing.**
   `NAC_RT_STATUSBAR_SHOW=1` makes the bridge call the **stock**
   `uifwk::screens::ScreenManager::requestShow(ScreenID*)` for the
   `STATUSBAR_LEFT`/`STATUSBAR_RIGHT` screens that the HMI itself registered
   (the same call `CStatusLineManager::showWHDStatusBar()` makes). The real
   QML loads and attaches - class-verified markers
   `NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_7` and
   `... side=RW class=RWHDScreenUILogicZ5_QMLTYPE_33`, with
   `requestShow name=LWHDScreenUILogicZ5.qml` and `zoneShow ... zone=5
   result=1`. The real `Pixel_hd` universe art (`FOND_trame_whd`,
   `statusbar_WHD_*`, icons) is staged by `tools/prepare_rt.py`; without it the
   background window rendered `nonblack=0`, with it `nonblack=335891`. The
   software compositor (`NAC_RT_COMPOSE=1`) then places the real windows at the
   `[WHD]` geometry. **What is still absent is the status-line group DATA**
   (clock, outside temperature, climate, navigation): their internal-app
   services/D-Bus interfaces are not provisioned, and the stock QML hides
   unavailable groups (`visible: temperatureGroup.isAvailable`,
   `StatusLineApi.isClimateGroupVisible`, ...). Do not claim a working clock /
   temperature; do not draw fake sidebars either (the opt-in
   `NAC_RT_WHDSHELL` drawn shell is a diagnostic only).
8. **WHD default: geometry + UiKit category + real window composition are
   runtime-verified** (`NAC_RT_PBUFFER_CREATED=1920x720`,
   `NAC_RT_SCREENINFO category=WHD(2)`, `NAC_RT_COMPOSE=1`, real status-bar
   QML attach markers). The carousel *item* is 1280x720 and the compositor
   places it at the stock x=320. Sidebar group text remains unavailable (7).
9. **A successful carousel activation does not show the Media/Phone screen.**
   `applicationChanged` runs and makes its `HMIMasterClientLib` vtable call;
   the log then shows `ONOFF_0017_PleaseWait.qml` attaching (the stock
   app-switch wait screen), but the master in this diagnostic boot cannot
   complete the switch to an app that is not running. What is proven is the
   HMI-side navigation chain, not a visible app screen. **Measured in compose
   mode:** the first tile activation is delivered
   (`/tmp/nac-visible-5eyxxc4e/console.log:564-575`), after which the HMI GUI
   thread waits in that stock app-switch state (the missing master/app services
   never answer); later tile activations queue as `NAV_REQUEST` without a
   delivery. Script-page interaction keeps working (socket thread). The fix is
   to provision the real master/app services, not to fake app screens.

---

## 9. What genuinely remains (all on-car / future work)

- **Status-line group data**: the real sidebar QML/art now load and are
  composited, but clock/temperature/climate/navigation group contents need the
  internal-app group services (D-Bus) that this diagnostic boot does not run.
  Provision those services (or the stock units) rather than drawing data.
- **Real application screens** (Media/Phone/Navigation/Climate/Vehicle/
  Settings): they are separate native processes + systemd units drawn on
  wayland surfaces, so HMIInternalApplication cannot host them; a tile
  activation reaches the stock `applicationChanged` and the master shows
  `PleaseWait`, but the app process/surface is missing.
- **Visible app switch** (Media/Phone screen after `applicationChanged`): the
  master's `PleaseWait` wait screen appears, then nothing, because the target
  application process is not running in this diagnostic boot.
- **On-car deployment** (`notes/PHASE2.md`): the on-car agent (zig → ARM32,
  symbols verified), its 7 guest-script JSONs, idempotent scripts, ES5 `menu.html`
  and the ≤100-byte `URL_PSA` bootstrap already exist and were
  host-functional-tested; the material now lives in nac-exploit-lab (private).
  Still open: bench validation on QEMU, then the vehicle procedure
  (`run-menu.sh` in nac-exploit-lab): install → toggles → restore `URL_PSA` →
  power-off verify stock behaviour.
  First on-car run must be the `reboot-test` chain with someone watching the
  unit. Never flash modified SWL, never touch bootloader/OCOTP.
- **True in-vehicle touch path**: simulate the `InputEvents` command channel
  (`HMIMasterClientLib::sltRegisterInputCommand`,
  `CCarouselHandler::sltInputCommandReceived`) to close the last fidelity gap.
- Resolve the `QQuickWindow::sendEvent` interposition asymmetry; verify
  ambiance icon art.
- Faster boots (snapshot-based resume) — each TCG cycle is minutes.
- Stock-systemd boot completeness (`early-init.sh`, persistence, D-Bus
  provisioning, `/dev/galcore`, compositor).

---

## 9b. Real-window compositor + real status bars (2026-11-23)

Documented in **`notes/REAL-COMPOSITOR.md`**: why a compositor is needed, the
real `Pixel_hd` asset staging, the stock `ScreenManager::requestShow` trigger
for the registered WHD status-bar screens (class-verified attach), the software
compositor that places the real stock windows at the `[WHD]` zone geometry, and
the honest data gap. `NAC_RT_COMPOSE=1` and `NAC_RT_STATUSBAR_SHOW=1` are the
defaults for `./run-emu.sh`; the bridge-drawn WHD shell (`NAC_RT_WHDSHELL=1`)
is an opt-in diagnostic and must never be described as the OS UI.

---

## 9c. Real application processes (2026-11-23, first lane)

`NAC_RT_MODE=app` (`emulator-rt/guest/rt-start.sh`, plumbed through
`tools/qemu_rt3.py` / `tools/run_visible_emu.py --mode app`) runs a **real app
binary** (default `/usr/bin/ovip/Media/MediaApp`) on the same private bus +
software display + stream bridge as the HMI lane. First run:
`/tmp/nac-visible-9xxkt_dc` — MediaApp launched
(`console.log:449`), created its 1920x720 Qt/EGL surface (`:459`), streamed
(`:473`) and registered the real bus names
`com.ovip.interHMI.Communication.MediaHMI` / `com.contiautomotive.IAudioSource.media`.
It then blocks in the AFW/NSM lifecycle handshake before drawing
(`/proc/898/wchan=poll_schedule_timeout`). The AFW extension libs
(`libAEC.so`, `libAppExecControlBackendPlugin.so`, `libContentBrokerManager.so`)
are confirmed loaded into `ApplicationFwkCore` (`/proc/543/maps`), yet its
adaptor still logs a `CallerReference` QtDBus metatype relay failure. The stock LUC/focus units
(`luc-manager.service`, `luc@.service`, `HMISystemApplication`,
`ovip-sys-start-focussed.service`) are not started by the diagnostic stack;
the car's app units also assume systemd + `-platform wayland`, neither present.
Details, evidence and the ordered next steps: **`notes/REAL-APPS.md`**
(round-2 update: D-Bus call tracing shows the app retries the master
ClientBroker `sltRegisterInputCommand`; probe tooling is
`emulator-rt/guest/nac-app-probe.sh` + `NAC_RT_DBUS_TRACE=1`).
(round-3 update: `prepare_rt.py` no longer overwrites the locally-owned
`hmi-start.sh`/`software-display.sh`; the real-status-bar lane now starts the
stock date-and-time daemon, HMISystemApplication, the real Node Startup
Controller and a `systemd --user` (which segfaults on this kernel). GENIVI
upstream enums were obtained: `SetNodeState` calls succeed (1 = Ok) and NSM can
reach FullyOperational(5); the master's HmiSessionState is already Active(3),
so the remaining app blocker is the AFW `registerApplication`/`CallerReference`
metatype path, and sidebar groups still render empty.)
(round-4 update: the master's real ClientBroker API was introspected
(`allocateBroker`, `sltApplicationIdAvailable`, `setHMIInternalAppId`,
`sltAddStatusLineGroup`, `sltRegisterInputCommand`, ..., signal
`sgnShowStatusLineGroup`); the stock `GroupArea` enum and the genuine WHD clock
and outside-temperature group QML (`qrc:/InternalGroups/SETTINGS_0001_Group_
TimeLogic_WHD.qml`, `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`) were
located; a real Music-tile click enters the stock nav path but still hits the
app-switch wait (no NAV_RESULT, no app process) and sidebars remain empty.
Next: drive `sltAddStatusLineGroup` in the HMI lane.)
(round-5 update: new `libNacDbusCall.so` guest helper (real libdbus, VARIANT
arguments, linked NOT dlopen'd) successfully drives both the master ClientBroker
and the HMI's own `com.ovip.uifwk.internalApplicationService`
(`sltAddStatusLineGroup` etc.); all calls are delivered but the status bar still
renders empty because the HMI handlers report missing AFW domain interfaces
(`com.ovip.afw.carinfo.DateTime`, `...HmiAfwk.InternalAppInterface`,
`...HmiAfwk.SettingsInterface`). Round 6: bring up the provider of those domain
services, then re-add groups 0/1 and capture the real clock/temperature.)
(round-6 update: the provider map is fully decoded from the shipped QSF DB:
DateTime -> `com.contiautomotive.carinfo` = `/usr/bin/CarInfo`;
Settings -> `com.ovip.interHMI.Communication.SettingsHMI` = SettingsApp;
HmiAfwk interfaces -> `org.ovip.uifwk` = master. CarInfo + SettingsApp are now
started in the real-status-bar lane and verified alive/owning their bus names.
46 stock `sltAddStatusLineGroup` calls were delivered (master + HMI internal
service, ids 0..21) with no errors, but the status bar still renders empty: the
remaining link is the HMI-side IInternalApp/InternalAppApi visibility/data
provider (not registered by the master in this lane), the same AFW
registration family that blocks the real app processes.)
`NAC_RT_MODE=app` is opt-in and does not affect `./run-emu.sh` or the witnesses.

---

## 10. Document index

| File | What it is | Status |
|---|---|---|
| `HANDOFF.md` | **this file — current state, start here** | current |
| `README.md` | short root-level index pointing to this file | current |
| `notes/HANDOFF-PROMPT.md` | short paste-ready prompt for another model | updated/current |
| `nac-exploit-lab (private)` | interactive menu: architecture, root cause, verification, limits | current |
| `notes/REALTIME-EMU.md` | run/usage commands + long build history + gotchas | current (top section updated) |
| `notes/REAL-COMPOSITOR.md` | real-window software compositor + real WHD status-bar screens + real `Pixel_hd` art staging | current |
| `notes/REAL-APPS.md` | **new**: real application processes lane (`NAC_RT_MODE=app`): what runs, where it blocks, next steps | current |
| `notes/NAC-CAROUSEL-INPUT-ABI.md` | RE record: addresses, ABI facts, stock input chain, evidence index | current reference |
| `notes/PROJECT-STATUS.md` | high-level status | updated |
| — (moved) | research narrative and PoCs: nac-exploit-lab repo (private) | moved 2026-11-27 |
| `notes/FINDINGS.md` | evidence ledger | historical |
| `notes/EMULATION.md`, `notes/PHASE2.md`, `nac-exploit-lab (private)` | early planning / on-car plan / telecoding store answer | historical (on-car parts still relevant) |
| `notes/REALTIME-EMU.md` §"Making UI content visible" | earlier black-HMI / WebPortal fallback investigation | **historical** — the real HMI is now visibly running |
