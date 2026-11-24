# RE-REGDONE — the AFW "registration done" handshake (who calls whom, exact D-Bus surface, and the lane failure)

Firmware: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (ARM32, read-only; never modified).
Method: host `nm -D` / `strings -a` / Apple-LLVM `objdump -d` + `decomp/regdone/annotate.py`
(pc-relative literal / GOT-slot / string resolver built on `decomp/afw-callerref/elf32.py`).
All addresses are link-time vaddrs of the named file. Dumps: `decomp/regdone/dis.*.asm` +
`decomp/regdone/ann.*.asm` (annotated), `decomp/regdone/dis.*.full.asm`.

Prior notes: `notes/RE-APPSHOW.md`, `RE-CALLERREF.md`, `RE-CALLERREF2.md`, `RE-HMIAFKW.md`.

---

## 0. TL;DR handshake diagram

```
APP (MediaApp, links libHMIApplicationBaseClassLib, libHmiAfwkBase, libControlService, libHMIMasterClientLib)
 │
 │ 1) async method call  ─────────────────────────────────────────────►  AFW (ApplicationFwkCore / libAEC.so)
 │    bus  com.ovip.afw.ApplicationExecutionControl
 │    path /com/ovip/afw/ApplicationExecutionControl/ControlService
 │    iface com.ovip.afw.ControlService.ControlServiceInterface
 │    method onRegisterApplication( (ssss) SApplicationMetadata )
 │    sent with QDBusConnection::callWithCallback (NOT blocking),
 │    callback slot "1onRegistrationFinished(NApplicationControlService::ApplicationId,
 │                                    NApplicationControlService::SApplicationContext)",
 │    error slot "1onCallError(QDBusError)"
 │◄─────────────────────────────────────────────────────────────────────┘
 │ 2) delayed method REPLY  (y, ((i)(i)ay)) = (ApplicationId appId, SApplicationContext ctx)
 │    sent by AFW inside CApplicationManager::onRegisteredApplication via CallerReference::send()
 │    appId==0 ⇒ failure (client emits IControlService::errorDetected(3));
 │    appId!=0 ⇒ CControlService::onRegistrationFinished emits IControlService::applicationIdAvailable(appId)
 │             + onUpdateReceived(ctx)
 │             → ApplicationLifecyclePrivate::onApplicationIdAvailable (libBaseClasses)
 │             → HmiAfwkBase::emitRegistrationDone(appId) → sgnRegistrationDone(uint64)
 │             → HMIApplicationMainBase::sltRegistrationDone(appId)  [connectAFwkSignals]
 │                  = AppIdOwner::setAppId(appId)
 │                  + HMIMasterClientLib::sltApplicationIdAvailable(appId)   (see step 3)
 │                  + virtual onRegistrationDone(appId)  ⇒ app creates/shows main window
 │
 │ 3) app → master broker (org.ovip.uifwk /Public/Broker, iface org.ovip.uifwk.clientbroker),
 │    driven by HMIMasterClientLib::connectToService() + sltApplicationIdAvailable + sltInitializationDone:
 │    allocateBroker(v clientId)                       (v)
 │    sltStartSession(v clientId, s name, s baseService=<app bus name>, b isInternal)   (vssb)
 │    sltApplicationIdAvailable(v clientId, t afwkAppId)   (vt)
 │    sltInitializationDone(v clientId)                (v)
 │
MASTER (UIFwkMasterProcess, libHMIMasterLib) receives these on ClientBrokerAdapter→ClientBroker;
ClientBroker::sltApplicationIdAvailable stores the AFW appId in the BrokerDescriptor
(log "mAECManagementInterface is null!" if it then cannot query AFW Mgmt svc).
Master→app show: signal sgnShowMainScreen(s controlServiceApplicationId, u commandToken) (su)
on the APP's bus name at /Public/Broker — emitted by ClientBroker::notifyShowMainScreen,
called from HMIMaster::startLUCApp / fallbackLUC and the ScreenManager requestShow path.
Teardown (app side): sltStopSession(v), deallocateBroker(v), AFW onUnregisterApplication(y).
```

