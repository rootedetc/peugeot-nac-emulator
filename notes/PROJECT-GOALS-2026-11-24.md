> **Source-of-record.** Consolidated and kept current in `GOALS.md`; live status in `notes/STATUS-2026-11-27.md`. The wording here is authoritative for the owner goals / Definition of Done.

# PROJECT GOALS + CURRENT STATE — 2026-11-24

This is the **latest, self-contained status + goals document** for the Peugeot
NAC Wave 4 emulator/payload project. It supersedes the "open blockers" sections
of `notes/STATUS-2026-11-23.md` for the emulator lane, and it answers "what is
missing, what is left, what are the goals".

> **Honesty:** `vehicle_tested=false`, `installable=false`,
> `installability_verified=false`. Everything below runs in a disposable QEMU
> guest or is static analysis of the shipped firmware. Nothing has been flashed
> to a car or proven on a car unless explicitly labelled.
>
> **Runtime update 2026-11-24:** a local macOS arm64 checkout with the full
> firmware tree booted the real lane. Media is proven again on a fresh boot,
> the stock FOM popup was injected visually, and the six-tile launcher now uses
> the verified D-Bus paths. Settings exits before its first swap; drive/phone
> await a clean rerun, and nav/Internet need the master `requestShow` path.
> Exact evidence and blockers: `notes/RUNTIME-2026-11-24.md`.

---

## 0. The owner's goals (verbatim)

1. **Proper end-to-end emulation of the complete infotainment OS** at a
   reasonable performance/speed, with working touch emulation (mouse clicking
   on the end-user side).
2. **Be able to test exploits + payloads inside the emulation** — see what
   works, what does not, implement custom stuff, and inject custom stuff into
   the native UI.
3. **Create an entry point for the infotainment hardware** — the easiest and
   cheapest way to inject payloads.
4. **Confirm full widescreen CarPlay works.**
5. **Confirm wireless CarPlay works.**
6. **Find other hidden / debug / developer stuff** in the infotainment that may
   be used on the real hardware.

Inspiration: the BMW iDrive 7/8 community work
(`cauliflowermossgrape/idrive7-8-ssh-root` — an end-user-simplified root
exploit, and `robertnisipeanu/mgu-store` — a homebrew store for the iDrive).
The Peugeot equivalent should become an **end-user-friendly root + payload
manager + homebrew surface**, not just a research lab.

---

## 1. TL;DR — status per goal

| # | Goal | Status | What exists / what is missing |
|---|---|---|---|
| 1 | End-to-end OS emulation + touch | **🟡 HMI + Media proven on a fresh boot** | Real firmware HMI (WHD carousel + real `LWHDScreenUILogicZ5`/`RWHDScreenUILogicZ5` sidebars), real `MediaApp` on demand, mouse clicks injected as genuine Qt mouse/NACI events, sidebar HOME. New six-tile witness; Media and Phone render real app screens on demand. Missing: settings/drive (never own their bus / swap), nav/Internet master show, status-line data text, audio/CAN/climate, winston/Wayland, speed. See §2 and `RUNTIME-2026-11-24.md`. |
| 2 | Exploits + payloads in emulation, native-UI injection | **🟢 FOM popup executed in the guest** | 9-row payload menu (bridge tooling) with real AA-fullscreen candidate + revert (`PAYLOAD WITNESS PASS (real)`); the stock `sltRequestShowFOMPopup` was executed in the real HMI and captured visibly (`evidence/r27`, `r28`); the USB-serial overflow itself is still **not emulated**. See §3 and `RUNTIME-2026-11-24.md`. |
| 3 | Hardware entry point, cheapest | **❌ Plan ready, not executed** | Raspberry Pi Zero 2 W (~€25–35) + existing `nac_pwn.py` (26 endpoint descriptors) → root telnet shell on the car's Wi-Fi → payloads. Alternatives (RP2040/ESP32) are cheap but unproven. Must be bench-tested first; no NAND writes. See §4. |
| 4 | Widescreen CarPlay | **❌ Not proven** | Wired CarPlay stack is in the firmware; the *AA* fullscreen patch is proven (different stack). CarPlay fullscreen needs its own visible-area/QML work + a phone session/car test. See §5. |
| 5 | Wireless CarPlay | **❌ Not proven** | Firmware contains BT/WLAN CarPlay (`conn_WLAN`), HomeKit pairing, WiFi AP; gate is telecoding zone 2108 (`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`); trust store `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST`. Needs a real iPhone + car test. See §6. |
| 6 | Hidden/debug/developer stuff | **🟡 Inventory started** | FOM popup, diagnosis screens, `URL_PSA` browser channel, OBD telecoding (key `D91C`), unionfs overlay, SEM/NSM/DLT D-Bus surfaces, `/home/root/cfg`, status-line groups. Need a systematic screen/service/key audit on root. See §7. |

