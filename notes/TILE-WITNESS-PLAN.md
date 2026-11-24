# Six-tile witness plan — 2026-11-24

This is a design, not a guest test. `vehicle_tested=false`, `installable=false`. The existing T21 witness covers Media only; its hard-coded click, stream, log and marker checks must not be interpreted as evidence for the other tiles. The full firmware assets, prebuilt initrds and QEMU are present in the owner's local checkout, but this note claims no tile boot or PASS.

## Test matrix

The tile positions, port and executable names below come from `tools/nac_tile_router.py` and `emulator-rt/guest/nac-tile-apps.sh`; they establish routing expectations, not that an application renders successfully.

| Tile | WHD click centre | Stream/port | Shipped executable | Show path / missing service |
|---|---:|---|---|---|
| Media | (568, 120) | media / 5556 | MediaApp | MediaHMI owner, broker and `sltOpenMediaScreen` |
| Navigation | (568, 360) | nav / 5557 | NavigationApp | either NavigationApplicationService.INavigation owner, then broker; otherwise `NAC_TILE_APP_NO_BUS tile=nav` |
| Settings | (568, 600) | settings / 5558 | SettingsApp | SettingsHMI owner, broker and `sltRequestShowSettingsPrimaryPanel` |
| Phone | (1352, 120) | phone / 5559 | PhoneApplication | phone app or PhoneService owner, then broker; otherwise `NAC_TILE_APP_NO_BUS tile=phone` |
| Apps/Internet | (1352, 360) | apps / 5560 | InternetApplication | InternetService or InternetDataService owner, then broker; otherwise `NAC_TILE_APP_NO_BUS tile=apps` |
| Drive | (1352, 600) | drive / 5561 | DriveApplication | DriveService owner, broker and `sltShowDriveScreen` |

## Proposed harness and acceptance

Parameterize a single witness by a validated tile key and run one tile per fresh snapshot boot. Keep T21 Media behavior intact until its replacement is tested. A run should:

1. Wait for a real HMI frame and `NAC_RT_COMBINED_CAROUSEL_READY`, save the carousel PNG, and send NACI move/press/release at the selected tile centre through the actual router.
2. Capture the exact `NAC_TILE_ROUTER_QUEUED tile=<tile>` console marker, and the matching `NAC_TILE_APP_LAUNCH tile=<tile>` in the guest launcher log (or explicitly report an already-running process). Capture the selected app's own log and `NAC_RT_STREAM_CONNECTED`; a different app's connection is not evidence.
3. Wait for the target stream and a stable, relevant app screen, save the composite PNG, and record the tile-specific show-path evidence. A nonblack pixel threshold alone can accept a splash, stale frame or error screen: establish app-specific visual or runtime criteria from real observed frames before reporting PASS. Preserve real sidebars, return home through the existing sidebar path, and capture a home PNG.
4. Save guest console, per-tile launcher/app log sections and **host witness stdout** with the PNGs in a distinct evidence directory. Emit PASS only when all required markers, target pixels, sidebar and home checks are met; timeout, early guest exit, missing bus, launch failure, crashes and ambiguous screens must fail or be reported as blocked with the precise reason. Never turn synthetic frames into guest evidence.

Use one QEMU process at a time, snapshot mode, and only temporary guest writes. Tests without QEMU should exercise tile selection, NACI routing, phase timeouts, missing or mismatched tile markers, stream selection, no-bus handling and evidence naming using synthetic inputs; they validate harness behavior only. A real boot is required to calibrate screen criteria and prove a tile.

## Marker limitations in the current guest script

- `NAC_TILE_APP_LAUNCH` means a process was started, not that it stayed alive or displayed the requested screen. `NAC_TILE_APP_ALREADY`, `NAC_TILE_APP_BUSY`, `NAC_TILE_APP_START_FAIL`, `NAC_TILE_APP_TIMEOUT`, and `NAC_TILE_APP_EVICT` need explicit handling.
- `NAC_TILE_APP_SHOW_SENT tile=<tile>` is not a success signal: for phone/apps/nav it is printed after the `NO_BUS` fallback, while the branch that finds a bus returns before printing it. For the other tiles it follows helper calls whose output does not establish successful display.
- `NAC_TILE_APP_BROKER` and `NAC_TILE_APP_DOMAIN` are printed after commands regardless of their outcome; neither establishes a successful D-Bus operation. The harness must treat them as attempted actions and correlate them with actual target-stream content and any verified app-specific marker.
- The launch script defaults to two apps and may evict another. A fresh boot per tile avoids mistaking a previous stream, app log, or registry entry for the current run. Clear per-run evidence and do not reuse a previous result after a crash.
