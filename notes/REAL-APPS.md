# Real application processes under QEMU (NAC_RT_MODE=app) — findings + next steps

Status: **real app process launches, registers on the real system bus and creates
its Qt/EGL window, then blocks in the AFW/NSM application-lifecycle handshake.**
That is the current frontier for "tile clicks open real app screens". All of it
is RAM/disposable (initramfs overlay + tmpfs + QEMU `snapshot=on`).

## 1. What was built

A new opt-in guest lane runs a **real application binary** instead of
`HMIInternalApplication`, on the same service bootstrap as the HMI lane:

- `emulator-rt/guest/rt-start.sh` `NAC_RT_MODE=app`: starts the private system
  bus, NSM, ApplicationFwkCore, UIFwkMasterProcess, display services
  (DispMgrDaemon / DisplayConfigurationService / SurfaceManager), the software
  display (Xvfb + Mesa softpipe), then runs
  `$NAC_RT_APP` (default `/usr/bin/ovip/Media/MediaApp`) with
  `QT_QPA_PLATFORM=minimalegl` and `LD_PRELOAD=libNacStreamBridge.so`.
- `tools/qemu_rt3.py`: `NAC_RT_MODE=app` + `NAC_RT_APP` whitelist/validation
  (`NAC_RT_APP` must be an absolute path with `[A-Za-z0-9_./-]`).
- `tools/run_visible_emu.py`: accepts `--mode app`.

The app is **not reimplemented**: its own binary, its own `lib<App>HMILib` QML
root (`/media/datastore/ui/HMIApplications/Media/qml/MediaHMILib`), the stock
unit environment (`QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1`,
`QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework`).

## 2. Verified in the first run (`/tmp/nac-visible-9xxkt_dc`)

| Observation | Evidence |
|---|---|
| real MediaApp binary launched | `console.log:449` `NAC_RT_APP_LAUNCH app=/usr/bin/ovip/Media/MediaApp` |
| Qt/EGL window created at 1920x720 | `:459` `NAC_RT_PBUFFER_CREATED=1920x720 screen=0`, `NAC_RT_GLDIAG swap#0/#1` |
| the app streams through the bridge | `:473` `NAC_RT_STREAM_CONNECTED=10.0.2.2:57477` |
| process alive, real ELF | `/proc/898/exe -> /usr/bin/ovip/Media/MediaApp` |
| registered on the real private system bus | `dbus ListNames`: `com.ovip.interHMI.Communication.MediaHMI`, `com.contiautomotive.IAudioSource.media` (plus `org.ovip.uifwk`, `org.ovip.uifwk.hmilc`, `com.ovip.afw.ApplicationExecutionControl`, …) |
| blocked before drawing content | `/proc/898/wchan = poll_schedule_timeout` (event loop waiting), `syscall = poll`, no QML tree dump, no further swaps |

## 3. Root cause of the block (evidence)

The registration/lifecycle chain is incomplete in the diagnostic stack:

1. **The AFW extension libraries ARE loaded** into `ApplicationFwkCore`
   (`/proc/543/maps`: `libAEC.so`, `libAppExecControlBackendPlugin.so`,
   `libContentBrokerManager.so` from `AppFwk/Core/private/Extensions`) even
   after adding that directory to `QT_PLUGIN_PATH`/`LD_LIBRARY_PATH` — so the
   failure is not a missing plugin path. The adaptor still cannot relay its
   registration signal:
   `QDBusAbstractAdaptor: Cannot relay signal
   CApplicationControlService::registerApplication(NApplicationControlService::SApplicationMetadata,CallerReference):
   Type not registered with QtDBus in parameter list: CallerReference`
   (`/tmp/nac-hmi-framework.log`, captured at `console.log:522-527`).
   The `CallerReference` metatype is declared/registered in
   `libAEC.so`/`libContentBrokerManager.so` (AppFwk `Core/private/Extensions`), so
   something about the AFW extension initialization differs from the car.
2. The **NSM lifecycle never completes**: earlier sessions established that the
   NSM lifecycle handshake with the LUC (last-user-context) side is missing; the
   master's own log contains only the NSM `LifeCycleConsumer` wiring and
   `mode 3` strings, no progress. Apps block in
   `CMediaMain::onRegistrationDone()` waiting for that chain.
3. The stock **LUC/application-focus services are not started** by the
   diagnostic stack. They exist and are plain shell + FIFO:
   - `etc/systemd/system/luc-manager.service` → `/lib/systemd/system/cgroups/luc-manager.sh`
   - `etc/systemd/system/luc@.service` → `luc-client.sh <use-case>`
   - `luc-definitions.sh` / `luc-functions.sh` / `config/` (use-case files),
   - `oip-cpi-mandatory.target.wants/luc-manager.service`,
     `ovip-sys-start-focussed.service`, `ovip-sys-hmi-systemapp.service`.
   The real boot also starts `HMISystemApplication` (system popups / app
   management, `ovip-sys-hmi-systemapp.service`), which this lane does not.
4. The app-start chain in the car is systemd-based: manifests name
   `AppUnitFile` (e.g. `ovip-sys-media-app.service`), units use
   `ExecStart=... -platform wayland`, and D-Bus activation entries use
   `SystemdService=<unit>`. There is **no systemd** in the diagnostic lane and
   no wayland compositor, so the units cannot be started as written.

## 3b. Round-2 findings: where exactly the real app waits

### D-Bus call tracing (`NAC_RT_DBUS_TRACE=1`, run `/tmp/nac-visible-5wcdnwlg`)

The bridge now interposes `QDBusMessage::createMethodCall` (pass-through) and
logs every method call from the process it is preloaded into
(`NAC_DBUS_CALL svc=... path=... iface=... method=...`). Preloading it into the
AFW services (`hmi-start.sh` `start_native` uses `LD_PRELOAD` when the flag is
set) plus the app shows:

- the app repeatedly calls
  `org.ovip.uifwk /Public/Broker org.ovip.uifwk.clientbroker.sltRegisterInputCommand`
  (plus `sltAlive`, and one `sltInitializationDone`) and never gets past it —
  i.e. it retries the **master ClientBroker registration**;
- the framework/master logs contain no `NAC_DBUS_CALL` entries, confirming the
  master is idle (the app is waiting on the master, not on the framework).

### The real NSM control API (run `/tmp/nac-visible-65_s6f4l`)

Introspection of the real `NodeStateManager`:

```
/org/genivi/NodeStateManager/LifecycleControl - org.genivi.NodeStateManager.LifecycleControl:
  RequestNodeRestart, SetApplicationMode, SetNodeState, SetBootMode,
  SetAppHealthStatus, CheckLucRequired
/org/genivi/NodeStateManager/Consumer - org.genivi.NodeStateManager.Consumer:
  GetNodeState, SetSessionState, GetSessionState, GetApplicationMode,
  RegisterShutdownClient, UnRegisterShutdownClient, RegisterSession,
  UnRegisterSession, GetAppHealthCount, GetInterfaceVersion,
  LifecycleRequestComplete
```

The master's own embedded introspection XML (extracted from
`UIFwkMasterProcess`) shows the consumer side NSM calls:

```
<interface name="org.genivi.NodeStateManager.LifeCycleConsumer">
  <method name="LifecycleRequest">
    <arg direction="in" type="u" name="Request"/>
    <arg direction="in" type="u" name="RequestId"/>
    <arg direction="out" type="i" name="ErrorCode"/>
```

but the master does **not** expose that object at
`/org/genivi/NodeStateManager/Consumer` (the probe got
`UnknownObject: No such object path` from `org.ovip.uifwk`), so the object path
it registers must be discovered (or NSM must be driven to call it).

### Driving NSM from the guest (`/tmp/nac-visible-9a1fk6cv`, probe
`emulator-rt/guest/nac-app-probe.sh`)

Short console command `sh /tmp/nac/nac-app-probe.sh` works (long one-liners are
mangled by the guest console). Results:

- `GetApplicationMode` -> `(0, 4)` (error 0, app mode 4),
  `GetNodeState` -> `(0, 1)` (error 0, node state 1);
- `SetApplicationMode int32:3` -> returns `int32 4` (an error code: 3 is not an
  accepted transition from the current persisted state), the `uint32:3`
  variant is rejected with `InvalidArgs: (u) does not match expected (i)`;
- `SetNodeState int32:1..5` -> returns `int32 1` (error) for each, and
  `GetNodeState` afterwards still reports the current node state;
- `SetApplicationMode int32:4` -> returns `1` (another error code).

So the master never receives the lifecycle transition that its log calls
"mode 3 is active", and therefore never enables ClientBroker for the app.
The valid enum values/transition order are not documented in the image; the
next step is to decompile the real `LifecycleControl` implementation (or sweep
the value space with full interface introspection) instead of guessing.

## 3c. Round-3 findings: real lifecycle/SDK facts + the actual remaining blockers

### Build-tooling fix (important)

`tools/prepare_rt.py` used to copy `hmi-start.sh` / `software-display.sh`
from the read-only reference checkout (`repos/psa_NAC-emulator/guest/`) **over**
`emulator-rt/guest/` on every build, silently discarding local emulator
changes (this is why the D-Bus tracing preload and earlier service edits never
ran). It now seeds those two files only when missing, so local overrides are
durable across rebuilds.

### Real services started in the real-status-bar lane (`run-carousel.sh`)

`hmi-start.sh` now starts, gated by `NAC_RT_STATUSBAR_SHOW=1` so all existing
witnesses keep their previous behaviour:

- `/usr/bin/date-and-time` — the stock
  `com.contiautomotive.InfrastructureServices.DateAndTime` daemon;
- `/usr/bin/ovip/SSWHmi/HMISystemApplication -platform offscreen` — the real
  system app that provides the HmiAfwk internal-app / settings interfaces;
- `/usr/lib/node-startup-controller-1/node-startup-controller` — the real Node
  Startup Controller (NSC) with the unit's own `LUC_PATH`;
- a **real `systemd --user`** (`/bin/systemd`, v204) on the private bus with the
  stock `luc-manager.service` / `luc@.service` linked into user scope.

Evidence (`/tmp/nac-visible-fusniccs/console.log:399-402`):
`NAC_RT_SYSTEMD_USER_TIMEOUT`, `NAC_RT_LUCMGR_STARTED`, `NAC_RT_NSC_STARTED`,
`NAC_RT_SIDEBAR_SERVICES_STARTED datetime=1 systemapp=1`.
The date/time daemon and HMISystemApplication are alive (`ps`: PIDs 549/550).

### What those services revealed

1. **The real NSC requires a systemd manager on the bus.** Run manually it
   exits `rc=1` with no output; its strings show it speaks
   `org.freedesktop.systemd1` (`GetUnit`, `StartUnit`, `StopUnit`, `Subscribe`,
   `JobRemoved`) and needs systemd to start the LUC app/group units
   (`/tmp/nac-visible-lwzxuf6l` probe, rc=1).
2. **`systemd --user` segfaults under this kernel/QEMU guest**
   (`/tmp/nac-visible-fusniccs/console.log:425,543` — `Segmentation fault` on
   `/bin/systemd --user`), so the "run real systemd in the diagnostic lane"
   shortcut does not work. A minimal systemd-manager D-Bus service (or driving
   NSM directly) remains the lifecycle path.
