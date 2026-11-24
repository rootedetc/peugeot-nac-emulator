# RE-STATUSLINE — why the real status-bar groups render `nonblack=0` in the QEMU lane, and the exact chain to fix it

Scope: `libHMIInternalApplication.so` (CStatusLineManager / CTimeHandler / CTemperatureHandler /
CStatusLineGroupsController), `libInternalAppApi.so` (StatusLineApi / GroupProviderApi / GroupLoader),
`libInternalApplicationGroupPlugin.so` (embedded qrc group QML), Qt Service Framework
(`libQt5ServiceFramework.so.5.3.0` + shipped DB), `/usr/bin/CarInfo`, the master
(`UIFwkMasterProcess` + `libHMIMasterLib`/`libHmiAfwkService`), and the status-bar QML extracted to
`decomp/statusline/qml/.../StatusBar/ScreenUILogicZ5.qml`.

Evidence conventions: `decomp/libHMIInternalApplication.c` = Ghidra decomp of
`firmware/.../ubifs-root/usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0`
(line numbers cited as `decomp:NNNN`); `decomp/statusline/qrc-raw/*.qml` = QML extracted from the qrc
blob inside `libInternalApplicationGroupPlugin.so` (RCC data at file off 0xf740, zlib streams at
0xf748 / 0xf9a8 / 0x1054c / 0x107b2); DB rows dumped from
`firmware/.../ubifs-root/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` with python sqlite3.

---

## 1. Where QServiceManager reads the service DB — and does our lane mount it there?

**Answer: system-scope DB = `/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db`; the lane keeps it
(only `/var`, `/Data`, `/media`, `/dev/shm` are tmpfs), so the DB is NOT the problem.**

Evidence:
- The **only** QSF DB in the whole rootfs is
  `ubifs-root/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` (`find` over the rootfs; no other
  `QtServiceFramework*` or `services.db` anywhere, `/var` in the image has no `.db` either).
- `libQt5ServiceFramework.so.5.3.0` strings: `QtServiceFramework_`, `_system`, `_user`, `.db`,
  `services.db`, `Nokia`, `ServicesDB/Path`. So the file name is
  `QtServiceFramework_<qVersion()>_{system|user}.db` (Qt here is **5.5.0** — `libQt5Core.so.5.5.0` —
  hence `5.5`), looked up under the `Nokia` org dir of the XDG config tree (`/usr/etc/xdg/Nokia` in
  this prefix-`/usr` build); `services.db` is the user-scope default, and `ServicesDB/Path` is a
  `QSettings(SystemScope,"Nokia","Services")` override (the lib imports
  `QSettings::QSettings(Scope,QString,QString)` + `QSettings::value`) — no such `.conf` exists in the
  image, so no override. The lib imports `QDBusConnectionInterface::isServiceRegistered`,
  `QDBusServiceWatcher::QDBusServiceWatcher(QString,QDBusConnection,WatchModeFlags,QObject*)`,
  `QDBusInterface::QDBusInterface(QString,QString,QString,QDBusConnection,QObject*)`,
  `QDBusConnection::registerObject`, `QString::replace(QChar,QChar,...)` — i.e. D-Bus services are
  proxied per `c_busname`/`c_bustype` and watched by bus name.
- Lane mounts (`emulator-rt/guest/hmi-start.sh:8-14`): `mount -t tmpfs tmpfs /var`, `/Data`, `/media`,
  then `tar -xzf /tmp/nac/assets/readwrite-data.tar.gz -C / ./var` and `ui-app-data-resource.tar.gz`
  into `/media`. **`/usr` is untouched**, so `/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db`
  is present and readable in the lane. The `/var` tarball contains **no** `.db`/xdg/Nokia entries
  (verified: `tar -tzf ... | grep -i -E '\.db|QtServiceFramework|xdg|Nokia'` → empty), but the user-scope
  DB would live under `HOME=/home/root` anyway, not `/var` — so the `/var` tmpfs does not hide any QSF
  DB. Conclusion: **Q1 = the lane has the DB where QSF reads it.**