**The master never connects to AFW's `registerApplication(metadata, CallerReference)` signal**
(see §3) — so the broken CallerReference D-Bus relay is **not fatal** for app bring-up; it is only
logged noise. The registration-complete path for the app is purely the *reply* to its own
`onRegisterApplication` call.

---

## 1. App side (Q1)

### 1.1 The call is asynchronous; the reply is the registration-done carrier

`libControlService.so` (`usr/lib/ovip/AppFwk/Core/libControlService.so`):

- `CControlService::registerApplication(SApplicationMetadata const&)` **@0x7b60**
  (dump `decomp/regdone/ann.libControlService.registerApplication-0x7b60.asm`):
  - 0x7c58 `QVariant(int, void const*)` appends the metadata arg (1 arg),
  - 0x7c74/0x7c80: method name string literal → 0xc7f8 = **"onRegisterApplication"**,
  - 0x7ca4 `QDBusMessage::createMethodCall(service, path, iface, method)` with the members at
    this+28/32/36 = strings **"com.ovip.afw.ApplicationExecutionControl"** (0xc280),
    **"/com/ovip/afw/ApplicationExecutionControl/ControlService"** (0xc8c0),
    **"com.ovip.afw.ControlService.ControlServiceInterface"** (0xc204),
  - 0x7cc8 `setArguments`, then **0x7cf4 `QDBusConnection::callWithCallback(msg, this,
    member, errorSlot, timeout=-1)`** — i.e. **asynchronous, non-blocking**; the app parks in its
    event loop (matches `wchan = poll_schedule_timeout` in the lane).
  - callback member (r3) = pc+0x4b18 → 0xc810 = **"1onRegistrationFinished(NApplicationControlService::ApplicationId, NApplicationControlService::SApplicationContext)"**;
    error slot ([sp]) = 0xc6fc = **"1onCallError(QDBusError)"** (log "CControlService:onCallError: The bus call has failed: " 0xc600;
    "CControlService:registerApplication: placing call failed!" 0xc884).
- Reply handling: `CControlService::onRegistrationFinished(uint64, SApplicationContext)` **@0x6e80**
  (dump `ann.libControlService.onRegistrationFinished-0x6e80.asm`):
  - logs " applicationID = %1" (0xc578),
  - 0x6f3c–0x6f4c: tests the 64-bit appId; **appId==0 → 0x6fa0 `IControlService::errorDetected(3)`**
    (EApplicationControlServiceErrors; log "CControlService:onRegistrationFinished: Registration failed !" 0xc5c0),
  - **appId!=0 → 0x70cc→0x6fb4: `IControlService::applicationIdAvailable(appId)` @0x6fb8**
    then `onUpdateReceived(ctx)` @0x6fec (→ `contextAvailable`).
- D-Bus signatures (marshallers in libControlService):
  - `operator<<(QDBusArgument&, SApplicationMetadata const&)` @0x93c4 = beginStructure + **4× QString** + endStructure → **`(ssss)`**;
  - `operator<<(... SApplicationContext const&)` @0x9274 = `((i)(i)ay)` → reply signature **`y((i)(i)ay)`**.

### 1.2 What marks "registration done" inside the app, and who emits it

- `libHmiAfwkBase.so.1.0.0` exports signal **`HmiAfwkBase::sgnRegistrationDone(unsigned long long)` @0x375258e0**
  and emitter **`HmiAfwkBase::emitRegistrationDone(uint64)` @0x37524740** (log strings 0x8088/0x843a).
  `sgnRegistrationDone` is referenced **only** by libHmiAfwkBase (def) and libHMIApplicationBaseClassLib (connect) —
  grep rootfs-wide: `usr/lib/ovip/UIFramework/HMIApplicationBaseClass/libHMIApplicationBaseClassLib.so.1.0.0`,
  `usr/lib/ovip/AppFwk/Domains/libHmiAfwkBase.so.1.0.0`.
