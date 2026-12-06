# Climate upstream dependencies — what must be up before the climate service registration succeeds (B4 / G4)

**Worker:** W29 · **date:** 2026-12-06 · **branch:** `zeron/orch-re-climate-deps`
**Mode:** OFFLINE static RE only (no QEMU, no gate slot/lock, no `prepare_rt`, no
runtime run of any kind, no firmware/QML/binary edits).
`vehicle_tested=false`, `installable=false`.

Firmware root for every pin (read-only):
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (relative to the
monorepo root). All addresses are **file VMAs of the shipped ELF**.

---

## Verdict (up front)

1. **The registration call itself is not gated by any D-Bus service.** In this
   build the only test before `ClimateDataServiceRegister::registerService()`
   does its D-Bus work is `m_pServiceImpl != 0` (guard `0x378d3b68`), and that
   pointer is unconditionally assigned in the same class's constructor
   (`0x378d32e4`, `new ClimateDataServiceDBusServer`). No sensor, profile,
   persistence or display call sits between function entry and that guard: the
   entry block is a logger call, then the guard. The guard is defensive and is
   **dead code in this binary** (observation, addresses below).
2. **What actually gates success is local, not a bus name:**
   **(a)** the process must start and reach `main()` (display/platform chain,
   section 3.1); **(b)** the QSF *local* service database must resolve the
   `ClimateHMIServiceAdaptor` row and `dlopen` the adaptor plugin
   (`0x378d3594`/`0x378d3878`; DB + rows pinned, §4 row 8); **(c)** the D-Bus
   system bus must be running and the policy must allow owning
   **`com.ovip.hmi.ClimateService`** (the adaptor registers that name, not
   `…ClimateHMIService`; §4 row 9).
3. **Everything the ctor touches before the guard is best-effort.** The HMI
   master (`org.ovip.uifwk`), its QSF in-process interfaces
   (`com.ovip.afw.HmiAfwk.CommandManagerInterface`, `…LUCInterface`,
   `…SettingsInterface`, `IUniverse`) and the sensor plane are contacted before
   the guard; their absence is logged and does not abort the ctor or prevent
   registration (§4 rows 4–6, §4.1–4.3). Telecoding/PAS is **not on this path
   at all** (zero `pcl*`/`pers_admin`/`org.genivi.persistence` imports in all
   four climate artifacts, §4 row 10).