- DB contents relevant here (105 services / 216 interfaces total):
  - Service `DateTimeService` (id `{480e32b2-…}`) → Location `/usr/lib/ovip/AppFwk/Domains/libAfwDateTimeService.so`;
    interface `com.ovip.afw.carinfo.DateTime` 1.0 → `c_busname=com.contiautomotive.carinfo`,
    `c_bustype=dbus_system`, `c_servicetype=system`.
  - Service `HmiAfwkService` (`{418c95b9-…}`, DESCRIPTION "Services provided by UIFwk") →
    `/usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so`; interfaces
    `com.ovip.afw.HmiAfwk.InternalAppInterface`, `…SettingsInterface`, `…SettingsSetInterface`,
    `…CommandManagerInterface`, `…LUCInterface`, … all with `c_busname=org.ovip.uifwk`,
    `c_bustype=dbus_system`. `InternalAppInterface` additionally has `CAPABILITIES=UIFwkInternalApp`.
  - Service `InternalApplicationService` → `libInternalApplicationService.so`; interface
    `continental.services.IStatusLine` → `c_busname=com.ovip.uifwk.internalApplicationService`
    (object path `/com/ovip/uifwk/internalApplicationService`, per lib strings).
  - Service `SettingsDataService` → interface `continental.services.SettingsDataServiceInterface` →
    `c_busname=com.ovip.interHMI.Communication.SettingsHMI` (the Settings app).
  - `Defaults` table maps each interface name to its default interface id (e.g.
    `com.ovip.afw.carinfo.DateTime → {1cd2f1ee-…}`, `com.ovip.afw.HmiAfwk.InternalAppInterface → {eaf1442b-…}`).

## 2. What makes CTimeHandler obtain IDateTimeService (and the re-check behavior)

`CTimeHandler::CTimeHandler` (`decomp:20290-20507`) creates **three `GenericServiceClient` members**
and calls `GenericServiceClient::connectToService(serviceName, interfaceName, version, bool)`:

- `this+8`: service name `"DateTimeService"`, interface `"com.ovip.afw.carinfo.DateTime"`
  (`decomp:20437-20440`) → slot `reconnectToDateTimeService` on `sgnInterfaceChanged`.
- `this+0x14`: service `UIFWK_APPFWK_SERVICE_NAME` (= `"HmiAfwkService"`), interface
  `"com.ovip.afw.HmiAfwk.InternalAppInterface"` (`decomp:20465-20468`) → `reconnectToInternalInterface`.
- `this+0x30`: `UIFWK_APPFWK_SERVICE_NAME` + `"com.ovip.afw.HmiAfwk.SettingsInterface"`
  (`decomp:20396-20398`) → `reconnectToSettingsService`.

`GenericServiceClient::connectToService` is implemented in
`usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0`
(`GenericServiceClientPriv::connectToService(QString,QString,int,int,bool)` @ 0x3754acb8, 3520 bytes):
it builds `ServiceWatcher(QServiceInterfaceDescriptor)` objects for the service/interface and calls
`ServiceManager::loadInterface(QServiceInterfaceDescriptor&, bool&)` (call at 0x3754afc4) — i.e.
**QServiceManager::loadInterface by interface descriptor resolved from the DB** — and on success/failure
emits `sgnInterfaceChanged()`. `ServiceWatcher` hooks `IServiceManager::serviceAdded(QString,QService::Scope)`
/ `serviceRemoved(...)` (symbols in libHMIUtils), and the QSF lib watches the **D-Bus bus name** with
`QDBusServiceWatcher` + `QDBusConnectionInterface::isServiceRegistered(c_busname)` on the system bus.
So: **availability = the `c_busname` is owned on the system bus** (for `dbus_system` interfaces the
client plugin lib from the DB `Location`, e.g. `libAfwDateTimeService.so` → `CDateTimeProxy` at object
`/com/contiautomotive/carinfo/DateTime`, builds the actual proxy), and **it re-checks after startup**:
when the name appears, `serviceRegistered` → `serviceAdded` → `sgnInterfaceChanged` →
`CTimeHandler::reconnectToDateTimeService` (`decomp:15636`), which connects the interface signals
`2systemTimeUpdated()`, `2timeFormatUpdated(ETimeFormat)`, `2dateTimeStatusUpdated(EStatus)`,
`2displayTypeUpdated(EDisplayType)`, `2dateFormatUpdated(EDateFormat)` (`decomp:15679-15693`).
When the interface is null it logs exactly the observed `"CTimeHandler::CTimeHandler: IDateTimeService
not available!"` / `"CTimeHandler::getTime(): IDateTimeService not available! ..."`.