---

## 2. Goal 1 — emulator: what is real, what works, what is missing

### 2.1 The one command

```sh
cd /Users/marko/Documents/peugeot
./run-real.sh                 # real WHD carousel + sidebars; real apps on demand
./run-real.sh --build         # after editing emulator-rt/**
./run-real.sh --app           # simpler single-MediaApp lane
```

The tile lane starts **only the real HMI**. A click on a carousel tile makes the
host write `nac-tile-apps.sh start <tile>` into the guest `extra.cmd`; the
script starts the shipped app binary with the proven app-lane environment and
drives the stock show path (`sgnShowMainScreen`/domain method). A sidebar click
returns HOME. The composited WHD frame is: real HMI sidebars `[0,320)`/
`[1600,1920)` + focused app's real 1280×720 content placed at `[320,1600)`.

### 2.2 Proven with evidence

| Capability | Evidence |
|---|---|
| Real firmware boots; real WHD 1920×720 HMI and stock sidebars | `evidence/r22/03-app-open.png` (335,891 non-black pixels in the two 320-px strips) |
| Real MediaApp QML in the centre | `evidence/r24/02-media-open.png` (10,712 px in the app stream), `evidence/r18/app-live.png` |
| Mouse click = touch through the stock Qt path | `NAC_RT_INJECT` 0/1/2, `NAC_HMI_TRACE activate`/`applicationChanged`, r22/r24 witnesses |
| Tile click → shipped app started on demand | `NAC_TILE_APP_LAUNCH`, `NAC_TILE_APP_BROKER`, `NAC_TILE_APP_DOMAIN`, `NAC_TILE_APP_SHOW_SENT`, `NAC_RT_STREAM_CONNECTED=10.0.2.2:5556`; `T21 DONE pass=True` |
| Sidebar HOME | `NAC_TILE_HOME via=sidebar`, focus back to `hmi` |
| Real status-bar QML windows | `NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_7`, RW class `…16` |
| Real visual assets (Pixel_hd/Pixel) | `NAC_RT_WHD_ASSETS_STAGED=12`, `NAC_RT_PIXEL_AMBIANCE_STAGED=18` |
| Real system bus/services | `ps`/`ListNames`: master, NSM, UIFwk, CarInfo, HMISystemApplication, SettingsApp, … |
| Payload menu + real AA candidate + revert | `run-payload-test.sh` → `PAYLOAD WITNESS PASS (real)` (see `notes/TASK3-PAYLOAD-LANE-MEMO.md`) |

### 2.3 Architecture in one paragraph

Shipped ARM binaries run under `qemu-system-arm -M sabrelite` (TCG). The
Vivante GPU/winston Wayland compositor cannot run (no `/dev/galcore`), so the
stock Qt processes use `minimalegl` + Mesa softpipe; `libNacStreamBridge.so`
(`LD_PRELOAD`) streams real EGL/GL frames as `NACF` TCP packets and receives
13-byte `NACI` mouse/touch records. The macOS viewer composites the real HMI
sidebars with the focused app's real content, and the host tile router supplies
the missing master's show-routing. **No UI is drawn by the emulator** except the
opt-in payload menu (`NAC_RT_PAYLOAD_MENU=1`), which is diagnostic tooling.

