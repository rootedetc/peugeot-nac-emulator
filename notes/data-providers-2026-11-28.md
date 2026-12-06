# Data providers for the shipped apps — Media / Settings / Climate / Internet

**Lane:** data-services / all-screens (`zeron/falcon-data`) · **Date:** 2026-11-28
**Current owner priority:** climate/AC first (§C), then Media/Settings/Internet.
**Scope:** data only. No QML/firmware edits, no host drawing, no invented
interface signatures. `vehicle_tested=false`, `installable=false`.

Everything below was captured statically from the pinned W4 rootfs
(`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`, read-only). The
runtime proof for the first populating screen is in §F; anything not proven is
listed as a gap, not as progress.

**The one fact that explains most empty screens:** the image ships the factory
telecoding document
`/usr/share/ovip/Si/configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC`
(136 resources, `{"size": "...", "data": "<hex>"}`), but the emulator has no
factory `/Data` persistency partition. The apps read these values through PCL
and get nothing, so every feature flag is unavailable and the panels stay
empty shells. We now write exactly those shipped values through the real PCL
client (§B/§D), and declare the keys that have no factory value without
inventing payloads (§A/§C).

---

## A. Media (G5)

### A.1 What the shipped app actually reads

| Layer | Real owner / contract | Pin |
|---|---|---|
| UI model | `MediaApi` QML plugin → `libMediaHMILib.so.1.0.0` (list controllers M0008 etc.) | `MEDIA_0008SkinLogic.qml` uses `MediaApi.listControllerM0008.model` |
| media business logic | `libMediaAppLogic.so.1.0.0` loads QSF `MediaAppFrameworkService` and calls `IMediaServices` | strings `ServiceAdapter::ServiceAdapter: IMediaServices loaded successful`, QSF `MediaDataService.xml` |
| library / index | **`/usr/bin/mms`** owns `com.contiautomotive.Multimedia` (`mms.service`, `BusName=com.contiautomotive.Multimedia`) and exposes `com.contiautomotive.Multimedia.Plugin.{Core,Instance,Playback,Tracklist,Sync,File,Image,…}` | `mms` strings; `/etc/mms.conf` |
| local library root | `jukebox_path=/media/datastore_rw/jukebox`, DB dir `mms_rw_dir=/var/lib/mms` | `/etc/mms.conf` |
| playback device memory | PCL, key list below | `libMediaAppLogic.so.1.0.0` |

Artifact pins:

| artifact | SHA-256 |
|---|---|
| `usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0` | `6a6a19095602a1960e8f9acdda37f3da408d01acd531e0a87a879a40483019d2` |
| `usr/bin/mms` | `6fc6c39f1369058c36814db4620cd31bc3bbc490ad2610de0ce407e953f54a76` |
| `usr/lib/ovip/AppFwk/Domains/libMediaHMIServiceAdaptor.so` | `522278637ed998c7cf2a7336959fdf99a6bf51d839b82ba968cb4bfdbcdd31b3` |

Show path (unchanged, from `libMediaHMIServiceAdaptor.so`): bus
`com.ovip.interHMI.Communication.MediaHMI`, path
`/com/ovip/interHMI/Communication/MediaHMI`, interface
`com.ovip.interHMI.Communication.MediaHMI`, member `sltOpenMediaScreen()`
(also `sltRequestShowZoneMedia(i,i)`, `sltOpenMediaSecondaryPanel()`).

### A.2 PCL keys the app persists (file offsets in `libMediaAppLogic`)

| offset | key | role |
|---|---|---|
| `0x3dcb74` | `ERG_OVIP_ENT_LAST_CONNECTED_DEVICES` | remembered device list |
| `0x3dcad4` | `ERG_OVIP_ENT_USB_MAPPING` | USB1/USB2 mapping |
| `0x3dca28` | `ERG_OVIP_ENT_DEVS_IDS_MAPPING` | device-id map |
| `0x3dcb20` | `ERG_OVIP_ENT_USB_SERIAL_NUM` | `CConnUSBSerialNums` serial list |
| `0x3dca7c` | `ERG_OVIP_ENT_LOCAL_DEV_PLAYMODE_INFO` | local play mode |
| `0x3dcbcc` | `ERG_OVIP_ENT_REMOTE_DEV_PLAYMODE_INFO` | remote play mode |
| `0x3dcd84` | `ERG_WAVE2_ENT_LAST_USB_SOURCE` | last USB source (`CLastUSBSource`) |
| `0x3dc5f4` | `ERG_PSA_NAC_WAVE2_MEDIA_SEARCH_ENABLED` | search feature |
| `0x3dc660` | `ERG_OVIP_ACS_BTEL_CDC_000` | CD-changer option (telecoding, value `01` in the shipped factory doc) |
| `0x40798c` | `ERG_OIP_MMS_CURRENT_LANGUAGE` | MMS language |
| `0x4079ac` | `ERG_OIP_MMS_SUPPORTED_LANGUAGES` | MMS language list |