3. **Real NSM enums/rules were obtained from upstream GENIVI sources**
   (`node-state-manager`):
   - `NsmApplicationMode_e`: 0 NotSet, 1 Parking, 2 Factory, 3 Transport,
     4 **Normal**, 5 Swl.
   - `NsmNodeState_e`: 0 NotSet, 1 StartUp, 2 BaseRunning, 3 **LucRunning**,
     4 FullyRunning, 5 FullyOperational, 6.. ShuttingDown...
   - `NsmErrorStatus_e`: 0 NotSet, **1 Ok**, 2 Error, 3 Dbus, 4 Internal,
     5 Parameter, 6 WrongSession, 7 ResponsePending.
   - `NsmSessionState_e`: 0 Unregistered, 1 Inactive, 2 Active (product
     sessions may extend).
   Consequently the earlier probe results read correctly:
   `SetNodeState(1..5)` each returned `int32 1` = **Ok** and `GetNodeState`
   then returned `5` = FullyOperational; `SetApplicationMode(4)` returned Ok.
   The lane's lifecycle is therefore drivable through the real NSM API.
4. **The master's HMI session is already active**: with seat 1,
   `GetSessionState("HmiSessionState", 1)` returns
   `SessionState=3, ErrorCode=1(Ok)` — the state its log calls
   "MOde 3 Active". So master readiness/backlight is *not* the blocker.
   (Seat 0 is a different, unknown session -> WrongSession.)
5. **Remaining app blocker: the AFW application registration, not the master.**
   MediaApp keeps retrying
   `org.ovip.uifwk /Public/Broker org.ovip.uifwk.clientbroker.sltRegisterInputCommand`
   while `ApplicationFwkCore` cannot relay
   `CApplicationControlService::registerApplication(..., CallerReference)`
   because that QtDBus metatype is not registered in the framework process —
   even though the AFW extension libs (`libAEC.so`,
   `libAppExecControlBackendPlugin.so`, `libContentBrokerManager.so`) are loaded
   into it. The class implementation appears to be missing/uninitialised in this
   image, so the app never reaches `onRegistrationDone()`.
6. **Sidebar groups are still black.** The status-bar windows attach and are
   requested (`NAC_RT_STATUSBAR_ATTACH`, `NAC_RT_STATUSBAR_SHOW_REQUEST`), but
   both render `nonblack=0`, i.e. the QML status-bar items still contain no
   group content; starting date-and-time + HMISystemApplication alone does not
   populate them. The group data path (Qt Service Framework
   `libInternalApplicationService.so` / `com.ovip.uifwk.internalApplicationService`
   and the HmiAfwk InternalAppInterface) still needs investigation.

### Next steps (replaces §4; ordered)

1. Discover the master/AFW object tree: full `Introspect` of `org.ovip.uifwk`
   (child node names are dropped by the current grep) and of
   `com.ovip.afw.ApplicationExecutionControl`, to find the InternalAppInterface
   and app-registration objects; then trace which side is missing in the AFW
   registration handshake (now that the LD_PRELOAD tracing actually takes
   effect after the build fix).
2. Decide the lifecycle vehicle: (a) minimal systemd-manager D-Bus service
   implemented against libdbus with manual declarations (NSC needs
   GetUnit/StartUnit/StopUnit/Subscribe/JobRemoved), or (b) drive NSM directly
   (`SetNodeState` 2→3→4→5 + sessions) and start the LUC units by hand. Option
   (b) is already proven feasible via `SetNodeState`.
3. For sidebar groups: identify who is supposed to supply
   InternalAppInterface/status-line group data (master or HMISystemApplication)
   and why the groups stay empty; check the HMI's `CStatusLineGroupsController`
   state via the existing trace hooks.

## 3d. Round-4 findings: the real ClientBroker API, the real status-line groups,
## and what an actual tile click does in this lane

Boot: real HMI lane with `NAC_RT_STATUSBAR_SHOW=1`, `NAC_RT_COMPOSE=1`, the
round-3 services, and the r4 probe harness (`/tmp/r4_probe.py`, console copy at
`/tmp/r4_console.txt`).

### The master's real ClientBroker exists and was introspected

`dbus-send --system --print-reply --dest=org.ovip.uifwk / \ ...Introspect`
returns `<node name="Public"/>` + `<node name="shutdownclient"/>`; introspecting
`/Public/Broker` returns the full stock
`org.ovip.uifwk.clientbroker` interface, including:

- methods: `allocateBroker(v)`, `deallocateBroker(v)`,
  `sltApplicationIdAvailable(v,t)`, `sltInitializationDone(v)`,
  `sltStartSession(v,s,s,b)`, `sltStopSession(v)`,
  `setHMIInternalAppId(v)`, `sltAddStatusLineGroup(v,i,s)`,
  `sltRemoveStatusLineGroup(v,i,s)`, `sltRegisterInputCommand(v,v,v)`,
  `sltAlive(v,s)`, `sltMainScreenActive(v,s)`, unit/language/ambiance setters;
- signals: `sgnShowStatusLineGroup(v applicationId, i group, s qmlPath)`,
  `sgnRemoveStatusLineGroup`, `sgnRemoveStatusLineGroups`,
  `sgnInputCmdReceived`, language and keyboard signals.

So the master service the apps talk to is alive and complete. The bus-name list
in the same boot also includes `org.ovip.uifwk.screenmanagerserver`,
`com.ovip.afw.ApplicationExecutionControl(Client)`,
`com.ovip.uifwk.internalApplicationService`,
`com.contiautomotive.InfrastructureServices.DateAndTime`,
`com.contiautomotive.ssw.semfw` etc.

### The real status-line group ids and the real clock/temperature QML

`usr/lib/ovip/GroupsPlugins/libGroupsPluginInterface.so` exports the stock
`GroupArea` enum strings, including `GroupArea_StatusLine_Time`,
`GroupArea_StatusLine_Temperature`, `GroupArea_StatusLine_WHD_Climate_Left/
Right`, `GroupArea_StatusLine_WHD_Seat_Left/Right`, `..._Media`,
`..._Navigation`, `..._Phone`, `..._Radio`, `..._Connectivity`,
`..._Geolocalisation`, `..._Video`, `..._Climate`.

