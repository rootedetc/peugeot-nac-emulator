# W2 — mock vehicle/status services, clock data, and the remaining status-line provider gap

Status: **clock/date data path is live; status-bar text is still not painted.**
`vehicle_tested=false`, `installable=false`, mock data only. No shipped QML or
binary is patched and the emulator draws no UI.

The mock owns the real sensor-framework names and feeds the real processes. In
the final boot (`evidence/m2-vehicle/run5/`) CarInfo reports a valid
`DateTimeStatus=1` and the clock is advancing, but the stock sidebar groups stay
empty because `org.ovip.uifwk` still does not expose
`/com/ovip/afw/HmiAfwk/SettingsInterface` / `InternalAppInterface`. That provider
registration is now W1's workstream; W2 does not claim clock/temperature pixels.

---

## 1. Interfaces implemented / inventoried

### 1.1 `com.contiautomotive.carinfo` — CarInfo (real provider)

| Item | Value |
|---|---|
| process | `/usr/bin/CarInfo` (`ovip-core-ssw-carinfo.service`, `ExecStart=/usr/bin/CarInfo`) |
| bus name | `com.contiautomotive.carinfo` |
| objects | `/com/contiautomotive/carinfo/DateTime`, `/com/contiautomotive/carinfo/Odometer`, `/ShutdownClient` |
| interfaces | `com.contiautomotive.carinfo.DateTime`, `com.contiautomotive.carinfo.Odometer` |
| QSF services | `DateTimeService` → `libAfwDateTimeService.so`, iface `com.ovip.afw.carinfo.DateTime`, `c_busname=com.contiautomotive.carinfo`, `c_bustype=dbus_system`; `OdometerService` → `com.ovip.afw.carinfo.Odometer` |
| DateTime methods | `SetTime(@(qyyyyy))`, `SetDisplayFormat(@(yyy))`, `SetGpsSynchro`, `SetTimeZone(@(nn))`, `GetDisplayFormat`, `GetGPSynchro`, `GetTimezone`, `GetDateTimeStatus`, `ResetToDefaultValues`, `CompleteDateTimeSettings(a{sv})` |
| DateTime signals | `SystemTimeUpdated`, `TimeFormatUpdated`, `DateFormatUpdated`, `DisplayTypeUpdated`, `GPSTimeSynchronized`, `TimeZoneUpdated`, `DateTimeStatusUpdated` |
| data source | `SensorProxy` consumes the BSI clock report signals (year/month/day/hour/minute) and the BSI date-time status; GPS is optional. `CDateTimeServiceImpl::getDateTimeStatus` returns the cached `DateTimeStatusUpdated` byte. |

The status-line time group (`libInternalApplicationGroupPlugin.so`, `TimeGroup`)
uses `ASN_getDateTime()` for the value and
`IDateTimeService::getDateTimeStatus()` for availability. The QML is
`SETTINGS_0001_Group_TimeLogic_WHD.qml`
(`visible: timeGroup.isTimeAvalaible`, `text: hours + ":" + minutes`).

Verified from CarInfo's `SensorProxy` handlers (`0x30660/0x308c4/0x30b60/0x30e34`)
and the status reducer at `0x304d8`: the year/month/day/hour/minute reports
update DateTimeMgr and produce a status in `{1,2,3}`; any non-zero status makes
`isTimeAvalaible` true. Without those signals the status stays 0 and the clock
group is hidden.

### 1.2 Sensor framework — the real vehicle/CAN data plane