Access is through `MediaPersistencyMain` → real `pclKeyReadData` /
`pclKeyGetSize` / `pclKeyWriteData` (imports in the same library).

**Honest gap (G5):** PCL carries *device memory and play mode*, **not the
library**. The track/album/artist list comes from MMS (`Plugin.Tracklist`), and
MMS is not started by any lane today. Therefore no PCL fixture can populate the
Media list, and this lane does not claim one. The shipped factory document has
no value for nine of the ten device-memory keys; we declare them in the RCT so
the app's own read/write path works, but we seed **no** bytes (§E).

**Gap-closing capture (next runtime, not run here):** start the real MMS with a
jukebox tree, then the shipped app, and record the Plugin.Tracklist call list:

```sh
# guest, after app_services (pers_admin_svc is up), before MediaApp:
mkdir -p /media/datastore_rw/jukebox /var/lib/mms
# drop a few real audio files into /media/datastore_rw/jukebox
/bin/env HOME=/home/root XDG_RUNTIME_DIR=/tmp \
  DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \
  /usr/bin/mms >/tmp/nac-mms.log 2>&1 &
dbus-monitor --system "destination='com.contiautomotive.Multimedia'" >/tmp/mms.bus &
# then open the tile:
sh /tmp/nac/nac-tile-apps.sh start media
```
Pass = `com.contiautomotive.Multimedia` owned, `Plugin.Tracklist` answers a
non-empty track list, and `MEDIA_0008SkinLogic` renders rows. If `mms` cannot
index without the Cinemo audio device, the next step is the documented
`media_engine`/`jukebox_path` question — not a UI mock.

---

## B. Settings (G7)

### B.1 Privacy — the pinned PCL key

From `notes/re/nds-map-2026-11-28.md` §“Settings privacy fixture contract”
(static pins in `libSettingsAppLogic.so.1.0.0`,
SHA-256 `9341e47d583a7004975277398f3aefedf1f989d41d91b6cca4a1566c4f2c02b0`):

| item | value |
|---|---|
| resource ID | `ERG_OVIP_PRIVACY_MODE_VALUE` (`0x21f5c`) |
| read | `getPrivacySelectionKey` → `readSingleByteKeyFromPCL`, db id `0`, one byte |
| write | `writePrivacyModeSelectionKey` → `pclKeyWriteData(db=0, key, 0, 0, buf, 1)` |
| UI | `TabPrivacy.qml` compares `SettingsApi.privacyModeTemporary` against `PrivacyMode_Full_Private` / `_Geoloc_Private` / `_No_private` |

**Gap:** the byte→radio-button mapping and the effective PCL namespace were
never captured; the shipped factory document does not carry this key. The
fixture therefore **declares** the key and only writes a byte when the operator
supplies one (`NAC_RT_PCL_PRIVACY_BYTE`). Do not read a default selection as a
proven mapping.

### B.2 Units / language / vehicle configuration

`libSettingsAppLogic` reads the privacy key plus
`ERG_OVIP_DAT_DG_LUM_MANAGEMENT`, `ERG_OVIP_EIO_BTEL_PERSO_CFG_000`,
`ERG_OVIP_COMBINE_PERSO_FIELD_P1/P2`, `ERG_OVIP_WAIT_TIME`,
`ERG_OVIP_CHANGE_THEME_TOMEOUT`, `ERG_DSH_BTEL_AMBIANCE_DEFAULT_000`,
`ERG_OVIP_DBZ_BTEL_ATT_DG_ECRAN_SECOND_000`,
`ERG_OVIP_ELI_BTEL_PRIVACY_MODE_CFG_000_1`. **None** of these is in the shipped
factory telecoding document, so the fixture declares them in the RCT and seeds
**no** values (privacy only when the operator supplies the byte).

The language-availability / theme / ambiance / luminosity telecoding keys are
read by the **UIFwk master** and `DispMgrDaemon` at process start, not by the
Settings app. A post-master seeder would be too late, so this lane leaves them
out and records the gap: a pre-master seeder (or the real factory
resource-install) is required.

Profile backend (unchanged): `IProfileManagementService` /
`com.ovip.afw.ProfileManagement`; `libNacProfileMock.so` already owns that name.

---

## C. Climate (G4) — priority lane (owner 2026-11-28)

### C.1 Entry point (pinned, shipped)