Provider side (Q4): `/usr/bin/CarInfo` owns bus **`com.contiautomotive.carinfo`** and exports object
**`/com/contiautomotive/carinfo/DateTime`** (also `/Odometer`, `/ShutdownClient`) with interface
**`com.contiautomotive.carinfo.DateTime`** (GDBus skeleton strings in the binary); methods
`getDateTimeStatus`, `setTime`, `setDate`, `setTimeDisplayFormat`, `getTimeDisplayFormat`,
`getDateDisplayFormat`, `getDisplayTypeFormat`, `getGpsSynchro`, `getTimeZone`,
`completeDateTimeSettings`; signal `SystemTimeUpdated()` (+ status/format change signals).
The client plugin `libAfwDateTimeService.so` (`CDateTimeProxy`) uses that exact path and logs
`DateTimeClient: date time server not running !` when the name is absent — it has its own service
watcher (`m_pServiceWatcher`, `onServerStarted/onServerStopped`).
`CTemperatureHandler` (`decomp:26570-26646`) takes the IInternalApp client and creates its own client
for `com.ovip.afw.HmiAfwk.SettingsInterface` on `HmiAfwkService` (bus `org.ovip.uifwk`); its slots
`sltExtTemperatureChanged(int)`, `sltExtTemperatureAvailabilityChanged(ExtTempAvailability)`,
`sltTemperatureUnitChanged(ETemperatureUnit)`, `sltIceWarningChanged(bool)` match the SettingsInterface
signals `2sgnExternalTemperature(int)`, `2sgnExtTemperatureAvailability(...)`,
`2sgnTemperatureUnit(...)`, `2sgnIceWarningChanged(bool)` (strings in libHMIInternalApplication.so).

## 3. Visibility chain: sltAddStatusLineGroup / sgnShowStatusLineGroup → StatusLineApi → GroupLoader

Master side (`usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0`):
`ClientBrokerAdapter::sltAddStatusLineGroup(QDBusVariant,int,QString)` (D-Bus slot
`org.ovip.uifwk.clientbroker` at `/Public/Broker` on bus `org.ovip.uifwk`) and signal
`sgnShowStatusLineGroup(QDBusVariant,int,QString)`. `libHmiCommon.so.1.0.0` has
`ClientBrokerProxy::sgnShowStatusLineGroup(QDBusVariant,int,QString)` whose slot
`sltAddStatusLineGroup(QDBusVariant,int,QString)` writes
`StatusLineSharedMemory::setGroupPath(ClientId, MyEnum::EStatusLineGroups, QString qmlPath)`
(libHmiCommon symbols). Separately, the HMI-hosted service
`com.ovip.uifwk.internalApplicationService` at object `/com/ovip/uifwk/internalApplicationService`,
interface `continental.services.IStatusLine`, slot
`sltAddStatusLineGroup(MyEnum::EStatusLineGroups, QString qmlPath)` is implemented by
`IStatusLineImpl` (`libInternalApplicationService.so`), which also writes the same
`StatusLineSharedMemory` (`IStatusLineImpl::IStatusLineImpl(InternalApplicationServiceProxy*,
ClientId&, StatusLineSharedMemory*)`, log `"; QML path = "`). So both the master-broker path and the
direct internal-app-service path land in the same SHM (`/dev/shm`, hence the lane's `/dev/shm` tmpfs is
fine).

