# EMULATION GUIDE — real NAC Wave 4 WHD OS in QEMU

Status line: **real firmware, real UI, disposable emulator.** Nothing here has
run on a vehicle and nothing is installable: `vehicle_tested=false`,
`installable=false`.

## 1. What this actually is

The genuine Peugeot/Citroën NAC Wave 4 firmware (`44.07.33.32_NAC-r0`, ARM
i.MX6, Qt 5.5.0, eglibc 2.18) boots in `qemu-system-arm -M sabrelite`. The
stock HMI (`HMIInternalApplication`) renders the real WHD 1920×720 carousel and
the real status-bar windows; the real application binaries (`MediaApp`, …) run
as separate processes. There is no re-implemented UI: every visible pixel comes
from a shipped binary's QtQuick scene.

What is substituted (because the car hardware is absent):

| Piece | Why | What we do |
|---|---|---|
| Vivante GPU / winston Wayland compositor | no `/dev/galcore`; winston needs it | stock binaries run on `minimalegl` + Mesa softpipe; `libNacStreamBridge.so` streams the real EGL/GL frames to the macOS viewer; input returns as NACI |
| window placement / stacking | winston normally places each app's 1280×720 zone surface at x=320 | the host viewer places the focused app's real 1280×720 content at `[320,1600)` |
| AFW `ApplicationExecutionControl` registration | stock AEC sqlite DB cannot init in RAM-only mode | documented DEBUG stand-in `libNacRegReply.so` owns the name and answers `onRegisterApplication` with the stock reply `t((i)(i)ay)`, appId=1 (`NAC_RT_AEC_DEBUG=1`) |
| car master's show routing | no wayland/ivi surface plumbing | the host `--tile-router` starts/shows the real app binary for the clicked tile (`nac-tile-apps.sh`) |
| status-line group plugins | the stock Internet group plugin derefs a null SystemConfiguration interface when that service is absent | RAM-only tmpfs bind with just the stock InternalApplication (time/temperature) group plugin |
| radio antenna, car CAN/bus, GPS | physically absent | screens show empty lists; explicitly allowed debug data, never fake UI |

## 2. Quick start

```sh
cd /Users/marko/Documents/peugeot
./run-real.sh                 # real WHD carousel + sidebars, Media app on the Media tile
./run-real.sh --app           # simpler proven single-app lane (MediaApp only, no HMI)
./run-real.sh --build         # rebuild rt.cpio.gz first (after editing emulator-rt/**)
./run-real.sh --scale 1       # native-size viewer window (default 2 = half size)
```

First boot takes several minutes under TCG (SD init + services + Qt); the
viewer window appears as soon as the first real frame arrives. One QEMU at a
time (`.qemu-rt.lock`).

## 3. Controls / tile map

A host mouse click is delivered as a NACI record and injected into the stock Qt
GUI thread, so it behaves like a touch (the carousel's own
`setFocusIndex`/`BaseButton::activate` path runs).

| Tile (WHD) | App | Show path |
|---|---|---|
| Music (top-left, 568,120) | `MediaApp` | `com.ovip.interHMI.Communication.MediaHMI` → `sltOpenMediaScreen()` |
| Phone (top-right, 1352,120) | `PhoneApplication` | broker `sgnShowMainScreen` (service stack absent; may stay empty) |
| Navigation (mid-left, 568,360) | `NavigationApp` | broker `sgnShowMainScreen` (nav stack absent) |
| Applications (mid-right, 1352,360) | `InternetApplication` | broker `sgnShowMainScreen` (best effort) |
| Settings (bottom-left, 568,600) | `SettingsApp` | `…SettingsHMI` → `sltRequestShowSettingsPrimaryPanel()` |
| Vehicle/Drive (bottom-right, 1352,600) | `DriveApplication` | `com.ovip.hmi.DriveService` → `sltShowDriveScreen(0)` |

* A click on a tile starts the real binary on demand (max 2 resident, LRU
  eviction) and focuses its stream when the first frame arrives.
