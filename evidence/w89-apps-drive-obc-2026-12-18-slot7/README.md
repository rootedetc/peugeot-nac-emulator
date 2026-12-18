# W89 Wave 2C — Drive OBC live run (Slot 7, 2026-12-18)

Gated run: `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7` via `sh tools/qemu_gate.sh`,
`snapshot=on` (rootfs-sd.img sha256 `6c83c8b1…387d` identical before/after,
see `rootfs-sha256.before.txt` / `rootfs-sha256.after.txt`; no slot-7 lock or
QEMU process left, see `slot7-lock-after.txt` / `slot7-qemu-after.txt`).
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

Env: `run.sh` (W88 run B base + `NAC_RT_PCL_OBC=1` + signals `753=40.0,754=50.0`
+ host-side `SIX_TAB_CLICKS='1040,670;1420,670;670,670'`).

## Headline result — OBC U1 SOLVED live

W88 run B captured **0** `CObcLogic` lines (presence gate failed: no drive RCT
staged → `CDriveDiagnosisServer::getValue(33)` = -1.0 →
"Failed to initialize Obc logic parameters", a line the W88 DLT filter dropped).
This run, with the opt-in `NAC_RT_PCL_OBC=1` fixture (drive RCT unit +
`pcl-drive.txt` seeds `ERG_DUH_BTEL_OBC_000=01`, `ERG_DUI_BTEL_OBC_STT_000=01`,
`ERG_DUD_BTEL_OBC_PERMANENTPAGE_000=01` from the shipped factory doc):

- `NAC_PCL_OBC_RCT` / `NAC_PCL_OBC_SEED` / `NAC_PCL_SEED_DONE ok=3 fail=0`
  (console-full.log.gz) — seeding worked, read-back verified `hex=01`.
- **0** "Failed to initialize Obc logic parameters" lines;
  `CObcLogic::setHMIforObcPresence()` ran (presence gate PASSED).
- **40 `CObcLogic` lines** in `app-logs/nac-dlt-apps-drive.log` (W88: 0):
  `processDatLiConsoValid/Inst/Trajet`, `processDatLiDistTrajet` (values
  1 / 12800 / 9728 / 16640 / 13312 / 18432 through the app's DAT_LI grammar),
  `handleLogicalInputConsoInvalid`, `notifyHMIForTripInst` →
  `sgnObcNotification` for `ST_OBC_INST`/`ST_OBC_TRIP1`/`ST_OBC_TRIP2`,
  `get()` parameter reads incl. `SObcTrip` structures.
- `NAC_SENSOR_REGISTER conn=5 pid=4603 n=2 … ids=753,754` (nreg 182→184) —
  the ONLY registration of 753/754 in the run (W88 run B: zero). 752, 755 and
  806–811 were already registered by the earlier n=53 batch, so the sensor
  framework forwarded only the unknown ids: direct proof
  `CObcLogic::initObcParam` (subscribe) ran and registered its four lists
  ([752], [754,753,755], [811,810,809], [808,807,806] — static RE,
  DriveApplication sha256 afe6c07b…).
- Mock→app notify channel: 600 notify rounds delivered to conn=5
  (drive_obc_observer.py).

## Honest limits (fail-closed)

- The literal `CObcLogic::notify() - Received Notification for
  ID_INFOS_GEN_ODB…` entry line did NOT appear; the `processDatLi*` lines match
  the `getSigValue()` initial pull (presence path) dispatching to the same
  handlers notify() uses. Claim: CObcLogic initializes, subscribes and
  processes OBC signals; NOT claimed: the notify() entry log line itself.
- Content region still renders 0 nonblack pixels
  (`drive_content_readout.py`: verdict=no-content) — OBC logic executes and
  emits `sgnObcNotification`, but the QML content area stays empty (model /
  panel binding not proven). Sensor ids + logic execution are NOT rendering.
- TabView click probe (real NACI input bursts at the calibrated tab centres
  (1040,670), (1420,670), (670,670); labels verified at y≈657–686 by PNG
  decode): all before/after PNGs byte-identical, delta_vs_open=0. The open
  click at (1352,600) WAS consumed (`sltInputEventConsumed panel =
  DRIVE_3515SkinLogic.qml`), so input reaches the panel; the tabs themselves
  showed no pointer response. DLT shows `INTER_HMI_OBC_CYCLING` /
  `ORD_DRIVE_OBC_TRIP1_RESET`/`TRIP2_RESET` registered as input commands from
  `STEERING_ALL`/`INFO_HDC_COMODO_DROIT` (steering-wheel commodo), consistent
  with the tabs being commodity-driven rather than touch-driven — analysis,
  not a proven claim.
- `tools/drive_content_readout.py` and `tools/drive_obc_observer.py` read the
  console log; the CObcLogic lines live in the DLT export
  (`app-logs/nac-dlt-apps-drive.log`), so both tools report fail-closed
  no-content/indeterminate on this evidence shape. Their output is recorded
  here as-is; the direct greps above are the primary evidence.

## WiFi proxy gate (Objective 2) — static diagnosis + re-own discriminator

See the commit adding `NAC_WIFI_MOCK_REOWN=1` to
`emulator-rt/guest/services.d/41-wifi-mock.sh` and
`tests/test_w89_wifi_mock_reown.py`; runtime result in
`evidence/w89-apps-wifi-reown-2026-12-18-slot7/` (if present) and the W89
report. Static root cause: shipped Qt 5.5.0 `QDBusConnectionPrivate::
watchService()` only `connectSignal()`s a NameOwnerChanged match — it never
queries the current owner — so a `WIFI.MgrService` name owned from boot
(before the app's `CWifiManagerService` ctor) never produces
`serviceRegistered` → `sltServiceRegistered` → `sgnServiceRegistered` →
`getStatus()`. W88 run A: mock owned the name, 0 calls, no
`sltServiceRegistered` DLT line — exactly this gate.