HMI side:
- `CStatusLineManager::sltInternalAppInterfaceChanged` (`decomp:2250`) reads the IInternalApp proxy
  (virtual call at vtable+0x58) and calls `CStatusLineGroupsController::setClimateavAvailability(bool)`
  (`decomp:27383`): that stores the bool in `this[0x20]` and calls `updateGroupVisibility()`.
- `CStatusLineGroupsController::updateGroupVisibility` (`decomp:27256-27291`) emits
  `sgnTimeGroupVisibile(getTimeGroupVisibility())`, **`sgnTemperatureGroupVisible(true)` unconditionally**,
  `sgnClimateGroupVisible(...)`, etc. Raw asm of `getTimeGroupVisibility` @0x37922c50:
  `return (state[this+0x24] - 6) > 1` → visible for any state except 6 and 7; ctor default state is 8
  (`decomp:27817`), so **time-group visibility is true unless the state is set to 6/7**;
  `getClimateGroupVisibility` = `this[0x20]!=0 && state!=4` (`decomp:26815`); `getSeatsGroupVisibility`
  = `this[0x20]` (asm @0x37922b68 `ldrb r0,[r0,#0x20]`). So the IInternalApp availability bit
  (`this[0x20]`) gates climate/seats; time is gated only by the status-line state
  (`setCurrentState` ← `establishStatusBarStateWHD` ← `showWHDStatusBar`, `decomp:3470/3454`).
- The app connects `CStatusLineGroupsController::sgnTimeGroupVisibile(bool)` →
  `InternalAppApiLowerLayer::sgnTimeGroupVisibile(bool)` (`decomp:31784-31790`, same pattern for all
  groups); `libInternalAppApi.so` exposes QML types `StatusLineApi` (properties `isTimeGroupVisible`,
  `isTemperatureGroupVisible`, …; slot `sltTimeGroupVisible(bool)`), `GroupProviderApi`
  (`groupStatusLineTime`, `groupStatusLineTemperature`, `groupStatusLineWHDClimateLeft/Right`, …;
  `GroupProviderApi::loadPlugins(QQmlEngine*, GroupSize)` loads every `*.so` in
  **`/usr/lib/ovip/GroupsPlugins/`**), and `GroupLoader` (`visibility` property,
  `sgnVisibilityChanged`, `sgnItemChanged`, `sgnGroupChanged`).
- QML gate, extracted `decomp/statusline/qml/media/datastore/ui/HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/StatusBar/ScreenUILogicZ5.qml`:
  ```qml
  GroupLoader {                                    // :72-85
      id: groupTemperature
      group: GroupProviderApi.groupStatusLineTemperature
      visibility: StatusLineApi.isTemperatureGroupVisible
  }
  ...
  GroupLoader {                                    // :354-370
      id: groupTime
      group: GroupProviderApi.groupStatusLineTime
      visibility: StatusLineApi.isTimeGroupVisible
  }
  ```
  So a group renders only when (a) the `GroupLoader.visibility` flag is true (status-line state) AND
  (b) the loaded group QML's root item is visible — which needs the group's data objects (below).
  `GroupProviderApi.groupStatusLineTime` comes from `libInternalApplicationGroupPlugin.so`
  (qrc paths `qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml`,
  `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`, …), so the component exists; what was missing
  is the data/visibility inputs, not the `sltAddStatusLineGroup` delivery.

## 4. What the Time/Temperature group QML consumes, and which interface methods supply it