`usr/lib/ovip/GroupsPlugins/libInternalApplicationGroupPlugin.so` embeds the
genuine WHD group QML resources:

```
qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic.qml
qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml
qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD_DS.qml
qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic.qml
qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml
qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD_DS.qml
```

The stock status-bar QML (`.../HMIInternalApplication/qml/StatusBar/
ScreenUILogicZ5.qml`, extracted from `ui-app-data-resource.tar.gz`) shows the
groups are loaded by `GroupLoader { group: GroupProviderApi.groupStatusLineTime
... visibility: StatusLineApi.isTimeGroupVisible }`, i.e. a group only renders
after the internal-application group is added/shown and its visibility flag is
set. `CStatusLineManager::showWHDStatusBar` alone (already called) is not
enough.

### One real stock tile click in this lane

The r4 harness clicked the Music tile on the genuinely composed carousel:
- `NAC_MENU_NAV_REQUEST tile=0 seq=1 px=248 py=120` and `NAC_MENU_NAV_WAKE`
  appear (stock navigation path entered);
- **no `NAC_MENU_NAV_RESULT ok=1`** within the observation window (the known
  stock app-switch wait still blocks the HMI GUI thread after
  `applicationChanged`), and `ps` shows **no MediaApp/other app process** was
  launched (systemd is absent, so no app unit was started);
- the composed frame after the click still shows the real carousel
  (`/tmp/r4-after-click.ppm`); both status-bar windows render `nonblack=0`.

### Next steps (round 5, one boot each)

1. Populate the real status bar through the master's own API: in the HMI lane,
   call `setHMIInternalAppId` (variant) and then loop
   `sltAddStatusLineGroup(appId, group, 'qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml')`
   over the numeric group ids, watching for a sidebar window rendering
   `nonblack>0` (host side). The stock QML paths and group enum are now known,
   and the clock data source (`date-and-time`) is already running/owned on the
   bus. Same for `SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`.
2. In parallel, trace HMI's own D-Bus calls with the now-working
   `NAC_RT_DBUS_TRACE=1` preload to see whether HMI calls
   `allocateBroker`/`setHMIInternalAppId`/`sltAddStatusLineGroup` and what its
   application id is; that explains why the groups were never added and may
   supply the exact `applicationId` variant to use.
3. Apps: the AFW `registerApplication`/`CallerReference` path is still the
   blocker; keep the `NAC_RT_MODE=app` lane for that investigation.

## 3e. Round-5 findings: a real variant-capable D-Bus client, the HMI's own
## internal-application service, and why the status bar stays empty

### New guest tooling: `libNacDbusCall.so` (real libdbus, VARIANT-capable)

The image's dbus-send (dbus 1.8) cannot express the VARIANT `applicationId`
that the stock ClientBroker API takes. `emulator-rt/guest-src/nac_dbus_call.c`
is now built by `prepare_rt.py` as a `-nostdlib` shared object linked against
the **guest's real** `libdbus-1.so.3` and `libc.so.6` (NEEDED entries verified),
preloaded into a guest program. Its constructor reads
`NAC_DBUS_CALL="dest|path|interface.method|spec|..."` (specs `v:<sig>:<value>`
or `<sig>:<value>`), sends the call with the no-reply flag, prints
`SENT <interface>.<method>`, and exits.

A first zig-linked *executable* helper segfaulted on this eglibc 2.18 image
(same class of problem as the bridge: the `-nostdlib` shared-object pattern is
the one that works), and busybox does not export `dlopen`, so the final helper
links libdbus directly instead of dlopen'ing it.

### The HMI's own internal-application service API

`com.ovip.uifwk.internalApplicationService` (owned by the HMI process) exposes,
at object `/com/ovip/uifwk/internalApplicationService`, the interface
`com.ovip.uifwk.internalApplicationService` with the stock slots:

```
sltAddNotificationListItem(v,i)   sltRemoveNotificationListItem(v,i)
sltAddStatusLineGroup(i)          sltRemoveStatusLineGroup(i)
sltRemoveStatusLineGroups()       sltAddNotificationPanelGroup(i)
sltRemoveNotificationPanelGroup(i) sltRemoveNotificationPanelGroups()
sltRequestShowFOMPopup(s,s,s,i)   + org.freedesktop.DBus.Properties
```

`InternalAppPublicInterface::sltAddStatusLineGroup(qint32)` maps into
`CStatusLineManager` (the same manager the bridge already drives with
`showWHDStatusBar`). Group ids are the stock `GroupArea` enum
(0=Time, 1=Temperature, 6=Climate, 10/11=WHD seat L/R, 12/13=WHD climate L/R).

### Calls delivered, but groups still do not render

With the helper, both the master broker path (`setHMIInternalAppId`,
`sltLUCEnable`, `sltAlive`, `sltMainScreenActive`, 15x
`sltAddStatusLineGroup(v,i,qrc-path)`) and the HMI internal-service path
(7x `sltAddStatusLineGroup(i)`) were delivered in one HMI-lane boot
(`/tmp/nac-visible-6yb6l1us`; console shows `SENT ...` for every call, no
errors, QEMU clean afterwards). The status-bar windows still log
`render ... nonblack=0`.

### Root cause now pinned down

The stock status-line group handlers only expose a group once their backing
service interface is connected, and in this lane those interfaces are absent.
Straight from `libHMIInternalApplication.so.1.0.0`:

```
CTimeHandler::CTimeHandler: IDateTimeService not available!
CTimeHandler::getTime(): IDateTimeService not available! ...
IInternalApp interface is not available!
IInternalApp interface is not avalaible! / not avalible!
ISettings interface is not available!
ICommandManager not available
IAudioContextProvider interface not available!
com.ovip.afw.carinfo.DateTime
com.ovip.afw.HmiAfwk.InternalAppInterface
com.ovip.afw.HmiAfwk.SettingsInterface
com.ovip.afw.HmiAfwk.CommandManagerInterface
```

The Qt Service Framework database only registers `InternalApplicationService`
(`libInternalApplicationService.so`, `continental.services.INotificationList`,
bus `com.ovip.uifwk.internalApplicationService`). The DateTime/InternalApp/
Settings interfaces are therefore meant to be provided by a process that hosts
the AFW domain services (`libAfwDateTimeService.so`, `libHmiAfwkService.so`,
`libSettingsHmiStatusLinePlugin.so`), i.e. the ApplicationFwkCore/domain-service
side, which is exactly the side whose application registration is also broken.

### Next step (round 6)

Find and bring up the provider of `com.ovip.afw.carinfo.DateTime`,
`com.ovip.afw.HmiAfwk.InternalAppInterface` and
`com.ovip.afw.HmiAfwk.SettingsInterface` (search the domain libs for their
adaptor/registration classes and for any process that loads them), then repeat
the `sltAddStatusLineGroup(0/1)` calls: with `IDateTimeService` and
`ISettings` connected, `CTimeHandler`/`CTemperatureHandler` should mark the
clock/temperature groups visible and the genuine WHD group QML should render in
the real sidebars.

## 3f. Round-6 findings: every provider identified, the real providers are now
## running, and the exact remaining link

### The Qt Service Framework provider map (from the shipped DB, complete)

The service DB is complete (105 services, 216 interfaces). Resolving the
missing interfaces to their real providers:

| interface used by the HMI handlers | provider bus name | provider service/lib |
|---|---|---|
| `com.ovip.afw.carinfo.DateTime` | `com.contiautomotive.carinfo` | `/usr/bin/CarInfo` (`ovip-core-ssw-carinfo.service`, ExecStart=/usr/bin/CarInfo) |
| `continental.services.SettingsDataServiceInterface` | `com.ovip.interHMI.Communication.SettingsHMI` | Settings app (`/usr/bin/ovip/Settings/SettingsApp`) |
| `com.ovip.afw.HmiAfwk.{InternalApp,Settings,CommandManager,...}Interface` | `org.ovip.uifwk` | the UIFwk master (`libHmiAfwkService.so`) |

### Those real providers are now started and verified alive

`hmi-start.sh` (real-status-bar lane) now also starts `/usr/bin/CarInfo` and
`SettingsApp`. Verified in `/tmp/nac-visible-gxdawst8`:

- `NAC_RT_SIDEBAR_SERVICES_STARTED datetime=1 systemapp=1 carinfo=1 settingsapp=1`
- `ps`: `610 root {CarInfoThread} /usr/bin/CarInfo` and
  `612 root /usr/bin/ovip/Settings/SettingsApp -platform offscreen` are running;
- the private bus owns `com.contiautomotive.carinfo` and
  `com.ovip.interHMI.Communication.SettingsHMI` (the real provider names above).

`org.ovip.uifwk` is the master (already running). Its object tree exposes
`/Public/Broker` (clientbroker) but **not** the HmiAfwk interfaces under
`/Public` — the master did not register them in this lane, which is consistent
with the HMI's `IInternalApp interface is not available!` messages.

### Group adds are delivered through every reachable stock path

46 `sltAddStatusLineGroup` calls were delivered across the master ClientBroker
and the HMI `com.ovip.uifwk.internalApplicationService` (group ids 0..21 swept),
all `SENT`, no D-Bus errors — yet the status-bar windows never render content
(`nonblack=0`), i.e. adding the group through these D-Bus methods does not make
the HMI's status-line QML visible. The missing link is the HMI-side
group-visibility/data path (`InternalAppApi`/`IInternalApp` provider on
`org.ovip.uifwk`, and/or a registered internal application), which is the same
AFW registration family that blocks the real app processes.

### Honest status at the end of the round budget

Working, real (no emulator-drawn UI): stock Peugeot welcome -> real WHD
carousel in the native viewer; real compositor with the two stock 320x720
status-bar screens attached/shown; real status-bar art (`Pixel_hd`); genuine
touch clicks drive the stock navigation path and the stock payload page; the
real bus + NSM + AppFwk + master + display services + CarInfo + Settings app +
HMISystemApplication + NSC are started and observable; real app processes
(MediaApp) launch in the app lane, create their Qt/EGL window and register
their real bus names (then block on AFW registration).