### 2.4 What is missing / next for Goal 1

1. **All six tile apps proven.** Media is proven end-to-end (r24, r25).
   `SIX-TILE-SHOW-PATHS.md` verifies the real D-Bus paths; the launcher now
   uses Drive `/ODriveHMIService`, Phone `com.ovip.hmi.PhoneService`
   `/OPhoneHMIService`, and the real Internet/nav bus names. Runtime 2026-11-24
   found Settings exits after its EGL surface but before its first swap; nav
   and Internet have **no domain show method** (master `requestShow`/shm-id
   needed). Capture one `NAC_TILE_APP_*` + PNG per tile; do not infer a show
   from a launch command.
2. **Status-line clock/temperature text.** The frame art and group QML are
   real; the data path needs the real status-line group visibility + CarInfo/
   Settings signals. See `notes/RE-STATUSLINE.md`, `notes/RE-HMIAFKW.md`.
3. **Audio/CAN/climate/vehicle data.** Legitimately absent in the emulator
   (no car bus/antenna); mock/debug data is allowed, but the UI must stay real.
   Define per-screen acceptance criteria.
4. **Winston/Wayland compositor.** Not running; host compositor substitutes.
   `notes/RE-VIV-SHIM.md` says PARTIALLY achievable, 4–8 weeks. This is the
   long-term "proper" graphics path.
5. **Performance/speed.** Boots are 4–10+ min under TCG; the SD init alone is
   ~6 min; witness deadlines are 1400–1600 s. The GUI is usable after boot, but
   the 4.1 MB RGB24 frame per swap + pure-Python compositing can stall the
   stream (`NAC_RT_STREAM_LOST` reconnects). Next: dirty-rect/partial frame
   protocol in the bridge, host compositing with `numpy`/C/Pillow, optional
   downscaled diagnostic mode, and a headless runner (see §8). QEMU HVF is not
   available for this 32-bit ARM guest on Apple Silicon; TCG is the lane.
6. **Full-screen/window management.** The host viewer places the app content;
   the real winston would place it in the car. Documented as a host substitution.

---

## 3. Goal 2 — exploits + payloads in the emulator / native UI

### 3.1 What exists

- **Payload menu** (`NAC_RT_PAYLOAD_MENU=1`): nine rows — AA fullscreen,
  CarPlay fullscreen, CarPlay over BT, unionfs overlay, telnet root, splash
  swap, reboot chain test, **AA real candidate (EMU-ONLY)**, HMI restart
  (EMU-ONLY). Toggles apply and revert in RAM; the AA real candidate is
  hash-pinned and byte-identical to the reviewed Steprant r3 bundle.
- **Real android-auto fullscreen candidate**:
  `tools/stage_aa_candidate.py` → `emulator-rt/build/aa-candidate/r3` →
  `/nac/aa-candidate/r3` → `aa-fullscreen-real.sh` → `run-payload-test.sh`
  (`PAYLOAD WITNESS PASS (real)`).
- **Native UI injection path (static, not yet run):** the HMI internal app
  exposes `com.ovip.uifwk.internalApplicationService.sltRequestShowFOMPopup(
  title, message, imagePath, identifier)` at
  `/com/ovip/uifwk/internalApplicationService`; it renders the stock
  `FORGE_0007SkinLogic.qml` `PopupScreen`. This is the recommended "hello world"
  that appears in the *native* UI without a QML/binary patch.