| item | value | source |
|---|---|---|
| unit | `ovip-sys-veh-climate.service` → `/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication -platform wayland` | unit file |
| owned bus name | `com.ovip.hmi.ClimateService` (the only name passed to `QDBusConnection::registerService`) | `ClimateHMIServiceStub::createAdaptor`, `libClimateHMIServiceAdaptor.so` |
| interface / activation alias | `com.ovip.hmi.ClimateHMIService` (interface name; activation alias in `com.ovip.interHMI.Communication.ClimateHMI.service` — never an owned bus name) | adaptor introspection XML + system-services file |
| object / method | `/OClimateHMIService`, `com.ovip.hmi.ClimateHMIService.sltShowClimateScreen(i purpose)` (NoReply) | adaptor introspection XML |
| sibling data interface | `sgnClimateDataNotification(i, s)`, `getStructuredata() -> (bbbbssssssssssssssssssssbii)`, programming methods | same XML |
| thermal IPC | `QSharedMemory`/`QSystemSemaphore` keys `com.continental.thermal.shm` / `com.continental.thermal.sem` (not D-Bus) | adaptor + `libClimateHMILib` imports |
| air quality | ClimateApplication **exports** `com.vehicle.airq` at `/AirQualityInternetVariableSetter` (`setAirQualityParameters(i,i)` and `(i,s)`, NoReply) | embedded XML at file offset `0xa6afe` |
| temperature unit | master `com.ovip.afw.HmiAfwk.SettingsInterface` (`getTemperatureUnit`, `sgnTemperatureUnit`) | RE-STATUSLINE §2/§4 |

The AC screen is **not on the HD/WHD carousel** (the sixth tile is Vehicle/Drive;
the DS layout swaps Settings for Climate behind `prClimateButtonVisibility`).
The stock entry point above is therefore the way to open it:

```sh
# guest, after the climate app is up (systemd unit or the tile launcher):
dbus-send --system --type=method_call \
  --dest=com.ovip.hmi.ClimateService /OClimateHMIService \
  com.ovip.hmi.ClimateHMIService.sltShowClimateScreen int32:0
```

**For the physical-button window (other lane):** call exactly that method with
`purpose=0` on the system bus; `0` is the normal-open purpose used by the
emulator's domain-show path (`tools/nac-tile-apps.sh climate`). Use the owned
destination `com.ovip.hmi.ClimateService`; `com.ovip.hmi.ClimateHMIService` is
the interface/method prefix, not a second bus name
(`notes/re/climate-service-ownership-2026-12-06.md`). If the app is not running,
start `ovip-sys-veh-climate.service` (or `nac-tile-apps.sh start climate`) first.
`com.vehicle.airq` must be left to the app — pre-owning it makes the app log
“com.vehicle.airq is already running”.

### C.2 Data plane (captured, not invented)

`ClimateApplication` imports **no `pcl*` symbol** and no `QDBusMessage` factory:
its vehicle data plane is the shipped **SensorFramework**
(`SensorFwkServiceProxy::registerFor(QList<int>&)` /
`newSignalNotification(QList<SSignal>)`, `SSignal = (id, unused, byte[])`),
the same plane the W2 vehicle mock already serves. The thermal
`com.continental.thermal.shm/sem` pair is the app's in-process shared-memory
hand-off between its logic and QML side, not a D-Bus peer.

Static pins from the app's exported business-app methods (file offsets in
`ClimateApplication`, SHA-256 `c53c7bce…3780`):

| owner | ids (static) | note |
|---|---|---|
| `CTemperatureFunctionLogic` | `407, 431, 634, 645, 646, 647, 650, 654, 655, 656` | setpoint/level notifications (`mBsiTempValue` 0..19; model `ClimateTemperature(value=20.5, min=0, max=100, step=0.5, type=off)`) |
| `CAirQualityLogic` | `637, 639` | exterior AQI / clean-cabin |
| other business apps (airflow, AC, auto, AQS, recycle, rear, monozone, typing, programming) | captured at runtime from `NAC_MOCK_VEHICLE_REGISTER` | see the witness evidence |

The shipped QML reads `ClimateApi.frontLeftTemperature.temperatureType`:
`TemperatureType_Off` shows blank, `Low`/`High` show the end labels, and the
float type shows `temperatureInteger` + `temperatureDecimal`. The model starts
`type=off`, which is why a screen with no vehicle signals looks empty even
though it renders.

### C.3 What is implemented

* `tools/climate_witness.py` — one-boot witness: wait for the carousel, run
  `nac-tile-apps.sh start climate` (launch + stock show), capture the climate
  stream, the sensor registrations/calls and the app's D-Bus calls.
* `emulator-rt/guest/nac-tile-apps.sh` — `climate` target (default port 5562,
  `NAC_RT_TILE_CLIMATE_PORT` overrides it for parallel lanes), Wave2 QML env
  like Drive, LUC unit `ovip-sys-veh-climate.service`, bounded 45 s service
  wait (`NAC_TILE_CLIMATE_WAIT_SECS`) so evidence commands are not serialized
  behind a 240 s block.
* `emulator-rt/guest-src/nac_mock_vehicle.c` — extra signal slots raised to 128
  so one `NAC_MOCK_VEHICLE_SIGNALS` line can carry the whole captured climate
  set; `NAC_MOCK_VEHICLE_DEFAULT=1` makes every registered-but-unmodelled id
  report a plausible byte (10 for 600..699 = mid climate level, 1 otherwise;
  explicit `NAC_MOCK_VEHICLE_SIGNALS` entries always win). `SIGNALS`,
  `VERBOSE` and `DEFAULT` are forwarded by `tools/qemu_rt3.py`.
