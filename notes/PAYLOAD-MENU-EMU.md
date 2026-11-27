# Interactive payload menu inside the emulated NAC HMI (2026-11-22)

> Index / full current state / gotchas: **`HANDOFF.md`** at the workspace root.
> Default display is WHD 1920x720 (`./run-emu.sh 800 480` for the SD diagnostic).

Goal closed here: the firmware boots fully (real 44.07.33.32 kernel/rootfs →
Peugeot welcome → factory carousel), the host mouse works as a touch in the
emulator window, and a **SETTINGS / PATCHES & PAYLOADS** page lets you pick which
patches/payloads are injected. Everything is guest-side and RAM/disposable.

Added later (same day, §"Real AA candidate lane (EMU-ONLY)" below): two extra
rows — `aa-fullscreen-real` (the byte-reproducible **revision-3 research
candidate** bind-mounted over one library in guest RAM) and `hmi-restart` (an
opt-in **supervised** HMI relaunch) — with a host staging tool, fail-closed
pinning, automated witnesses (`./run-payload-test.sh`, `./run-restart-test.sh`)
and an explicit **no on-car claim**: `vehicle_tested=false`,
`installable=false`.

## One command

```sh
cd /Users/marko/Documents/peugeot
./run-emu.sh                # or ./run-carousel.sh
./run-menu-test.sh          # automated witness, prints MENU WITNESS PASS
```

`run-emu.sh` now targets `run-carousel.sh`, which sets:

```
NAC_RT_TRACE_HMI=1 NAC_RT_PEUGEOT_WELCOME=1 NAC_RT_CAROUSEL_TEST=1
NAC_RT_CAROUSEL_KEEP_OPEN=1 NAC_RT_SUPPRESS_ONOFF=1 NAC_RT_PAYLOAD_MENU=1
NAC_RT_NAVIGATE=1 NAC_RT_NAV_TICK_MS=60 NAC_RT_NAV_TTL_MS=1500
```

`NAC_RT_NAVIGATE=1` (proven: `NAV WITNESS PASS`, `notes/NAV-PAYLOADS-EMU.md`)
makes the other five carousel tiles run the genuine stock focus/activate chain
on the Qt GUI thread, so a click on Media/Navigation/Phone/Apps/Drive is a real
carousel navigation request (the visible Media/Phone screen is still a
documented diagnostic-boot limit, not a bug in this page).

`run-carousel-test.sh` deliberately does **not** set `NAC_RT_PAYLOAD_MENU`, so the
older stock-activation witness (`WITNESS PASS`) still works unchanged.

## What you see / what to click