- **Other native paths:** system popup service (fixed text, IDs 1–11),
  diagnosis screens (`ONOFF_0010/12/13/14/15/16`, `DIAGNOSIS_0001`,
  `DiagWhiteScreen`, `DiagBlackScreen`, `TestSWScreen`, `DIAGNOSIS_0009`),
  `URL_PSA` browser channel (zone 0110), QML overlay via unionfs.
- **Exploit lane:** the USB-serial overflow (`repos/psa-nac-usbserial-overflow`)
  is lab-verified but not car-confirmed; the QEMU guest is the *car*, so the
  host-side gadget/26-descriptor part is not emulated. Payload commands can be
  tested directly from the guest console/`extra.cmd`.

### 3.2 What is missing / next

1. **FOM popup (done 2026-11-24)**: `tools/fom_popup_witness.py` sends the
   stock NoReply method from the guest, captures `requestShow
   FORGE_0007SkinLogic.qml` + `popup_capture_window`, and the composite frame
   shows the popup over the real carousel (`evidence/r27`, clean rerun `r28`).
   The bridge now assigns the FOM window compositor role 5 so the host stream
   shows it. This proves native-UI injection end-to-end before the car.
2. **Custom QML / native payload manager**: bind-mount a custom QML screen over
   the FOM popup, drive a local HTTP agent (the existing browser/agent manager
   in `payload-menu/` is the robust path). Phase 2 in
   `notes/EXPLOIT-AND-PAYLOADS.md §4.5–§6`.
3. **Homebrew store UX**: a native list of installable payloads (AA fullscreen,
   CarPlay patches, themes, SSH/telnet, diagnostics) with apply/revert and
   hash verification. The BMW `mgu-store` is the UX reference.
4. **Emulator payload test matrix**: which payloads are meaningful without the
   car (QML/themes/AA layout/unionfs), which are inert (radio/CAN), and how to
   inject mock data safely. Record per-payload evidence.
5. **USB exploit in QEMU (optional)**: QEMU would need a custom USB device
   model serving the 26-descriptor blob; currently out of scope. Test the
   post-exploit commands (telnet, `dbus-send`, script) in the guest instead.

---

## 4. Goal 3 — hardware entry point (cheapest/easiest)

### 4.1 Recommendation

**Raspberry Pi Zero 2 W** (~€25–35 with SD, PSU, OTG cable) running Linux +
`raw-gadget` on dwc2, with the existing `nac_pwn.py` from
`repos/psa-nac-usbserial-overflow/exploit/`. It serves a config descriptor with
**exactly 26 bulk-IN endpoint descriptors**; index 17 overwrites saved `r4`,
index 25 overwrites saved `LR`; the kernel then calls
`call_usermodehelper("/bin/sh", ["sh","-c",CMD])`. No NAND write is required.

- **USB port:** use the port that currently does **wired CarPlay** (known-good
  data port). Firmware updates also use the first port; the exploit does not
  care which data port enumerates.
- **First shot on a bench unit**, never while driving: the `car-reboot` preset
  first, then `car-telnet` (`busybox nc -ll -p 23 -e /bin/sh`, 31 bytes), then
  the FOM popup / agent from the root shell.
- **Alternatives:** RP2040/ESP32 (~€4–10) can serve the descriptor blob in
  principle but TinyUSB's `process_set_config()` expects interface-first
  ordering; it is a firmware project, unproven. Android cannot (no raw-gadget
  in GKI; configfs/FFS cannot express 26 duplicate-address endpoints).
  Facedancer/GreatFET/Cynthion work but cost €100–210.
- **Power:** Pi Zero 2 W draws ~120–200 mA idle (peaks higher); the car USB
  port should cope, but use a quality cable and verify; Pi 4/5 need external
  power, not the car port.

### 4.2 Payload delivery after root

`CMD` budget is ~145 bytes. Flow: short `CMD` → root telnet shell on the car's
Wi-Fi → `wget` the agent/scripts from a laptop → `run-menu.sh` → the agent sets
`URL_PSA`/opens Connected Apps → user toggles payloads. The native FOM popup
gives a stock alert with arbitrary title/message/image. Persistent stores
(`/home/root/cfg`, telecoding keys) must be backed up; everything else is
RAM/overlay and reverts on reboot.