* `tests/test_climate_contract.py` — 10 offline pins (entry point, both service
  names, SHM keys, airq ownership, sensor path, no PCL, launcher/witness).

### C.4 Runtime proof command

```sh
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-11-28/run1 --secs 600
```

Markers: `NAC_TILE_APP_LAUNCH tile=climate`,
`NAC_TILE_APP_BROKER bus=com.ovip.hmi.ClimateHMIService`,
`NAC_TILE_APP_SHOW tile=climate via=domain … sltShowClimateScreen`,
`NAC_MOCK_VEHICLE_REGISTER … ids=…`, `NAC_DBUS_CALL …` and the captured
`01-climate.png/.ppm`.

The witness already sets `NAC_MOCK_VEHICLE_DEFAULT=1`, so the climate signals
return plausible bytes without a second run. To pin exact ids instead:

```sh
NAC_MOCK_VEHICLE_SIGNALS='654=12,655=12,634=4,...' \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-11-28/run2 --secs 600
```

Value semantics are only claimed where the app's own log confirms them; the
rest are labelled plausible mock inputs, not a CAN contract.

**LUC note:** ClimateApp is `LastContextStart=yes`; its HMI (and the
`ClimateHMIService` adaptor it loads through QSF) is created from
`CClimateAppLogicMain::onStartApplication()`, which the master triggers with
its LUC show. The launcher therefore drives the master's `sltLUCEnable` +
the stock LUC registration for `luc@ovip-sys-veh-climate.service` before
waiting for the domain name; do not wait for the domain service first.

### C.5 Verified runtime state (runs 2026-11-28 run1–run3) — AC still not open

This section is the honest state after four boots. It supersedes any earlier
"run1 opened the carousel" wording: the carousel frame was never the AC screen.

**Fixed and proven.**
* The master's Last User Context now names this unit. `NAC_RT_SEED_HMI_LUC_UNIT`
  = `ovip-sys-veh-climate` writes `luc@ovip-sys-veh-climate.service` into
  `…/hmi-ovip-luc-application.txt`; read back from the guest in run2.
* The stock broker accepts the climate app unit before launch:
  `NAC_TILE_SLT_MSA tile=climate unit=ovip-sys-veh-climate.service tag=pre1..pre10
  reply=ok`, plus the post-launch re-arm (`NAC_TILE_LUC_REARM`,
  `NAC_TILE_MASTER_LUC_ENABLE reply=method return`).
* The app itself starts and registers: `REGREPLY SENT … onRegisterApplication`
  (AEC), `NAC_MOCK_VEHICLE_REGISTER ids=482,646,650,653,654,655,656,
  718,719,720,741`, seven `NAC_HMI_TRACE register prScreenID_*`, and its stream
  bridge connects (`NAC_RT_STREAM_CONNECTED=10.0.2.2:5662`).
* PCL writes work through the real client (`pclKeyWriteData` returns the byte
  count, so success is `rc>0`): run2 read back `hex=01` / `hex=0b01` for all
  nine internet factory values.

**Still blocking.** No kept run has printed an ownership answer for
`com.ovip.hmi.ClimateService` (or the alias), so the shipped
`/OClimateHMIService.sltShowClimateScreen(0)` has never been observed to land and
no AC frame exists. The 2026-12-06 launcher fix now waits on and addresses the
owned name; the next run prints both answers
(`notes/re/climate-service-ownership-2026-12-06.md` §3.5–§6).
`NAC_TILE_APP_TIMEOUT` (run3) and `NAC_TILE_APP_DIED` (run2) are two
different observations of the same miss:

| run | launch → marker | marker | meaning |
|---|---|---|---|
| 2 | ~60 s | `NAC_TILE_APP_DIED` | `wait_owner` fast-fail: the binary was absent from `/proc/*/comm` for ≥60 s, i.e. the process really left |
| 3 | 150 s | `NAC_TILE_APP_TIMEOUT` | the process stayed alive for the whole window (fast-fail never fired) and still did not take the name |

The only launcher difference between 2 and 3 is that run3 runs the app inside
`nac-fake-unit.sh ovip-sys-veh-climate.service`, so `sd_pid_get_unit()` resolves
the unit whose RCT the boot fixture writes (`libDiagnosisService` inits PCL from
it). That is the likely reason for the lifetime change; it is recorded as an
observation, not a proven cause.

**Evidence gap (now fixed in the harness).** In runs 1–3 the app's own log never
reached the evidence: the launch subshell kept the console's stdout open, so
the interactive shell never returned from `start climate` and every queued
diagnostic died behind it. The launch subshell now redirects to `/dev/null`,
writes its exit report to `/tmp/nac-tile-exit.log`, and the witness backgrounds
the launcher (`>/tmp/nac-tile-start.log`) so probes actually run.

**Static findings for the next attempt.**
* `QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave2` is a dead string: no `Wave2` (or
  `Wave1`) directory exists in the rootfs or in `ui-app-data-resource.tar.gz`,
  and no climate QML imports it. Drive uses the same nonexistent path and
  renders, so it is not the cause. Do not "fix" it by editing QML.
