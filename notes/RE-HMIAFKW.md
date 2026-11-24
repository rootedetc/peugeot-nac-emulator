# RE-HMIAFKW: where/when the HmiAfwk domain interfaces appear on `org.ovip.uifwk`

Target image: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (ARM32, prelinked).
Method note: REA/Hopper MCP provider failed with `cleanup_incomplete` (non-retryable) and no
host disassembler exists, so all analysis below is host-side: python ELF parsing +
ARM/Thumb BL/literal-pool scanning (`decomp/hmiafek/elftool.py`, `callgraph.py`, `symrun.py`),
`strings -a`, and the QSF sqlite DB. Evidence dumps: `decomp/hmiafek/evidence-symbols.txt`,
`evidence-qsfw-path.txt`, `evidence-broker-xml.txt`.

## 1. Service descriptor: what "the HmiAfwk interfaces on org.ovip.uifwk" are

`usr/share/ovip/AppFwk/Hmi/HmiAfwkService.xml` and the QSF system DB
(`usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db`, table `Service`/`Interface`/`InterfaceProperty`)
define **one service `HmiAfwkService`**, filepath
`/usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so`, description "Services provided by UIFwk", with
7 interfaces, all `servicetype=system`, `bustype=dbus_system`, **`busname=org.ovip.uifwk`**:

| interface | capability |
|---|---|---|
| `com.ovip.afw.HmiAfwk.SettingsInterface` | – |
| `com.ovip.afw.HmiAfwk.SettingsSetInterface` | HMISettingsSet |
| `com.ovip.afw.HmiAfwk.CommandManagerInterface` | – |
| `com.ovip.afw.HmiAfwk.AppDarkModeInterface` | HMIDarkModeInput |
| `com.ovip.afw.HmiAfwk.LUCInterface` | – |
| `com.ovip.afw.HmiAfwk.InternalAppInterface` | UIFwkInternalApp |
| `com.ovip.afw.HmiAfwk.WidgetSettingsInterface` | – |

DB row: `Service {418c95b9-…} 'HmiAfwkService' '/usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so'`,
InterfaceProperty rows give each interface `c_busname=org.ovip.uifwk, c_servicetype=system, c_bustype=dbus_system`.

## 2. Object paths (QSF convention, confirmed in binary)

QSFW builds the D-Bus object path as **`/` + interfaceName with `.`→`/`**
(`libQt5ServiceFramework.so.5.3.0`):
- server/publish side `QRemoteServiceRegisterDBusPrivate::registerServiceDBus` @ `0x36b3b3f8`:
  `MOV r0,#0x2f` (`/`) @ `0x36b3b8f8`, `Entry::interfaceName()` @ `0x36b3b914`,
  `QString::replace(QChar('.'), QChar('/'), CaseSensitive)` @ `0x36b3b9c4–0x36b3b9d4`
  (`MOV r1,#0x2e`, `MOV r2,#0x2f`), then `registerService` @ `0x36b3b514` and
  `registerObject` @ `0x36b3babc`. Disassembly in `decomp/hmiafek/evidence-qsfw-path.txt`.
- client side `QRemoteServiceRegisterPrivate::proxyForService` @ `0x36b3c4cc`: same
  `/` + interfaceName + replace(`.`,`/`), then `QDBusInterface` ctor + `isValid`.

So on `org.ovip.uifwk` the HmiAfwk objects live at:

```
/com/ovip/afw/HmiAfwk/SettingsInterface
/com/ovip/afw/HmiAfwk/SettingsSetInterface
/com/ovip/afw/HmiAfwk/CommandManagerInterface
/com/ovip/afw/HmiAfwk/AppDarkModeInterface
/com/ovip/afw/HmiAfwk/LUCInterface
/com/ovip/afw/HmiAfwk/InternalAppInterface
/com/ovip/afw/HmiAfwk/WidgetSettingsInterface
```

## 3. Which process registers them, and which function