### 4.3 What is missing

- No on-car run yet. Bench unit + 12 V supply + the exact exploit test plan
  (`notes/EXPLOIT-AND-PAYLOADS.md §5`).
- End-user packaging: a one-command Pi image/script, LED/status feedback, safe
  presets, a "restore stock" path, and a README (BMW-style simplicity).
- Legal/safety review: owning the car is fine; do not distribute firmware;
  never flash a modified SWL (signature enforced, brick risk).

---

## 5. Goal 4 — full widescreen CarPlay

### 5.1 What is proven

- Wired CarPlay is part of the firmware (`libCarPlayAL`, `libCarPlayAppFwkService`,
  `libNmeCarPlay`, `CarPlayApplication`, `libCarPlayHMILib`).
- **Android Auto** fullscreen (1920×720 / 1080p / 360-margin) is proven with the
  Steprant r3 candidate; `patched/` contains the hash-verified AA libs. Do not
  conflate AA with CarPlay.
- CarPlay uses a USB NCM gadget (`carplay_ncm.sh`, MAC 22:22:22:33:d1:70, IP
  192.168.10.10) and the CarPlay HMILib QML; the visible-area/geometry logic is
  in `libCarPlayAL`/`libCarPlayAppFwkService`/`libCarPlayHMILib`.

### 5.2 What is missing / next

1. RE the CarPlay visible-area/zone functions (same pattern as the AA patches:
   `getVisibleArea`, `ScreenManager`, geometry guards) and find the 1280-width
   clamp / letterbox path.
2. Build a minimal patch (or QML/`ScreenAreas.ini` change) and test the geometry
   in QEMU with the CarPlay HMILib (no phone needed for layout; a real session
   is needed for pixels).
3. On-car test with an iPhone: enable the CarPlay feature gate (zone 2108),
   plug in wired, capture the geometry/UI; iterate the patch via unionfs
   overlay (no NAND write).
4. Acceptance: CarPlay fills the 1920×720 WHD content area with no letterbox,
   touch maps correctly, and reverts to stock by disabling the overlay.

---

## 6. Goal 5 — wireless CarPlay

### 6.1 What the firmware contains

- `libCarPlayAL.so`: `CCarPlayConnectionManager` handles
  `CE_DEV_ConnectionType` USB vs **WLAN**; `CCarPlayBluetoothManager`;
  `isSamePhoneConnectedOverBT` / `getLastDeviceBTAddress`.
- `libNmeCarPlay.so`: HomeKit pair-setup/pair-verify (wireless pairing crypto).
- WiFi AP config exists (`ERG_OVIP_WIFI_AP_NAME`); the NAC runs its own hotspot.
- Feature gate: telecoding zone **2108 / `DZR`** =
  `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` ("CarPlay feature activation"); zone 2133
  = CarPlay private mode. Trust store:
  `ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST` (written from `ERG_OIP_HWI_BT_MACADDR`).
- Wired uses the USB NCM gadget (above).

### 6.2 What is missing / next

1. On-car test: ensure zone 2108 is ON, pair the iPhone over BT, verify the NAC
   offers WLAN/wireless CarPlay; capture `CCarPlayConnectionManager` state,
   `conn_WLAN`, and the trust store via the root shell/D-Bus/logs.
2. If the phone still chooses USB/does not offer wireless, inspect the DIPO
   configuration path (`CCarPlayServiceConfiguration` / `CE_CONF_Properties`)
   and feed a WLAN connection type; check license/registry gates in
   `hmi-telecoding.ini`/EmbRegistry at runtime.
3. Emulator cannot prove this without a phone/BT/WiFi stack; it can only show
   the service/QML state. Document that honestly.