* The primary AC screen `CLIMATE_0062SkinLogic.qml` imports only `QtQuick`,
  `QtQuick.Layouts`, `UiKit`, `ClimateApi` — all present in
  `/usr/lib/qt5/qml`.
* `import ClimateGroup` appears in 10 *group* screens (heated seats, Z5 clean
  cabin, climate logic). That type is registered only by
  `/usr/lib/ovip/GroupsPlugins/libClimateApplicationGroupPlugin.so`, and
  `NAC_RT_GROUP_PLUGINS=internal` bind-mounts a filtered directory over
  `/usr/lib/ovip/GroupsPlugins` that keeps only the InternalApplication plugin.
  So those group screens cannot load in this lane. It is a real gap, but the
  primary screen does not import it, so it does not explain the missing
  adaptor; staging the plugin (master-safe, after the master's own plugin load)
  is a candidate for filling the group seats/air-quality widgets later.
* QML lives under `/media/datastore/ui/HMIApplications/Vehicle/ClimateHMILib/qml/`,
  not under `/usr/lib/qt5/qml`.

### C.6 Acceptance target — the owner's real-unit photos

Reference: `evidence/reference-real-ui-2026-11-28/04-climate.jpeg` and
`05-climate2.jpeg` (owner's car; `vehicle_tested=false`). The AC screen shows:

| region | real unit |
|---|---|
| centre, upper | fan `+` / fan icon / fan `−` (airflow by increment) |
| centre, lower | setpoint `20.5` with up/down steppers |
| right column | three seat-heat buttons (driver, both, passenger) |
| bottom bar | tabs `OPTIONS` / `A/C` / `AUTO` (the app's own QML) |
| status line | left band `20.5` + fan icon, right band clock `18:57`, `20.5`, `AUTO`, phone/battery |

What that means for this lane:

1. **The status line is not the app.** The bands are the master's; the app's
   own stream is the centre surface only. Measured on the run2/run3 mirror
   frames the band signature is `left=2100 centre=4081 right=0 bottom=3281
   top=0` (the tiles, not the sidebars), so an AC frame is expected to differ
   from that signature in the centre and bottom. A status-line capture with
   `20.5` in the left band is a separate (B4) deliverable, not part of the AC
   frame; `climate_witness.py` now prints the band counts with every snapshot
   so the two can be compared honestly.
2. **Every control in the layout is gated by a vehicle-configuration signal**,
   not by PCL telecoding. The shipped QML reads `ClimateApi.featurePresence.*`,
   and the app fills it from sensor signals:
   `ST_CLIM_AIRFLOW_BY_INC_CFG` (fan +/− and the setpoint stepper),
   `ST_CLIM_AIRFLOW_BY_LEVEL_CFG`, `ST_CLIM_AC_MAX_CFG`,
   `INFO_CLIM_HEATED_SEAT_CFG` (the three seat buttons),
   `INFO_CLIM_STATUSLINE_CFG`, `INFO_CLIM_OFF_BUTTON_CFG_*`, plus
   `ST_CLIM_ACMAX` / `ST_CLIM_AIRFLOW_LEVEL` / `ST_CLIM_AIRFLOW_DIRECTION_*`.
   With those flags absent the screen renders its shell and the controls stay
   hidden — the same failure mode as the Internet panel. The signal ids come
   from the app's own `SensorFwkServiceProxy::registerFor` list captured at
   runtime (`482,646,650,653,654,655,656,718,719,720,741`); which id is which
   flag must be read from the app's log/model, never assumed.
3. `ClimateApi.frontLeftTemperature.temperatureType` starts `Off`, which blanks
   the setpoint even when the frame is otherwise correct.

### C.7 Feature map — what the AC layout depends on, and what is not yet proven

Two mechanisms feed `ClimateApi.featurePresence.*`, and they must not be
conflated:

* **Telecoding (PCL)**. The factory document carries no climate key, but the
  unit ships its build registry:
  `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`. It defines 49
  climate resources with byte sizes and a shipped default of **`00` (absent)**
  for every one of them — `ERG_OVIP_DFZ_BTEL_AIRFLOW_BY_INC_000`,
  `ERG_OVIP_DFQ_BTEL_AIRFLOW_BY_LEVEL_000`, `ERG_OVIP_DFY_BTEL_CLIM_AUTO_000`,
  `ERG_OVIP_EO5_BTEL_CLIM_HEATED_SEAT_CFG_000_1`,
  `ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000`,
  `ERG_OVIP_E8M_BTEL_CLIM_OFF_BUTTON_000`,
  `ERG_OVIP_DFW_BTEL_AIRFLOW_DIR_ADJUST_000`,
  `ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001`, … The climate RCT now declares
  exactly those keys with those sizes and defaults (`registry_defaults()` in
  `tools/pcl_fixture_spec.py`). **What is missing is the "present" encoding**:
  the owner's car has the AC screen, so its unit carries non-zero codes, but
  no shipped document says what value means present. Any non-zero byte we
  write is an invented value and must be labelled as such.

  **Emulator fixture choice (not the car's coding).** For the emulator the
  climate RCT sets `01` on ten single-byte keys whose features the owner's
  photos show — `DFZ_BTEL_AIRFLOW_BY_INC_000`, `DFQ_BTEL_AIRFLOW_BY_LEVEL_000`,
  `DFY_BTEL_CLIM_AUTO_000`, `D8Z_BTEL_ATT_DG_PRES_CLIM_AR_000`,
  `EO5_BTEL_CLIM_HEATED_SEAT_CFG_000_1`, `E85_BTEL_CLIM_STATUSLINE_000`,
  `E8M_BTEL_CLIM_OFF_BUTTON_000`, `DFW_BTEL_AIRFLOW_DIR_ADJUST_000`,
  `DBD_BTEL_ATT_DG_TYPE_CLIM_001`, `DG5_BTEL_CLIM_ACTIVATION_000` — and leaves
  `00` on everything the photos do not show (rear, mono, energy saver,
  ioniser/clean cabin, fragrance, precondition timers, recall info, the two
  multi-byte calibration blobs). `A/C` has no telecoding key in this registry
  at all, so that flag can only come from the signal plane. These `01`s are an
  assumption about the encoding; they are **not** values read from the owner's
  car and must never be reported as such. `CLIMATE_FIXTURE_PRESENT` in
  `tools/pcl_fixture_spec.py` is the single place that defines them.
* **Vehicle signals**. The app also processes `ST_CLIM_*_CFG` /
  `INFO_CLIM_*_CFG` signals, which is where `featurePresence` is updated from
  at runtime.

`tools/climate_signal_map.py` prints the mapping and the measurement plan:

| QML flag | telecoding key (shipped) | size | shipped default | signal name | name in app | id |
|---|---|---|---|---|---|---|
| airflowByLevelByIncDec | ERG_OVIP_DFZ_BTEL_AIRFLOW_BY_INC_000 | 1 | 00 | ST_CLIM_AIRFLOW_BY_INC_CFG | yes | unproven |
| airFlowLevel0 | - | - | - | ST_CLIM_AIRFLOW_LEVEL | yes | unproven |
| autoMode | ERG_OVIP_DFY_BTEL_CLIM_AUTO_000 | 1 | 00 | ST_CLIM_AUTO_CFG | yes | unproven |
| airConditioning | - | - | - | ST_CLIM_AIR_CONDITIONING | yes | unproven |
| cleanCabin | ERG_OVIP_E83_BTEL_CLIM_IONISOR_CFGS_000 | 1 | 00 | INFO_AirQuality_CFG | yes | unproven |
| airRecycling | ERG_OVIP_D8Z_BTEL_ATT_DG_PRES_CLIM_AR_000 | 1 | 00 | ST_CLIM_AIR_RECYCLING_CFG | yes | unproven |
| maxAirConditioning | - | - | - | ST_CLIM_AC_MAX_CFG | yes | unproven |
| typingMode | - | - | - | ST_CLIM_TYPING_CFG | yes | unproven |
| rearOnMode | - | - | - | ST_CLIM_REAR_ONOFF_CFG | yes | unproven |
| rearLock | - | - | - | ST_CLIM_REAR_LOCK_CFG | yes | unproven |
| monoMode | - | - | - | ST_CLIM_MONO_CFG | yes | unproven |
| energySaver | - | - | - | ST_CLIM_ENERGY_SAVER_CFG | yes | unproven |
| climateProgrammingEnabled | ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000 | 1 | 00 | ST_CLIM_ACTIVATION_ENABLE | yes | unproven |
| heatedSeat | ERG_OVIP_EO5_BTEL_CLIM_HEATED_SEAT_CFG_000_1 | 1 | 00 | INFO_CLIM_HEATED_SEAT_CFG | yes | unproven |
| statusline | ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000 | 1 | 00 | INFO_CLIM_STATUSLINE_CFG | yes | unproven |
| offButton | ERG_OVIP_E8M_BTEL_CLIM_OFF_BUTTON_000 | 1 | 00 | INFO_CLIM_OFF_BUTTON_CFG_PRESENT | yes | unproven |
| airflowDirectionAdjust | ERG_OVIP_DFW_BTEL_AIRFLOW_DIR_ADJUST_000 | 1 | 00 | ST_CLIM_AIRFLOW_DIRECTION_ADJUST_CFG | yes | unproven |
| zoneType | ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001 | 1 | 00 | ST_CLIM_DIST_CFG | yes | unproven |

The **id column is unproven on purpose**. The mapping is measured, not
guessed: `--signals` publishes a distinct value per registered id and the app
logs `Received signal <NAME> with value: N` (DTL), so the value identifies the
id. The telecoding-key column is matched by name against the QML flag; the
app's DLT log is the only thing that can promote a row to proven.


### C.8 Run log 2026-11-28/29 — five boots, still no AC frame

| run | result | what it proved |
|---|---|---|
| run1 | carousel + launch, `NAC_TILE_APP_TIMEOUT` | app starts, no domain; the `6181`-px "frame" was the app bridge mirroring the root |
| run2 | LUC context ok, 10/10 `sltMainScreenActive reply=ok`, `NAC_TILE_APP_DIED` (60 s fast-fail) | boot-time LUC unit is what the master needs; the process left within a minute |
| run3 | `NAC_TILE_APP_TIMEOUT` (process alive 2x150 s), no domain | same binary alive without the fake-unit cgroup; PCL unit resolution changes lifetime |
| run5 | app registered **24 ids** and looped ~3526 `setSignals` (mock dropped them), no domain, probes starved | the sensor write path must be a real data plane; the console flood hides everything |
| run6 | clean entry (996 B), 24-id registration captured, **no app frames**, no domain | entry-line cap is ~1024 B; the guest shell stops consuming `extra.cmd` after the tile start |

Still open (morning):
1. The guest shell stops reading `extra.cmd` after the tile start, so no probe
   (and no DLT grep) executes. Next step is to move the diagnostics off the
   console: have the launcher/witness write the probe results into the app
   stream or a file the host can read, rather than typing them.
2. run6 produced no climate stream frames at all; run5's mirror proved the
   bridge connects. Compare `NAC_RT_STREAM_CONNECTED` between the two runs.
3. `setSignals` is now stored by the mock (real state, reply unchanged), but the
   log line is verbose-gated; either log it unconditionally with a count, or
   expose the stored values through `getSignals` and watch the app's reaction.

Walk-up command (unchanged; run it only when the gate is held):

```sh
cd <worktree> && NAC_RT_DLT=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_SEED_RCT_FACTORY=1 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-11-28/run7 --secs 900 \
  --luc-unit ovip-sys-veh-climate
```


## D. Internet (G6) — first provider that can fill a real panel

### D.1 Pinned data interfaces

| item | value | source |
|---|---|---|
| data service | bus `com.ovip.hmi.internet.InternetDataService`, path `/com/ovip/hmi/internet/InternetDataService`, interface `com.ovip.hmi.internet.InternetDataService.IInternetDBusServer` | `libInternetDataServiceAdaptorPlugin.so` introspection XML |
| signals | `sgnWiFiAvailabilityChanged(b)`, `sgnWiFiStateChanged(i)`, `sgnWiFiSignalStrengthChanged(i)` | same |
| method | `sltRequestUpdateInformations()` NoReply | same |
| show | `com.ovip.interHMI.Communication.InternetHMI` / `libInternetHMILib.so.1.0.0` | `InternetApplication` |
| wifi manager dependency | `com.contiautomotive.WIFI.MgrService` must exist before the app creates its HMI objects (`Error creating CWifiAppLogicMain, returned NULL` otherwise) | `nac_wifi_mock.c` header + REAL-APPS |
| feature flags | `InternetApi.features.*.available` in `INTERNET_0006SkinLogic.qml`; each maps to a PCL telecoding read (`CWifiPersistenceClient::read*State()`) | `InternetApplication` (`16dafe78…49a1`), `libInternetHMILib` (`d44c4558…0a45`) |

The primary panel `INTERNET_0006SkinLogic.qml` is a TabView whose content is
100 % gated by `features.{carPlay,internetBrowser,mirrorLink,androidAuto,baidu,
hybrid,tripComputer,fragrance,multiDrive,idvr,ioniser,precondition,ecoCoaching}
.available`. With no telecoding every flag is false — that is exactly the empty
4316-px frame in `evidence/w6-app-lucshow-6`.

### D.2 Keys seeded from the shipped factory document

All values below are taken byte-for-byte from the shipped
`configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC`
(no invented payloads):

| key (offset in `InternetApplication`) | factory value | effect |
|---|---|---|
| `ERG_DUU_BTEL_HW_WIFI_000` (`0xc375c`) | `01` | wifi module present |
| `ERG_E2R_BTEL_OPTION_WIFI_000` (`0xc3778`) | `01` | wifi option present |
| `ERG_DTU_BTEL_CONNECT_WIFI_CLI_000` (`0xc385c`) | `01` | wifi client |
| `ERG_DTW_BTEL_CONNECT_WIFI_AP_000` (`0xc395c`) | `01` | wifi access point |
| `ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000` | `01` | MirrorLink |
| `ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000` | `01` | internet browser |
| `ERG_OVIP_EHT_BTEL_CONF_WEB_PORTAL_001` | `01` | web portal |
| `ERG_OVIP_D2E_BTEL_ATT_DG_CONF_INTERNET_001` | `0b01` | internet configuration |
| `ERG_DUH_BTEL_OBC_000` | `01` | trip computer (My Apps tab) |

Keys the app also reads but the factory document does **not** carry are left
unset (CarPlay `ERG_OVIP_DZR_…`, Android Auto `ERG_OVIP_EEN_…`, Baidu,
hybrid/fragrance/ioniser/idvr/eco) — their availability stays false, and that
is correct for a unit provisioned with this document. MirrorLink + Web Browser
+ the wifi screens are the ones that light up.

Runtime dependency for the wifi screens: the already-written
`com.contiautomotive.WIFI.MgrService` owner (`nac_wifi_mock.c`) and, optionally,
the real `connmand`. The data service interface itself is owned by the shipped
InternetApplication, so no new D-Bus owner is added.

---

## E. What this lane implemented

| file | role |
|---|---|
| `emulator-rt/guest-src/nac_pcl_seed.c` | `libNacPclSeed.so`: writes `KEY<TAB>hex` lines with the real `pclKeyWriteData(0,key,0,0,buf,len)` after `pclInitLibrary(app,0)`, then reads every key back (`pclKeyGetSize`/`pclKeyReadData`) and logs it |
| `emulator-rt/guest-src/build_pcl_seed.sh` | `-nostdlib` build against the guest `libpersistence_client_library.so.7` + libc |
| `tools/prepare_rt.py` | builds `libNacPclSeed.so` in every normal runtime build |
| `tools/make_rct_fixture.py` | new `--from-json DOC` / `--data KEY=HEX`: declare shipped factory resources (212-byte `PersistenceConfigurationKey_s` rows) with the exact payload size |
| `tools/pcl_fixture_spec.py` | per-unit contract tables + generator for `rct-factory-<tag>.itz` and `pcl-<tag>.txt` |
| `emulator-rt/guest/assets/rct-factory-{internet,settings,media}.itz` | generated RCT fixtures (data only) |
| `emulator-rt/guest/assets/pcl-{internet,settings,media}.txt` | generated value lists (internet 9 factory values; settings/media declared only) |
| `emulator-rt/guest/services.d/17-pcl-fixture.sh` | opt-in hook: waits for `pers_admin_svc`, runs the seeder per unit, appends the optional privacy byte |
| `emulator-rt/guest/hmi-start.sh` | `NAC_RT_SEED_RCT_FACTORY=1` seeds `rct-factory-<tag>.itz` for internet/settings/media |
| `tests/test_pcl_fixture_spec.py` | 10 offline tests: every payload equals the shipped document, RCT row header/`responsible`/size, no invented media/climate/privacy values, seeder/build/hook contract |
| `tools/climate_witness.py` | one-boot AC witness (launch + stock show + frame + call lists) |
| `tests/test_climate_contract.py` | 10 offline climate pins (entry point, service names, SHM keys, airq, sensor path, no PCL) |

Deviation to be explicit about: the factory document is declared for the
`shared` application in the car; the emulator fixture declares the same bytes
in each unit's **local** RCT (the PCL client searches the unit's own table).
The resource IDs and payloads are unchanged; only the storage class
(`shared` → local) differs, because the shared-public DB path
(`/Data/mnt-wt/shared/public` + per-app `shared_public` symlink) is not
established in the diagnostic lane.

### Markers

```
NAC_RCT_SEED units=...
NAC_PCL_FIXTURE_PERSADMIN wait=Ns
NAC_PCL_FIXTURE_START unit=... tag=... file=...
NAC_PCL_SEED_INIT app=... rc=0
NAC_PCL_SEED_WRITE app=... key=... len=N rc=0
NAC_PCL_SEED_READ key=... len=N hex=...
NAC_PCL_SEED_DONE app=... ok=N fail=0
NAC_PCL_FIXTURE_END unit=...
NAC_PCL_FIXTURE_DONE apps=...
```

### Offline tests

```sh
python3 tools/pcl_fixture_spec.py
python3 -m unittest tests.test_pcl_fixture_spec -v
sh emulator-rt/guest-src/build_pcl_seed.sh
```

---

## F. Runtime proof — first populating screen

Command (one gated boot, Apps tile = shipped `InternetApplication`; the tile
open path is the one proven in `evidence/runtime-2026-11-28/apps-smp1-d`):

```sh
NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi NAC_RT_SYSTEMD_SHIM=1 \
NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 NAC_RT_FAKE_UNITS=1 \
NAC_RT_SEED_HMI_LUC=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 \
NAC_RT_APP_SERVICES=1 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 \
NAC_RT_TILE_LUC_SET_APP=1 NAC_RT_STAT_SPY=1 NAC_RT_DBUS_WATCH=1 \
NAC_RT_PCL_FIXTURE=1 NAC_RT_DLT=1 \
NAC_TILE_HOST_HOME=0 SIX_TILES=apps \
SIX_EVIDENCE=evidence/data-2026-11-28/apps-pcl-1 \
SIX_APP_WAIT=240 SIX_DEADLINE=900 SIX_TILE_RETRIES=0 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Acceptance for this data step: `NAC_PCL_SEED_DONE … ok=9 fail=0`, no
`pclKeyWriteData … -1001`, and the captured app frame shows the Connected Apps
tab with MirrorLink/Web Browser tiles (pixel count clearly above the 4316-px
empty-panel baseline). HOME is tracked separately (strict witness) and is not
claimed here.

Result of this lane's run: see `evidence/data-2026-11-28/` (labelled there).