* A click on the left/right **sidebar** while an app is shown returns to the
  HMI carousel (host HOME behaviour; the click still reaches the real HMI).
* App startup takes tens of seconds under TCG; the carousel stays visible until
  the app's first frame arrives.

## 4. What is verified (evidence)

* `evidence/r18/app-live.png` — real MediaApp QML, 10,712 non-black pixels.
* `evidence/r20/03-app-open.png` — real Media screen placed in the WHD centre
  (combined lane; sidebars were still missing in that boot).
* `evidence/r21/01-whd-carousel.png` — real carousel (Music/Phone/Navigation/
  Applications/Settings/Vehicle).
* `evidence/r22/03-app-open.png` — combined lane: real WHD sidebars
  (335,891 non-black pixels in the two 320-px strips) plus the real Media QML
  in the centre (10,712 px), with both processes alive; exact markers in
  `notes/COMBINED-LANE-FIX.md`.
* `evidence/r23/` and `evidence/r24/` — **tile-router lane**: the HMI starts
  alone; a real click on the Music tile starts the shipped `MediaApp` on demand
  (`nac-tile-apps.sh`), and its stream takes the centre.
  `evidence/r24/02-media-open.png` is the clean end-to-end frame (real sidebars
  + real Media QML); a sidebar click returns HOME. `T21 DONE pass=True`.
* Host self-tests: `python3 tools/nac_multistream.py` (50 assertions),
  `python3 tools/nac_tile_router.py` (42 assertions).

## 5. Honest limits

- The real winston/Wayland compositor is **not** running (Vivante GPU absent).
  `notes/RE-VIV-SHIM.md` has the prototype/feasibility.
- Status-line **clock/temperature text** depends on car/status services; the
  frame art and QML are real, the data may be absent.
- Phone/Navigation/Internet need service stacks (Bluetooth/telephony, TomTom,
  connman) that this lane does not start; their pages may be empty or exit.
- The AEC service is the documented debug stand-in in `app`/`combined` lanes.
- Nothing is vehicle-tested or flashable (`installable=false`).

## 6. Reproduce a witness

```sh
# combined lane: real HMI + real Media app, automated clicks
/usr/bin/python3 -u tools/combined_witness.py      # -> evidence/r20 (override
                                                    #    with NAC_WITNESS_EVIDENCE=…)

# tile router: click Media tile -> real MediaApp starts on demand
/usr/bin/python3 -u tools/tile_router_witness.py    # -> evidence/r23

# earlier lanes
NAC_RT_SKIP_BUILD=1 ./run-carousel-test.sh
NAC_RT_SKIP_BUILD=1 ./run-whd-test.sh
NAC_RT_SKIP_BUILD=1 ./run-nav-test.sh
NAC_RT_SKIP_BUILD=1 ./run-payload-test.sh
```

## 7. Safety

QEMU always runs `snapshot=on`; the SD rootfs image is a read-only input. Guest
writes stay in the initramfs overlay (`/tmp/nac/…`), tmpfs (`/var`, `/Data`,
`/media`, `/dev/shm`, `/run`) and bind mounts. No NAND/eMMC, no SWL/USB
flashing, no bootloader/OCOTP/HAB changes, no firmware edits. A deviation must
emit a `NAC_RT_*` marker.

## 8. Troubleshooting

- `NAC_RT_COMBINED_HMI_READY=0` — the HMI did not reach its first swap; inspect
  `/tmp/nac-combined-hmi.log` (`python3 tools/qemu_rt3.py` prints the run dir).
- no app frame — check `NAC_RT_CAPTURE_SKIP` in the app log (an inherited
  HMI-only gate drops frames) and `NAC_RT_STREAM_CONNECTED` on its port.
- `NAC_RT_GROUP_PLUGINS_BIND_FAILED` — the tmpfs bind did not apply; set
  `NAC_RT_GROUP_PLUGINS=all` only for diagnosis (the stock Internet group plugin
  may SIGSEGV without its service).
- `Aborted` in fontconfig — the prewarm/serialisation in `rt-start.sh` did not
  run; check `NAC_RT_FONT_PREWARM_RC`.