| Item | Value |
|---|---|
| real provider | `/usr/bin/SensorFramework` (`ovip-core-ssw-sensorframework.service`) |
| activation names | `com.contiautomotive.sensor`; `com.contiautomotive.SensorDiag` (same unit) |
| D-Bus object | `/com/contiautomotive/sensor` |
| server interface | `com.contiautomotive.sensor.ISensorServer` |
| methods | `getSignals(ai) -> a(iiay)`, `setSignals(a(iiay))`, `getHistory(i) -> a(iiay)`, `registerFor(ai)`, `unRegisterFor(ai)`, `getSensorInfo(i) -> (iiiiqi)`, `getSensorList(i) -> ai`, `getDrivingState() -> y`, `getCanVersion() -> u`, `getControllerList() -> ai` |
| signals | **`newSignalNotification(a(iiay))`**, `sensorStateChanged(i,i)`, `drivingStateChanged(y)` |
| signal tuple | `(int32 signalId, int32 unused, byte array)`; the shipped 1-byte signals carry one byte |
| connection interface | `com.contiautomotive.sensor.ISensorConnection`: `getSockAddress() -> s`, `getGNSSockAddress() -> (@(ss))`, `getSNSSockAddress() -> (@(ss))` |
| peer bus | clients call `getSockAddress`, then `QDBusConnection::connectToPeer(address)` (verified in `libAfwSensorFwService.so` `SensorPrivate::connectToServer`) and use `SensorFwkDBusClient` for `newSignalNotification`/`registerFor` |
| AFW client | QSF `SensorFwService` → `libAfwSensorFwService.so`, iface `com.ovip.afw.SensorFramework.SensorServer`, `c_busname=com.contiautomotive.sensor`, `c_bustype=dbus_system`; D-Bus fallback bus/path `com.contiautomotive.sensorserver` / `/com/contiautomotive/sensorserver` |
| consumers | `UIFwkMasterProcess` (`CSensorFwkProxy`: units/language/clock/back-panel/privacy and ext temp), `CarInfo` (`SensorProxy`: BSI clock/date-time/status and `SIG_ID_KM_TOTAL`), Drive/Climate via `SensorFwkService` |

Verified signal ids used by the real master (`CSensorFwkProxy::onNewSensorSignals`
@0x3777b234):

| id | consumer field | mock value |
|---|---|---|
| 405 (0x195) | exterior temperature filtered, raw half-degree +40 °C offset (corrected 2026-12-06; the master computes `(raw-80)*5` tenths) | 117 = 18.5 °C |
| 571–577 | units/language availability, vehicle language, distance/consumption/volume/temp unit, ambiance | 0x1f, then 0 (Celsius, km) |
| 734 | time format (24 h) | 0 |
| 735 | year (2-digit) | 26 |
| 736 | clock display type | 0 |
| 737 | month | 11 |
| 738 | day | 24 |
| 739 | hour | advancing |
| 740 | minute | advancing |
| 474 | back panel / dark mode | 0 |
| 555 | privacy mode config | 0 |
| 668 | privacy mode value | 0 |

CarInfo registered `404,480` (odometer/GNSS path) and
`735,737,738,739,740,734,736` on the peer. The master registered all 18 ids
`571..577,405,734..740,474,555,668`.

### 1.3 `com.ovip.afw.HmiAfwk.SettingsInterface` — master (org.ovip.uifwk)

| Item | Value |
|---|---|
| process | `/usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` |
| bus | `org.ovip.uifwk` |
| QSF service | `HmiAfwkService` → `/usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so`, iface `com.ovip.afw.HmiAfwk.SettingsInterface`, `c_busname=org.ovip.uifwk`, `c_bustype=dbus_system` |
| object path (QSF convention) | `/com/ovip/afw/HmiAfwk/SettingsInterface` (siblings `InternalAppInterface`, `LUCInterface`, `CommandManagerInterface`, `SettingsSetInterface`, `AppDarkModeInterface`, `WidgetSettingsInterface`) |
| getters | `getExtTemperature`, `getExtTemperatureAvailability`, `getTemperatureUnit`, `getDateFormat`, `getTimeFormat`, `getLanguage`, units, privacy, ambiance, … |
| signals | **`sgnExternalTemperature(int)`**, `sgnExtTemperatureAvailability(enum)`, `sgnTemperatureUnit(enum)`, `sgnIceWarningChanged(bool)`, language/unit/privacy signals |
| data source | `uifwk::SettingsImpl` reads `SettingsSharedMemory` (`shared.hmicommon.syshmi.ovip`, 1428 bytes, `getExtTemperature` at shm+1396) and emits the signal; the HMI `CTemperatureHandler`/`TemperatureGroup` consumes it |
| shared memory | key `shared.hmicommon.syshmi.ovip`, semaphore `semaphore.hmicommon.syshmi.ovip`, size `0x594` (`libHmiCommon.so`) |