Extracted from the qrc blob of `libInternalApplicationGroupPlugin.so` (`decomp/statusline/qrc-raw/`):
- Time group (`stream04_at0x107b2.qml` = `SETTINGS_0001_Group_TimeLogic_WHD.qml`):
  ```qml
  visible: timeGroup.isTimeAvalaible
  text: timeGroup.extension !== "Invalid" ? timeGroup.hours + ":" + timeGroup.minutes : "--:--"
  running: timeGroup.blinking            // colon blink timer
  ```
  `timeGroup` is a context object (`QQmlContext::setContextProperty`, symbol in the plugin) of class
  `TimeGroup` with slots `sltReconnectToDateTimeService`, `sltDateTimeStatusUpdated(EStatus)`,
  `sltDisplayTypeUpdated(EDisplayType)`, `sltDateTimeDispChanged` (from `uifwk::IInternalApp::sgnDateTimeDispChanged`),
  `TimeGroup::getTime()`. Data comes from **IDateTimeService** = QSF service `DateTimeService` /
  `com.ovip.afw.carinfo.DateTime` → bus `com.contiautomotive.carinfo`, object
  `/com/contiautomotive/carinfo/DateTime`, iface `com.contiautomotive.carinfo.DateTime` (CarInfo):
  methods `getTimeDisplayFormat`/`getDateDisplayFormat`/`getDateTimeStatus`/`getDisplayTypeFormat`/
  `getGpsSynchro`/`getTimeZone`; signals `SystemTimeUpdated()` → mapped to `systemTimeUpdated()`,
  `timeFormatUpdated`, `dateTimeStatusUpdated`, `displayTypeUpdated`, … (client plugin
  `libAfwDateTimeService.so` `CDateTimeProxy`).
- Temperature group (`stream01_at0xf748.qml` / `stream03_at0x1054c.qml` =
  `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml` / non-WHD):
  ```qml
  visible: temperatureGroup.isAvailable
  text: temperatureGroup.tempValue
  visible: temperatureGroup.isIceWarning            // frost icon
  text: temperatureGroup.isFahrenheit ? "...Fahrenheit" : "...Celsius"
  ```
  `temperatureGroup` = `TemperatureGroup` class (slots `sltExtTemperatureChanged(int)`,
  `sltExtTemperatureAvailabilityChanged(ExtTempAvailability)`, `sltTemperatureUnitChanged(ETemperatureUnit)`,
  `sltIceWarningChanged(bool)`, `sltSettingsInterfaceChanged`, `sltInternalAppInterfaceChanged`).
  Data comes from **`com.ovip.afw.HmiAfwk.SettingsInterface` on bus `org.ovip.uifwk`** (the master,
  `HmiAfwkService`/`libHmiAfwkService.so`): signals `sgnExternalTemperature(int)`,
  `sgnExtTemperatureAvailability(...)`, `sgnTemperatureUnit(ETemperatureUnit)`,
  `sgnIceWarningChanged(bool)`, `sgnLanguage`, privacy signals. (`continental.services.SettingsDataServiceInterface`
  → `com.ovip.interHMI.Communication.SettingsHMI` / SettingsApp is the other settings provider in the DB.)

## 5. Ordered checklist to make clock / temperature / WHD-climate render in the emulator lane

0. **DB (already OK):** QSF system DB is read from `/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db`
   (only copy in image; `/usr` is not tmpfs-mounted by `hmi-start.sh`, so the lane has it; user-scope
   `services.db` under `HOME=/home/root` is empty but all needed services are system-scope rows).
1. **Bus + provider start order** on `DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket`
   (`hmi-start.sh:6,16`): dbus-daemon → NodeStateManager → `date-and-time` → **`/usr/bin/CarInfo`**
   (must own `com.contiautomotive.carinfo` and export `/com/contiautomotive/carinfo/DateTime`,
   iface `com.contiautomotive.carinfo.DateTime`) → ApplicationFwkCore → **`UIFwkMasterProcess` owning
   `org.ovip.uifwk` with `/Public/Broker` (org.ovip.uifwk.clientbroker)** → HMISystemApplication →
   SettingsApp (`com.ovip.interHMI.Communication.SettingsHMI`) → HMIInternalApplication.
   Verified in `/tmp/nac-visible-gxdawst8`: CarInfo/SettingsApp alive, bus names owned.