Only `stdOVIPuser` may own `org.ovip.uifwk`
(`etc/dbus-1/system.d.closed/org.ovip.uifwk.conf`: `<allow own="org.ovip.uifwk"/>` under
`policy user="stdOVIPuser"`), and D-Bus activation for that name maps to the master
(`usr/share/dbus-1/system-services/org.ovip.uifwk.service` →
`SystemdService=ovip-sys-hmi-uifwkmasterprocess.service`, see RE-APPSHOW.md §1.2).
**Provider process = `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess`** (the only process that
owns the name). It `NEEDED`-links `libHmiAfwkService.so.1`, `libHmiAfwkBase.so.1`,
`libHmiAfwkDependencyStubs.so.1`, `libHmiCommon.so.1` (python ELF NEEDED parse), and imports
`uifwk::registerUIFwkTypes()` from libHmiAfwkService.

Name + broker registration happens in the master binary itself:
`CUIFwkMasterProcess::sltHMIMasterInitialized` @ `0x0000f6a0` (1556 bytes):
`QDBusConnection::systemBus()` @ `0xf768` → `new ClientBroker(HMIMaster)` @ `0xf788` →
`registerObject` @ `0x0000f7a8` (path = `UIFWK_OBJECT_PUBLIC_BROKER_NAME` = `"/Public/Broker"`,
exported by `libHmiCommon.so.1.0.0` @ `0x375d598c`, string @ `0x375bd878`) →
`HMIMaster::setBroker` @ `0xf878` → `registerService` @ `0x0000f88c`
(name = `UIFWK_DBUS_SERVICE_NAME` = `"org.ovip.uifwk"`, libHmiCommon @ `0x375d5990`, string @
`0x375bd868`) → `sd_notify`. The second registerObject/registerService pair @ `0x1f204`/`0x1f3d8`
sits inside `NSMWrapper::sltSessionRegistered` @ `0x1d8f0` and registers
`org.ovip.uifwk.hmilc` + `/shutdownclient` (+ NSM consumer `/org/genivi/NodeStateManager/Consumer`).
These are the **only** `registerObject`/`registerService` call sites in the master binary
(full undef list dumped: 170 imports, only those QDBusConnection entries).

The HmiAfwk adaptor objects themselves are the plugin classes of `libHmiAfwkService.so.1.0.0`:
`HmiAfwkService::createInstance(QServiceInterfaceDescriptor)` @ `0x376e2d78` switches on
`descriptor.interfaceName()` against the literal strings at `0x376ff528–0x376ff62c`
(`com.ovip.afw.HmiAfwk.SettingsInterface` … `…InternalAppInterface`) and returns
`uifwk::SettingsImpl` @ `0x376e6c00`, `SettingsSetImpl` @ `0x376e8e10`, `CommandManagerImpl`
@ `0x376f59d4`, `AppFwkDarkModeCommandImpl` @ `0x376eca9c`, `LastUserContextImpl` @ `0x376ed3b0`,
`WidgetSettingsImpl` @ `0x376eebbc`, `InternalAppImpl` @ `0x376f1f9c` (all ctors take
`ClientBrokerProxy*, ClientIdentification::ClientId&`). `HmiAfwkService::connectToService`
@ `0x376e1f94` creates `ClientBrokerProxy(UIFWK_DBUS_SERVICE_NAME, UIFWK_OBJECT_PUBLIC_BROKER_NAME,
systemBus)` @ `0x376e20e8` and performs the broker allocation over D-Bus
(`callWithArgumentList` @ `0x376e22f0/0x376e2450/0x376e2508`), logging
`"]::connectToService() Allocation finished"` (`0x376ff498`) or
`"]::connectToService] Service not available"` (`0x376ff4c4`); `"DBus not available"` @ `0x37701180`.
(See `decomp/hmiafek/evidence-symbols.txt`.)

Caveat (honest): no shipped binary imports a QSFW *publish* API
(`QRemoteServiceRegister::*`/`QServiceManager::registerService` — whole-rootfs scan found zero
importers), so the `/com/ovip/afw/HmiAfwk/*` objects are registered by QSFW's DBus register path
(`libQt5ServiceFramework.so.5.3.0` `0x36b3b3f8`) inside whichever process publishes
`HmiAfwkService` under its `c_busname` — i.e. the master, which owns `org.ovip.uifwk`. The master
binary proper only registers `/Public/Broker` + `/shutdownclient`; the HmiAfwk publish is the
QSFW-service part of the master's startup. The master's `sltHMIMasterInitialized` itself is
triggered by `HMIMaster::sgnHMIMasterInitialized`, emitted from
`HMIMaster::notifyHMIMasterInitialized` @ `0x37761a08` (libHMIMasterLib), called from
`HMIMaster::onUserChangeDetected` @ `0x37761c9c` @ `0x37761ed8` — i.e. **after the LUC/user-context
detection**, with NSM driving it via `HMIMaster::sltMode3Active` @ `0x37762230` /
`sltNSMSyncFinished` @ `0x37761c4c` (NSM `LifeCycleConsumer` on the master).