- `libHMIApplicationBaseClassLib.so.1.0.0`:
  - `HMIApplicationMainBase::connectAFwkSignals(HmiAfwkBase*)` @0x377f0f90 (dump `ann.connectAFwkSignals.asm`):
    12 string-based `QObject::connect` from the HmiAfwkBase to HMIApplicationMainBase slots
    (incl. sgnRegistrationDone→sltRegistrationDone pairing by name).
  - **`HMIApplicationMainBase::sltRegistrationDone(uint64)` @0x377f13e4** (dump `ann.sltRegistrationDone.asm`):
    - 0x377f1414 `AppIdOwner::setAppId(appId)`,
    - 0x377f1424 **`HMIMasterClientLib::sltApplicationIdAvailable(appId)`**,
    - 0x377f143c `blx r6` = virtual **`onRegistrationDone(appId)`** (MediaApp overrides it; logs
      "MA - CMediaMain::onRegistrationDone() applicationID = " and calls emitStartApplication /
      emitRegistrationDone — `dis.MediaApp.full.asm` 0xfa04/0xfac0).
- `libBaseClasses.so` glues IControlService→lifecycle: `ApplicationLifecyclePrivate::onApplicationIdAvailable(uint64)`
  @0x36c28880 (dump `ann.libBaseClasses.onApplicationIdAvailable.asm`) and re-emit signal
  `ApplicationLifecyclePrivate::applicationIdAvailable(uint64)` @0x36c2b8d8.