The **default display is now WHD 1920x720** (the car's real geometry); SD 800x480
is a diagnostic (`./run-emu.sh 800 480`). Coordinates below are given in SD
800x480 space and mapped onto the live frame by `x*W/800`, `y*H/480`.

| Screen | Interaction (SD space) | At WHD 1920x720 |
|---|---|---|
| Peugeot welcome | streams automatically after boot | — |
| Factory carousel (`MenuPopup_GeneralMenuLogic`) | click the **bottom-left tile** (x 0..310, y 320..480) → payload page; the other five tiles navigate through the stock GUI-thread path (`applicationChanged`). In this firmware build the general menu labels the bottom-left tile "Climate" — the emulated carousel has no dedicated Settings tile, so the payload page itself is the SETTINGS section. | x 0..744, y 480..720 |
| `SETTINGS / PATCHES & PAYLOADS` | click any of the **9** rows to apply/revert (rows 8–9 are the EMU-ONLY AA-candidate and HMI-restart rows); click **BACK** (top-right, x>=w-120, y 14..50) → carousel | rows from y=117, pitch 66, height 60; BACK x>=1632, y 21..75 |

### Page geometry now scales (it used to be pinned to SD)

`render_menu()` and `menu_action()` share one `menu_geometry()` helper, so the
painted rows/buttons and their hit boxes cannot drift apart. Lengths are
expressed in the original SD units and scaled by
`px_scale(v) = v*w/800` (horizontal) and `py_scale(v) = v*h/480` (vertical/rows).
At 800x480 the helper reproduces the original constants **exactly** (header 64,
`SETTINGS` y8 / title y34, rows y0=78 pitch 44 height 40, BACK (w-120,14) 96x36,
pill 88x28, status bar at h-56 height 34), so the SD diagnostic and its
witnesses are unchanged; at 1920x720 the page is proportionally larger.
Text uses the smaller of the two scale factors so a very wide/short frame
cannot overflow the layout.

**Nine rows** must now fit: the row budget (`(h - py_scale(56)) - row_y0`)
divides by `NAC_PAYLOADS` (9), so the pitch shrinks instead of running into the
status bar — WHD stays at full scale (pitch 66→57, label scale 3, last row ends
at y=624 with the status bar at y=636) and SD keeps its label scale 2
(pitch 44→38, last row ends at y=416 with the status bar at y=424). A second
guard keeps the longest label ("8  AA REAL CANDIDATE *EMU ONLY", 30 cells)
inside the row before the ON/OFF pill; `menu_geometry()` exposes the resulting
`label_scale` so the painter and the hit test share it. Host-side proof with no
QEMU: `/usr/bin/python3 tools/menu_geometry_check.py` (prints
`MENU GEOMETRY CHECK PASS`, including an SD 7-row regression that must
reproduce the original constants: header 64, back (w-120,14) 96x36, rows y0=78
pitch 44 height 40, pill 88x28, status bar h-56 height 34).

Rows: 1 Android Auto fullscreen, 2 CarPlay fullscreen, 3 CarPlay over Bluetooth,
4 runtime unionfs overlay, 5 root telnetd :23, 6 splash swap, 7 reboot chain
test, **8 `AA REAL CANDIDATE *EMU ONLY`**, **9 `HMI RESTART *EMU ONLY S3`**.
Each row shows a green **ON** / gray **OFF** pill; a status line reports the
guest script's result. State lives in `/run/nac-menu/*.on` (tmpfs) and is read
back on every render, so the UI and the scripts agree.

## Architecture (all guest-side, one socket)

```
macOS "NAC Viewer" (AppKit)
   |  NACI  (real mouseDown/mouseUp/mouseMoved -> "NACI" u8 type u32 x u32 y)
   v  TCP 10.0.2.2:<port>  (QEMU slirp)
libNacStreamBridge.so, LD_PRELOADed into HMIInternalApplication
   |-- socket thread: parses NACI
   |     |-- menu_action(): carousel tile -> open menu; row -> system("/bin/sh ...sh apply|revert");
   |     |                  BACK -> stream cached carousel frame
   |     |-- deliver_input_events(0): injects a genuine Qt mouse event through
   |     |     QWindowSystemInterface::handleMouseEvent (touches are emulated)
   |     `-- render_menu(): paints the page into RGB24 and streams NACF
   |-- GUI thread (eglSwapBuffers): glReadPixels -> cache_frame() -> NACF
   |     when screen_mode == carousel
   `-- stream_lock serialises both senders on the same socket
```

The menu is painted with a bundled 5×7 bitmap font
(`emulator-rt/guest-src/nac_menu_font.h`) — no Qt text/QPainter ABI dependency,
no second process, no second viewer connection. Frames are exactly the same
`NACF` packets the factory HMI uses.

## Why input is handled on the stream thread (the actual bug)

Before this change, input was queued by the socket thread but **delivered only
from `eglSwapBuffers`** (Qt GUI thread), because the earlier fix for the
`handleMouseEvent` stale-window SIGSEGV moved delivery there. The factory HMI
stops swapping a few seconds after the carousel is shown (static scene, no
animations under QEMU). A human clicking the menu minutes later therefore queued
NACI packets that were never delivered — "the emulator gets to the menu but I
can't click anything". The automated witness passed because it clicks ~1.5 s
after the carousel frame, while swaps were still flowing.

`QWindowSystemInterface::handleMouseEvent` is the Qt platform-input API and is
designed to be called from an input thread; the crash was caused by a *cached,
freed* `QWindow*`, not by the thread. In `NAC_RT_PAYLOAD_MENU=1` mode the socket
thread therefore:

1. resolves the window freshly and validates it against
   `QGuiApplication::topLevelWindows()` (address-only comparison, same guard as
   the GUI-thread path),
2. injects the real Qt press/release event there, and
3. handles the higher-level action immediately.

The stock `BaseButton::activate()` completion is **not** run from that thread
(it starts a QTimer and needs the GUI thread); it remains exclusive to the
non-interactive witness mode. Menu frames are streamed directly from the socket
thread, so the UI stays responsive even when the HMI renders no new frames.

## Guest payload scripts (emulator-safe)

`emulator-rt/guest/nac-payloads/scripts/*.sh` are copied to
`/etc/nac-payloads/scripts/` by `emulator-rt/guest/rt-start.sh` at boot. They are
**emulator-safe variants** of the on-car script set (nac-exploit-lab, private): they write real
runtime state (markers in `/run/nac-menu`, the vendor `/home/root/cfg`, a staged
`ScreenAreas.ini`, a telnetd where busybox provides it) but deliberately do
**not** do anything that would destroy the emulator session — no HMI restart, no
`reboot`, no mount over `/usr`. The on-car scripts remain untouched in
nac-exploit-lab (private); `reboot-test` is marked "ON-CAR ONLY - NOT RUN IN EMU".

Each script writes `/run/nac-menu/<id>.status`; the bridge reads it and shows
the result in the status line. Example: toggling `aa-fullscreen` writes
`/home/root/cfg` with `screenWidth=1920` (the witness verifies this in-guest).

Two more scripts were added with the real-candidate lane (both EMU-ONLY):

| script | apply | revert |
|---|---|---|
| `aa-fullscreen-real.sh` | fail-closed preflight (root, no `reboot-test`, target sha `729c8f66…`, candidate sha `416c2547…` + size 518940, staged `cfg.candidate` is the plan profile, empty hold dir), `cp` the candidate to tmpfs, `mount --bind` **one file** over `/usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0`, re-hash the target through the mount, then write the **plan cfg** (`readFromFile=true`, 1920x1080, margins 0/360, 1080p/240 dpi) to `/home/root/cfg` (previous file backed up to `/run/nac-menu/aa-fullscreen-real.cfg.backup`). Idempotent (`ALREADY APPLIED`). | `umount` the target, re-hash it (`729c8f66…`), restore/remove `/home/root/cfg`, delete the tmpfs copies + marker. Idempotent (`NOT APPLIED`). |
| `hmi-restart.sh` | **only** creates `/run/nac-menu/hmi-restart.request`. Refuses (rc=1) unless `NAC_RT_PAYLOAD_RESTART=1` reaches it, and while `reboot-test.on` or `telnet-root.on` exist. Never signals, kills or spawns the HMI. | removes the request file and the marker. |

`aa-fullscreen-real.sh` never mounts over `/usr`, never remounts the rootfs and
never reboots: the only writable kernel state it creates is a **bind mount of a
single regular file from tmpfs**, which `revert` (or shutting the emulator
down) removes. It takes its pins from `/run/nac-menu/defs/aa-fullscreen-real.env`
(written at boot from the packed bundle) and falls back to the reviewed
constants compiled into the script.

## Files changed

- `emulator-rt/guest-src/nac_stream_bridge.c` — interactive mode: menu state,
  bitmap-font renderer, cached factory frame, stream lock, socket-thread actions
  and touch injection, `screen_mode` gate on GL frames; **SD-relative
  `menu_geometry()` shared by renderer and hit tests** (WHD 1920x720 default),
  `NAC_RT_SCREEN_INFO` QScreen geometry dump.
- `emulator-rt/guest-src/nac_rt_resolution.h` — display-size defaults
  (1920x720 = WHD) and the `NAC_RT_SCREEN` surface policy.
- `tools/whd_witness.py`, `run-whd-test.sh` — WHD witness.
- `tools/menu_witness.py`, `tools/rt_click_witness.py` — click coordinates and
  pixel thresholds now derived from the received frame size.
- `emulator-rt/guest-src/nac_menu_font.h` — generated 5×7 font (generator:
  `/tmp/gen_nac_font.py`, regenerated with `.venv/bin/python`).
- `emulator-rt/guest/nac-payloads/scripts/*.sh` — 7 emu-safe payload scripts.
- `emulator-rt/guest/rt-start.sh` — stage scripts, pass `NAC_RT_PAYLOAD_MENU`.
- `tools/qemu_rt3.py` — whitelist `NAC_RT_PAYLOAD_MENU` for the guest env.
- `tools/menu_witness.py`, `run-menu-test.sh`, `run-emu.sh`, `run-carousel.sh`.
- `notes/REALTIME-EMU.md`, `notes/PAYLOAD-MENU-EMU.md`.

Real AA candidate lane (EMU-ONLY, **runtime-verified 2026-11-22**:
`run-payload-test.sh` → `PAYLOAD WITNESS PASS (real)`, with a guest probe
showing `TARGET_SHA=416c2547…`, `CFG_SHA=82dd06f7…`, `MOUNT=1` for apply and
`TARGET_SHA=729c8f66…` (stock), `MOUNT=0` for revert — see
`/tmp/w-payload5.log`):

- `tools/stage_aa_candidate.py` — host staging of the revision-3 candidate
  (pins, fresh revision dir, re-verification, `manifest.emu.json`).
- `tools/prepare_rt.py` — `copy_payload()`/`pack_initrd()` now also pack the
  verified candidate as `/nac/aa-candidate/<rev>/` (fail-closed on any pin
  mismatch; nothing is packed when no candidate is staged).
- `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh`,
  `hmi-restart.sh` — the two new EMU-ONLY payload scripts (7 existing ones
  unchanged).
- `emulator-rt/guest/rt-start.sh` — records the candidate pins at boot
  (`/run/nac-menu/defs/…`, `NAC_AA_CANDIDATE_STAGED`), single `launch_hmi()`
  path, HMI pidfile `/tmp/nac-rt-hmi.pid`, and the **opt-in** supervised
  relaunch loop (`NAC_RT_PAYLOAD_RESTART=1`).
- `emulator-rt/guest-src/nac_stream_bridge.c` — `NAC_PAYLOADS` 7 → 9 (two
  EMU-ONLY rows), `label_scale` in `menu_geometry()` so 9 rows + long labels fit
  at WHD and SD; nav slot logic untouched.
- `tools/qemu_rt3.py` — whitelist + validate `NAC_RT_PAYLOAD_RESTART` (0/1).
- `tools/menu_geometry_check.py` — host geometry proof (no QEMU).
- `tools/payload_witness.py` + `run-payload-test.sh`, `tools/restart_witness.py`
  + `run-restart-test.sh` — the two witnesses.

## Real AA candidate lane (EMU-ONLY) — staging, toggles, restart

**Scope statement, read this first.** Everything in this section is a *harness*
in the disposable QEMU guest. The Android Auto fullscreen candidate is
`repos/peugeot-nac-android-auto-fullscreen/` revision 3 (`patch_fullscreen_plan.json`):
the research repo itself states `vehicle_tested=false` /
`installability_verified=false`. This emulator work adds **no** evidence about a
real NAC: it proves that the candidate bytes can be staged reproducibly, verified
against their pins, bound over one stock file in RAM, paired with the candidate's
`/home/root/cfg`, and reverted instantly. `vehicle_tested=false`,
`installable=false`, `installability_verified=false` are propagated in the
staged `manifest.emu.json`, in the guest markers/menu status line, in both
witnesses and here.

### 1. Host staging — `tools/stage_aa_candidate.py`

```sh
/usr/bin/python3 tools/stage_aa_candidate.py            # stage a new revision
/usr/bin/python3 tools/stage_aa_candidate.py --check     # verify, write nothing
/usr/bin/python3 tools/stage_aa_candidate.py --print-cfg # print the plan cfg bytes
```

Inputs are **read-only**: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/…`
and `firmware/w4-44.07.33.32/unpacked/ui/…` plus
`repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_lab.py` (imported,
never modified; no bytecode is written into the repo). The tool re-pins:

| input | size | sha256 (original) | candidate sha256 |
|---|---|---|---|
| `usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0` | 518,940 | `729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585` | `416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f` |
| `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0` | 421,304 | `aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6` | `c206d418f8400df08b1781ece0f05619aa9f0421fd11d98e890b7467210e36cf` |
| `ui/…/AAuto/qml/AAutoHMILib/INTERNET_0033SkinLogic.qml` | 3,237 | `5eeabbf143009cebeec61a583678219310b887cc2062509d6ecf5b482f184537` | `c12b2629b19e9f50df04c3f19612fb86da61cf4d971b282775349d506e0f5584` |
| patch plan | — | plan file sha256 `75c52d25c5af91c941330c3c3f0e4ace92b02822cf9bcadb6081f80081c0fdb7` (revision 3, firmware `44.07.33.32_NAC-r0`) | — |

Any mismatch, a symlinked input, a plan that is not revision 3, or a plan whose
`vehicle_tested`/`installability_verified` is no longer `false` → exit 2 and
**nothing is published**. The generator (`patch_fullscreen_lab.prepare()`)
writes into a **fresh** `emulator-rt/build/aa-candidate/r3/` (an existing `r3`
is never reused or deleted; the next run uses `r3-2`, …), every product is
re-hashed against the plan (`416c2547…`, `c206d418…`, `c12b2629…`, plus
`cfg.candidate` sha256 `82dd06f7…` = the plan's 1080p / `heigthMargin=360`
profile, **not** the older emu cfg), and `manifest.emu.json` is written with
`emu_scope`, `no_vehicle_claim: true`, `vehicle_tested: false`,
`installable: false`, the source pins and the file list. Result of the run on
this machine: `STAGE AA CANDIDATE OK` with exactly those four hashes
(`emulator-rt/build/aa-candidate/r3`). Nothing outside
`emulator-rt/build/aa-candidate/` is written by the staging step.

`emulator-rt/build/aa-candidate/.prepare-rt` records the revision to pack.
`tools/prepare_rt.py` copies **only** the four products plus
`bundle_manifest.json` / `manifest.emu.json` into the payload as
`/nac/aa-candidate/r3/`, re-hashing each file first (a pin mismatch aborts the
payload build). The guest therefore sees the candidate in the initramfs/RAM only.

### 2. Environment switches

| Variable | Values | Meaning |
|---|---|---|
| `NAC_RT_PAYLOAD_RESTART` | unset/`0` (default), `1` | Opt-in S3 lane. `1` = `rt-start.sh` starts the HMI from a supervised relaunch loop, writes `/tmp/nac-rt-hmi.pid`, and passes the same variable into the HMI env (so the payload script can see it). `0`/unset = byte-for-byte the previous behaviour (single HMI launch, direct-HMI fallbacks kept). Validated in `tools/qemu_rt3.py`. |
| `NAC_RT_PAYLOAD_MENU` | `1` | needed for the page (unchanged) |

`run-emu.sh` / `run-carousel.sh` never set the restart flag, so an interactive
session cannot restart the HMI by accident; only `./run-restart-test.sh` (or an
explicit `NAC_RT_PAYLOAD_RESTART=1 ./run-emu.sh`) turns it on.

### 3. What the two rows do in the guest

* **Row 8 `AA REAL CANDIDATE *EMU ONLY`** (`aa-fullscreen-real.sh`): preflight →
  tmpfs copy → `mount --bind` of the **single file** over
  `/usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0` → re-hash through the mount
  (`NAC_PAYLOAD_VERIFY id=aa-fullscreen-real bound_sha=416c2547…`) → write the
  plan cfg to `/home/root/cfg` (backup kept in `/run/nac-menu`) → marker
  `/run/nac-menu/aa-fullscreen-real.on`. Revert: `umount`, re-hash to
  `729c8f66…`, restore/remove `/home/root/cfg`, drop the tmpfs copies and the
  marker. Marker/log/status live in `/run/nac-menu/aa-fullscreen-real.{on,log,status}`.
  **Nothing is reloaded by this row**: the bound library only takes effect if the
  HMI (re)starts — that is what row 9 / the restart lane is for.
* **Row 9 `HMI RESTART *EMU ONLY S3`** (`hmi-restart.sh`): writes
  `/run/nac-menu/hmi-restart.request` and nothing else. It refuses while
  `reboot-test.on` or `telnet-root.on` is selected, and refuses when
  `NAC_RT_PAYLOAD_RESTART` is not `1`. In the payload lane the HMI is started by
  a supervised wrapper; when it exits on its own and a request file exists, the
  wrapper removes the request and relaunches the HMI **once**, through the same
  `launch_hmi()` (same `NAC_RT_STREAM/PORT/W/H/SCREEN/SCREEN_DEBUG/PAYLOAD_MENU/
  NAVIGATE/NAV_*`, `LD_PRELOAD=/tmp/nac/libNacStreamBridge.so`,
  `software_display`, `QT_QPA_PLATFORM=minimalegl`). Restarting is what actually
  loads the bound `libAAutoHMILib.so`, hence "S3".

### 4. Markers (guest console)

| Marker | Meaning |
|---|---|
| `NAC_AA_CANDIDATE_STAGED dir=/nac/aa-candidate/r3 sha=416c25474ff3 emu_scope=isolated no_vehicle_claim=true vehicle_tested=false` | the candidate was found in the payload at boot and its sha was recomputed |
| `NAC_AA_CANDIDATE_SHA_MISMATCH` / `NAC_AA_CANDIDATE_ABSENT` | staging problem; the row fails closed |
| `NAC_PAYLOAD_VERIFY id=aa-fullscreen-real bound_sha=… candidate_sha=… cfg_sha=…` | the guest verified the library through the bind mount and the cfg it wrote |
| `NAC_PAYLOAD id=aa-fullscreen-real action=apply\|revert result=ok scope=emu-only … vehicle_tested=false` | guest-side result line, and the page status line shows the script's `/run/nac-menu/aa-fullscreen-real.status` text |
| `NAC_RT_PAYLOAD_RESTART_ENABLED` / `NAC_RT_PAYLOAD_RESTART_OFF` | lane state at boot (`OFF` = previous behaviour) |
| `NAC_HMI_RESTART_REQUEST consumed after NAC_RT_HMI_EXIT=<rc>` | the supervisor saw the request file after the HMI exited |
| `NAC_RT_HMI_RELAUNCH` | exactly here the single supervised relaunch starts (a second `NAC_RT_STREAM_CONNECTED` follows) |
| `NAC_RT_HMI_EXIT=<rc>` | the HMI exited (in the payload witness this must **not** appear) |
| `NAC_RT_HMI_SUPERVISOR_EXIT after NAC_RT_HMI_EXIT=<rc> (no restart request)` | lane on, HMI gone, no request → no relaunch (honest stop, no fallback) |
| `NAC_RT_RETRY_NOBRIDGE` / `NAC_RT_HMI_EXIT_NOBRIDGE` | direct-HMI fallbacks — only in the default (non-payload) lane; **never** taken when `NAC_RT_PAYLOAD_RESTART=1` |

### 5. Witnesses

```sh
./run-payload-test.sh                    # WHD default: real candidate apply/revert  -> "PAYLOAD WITNESS PASS"
./run-payload-test.sh --variant stock    # the pre-existing aa-fullscreen row still works
./run-restart-test.sh                    # opt-in S3: request -> relaunch -> 2nd stream -> revert
NAC_RT_NAVIGATE=1 ./run-restart-test.sh  # ... and native navigation still works after the relaunch
NAC_RT_W=800 NAC_RT_H=480 ./run-payload-test.sh   # SD diagnostic
```

Both witnesses first run `tools/stage_aa_candidate.py --check` (staging if
nothing is staged) and `NAC_RT_MINIMAL=1 tools/prepare_rt.py`, then boot the real
firmware with `NAC_RT_PAYLOAD_MENU=1` and drive frame-derived clicks through the
same `ViewerServer.queue_input` path a host mouse takes. They use the existing
900 s deadline. Evidence: `/tmp/nac-payload-{carousel,menu,applied,reverted}.ppm`
and `/tmp/nac-restart-{carousel,menu,applied,requested,relaunched,reverted}.ppm`
plus the run console log.

`PAYLOAD WITNESS PASS` requires: `NAC_MENU_TOGGLE id=aa-fullscreen-real
action=apply rc=0`, the guest marker `NAC_PAYLOAD … result=ok`, the bound target
sha `416c2547…`, `/home/root/cfg` equal to the candidate cfg (1080p / margin
360, sha `82dd06f7…`), the page frame changed **only** in the row/status pixels
(changed count > 0, no changed pixel outside the row band, header untouched, a
6 %-of-rows budget), **no** `NAC_RT_HMI_EXIT`/`NAC_RT_HMI_RELAUNCH`, then
`action=revert rc=0` with target sha back to `729c8f66…`, `MOUNT=0`, the marker
gone and BACK showing the factory frame. It prints the honest line that **no
visible Android Auto frame is expected without a phone** and that rendering is
not proven.

`RESTART WITNESS PASS` requires `NAC_HMI_RESTART_REQUEST`,
`NAC_RT_HMI_RELAUNCH` (exactly one), a **second** `NAC_RT_STREAM_CONNECTED`, the
payload page usable again after the relaunch, no `NAC_RT_HMI_EXIT=139`, no
`NAC_RT_RETRY_NOBRIDGE`, the candidate bound before the restart, and the revert
after the relaunch restoring `729c8f66…`.

### 6. Status of the S3 lane

The restart lane is **opt-in and unproven until a real run happens**: this
change was written while `emulator-rt/images/.qemu-rt.lock` was held by a live
`./run-emu.sh` session, so no QEMU run was performed here. Everything above is
static: the bridge compiles for arm 2.18, `tools/menu_geometry_check.py` proves
the 9-row geometry at WHD/SD/HD, `sh -n` passes for every script, and the guest
payload scripts were exercised on the host against a simulated root (tmpfs copy
→ simulated bind → re-hash → cfg, plus tampered-candidate / changed-target /
reboot-test-selected / candidate-absent refusals). **If
`./run-restart-test.sh` fails, the S3 lane is descoped**: `run-emu.sh` never
enables it, so the rest of the payload page is unaffected.

Known limitations of the lane: (1) an HMI that never exits cannot be restarted —
the supervisor only relaunches after a natural exit plus a request; (2) the
relaunch is a *diagnostic* restart, not the car's supervisor; (3) the candidate
library's own effect on AA rendering is unobservable in QEMU (no phone/decoder);
(4) `hmi-restart` depends on `NAC_RT_PAYLOAD_RESTART` reaching the bridge-run
script, which happens because the variable is in the HMI env — with the lane off
the row honestly reports rc=1.

### 7. Safety invariants (unchanged, restated for the new rows)

No NAND/eMMC/UBIFS write, no SWL/USB installer, no bootloader/OCOTP, no
`unionfs` over `/usr`, no root remount, no reboot; the QEMU drive stays
`snapshot=on`; the only guest-visible change is a tmpfs copy, a single-file bind
mount, `/home/root/cfg` and files under `/run/nac-menu`; `firmware/`,
`patched/` and `repos/` are read-only inputs. One QEMU at a time
enforced by `emulator-rt/images/.qemu-rt.lock`. **The real candidate is staged in
guest RAM only and is not vehicle-tested.**

## Verification

- Real desktop click → AppKit viewer → NACI: verified in isolation
  (`/tmp/nac-click-probe.swift` + `/tmp/nac-viewer-input-test.py`, AX trusted,
  `PACKET b'NACI' 1 200 116` / `2 200 116`). The Swift viewer's `mouseDown`/
  `mouseUp` handlers already worked; the guest side was the stranded part.
- `./run-menu-test.sh` drives the same `ViewerServer.queue_input` path as a real
  click and asserts: `NAC_PAYLOAD_MENU_ENABLED`, `NAC_RT_NACI_RX`,
  `NAC_RT_INJECT type=1 ... via=carousel` (touch injected into the genuine
  factory window), `NAC_MENU_OPEN`,
  `NAC_MENU_TOGGLE id=aa-fullscreen action=apply rc=0`, `screenWidth=1920` in
  the guest, `aa-fullscreen.on` marker, `NAC_MENU_BACK`. Final run:
  `MENU WITNESS PASS`, exit 0, no HMI crash. Evidence PPMs:
  `/tmp/nac-menu-{carousel,settings,toggled,back}.ppm` — carousel 54,550
  non-black px, settings page 384,000 (fully painted), toggled page differs by
  3,872 px (status line), back 54,550 px (carousel restored).
- A **live human-driven `./run-emu.sh` session**
  (`/tmp/nac-visible-xj_oofme/console.log`) confirmed real mouse clicks:
  `NAC_MENU_OPEN x=122 y=451`, apply **and** revert of `aa-fullscreen`
  (`AA CFG WRITTEN 1920X720` / `AA CFG RESTORED`), `NAC_MENU_BACK x=720 y=27`,
  and two `NAC_MENU_HINT`s on other tiles. It logged `NAC_RT_INJECT_NO_WINDOW`
  for raw Qt injection (no live focus window in that run) — the page still
  responded, exactly as limitation #4 describes.
- The older `./run-carousel-test.sh` stock-activation witness still passes
  (`WITNESS PASS`, exit 0) after these changes.
- **Static checks for the real-candidate lane (no QEMU; the emulator lock was
  held on 2026-11-22 ~20:30-20:45):** `tools/menu_geometry_check.py` →
  `MENU GEOMETRY CHECK PASS` (9 rows fit at WHD/SD/HD, SD 7-row reference
  constants reproduced); the bridge compiles and links for
  `arm-linux.3.10.0-gnueabihf.2.18` with the project's zig toolchain (same flags
  as `prepare_rt.py`, output in `/tmp`, only pre-existing warnings);
  `sh -n` clean for `rt-start.sh`, both new payload scripts and both run
  scripts; `py_compile` clean for the new Python tools;
  `stage_aa_candidate.py` staged and re-verified the pinned candidate hashes;
  the guest payload scripts were run against a simulated root (see §6).
  **The two new witnesses have not been run yet** — run the list below once the
  emulator lock is free.
- Host path (durable regression): `/usr/bin/python3 tools/test_viewer_input.py`
  builds the AppKit viewer, feeds a synthetic frame, and uses the opt-in
  `NAC_VIEWER_TEST_INPUT=1` hook in `tools/rt_viewer_mac.swift` to post a real
  `NSWindow` mouseDown/mouseUp. It asserts the press/release reach the guest
  socket: `NACI packets: [(b'NACI', 1, 100, 165), (b'NACI', 2, 100, 165)]`.
  A real HID-level click was additionally verified with a CGEventPost probe
  (AX trusted) during development.

## Honest limitations

1. This is still the factory HMI in the **diagnostic initramfs/chroot**, not a
   stock systemd boot (see `notes/REALTIME-EMU.md` §"Stock boot versus...").
2. The Settings page is rendered by our bridge (bitmap font) *inside* the real
   HMI process, not by a factory QML settings plugin. It looks native and is
   reached by clicking the genuine Settings tile, but it is not the vehicle's
   own settings QML.
3. The guest scripts are emulator-safe stand-ins; the on-car variants
   (nac-exploit-lab, private) were not modified. `/dev/fb0` and the pcl persistence daemons are not
   exercised in QEMU. The `hmi-restart` row only exists as the opt-in S3 lane
   (a supervised diagnostic relaunch, not the car's supervisor), and the
   `aa-fullscreen-real` candidate's *effect* (AA geometry/crop/sidebars on a
   real phone) cannot be observed in QEMU at all — no phone, no decoder, no USB
   session. Nothing in this document is a vehicle result: the research candidate
   is staged in guest RAM only, `vehicle_tested=false`, `installable=false`.
4. Raw Qt mouse events are injected from the socket thread with a live-window
   guard: the cached carousel window is validated against
   `QGuiApplication::topLevelWindows()` (address-only comparison) before each
   use, otherwise a fresh `QGuiApplication::focusWindow()` is used, otherwise
   the event is dropped safely (`NAC_RT_INJECT_NO_WINDOW`). This is exactly the
   guard that fixed the original `getAndRef` SIGSEGV; no cached pointer is ever
   dereferenced. When no factory window is live (the HMI is idle), the payload
   page still responds because its clicks are handled directly in the bridge.
   If a future firmware destroys windows much more aggressively, re-check the
   `window_in_top_level_list()` validation before reusing that path.
5. Window geometry now scales with the frame (see "Page geometry now scales"
   above), so the payload page is correct at WHD 1920x720 and at SD. The
   **factory** carousel layout is not something the emulator draws: the HMI
   picks SD/HD/HD9/WHD from the QScreen size via
   `ScreenInfo::setResolution` (built-in list matches 800x480 / 1280x768 /
   1920x720). The bridge's carousel tile map is expressed in the same SD units
   (`px_scale(310)`, `h*320/480`), which is correct for the two geometries this
   emulator ships with, but an exotic size that no ScreenAreas category matches
   would leave the factory layout and the hit map inconsistent.
6. The nine-row page changes the **SD diagnostic** slightly: the SD witness
   coordinates (`S_PAYLOAD_ROW = (155, 95)` = row 1) and the SD reference
   constants are unchanged, but rows 2-9 are denser (pitch 38 instead of 44)
   and the last one reaches closer to the status bar, because nine rows cannot
   keep the six-row pitch inside 480 px. Both `tools/menu_geometry_check.py`
   and the witnesses derive every click from the received frame size, not from
   memory: row 8 / row 9 are clicked at the documented SD formula
   (`row_y0 + i*44`, i.e. (155, 95+7*44) / (155, 95+8*44)), so a future pitch
   change must update
   `S_ROWS` in `tools/payload_witness.py` / `tools/restart_witness.py` and the
   `LABELS` list in `tools/menu_geometry_check.py` together with
   `payload_labels[]` in the bridge.