## 4. Trigger chain on the bus (master side, all in libHMIMasterLib.so.1.0.0)

`ClientBrokerAdapter` (the D-Bus adaptor for `/Public/Broker`, iface `org.ovip.uifwk.clientbroker`,
embedded XML @ `0x3781e…` in libHMIMasterLib, extracted in `decomp/hmiafek/evidence-broker-xml.txt`)
forwards to `ClientBroker`:

- `allocateBroker(v applicationId)` → `ClientBroker::allocateBroker(ClientId)` @ `0x3779120c`:
  creates `BrokerDescriptor` in the client map (no NSM gate).
- `sltStartSession(v applicationId, s name, s baseService, b isInternal)` →
  `ClientBroker::sltStartSession(ClientId,…)` @ `0x37789704`; when the id matches the internal-app
  pattern it calls `HMIMaster::setHMIInternalApplicationClient` @ `0x37789acc`.
- `setHMIInternalAppId(v applicationId)` → `ClientBroker::setHMIInternalAppId(QDBusVariant)`
  @ `0x3778a2a4` → `HMIMaster::setHMIInternalApplicationClient(ClientId)` @ `0x3778a378`.
- `HMIMaster::setHMIInternalApplicationClient` @ `0x37763328` stores the id and calls
  `resendCachedStatusLineGroups(ClientId)` @ `0x3776306c` — which emits
  `sgnShowStatusLineGroup(v,i,s)` to the internal-app client.

So the **internal-app adaptors (InternalAppImpl etc.) become "live" for a client once that client
has done `allocateBroker` + `sltStartSession(…, isInternal=true)` / `setHMIInternalAppId`** on
`/Public/Broker`, and the master has reached its initialized state (NSM mode 3 / LUC).

## 5. Why the interfaces are absent in our QEMU lane

