# W88 Slot 7 — Apps/Internet (G6) + Drive ICE OBC live verification (2026-12-18)

Worker: W88 apps/internet lane (branch `rootedetc/w88-vibe-apps-internet`).
Gate: `sh tools/qemu_gate.sh` only, `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7`,
`NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1`, `NAC_ASSETS=/Users/marko/Documents/peugeot`.
Run script: [`run.sh`](run.sh) (two lean runs; the combined env exceeded the
1015-byte serial entry-line cap at 1053 bytes, so apps and drive ran as
separate boots — the first combined attempt aborted pre-boot with the
launcher's own trim notice and is not evidence).

Honesty invariants: `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware/NAND/eMMC/SWL writes; no shipped
QML/binary byte edited; no host-drawn UI.

## Integrity (both runs)

- Base `rootfs-sd.img` SHA-256 before and after:
  `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
  ([rootfs-before.txt](rootfs-before.txt) / [rootfs-after.txt](rootfs-after.txt))
  — **match**; the base image was never written.
- `snapshot=on`: the combined lane opens the SD rootfs with `snapshot=on`
  unconditionally (tools/qemu_rt3.py, `-drive file=...rootfs-sd.img,...snapshot=on`);
  no overlay/loadvm knob was set in [run.sh](run.sh). The argv itself was not
  captured live (launcher does not persist it); the hash match above is the
  substantive no-write proof.
- Cleanup: after both runs, 0 QEMU processes from this worktree, 0 gate
  keepers, slot 7 lock absent, run script exited (verified with ps/ls;
  remaining QEMU/gate processes on the host belong to other workers'
  lanes — w88-nav-6of6 slot 2, w88-vibe-boot-i2c-hw slot 8, w88-wire,
  w88-vibe-carplay-s3 — verified by cwd/parent, not mine).

## Run A — Apps/Internet (`runA-apps/`)

Env: PCL fixture for `ovip-sys-conn-internet-app` (`NAC_PCL_SEED_DONE ok=9
fail=0`), typed Wi-Fi mock (`NAC_WIFI_MOCK=1`), `NAC_RT_DLT=1`, connman stack
up (`NAC_MOCK_NET_CONNMAN=ready wait=3s`).

Verified live:

- **`com.ovip.hmi.internet.InternetDataService` OWNED** — two independent
  proofs: the new unambiguous launcher marker
  `NAC_TILE_APP_BUS_OWNED tile=apps bus=com.ovip.hmi.internet.InternetDataService owned=1`
  (fresh NameHasOwner; registration proof labelled `via=bus`), and the app's
  own DLT lines (first time ever captured, see below):
  `InternetDataServiceAdaptorPlugin::createAdaptor ... Object was registered
  over systemBus /com/ovip/hmi/internet/InternetDataService` /
  `Service was registered over systemBus com.ovip.hmi.internet.InternetDataService`.
- The app's HMI core initialized (`InternetHMIMain::InternetHMIMain`,
  `onStartApplication`) and exported real state:
  `InternetDBusServer::sltWiFiAvailabilityChanged(bool) available= TRUE`,
  `sltWiFiStateChanged(int) state= 1`. Clean shutdown (dtor done), no crash.
- Real rendered frame: `open=true`, `gl_swap=true` (real first swap),
  centre 19,956 nonblack px (threshold 2000), frame sha256
  `5d73210e…` ([01-apps-open.png](runA-apps/01-apps-open.png)).
- DLT sink present this time: `NAC_TILE_APP_DLT_SINK tile=apps fifo=1 daemon=1`
  (all past apps/drive runs had the FIFO absent and discarded 3271–4767 of the
  apps' own log messages — that silence is why "unowned/empty" was partly
  unobservable before).

Not verified (honest no-claim):

- **Panel content chain not exercised**: the typed mock owned
  `com.contiautomotive.WIFI.MgrService` (members=33) but the app made **zero**
  calls to it (mock log: NAME_OWNED only; the app's 59 spied D-Bus calls include
  no contiautomotive destination). `CWifiManagerService::initializeWifiProxyService()`
  ran in-process but no `GetStatus` went out, so `internet_verdict.py` reads
  **NO_CLAIM** (missing: mock_call, mock_reply, client_accepted). The
  `InternetApi.features.*.available` content gates therefore stay at defaults;
  the 19,956-px frame equals the no-mock control frame from wave5.
- HOME return: no-claim — `no new counted carousel requestShow after HOME`
  (the known W87 UserOn-gate carousel blocker, out of this lane).

## Run B — Drive ICE OBC (`runB-drive/`)