The status-line temperature QML is
`SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`
(`visible: temperatureGroup.isAvailable`, `text: temperatureGroup.tempValue`).
`TemperatureGroup::getTemperatureAvailability` (asm @0x9b64) returns
`getExtTemperatureAvailability() == 2` (corrected 2026-12-06: the earlier
`!= 2` reading was wrong; `subs r8,r7,#2; rsbs; adcs` is an equality test —
see `notes/ext-temperature-2026-12-06.md` §2). The SHM ctor default is 0, so
the group is hidden until the master reports 2. `TemperatureGroup` rounds
the tenths value to integer °C.

### 1.4 Drive / Climate and other names

| Item | Value |
|---|---|
| Drive provider | DriveApplication itself hosts `com.ovip.vehicle.dataservice` at `/com/ovip/vehicle/dataservice`, iface `com.ovip.vehicle.dataservice`; getters `getVin/getFuelLevel/getFuelType/getDrivingState/getHours/getMinutes/getAutonomy/getSpeed/getMileage/getTrip*/get*Units/getDayNightStatus/getBattery*`, signals `sgnFuelUnit/sgnDistanceUnit/sgnSpeedUnit/sgnDriverDistractionOn/Off`. It is a provider published by the app, not a vehicle source. QSF `VehicleDataService` (`libVehicleDataPlugin.so`, `com.ovip.js.IVehicleDataService`) is `c_bustype=local` and has no bus name. |
| Climate | `com.ovip.hmi.ClimateService` (QSF `ClimateHMIService`), `/OClimateHMIService`, iface `com.ovip.hmi.ClimateHMIService`, show `sltShowClimateScreen(i)`; activation file `com.ovip.hmi.ClimateHMIService.service` → climate unit. |
| Drive HMI | `com.ovip.hmi.DriveService`, `/ODriveHMIService`, iface `com.ovip.hmi.DriveHMIService`, show `sltShowDriveScreen(i)`; activation file `com.ovip.interHMI.Communication.DriveHMI.service`. |
| activation-only aliases | `org.vehicle.climate`, `org.vehicle.drive.app` (no binary literal; do not wait on them). |
| SystemConfigurationService | local QSF only: `com.contiautomotive.ssw.diag.ISystemConfigurationService`, `libSystemConfigurationService.so`, `c_bustype=local`; no D-Bus name. |
| internal app service | `com.ovip.uifwk.internalApplicationService`, object `/com/ovip/uifwk/internalApplicationService`, iface `com.ovip.uifwk.internalApplicationService`, `sltAddStatusLineGroup(i)` only. **This 1-arg method is a log-only stub** in this build (disassembly @0x3791ac54); it does not set the QML path or SHM group. |

## 2. Mock implementation

Files (all W2-owned new files):

- `emulator-rt/guest-src/nac_mock_vehicle.c` — ARM guest mock, built
  `-nostdlib` against the guest's `libdbus-1.so.3` + `libc.so.6` (same ABI
  pattern as `libNacRegReply.so`), preloaded into `/bin/busybox sleep`.
- `emulator-rt/guest-src/build_mock_vehicle.sh` — self-contained builder. The
  shared `tools/prepare_rt.py` is **not** edited; the lead's one-line hook is
  `build_mock_vehicle()` after `build_dbus_call()` in its `__main__`.
- `emulator-rt/guest/services.d/20-vehicle-status.sh` — hook sourced by
  `rt-start.sh` after the master; starts the helper in the background, starts a
  read-only PID watcher, and returns.
- `emulator-rt/guest/libNacMockVehicle.so` — build product, packed by
  `prepare_rt.py` with the rest of `emulator-rt/guest/`.

What it owns / implements:

- system bus names `com.contiautomotive.sensor` and
  `com.contiautomotive.sensorserver`;
- objects `/com/contiautomotive/sensor` and `/com/contiautomotive/sensorserver`
  with `ISensorServer` + `ISensorConnection` method handling, including
  `getSockAddress`;