2. **Make the master register the HmiAfwk service objects** — the current blocker. QSF maps
   `com.ovip.afw.HmiAfwk.InternalAppInterface` / `…SettingsInterface` to bus `org.ovip.uifwk`
   (`c_busname`, `c_bustype=dbus_system`), i.e. object path `/com/ovip/afw/HmiAfwk/<Interface>` per the
   QSF dot→slash convention (QSF lib imports `QDBusConnection::registerObject`, `QDBusInterface`,
   `QString::replace`). In the lane, root introspection of `org.ovip.uifwk` shows only `/Public` and
   `/shutdownclient` (REAL-APPS.md §3f) — no `/com/ovip/afw/HmiAfwk/*` — so `loadInterface` returns an
   invalid proxy and the HMI logs `IInternalApp interface is not available!` / `ISettings interface is
   not available!`. The provider is `libHmiAfwkService.so` (`HmiAfwkService::createInstance`,
   `uifwk::InternalAppImpl(ClientBrokerProxy*, ClientId&)`, `uifwk::SettingsImpl(ClientBrokerProxy*, ClientId&)`,
   signals `sgnShowStatusLineGroup(ClientId,int,QString)` etc.), linked by the master
   (`libHmiAfwkBase.so.1`, `libHmiAfwkDependencyStubs.so.1`). Drive it the way the car does:
   `setHMIInternalAppId(v)` + `allocateBroker`/`sltStartSession`/`sltInitializationDone` on
   `/Public/Broker` so the master instantiates the InternalApp/Settings adaptors for the HMI client id.
3. **With the bus names owned, the HMI reconnects by itself**: `GenericServiceClient` watchers
   (`ServiceWatcher` on `IServiceManager::serviceAdded/serviceRemoved` + QSF's `QDBusServiceWatcher`/
   `isServiceRegistered(c_busname)`) fire `sgnInterfaceChanged` → `CTimeHandler::reconnectToDateTimeService`
   / `reconnectToSettingsService` / `sltInternalAppInterfaceChanged` connect the signals and clear the
   "not available" logs (decomp:15636, 2250, 27383).
4. **Deliver the groups** (both paths write the same `StatusLineSharedMemory::setGroupPath`):
   - master: `org.ovip.uifwk /Public/Broker org.ovip.uifwk.clientbroker.sltAddStatusLineGroup(v appId, i group, s qmlPath)`
     with group ids from `GroupArea` (0=Time, 1=Temperature, 6=Climate, 10/11=WHD seat L/R, 12/13=WHD climate L/R;
     `libGroupsPluginInterface.so` strings) and qmlPath `qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml` /
     `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`; the master emits
     `sgnShowStatusLineGroup(v,i,s)` → clients' `ClientBrokerProxy::sltAddStatusLineGroup` → SHM.
   - direct: bus `com.ovip.uifwk.internalApplicationService`, object
     `/com/ovip/uifwk/internalApplicationService`, iface `continental.services.IStatusLine`,
     `sltAddStatusLineGroup(i group, s qmlPath)` → `IStatusLineImpl` → SHM.
   (46 such calls were already delivered in the lane with no D-Bus error — delivery is not the blocker.)
5. **Visibility flags**: `CStatusLineManager::showWHDStatusBar` → `establishStatusBarStateWHD` →
   `CStatusLineGroupsController::setCurrentState` → `updateGroupVisibility` →
   `sgnTimeGroupVisibile`/`sgnTemperatureGroupVisible(true)` → `InternalAppApiLowerLayer` →
   `StatusLineApi.isTimeGroupVisible/isTemperatureGroupVisible` → `GroupLoader.visibility` in
   `ScreenUILogicZ5.qml:79` and `:362`. Time group is visible for any state except 6/7 (asm @0x37922c50);
   climate/seats additionally need the IInternalApp-derived bit `this[0x20]` (§3), i.e. step 2.
