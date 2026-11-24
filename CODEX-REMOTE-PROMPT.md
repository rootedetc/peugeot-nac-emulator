# CODEX REMOTE HANDOVER — Peugeot NAC Wave 4 emulator + payload project

You are taking over a **private** repository and continuing it as the permanent
maintainer. Work in small, verified increments; commit/push each coherent step;
never claim something is proven without evidence in the repo.

**Repo:** `https://github.com/rootedetc/peugeot-nac-emulator` (private)
Clone it with an authenticated `gh` (`gh auth login` → `gh repo clone rootedetc/peugeot-nac-emulator`)
or an SSH key that belongs to the `rootedetc` account. The remote runner must
have persistent storage for the out-of-band firmware assets (§5).
**Local reference workspace (owner's Mac):** `/Users/marko/Documents/peugeot`
**Owner:** `rootedetc` — owns the car and the project; the work is for their own
vehicle/research.

---

## 1. Read first (in this order)

1. `notes/PROJECT-GOALS-2026-11-24.md` — the six owner goals, status per goal,
   what is missing, ordered plan, safety.
2. `notes/EMULATION-GUIDE.md` — how to run/click, tile map, real-vs-debug.
3. `notes/COMBINED-LANE-FIX.md` — r20–r24 fixes + exact markers.
4. `notes/EXPLOIT-AND-PAYLOADS.md` — hardware entry point + native UI injection.
5. `notes/PHASE2.md` — reversible on-car mods, CarPlay BT evidence.
6. `notes/RE-APPSHOW.md`, `notes/RE-STATUSLINE.md`, `notes/RE-HMIAFKW.md`,
   `notes/RE-VIV-SHIM.md`, `notes/BOOT-LANE.md`, `notes/REAL-APPS.md`.
7. `notes/README.md` — full index.
8. `README.md`, `ASSETS.md`, `REPOS.md`.

## 2. The owner's goals (verbatim; do not re-scope)

1. Proper end-to-end emulation of the complete infotainment OS at a reasonable
   performance/speed, with working touch emulation (mouse clicking on the
   end-user side).
2. Test exploits + payloads inside the emulation — see what works, what does
   not, implement custom stuff, and inject custom stuff into the native UI.
3. Create an entry point for the infotainment hardware — the easiest and
   cheapest way to inject payloads.
4. Confirm full widescreen CarPlay works.
5. Confirm wireless CarPlay works.
6. Find other hidden/debug/developer stuff in the infotainment that may be used
   on the real hardware.

Inspiration: BMW iDrive 7/8 community work — an end-user-simplified root exploit
(`cauliflowermossgrape/idrive7-8-ssh-root`) and a homebrew store
(`robertnisipeanu/mgu-store`). The Peugeot equivalent should become an
end-user-friendly **root + payload manager + homebrew surface**, not just a lab.

## 3. Current state (2026-11-24) — do not redo

The two r19 blockers are fixed, and the end-to-end lane works:

* Real WHD HMI carousel + real stock sidebars render.
* A real click on a carousel tile starts the **shipped** app binary on demand
  (`nac-tile-apps.sh`), its stream takes the centre, and a sidebar click returns
  HOME.
* **Latest proof:** `evidence/r24/02-media-open.png` (real sidebars + real Media
  QML; 335,891 sidebar px + 10,712 app px) and `T21 DONE pass=True` in
  `evidence/r24/console-final.log`.
* Earlier: `evidence/r22/03-app-open.png` (combined lane with sidebars + app),
  `evidence/r18/app-live.png` (first real app frame).
* One command: `./run-real.sh` (macOS/AppKit viewer).

What is **not** proven / still open (details in the goals note):
* Settings/Drive/Phone/Nav/Apps tile launches (only Media is witnessed).
* Status-line clock/temperature text; audio/CAN/climate data.
* Winston/Wayland compositor (host compositor substitutes).
* Native FOM popup execution in the emulator; exploit hardware entry point.
* CarPlay fullscreen and wireless CarPlay.
* Hidden/debug inventory.
* Performance and a **headless Linux runner** (critical for remote work).

Do **not** redo: the r18/r19 root-cause investigation, the AEC registration
handshake, the external AA-fullscreen lab re-stage, or the group-plugin /
fontconfig / asset-staging fixes. They are documented and working.

## 4. Remote environment — first task is the headless port

The current viewers/witnesses are macOS/AppKit-specific:
`run_visible_emu.py` builds a Swift AppKit binary on darwin and otherwise falls
back to a Tk viewer, and the witness scripts monkeypatch `run_native_viewer`.
A remote Linux environment may have **no display**. Before anything else:

**T0. Add a headless runner** (acceptance: runs on Linux without X11/Qt/AppKit):
* Add `tools/headless_witness.py` (or a `--headless` mode in
  `run_visible_emu.py`) that: creates `ViewerServer` (rt_viewer.py), starts
  `tools/qemu_rt3.py` with the run dir, polls `server.poll()`, calls a witness
  step callback, and saves PNG/PPM + console logs. No `run_native_viewer`.
* Make `tools/combined_witness.py` and `tools/tile_router_witness.py` use it on
  non-darwin (keep the macOS path unchanged).
* Add a small `make test-host` / CI script: `py_compile`, `sh -n`,
  `tools/nac_multistream.py`, `tools/nac_tile_router.py`, `tools/check_assets.py`.
* Acceptance: on a headless Linux box with QEMU + firmware, a combined-lane
  witness produces the same markers (`NAC_RT_STREAM_CONNECTED`,
  `NAC_RT_STATUSBAR_ATTACH`, `NAC_TILE_APP_*`) and a non-black frame.

Environment:
* Ubuntu/Debian: `apt install qemu-system-arm python3` (plus `python3-pil`
  optional). macOS reference: `brew install qemu` + Xcode `swiftc`.
* **Zig 0.14.1** at `tools/zig/zig` (download from ziglang.org).
* `NAC_QEMU=/path/to/qemu-system-arm` if not on `PATH`.
* One QEMU at a time (`emulator-rt/images/.qemu-rt.lock`); boots are 10–20 min
  under TCG; use `--skip-build`/`NAC_RT_SKIP_BUILD=1` after one build.

## 5. Assets are NOT in git (proprietary + huge)

The firmware (13 GB) and third-party clones are deliberately excluded. See
`ASSETS.md` / `REPOS.md`. Ask the owner to mount/upload:
`firmware/w4-44.07.33.32/…` exactly as listed, including `rootfs-sd.img`,
`zImage`, `board-rt.dtb`, `earlyaudio-dynamic-emmc.cpio`, the unpacked rootfs and
the `extract/.../Firmware/AUTO/Universes/ui-*.tar.gz` files.

Run `python3 tools/check_assets.py` first. If the assets are missing:
* do host-only work (headless runner, tests, docs, static RE, code review);
* do **not** fabricate frames or claim emulator runs;
* ask the owner for the missing files; never commit them.

## 6. Safety invariants (non-negotiable)

* QEMU always `snapshot=on`; the SD rootfs image is a read-only input.
* Guest writes only to the initramfs overlay (`/tmp/nac/…`), tmpfs (`/var`,
  `/Data`, `/media`, `/dev/shm`, `/run`) and bind mounts.
* **No** NAND/eMMC writes, **no** SWL/USB flashing, **no** bootloader/OCOTP/HAB
  changes, no firmware edits, no unionfs-over-`/usr`, no root remount.
* Never link guest binaries `-z now`; never interpose `QMetaType::type` or
  `QOpenGLContext::swapBuffers`.
* On-car work: bench first, stationary, 12 V, backup telecoding and
  `/home/root/cfg`, restore stock after; never while driving.
* `vehicle_tested=false`, `installable=false` in every claim/document.
* The AEC registration service in `app`/`combined` is the documented DEBUG
  stand-in; all UI pixels are real.

## 7. First tasks (in order, each with evidence)

**T0 — headless runner** (above). Commit it; run the host tests on Linux.

**T1 — reproduce the current lane** with the owner's assets:
```sh
python3 tools/check_assets.py
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
python3 -u tools/headless_witness.py   # after T0; combined lane
```
Capture `01-whd-carousel`, `02-media-open`, `03-home-carousel`, `console-final`,
and verify: both streams connected, sidebars non-black, app non-black, no
`Aborted`/`Segmentation fault`, tile click → app.

**T2 — all six tile launches.** Add one witness per tile (Media, Settings,
Phone, Navigation, Apps/Internet, Drive). Media is proven; Settings/Drive have
verified show methods; Phone/Nav/Apps need their service stacks and may stay
empty — record that honestly. Acceptance: `NAC_TILE_APP_*` + a non-black real
app frame per tile, or a documented "not renderable without X".

**T3 — native UI injection.** Run the FOM popup in the guest:
```
dbus-send --system --dest=com.ovip.uifwk.internalApplicationService \
 /com/ovip/uifwk/internalApplicationService \
 com.ovip.uifwk.internalApplicationService.sltRequestShowFOMPopup \
 string:"TITLE" string:"MESSAGE" string:"/path/image.png" int32:1
```
Capture the frame. Then build the custom QML payload manager / homebrew store
UX (list, apply, revert, hash verify) on top of the existing `payload-menu/`
agent + `notes/EXPLOIT-AND-PAYLOADS.md §4.5–§6`.

**T4 — performance.** Implement dirty-rect/partial frame updates in
`emulator-rt/guest-src/nac_stream_bridge.c` and/or faster host compositing
(numpy/C). Measure click→frame latency and boot time; remove the
`NAC_RT_STREAM_LOST` stalls under normal use.

**T5 — hardware entry point (goal 3).** Package the Raspberry Pi Zero 2 W
image/script using `repos/psa-nac-usbserial-overflow/exploit/nac_pwn.py` and
`lab/gen_blob.py` (26 descriptor overflow; telnet root; FOM popup). Bench-test
`car-reboot` and `car-telnet` first. Document cable/port/power and a restore
path. Never flash a modified SWL.

**T6 — CarPlay fullscreen + wireless (goals 4/5).** RE the CarPlay
visible-area/geometry path (same pattern as the AA patches), build a reversible
patch/QML/`ScreenAreas.ini` change, test geometry in QEMU, then on-car with an
iPhone. For wireless: zone 2108 ON, BT pairing, trust store
`ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST`, WiFi AP/`conn_WLAN`; capture the
`CCarPlayConnectionManager` state. Document that the emulator cannot prove the
phone session without hardware.

**T7 — hidden/debug inventory (goal 6).** D-Bus/QML/systemd/telecoding audit;
verify each surface in the emulator then on the car; table with evidence and
reversibility.

## 8. Verification protocol (what counts as proof)

* Every claim needs: (a) a console marker or a host self-test, (b) a frame
  (PNG) with the relevant pixels, and (c) an automated witness PASS line.
* Put evidence under `evidence/rNN/` (PNG + `console-final.log` + a short
  `README`/note); PPMs are not committed.
* Keep `notes/PROJECT-GOALS-2026-11-24.md`, `notes/STATUS-2026-11-23.md` and the
  relevant note updated when state changes; append, don't rewrite history.
* Commit messages: `rNN: <what> — <evidence>`. Push to a branch; open a PR or
  merge to `main` when the witness passes.
* If something fails, record the failure and the exact markers; do not "fix" by
  hiding it. The owner explicitly dislikes unproven claims.

## 9. Known pitfalls (already paid for)

* App children must clear `NAC_RT_CAROUSEL_TEST`/`NAC_RT_PEUGEOT_WELCOME` (and
  the other HMI-only knobs); otherwise `capture_this_window` drops all app
  frames before `stream_connect()`.
* Fontconfig 1.9.2: the HMI must not share its first `FcConfigBuildFonts` with
  an app; `font-prewarm` + HMI-first serialisation + per-process
  `XDG_CACHE_HOME` is the fix.
* The stock `InternetHMIGroupPlugin` SIGSEGVs without its
  `SystemConfigurationService`; keep the RAM-only filtered `GroupsPlugins` bind
  (`NAC_RT_GROUP_PLUGINS=internal`, the default). Do not `mv` files out of
  `/usr` (that is a rootfs write).
* The combined lane must stage the stock visual assets
  (`NAC_RT_WHD_ASSETS_STAGED` / `NAC_RT_PIXEL_AMBIANCE_STAGED`); otherwise the
  sidebars/tile art are black.
* `NAC_RT_COMPOSE`/`NAC_RT_STATUSBAR_SHOW` are independent of
  `NAC_RT_PAYLOAD_MENU` since r20.
* The `whole-console` string checks for "Aborted"/"Segmentation" can match the
  echoed grep command; inspect the dumped log sections.
* The host viewer's full-frame app crop is `x=0..1280` placed at
  `[320,1600)`; click transform is `lx = px-320`.
* `/tmp` is wiped; durable evidence belongs in `evidence/` and `notes/`.
* One QEMU at a time; stale locks are removable only when no QEMU runs.

## 10. Definition of done (per owner goal)

1. **Emulator:** one command boots the real WHD OS; all six tiles open their
   real app (or a documented "service missing" screen); mouse touch works;
   boot ≤ a few minutes and interaction latency acceptable; no fake UI.
2. **Payloads:** a reproducible in-emulator test matrix; native FOM popup
   injection; a homebrew-style list with apply/revert/hash; all reversible.
3. **Hardware:** a documented, cheap, bench-tested entry point (Pi Zero 2 W or
   better) that yields a root shell and can drive the payload manager; restore
   path; no NAND/SWL writes.
4. **CarPlay fullscreen:** 1920×720, correct touch, reversible, on-car proof.
5. **Wireless CarPlay:** iPhone connects over BT+WLAN, renders, touch works,
   reversible, on-car proof.
6. **Hidden/debug:** a table of discovered surfaces, what they do, how to use
   them safely, and which are verified on the car.

Start with T0, then T1. Report back with the evidence paths and exact markers.
