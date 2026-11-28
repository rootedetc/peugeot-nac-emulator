# HmiAfwk adaptor registration — why the shipped master never registers under `/com/ovip/afw/HmiAfwk/*` (B4 lead, static REA)

**Session:** lane-re 2026-11-28 · **Scope:** static only (no QEMU, no runtime
observation) · **Status:** static finding, not runtime proof.

## Artifacts (all extracted read-only from
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`)

| role | path in rootfs | size | SHA-256 |
|---|---|---|---|
| master process | `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | — | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` |
| HMI app process | `usr/bin/ovip/SSWHmi/HMISystemApplication` | — | `d21bc3e7a6946fb1eca7cb34890da5ae0e86ddd6b436827df956e229a03d8dee` |
| master-side broker lib | `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | 867 632 B | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` |
| client-side broker lib | `usr/lib/ovip/UIFramework/HMIMasterClientLib/libHMIMasterClientLib.so.1.0.0` | 88 724 B | `61ae34c1db657799595cf057ce6b6d1bbbea3e6be1fc2b2382d2ae7dd807fd04` |
| screen manager server | `usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0` | 718 076 B | `c39051c79f12341fa387b40da2f516ffb798df21eea35303ee65bb6f5ca96d25` |

## Answer (static)

**The master never registers the HmiAfwk adaptors — by design.** In the shipped
tree the two sides of the UIFramework are split at link time:

- `UIFwkMasterProcess` links `libHmiAfwkDependencyStubs.so.1` +
  `libHmiAfwkBase.so.1` but **not** `libHmiAfwkService.so.1`. It contains zero
  references to `/com/ovip/afw` (verified: no such string in the binary) and
  never imports `QDBusConnection::registerObject`. Its only D-Bus object
  registrations are its own:
  - `/com/contiautomotive/DisplayManager`
  - `/org/genivi/NodeStateManager/Consumer`
  - `/shutdownclient`
- `HMISystemApplication` (the app process, per-app) links
  `libHmiAfwkService.so.1`. It is the one that registers the
  `org.ovip.uifwk.clientbroker` adaptors, one per internal app, under
  `/com/ovip/afw/HmiAfwk/<App>` — through the adaptor plugins in
  `usr/lib/ovip/AppFwk/Domains/` (`libInternalApplicationAdaptor.so`,
  `libMediaHMIServiceAdaptor.so`, `libRadioHMIServiceAdaptor.so`,
  `libSettingsHMIServiceAdaptor.so`, `libDriveHMIServiceAdaptor.so`,
  `libAAutoHMIServiceAdaptor.so`, `libClimateHMIServiceAdaptor.so`,
  `libAudioHMIServiceAdaptor.so`, `libMirrorLinkHMIServiceAdaptor.so`,
  `libNavigationAdaptorPlugin.so`, …).

So the registration is *service-side, per-app, plugin-driven*; the master's job
is only to **broker** it and watch for it.

## Exact registration call path (from the shipped XML + disassembly)

1. systemd `focussed.target.wants` starts both
   `ovip-sys-hmi-uifwkmasterprocess.service` (`UIFwkMasterProcess -platform
   wayland`) and `ovip-sys-hmi-uifwkappprocess.service`
   (`HMIInternalApplication -platform wayland`, `WatchdogSec=100s`).
2. The app process constructs its adaptors
   (`HmiAfwkService::createInstance(QServiceInterfaceDescriptor)`, Qt Mobility
   service framework) and calls `connectToService()`.
3. It announces itself to the master on the system bus:
   `ClientBroker::allocateBroker(ClientIdentification::ClientId)`
   (`org.ovip.uifwk.clientbroker`, NoReply) →
   `ClientBroker::sltApplicationIdAvailable(applicationId, id)`.
4. The app then calls `setHMIInternalAppId(applicationId)` (NoReply) with the
   id the broker handed out.
5. The master answers with
   `ClientBroker::sltStartSession(applicationId, name, baseService, isInternal)`
   and the app registers its adaptors under `/com/ovip/afw/HmiAfwk/<App>`
   (`QDBusConnection::registerObject(path, adaptor,
   QDBusConnection::ExportAdaptors)`), then reports
   `ClientBroker::sltMainScreenActive(applicationId,
   controlServiceApplicationId)` / the master emits
   `ClientBroker::sgnShowMainScreen(controlServiceApplicationId, commandToken)`.

## Why our emulator lane never sees the adaptors

The lane boots the master only (or the app only) — half of the
`focussed.target` pair. Registration requires **both** halves alive on one
system bus: the app-side service (`libHmiAfwkService`) must register its
adaptors and the master-side watcher must be there to observe
`sltApplicationIdAvailable`. With only `libHmiAfwkBase` +
`libHmiAfwkDependencyStubs` loaded into the master, there is nothing to
register and nothing to observe — hence "the master never registers the
HmiAfwk adaptors" is the *correct static behaviour of the shipped master*, not
a defect.

## What lane-runtime can drive (for the emulator)

To drive the same path in the emulator, run both processes of the pair on the
system bus (master + one app process), i.e. boot `focussed.target` with its
`.wants` intact, then exercise:
`allocateBroker → sltApplicationIdAvailable → setHMIInternalAppId →
sltStartSession → adaptor registerObject → sltMainScreenActive /
sgnShowMainScreen`.

## Broker interface XML recovered verbatim (org.ovip.uifwk.clientbroker)

Signals: `sgnShowStatusLineGroup(v applicationId, i group, s qmlPath)`,
`sgnRemoveStatusLineGroup(v applicationId, i group, s qmlPath)`,
`sgnRemoveStatusLineGroups(v applicationId)`,
`sgnInputCmdReceived(v applicationId, v output, v parameters)`,
`sgnLanguageChangeResult(v applicationId, s newLang, v resultCode)`,
`sgnInitializeLanguage(v applicationId, v languageList, u languageIndex)`,
`sgnLanguageListUpdateResult(v applicationId, v languageList, u languageIndex,
v resultCode)`, `sgnShowMainScreen(s controlServiceApplicationId, u
commandToken)`, `sgnIdentifyHMIApplicationType(v applicationId, s domain)`,
`sgnSetSettingsValues(v applicationId, v mask)`,
`sgnShowInternalPanel(i panel)`, `sgnHideInternalPanel(i panel)`,
`sgnLanguageChanged(v applicationId, v language)`,
`sgnPrivacyModeChanged(v applicationId, v privacy)`,
`sgnUpdatePrivacyDisclaimer(b status)`, `sgnNotifyHKAction(b hkIgnored, b
muteRequest)`.

Methods (all `org.freedesktop.DBus.Method.NoReply`): `allocateBroker(v
applicationId)`, `deallocateBroker(v applicationId)`,
`sltApplicationIdAvailable(v applicationId, t id)`,
`sltInitializationDone(v applicationId)`, `sltStartSession(v applicationId, s
name, s baseService, b isInternal)`, `sltStopSession(v applicationId)`,
`setHMIInternalAppId(v applicationId)`, `sltAddStatusLineGroup(v applicationId,
i group, s qmlPath)`, `sltRemoveStatusLineGroup(v applicationId, i group, s
qmlPath)`, `sltRegisterInputCommand(v applicationId, v inputLine, v
outputLine)`, `sltForceInputNotification(i descriptor)`, `sltSetLanguage(v
applicationId, s languageCode)`, `sltUpdateLanguageList(v applicationId)`,
`sltAlive(v applicationId, s controlServiceApplicationId)`,
`sltMainScreenActive(v applicationId, s controlServiceApplicationId)`,
`sltSetAmbiance(v applicationId, u ambianceId)`,
`sltDeactivatePolysensorialAmbiance(v applicationId)`,
`sltSetFirstTimeRunupIsDone(v applicationId)`, `sltSetAnimation(v
applicationId, b state)`, `sltSetScrolling(v applicationId, b state)`,
`sltSetCarline(v applicationId, y type)`, `sltSetConsumptionUnit(v
applicationId, v consumptionUnit)`, `sltSetDistanceUnit(v applicationId, v
distanceUnit)`, `sltSetTemperatureUnit(v applicationId, v temperatureUnit)`,
`sltSetVolumeUnit(v applicationId, v volumeUnit)`, `sltSetLanguage(v
applicationId, v language)`, `sltRequestSettingsSync(v applicationId)`,
`sltSetKeyboardLanguage(v applicationId, v keyboardLanguage)`,
`sltSetKeyboardOrder(v applicationId, y keyboardOrder)`,
`sltSetKeyboardCaps(v applicationId, b keyboardCaps)`,
`sltSetPrivacyMode(v applicationId, v privacyMode)`,
`sltValidateDisclaimerChoice(v applicationId, y privacyModeValue)`,
`sltSetKeyboardState(v applicationId, y keyboardState)`,
`sltRequestDarkMode(v applicationId, b enable)`,
`sltLoadingPanelWasHidden(v applicationId)`, `sltLUCEnable()`,
`sltRequestDisclaimerStatus()`, `sltStopWatchedSession(s)`,
`sltApplicationStopped(y, NApplicationManagementService::EApplicationManagementServiceErrors)`,
plus the non-NoReply `languageChangeResult(ClientId, QString,
MyEnum::ELanguageResult)`, `notifyLanguage(ClientId, MyEnum::ELanguage)`,
`notifyIdentifyAppType(ClientId, QString)`, `notifyShowMainScreen(QString,
uint)`, `notifySetSettingsValues(bitset<32>)`, `notifyHKAction(bool, bool)`,
`addStatusLineGroup(ClientId, int, QString)`,
`removeStatusLineGroup(ClientId, int, QString)`,
`removeStatusLineGroups(ClientId)`, `showInternalPanel(int)`,
`hideInternalPanel(int)`, `inputCmdReceived(ClientId, InputEvents::SOutputLine,
InputEvents::SExtraParam)`.

## Status-line tie-in (B4 window/attach issue)

The same split explains the status-line symptom: the
`SETTINGS_0001_Group_TimeLogic_WHD.qml` /
`SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml` group items are added by
the app side via `ClientBroker::sltAddStatusLineGroup(applicationId, group,
qmlPath)` and removed via `sltRemoveStatusLineGroup`; the master only relays
them as `sgnShowStatusLineGroup` / `sgnRemoveStatusLineGroup` /
`sgnRemoveStatusLineGroups`. If the app-side broker session is never started
(no `sltStartSession`), the group items never reach the master, so nothing is
registered under `org.ovip.uifwk` and the WHD sidebar window never receives
the items — the "wrong parent window" symptom is downstream of the same
missing half.

## Pins / reproducibility

- All addresses above are static ELF virtual addresses inside the pinned
  artifacts (ARM 32-bit, shipped rootfs).
- Evidence ids: `ev_2f90d7d7aae405525512ff442300a8fde7daa144c6a97a79bdbfc6924a46297a`
  (libHMIMasterLib overview, REA composed workflow rev 5).
- Disassembly provenance: `objdump -d` on the pinned files; call sites
  `0x3776f51c` (registerObject), `0x3776f578` (registerService),
  `0x377697c0` (unregisterService), `0x37769810` (unregisterObject) inside
  `ScreenManagerServer::ScreenManagerServer(uifwk::screens::ScreenManager&,
  QObject*)` @ `0x3776f464`.