4. Acceptance: iPhone connects wirelessly (BT pairing + WLAN transport), the
   CarPlay screen renders/touch works, and the feature is reversible.

---

## 7. Goal 6 — hidden / debug / developer surfaces

### 7.1 Found so far

| Surface | What it gives | Where |
|---|---|---|
| `sltRequestShowFOMPopup` | stock popup with arbitrary title/message/image | `com.ovip.uifwk.internalApplicationService`; `notes/EXPLOIT-AND-PAYLOADS.md §4.1` |
| Diagnosis screens / system popups | stock "Diagnosis mode" alerts, test screens | IDs `ONOFF_0010/12/13/14/15/16`, `DIAGNOSIS_0001`, `DiagWhiteScreen`, `DiagBlackScreen`, `TestSWScreen`, `DIAGNOSIS_0009`; `notes/EXPLOIT-AND-PAYLOADS.md §4.3` |
| `URL_PSA` browser channel | WebKit page/JS in the NAC, WebPortal API | telecoding zone 0110; `REPORT.md §5` |
| OBD telecoding | config/calibration changes (CarPlay gate, display zones, URL_PSA) | key `D91C`, `arduino-psa-diag`/`PyPSADiag`; `notes/PHASE2.md` |
| Unionfs overlay | reversible patched libs/QML/themes | `/etc/enable_unionfs.sh`; `notes/PHASE2.md §3` |
| SEM / NSM / DLT D-Bus | vehicle state, logging, lifecycle | `notes/RE-HMIAFKW.md`, `RE-STATUSLINE.md`, `BOOT-LANE.md` |
| `/home/root/cfg` | AA video geometry keys | `libAndroidAutoAppLogic`; `notes/EXTERNAL-LAB-GITHUB.md` |
| `hmi-telecoding.ini` / EmbRegistry | feature gates, brands, WiFi AP | rootfs `etc/` / runtime |
| Payload menu / AA candidate | emulator payload test surface | `run-payload-test.sh`, `payload-menu/` |

### 7.2 Next audits (root shell on the car or full guest)

- Enumerate every D-Bus service/object/method (`busctl`/`dbus-send` +
  introspection) and flag vendor/private interfaces.
- `find / -iname '*diag*' -o -iname '*test*' -o -iname '*engineering*'` on the
  rootfs; inspect `hmi-telecoding.ini`, `EmbRegistry`, `ScreenAreas.ini`,
  `systemd` units, QML screens (names like `DIAGNOSIS_*`, `ONOFF_*`, `Test*`).
- Look for hidden menus/gestures, factory/production modes, telnet/SSH/adb,
  serial consoles, recovery, and service masks.
- Verify each candidate on the emulator first (FOM popup, diagnosis screens,
  browser channel), then on the car with the root shell; record reversibility.

---

## 8. What is left — ordered plan (with acceptance criteria)

### P0 — make the project workable 24/7 remotely (new, critical)

The current viewer/witnesses are macOS/AppKit-specific. For a remote Codex
environment (Linux), add a **headless runner**:
- `tools/headless_witness.py` (or `--headless` in `run_visible_emu.py`): bind
  the `ViewerServer`, start QEMU, poll frames, run the witness step callback,
  save PNG/PPM evidence; no AppKit/Tk/display.
- Make `combined_witness.py`/`tile_router_witness.py` use it on non-darwin.
- CI: host-only tests (`nac_multistream.py`, `nac_tile_router.py`,
  `py_compile`, `sh -n`) must run on Linux; QEMU smoke test (boot to guest
  shell) with a timeout.
- Acceptance: `python3 tools/headless_witness.py` produces the same evidence
  markers on Linux without a display.

### P0 — performance

- Dirty-rect/partial-frame protocol in `nac_stream_bridge.c` (only changed
  regions; the UI is mostly static), host compositing with numpy/C, optional
  downscale for interaction. Acceptance: click-to-frame latency measured and
  reduced; no `NAC_RT_STREAM_LOST` under normal use.