In the lane, `org.ovip.uifwk` introspects to only `/Public` + `/shutdownclient` (REAL-APPS.md §3d–3f) —
no `/com/ovip/afw/HmiAfwk/*`. The HMI client side resolves the interfaces via
`GenericServiceClient::connectToService(serviceName=UIFWK_APPFWK_SERVICE_NAME="HmiAfwkService",
interfaceName="com.ovip.afw.HmiAfwk.InternalAppInterface", …)`
(`GenericServiceClientPriv::connectToService` @ `0x3754acb8` in
`usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0`: `QServiceFilter` →
`ServiceManager::findInterfaces` @ `0x3754afdc` → `loadInterface(descriptor)` @ `0x3754b2c4` →
`new ServiceWatcher(descriptor)` @ `0x3754b518`). `ServiceWatcher`
(`libAfwServiceMgt.so.1.0.0` ctor @ `0x36c578fc`) reads `c_bustype`/`c_busname`; for
`dbus_system` it watches `c_busname` on the **system bus**
(`QDBusConnection::systemBus` @ `0x36c57a84`, `QDBusServiceWatcher`; `isAlive` @ `0x36c58104` =
`QDBusConnectionInterface::isServiceRegistered(org.ovip.uifwk)`).
QSFW `QServiceManager::loadInterface` @ `0x36b59ccc` takes the inter-process branch for
system scope → `loadInterProcessService` @ `0x36b578bc` → `proxyForService` @ `0x36b3c4cc`,
which builds the proxy to `org.ovip.uifwk` at `/com/ovip/afw/HmiAfwk/<Iface>` and checks validity —
**that object does not exist in the lane, so the proxy is invalid and `getInterface()` returns
null** → the HMI logs `"IInternalApp interface is not available!"`
(`CTimeHandler::reconnectToInternalInterface` @ `0x37914c38`, warning @ `0x37914e40`;
`CStatusLineManager::sltInternalAppInterfaceChanged` @ `0x378fda94`; libHMIInternalApplication.so.1.0.0).
I.e. the failed condition in the lane is: **master owns `org.ovip.uifwk` and serves
`/Public/Broker`, but the HmiAfwk service objects are never published on the name** (the
publish/LUC trigger path didn't complete), so the QSFW dbus_system proxies are invalid.

## 6. Concrete D-Bus call sequence to drive registration in the lane

Use the variant-capable helper built from `emulator-rt/guest-src/nac_dbus_call.c`
(preloaded `-nostdlib` .so; env `NAC_DBUS_CALL="dest|path|interface.method|spec|…"`,
spec `v:<sig>:<value>` = variant-wrapped basic type, `<sig>:<value>` = plain; prints `SENT …`).
All broker calls: `dest=org.ovip.uifwk`, `path=/Public/Broker`, `iface=org.ovip.uifwk.clientbroker`,
applicationId variant typically a string, e.g. `v:s:HMIInternalApplication`:

```sh
# 0) NSM first so the master reaches "initialized" (HMIMaster::sltMode3Active / sgnHMIMasterInitialized
#    -> sltHMIMasterInitialized registers org.ovip.uifwk + /Public/Broker):
NAC_DBUS_CALL="org.genivi.NodeStateManager|/org/genivi/NodeStateManager/LifecycleControl|org.genivi.NodeStateManager.LifecycleControl.SetApplicationMode|i:4"
NAC_DBUS_CALL="org.genivi.NodeStateManager|/org/genivi/NodeStateManager/LifecycleControl|org.genivi.NodeStateManager.LifecycleControl.SetNodeState|i:3"   # LucRunning
NAC_DBUS_CALL="org.genivi.NodeStateManager|/org/genivi/NodeStateManager/LifecycleControl|org.genivi.NodeStateManager.LifecycleControl.SetNodeState|i:5"   # FullyOperational
NAC_DBUS_CALL="org.genivi.NodeStateManager|/org/genivi/NodeStateManager/Consumer|org.genivi.NodeStateManager.Consumer.SetSessionState|s:HmiSessionState|i:2"  # Active

# 1) broker registration as the HMI internal app (triggers HMIMaster::setHMIInternalApplicationClient
#    -> resendCachedStatusLineGroups; broker XML args in decomp/hmiafek/evidence-broker-xml.txt):
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.allocateBroker|v:s:HMIInternalApplication"
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltStartSession|v:s:HMIInternalApplication|s:HmiSessionState|s:HmiSessionState|b:1"
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltInitializationDone|v:s:HMIInternalApplication"
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.setHMIInternalAppId|v:s:HMIInternalApplication"   # KEY trigger
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltLUCEnable"
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltAlive|v:s:HMIInternalApplication|s:HmiSessionState"
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltMainScreenActive|v:s:HMIInternalApplication|s:HmiSessionState"

# 2) status-line groups (master then emits sgnShowStatusLineGroup -> HMI CStatusLineManager):
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltAddStatusLineGroup|v:s:HMIInternalApplication|i:0|s:qrc:/InternalGroups/SETTINGS_0001_Group_TimeLogic_WHD.qml"
NAC_DBUS_CALL="org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.sltAddStatusLineGroup|v:s:HMIInternalApplication|i:1|s:qrc:/InternalGroups/SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml"
# (group ids from GroupArea enum in libGroupsPluginInterface.so: 0=Time, 1=Temperature, 6=Climate,
#  10/11=WHD seat L/R, 12/13=WHD climate L/R; sweep as in REAL-APPS.md §3f if unsure)

# 3) verify:
dbus-send --system --print-reply --dest=org.ovip.uifwk / Introspect          # expect com/ child now
dbus-send --system --print-reply --dest=org.ovip.uifwk /com/ovip/afw/HmiAfwk/InternalAppInterface Introspect
```

Note: `sltStartSession`'s 4th arg is `isInternal` (b) — pass `b:1` for the internal app so
`ClientBroker::sltStartSession` takes the `setHMIInternalApplicationClient` branch @ `0x37789acc`.
If the lane's master never publishes the QSFW objects even after this, the fallback is to register
the objects directly from any guest process is **not** possible under a name the master owns —
the only owner is the master, so the trigger must go through `/Public/Broker` as above (or the lane
must run the real LUC/systemd path so `onUserChangeDetected` fires).

## 7. InternalAppInterface and siblings — full member lists (from dynsym metaobjects of libHmiAfwkService.so.1.0.0)

`com.ovip.afw.HmiAfwk.InternalAppInterface` (`uifwk::IInternalApp` + `uifwk::InternalAppImpl`):

- **signals** (master→client):
  `sgnShowStatusLineGroup(ClientId, int group, QString qmlPath)` — D-Bus `(v,i,s)`
  `sgnRemoveStatusLineGroup(ClientId, int, QString)` — `(v,i,s)`
  `sgnRemoveStatusLineGroups(ClientId)` — `(v)`
  `sgnShowPanel(internalapp::Panel)` — `(i)` ; `sgnHidePanel(internalapp::Panel)` — `(i)`
  `sgnNotifyHKAction(bool hkIgnored, bool muteRequest)` — `(b,b)`
  `sgnUpdatePrivacyDisclaimer(bool)` — `(b)`
  `sgnDateTimeDispChanged()` ; `sgnIceWarningChanged(bool)`
- **methods** (client→master, on InternalAppImpl):
  `getScreenResolution():EScreenResolutionType`, `isIceWarningActive():b`, `isOffBoardStateActive():b`,
  `isClimateStateActive():b`, `isDateTimeDisp():b`, `displayDisclaimer():b`, `getSystemTimeOffset():i`,
  `requestPrivacyDisclaimer()`, `setHMIInternalAppId()`, `sltLUCEnable()`,
  `sltSetFirstTimeRunupIsDone()`, `sltForceInputNotification(int)`, `sltDarkModeEnable(bool)`,
  `sltValidateDisclaimerChoice(quint8)`, `sltLoadingPanelWasHidden()`,
  `sltEmitShowPanel(int)`, `sltEmitHidePanel(int)`,
  `sltEmitShowStatusLineGroup(QDBusVariant,int,QString)`, `sltEmitRemoveStatusLineGroup(QDBusVariant,int,QString)`,
  `sltEmitRemoveStatusLineGroups(QDBusVariant)`, `sltNotifyHKAction(bool,bool)`,
  `sltSettingsValueChanged(QDBusVariant,QDBusVariant)`, `sltSendInitialNotifications()`

**There is no `setStatusLineGroupVisible` method** — status-line group visibility is driven purely by
the `sgnShowStatusLineGroup`/`sgnRemoveStatusLineGroup(s)` signals (emitted by the master from
`HMIMaster::addStatusLineGroup`/`resendCachedStatusLineGroups` @ `0x37762d08`/`0x3776306c` after
`sltAddStatusLineGroup` on the broker), and the HMI's `CStatusLineGroupsController` visibility flags
come from `CStatusLineManager::sltInternalAppInterfaceChanged` @ `0x378fda94` (which is what needs the
interface to be valid).

`com.ovip.afw.HmiAfwk.SettingsInterface` (`uifwk::ISettings` + `SettingsImpl`):
- getters: `getDateFormat, getTimeFormat, getLanguage, getLanguageList, getUnitsLanguageAvailability,
  getDistanceUnit, getVolumeUnit, getConsumptionUnit, getTemperatureUnit, getExtTemperatureAvailability,
  getExtTemperature():i, getAnimation, getScrolling, getCarline, getPrivacyMode,
  getPrivacyModeAvailability, getCurrentAmbiance, getAmbianceInfoList`
- signals: `sgnLanguage(ELanguage)`, `sgnLanguageChanged()`, `sgnLanguageList()`, `sgnUnitsLangAvailability()`,
  `sgnAmbiance()`, `sgnAnimation()`, `sgnScrolling()`, `sgnCarline()`, `sgnDateFormat(EDateFormat)`,
  `sgnTimeFormat(ETimeFormat)`, `sgnDistanceUnit`, `sgnVolumeUnit`, `sgnConsumptionUnit`,
  `sgnTemperatureUnit`, **`sgnExternalTemperature(int)`**, `sgnExtTemperatureAvailability(...)`,
  `sgnPrivacyModeChanged(...)`, `sgnPrivacyModeAvailabilityChanged(bool)`, plus internal
  `sltLanguageChanged(QDBusVariant,QString)`, `sltSettingsValueChanged(QDBusVariant,QDBusVariant)`,
  `sltSendInitialNotifications()`.

`SettingsSetInterface` (SettingsSetImpl methods): `setLanguage(ELanguage)`, `setVolumeUnit`,
`setDistanceUnit`, `setConsumptionUnit`, `setTemperatureUnit`, `setAnimation(bool)`, `setScrolling(bool)`,
`changeAmbiance(uint)`, `setPrivacyMode(...)`, `deactivatePolysensorialAmbiance()`.
`CommandManagerInterface`: `registerInputCommand(SInputLine,SOutputLine)`, `inputEventConsumed(EHnetFlux,EPressType)`,
`generateInputEvent(...)`; signal `sgnInputCmdReceived(SOutputLine,SExtraParam)`.
`LUCInterface`: `sltAlive(QString)`, `sltMainScreenActive(QString)`; signal `sgnShowMainScreen(QString,uint)`.
`WidgetSettingsInterface`: `setKeyboardLanguage/setKeyboardOrder(y)/setKeyboardCaps(b)/setKeyboardState(y)` +
getters; signals `sgnKeyboard*`. `AppDarkModeInterface`: `setRequestDarkMode(bool)`.

Sibling service (HMI-owned, for contrast): `InternalApplicationService` →
`libInternalApplicationService.so`, busname `com.ovip.uifwk.internalApplicationService`, object
`/com/ovip/uifwk/internalApplicationService` (hardcoded in `libInternalApplicationAdaptor.so`;
registered by the HMI process via `InternalApplicationServiceRegister::registerService` @
`0x37919d84` → `ServiceManager::loadAdaptor`), interfaces `continental.services.INotificationList/
IStatusLine/INotificationPanel/IForgeOfMobility` with slots `sltAddStatusLineGroup(i)` etc.

## 8. Files / addresses index (evidence)

- master `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess`: `sltHMIMasterInitialized` @0xf6a0,
  registerObject @0xf7a8 (/Public/Broker), registerService @0xf88c (org.ovip.uifwk),
  NSM register pair @0x1f204/0x1f3d8 (/shutdownclient, org.ovip.uifwk.hmilc).
- `usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0`: createInstance @0x376e2d78,
  connectToService @0x376e1f94, InternalAppImpl ctor @0x376f1f9c, setHMIInternalAppId @0x376f4b50,
  iface-name strings @0x376ff528–0x376ff62c, "Service not available" @0x376ff4c4.
- `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0`: ClientBroker @
  allocateBroker 0x3779120c, sltStartSession 0x37789704, setHMIInternalAppId 0x3778a2a4,
  HMIMaster::setHMIInternalApplicationClient 0x37763328, addStatusLineGroup 0x37762d08,
  resendCachedStatusLineGroups 0x3776306c, notifyHMIMasterInitialized 0x37761a08,
  clientbroker introspection XML @0x377dfef0–0x377e226e (in decomp/hmiafek/evidence-broker-xml.txt).
- `usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1.0.0`: exports UIFWK_DBUS_SERVICE_NAME @0x375d5990
  ("org.ovip.uifwk" @0x375bd868), UIFWK_OBJECT_PUBLIC_BROKER_NAME @0x375d598c ("/Public/Broker"
  @0x375bd878), UIFWK_APPFWK_SERVICE_NAME @0x375d5988 ("HmiAfwkService" @0x375bd888).
- `usr/lib/libQt5ServiceFramework.so.5.3.0`: path convention funcs @0x36b3b3f8 (server),
  0x36b3c4cc (client); loadInterface @0x36b59ccc; loadInterProcessService @0x36b578bc;
  loadInProcessService @0x36b57b9c.
- `usr/lib/ovip/AppFwk/Core/libAfwServiceMgt.so.1.0.0`: ServiceWatcher ctor @0x36c578fc,
  isAlive @0x36c58104, ServiceManager::loadAdaptor @0x36c56c08, loadInterface @0x36c55bb8.
- `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0`: GenericServiceClientPriv::
  connectToService @0x3754acb8, serviceStarted @0x3754bb30, loadInterface @0x3754ac60.
- `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0`:
  CTimeHandler::reconnectToInternalInterface @0x37914c38, CStatusLineManager::
  sltInternalAppInterfaceChanged @0x378fda94, InternalApplicationServiceRegister::registerService @0x37919d84.