6. **Data push that actually paints pixels**:
   - Clock: CarInfo's `SystemTimeUpdated()` / format signals on `com.contiautomotive.carinfo.DateTime` →
     `CDateTimeProxy` → `afw::datetime::IDateTimeService::systemTimeUpdated()` etc. → plugin `TimeGroup`
     → `timeGroup.hours/minutes/extension/isTimeAvalaible` → QML `text: timeGroup.hours + ":" + timeGroup.minutes`,
     `visible: timeGroup.isTimeAvalaible` (stream04).
   - Temperature: master's `SettingsInterface` signals `sgnExternalTemperature(int)`,
     `sgnExtTemperatureAvailability`, `sgnTemperatureUnit`, `sgnIceWarningChanged` → `TemperatureGroup` →
     `temperatureGroup.tempValue/isAvailable/isIceWarning/isFahrenheit` → QML (stream01/03).
   - WHD climate groups additionally need `IInternalApp` (`sgnDateTimeDispChanged`, climate availability bit).
7. **Verify**: watch the HMI log for disappearance of `IDateTimeService not available!` /
   `IInternalApp interface is not available!` / `ISettings interface is not available!`, and the two
   320x720 status-bar windows rendering `nonblack>0`.

### Most likely remaining root cause in the current lane
Steps 0/1/4 are done; **step 2 is the gap**: the master runs but never registers the HmiAfwk
adaptors under `org.ovip.uifwk`, so `IInternalApp`/`ISettings` stay invalid → `CStatusLineGroupsController`
never sets the availability bit and the group plugins' `TimeGroup`/`TemperatureGroup` never raise
`isTimeAvalaible`/`isAvailable` → the `GroupLoader` items load but their root items stay
`visible: false` → `nonblack=0`. Fix = make the master expose
`/com/ovip/afw/HmiAfwk/{InternalAppInterface,SettingsInterface,...}` (drive ClientBroker registration /
`setHMIInternalAppId` as in the car), keep CarInfo owning `com.contiautomotive.carinfo`, and re-deliver
`sltAddStatusLineGroup(0, "qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml")` and
`sltAddStatusLineGroup(1, "qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml")`.

## Appendix — external cross-reference (2026-11-23, pointer only)

An independent offline RE of the same `libHMIInternalApplication.so.1.0.0`
(sha `aa2364a0…`, from the `NAC_Fullscreen_Lab_44.07.33.32` /
`Steprant/peugeot-nac-android-auto-fullscreen` rev-3 bundle, verified
byte-identical to our rootfs) identified **exact native symbols** in the same
status-line code region we analyse above — see
`notes/EXTERNAL-LAB-ARM-VERIFY.md` §"Task 3" and
`notes/EXTERNAL-FULLSCREEN-LAB.md` §2.2:

- `CStatusLineManager::sltInternalAppInterfaceChanged` @ **`0x378fda94`**
- `CStatusLineManager::isStatusLineAllowed()` @ **`0x378fdea0`** (+0x50),
  i.e. **0x40C after** `sltInternalAppInterfaceChanged`. The bundle patches
  this exact 268-byte region (plan file_offset 122528) with a guard that
  checks a WHD/focus byte at `[r5,#0x60]`, a zone monitor at `[r5,#0x20]`,
  enum values 13/17/22, and a string compare against the embedded literal
  `INTERNET_0033SkinLogic`, then sets `r4=0` (hide sidebars) only on a full
  match.

**Why this matters here:** it is a second, independently verified anchor for
the *native* gate that decides whether the status-line/sidebar is allowed —
the same decision chain our `CStatusLineGroupsController` →
`sgnTimeGroupVisibile` → `StatusLineApi` → QML `GroupLoader` analysis above
describes from the QML side. The bundle's own conclusion is that hiding the
sidebars alone does not change the central container, and that the native
sidebar guard is limited to exact Android Auto names and focus in the
exercised paths.

**Honest limits:** this comes from an **offline AA-fullscreen research
candidate** (`vehicle_tested=false`, `installable=false`, "OFFLINE RESEARCH
CANDIDATE"), NOT from a run in our QEMU lane. Its branch targets are hard-coded
absolute vaddrs tied to this exact prelinked build and its runtime behaviour is
unverified. **It does NOT fix our clock/temperature text gap** (the master
still fails to publish `/com/ovip/afw/HmiAfwk/*`); treat it strictly as an RE
pointer for a future native-side investigation, not as a proven remedy.