- a real **peer D-Bus server** at `unix:path=/tmp/nac-sensor-bus`
  (`dbus_server_listen` + watch functions + per-connection auth); it services
  `registerFor`/`unRegisterFor`, `getSignals`, `getSensorInfo`, etc. and emits
  `newSignalNotification` on both object paths;
- a periodic CarInfo `SetTime(@(qyyyyy))` kick and `GetDateTimeStatus` probe,
  based on a **monotonic** fixed clock (2026-11-24 09:41 UTC base; guest time
  changes do not drift it).

Values actually published through the sensor interface: ids 405/571–577/734–740
in §1.2. Intended but **not yet mapped to a verified signal id**:
ignition/run (`getDrivingState=y:1` only), speed 0→60 km/h, gear, fuel 62 %,
range 380 km, odometer 42,123 km, coolant 90 °C, doors closed, climate 21 °C
auto. Their remaining data planes are CEA/SEM topics (`CEA.Speed.InstantSpeed`,
`CEA.Engine.FuelLevel`, `CEA.Maintenance.Mileage`, … from
`libVehicleDataProvider.so` symbol strings) and PPS
(`com.ovip.veh.PpsHMILib.*`), not the AFW sensor ids.

## 3. ClientBroker round (gated, bounded)

After the earlier W1 live boot showed 83 unbounded rounds and an HMI death, the
broker loop was replaced by a **gated one-shot**:

- no traffic until `org.ovip.uifwk` has an owner, `/Public/Broker` answers
  `Introspect`, and `com.ovip.uifwk.internalApplicationService` is owned by the
  HMI (`NAC_MOCK_BROKER_GATE ... traffic=0`);
- then at most **one** round (`NAC_MOCK_BROKER_ROUNDS` default 1, max 5);
- exact call order/signatures, matching `notes/RE-HMIAFKW.md` §6 for the HMI
  internal client:
  1. `allocateBroker(v:s:"HMIInternalApplication")`
  2. `sltStartSession(v:s:"HMIInternalApplication", s:"HmiSessionState", s:"HmiSessionState", b:1)`
  3. `sltInitializationDone(v:s:"HMIInternalApplication")`
  4. `setHMIInternalAppId(v:s:"HMIInternalApplication")` (key internal-app trigger)
  5. `sltAddStatusLineGroup(v,i,s)` group 0 with
     `qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml`, group 1 with
     `qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`
  6. the legacy 1-arg internal `sltAddStatusLineGroup(0/1)` once (diagnostic only;
     it is a log-only stub and is not relied on).

`sltApplicationIdAvailable(v,t)` is not part of the internal-app sequence in
RE-HMIAFKW §6 and is not sent. No infinite loop remains.
`NAC_MOCK_BROKER_ROUNDS=0` disables the round.

## 4. Markers

Helper/hook (serial console):

```
NAC_MOCK_VEHICLE_PEER_READY addr=unix:path=/tmp/nac-sensor-bus
NAC_MOCK_VEHICLE_NAME sensor rc=1
NAC_MOCK_VEHICLE_NAME sensorserver rc=1
NAC_MOCK_VEHICLE_READY interfaces=ISensorServer,ISensorConnection ...
NAC_MOCK_VEHICLE_VALUES published=...
NAC_MOCK_VEHICLE_SOCKADDR addr=...
NAC_MOCK_VEHICLE_PEER_CONNECT
NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=... ids=...
NAC_MOCK_VEHICLE_CALL conn=peer|sys ... member=...
NAC_MOCK_STATUSLINE_CLOCK_SET y=YYYY-MM-DD HH:MM:SS
NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1
NAC_MOCK_BROKER_GATE master=0|1 broker=0|1 hmi=0|1 attempt=N traffic=0
NAC_MOCK_BROKER_ROUND n=1 master_pid=645
NAC_MOCK_BROKER_ALLOC / STARTSESSION / INITDONE / SETID
NAC_MOCK_BROKER_GROUP group=0|1
NAC_MOCK_BROKER_DONE n=1 master_pid=645
NAC_MOCK_GROUP_INTERNAL group=0|1
NAC_MOCK_PIDS t=120s master=645 hmi=1588
NAC_MOCK_PIDS_WATCH pid=...
NAC_RT_SERVICE_HOOK 20-vehicle-status.sh
NAC_MOCK_VEHICLE_STARTED pid=...
NAC_MOCK_STATUSLINE_HOOK started pid=...
```