### P1 — complete app launching

- Witnesses for Settings, Drive (verified methods), then Phone/Nav/Apps
  (best-effort; document empty service stacks). Acceptance: per-tile
  `NAC_TILE_APP_*` + non-black real app frame or an honest "not renderable
  without X" note.

### P1 — native payload injection

- Run the FOM popup in the emulator; capture the frame and `dbus-send` result.
- Add the custom QML/native payload manager + homebrew-store UX (list, apply,
  revert, hash verify).
- Acceptance: arbitrary title/message/image appears in the stock UI; payloads
  apply/revert without NAND writes.

### P1 — hardware entry point

- Build the Pi Zero 2 W image/script; bench-test `car-reboot`, `car-telnet`,
  FOM popup; document the exact cable/port/power.
- Acceptance: root telnet shell on the bench/car, payload script runs, stock
  behaviour restored after reboot.

### P2 — CarPlay fullscreen + wireless

- RE the CarPlay visible-area path; build/test a geometry patch in QEMU; on-car
  wired test; then wireless pairing test (zone 2108 + BT + WLAN). Acceptance:
  full 1920×720, touch correct, revert path.

### P2 — hidden/debug inventory

- D-Bus/QML/systemd/telecoding audit; verify each surface on the emulator then
  the car; document what is useful/safe. Acceptance: a table of surfaces with
  evidence and reversibility.

### P2 — long-term "proper" graphics

- Winston/Vivante shim (`notes/RE-VIV-SHIM.md`, `decomp/viv-shim/`): 4–8 weeks,
  gated on `wl_shm` vs `wl_viv`; not required for the current host-compositor
  lane.

---

## 9. Safety / legal invariants (unchanged)

- QEMU always `snapshot=on`; the SD rootfs image is a read-only input.
- Guest writes only to the initramfs overlay (`/tmp/nac/…`), tmpfs (`/var`,
  `/Data`, `/media`, `/dev/shm`, `/run`), and bind mounts. **No NAND/eMMC, no
  SWL/USB flashing, no bootloader/OCOTP/HAB changes, no firmware edits.**
- One QEMU at a time (`emulator-rt/images/.qemu-rt.lock`).
- Never link guest binaries `-z now`; never interpose `QMetaType::type` or
  `QOpenGLContext::swapBuffers`.
- On-car work: bench first, stationary, 12 V supply, backup telecoding and
  `/home/root/cfg`, restore stock after; never while driving.
- The **AEC registration service** in `app`/`combined` lanes is a documented
  DEBUG stand-in; all UI pixels are real.
- Private repo only; do not redistribute Peugeot firmware or third-party
  proprietary blobs.

---

## 10. Repo / assets notes

- **Private repo:** <https://github.com/rootedetc/peugeot-nac-emulator>
  (main branch; `CODEX-REMOTE-PROMPT.md` is the paste-ready remote handover).
- Code, notes, evidence (PNGs/logs), decompilation, payload research, guest
  scripts, host tools and **all third-party repos** are in the repo
  (`repos/` is vendored, no nested `.git`; upstream URLs/commits/licenses in
  `repos/VENDORED.md`).
- **Only the firmware/images are not in git** (the 6.3 GB official update
  package and the derived 13 GB tree). Public source:
  `FIRMWARE.md` / <https://sites.google.com/view/nac-rcc/system/nac/wave-4>
  (exact `44.07.33.32` tar + SHA-256). A ~259 MB minimal boot bundle can be
  provided as a private release asset (`ASSETS.md`), or the owner's decrypted
  `extract/` + `unpacked/` trees can be placed under `firmware/`.
- `tools/setup_remote.sh` checks/install the host toolchain (QEMU, Python deps,
  Zig 0.14.1, vendored `ubi_reader`).

---

## 11. Key documents