- `HMIMasterClientLib::sltApplicationIdAvailable(uint64)` @0x375fa43c (libHMIMasterClientLib.so.1.0.0,
  dump `ann.MasterClientLib.sltAppIdAvail.asm`): builds args [QVariant(ClientId), QVariant(QDBusVariant),
  QVariant(quint64 appId)] and calls **0x375fa6a8 `QDBusAbstractInterface::callWithArgumentList(...,
  "sltApplicationIdAvailable", args)`** on the ClientBrokerProxy — i.e. it pushes the AFW appId to the
  master broker (see §3). `HMIMasterClientLib::connectToService()` @0x375f86ec (dump `ann.connectToService.asm`)
  creates `ClientBrokerProxy(UIFWK_DBUS_SERVICE_NAME="org.ovip.uifwk", UIFWK_OBJECT_PUBLIC_BROKER_NAME="/Public/Broker",
  systemBus)` @0x375f8840, connects broker signals, then calls **allocateBroker** @0x375f8c1c and
  **sltStartSession** @0x375f8e08 with `QDBusConnection::baseService()` (the app's own bus name) as
  `baseService`; teardown sltStopSession @0x375f98ac / deallocateBroker @0x375f99d4 in disconnectFromService.
  `HMIMasterClientLib::sltInitializationDone()` @0x375f9ed8 sends broker `sltInitializationDone`.

**Answer Q1:** the call is **async** (`callWithCallback`); the **reply** to `onRegisterApplication`
— `(ApplicationId, SApplicationContext)`, appId≠0 — is what marks registration done on the app side,
delivered by **AFW** (not the master) as the delayed reply to the app's own call, on bus
`com.ovip.afw.ApplicationExecutionControl`, path `/com/ovip/afw/ApplicationExecutionControl/ControlService`,
iface `com.ovip.afw.ControlService.ControlServiceInterface`. Inside the app it surfaces as
`IControlService::applicationIdAvailable` → `HmiAfwkBase::sgnRegistrationDone(uint64)` →
`HMIApplicationMainBase::sltRegistrationDone` → `onRegistrationDone`.

---

## 2. AFW side (Q2)

`libAEC.so` (`usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so`):

- **`CApplicationControlService::onRegisterApplication(SApplicationMetadata const&, uint64& appId, SApplicationContext&)`
  @0x1da60** (dump `ann.libAEC.onRegisterApplication-0x1da60.asm`):
  - 0x1dac4 `CallerReference::CallerReference(ICommunicationChannel&)` @0x15a34 — the ctor
    (dump `ann.libAEC.CallerReference.ctor-0x15a34.asm`) does `QDBusContext::calledFromDBus()`,
    **`setDelayedReply(true)`** @0x15b0c, `message()` → **`QDBusMessage::createReply(...)`** @0x15b40,
    stores `connection().name()` — i.e. it captures the caller so a delayed reply can be sent later;
  - 0x1db3c emits the **Qt signal** `CApplicationControlService::registerApplication(metadata, CallerReference)`
    @0x34288 (just `QMetaObject::activate` @0x342c4).
- Internal wiring `CApplicationExecutionControl::setupConnections()` @0x185fc (dump
  `ann.libAEC.setupConnections-0x185fc.asm`), connect #20:
  **`connect(CApplicationControlService::registerApplication → CApplicationManager::onRegisteredApplication)`**
  (fn@0x1907c / slot impl QSlotObject<void (CApplicationManager::*)(SApplicationMetadata const&, CallerReference)>).
  So the D-Bus relay of that signal (which fails: no QDBusMarshallOperators for CallerReference anywhere —
  RE-CALLERREF2 §Q4) is **only a logged error**; the direct Qt signal→slot connection still drives
  registration. **The CallerReference relay failure is NOT fatal for app bring-up** (it would only matter
  for an external D-Bus listener of that signal — none exists).
- **`CApplicationManager::onRegisteredApplication(metadata, CallerReference)` @0x22d04**
  (dump `ann.libAEC.onRegisteredApplication-0x22d04.asm` + `ann.libAEC.onReg-0x22e60-0x23100.asm` +
  `ann.libAEC.onReg-0x23000-0x23300.asm`):
  - ready flag `[this+0x1cc]` (set by `CApplicationManager::onDatabaseReady(bool)` @0x20af0,
    `strb` @0x20b18; also set in ctor @0x261a8) — both branches converge at ~0x22e90;
  - logs metadata (12 field strings), 0x22f88 `CPolicyManager::getApplicationState()`,
    0x22ff4 **`CDatabaseHandler::getApplication(metadata, SAppExtendedInfo&)`** (DB lookup of the manifest),
  - 0x23108 `QList<quint64>::append(appId)`, QMap<appId,SApplicationData> insert (0x23120–0x23158) — the app
    is now in the running-app map with its assigned **ApplicationId**;
  - **builds the reply**: 0x231a8 `QVariant(quint64 appId)` → 0x231b8 `QDBusMessage<<QVariant`;
    0x231c4–0x231f0 `QVariant(SApplicationContext_type_id /*QMetaTypeId<SApplicationContext> GOT 0x4d038*/, &ctx)`
    → 0x231fc `QDBusMessage<<QVariant`;
  - **0x2320c `CallerReference::send()`** (dump `ann.libAEC.CallerReference.send-0x14e58.asm`:
    `QDBusConnection::callWithCallback` @0x14f54 / `asyncCall` @0x150d8 on the stored connection) —
    **this sends the delayed reply `(appId, ctx)` back to the calling app**. Log "): sending applicationId: " (0x3b6b8).
  - 0x23588 emits internal signal `CApplicationManager::applicationIdAvailable(appId, ctx, callerRef)` @0x36668;
    0x23228 emits `applicationLaunched(appId, err)`.
- **Does AFW call the master (org.ovip.uifwk)? No.** libAEC.so contains no `org.ovip.uifwk` / `/Public/Broker` /
  broker strings (only "UIFwkVersion"); grep confirms. AFW only answers the app. The app then pushes the
  id to the master broker itself (§1.2/§3). The master's ClientBroker optionally queries AFW's
  ManagementService for details (log "ClientBroker::sltApplicationIdAvailable() mAECManagementInterface is
  null!" / "requestApplicationDetails FAILED!", libHMIMasterLib strings 0xb5d04/0xb5cd0;
  iface string `com.ovip.afw.ManagementService.ManagementServiceInterface` 0xb6370).

**Answer Q2:** reply to `onRegisterApplication` = delayed method-reply **`(y appId, ((i)(i)ay) ctx)`** sent by
`CApplicationManager::onRegisteredApplication` via `CallerReference::send()` after DB lookup + map insert.
CApplicationManager then only emits internal signals (applicationIdAvailable/applicationLaunched); it does
**not** call org.ovip.uifwk. The broken CallerReference relay is non-fatal.

---

## 3. Master side (Q3)

`libHMIMasterLib.so.1.0.0` + `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess`
(dumps `decomp/regdone/ann.HMIMasterLib.full.asm`, `dis.UIFwkMasterProcess.full.asm`):

- The master owns `org.ovip.uifwk` and registers `/Public/Broker` (ClientBrokerAdapter, iface
  **`org.ovip.uifwk.clientbroker`**, embedded XML 0x377df0fc–0x377e22c5 = `decomp/hmiafek/evidence-broker-xml.txt`)
  — registration in `CUIFwkMasterProcess::sltHMIMasterInitialized` @0xf6a0 (RE-HMIAFKW §3).
- **Which AFW signal does the master connect to?** Not `registerApplication`. The master links
  libHmiAfwkBase/libBaseClasses and acts as an AFW *client* itself; its AFW-facing slots are
  `HMIMaster::onRegistrationDone(uint64)` @0x3775e4d4, `onStartApplication`, `onPauseApplication`,
  `onStopApplication`, `onControlError`, `onContextChanged` (metaobject strings 0x377db85e–0x377db9d4).
  - `HMIMaster::onRegistrationDone(appId)` (dump `ann.m2.asm`): logs "HMIMaster::onRegistrationDone"
    and emits **`HMIMaster::sgnHMIMasterRegistred()`** @0x3775e578 — this is the *master's own* AFW
    registration-done (slot of the master's own ControlService client), not a per-app callback.
  - For per-app events the master's ClientBroker listens to AFW **ManagementService** D-Bus signals:
    strings `2applicationStopped(NApplicationControlService::ApplicationId, ...EApplicationManagementServiceErrors)`
    (0x377d63ac) and `2applicationDetailsAvailable(QJsonDocument)` (0x377d64b8), dispatched in
    `ClientBroker::qt_static_metacall` to `ClientBroker::sltApplicationStopped(appId,err)` @0x37790ffc
    and `ClientBroker::sltApplicationDetailsAvailable(QJsonDocument)` @0x377908e0 (calls at 0x377c6248/0x377c623c).
- **What the master does on the app's broker calls** (ClientBroker, ann dumps `ann.m1*.asm`, `ann.m4.asm`, `ann.m3.asm`):
  - `allocateBroker(QDBusVariant)` @0x377915dc → `ClientBroker::allocateBroker(ClientId)` @0x3779120c — creates the
    BrokerDescriptor (no NSM gate).
  - `sltStartSession(QDBusVariant, QString name, QString baseService, bool isInternal)` @0x37789b88 →
    `ClientBroker::sltStartSession(ClientId,...)` @0x37789704 — stores session; if isInternal →
    0x37789acc `HMIMaster::setHMIInternalApplicationClient(ClientId)` @0x37763328 (→ resendCachedStatusLineGroups).
  - **`sltApplicationIdAvailable(QDBusVariant clientId, uint64 appId)` @0x3778a710 → (ClientId,appId) @0x3778a400**:
    stores the AFW ApplicationId into the broker descriptor (QMap lookup/insert + QList appends, dump `ann.m1.asm`);
    this is where the master **assigns/learns the applicationId** for the app (log "]::sltApplicationIdAvailable(" 0x377d5cb0).
  - `sltInitializationDone(QDBusVariant)` @0x3778ede4 → (ClientId) @0x3778eaec → calls
    `ClientBroker::sltRequestSettingsSync(ClientId)` @0x3778ed54 (dump `ann.m3.asm`).
  - `sltStopSession` @0x3778a178→0x37789ddc, `deallocateBroker` @0x377895cc→0x377893a8 — teardown
    ("Object not found. Unable to remove object named: " 0xb5bbc).
- **Callback to the app to show the main window**: signal
  **`sgnShowMainScreen(s controlServiceApplicationId, u commandToken)` (su)** on the app's bus name at
  `/Public/Broker`, emitted by `ClientBroker::notifyShowMainScreen(QString,uint)` @0x37787fe0 →
  `ClientBroker::sgnShowMainScreen` @0x377c59cc; callers: `HMIMaster::startLUCApp()` @0x3775fbec (call @0x3775fcb0),
  `HMIMaster::fallbackLUC()` @0x37763f74 (call @0x377641f4), plus the ScreenManager requestShow path in the
  master binary. Trigger conditions: NSM/LUC state on the master (sltMode3Active, sgnBeginLUCRegistration,
  sltLUCEnable — RE-HMIAFKW §3) or `org.ovip.uifwk` `/ScreenManagerServer`
  `org.ovip.uifwk.screenmanagerserver.requestShow(i[,u])`.
- There is **no `sltRegistrationDone`/`sgnRegistrationDone` on the broker** — the broker XML has none
  (grep of `evidence-broker-xml.txt`); "registration done" for an app is purely the AFW reply (§1/§2).
  The names `sltRegistrationDone`/`sgnRegistrationDone` exist only app-side
  (libHMIApplicationBaseClassLib / libHmiAfwkBase).

**Answer Q3:** the master connects to AFW ManagementService signals (`applicationStopped`,
`applicationDetailsAvailable`) and receives the app's registration via the app's own broker calls
(`sltApplicationIdAvailable(v,t)` carries the AFW-assigned applicationId). It does not connect to
`registerApplication`. Callback to the app = broker signal `sgnShowMainScreen(s,u)` on the app bus at
`/Public/Broker`, triggered by LUC/session state or ScreenManagerServer.requestShow.

---

## 4. Why our QEMU lane never completes registration, and the exact guest-side fix (Q4)

Observed in the lane: MediaApp calls `onRegisterApplication`, then does broker
allocateBroker/sltStartSession/sltInitializationDone (these are sent by HMIMasterClientLib regardless of
the AFW reply), then after ~3 min sltStopSession/deallocateBroker/onUnregisterApplication and exits —
i.e. the **delayed reply to `onRegisterApplication` never arrives** (or arrives with appId=0), so
`CControlService::onRegistrationFinished` never emits `applicationIdAvailable` and
`onRegistrationDone` is never reached.

Why: the reply is only sent by `CApplicationManager::onRegisteredApplication` (libAEC @0x22d04) via
`CallerReference::send()` @0x2320c. That slot is reached through the Qt signal
`registerApplication(metadata, CallerReference)` emitted at 0x1db3c; the signal→slot connection
(setupConnections #20) is queued to CApplicationManager's own QThread, which is started only in
`CApplicationExecutionControl::onStart()` (QThread::start @0x17484). That in turn requires the
extension supervisor to finish starting all extensions — including `libDatabaseAccessManagement.so`
("Database not found!" / "Failed to initialize the database!", db file `aec.db.sqlite` via the
persistence extension) — and `onDatabaseReady` sets the ready flag @0x20b18. In the read-only QEMU lane
the AEC database cannot initialize, so the AppManager thread/ready path never completes and the queued
`onRegisteredApplication` never sends the reply → app watchdog (~3 min) → teardown. (The
"Cannot relay signal ... CallerReference" error seen in logs is a red herring for this: the relay failure
is non-fatal, RE-CALLERREF2 §Q4.)

### 4.1 Minimal guest-side D-Bus sequence to complete MediaApp's registration

Prereq: system bus up; AFW `com.ovip.afw.ApplicationExecutionControl` object alive (it is in the lane);
master owns `org.ovip.uifwk` with `/Public/Broker`; app `com.ovip.interHMI.Communication.MediaHMI` running.

Step 0 — NSM so the master reaches initialized (from RE-HMIAFKW §6):
```
org.genivi.NodeStateManager /org/genivi/NodeStateManager/LifecycleControl
  org.genivi.NodeStateManager.LifecycleControl.SetApplicationMode i:4
  org.genivi.NodeStateManager.LifecycleControl.SetNodeState i:3        # LucRunning
  org.genivi.NodeStateManager.LifecycleControl.SetNodeState i:5        # FullyOperational
  org.genivi.NodeStateManager.Consumer.SetSessionState s:"HmiSessionState" i:2   # Active
```

Step 1 — complete the AFW registration handshake for the app. Two options:

- (a) Preferred if AFW is healthy: nothing to do — the app's own `onRegisterApplication` gets its reply.
- (b) Lane fix when the AFW reply never comes: watch the bus (`dbus-monitor --system`) for the app's
  method call
  `dest=com.ovip.afw.ApplicationExecutionControl path=/com/ovip/afw/ApplicationExecutionControl/ControlService
   iface=com.ovip.afw.ControlService.ControlServiceInterface method=onRegisterApplication (ssss)`,
  then **forge the method-return** to the app's unique name with `reply_serial` = that call's serial:
  ```
  type=method_return, destination=<app unique name>, reply_serial=<serial>,
  signature "y((i)(i)ay)", body: uint64 appId = 1 (non-zero!), context = ((int32:0)(int32:0) ay:"")
  ```
  (QtDBus `callWithCallback` matches the reply by reply_serial on the app's connection, so a forged
  return with the right serial is delivered to `CControlService::onRegistrationFinished`;
  appId must be ≠ 0 or the app takes the errorDetected(3) path.)
  This fires `applicationIdAvailable(1)` → `sgnRegistrationDone(1)` → `sltRegistrationDone` →
  `setAppId` + `HMIMasterClientLib::sltApplicationIdAvailable(1)` + `onRegistrationDone(1)`.

Step 2 — broker registration as MediaApp (the app does this itself once it has the appId; if you must
drive it from the guest, all on `dest=org.ovip.uifwk path=/Public/Broker iface=org.ovip.uifwk.clientbroker`):
```
allocateBroker              v:s:"MediaApp"                       # (v)
sltStartSession             v:s:"MediaApp" s:"MediaApp" s:"com.ovip.interHMI.Communication.MediaHMI" b:0   # (vssb)
sltApplicationIdAvailable   v:s:"MediaApp" t:1                    # (v,t) — t = AFW ApplicationId (uint64)
sltInitializationDone       v:s:"MediaApp"                       # (v)
```
(v = variant-wrapped basic; use the variant-capable helper from RE-HMIAFKW §6, `v:s:...`, `t:` for uint64.)

Step 3 — show the main window (pick one):
- master path: `dest=org.ovip.uifwk /ScreenManagerServer org.ovip.uifwk.screenmanagerserver.requestShow int32:<sharedMemoryId>`
  (master then emits sgnShowMainScreen to the app), or directly emit on the app bus:
  ```
  dbus-send --system --dest=com.ovip.interHMI.Communication.MediaHMI --type=signal \
    /Public/Broker org.ovip.uifwk.clientbroker.sgnShowMainScreen string:"MediaApp" uint32:0    # (s,u)
  ```
- or domain method on the app adaptor:
  `dest=com.ovip.interHMI.Communication.MediaHMI /com/ovip/interHMI/Communication/MediaHMI
   com.ovip.interHMI.Communication.MediaHMI.sltOpenMediaScreen`.

Step 4 — keep-alive / teardown (what the app does):
`sltAlive(v:s:"MediaApp", s:"MediaApp")`, `sltMainScreenActive(v:s:"MediaApp", s:"MediaApp")` on the broker;
teardown: `sltStopSession(v)`, `deallocateBroker(v)`, and AFW
`.../ControlService ...ControlServiceInterface.onUnregisterApplication y:<appId>`.

### 4.2 Verification
- app log must show `MA - CMediaMain::onRegistrationDone() applicationID = 1` and the process leaves
  `poll_schedule_timeout`;
- `/tmp` AFW log must not grow new registration errors after the forged reply;
- `dbus-send --system --print-reply --dest=org.ovip.uifwk /Public/Broker Introspect` works, and
  `dbus-monitor` shows `sgnShowMainScreen` delivered to the app.

---

## 5. Evidence index (files under decomp/regdone/)

- `ann.libControlService.registerApplication-0x7b60.asm` — async callWithCallback @0x7cf4, method "onRegisterApplication" @0xc7f8, callback "1onRegistrationFinished(...)" @0xc810, error "1onCallError" @0xc6fc, bus/path/iface strings 0xc280/0xc8c0/0xc204.
- `ann.libControlService.onRegistrationFinished-0x6e80.asm` — appId==0 → errorDetected(3) @0x6fa8; appId!=0 → applicationIdAvailable @0x6fb8 + onUpdateReceived @0x6fec.
- `ann.sltRegistrationDone.asm` / `dis.HMIAppBase.*.asm` — sltRegistrationDone @0x377f13e4: setAppId @0x377f1414, HMIMasterClientLib::sltApplicationIdAvailable @0x377f1424, virtual onRegistrationDone `blx r6` @0x377f143c; connectAFwkSignals @0x377f0f90.
- `ann.MasterClientLib.sltAppIdAvail.asm`, `ann.connectToService.asm`, `ann.MasterClientLib.sltInitDone.asm` — app→broker calls (allocateBroker @0x375f8c1c, sltStartSession @0x375f8e08, sltApplicationIdAvailable @0x375fa6a8, sltStopSession/deallocateBroker in disconnectFromService).
- `ann.libAEC.onRegisterApplication-0x1da60.asm` — CallerReference ctor @0x1dac4, signal emit @0x1db3c.
- `ann.libAEC.CallerReference.ctor-0x15a34.asm` — setDelayedReply(true) @0x15b0c, createReply @0x15b40.
- `ann.libAEC.CallerReference.send-0x14e58.asm` — send() via callWithCallback/asyncCall @0x14f54/0x150d8.
- `ann.libAEC.setupConnections-0x185fc.asm` — connect #20 registerApplication→onRegisteredApplication (fn@0x1907c).
- `ann.libAEC.onRegisteredApplication-0x22d04.asm`, `ann.libAEC.onReg-0x22e60-0x23100.asm`, `ann.libAEC.onReg-0x23000-0x23300.asm` — getApplication @0x22ff4, map insert, reply QVariant(appId) @0x231a8 + QVariant(ctx type id 0x4d038) @0x231f0, **CallerReference::send() @0x2320c**, applicationIdAvailable emit @0x23588.
- `ann.m5.asm` — onDatabaseReady @0x20af0 sets ready flag `strb [r0,#0x1cc]` @0x20b18, startPolicyManager @0x20b98; QThread::start in CApplicationExecutionControl::onStart @0x17484.
- `dis.libAEC.full.asm` — whole-lib call refs (applicationIdAvailable emit sites 0x23588/0x372f8; send sites).
- `ann.HMIMasterLib.full.asm`, `dis.HMIMasterLib.full.asm`, `dis.UIFwkMasterProcess.full.asm` — ClientBroker methods (allocateBroker 0x3779120c, sltStartSession 0x37789704, sltApplicationIdAvailable 0x3778a400/0x3778a710, sltInitializationDone 0x3778eaec, sltStopSession 0x37789ddc, deallocateBroker 0x377893a8), HMIMaster::onRegistrationDone 0x3775e4d4 → sgnHMIMasterRegistred @0x3775e578, notifyShowMainScreen 0x37787fe0 → sgnShowMainScreen 0x377c59cc (callers startLUCApp 0x3775fcb0 / fallbackLUC 0x377641f4), AFW mgmt strings 0x377d63ac/0x377d64b8/0x377d6370, broker XML 0x377df0fc–0x377e22c5.
- `decomp/hmiafek/evidence-broker-xml.txt` — full `org.ovip.uifwk.clientbroker` @ `/Public/Broker` XML (methods/signals with signatures).
- `dis.libBaseClasses.full.asm` + `ann.libBaseClasses.onApplicationIdAvailable.asm` — ApplicationLifecyclePrivate::onApplicationIdAvailable @0x36c28880, applicationIdAvailable signal @0x36c2b8d8.
- `dis.MediaApp.full.asm` — CMediaMain emitRegistrationDone call site 0xfac0, onRegistrationDone log string.
- `annotate.py` — the ARM32 objdump annotator used for all `ann.*` dumps.