Not working yet: real app screens (wayland units/systemd absent; AFW
`registerApplication`/`CallerReference` metatype blocks the app lifecycle), and
status-bar group content (clock/temperature still not rendered; group adds are
reachable but HMI's visibility/data provider path is not yet satisfied).

## 3g. Round-7/8 findings: RE-driven fixes landed; sidebar frame now renders; app registration still blocked by the relay

### RE reports (this round, all host-side RE; REA/Hopper MCP was unusable with
### `cleanup_incomplete`, so analysis used python ELF parsing + ARM BL scanning)

- `notes/RE-CALLERREF.md`: the relay failure is `QMetaType::type("CallerReference")`
  Unknown in the AFW process. Real boot registers it in the
  `CApplicationExecutionControl` ctor reached via
  `ExtensionsSupervisor::loadExtensions` → `QPluginLoader::instance()` →
  `libAEC.so::qt_plugin_instance`. Fix implemented: `libNacAfwInit.so`
  (`emulator-rt/guest-src/nac_afw_init.c`, built by `tools/prepare_rt.py`),
  preloaded into ApplicationFwkCore by `hmi-start.sh` (default on,
  `NAC_RT_AFW_INIT=0` disables): dlopens each stock extension lib and calls
  `qt_plugin_instance` + the granular `registerApplicationControlServiceTypes`
  / `registerApplicationManagementServiceTypes` / `registerContentBrokerMetaTypes`.
  First version crashed the AFW with `symbol lookup error: _ZN8QMetaType4typeEPKc`
  (direct extern reference) → switched to lazy dlsym. r8b shows the ctor chain
  now runs (`inst=0x...` for all 3 libs) but the relay error STILL fires at
  startup (before the probe) — the type registration inside the ctor is still
  not effective in this lane; the granular register*Types calls were added
  after r8b and are untested yet (r10/r9).
- `notes/RE-HMIAFKW.md`: the HmiAfwk interfaces live at
  `/com/ovip/afw/HmiAfwk/<Iface>` on `org.ovip.uifwk` (QSF path convention
  `/`+iface with `.`→`/`), published by the master's QSFW service part; trigger
  = master init after NSM mode-3/LUC plus per-client broker
  `allocateBroker`/`sltStartSession(…,isInternal=b:1)`/`setHMIInternalAppId`.
  In the lane the master still introspects to only `/Public`+`/shutdownclient`
  even after our full broker sequence (r8: LC_VERIFY shows no `/com` node), so
  `IInternalApp`/`ISettings` proxies stay invalid — but see below: the "not
  available" log lines disappeared in r8 anyway.
- `notes/RE-STATUSLINE.md`: QSF system DB is `/usr/etc/xdg/Nokia/
  QtServiceFramework_5.5_system.db` (present in the lane; `/usr` is not
  tmpfs). Visibility chain: sltAddStatusLineGroup → StatusLineSharedMemory →
  CStatusLineGroupsController → sgnTimeGroupVisibile → StatusLineApi →
  GroupLoader in ScreenUILogicZ5.qml; group data: clock from CarInfo
  (`com.contiautomotive.carinfo`, obj `/com/contiautomotive/carinfo/DateTime`),
  temperature from master SettingsInterface signals (`sgnExternalTemperature`).
  The internal-service form is 2-arg `sltAddStatusLineGroup(i group, s qmlPath)`
  — earlier rounds sent only `i` (invalid args, silently ignored).
- `notes/RE-APPSHOW.md`: full click chain (ScreenManager::requestShow → master
  `/ScreenManagerServer` → `sgnShowMainScreen(s,u)` on the app's `/Public/Broker`
  + per-app domain methods like `sltOpenMediaScreen`); app inventory table;
  winston viv-output shim FEASIBLE (LD_PRELOAD interposing ~25 `gco2D_*`/
  `gcoSURF_*`/`gcoHAL_*` symbols + `/dev/galcore` ioctls 0x7530/0x7531 +
  `/dev/fb0` fb ioctls, CPU-blitting wl_shm buffers into a shadow fb streamed
  to the host) — that would allow the REAL compositor + REAL wayland apps.

### r8/r8b boots (`/tmp/nac-visible-vg1o3i0v`, logs `/tmp/r8*_probe.log`,
### `/tmp/r8_console.txt`, frames `/tmp/r8-before.png` = Peugeot welcome,
### `/tmp/r8-after.png` = real composed WHD carousel)

- AFW init preload active; framework log now tailed to the serial console.
- App lane now waits for `org.ovip.uifwk` before launching the app.
- r8b: status-bar windows attach with the genuine WHD QML classes
  (`NAC_RT_STATUSBAR_ATTACH side=LW class=LWHDScreenUILogicZ5_QMLTYPE_7 …`) and
  one sidebar window renders `nonblack=13983` (the real Pixel_hd WHD background
  art — visible in `/tmp/r8-sb-left.png`/`r8-sb-right.png`); the main carousel
  window renders `nonblack=335891`. **First real status-bar pixels.**
- Clock/temperature text still NOT visible in the sidebars; the master still
  does not publish `/com/ovip/afw/HmiAfwk/*` after the broker sequence.
- `nac-lifecycle-probe.sh` (NSM SetApplicationMode(4)/SetNodeState(2..5)/
  SetSessionState + broker allocateBroker/sltStartSession(b:1)/
  setHMIInternalAppId/sltLUCEnable/sltAlive/sltMainScreenActive + group adds,
  broker `(v,i,s)` and internal 2-arg `(i,s)` and numeric-id variants) —
  all delivered (`SENT`), no D-Bus errors.
- r10 (in flight at doc time): same lane with `NAC_RT_DBUS_TRACE=1` (now
  propagated into the HMI process) to capture the HMI's OWN broker calls
  (allocateBroker id, sltAddStatusLineGroup call sites) and re-test the
  granular register*Types calls.

## 4. Next steps (ordered, each independently verifiable)

1. **Instrument the real D-Bus calls** with a bridge hook on
   `QDBusMessage::createMethodCall` (`NAC_RT_DBUS_TRACE=1`) preloaded into the
   app/framework/master processes, to see the exact last call the app waits on
   and the exact LUC/NSM methods the master expects.
2. **Try to complete the QtDBus metatype registration** for `CallerReference`
   in the framework process (the type is part of the loaded AFW extensions;
   if the symbol is exported by `libAEC.so`, an LD_PRELOAD helper could call
   `qDBusRegisterMetaType`-equivalent init before the adaptor emits).
3. **Start the missing real services in the lane**: `HMISystemApplication`
   (offscreen/minimalegl), `luc-manager` + the `focussed` LUC request, audio
   manager, and the persistence/extension services the manifests reference.
   Prefer running the real scripts/binaries over inventing stubs.
4. Once a real app renders, add the **multi-process display path**:
   per-process bridge stream (window id + geometry in the `NACF` header), a host
   compositor that stacks HMI + app windows, and input routing to the focused
   stream. Only then can a carousel tile click switch the visible screen to the
   real app.
5. Keep the app lane opt-in (`NAC_RT_MODE=app`, `NAC_RT_APP=...`); it must not
   affect `./run-emu.sh` / the existing witnesses until it renders a real app
   screen.

## 3h. Round-12/13/14: the real app blocker is the AFW extension/DB chain

Three consecutive app-lane boots (`evidence/r12/`, `evidence/r13/`,
`evidence/r14/`) reproduced the same failure precisely. r14 fired the stock
`sgnShowMainScreen` / `sltOpenMediaScreen` path **early** (r13's app exited
before its +60 s app-show probe ever ran) — it made no difference:

- MediaApp calls `onRegisterApplication` on
  `com.ovip.afw.ApplicationExecutionControl`, then walks a long list of real
  subsystems (`GetListMainSources`, `ListDevices`, `SetSecurityLevel`,
  `getSockAddress`, `registerResetClient`, `GetPackageVersion`, broker
  `allocateBroker`/`sltStartSession`/`sltInitializationDone`).
- It creates a real 1920x720 pbuffer (`NAC_RT_HOOK_eglCreateWindowSurface`,
  `NAC_RT_PBUFFER_CREATED=1920x720`), connects the stream
  (`NAC_RT_STREAM_CONNECTED=10.0.2.2:<port>`), and emits exactly two
  `NAC_RT_GLDIAG swap#0/#1` frames on the softpipe renderer — both **100 %
  black** (`evidence/r13/live.ppm`, `evidence/r14/live.ppm`: 0 nonblack of
  1,382,400 pixels).
- It then calls `sltStopSession` → `deallocateBroker` (twice) →
  `onUnregisterApplication` and exits cleanly (`NAC_RT_APP_EXIT=0`).
- `REGREPLY SENT` never appears in any boot, although `libNacRegReply.so` prints
  `REGREPLY armed secs=900 rule=onRegisterApplication`.

### The forged reply is probably not viable (and not needed)

- `etc/dbus-1/session.conf` explicitly **allows** eavesdropping
  (`<allow send_destination="*" eavesdrop="true"/>`, `<allow eavesdrop="true"/>`
  in `<policy context="default">`); `strings usr/bin/dbus-daemon` shows
  `libdbus 1.8.20` and the `eavesdrop='true'/'false'` diagnostic. The helper's
  match rule simply lacked `eavesdrop='true'`, so it never saw the unicast call.
- But dbus-daemon tracks pending replies and normally requires a
  `method_return`'s **sender** to be the connection the method call was
  addressed to (AFW owns
  `com.ovip.afw.ApplicationExecutionControl`). A reply forged by a third-party
  connection is likely dropped even with eavesdrop. Also the reply body
  signature is disputed: `nm -D libAEC.so` shows
  `CControlService::onRegistrationFinishedEy...` where Itanium `y` is
  `unsigned long long` (uint64), while D-Bus `y` is BYTE — the correct D-Bus
  signature may be `t((i)(i)ay)`, not `y((i)(i)ay)`. A forged reply with the
  wrong signature is rejected by QtDBus.

### The real root cause: the AFW extensions were never instantiated

Verified from the r12/r13/r14 consoles and the shipped binaries:

1. `emulator-rt/guest-src/nac_afw_init.c::DEFAULT_LIBS` lists only **3** of the
   **8** shipped AFW extensions in
   `usr/lib/ovip/AppFwk/Core/private/Extensions/`. All 8 export
   `qt_plugin_instance` (checked with `nm -D`): `libAEC.so`,
   `libAppExecControlBackendPlugin.so`, `libContentBrokerManager.so`,
   `libDatabaseAccessManagement.so`, `libPersistenceAccessManagement.so`,
   `libProfileManager.so`, `libResetManager.so`, `libSEMAppFwExtention.so`.
2. The missing two are exactly the AEC sqlite chain.
   `libDatabaseAccessManagement.so` contains `aec.db.sqlite`,
   `CDatabaseAccessManager::initializeDatabase(): Database initialized
   successfully!`, `generateAECTables()`, `onFilePathRead(): PATH:`,
   `readPersistence(): Failed to read file path from the persistence!`, and the
   recovery fallback `/tmp/aec.db.sqlite` (`ERROR RETURNED BY THE PERSISTENCE!
   SWITCHING TO RECOVERY PATH`). `libAEC.so` contains
   `CApplicationExecutionControl:IDatabaseAccessManagement dependency failed`,
   `CDatabaseHandler::onDatabasePathAvailable`, `ApplicationExecutionControl.db.sqlite`,
   and `CApplicationManager::onDatabaseReady: Could not register the AEC D-Bus
   service!`. `onDatabaseReady` is what drives
   `CallerReference::send()` — i.e. the **real** registration reply. All the
   parts are shipped: `usr/lib/qt5/plugins/sqldrivers/libqsqlite.so`,
   `usr/lib/libpersistence_client_library.so.7`, and
   `usr/share/ovip/AppFwk/InstalledApplications/*.xml`.
3. `nac_afw_init.c` defers `run_registration()` to an interposed
   `_ZN16QCoreApplication4execEv`. In **every** r12/r13/r14 console the ONLY
   `NAC_AFW_INIT` line is `NAC_AFW_INIT loaded (deferred to exec)`; none of the
   `inst=...` / `called _Z38register...` / `done CallerReference=...` lines ever
   appear. `nm -D` confirms only `libNacAfwInit.so` defines that symbol (the
   stream bridge does not), so this is not shadowing: `ApplicationFwkCore`
   simply never calls `QCoreApplication::exec()` (it uses its own loop — the
   bridge interposes `QCoreApplication::sendPostedEvents`). **The extension
   constructors have therefore never run in these boots.**
4. `hmi-start.sh` mounts tmpfs on `/Data` and extracts only `./var` and
   `./media` from the asset tarballs. `libpersistence_client_library.so.7`
   expects `/Data/mnt-wt` (write-through), `/Data/mnt-rd`, `/Data/mnt-c`,
   `/Data/public/efs`, `/Data/shared/public` — all **empty** in the lane, so
   `pclFileCreatePath` cannot return a persistence file path and the AEC DB is
   never created.

Fix (two halves, both RAM/disposable): load all 8 stock extensions at a point
that actually runs (constructor, plus a `QEventLoop::exec` fallback), and make
the `/Data/mnt-*` persistence paths writable before `ApplicationFwkCore`
starts. Then the real AFW opens its real sqlite DB and sends the real reply from
its own connection; no forging and no fake UI. r15 (`evidence/r15/`) is the
witness that must show `Database initialized successfully!`, `onDatabaseReady`,
sustained GL swaps and nonblack real QML pixels.

## 3i. ROUND-17/18 BREAKTHROUGH — real MediaApp QML renders in QEMU

**All prior rounds never produced a single non-black pixel from a real app
process. r18 does.** `evidence/r18/app-live.png` (1920x720, 10,395 non-black
pixels) shows the genuine stock Media screen: `Sort: Artist`, `OPTIONS`,
`List`, `SOURCES` and the real blue separator rules. That frame is rendered by
the shipped ARM binary `/usr/bin/ovip/Media/MediaApp` under `minimalegl` +
softpipe and streamed to the macOS viewer by `libNacStreamBridge.so`. No
emulator-drawn UI is involved.

### Why it finally worked (four fixes, all RAM/disposable)

1. **Eavesdropping cannot deliver method calls in dbus 1.8.20.** r16 armed the
   helper with `eavesdrop='true'` and a real `DBusError` check
   (`REGREPLY_ADDRULE_OK`), and the loop was provably alive (`REGREPLY_TICK`
   for 2700 ticks) — but `seen=1` (only the `NameAcquired` signal). A unicast
   `METHOD_CALL` is routed by the daemon only to the owner of its destination.
   Therefore a **third-party** forged `method_return` is impossible on this
   daemon, regardless of session.conf's `<allow eavesdrop="true"/>`.
2. **The helper now OWNS `com.ovip.afw.ApplicationExecutionControl`.** In the
   `app` / `combined` lanes `hmi-start.sh` does not start the real
   `ApplicationFwkCore` (gated by `NAC_RT_AEC_DEBUG=1`, default on in those
   lanes); `libNacRegReply.so` calls `dbus_bus_request_name()` and receives the
   calls as the **addressed recipient**. Its `method_return` therefore has
   `sender == will_send_reply` and the daemon accepts it. Every other method
   addressed to that name gets an empty `method_return` so callers never block.
   This is an explicitly allowed DEBUG stand-in for one backend service whose
   AEC sqlite DB cannot initialise in RAM-only mode; the real AFW and all other
   real services still run in the `hmi` lane (`NAC_RT_AEC_DEBUG=0`).
3. **Correct reply body:** `t((i)(i)ay)` — D-Bus `t` (UINT64) appId, not `y`
   (BYTE). Itanium-mangling `y` in
   `CControlService::onRegistrationFinishedEy...` means `unsigned long long`;
   RE-REGDONE.md's leading `y` conflated the two alphabets. appId=1 (non-zero).
   The old code also passed the SAME `DBusMessageIter*` as parent and sub to
   `open_container`/`close_container`; that was fixed to three separate slots.
4. **The helper holds the name for the whole session.** r17 proved the reply
   works (`REGREPLY SENT to=:1.373 ... answered=2` and the app called
   `sltApplicationIdAvailable`), but the helper hit its 900 s limit and
   `_exit(0)` → `REGREPLY_DONE` → name released →
   `CControlService:onServiceUnregistered: The service provider is no longer
   available!` → `onControlError(2)` → app quit. r18 raises the lifetime to
   36,000 s (10 h) and the tick log to every 1000 ticks.

Also fixed this round: `nac_regreply.c` used
`dbus_connection_read_write_dispatch()` followed by
`dbus_connection_pop_message()`; dispatch consumes queued messages, so the
helper never saw anything. It now uses `dbus_connection_read_write()` (no
dispatch). `nac_afw_init.c` was found to hang in `qt_plugin_instance()` on
`libAEC.so` when run from an LD_PRELOAD constructor, so the 8-extension ctor
registration is disabled by default (`NAC_RT_AFW_NATIVE=1` re-enables it for
experimentation); the real AFW starts untouched.

### Verified chain (r18 console / DLT)

```
REGREPLY_NAME_OWNED name=com.ovip.afw.ApplicationExecutionControl rc=1
REGREPLY SENT to=:1.373 reply_serial=6 out=6 sig=t appid=1 answered=2
NAC_DBUS_CALL ... method=sltApplicationIdAvailable        <- registration done
NAC_RT_GLDIAG swap#0/#1/#2 ... renderer=Gallium 0.4 on softpipe
```
The Media screen is a static QML view (no media sources in the disposable
emulator, which the user explicitly allowed as debug/mock data), so QtQuick
only swaps when something changes — 3 swaps is expected, not a failure.

## 5. Honest limits of this round

- No real app pixel was proved yet: MediaApp's swaps were blank/black; it blocks
  in the lifecycle handshake before drawing its UI.
- The "APP WITNESS PASS" printed by the temporary `/tmp/app_t1.py` harness was
  **spurious**: the harness treats a child exit code as success. MediaApp was
  still alive and blocked (`/proc/898/wchan=poll_schedule_timeout`). The next
  harness must assert rendered pixels.
- Nothing here is vehicle-tested (`vehicle_tested=false`, `installable=false`).