Env: `NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 NAC_RT_DRIVE_OBC=1`,
vehicle mock with signal fixture + `NAC_MOCK_VEHICLE_OBSERVE=1`,
PCL fixture for `ovip-sys-veh-drive-app`, `NAC_RT_DLT=1`.

Verified live (from the app's own DLT lines in
[runB-drive/app-logs/nac-dlt-apps-drive.log](runB-drive/app-logs/nac-dlt-apps-drive.log),
plus launcher markers):

- `NAC_TILE_DRIVE_REQUEST purpose=1` → the stock
  `HMITransitionHandler::sltShowDriveScreen(int)` selected **Drive3515PanelID**:
  app log lines `sltShowDriveScreen(int) Drive3515PanelID`,
  `Drive3515PanelID is registered:`, `Hybrid0110PanelID NOT registered`,
  `Append DRIVE_3515 as primary panel`, and `ScreenManager::registerScreen(...
  DRIVE_3515SkinLogic.qml ...) Done`.
- `com.ovip.hmi.DriveService` owned: `NAC_TILE_APP_BROKER bus=com.ovip.hmi.DriveService`
  (runs only after `owner_or_fail` succeeded) + app line
  `DriveHMIServiceStub::createAdaptor ... Service was registered over systemBus
  com.ovip.hmi.DriveService`.
- Real frame: `open=true`, `gl_swap=true`, 19,599 centre px
  ([01-drive-open.png](runB-drive/01-drive-open.png)).
- Sensor plane live: Drive app (pid 4853, peer conn=5) registered 53 ids
  (346,368,374,382,383,384,404,473,487,489,503–511,744,752,755,757–771,
  806–813,818,839–847,…; some chunk lines serial-truncated, fail-closed) and
  the mock pushed 720 notify rounds (264 ids queued) —
  `tools/drive_obc_observer.py` verdict `observed`.
- Sub-panel input commands registered by the app for DRIVE_3515SkinLogic.qml:
  `INTER_HMI_OBC_CYCLING`, `ORD_DRIVE_OBC_TRIP1_RESET`, `ORD_DRIVE_OBC_TRIP2_RESET`.

Not verified (honest no-claim):

- **OBC telemetry values not rendered**: content region 0 nonblack px
  (`tools/drive_content_readout.py` verdict `no-content`, same shape as
  2026-12-06). With DLT capture proven working (five other business logics —
  CAsrPlusLogic, CIvtraLogic, CMaintExpiryLogic, CTpmsLogic, CSttPushLedLogic —
  printed `Received Notification` lines in the same export), **zero**
  `CObcLogic::` lines means `CObcLogic::notify()` was never called: the OBC
  business app never received a notification (resolves the U2 fork of
  notes/re/drive-content-2026-12-07.md toward "never called", not "not
  captured"). The numeric OBC id sets / DAT_LI grammar (U1) remain open.
- **Sub-panel click responsiveness not exercised**: the tab/reset input
  commands are registered (above), but no live click→frame-delta test was run
  (the six-tile witness does not click inside an app). Next step: a
  apps_show_probe-style driver using `server.queue_input` on the drive stream
  at the DRIVE_3515 TabView coordinates.
- HOME return: no-claim (same W87 carousel UserOn gate as Run A).
- Side discovery: the `NAC_TILE_EV_PANEL_*` watcher in nac-tile-apps.sh greps
  `Hybrid0110PanelID is registered` / `is not registered`, but the shipped app
  logs `Hybrid0110PanelID NOT registered` — the watcher timed out
  (`NAC_TILE_EV_PANEL_UNKNOWN reason=no_marker_60s`) despite the information
  being present in the DLT log. Pattern mismatch, not a missing panel fact.

## Code changes shipped with this evidence

- `emulator-rt/guest/nac-tile-apps.sh`: `NAC_TILE_APP_REGISTERED` now labels
  its proof `via=bus|log|none`; new `NAC_TILE_APP_BUS_OWNED` NameHasOwner
  readout; new `NAC_TILE_APP_DLT_SINK` / `NAC_TILE_APP_DLT_LOST` honesty
  marker at apps/drive launch; `tile_app_bus` maps drive →
  `com.ovip.hmi.DriveService`.
- `emulator-rt/guest/nac-evidence.sh`: new bounded, filtered, tail-preserving
  apps/drive DLT export (`nac-dlt-apps-drive.log`, gated to apps/drive tiles;
  other tiles' dumps unchanged) — this is what captured the app-internal lines
  quoted above.
- `tests/test_w88_apps_drive_markers.py`: 16 offline regression tests
  (all pass; 139 related existing tests also pass).