- `notes/EMULATION-GUIDE.md` — user-facing how-to, tile map, limits.
- `notes/COMBINED-LANE-FIX.md` — r20–r24 technical fixes/markers.
- `notes/COMBINED-AUDIT.md` — independent r19 audit.
- `notes/TILE-APPS-PLAN.md` — six-tile map + launcher/router design.
- `notes/EXPLOIT-AND-PAYLOADS.md` — hardware/exploit/native-UI plan.
- `notes/PHASE2.md` — reversible on-car mods, CarPlay BT evidence.
- `notes/RE-APPSHOW.md`, `RE-STATUSLINE.md`, `RE-HMIAFKW.md`,
  `RE-VIV-SHIM.md`, `RE-REGDONE.md`, `REAL-APPS.md`, `BOOT-LANE.md`.
- `notes/STATUS-2026-11-23.md` — historical handover (r18/r19).
- `HANDOFF.md`, `REPORT.md` — earlier scope/context.

### Remote session update — 2026-11-24 (remote Linux workspace)

This section records the earlier remote session, which ran in a restricted
Linux workspace/checkout rather than in this repository. There the boot bundle
and prebuilt initrds were absent, `sh tools/fetch_boot_bundle.sh` returned
GitHub API `Forbidden`, and `sh tools/setup_remote.sh` installed Python
dependencies in a workspace-local home but its Zig download failed with
`curl: (56) CONNECT tunnel failed, response 403`. Host-only baseline checks
passed there (multistream 50 assertions, tile router 42 assertions, Python
compilation and shell syntax); the staged asset checker reported 11 missing
inputs. No guest boot or vehicle test occurred in that workspace.

Host-only performance probe (remote workspace): a synthetic 1920x720
compositor benchmark varied between roughly 4.5 and 6.4 ms per frame across
runs. A memoryview row-copy experiment did not show a repeatable improvement
and was reverted. It does not establish guest interaction speed.

Host input delivery fix (merged from `work`): rejected viewer input could
still cause the tile router to write a launch command. Rejected events now
cancel the pending gesture and a release requires an accepted press. Queue
acceptance alone is not proof of guest delivery or app launch.

### Local verification — 2026-11-24 (owner macOS checkout)

This is the current state and supersedes the remote-workspace blockers above.

- The full firmware tree is present locally: `firmware/w4-44.07.33.32`
  (~12 GB). `python3 tools/check_assets.py --staged` reports **ASSETS OK**
  (17/17 staged inputs), including `rootfs-sd.img`, `zImage`, `board-rt.dtb`
  and the stock initramfs.
- Prebuilt initrds are present: `emulator-rt/images/rt.cpio.gz` and
  `rt-stock.cpio.gz`.
- QEMU is installed at `/opt/homebrew/bin/qemu-system-arm` (Homebrew qemu
  **11.1.3** per `--version`; the earlier handover said 10.x).
- Release tooling is retained: `RELEASE-ASSETS.md`,
  `tools/fetch_prebuilt_initrd.sh` and `tools/install_qemu_local.sh` (both
  executable), plus the boot-bundle/setup scripts.
- `sh tools/check_host.sh` passes: 50 multistream + 42 tile-router assertions,
  8 unit tests, Python compilation, shell syntax and `ASSETS OK`.
  `python3 -m unittest discover -s tests -p 'test_*.py' -v` → 8 tests, OK.
- `origin/work` (`3dc37a1`) was merged into `main` at merge commit `ee2ebe6`
  with no conflicts. The headless code was reviewed: signal handling/cleanup,
  `poll_child`, macOS `--headless` and the router `accepted` gate have no
  defects; headless snapshots now drain once on exit and retain the last frame
  if a stream clears (two regression tests).
- No guest boot was started by this session and no guest-boot success is
  claimed from this side. Another track owns the QEMU/witness evidence; a boot
  was already running during this session and was not touched.

`vehicle_tested=false`, `installable=false`.