## 5. Boot-5 evidence (final W2 run)

`evidence/m2-vehicle/run5/` (console copied from
`/tmp/nac-visible-mj4yakk2`), root `evidence/m2-vehicle/01..04*.png`:

- `NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=32s`,
  `NAC_RT_COMBINED_CAROUSEL_READY`.
- Stable process PIDs before and after the broker round:
  `NAC_MOCK_PIDS t=120s/140s/160s/180s master=645 hmi=1588`.
- `NAC_MOCK_BROKER_GATE master=1 broker=1 hmi=0 attempt=3 traffic=0` while the
  HMI was still starting; then after HMI ownership:
  `NAC_MOCK_BROKER_ROUND n=1 master_pid=645` … `NAC_MOCK_BROKER_DONE n=1
  master_pid=645`. No second round.
  *Boot 5 used the earlier `sltStartSession(... HMIInternalApplication,
  com.ovip.uifwk.internalApplicationService ...)` arguments; the corrected
  RE-HMIAFKW §6 sequence (`HmiSessionState` name/base, then initDone, then
  setHMIInternalAppId) is in the current build and awaits W1's next boot.*
- `NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1` continuously (clock data path
  valid and advancing; CarInfo `GetDateTimeStatus` also returns `byte 1` from
  the guest probe).
- CarInfo peer registrations: `404,480` and
  `735,737,738,739,740,734,736`; master peer registration:
  `571,572,573,574,575,576,577,405,734,735,736,737,738,739,740,474,555,668`.
- `W2_MASTER_TREE`: `org.ovip.uifwk` root introspects, but only
  `<node name="Public"/>` and `<node name="shutdownclient"/>` — no `/com` child.
- `W2_GROUP2`:
  `Error org.freedesktop.DBus.Error.UnknownObject: No such object path
  '/com/ovip/afw/HmiAfwk/SettingsInterface'`.
- `03-left-statusbar.png` / `04-right-statusbar.png` show the genuine WHD
  background art only: no clock/time text and no temperature text.
- A diagnostic-only `ProductLcSession` kick logged
  `InvalidArgs: Type of message, (si), does not match expected type (ssii)`;
  this build's NSM method is `(ssii)`. The kick was removed from the final hook;
  lifecycle/master registration is W1's workstream.

## 6. Exact remaining gap for clock/temperature text

1. `/com/ovip/afw/HmiAfwk/SettingsInterface` and `InternalAppInterface` are not
   published on `org.ovip.uifwk`; the master root has no `/com` node. Therefore
   the HMI's `IInternalApp`/`ISettings` proxies stay invalid and
   `CStatusLineGroupsController` never delivers the time/temperature group data.
2. The legacy 1-arg `com.ovip.uifwk.internalApplicationService.sltAddStatusLineGroup(i)`
   cannot replace that path: this build's implementation is a log-only stub
   (`0x3791ac54`), so group ids alone do not load the group QML.
3. The QML group delivery needs the master's
   `sltAddStatusLineGroup(v,i,s)` / `sgnShowStatusLineGroup(v,i,s)` path with
   the real qrc paths (the mock sends them once, gated), plus the master's
   HmiAfwk provider objects. This is now W1's master-registration workstream.
4. Temperature also depends on the master's `SettingsImpl` reading
   `SettingsSharedMemory`; the mock feeds sensor id 405 (18.5 °C) and the master
   registers for it, but without `SettingsInterface` the HMI never receives
   `sgnExternalTemperature`.
5. Drive/Climate values remain at their own data planes (CEA/SEM/PPS); the mock
   serves any sensor ids they register but only the ids in §1.2 have verified
   values. The 18-id master registration is complete; app-specific ids are
   currently zero unless overridden with `NAC_MOCK_VEHICLE_SIGNALS=id=value,...`.

Honest status: **clock/date data is proven in the guest; status-line pixels are
not.** No `vehicle_tested` or `installable` claim is made.
