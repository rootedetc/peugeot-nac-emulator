> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# HANDOFF PROMPT — 2026-11-23 (paste this to the next agent)

> Self-contained brief. The agent receiving this has no prior context.
> Authoritative detail lives in `notes/STATUS-2026-11-23.md`; this prompt is the
> entry point and the contract.

---

## YOUR MISSION

Continue a project in `/Users/marko/Documents/peugeot` that emulates the **REAL
Peugeot/Citroën NAC Wave 4 infotainment OS** (firmware `44.07.33.32_NAC-r0`,
ARM i.MX6, Qt 5.5.0, eglibc 2.18) inside QEMU on macOS, so the owner can click
around the genuine car UI and test modifications **before** touching the
vehicle.

**End goal (the user's words):** *"emulate the infotainment NAC OS fully with
app launching, such as media, applications, phone, etc. also it needs to be
possible for the user to click on ui elements and that a click behaves like a
touch on the infotainment screen."*

Concretely "done" means all of:

1. WHD **1920×720** display with the real stock **sidebars / status bars
   visible** (sidebars `x∈[0,320)` and `[1600,1920)`, content `[320,1600)`).
2. **Carousel tile clicks open real app screens** — Media, Phone, Navigation,
   Climate, Vehicle, Settings, Radio, Apps/Drive — each rendering its own
   **real QML screen from the shipped app binary**.
3. A host mouse click behaves exactly like a **touch** on the infotainment
   screen.
4. Sidebar groups show real data (clock / temperature) where the real service
   stack can supply it.
5. Everything **RAM / disposable**, proven with **automated clicks + PPM/PNG
   evidence**, and documented honestly (`vehicle_tested=false`,
   `installable=false`).

## CRITICAL: IT MUST BE REAL EMULATION, NOT A DEMO

The owner previously caught an attempt to build a "fake clone" and was explicit:
*"are u building a demo/fake emulator?? i told you i want to emulate the OS on
my mac. not to build a fake clone."*

They DO allow debug/mock data **only** for things the emulator physically
cannot have: *"obv the emulated infotainment system wont have radio antenna, and
connection to the car - so if theres stuff where u need to insert 'debug' or
'mock' data, that is fine. just make it an actual emulation of the OS, and not a
demo, fake composition BS."*

So: real firmware binaries, real Qt/QML, real D-Bus services, real pixels. A
missing **backend service** may be stubbed (documented as such); **UI must never
be mocked or drawn by the emulator**. The `NAC_RT_WHDSHELL=1` bridge-drawn shell
is opt-in diagnostic only and **OFF by default** — keep it that way.

## NON-NEGOTIABLE SAFETY RULES

- QEMU always `snapshot=on`; the SD rootfs image is read-only input.
- **One QEMU at a time** (`emulator-rt/images/.qemu-rt.lock`).
- Guest writes only to the initramfs overlay (`/tmp/nac/…`), tmpfs
  (`/var`, `/Data`, `/media`, `/dev/shm`, `/run`), and bind mounts.
- **NEVER** write `firmware/`, `repos/`, `patched/`, `payload-menu/`.
- **No** NAND/eMMC writes, **no** SWL/USB flashing, **no** bootloader/OCOTP/HAB
  fuse changes, no unionfs-over-`/usr`, no root remount.
- Any deviation must emit a `NAC_RT_*` console marker.
- Never link guest binaries `-z now` (lld BIND_NOW segfaults eglibc 2.18
  `ld.so`); never interpose `QMetaType::type` or
  `QOpenGLContext::swapBuffers` (both killed processes in earlier rounds).
- `vehicle_tested=false`, `installable=false` — never claim otherwise.

## READ THESE FIRST (in this order)

1. `notes/STATUS-2026-11-23.md` — **the authoritative handover.** §H has the
   verbatim intent, exact state, tooling gotchas, queued work, first commands.
2. `notes/REAL-APPS.md` — §3h is the **8-layer root cause** of the app-launch
   blocker; **§3i is the r18 breakthrough** (first real app pixels).
3. `notes/README.md` — index of all 30 notes.
4. `HANDOFF.md` — earlier scope (carousel / guest scripts / input); its "all
   achieved" TL;DR covers only the *old* scope.
5. `notes/RE-REGDONE.md`, `notes/RE-APPSHOW.md`, `notes/RE-STATUSLINE.md`,
   `notes/RE-HMIAFKW.md`, `notes/BOOT-LANE.md`, `notes/VIEWER-MULTISTREAM.md`,
   `notes/RE-VIV-SHIM.md` as needed.

## CURRENT STATE — WHAT ALREADY WORKS (do not redo, do not re-prove)

- Firmware boots in QEMU; real Peugeot welcome → **real WHD 1920×720 carousel**
  with real `Pixel_hd` status-bar/sidebar art.
- **Mouse click = touch** through the genuine stock GUI-thread chain
  (`BaseScreen::setFocusIndex` → `BaseButton::activate` → QTimer →
  `released`/`clicked` → QML `onClicked` → `CCarouselHandler::
  applicationChanged`). `./run-carousel-test.sh` prints `WITNESS PASS`.
- Runtime **guest script toggles** (SETTINGS → PATCHES & PAYLOADS) work and revert.
- Real system bus, NSM, UIFwk master, CarInfo, `HMISystemApplication`,
  `SettingsApp` run in the lane.
- **r18 BREAKTHROUGH: a real app screen renders.** `evidence/r18/app-live.png`
  shows the genuine stock MediaApp QML (`Sort: Artist`, `OPTIONS`, `List`,
  `SOURCES`) — 10 395 non-black pixels — from the shipped
  `/usr/bin/ovip/Media/MediaApp` under `minimalegl` + softpipe, streamed by
  `libNacStreamBridge.so`.
- The AFW registration handshake now completes via an explicitly-allowed
  **DEBUG stand-in** for the AEC service (see below).

## THE ARCHITECTURE IN ONE PARAGRAPH

Stock ARM binaries run in QEMU. There is no `/dev/galcore` (no Vivante GPU), so
the real winston/wayland compositor cannot run. Instead a diagnostic
`minimalegl` + softpipe pbuffer is used and an `LD_PRELOAD`
(`emulator-rt/guest-src/nac_stream_bridge.c` → `libNacStreamBridge.so`) streams
the **real EGL/GL frames** to a native macOS AppKit viewer:
`"NACF" u32 seq u32 w u32 h u32 len` + RGB24 over TCP. Input comes back as
13-byte `"NACI"` records (`<4sBII>`: magic, type 0=move/1=press/2=release, x, y)
and is injected as genuine Qt events. Host side: `tools/rt_viewer.py`,
`tools/nac_multistream.py`, `tools/run_visible_emu.py`, `tools/qemu_rt3.py`.
Guest side: `emulator-rt/guest/rt-start.sh` (lanes), `hmi-start.sh` (service
stack), built into `emulator-rt/images/rt.cpio.gz` by `tools/prepare_rt.py`.

**Debug stand-in (allowed, documented):** in the `app` / `combined` lanes
`hmi-start.sh` sets `NAC_RT_AEC_DEBUG=1`, does **not** start the real
`ApplicationFwkCore`, and `libNacRegReply.so` instead **owns**
`com.ovip.afw.ApplicationExecutionControl`, answering
`onRegisterApplication(ssss)` with the stock reply `t((i)(i)ay)` (appId=1). This
was necessary because the stock AFW's AEC sqlite DB cannot initialise in
RAM-only mode (`pclInitLibrary` fails, `mPclInitialised=-36`). Set
`NAC_RT_AEC_DEBUG=0` to run the real AFW. All UI is still real.

## WHAT IS BROKEN — FIX THIS FIRST

Outcome of boot `r19` (`NAC_RT_MODE=combined`: HMI on stream 5555, MediaApp on
5556). Evidence: `evidence/r19/console-final.log`. Harness:
`/tmp/r19_combined_witness.py` (may be gone — rewrite from §H.7 patterns).

**BLOCKER 1 — the HMI process aborts in fontconfig.**
Markers before the crash show it worked up to the real status bars:
`NAC_RT_COMBINED_PORTS hmi=5555 app_base=5556`,
`NAC_RT_COMBINED_HMI_PID=2373`,
`NAC_RT_COMBINED_APP_PID_1=2380 app=/usr/bin/ovip/Media/MediaApp port=5556`,
`NAC_RT_STATUSBAR_REGISTER side=LW name=STATUSBAR_LEFT`,
`side=RW name=STATUSBAR_RIGHT`, `NAC_HMI_TRACE register name=HMI_2115`,
`ForgeOfMobScreen`, `StandByScreen`. Then:

```
libfontconfig.so.1(FcConfigBuildFonts)
  QFontconfigDatabase::defaultFont()
  QGuiApplication::font()
  QQmlPropertyPrivate::write -> QQmlComponent::create
Aborted
```

Crucially the **standalone** `--mode hmi` lane works with the *same* flags
(`NAC_RT_COMPOSE=1 NAC_RT_STATUSBAR_SHOW=1 NAC_RT_CAROUSEL_TEST=1
NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_SCREEN_DEBUG=1
NAC_RT_DBUS_TRACE=1`). So this is specific to **two Qt processes sharing one
Xvfb / fontconfig cache**. Prime suspects and things to try:
- per-process `XDG_CACHE_HOME` / fontconfig cache isolation;
- set `FONTCONFIG_FILE=/etc/fonts/fonts.conf` (and/or `FONTCONFIG_PATH`);
- `QT_QPA_FONTDIR`;
- **diff the combined-mode HMI env against `launch_hmi()` in
  `emulator-rt/guest/rt-start.sh` line by line** — make them identical except
  `NAC_RT_STREAM`/port and the trailing `&`;
- check whether `software_display` (Xvfb) is being started twice / raced.

**BLOCKER 2 — neither stream reaches the host.**
Guest `/proc/<app>/environ` has `NAC_RT_STREAM=10.0.2.2:5556`,
`NAC_RT_PORT=5555`, `QT_QPA_PLATFORM=minimalegl`. The app log shows
`NAC_RT_HOOK_eglCreateWindowSurface`, `NAC_RT_PBUFFER_CREATED=1920x720`,
`NAC_RT_GLDIAG swap#0/#1/#2`, `NAC_HMI_TRACE requestShow
name=MEDIA_0001SkinLogic.qml` — but **no `NAC_RT_STREAM_CONNECTED`**. Host
`lsof` shows the viewer LISTENing on `127.0.0.1:5555` and `:5556`. Guest
`busybox nc -w 2 10.0.2.2 5555` → RC=0 and `:5556` → RC=0 (so slirp
connectivity is fine). `run_native_viewer` (`tools/rt_viewer_mac.py`) does call
`server.poll()` every loop. `stream_connect()` is at
`emulator-rt/guest-src/nac_stream_bridge.c:266-293` and reads `NAC_RT_STREAM`
correctly; `send_frame_packet()` at `:361` calls it and **returns silently on
failure**. Investigate: `software_display` / `NAC_RT_SCREEN` /
`NAC_RT_SCREEN_DEBUG` gating, two bridge instances on one Xvfb, or whether the
HMI's earlier crash leaves shared state broken. In the single-stream r18 lane
the marker appears fine.

**Also fix (minor):** the AEC debug service logs *every* message, so a combined
boot's console floods with
`REGREPLY_MSG shared type=1 member=getRegisteredApplications …`. Suppress that
member (keep `REGREPLY SENT` / `REGREPLY_TICK`).

**Known witness bug:** r18/r19 harnesses used `nonblack(f) > 2000` sampling every
6th pixel; the real r18 frame had 10 395 non-black pixels → only ≈1 732 samples,
so the harness wrongly printed `pixels=False`. **Count the full frame or lower
the threshold.**

## WHAT IS LEFT AFTER THE BLOCKERS (ordered)

1. Fix BLOCKER 1 + 2 above; re-run the combined witness → capture
   `01-whd-carousel.png` (real sidebars + carousel),
   `02-tile-pressed.png`, `03-app-open.png` (real MediaApp in the centre,
   sidebars still real), `04-after-app-clicks.png`.
2. **Wire tile → app launch for all six tiles.** Map the SD-800×480 carousel
   tile centres to app bus names + domain show methods from
   `notes/RE-APPSHOW.md §1.3/§1.4`:
   Media (155,80), Nav (155,240), Settings (155,400), Phone (645,80),
   Apps (645,240), Drive (645,400);
   WHD: `x = 320 + sx*1280/800`, `y = sy*720/480`.
   Drive `sgnShowMainScreen(s,u)` and switch the viewer focus
   (`server.set_focus(...)`).
3. Multi-app boot (`NAC_RT_APPS` = several binaries on 5556/5557/5558) with
   focus switching.
4. **Status-bar clock/temperature text** — the master never publishes
   `/com/ovip/afw/HmiAfwk/*` on `org.ovip.uifwk`; see `notes/RE-HMIAFKW.md §6`,
   `notes/RE-STATUSLINE.md` (its new appendix cross-references the native
   `CStatusLineManager::isStatusLineAllowed()` @`0x378fdea0`).
5. Real winston/wayland compositor via the `decomp/viv-shim/` prototype
   (`notes/RE-VIV-SHIM.md`, verdict PARTIALLY achievable; 4–8 weeks; gated on
   whether QtQuick clients attach `wl_shm` vs Vivante `wl_viv` buffers).
6. Deliverables: `run-real.sh` (one command, real WHD OS + real MediaApp,
   clickable), `notes/EMULATION-GUIDE.md`, finished `HANDOFF.md`.
7. Re-run the earlier witnesses after changes (`NAC_RT_SKIP_BUILD=1
   ./run-carousel-test.sh`, `./run-whd-test.sh`, `./run-nav-test.sh`,
   `./run-payload-test.sh`, `tools/test_qemu_rt3_stock.py`) — their `/tmp` logs
   were wiped.

## DO NOT REDO

- Do **not** re-stage / rebuild / re-run anything for the
  `~/Downloads/NAC_Fullscreen_Lab_44.07.33.32/` bundle. Reviewed 2026-11-23: it
  is a portable subset of `repos/peugeot-nac-android-auto-fullscreen/`
  (already cloned) and **already fully integrated** into the guest-script lane
  (`tools/stage_aa_candidate.py` → `emulator-rt/guest/aa-candidate/r3/` →
  `aa-fullscreen-real.sh` → `run-payload-test.sh`,
  `PAYLOAD WITNESS PASS (real)`). Both patched libs are byte-identical to our
  firmware. It does **not** address BLOCKER 1 or 2. Verdict:
  `nac-exploit-lab (private)`.
- Do not rebuild the AFW registration from scratch — `t((i)(i)ay)`, appId≠0,
  `read_write` (not `read_write_dispatch`), and a long-lived helper are all
  already correct and verified.
- Do not attempt a third-party forged `method_return` on dbus 1.8.20: proven
  impossible (unicast method calls go only to the addressed recipient;
  `eavesdrop='true'` does not change that — `REGREPLY_TICK seen=1`).

## ENVIRONMENT GOTCHAS

- **Build:** `NAC_RT_MINIMAL=1 /usr/bin/python3 tools/prepare_rt.py` (~1–2 min).
  Harnesses use `--skip-build`. `pack_initrd()` reads **every** file under
  `emulator-rt/guest/`; a corrupt unreadable stray once broke it with
  `TimeoutError [Errno 60]` — delete such junk, don't code around it.
- **Boots:** 4–10+ min under TCG; witness deadlines 1400–1600 s.
- **Guest console commands:** write `extra.cmd` in the run dir;
  `tools/qemu_rt3.py::_watch_extra` polls every 1 s and sends each change via
  `chroot /mnt/root /bin/sh -c '…'`. Background long commands with `&`. Don't
  write several different `extra.cmd` values in one host tick (they coalesce).
- **Guest-internal logs are not host paths** (`/tmp/nac-combined-hmi.log`,
  `/tmp/nac-dlt-receive.log`, …) — dump them via `extra.cmd`.
- **DLT:** plain `dlt-receive -a localhost` fails; `start_dlt_capture()` in
  `rt-start.sh` brings `lo` up and decodes offline `/tmp/dltoffline/*.dlt` with
  `dlt-convert`. Use it to read app logs.
- **RE tooling:** REA MCP (Ghidra/Hopper) fails with `cleanup_incomplete` on
  these ARM targets. Use host Apple-LLVM `objdump -d`, `nm -D`, `objdump -p`,
  `strings -a`, and the Python ELF32 parsers in `decomp/appshow/elf.py`,
  `decomp/afw-callerref/elf32.py`, `decomp/viv-shim/viv_elf.py`. `.venv/bin/python`
  has capstone; system python3 does not.
- **Subagents:** only the `opencode-go/hy4` route is authorised in this session
  (`mistral` / `openai` providers are rejected). Give each subagent a **disjoint
  write scope** (its own new note file) and forbid it from running QEMU or
  `prepare_rt.py` — boots are sequential and owned by the lead.
- `/tmp` is wiped between long sessions; durable evidence belongs in `evidence/`
  and durable notes in `notes/`.

## EXACT FIRST COMMANDS

```sh
cd /Users/marko/Documents/peugeot

# 0. Confirm state (read-only)
pgrep -afl qemu-system-arm                 # expect none
ls -la emulator-rt/images/rt.cpio.gz        # 50,268,283 bytes, 22:32
cat notes/STATUS-2026-11-23.md              # the authoritative handover

# 1. Re-confirm the PROVEN real-app lane (no rebuild needed)
NAC_RT_AEC_DEBUG=1 /usr/bin/python3 -u tools/run_visible_emu.py \
    --mode app --skip-build --console-commands \
    --snapshot evidence/r18/live.ppm
# expect: REGREPLY_NAME_OWNED, REGREPLY SENT … sig=t appid=1,
#         sltApplicationIdAvailable, NAC_RT_GLDIAG swap#0..#2,
#         and a non-black MediaApp QML frame

# 2. Reproduce the combined-lane failure, then fix it
/usr/bin/python3 -u /tmp/r19_combined_witness.py    # -> evidence/r19/

# 3. Host-only checks (no QEMU)
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 tools/nac_multistream.py   # 49 assertions
/usr/bin/python3 -m py_compile tools/rt_viewer.py tools/run_visible_emu.py \
    tools/nac_multistream.py tools/qemu_rt3.py
sh -n emulator-rt/guest/hmi-start.sh emulator-rt/guest/rt-start.sh

# 4. Rebuild ONLY after editing emulator-rt/**
NAC_RT_MINIMAL=1 /usr/bin/python3 tools/prepare_rt.py
```

## HOW TO WORK / WHAT THE OWNER EXPECTS

- **Prove everything with evidence.** PNG/PPM frames + console markers +
  automated clicks. The owner is frustrated by unproven claims:
  *"you didnt prove anything"*, *"make this fully emulate and make it so i can
  click around the ui. dont stop until you can do it yourself."*
- **Do not stop at a partial result** and do not declare success without a
  non-black real-app frame and a reproducible click witness.
- **Orchestrate subagents** for parallelisable RE/analysis, with disjoint write
  scopes and no QEMU access. The owner: *"spawn sub agents when needed"*,
  *"i also advise you to sometimes check yourself on the progress in between the
  tasks"*.
- **Be honest** in every write-up: what is real, what is stubbed, what is
  unverified. Keep `vehicle_tested=false` / `installable=false`.
- **Update the docs as you go:** append findings to `notes/` (don't rewrite
  history), keep `notes/STATUS-2026-11-23.md` current, and record evidence
  under `evidence/rNN/`.

## FIRST THING TO REPORT BACK

After your orientation (no code changes), state:
1. what you confirmed is working (with the evidence file you checked),
2. your concrete hypothesis and plan for BLOCKER 1 and BLOCKER 2,
3. which files you intend to change,
4. what you will capture as proof.

Then start fixing.