4. **The emulator currently probes the wrong name.** The app owns
   `com.ovip.hmi.ClimateService`; `nac-tile-apps.sh` waits for and shows via
   `com.ovip.hmi.ClimateHMIService` (lines 1009/1033 and 1043–1044 of main's
   script; also at `climate_report` ~line 399 in W5's branch). A correct
   registration would therefore still be reported as `no owner`. This is the
   most probable non-service cause of B4's observed symptom and is testable in
   one boot (section 7).

**Single next observation:** one master-owning gated boot whose app log is
visible (W5 run9 rebuild + `NAC_TILE_CONSOLE_TRACE=1`) and whose owner probe
checks **both** names. Read the first `ClimateDataServiceRegister::registerService`
/ `Interface found` / `Service was registered over systemBus` lines (section 7).

---

## 1. Artifacts, pins and evidence

| role | path in rootfs | SHA-256 | size |
|---|---|---|---|
| Climate app | `usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication` | `c53c7bce6ebc17bac05bf7fdc02b24d723f930db69e3b29ee8f6ed467d813780` | 1 022 616 B |
| HMI climate lib (register + ctor) | `usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0` | `af55c63b26a11852a126c8d99c8f61fc8998a67efa84a85278ed8d6e5f3099ce` | — |
| Climate adaptor plugin | `usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so` | `9aa05d6c4112f98532f936e64a0f3408ca90d4a560118718963b4d067bc97942` | 58 296 B |
| Climate broker (client side) | `usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceBrokerLib.so` | `8ce204f60d63ad6a331064fd484fbce4a97ec4d4291ab31b3c2c56a2867766b5` | — |
| App-logic/HMI base | `usr/lib/ovip/UIFramework/HMIApplicationBaseClass/libHMIApplicationBaseClassLib.so.1.0.0` | `7acf4d9fcc71055a96e4cc3a3a2b8e87d4c3608540b24ae23a82d2fefe86c2f0` | — |
| HMI master client | `usr/lib/ovip/UIFramework/HMIMasterClientLib/libHMIMasterClientLib.so.1.0.0` | `61ae34c1db657799595cf057ce6b6d1bbbea3e6be1fc2b2382d2ae7dd807fd04` | — |
| HmiAfwkBase | `usr/lib/ovip/AppFwk/Domains/libHmiAfwkBase.so.1.0.0` | `4bbe2cd2a9b66354e3aff4823181aad3c1967c82a65df2a851737bdf7ba4d11f` | — |
| Screen manager lib | `usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0` | `c39051c79f12341fa387b40da2f516ffb798df21eea35303ee65bb6f5ca96d25` | — |
| Sensor plugin (client side) | `usr/lib/ovip/AppFwk/Domains/libAfwSensorFwService.so` | `079d0f467ea7b98ee2a748d6570c2fc94be3cdf36870a19ae9e483bb42926b3a` | — |
| Sensor registry app lib | `usr/lib/ovip/Vehicle/libSensorFwkLoaderApp.so.1.0` | `a779c8a75bca8dc3c7e1847128c53bbd85c16aba421757cd18371fb3e3e24310` | — |
| Temperature API | `usr/lib/libclimateapi.so.1.0.0` | `1bf64ed1651490db6f1bb8c04ff82ea30b5db4ff302a53d0cd78ec607723fd51` | — |
| SSW ERG/persistence access | `usr/lib/libssw_pers_erg_access.so.0.0.0` | `87b4b6ff7f4a2d1107b1f05fd1e0acc0cee00305241b8cdb9426ec493e3f59b6` | — |
| QSF runtime | `usr/lib/libQt5ServiceFramework.so.5.3.0` | `8548201d7a40d7aa17aabf4885d8a086bcb8cc7e53adc58accee4e7f9f08500c` | — |
| Qt core (runtime version) | `usr/lib/libQt5Core.so.5.5.0` (`qVersion()` = `5.5.0`) | `a08bccc1aaafe761036a6bdd2aa5b18c1f1e12a104138e08246bfb9d0b4d67fd` | — |
| QSF service DB | `usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` | `6aa34532c5dc7885c3e4cfadca30ecdb4a29020ade9bd1e1316d5395e4c5ad42` | 205 824 B |
| climate unit | `etc/systemd/system/ovip-sys-veh-climate.service` | `24c0c8fb4299afdce8278e72933d9d769ec31d5eef5c230f260933a647fd9de6` | — |
| activation alias | `usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.ClimateHMI.service` | `8b57e4da388b3befac17c03a769dd6bcecced82b82533b610fdab076c41d5156` | — |
| bus policy include (active) | `etc/dbus-1/system.d/punch.conf` | `1298651f714359c19c922ee062836995c60afd06d3b59715122c83b444803f59` | — |
| alias policy (**inactive**) | `etc/dbus-1/system.d.closed/com.ovip.interHMI.Communication.ClimateHMI.conf` | `bf94cb58581d8a83387254a939f25cd5a9cac1718c9b9f99220f9a63dca89739` | — |

**REA evidence (artifact binding only).** `tools.rea.open_binary` accepted the
adaptor (`kind=executable format=elf architecture=arm`, sha256 `9aa05d6c…`).
`inspect_native_exports` → **`ev_0df06b236e4d77f5e18cfe3820c737085c2c6655d5324d94c5cb765d97ea887f`**
(adaptor sha256 `9aa05d6c…`, 115 exports, complete coverage; it re-confirms
`ClimateHMIServiceStub::createAdaptor` = `0x6b5c`, size `0xb44`).
`inspect_elf_dependencies` → **`ev_ff3549d04a4421bb696369b86bf804f2860e09a931ede3edd38319db38a34e9a`**
(app sha256 `c53c7bce…`, 41 NEEDED, no `libssw*`/`libpcl*` direct dependency) and
**`ev_4b4c38e2ff4035c0acdb37912bb4bc87466b923db92368a97e6e8202c5153aef`**
(`libClimateHMILib` sha256 `af55c63b…`, 34 NEEDED).
**No decompiler provider was available on this host** (Ghidra 12.1.4 < 12.2;
IDA/Hopper/Kuna unconfigured — `binary_session` reports
`provider_missing`), so all instruction-level evidence below is
`objdump`/`strings` with the SHA-256 pins above, which is the fallback allowed by
`GOALS.md` §5.6. No decompilation is invented or paraphrased.

Address bases used: app `.text` VMA `0x196e0` (load segment VMA `0x8000`, file
offset = VMA − `0x8000`); `libClimateHMILib` link base `0x378b0000`;
`libHMIApplicationBaseClassLib` base `0x377e0000`; `libHMIMasterClientLib` base
`0x375f0000`; `libHmiScreenManager` base `0x37737000`; `libclimateapi` base
`0x37850000`; adaptor is non-PIC-ish, VMA = file offset (`.text` `0x42a4…`).

---

## 2. The call chain, with addresses

### 2.1 `main()` → HMI main ctor (unconditional)

`ClimateApplication::main` at `0x196e0`:

| order | VMA | what | dependency touched |
|---|---|---|---|
| 1 | `0x19748` | `QGuiApplication(argc, argv, 0x500)` | platform plugin / display |
| 2 | `0x1979c` → `0x23490` | construct `CClimateAppLogicMain` (its vtable `_ZTV20CClimateAppLogicMain` is at `0xd9970`; body sets up `ApplicationLifecycle`, `HmiAfwkBase`, diagnosis, `SensorFwkRegistry`) | life-sign, DLT, sensor registry |
| 3 | `0x197b4`, `0x197c0` | null checks on the two allocations | — |
| 4 | `0x1980c` → `0x24098` | app-logic init (`ApplicationLifecycle::disableUserDetection`, `…::start`) | life-sign / NSM |
| 5 | `0x19830` | `new CClimateHMIMain(appLogicIF, HmiAfwkBase&)` (`C1` PLT `0x19548`) | everything below |
| 6 | `0x19898` | `QGuiApplication::exec()` | event loop |

**Observation:** step 5 is unconditional at process start — the ctor (and with
it the adaptor registration) does **not** wait for the master's LUC/`sgnShowMainScreen`.
This contradicts the comment in `emulator-rt/guest/nac-tile-apps.sh` (line ~1060)
that the adaptor "is created from `CClimateAppLogicMain::onStartApplication()`".
The LUC/master gating applies to *showing/starting the app process from the stock
UI*, not to registering the service if the process is running. (If the car starts
the unit from systemd at boot, registration also happens without a LUC match.)
**Inference (labelled):** LUC is still needed for the master to raise the screen
and for the app to receive `sgnShowMainScreen`; it is not needed for ownership.

### 2.2 app-logic ctor `0x23490` (before the HMI ctor)

| order | VMA | call | failure behaviour |
|---|---|---|---|
| 1 | `0x234b4` | `ApplicationLifecycle::C2` | local |
| 2 | `0x23520` | `HmiAfwkBase::C1(QObject*)` — field init + logger only; **no D-Bus** (verified: `libHmiAfwkBase` ctor `0x37523f24`, body is `QObject` + logger) | — |
| 3 | `0x23528` → thunk `0x267e4` → `0x265f4` | local app-logic initializer (stripped; allocates a 0x80-byte object) | local |
| 4 | `0x23614`/`0x23618`/`0x2361c` | `SensorFwkRegistry::getInstance()`, `CClimateDiagnosisServer::getInstance()`, connect sensor signals | diagnosis failure logs `Failed to get instance of DiagnosisService` (`0xa1c0c`) and continues |
| 5 | `0x2365c` | `SensorFwkRegistry::isSensorServiceActive()` (reads `[this+8]`, `0x37827ab4`) | if 0 → `0x237e0`: warning `Sensor Service is not started at Climate startup` (string `0xa0ff4`) and connect `sgnSensorServiceStartNotification` → `sltSensorServiceStartNotification`; **continues** |
| 6 | `0x23794` | `setRegistrationLevel(2)` (`0x37828250`) — only walks known-signal lists/logs, **does not connect or block** (verified) | — |

So the sensor plane is contacted (directly or by the registry's own proxy) but
its absence is explicitly a deferred condition, not a startup failure.

### 2.3 `CClimateHMIMain::CClimateHMIMain` `0x378d73a0` (in order)

| order | VMA | call | name / dependency | fatal? |
|---|---|---|---|---|
| 1 | `0x378d73f4` | `HMIApplicationMainBase::C2(HmiAfwkBase*, QString appId)` — see 2.4 | master + QSF + SSW ERG | no (logs) |
| 2 | `0x378d7440` | `uifwk::screens::ScreenManager::C1()` (`0x37759e9c`) | **client only** — no *direct* bus/shm call in this ctor (verified; the `QSharedMemory` create is in `ScreenManagerSharedData::C2` `0x37799e48`, reached from `ScreenManagerServer::C2` `0x3776f464`, HMI side) | no |
| 3 | `0x378d7608…0x378d7794` | 11 `*FunctionBLAdaptor` ctors, `ClimateApi::instance()` (`0x378d7758`), `TemperatureSeatsLowerLayerOvip` (`0x378d7778`), `ClimateProgrammingBLAdaptor` (`0x378d7794`, stored `+0x14c` at `0x378d77a0`) | local wiring; `ClimateApi` ctor (`libclimateapi` `0x3785be04`) only builds value objects (no shm/sem/D-Bus there) | no |
| 4 | `0x378d7894` | `HMIApplicationMainBase::setContextProperties` | local | no |
| 5 | `0x378d78a8` | `HMIAdaptor::C1` (`0x378d9900`, `0x1cc` bytes) | base + logger only | no |
| 6 | `0x378d78c4` | `LUCHandler::C1(ScreenManager&, AppIdOwner&)` → `LUCHandlerPriv::C2` (`0x377f8ac4`) | `GenericServiceClient::connectToService` (`0x377f8d90`) for **`com.ovip.afw.HmiAfwk.LUCInterface`** (string `0x37806638`); retry timer | no |
| 7 | `0x378d78d0…0x378d7900` | BL config getters (`getClimateActivationState`, `getClimateTempMixCfg`, `getClimTypeCfgValue`, `getClimAirFlowDistCfg`, `getClimMonoCfg`) | values from the business app/sensor cache — no D-Bus | no |
| 8 | `0x378d7948` | `HMITransitionHandler::C1(ScreenManager&, LUCHandler&, bool, …)` | wires screens to LUC | no |
| 9 | **`0x378d7954`** | **`initializeStatuslineAdaptorService()`** | **the registration path** | **yes for ownership** |
| 10 | `0x378d7978` | `instantiateLowerLayers()` | QML/lower layers | later |
| 11 | `0x378d79b0` | `initializationDone()` | master notification | later |

### 2.4 `HMIApplicationMainBase::C2` `0x377f16e4`

| VMA | call | detail |
|---|---|---|
| `0x377f174c` | `HMIMasterClientLib::C1(QString)` (`0x375fc2c0`) | `allocateClientId(appId)` (`0x375fc350`), then `connectToService()` (`0x375fc5fc`) |
| `0x377f1760` | `CLanguageClient::C1(HMIMasterClientLib&)` | language list/change via the master client |
| `0x377f176c` | `ConfigurationClient::C1()` (`0x37800254`) | `getCodedUniverse` (QSF `IUniverse`), `readHWInfoKey` (SSW ERG local), `getWelcomeScreen`, `loadUniversePlugin` (`/usr/lib/ovip/Universes/libUniversePlugin_`, files under `/media/datastore/ui/HMIResources/Universes/`), `getUniverseID` |
| `0x377f1788` | `connectAFwkSignals(HmiAfwkBase*)` | local connects |

`HMIMasterClientLib::connectToService` `0x375f86ec` is the master-facing step:

| VMA | action | evidence |
|---|---|---|
| `0x375f8720` | `QDBusConnection::systemBus()` | — |
| `0x375f8840` | `ClientBrokerProxy::C1(service, path, systemBus)` | generated proxy; service `org.ovip.uifwk`, path `/Public/Broker` per `notes/re-2026-11-28.md` A.3 (the proxy ctor args are GOT-resolved at `0x375f95fc/0x375f9600`) |
| `0x375f8c1c` | `callWithArgumentList(QDBus::**NoBlock**, "allocateBroker", {ClientId})` | method-name `qstring_literal` at `0x37602350` decodes to `allocate`/`allocateBroker`; `r2 = 0` = `QDBus::NoBlock` |
| `0x375f8e08` | `callWithArgumentList(NoBlock, "sltStartSession", {ClientId, name, baseService, isInternal})` | literal at `0x37602320` decodes to `sltStartSession` (15 chars) |
| `0x375f8e14…` | reply handling | success log `…connectToService() Allocation finished` (`0x376024a0`) or `…sltObjectAllocated] Service not available` (`0x376024cc`); **returns void, never aborts** |

The QSF proxies (`com.ovip.afw.HmiAfwk.CommandManagerInterface`,
`…LUCInterface`, `…SettingsInterface`, `IUniverse`) are in-process plugins loaded
through `libHmiAfwkService.so`; their validity depends on the master answering
the broker allocation (`Allocation finished`), per `notes/re-2026-11-28.md` A.2.
**Inference (labelled):** the QSF plugin's own `allocateBroker` reply may be a
blocking call with Qt's default timeout, so a missing master can *delay* the
ctor (tens of seconds) without failing registration; the app/main-client call
sites themselves are `NoBlock`.

---

## 3. The registration path, instruction level

### 3.1 Entry: `CClimateHMIMain::initializeStatuslineAdaptorService` `0x378d6f30`

```
0x378d6f48  ldr r3,[r4,#0xb0]        ; m_ServiceRegister
0x378d6f50  cmp r3,#0                ; first pass: null -> create branch
0x378d6f60  beq 0x378d7180
...
0x378d71f8  mov r0,#20 ; operator new
0x378d7200  ldr r1,[r4,#0x14c]       ; ClimateProgrammingBLAdaptor
0x378d7204  mov r2,r4
0x378d720c  bl  ClimateDataServiceRegister::C1(ClimateProgrammingBLAdaptor&,QObject*)
0x378d7210  str r7,[r4,#0xb0]        ; m_ServiceRegister = new ...
0x378d7214  bl  getServiceImplementaion()          ; returns [+0xc]
0x378d7228  bl  QMetaObject::cast                  ; qobject_cast<ClimateDataServiceDBusServer*>
0x378d7234  str r0,[r4,#0xb4]        ; m_ServiceDbusServer
0x378d7238  bne 0x378d7000           ; non-null -> connect signals
0x378d723c  ...                      ; null -> log "m_ServiceDbusServer is null!" (0x379065a4)
...
0x378d7098  ldr r0,[r4,#0xb0]        ; m_ServiceRegister
0x378d70a0  beq 0x378d70e0           ; log "m_ServiceRegister is null!" (0x379065c4)
0x378d70a4  bl  ClimateDataServiceRegister::registerService()   ; <-- unconditional
```

The `m_ServiceDbusServer == null` branch still rejoins the connect/register block
(`0x378d70a8`), so it does not skip registration.

### 3.2 `ClimateDataServiceRegister::C2` `0x378d31b8` — why the guard can never fire

```
0x378d3204  str r10,[r4,#0x8]        ; m_pClimateAdaptorPlugin = 0
0x378d320c  str r10,[r4,#0xc]        ; m_pServiceImpl = 0
...
0x378d32c0  mov r0,#28 ; operator new   (throwing)
0x378d32d4  bl  ClimateDataServiceDBusServer::C1(ClimateProgrammingBLAdaptor&,QObject*)
0x378d32e4  str r5,[r4,#0xc]         ; m_pServiceImpl = new ClimateDataServiceDBusServer(...)
```

No conditional path leaves `+0xc` zero after a successful construction (only an
exception from `operator new` skips the store, and that unwinds the process).

### 3.3 `registerService` `0x378d3ac8`

```
0x378d3b18..0x378d3b44   HMILogger log "ClimateDataServiceRegister::registerService"
0x378d3b64  ldr r2,[r5,#0xc]         ; m_pServiceImpl
0x378d3b68  cmp r2,#0
0x378d3b6c  beq 0x378d3f40           ; -> log 0x37906190
                                     ;    "ClimateDataServiceRegister::registerService:m_pServiceImpl is NULL"
0x378d3bd8  bl  getLocalServiceInterface(QString,QString)   ; QSF, see 3.4
0x378d3bec  str r0,[r5,#0x8]         ; m_pClimateAdaptorPlugin = iface
0x378d3c3c  ldr r0,[r5,#0x8]
0x378d3c44  beq 0x378d3ea0           ; -> log 0x37906150
                                     ;    "m_pClimateAdaptorPlugin is NULL, AdaptorPlugin not initialized"
0x378d3c48  load 0x379060f8           ; "invoking method createAdaptor of m_pClimateAdaptorPlugin"
0x378d3c70  HMILogger::log
0x378d3ddc  QMetaObject::invokeMethod(stub,"createAdaptor", Q_ARG(QObject*, m_pServiceImpl))
```

Argument strings for the QSF lookup: `ClimateHMIServiceAdaptor` (`0x37906084`),
`continental.services.IClimateHMIServiceAdaptor` (`0x379060a0`).

**No D-Bus call and no other service call occurs before the `0x378d3b68` guard.**

### 3.4 `getLocalServiceInterface` `0x378d34bc` (QSF, local)

```
0x378d3570  ServiceManager::C1
0x378d3594  ServiceManager::findInterfaces(<service name>)
0x378d3644  QServiceInterfaceDescriptor::interfaceName() + QString::operator==
0x378d3878  ServiceManager::loadInterface(desc,&ok)   ; dlopen adaptor .so, createInstance
0x378d38a8  log "Interface found "            (0x379060d0)
0x378d390c  log "accessGranted: %1 "          (0x379060e4)
```

The adaptor is loaded as a QSF **in-process plugin**
(`ClimateHMIServiceAdaptorPlugin::createInstance` `0x69f4` →
`new ClimateHMIServiceStub(nullptr)`), so no bus name is needed for the lookup.

### 3.5 `ClimateHMIServiceStub::createAdaptor` (`libClimateHMIServiceAdaptor.so` `0x6b5c`)

```
0x6b80   ldr r0,[this,#8] ; if non-null return it (idempotent)
0x6bb0   QDBusConnection::systemBus()
0x6bc0   QString::fromAscii("/OClimateHMIService",19)    ; literal 0xb758
0x6bdc   bus.registerObject("/OClimateHMIService", parent, flags=1)
0x6c00   if (!ok) -> qWarning(...) and continue (non-fatal)
0x6d64   QString::fromAscii("com.ovip.hmi.ClimateService",27)  ; literal 0xb79c
0x6d74   bus.registerService("com.ovip.hmi.ClimateService")
0x6d98   if (!ok) { destroy connection; return [this+8]=NULL; }   ; silent (Qt warning only)
0x6ebc   log "Service was registered over systemBus"     ; literal 0xb7b8
0x6ffc   log "DBus service config OK, create adaptor"    ; literal 0xb7e0
0x7108   new ClimateDataServiceAdaptor(parent); store at +8
0x76a0   teardown confirms the same name: unregisterService("com.ovip.hmi.ClimateService")
```

Client side confirms the contract: `libClimateHMIServiceBrokerLib.so`
`ClimateHMIServicePlugin::connectToService` uses service
`com.ovip.hmi.ClimateService` (`0x37864470`), path `/OClimateHMIService`
(`0x3786448c`), interface `continental.services.IClimateHMIService`
(`0x378644a0`); `com.ovip.hmi.ClimateHMIService` (`0x37864534`) is the D-Bus
*interface name* used in the method/adaptor XML, and is also the `Name=` of the
activation file — never an owned bus name in this build.

---

## 4. Dependency list, ordered by startup sequence

Legend: **hard** = its absence stops ownership; **soft** = absence is logged and
the ctor continues; **off-path** = not touched before the guard.
Everything below is observation unless marked *inference*.

| # | dependency | transport / identity | first touch (VMA) | before guard? | class | failure behaviour / marker |
|---|---|---|---|---|---|---|
| 1 | platform/display plugin (`wayland` on the car; `minimalegl` + stream bridge in the emulator lane) | `QGuiApplication`; unit `Requires=wayland.service` + `After=wayland.service` | app `0x19748` | yes (process must exist) | **hard** | Qt `qFatal` "could not find or load the Qt platform plugin"; no process → no registration |
| 2 | systemd unit conditions | `ConditionPathExists=!/run/prohibit_service_start`, `Type=notify`, `WatchdogSec=120` | unit start | yes (car) | hard on the car; bypassed by the emulator launcher | unit not started → no process |
| 3 | DLT daemon (logging) | `libdlt.so.2` | `ModuleTracer` app `0x23608` | yes | soft (logging only) | lines lost/queued; process continues |
| 4 | HMI master `org.ovip.uifwk` `/Public/Broker` | D-Bus system bus; `ClientBrokerProxy::allocateBroker`, `sltStartSession` (**NoBlock**) | `0x375f86ec` (inside `0x377f174c`) | **yes** | **soft** (for registration) | logs `Allocation finished` (`0x376024a0`) or `Service not available` (`0x376024cc`) / `Interface not available. Command saved locally.` (`0x37602454`); no abort |
| 5 | QSF in-process HmiAfwk interfaces: `com.ovip.afw.HmiAfwk.CommandManagerInterface`, `…LUCInterface`, `…SettingsInterface`, `IUniverse` (via `libHmiAfwkService`) | QSF plugin, validity depends on #4's broker allocation | `0x37602720`, `0x37806638`, `0x37807170`; connects `0x375f8970…`, `0x377f8d90`, `ConfigurationClient` `0x37800254` | **yes** | **soft** | logs `ISettings interface not available` (`0x37806a10`), `IUniverse interface not available` (`0x378069d0`); LUC retry timer (`sltRetryTimeout`); continues |
| 6 | sensor server (`com.contiautomotive.sensor`, `com.contiautomotive.sensorserver`, `…ISensorServer`/`…ISensorConnection`; also `com.ovip.afw.SensorFramework.SensorServer`) | D-Bus + sensor-server socket; `libAfwSensorFwService`/`libSensorFwkLoaderApp` | app `0x2365c` (`isSensorServiceActive`) then registry proxy | **yes** (app-logic ctor) | **soft** | warning `Sensor Service is not started at Climate startup` (`0xa0ff4`), connect `sgnSensorServiceStartNotification`; `SensorClient: connection refused by sensor server !` (`0x379905d0`); app continues, 24-id registration deferred |
| 7 | screen manager server `org.ovip.uifwk.screenmanagerserver` + `shm.screens.uifwk.ovip` | D-Bus + shared memory; the name/objects are registered by `ScreenManagerServer::C2` `0x3776f464`, whose only importer is `libHMIInternalApplication.so.1.0.0` (HMI side; prior runtime notes record the HMI/master owning it) | not in the app ctor; the app only instantiates the client (`0x378d7440`) | no (app side) | off-path for registration | capture/show fails without it; registration unaffected |
| 8 | **QSF local service DB + adaptor plugin** | `usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` (sha256 `6aa34532…`), service `ClimateHMIServiceAdaptor` (`{79872875-…}`), interface `continental.services.IClimateHMIServiceAdaptor` (`{7c4db3ae-…}`), location `libClimateHMIServiceAdaptor.so`; `dlopen` must succeed | `0x378d3594`, `0x378d3878` | **immediately after the guard** | **hard** | `m_pClimateAdaptorPlugin is NULL, AdaptorPlugin not initialized` (`0x37906150`); no name owned |
| 9 | **D-Bus system bus + policy allowing own** | `QDBusConnection::systemBus()`; active include dir is `system.d` only, `punch.conf` = `<allow own="*"/>` for everyone | `0x6bb0`, `0x6d74` | at registration | **hard** | `registerService` false → adaptor NULL, connection dropped (`0x6da0`), no name; only a Qt warning |
| 10 | PAS / persistence (`org.genivi.persistence.admin`, `pcl*`, `ERG_*`), profile / LUC app-id persistence, RCT seed | D-Bus PAS in other lanes | **absent** | no | **off-path** | zero `pcl*`/`pers_admin`/`org.genivi.persistence` imports in app, `libClimateHMILib`, adaptor, `libclimateapi`; SSW ERG read is local (row 11). `NAC_PCL_SEED_DONE … app=ovip-sys-veh-climate` cannot affect registration |
| 11 | SSW ERG / persistency containers (HW info) | local `libssw_pers_erg_access`: `ssw_ergUserReadData` `0x374f1808`, `ssw_ergWaitForPersistencyReady` `0x374f1b20` | `ConfigurationClient::readHWInfoKey` `0x377fcad8` → `0x377fcb30` | **yes** | soft | `ssw_ergWaitForPersistencyReady` is a **flag read, not a wait**: returns `0xfe92fff7` when not ready (`0x374f1b68`); `readHWInfoKey` branches to its error log (`0x377fcb38` → `0x377fcec4`) and continues |
| 12 | thermal shm/sem `com.continental.thermal.shm` / `.sem` | POSIX shm/sem names in `libclimateapi`/app | feature data path | no (not in `ClimateApi::C2`) | off-path for registration | feature values unavailable |
| 13 | universes / resources | files `/usr/lib/ovip/Universes/libUniversePlugin_*`, `/media/datastore/ui/HMIResources/Universes/` | `ConfigurationClient` ctor `0x37800254` | yes | soft | logs; default universe |

### 4.1 Why the master is *not* required for registration (but is for everything after)

`HMIMasterClientLib::connectToService` (`0x375f86ec`) issues both broker calls
with `QDBus::CallMode = 0` (`NoBlock`) and returns void; the reply slots only set
fields and log. The ctor chain that follows (BL adaptors, HMIAdaptor,
LUCHandler, HMITransitionHandler) does not test the master result before calling
`initializeStatuslineAdaptorService`. Therefore a B8 boot ("master never owned")
does **not** by itself explain "climate service not owned" — the app, if
started, should still attempt registration under `com.ovip.hmi.ClimateService`.
(*Inference:* the QSF plugin's internal broker round-trip may delay startup while
the master is absent; it cannot prevent the later `registerService` call.)

### 4.2 Why the sensor is not required for registration

`CClimateAppLogicMain`'s ctor explicitly handles "sensor not active" by logging
`Sensor Service is not started at Climate startup` and connecting a start
notification (app `0x2365c` → `0x237e0`). `setRegistrationLevel` only walks signal
lists (verified at `0x37828250`: no connect, no blocking call). The 24-id
registration the mock logged in run6 is a consequence of the sensor plane being
present, not a precondition for the climate service name.

### 4.3 Profile / LUC persistence

The app id `ovip-sys-veh-climate` (`0xa1180`) is what the master uses to match
the last-user-context and raise the screen. Neither the app's `main()` nor the
register path reads a persisted profile; PAS/PCL is not imported. The emulator's
`NAC_RT_SEED_HMI_LUC_UNIT`/`NAC_TILE_LUC_SET_APP` fixtures supply the LUC
context for *showing*, not for owning.

### 4.4 Display

On the car the unit hard-requires `wayland.service`. In the emulator lane the
launcher overrides the unit's `-platform wayland` with `-platform minimalegl`
plus the preloaded stream bridge (`emulator-rt/guest/nac-tile-apps.sh` launch
block, `$cli "$bin" -platform minimalegl`). So display is a hard prerequisite
for the process to exist, but it is already satisfied by the combined lane.

---

## 5. Runtime evidence cross-check (what it does and does not prove)

The prompt's runtime evidence and the earlier climate runs were read, not rerun.

| run | outcome | relevant lines | verdict |
|---|---|---|---|
| `evidence/climate-2026-12-06/run8/` (W5, branch `zeron/orch-climate` @ `1cac2c4`; path verified on main board §7.5) | B8: master never owned | `NAC_MASTER_WAIT owned=0 …` at lines 718/865, `NAC_MASTER_START_FAILED attempts=2` line 867, `NAC_RT_COMBINED_CAROUSEL_READY`, `CLIMATE_START_BG` line 2652; **zero** `NAC_TILE_START_BEGIN`, `NAC_TILE_APP_LAUNCH`, `NAC_TILE_CLIMATE_OWNER`; only CarInfo's sensor id sets (`404`, `480`, `735…`) appear; 88 rate-limited `NAC_MOCK_VEHICLE_SET` lines | no-claim: launcher left no trace, app never shown to start; cannot distinguish "never started" from "started and failed"; says nothing about registration |
| `evidence/climate-2026-12-01/f3-run1/` | master **owned** (`NAC_MASTER_WAIT owned=1 wait=34s` line 586), `CLIMATE_START_BG` line 1068 | **zero** `NAC_TILE_*` after line 1068; empty `climate-report-timeout.txt`; the 3400 `setSignals` are explicitly not attributed to the climate app (its `n=24` register line is absent) | no-claim: launcher output was in a RAM log and the `/proc` liveness guard lived in `wait_owner`, which was never reached (no `NAC_TILE_APP_LAUNCH`) |
| `evidence/climate-fleet-run7/` | master owned; QEMU killed by host memory pressure | same class: no app log, no owner name, `setSignals` unattributed | no-claim |
| `evidence/climate-2026-11-28/run6` | app registered its 24 sensor ids once (`NAC_MOCK_VEHICLE_REGISTER n=24 ids=407,482,634,641,…`, `console-exit.log:704`) | proves the process reached app startup at least once; the run's ownership verdict says "no `com.ovip.hmi.ClimateHMIService`" — i.e. it checked **only the impossible name**, so a successful `com.ovip.hmi.ClimateService` registration would have gone unnoticed | partial: process start proven once; ownership never checked with the right name |

**Therefore:** no runtime run to date has captured the app's own HMI log around
`registerService`. The current "climate service never owned" statement is
consistent with (i) the launcher waiting on the wrong name, (ii) the launcher
never starting the app, or (iii) the QSF/DBus gate failing — and the evidence
does not separate them. run6 is the one run where the app demonstrably reached
startup (24 sensor ids) and where the only ownership check was the impossible
name; it is therefore the best candidate for a registration that already
succeeded and was never observed. All three failure modes have a distinct
marker (section 7).

---

## 6. Corrections this RE makes to current notes

1. **`com.ovip.hmi.ClimateHMIService` is not a bus name in this build.** The
   owned name is `com.ovip.hmi.ClimateService` (adaptor `0xb79c`, teardown
   `0x7800/0x7814`). `…ClimateHMIService` is the D-Bus interface name and the
   `Name=` of the activation file. The emulator launcher/witness (and the
   run8-prepared `climate_report`, branch `zeron/orch-climate` lines ~399–408)
   still wait for and call the interface name; `owner_or_fail climate
   com.ovip.hmi.ClimateHMIService` can only ever time out.
2. **Registration is at process start, not at LUC show.** `main()` constructs
   `CClimateHMIMain` unconditionally (`0x19830`) and its ctor calls
   `initializeStatuslineAdaptorService` (`0x378d7954`). The in-script comment
   that the adaptor is created from `onStartApplication()` is not supported by
   the binary. (LUC still governs the *screen*.)
3. **The `m_pServiceImpl is NULL` guard is defensive, not the B4 cause.** The
   pointer is always set in the ctor (`0x378d32e4`); the only reachable
   pre-name failure is the QSF iface guard (`0x378d3c3c`) or the D-Bus
   `registerService` refusal (`0x6d98`).
4. **Telecoding/PAS cannot be the gate.** No `pcl*`/`pers_admin`/
   `org.genivi.persistence` import or string in the app, `libClimateHMILib`,
   the adaptor or `libclimateapi`; SSW ERG access is local and non-blocking.
   This confirms W11/`climate-feature-presence` from the dependency side.

---

## 7. Probe markers for the next runtime lane (exact strings, in order)

One master-owning boot, climate tile, console-visible app log (W5 run9 rebuild
already adds 1–5; add 6 and the name fix):

1. `NAC_TILE_START_BEGIN tile=climate mode=start` — launcher reached (before any gate).
2. `NAC_TILE_LUC_ARM tile=climate unit=ovip-sys-veh-climate.service state=armed`
   (or `NAC_TILE_APP_LAUNCH_SKIPPED …`).
3. `NAC_TILE_APP_LAUNCH tile=climate pid=<n> port=5662 bin=…` — exec happened.
4. `NAC_MOCK_VEHICLE_REGISTER … n=24 ids=407,482,634,641,…` — the app's own
   sensor set (proves `main()` + app-logic ctor ran).
5. App log (HMI logger / DLT or `NAC_TILE_CONSOLE_TRACE=1` tail):
   `ClimateDataServiceRegister::registerService` →
   `Interface found ` → `accessGranted: 1 ` →
   `invoking method createAdaptor of m_pClimateAdaptorPlugin` →
   `Service was registered over systemBus` → `DBus service config OK, create adaptor`.
   Failure variants, in the same log:
   `ClimateDataServiceRegister::registerService:m_pServiceImpl is NULL` /
   `m_pClimateAdaptorPlugin is NULL, AdaptorPlugin not initialized` /
   `m_ServiceDbusServer is null!` / `m_ServiceRegister is null!`.
6. Name check **both**: `com.ovip.hmi.ClimateService` (the app's) and
   `com.ovip.hmi.ClimateHMIService` (interface/alias). `ListNames` already greps
   `climate|continental|ovip.hmi`, so the `--- names` block in
   `NAC_TILE_APP_REPORT` is sufficient; change `owner_or_fail`/`show_domain` to
   the owned name for the pass condition, and keep printing both for the record.
7. Master health for the run: `NAC_MASTER_WAIT owned=1 …` (never count a
   `owned=0` boot as a climate result).

Note: `NAC_TILE_CLIMATE_OWNER` does not exist on `main`'s launcher; it is part
of W5's in-flight branch (`zeron/orch-climate`), and it too currently names
`com.ovip.hmi.ClimateHMIService` (lines ~399–408). If run9 goes out without
that correction, expect `owned=0` even on a successful registration and rely on
the `--- names` `ListNames` grep plus the app log.

Decision table:

* `registerService` + `Service was registered over systemBus` +
  `ClimateService` in ListNames → **registration proven**; B4 remaining gap is
  the launcher's wait/show name only.
* `m_pClimateAdaptorPlugin is NULL` → QSF DB/plugin load is the wall; next probe
  is `QT_DEBUG_PLUGINS=1` plus a guest `ls`/`sqlite3` of the DB row.
* no app-log line at all, but marker 4 present → the app is alive but HMI logger
  goes to DLT only; rerun with `NAC_RT_DLT=1` and capture DLT.
* markers 1–4 absent → app never launched; the dependency question is moot until
  the launcher issue (W5) is fixed.

---

## 8. no-claim / unknown items

* **no-claim:** exact QSF DB path resolution. `DatabaseManager::initDbPath`
  (`libQt5ServiceFramework` `0x36b6f8d4`) builds the path from
  `QSettings(SystemScope, "Nokia", "Services")` key `ServicesDB/Path`
  (strings `0x36b79688/0x36b7969c`) with a `qVersion()`-derived
  `QtServiceFramework_5.5_system.db` fallback. The shipped unit/scripts set no
  `XDG_CONFIG_DIRS`, and Qt's compiled default is `/etc/xdg`, while the only DB
  is under `/usr/etc/xdg`. How the guest resolves that directory is not pinned
  here (a patch or an env set outside the audited files is plausible —
  *inference*). Other QSF-driven tiles load their broker libs in the emulator
  (historical app evidence), so the gate appears satisfied in practice.
* **no-claim:** whether the QSF `allocateBroker` round-trip inside
  `libHmiAfwkService` is blocking and how long it delays startup when the master
  is absent. Call sites in `HMIMasterClientLib` are `NoBlock`; the plugin's
  internal one was not traced.
* **no-claim:** runtime attribution of any past `setSignals`/sensor registration
  to `ClimateApplication`; only run6's `n=24` line is attributed, and it did not
  capture a bus name.
* **unknown:** whether the car's systemd unit start ordering (unfocussed.target)
  can run the app before the master; not relevant to ownership per §3, relevant
  to whether the real unit ever gets its screen.
* **not checked:** SElinux/AppArmor confinement of `stdOVIPuser` in the emulator
  bus; the active policy file allows `own="*"`.

## 9. Single next observation

One gated, master-owning climate boot with W5's console-visible launcher
(`NAC_TILE_START_BEGIN` + `NAC_TILE_CONSOLE_TRACE=1`) and the corrected owner
probe (`com.ovip.hmi.ClimateService`, printing both names). Reading the first
`ClimateDataServiceRegister::registerService` line (and its success/failure
variant) turns B4 from "never owned" into either **proven registration with a
launcher-name bug** or a **named pre-name gate** (QSF iface vs D-Bus
`registerService`).

---

## 10. Reproduction (read-only)

All commands run from the monorepo root; `F` is the firmware root.

```sh
F=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
L="$F/usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0"
A="$F/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication"

# register path: ctor -> initializeStatuslineAdaptorService -> registerService
objdump -d --no-show-raw-insn --start-address=0x378d31b8 --stop-address=0x378d34c0 "$L"   # ctor
objdump -d --no-show-raw-insn --start-address=0x378d6f30 --stop-address=0x378d71a0 "$L"   # caller
objdump -d --no-show-raw-insn --start-address=0x378d3ac8 --stop-address=0x378d3f80 "$L"   # registerService

# adaptor: the owned name vs the interface name
objdump -d --no-show-raw-insn --start-address=0x6b5c --stop-address=0x6dd0 \
  "$F/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so"

# main() -> ctor ordering
objdump -d --no-show-raw-insn --start-address=0x196e0 --stop-address=0x198a0 "$A"

# QSF DB rows
sqlite3 "$F/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db" \
  "select s.Name, i.Name from Service s join Interface i on i.ServiceID=s.ID where s.Name like '%Climate%';"

# policy actually included by the daemon
grep -n includedir "$F/etc/dbus-1/system.conf"; cat "$F/etc/dbus-1/system.d/punch.conf"

# zero PAS/PCL coupling on this path
for x in "$A" "$L" "$F/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so" \
         "$F/usr/lib/libclimateapi.so.1.0.0"; do
  objdump -T "$x" | grep -icE 'pclInit|pclKey|pers_admin|org\.genivi\.persistence'; done
```

---

*Honesty: `vehicle_tested=false`, `installable=false`. Every binary claim above
carries its SHA-256 and VMA; runtime claims carry the evidence path and are
labelled no-claim where the run cannot attribute them. No firmware/QML/binary
byte was modified; nothing was run outside this worktree.*
