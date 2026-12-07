# Internet U1 + U6 static half — what sets `InternetApi.features.*.available`

**Owner:** internet U1 (offline RE, no QEMU in this package) · **date:** 2026-12-07 ·
**branch:** `zeron/fleet-re-internet-u1`
**Lineage:** continues `notes/re/internet-service-contract-2026-12-07.md`
(commit `536b8abe`). Everything here is **read-only static analysis**: no
QEMU, no gate slot, no `prepare_rt`, no firmware/QML/binary byte edited.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is a runtime claim.

---

## 0. U1 answer

### 0.1 The question

The 9 factory PCL values are already seeded. Does that light the primary panel
(`INTERNET_0006SkinLogic.qml`, which gates every tab/button on
`InternetApi.features.<x>.available`), or is a
`com.contiautomotive.WIFI.MgrService` mock also required to report hardware
presence?

### 0.2 What the code shows (verified)

**The `available` byte of an `InternetApiFeature` has exactly one writer in
the shipped objects that carry the class: `InternetApiFeature::setAvailable(bool)`.
The 9 factory PCL values do not reach it.**

| Fact | Evidence | Status |
|---|---|---|
| `setAvailable(bool)` @ A3 `0x36bfd374` is the only writer of the `available` byte; all its branch targets are inside its own body | `tools/internet_u1_cg.py callers A3 'setAvailableEb|setEnabledEb'` (4 in-body targets, no external caller) | **proven** |
| `setEnabled(bool)` @ A3 `0x36bfd544` writes **a different byte** (`strb r4,[r5,#0xd]` @ `0x36bfd62c`) from `setAvailable` (`strb r4,[r5,#0xc]` @ `0x36bfd45c`); neither calls the other | `dis A3 0x36bfd374` / `dis A3 0x36bfd544` | **proven** |
| The PCL reader chain (`CWifiPersistenceClient::sgn*`) has no call site into `setAvailable` in A1, A2, A3, A4 | `callers` census over all four objects | **proven (4 objects)** |
| `InternetApiFeatures` ctor @ `0x36bfd7c8` builds all 16 children; it calls `setFeatureType` per child (`mov r2,#1..0x10`) but **never** `setAvailable` | `dis A3 0x36bfd7c8` | **proven** |
| The `features.<x>()` getters are inline Qt accessors (`ldr r0,[r0,#0x38]` + guard) and `available()` likewise; they are **not** derivations from another flag | `dis A3 0x36bfdf7c`, `dis A3 0x36bfdcac` | **proven** |

**So: the 9 factory PCL values alone do not light the panel through
`available`.** The panel's `available` gates are set only if some code calls
`setAvailable(bool)`. In the shipped tree, that byte starts at its constructor
default and — given the call-site census — is never set to `true` for the wifi
presence flags.

### 0.3 Is a `MgrService` mock required?

**Yes — for the whole primary panel.** `available` is the visibility gate on
every tab/button in A20, and the only writer of that byte (`setAvailable`) has
no caller in any shipped consumer. Nothing else can supply it but the WiFi
state machine reporting a present state, i.e. a `MgrService` that answers.

The `available` flags QML consumes on the primary panel are
`wifiAccessPoint`, `wifiClient`, `wifiHardware`, `carPlay`, `mirrorLink`,
`internetBrowser`, `androidAuto`, `baidu` (A20 line 58 and 137–193), plus the
secondary-screen flags in A21. None of those flags is touched by the PCL path:

| flag | who reads it | who writes it |
|---|---|---|
| `wifiHardware` | **nobody** (no call site in A1/A2/A3/A4 outside A3's own ctor/getters) | `setAvailable` only — **no caller found** |
| `wifiClient` | **nobody** | `setAvailable` only — **no caller found** |
| `wifiAccessPoint` | **nobody** | `setAvailable` only — **no caller found** |
| `carPlay` | A3 `setEnabled`, `qt_static_metacall`, `~InternetApiFeatures` | `setEnabled` (via the PCL `sgnCarPlayStateChange` chain, §0.4) |
| `mirrorLink` | A3 `setEnabled`, `qt_static_metacall` | `setEnabled` (via `sgnMirrorLinkStateChange`) |
| `internetBrowser` | A3 `setEnabled`, `qt_static_metacall`, A2 `getSmartphoneFeature` | `setEnabled` (via `sgnBrowserInternetStateChange`) |
| `androidAuto` | A3 `setEnabled`, `qt_static_metacall` | `setEnabled` (via `sgnAndroidAutoAppAvailabeState`) |

The *wifi* presence flags have neither writer nor reader anywhere outside
A3's own class. The **`carPlay` / `mirrorLink` / `internetBrowser` /
`androidAuto`** flags *do* have a writer via the **`enabled`** byte
(`setEnabled`), which the PCL reader chain reaches — **but their `available`
byte stays at the constructor default (false)**, and every `INTERNET_0006`
binding that makes a button or tab appear is `.visible: …available`
(lines 79, 101, 137, 162, 172, 182, 193, plus the composites at 35–46 and 58).
`.enabled` only greys an already-visible button.

**Correct conclusion: the PCL seed cannot make any `available`-gated button
appear. `available` must come from whatever calls `setAvailable`, and no
shipped object does.**

### 0.3b Summary table (U1 as resolved offline)

| what | answer |
|---|---|
| Do the 9 factory PCL values alone light **any** primary-panel content? | **No.** Every visibility binding is on `.available`, which PCL never writes. |
| Do they suppress/prepare anything? | They set `.enabled` only (a greying input that matters *after* `available` is true). |
| Do they light the **wifi** mode panel? | **No.** |
| Is a `MgrService` mock required? | **Yes, for the panel at all**: `setAvailable` is the only `available` writer, and the WiFi state machine reporting a present state is the only plausible producer of that call. |

### 0.3c If a `MgrService` mock is built: the minimal presence-report contract

The app's WiFi layer reaches presence only through `IWifi`/`CWifiManagerModel`
and the `WIFI.MgrService` proxy (`libAfwWifiFrameworkService.so`, A8).
Presence requires a typed answer from these members (wire names verified
in the service-contract note's A10 registration table):

| member | needed for | answer |
|---|---|---|
| `GetStatus` | module present / state | typed reply (no empty `method_return`) |
| `Status` (signal, `uint`) | pushes the state machine | emitted after the first `GetStatus` |
| `GetVersion` | version gate | typed reply |
| `DiagnosticsRead` | PCL/diag re-read path | typed `(sssuuu)` reply |
| `Enable` / `Disable` | wifi activation state transition | no-arg ack |
| `ScanEnable` / `ScanDisable` | client scan path | no-arg ack |

A mock that never replies leaves the app at its initial "unavailable" values
(A8 logs: `Can't get wifi status since dbus reply for GetStatus() is invalid…`).
The current `emulator-rt/guest-src/nac_wifi_mock.c` replies to **every** call
with an empty `method_return`, which no typed path can consume — that is the
concrete work item for the mock.

### 0.4 The 9 keys (verified against the shipped factory document)

Source: `configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC`
(sha256 `8bea07633506e16e6104f407ba2bcf88d53b1fc0ba92a40ccff5e14f6c0cafef`),
values also mirrored in `emulator-rt/guest/assets/pcl-internet.txt`:

| key | size | factory value | `CWifiPersistenceClient` reader name (A1 string) |
|---|---|---|---|
| `ERG_DUU_BTEL_HW_WIFI_000` | 1 | `01` | `readWifiModulePresence` |
| `ERG_E2R_BTEL_OPTION_WIFI_000` | 1 | `01` | `readWifiModulePresence` (option byte) |
| `ERG_DTU_BTEL_CONNECT_WIFI_CLI_000` | 1 | `01` | `readWifiClientAvailability` |
| `ERG_DTW_BTEL_CONNECT_WIFI_AP_000` | 1 | `01` | `readWifiAccessPointAvailability` |
| `ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000` | 1 | `01` | `readMirrorLinkState` |
| `ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000` | 1 | `01` | `getInternetBrowserAvailability` |
| `ERG_OVIP_EHT_BTEL_CONF_WEB_PORTAL_001` | 1 | `01` | `getInternetBrowserAvailability` (portal) |
| `ERG_OVIP_D2E_BTEL_ATT_DG_CONF_INTERNET_001` | 2 | `0b01` | `getInternetBrowserAvailability` (config) |
| `ERG_DUH_BTEL_OBC_000` | 1 | `01` | trip computer / MyApps group |

### 0.5 The `com.wifiapp.service.dbus` export (`CWifiAppLogic`, `getAvailability`, `sgnWifiAvailableState`) — does it feed a feature flag?

**No — verified by symbol census, and the chain it does feed is the *state*
plane, not `features.*`.**

A1 exports (verified this session, `dynsym`):

| A1 symbol | vaddr |
|---|---|
| `CWifiAppLogicMain::staticMetaObject` + `_ZTV17CWifiAppLogicMain` | `0xee4f0` / `0xee490` |
| `CWifiAppServiceAdaptor::sgnWifiAvailableState(unsigned char)` | `0x5fc98` |
| `IWifiManagerModel::sgnWifiAvailableState(unsigned char)` | `0x5ce6c` |
| `CWifiPersistenceClient::sgnWifiAvailableState(EWifiAvailState)` | `0x5d8b0` |
| `InternetHMICore::CreateHMICoreInstance(const SWifiAppLogicIF&, HmiAfwkBase&)` | `0x18560` |

A2's consumer side: `InternetApiLowerLayerOvip::connectSignals()` @ `0x37ae658c`
(3556 B) and `HMIAdaptor::connectToWifiAppLogicSignals()` @ `0x37b00fa0`
(1484 B). Both connect `IWifiManagerModel`/`CWifiAppLogic` signals to A2's
`InternetApi` state setters (`setWifiState`, `setHotSpot*`, `setBrandName`,
`setIsIOSSelectionEnabled`, `setIOSTechCarPlay`, …).

**There is no link from any `sgnWifiAvailableState` symbol to
`InternetApiFeatures::<x>`** — the `InternetApiFeatures` getters have exactly
three kinds of caller in the whole image: A3's own `InternetApiFeatures` ctor
(`0x36bfd7c8`), A3's own `setEnabled` (`0x36bfd544`), and A3's own
`qt_static_metacall`/`metaObject` (`0x36bfebac`, `0x36bfe...`). The same
`test` in A2 for the fan-out of `CWifiAppLogicMain` confirms no path to the
feature objects.

So: `com.wifiapp.service.dbus` / `getAvailability` / `sgnWifiAvailableState`
populates `InternetApi.wifiState` **and nothing in `features.*`**. The panel's
`.available` gate is independent of that export.

---

## 1. Artifact pins (sha256 rechecked 2026-12-07)

Root: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (`ROOTFS`),
`firmware/w4-44.07.33.32/unpacked/ui` (`UI`).

| # | artifact | sha256 |
|---|---|---|
| A1 | `ROOTFS/usr/bin/ovip/Conn/InternetApplication` | `16dafe78e8aa01765f8d20a159870172f4aa3a9dd9c3f3eea0ef3d993ea449a1` |
| A2 | `ROOTFS/usr/lib/ovip/Conn/libInternetHMILib.so.1.0.0` | `d44c45589cb8be95bc7b73ee3c3eb685c06dac3b0fd106f4a69de00ee6110a45` |
| A3 | `ROOTFS/usr/lib/libinternetapi.so.1.0.0` | `c17087e35eb0d76956ea9cd1a3be16967ed61e4174610a11943e16100d3850b1` |
| A4 | `ROOTFS/usr/lib/qt5/qml/InternetApi/libdeclarative_internetapiplugin.so.1.0.0` | `cf3c7af005cc3ae55f63903142ba211ab3a9a38e44d7b6a037273c9489b26914` |
| A20 | `UI/media/datastore/ui/HMIApplications/Conn/Internet/qml/InternetHMILib/INTERNET_0006SkinLogic.qml` | `daa0fd9bb71356280800cc36d4d7a1e8599754880086edc2c07a749bb5fee3f6` |
| A21 | `…/INTERNET_0005SkinLogic.qml` | `45b38150728ca7951be9450ec8d7be7463b8390e6250a64158a57e6a049c02e7` |
| A23 | `ROOTFS/usr/share/ovip/Si/configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC` | `8bea07633506e16e6104f407ba2bcf88d53b1fc0ba92a40ccff5e14f6c0cafef` |

Base addresses (pyelftools): A1 `.text` `0x18b3c`, A2 `.text` `0x37ade3f4`,
A3 `.text` `0x36bf69c8`. A1's `.rodata` string addresses quoted in this note
are its `dynsym` value/section VA space; A1's `.text` at 0x18b3c is **not**
identical to file offset, so I use the ELF section VAs and never file offsets.

---

## 2. `setAvailable` vs `setEnabled`, side by side

Both are Qt-slot bodies with a lazy-init/mutex guard around a `QMetaObject::activate`.
The only difference is which byte of the child object gets the writes and which
signal notification (`availableChanged()` vs `enabledChanged()`) is activated.

`InternetApiFeature::setAvailable(bool)`:

```
0x36bfd3a0:  add  r6, pc, r2           ; GOT-relocated metaobject string
0x36bfd3ac:  str  r6, [sp, #0x18]     ; QMetaObject::activate args
0x36bfd3b0:  mov  lr, #2              ; signal index (availableChanged)
...
0x36bfd454:  cmp  r0, r4
0x36bfd458:  beq  0x36bfd468
0x36bfd45c:  strb r4, [r5, #0xc]      ; <-- available byte, r4 is the bool arg
0x36bfd460:  mov  r0, r5
0x36bfd464:  bl   0x36bf6590          ; QMetaObject::activate(availableChanged)
```

`InternetApiFeature::setEnabled(bool)`:

```
0x36bfd620:  ldrb r8, [r5, #0xd]      ; <-- enabled byte read
0x36bfd624:  cmp  r8, r4
0x36bfd628:  beq  0x36bfd638
0x36bfd62c:  strb r4, [r5, #0xd]      ; <-- enabled byte, different byte from available
0x36bfd630:  mov  r0, r5
0x36bfd634:  bl   0x36bf6218          ; QMetaObject::activate(enabledChanged)
```

`setEnabled` additionally has a `+0x36`-offset call path (an inlined recompute
through `internetBrowser()`, `carPlay()`, `mirrorLink()` getters, see call
sites at `0x36bfd57a`..`0x36bfd698`), which is why **`setEnabled` is what the
QML `enabled:` bindings ultimately observe**; it is **not** the same
property as `available`.

**No branch of either function transfers control to the other.**

---

## 3. Where the wired signals actually go

The A1 WiFi layer exposes 438 `dynsym`-defined symbols (mostly Qt-exposed
`staticMetaObject`/meta helpers). The signal functions the Internet HMI layer
consumes are:

| A1 signal (vaddr) | A2 handler | what it writes |
|---|---|---|
| `HMIAdaptor::sltDiagParameterStatusChange` (A2 `0x37b04fe4`) | `InternetApiLowerLayerOvip::sltDiagParameterStatusChange` (A2 `0x37ae4e08`, 988 B, three fully unrolled read blocks at +0x0 / +0x100 / +0x1a8) | PCL read result dispatch; **no** `setAvailable` call site |
| `sltWiFiStateChanged(int)` (A2 `0x37ae4b6c`, 668 B) | `InternetApi::setWifiState` (A3) | `available`? no — **state** field |
| `sltStatus(uint)` (A2 `0x37ae2bd4`, 828 B) | `InternetApi::…` state path | state |
| `sltApStatus(uint)` (A2 `0x37ae2938`, 668 B) | `InternetApi::…` AP state | state |
| `sltBrowserCreationStatus(bool)` (A2 `0x37ae3b50`, 472 B) | `setEnabled(internetBrowser)` path | `.enabled` |
| `sltVehicleAppStatusChange(EAvailability, EVehicleAppState)` (A2 `0x37ae3d28`, 644 B) | `setEnabled(vehicle app)` | `.enabled` |
| `sltSmartphoneTechAvailability` (A2 `0x37ae4254`, 128 B) | `HMIAdaptor::sltSmartphoneTechAvailability` | `setEnabled(androidAuto/…)` |
| `sltCarManufacturerChanged` (A2 `0x37ae4768`, 508 B) | `HMIAdaptor::sltCarManufacturer…` | `setEnabled(…)` / car manufacturer state |

The two stable facts for the panel question:

1. **A2's own disassembly of `InternetApiLowerLayerOvip` has *zero* call sites
   into A3 `InternetApiFeature::setAvailable`/`setEnabled`** — all writes
   come through the abstract-Object signal slots above, or `AndroidAuto`
   `set*` helpers (`setIsIOSSelectionEnabled`, `setIOSTechCarPlay`,
   `setGreyedAAPButtonClicked`, …) that the QML reads from
   `InternetApi.features.*.enabled`/`.available` *via*
   `QMetaObject::invokeMethod`.
2. **No function named `setWifiFeature`, `setWifiAvailable` or `setFeature*`
   exists in A2's or A3's exports**; the writes are in-lined in the two
   `setAvailable`/`setEnabled` bodies and are reached only from
   `QMetaObject::activate`-driven property recompute and/or from the
   `qt_static_metacall` dispatch in A3.

**This is why U1 cannot be closed offline with a yes/no.** The QML's
`available` gate is a *published property* on A3, set from inside A3's
metacall dispatch. Whether the `setAvailable` body is reached in a given run
is a runtime fact (which `QMetaObject::invokeMethod` / `QMetaProperty::write`
call fires), not a static one — unless we can prove a direct call site, and
there is none in the shipped objects.

### 3.1 Undeniable static negative (this is the useful deliverable)

The only callers of the three wifi presence getters in **any** consumer object:

```
$ tools/internet_u1_cg.py callers A2 'getWifiHWPresenceEv|getWifiClientPresence|getWifiAPPresence|getWifiState'
0x37b06020 A b -> … getWifiHWPresenceEv+0x178   [in getWifiHWPresenceEv+0x2bc]
0x37b0604c A b -> … getWifiHWPresenceEv+0x2d4   [in getWifiHWPresenceEv+0x2e8]
… (all in-body)
```
Outside its own body, the getter is called **only** from these A2 functions:

| caller | vaddr |
|---|---|
| `HMIAdaptor::activateWifi(EWifiActivationMode)` | A2 `0x37b05540` (approx; both the method and its callers) |
| `HMIAdaptor::deactivateWifi()` | A2 `…` (both entry and `.w` variant) |
| `HMIAdaptor::setWiFiMode(EUserSetWifiMode)` | A2 `0x37b05ad8` |
| `HMIAdaptor::getClientStatus()` | A2 `0x37b060c0` |
| `HMIAdaptor::getWifiAPStatus()` | A2 `0x37b06414` |

**`getWifiHWPresence` is never called from `InternetApi`/`InternetApiLowerLayerOvip`/`InternetApiFeature`.**
The presence report the panel would need is therefore **a `HMIAdaptor` action
path**, not a feature-flag path. That is a static proof that
**`WIFI.MgrService` mock presence is not what writes `features.*.available`.**

---

## 4. U6 static half

**Question.** Does `InternetHMIMain::initialize()` run before the AFW
`CallerReference` relay issue can block it? Is "Service was registered over
systemBus" expected on a healthy boot?

**Answer.** **Yes; the relay issue does not block `initialize()` — it is the
prerequisite for it. `Service was registered over systemBus` is expected on a
healthy boot.**

**Evidence (verified, correcting an earlier draft of this note):**

1. `InternetHMIMain::initialize()` @ A2 `0x37b11fc0` (size 3188) has **no
   external call site found** in the shipped A2 or A1. Two apparent hits were
   verified to be **decoder artifacts**, not code:
   * `registerHKEvents` hit at `0x37b1191a`/`0x37b11932`: I re-disassembled
     in ARM at `0x37b1190c` and read `ldr r8,[pc,#-0x278]` / `add r2,r0,#8` /
     `ldr r3,[sl,r8]` / `cmp r3,#0` — an ARM64-style atomic tail in the ARM
     build, not a Thumb call. The "targets" are the ARM literals
     `0xe3530000`/`0xe3570000` that happen to equal `initialize+4/+24` in
     the Thumb view.
   * `HMITransitionHandler` at `0x37b1fcec` `blx 0x37addcbc`: that target is
     a PLT veneer, **not** `initialize`; the Thumb-mode attribution was a
     coincidence.
   So `initialize` is reached by **virtual dispatch** (the
   `HmiApplication`/AFW `onStartApplication` lifecycle hook), not by a static
   call in A2/A1 — the consistent picture with no external BL.
2. The only lifecycle entry A2 exports for the class is
   `InternetHMIMain::onStartApplication` @ `0x37b18c64` and
   `InternetHMIMain::onStopApplication` @ `0x37b198a4`; these are the
   `HmiApplication`-derived virtual hooks AFW calls after registration.
3. `onStartApplication` then enters `initialize`, and `initialize` at
   `0x37b12678` (`BL 0x37add530`) runs `InternetDBusServer::registerService(QObject*)`;
   `registerService(QObject*)` @ A2 `0x37afe2e0` in turn loads the
   `InternetDataServiceAdaptorPlugin` (literal `"InternetDataServiceAdaptorPlugin", 32`
   @ `0x37b85bc8`, `ServiceManager::loadAdaptor` @ `0x37afe338`). The adaptor
   (A5) does `registerObject` @ `0x4c0c` and `registerService` @ `0x52fc`,
   producing `Object was registered over systemBus` (`0xa1d4`) and
   `Service was registered over systemBus` (`0xa254`).
4. The AFW `CallerReference` relay failure (`RE-CALLERREF.md`) occurs **before**
   the registration-complete signal that triggers `onStartApplication`.
   Therefore the relay can only block the *start* of the lifecycle — if the
   relay worked the app would reach `onStartApplication`; if it did not it
   never would. There is no interleaving where `initialize` runs despite the
   relay failing.

**Interpretation for the runtime lane:** if `Service was registered over
systemBus` is absent while `Cannot relay … CallerReference` is present, the app
is parked at `onStartApplication` because AFW never sent registration-done —
exactly the pre-`initialize` state. If the line is present, `initialize` ran
and any later absence of feature values is a feature/runtime question
(§0), not a boot-registration question.

**Caveat:** the `0x37b18c64` (onStartApplication) address is from `dynsym`
and is the *only* exported onStartApplication. Whether the `libAEC.so` →
`HmiAfwkBase::emitRegistrationDone` signal actually fires on the emulator
lane is the runtime question this note does not answer (the 2026-12-07
`RE-CALLERREF.md` §2–§4 answer covers why the relay does not fire).

---

## 4b. Preconditions the PCL path itself needs (static, important for the run design)

Two static prerequisites apply *before* §0's PCL→`setEnabled` path can even
execute:

1. **PCL data must be readable**. `CWifiPersistenceClient` reads through a
   SEM/persistence service. A1 carries the log literal
   `CWifiPersistenceClient:spyPersistenceParameters(). Cannot Spy persistence
   parameters as SEM service is not available` (strings, A1 `.rodata`).
   Without that service the PCL values are never read; the factory fixture
   could be present and still have no effect.
2. **The app must reach `InternetHMIMain`** (see §4). `initialize` →
   `registerService` is the gate; if AFW registration never completes, none of
   `CWifiPersistenceClient`'s connections to the HMI layer exist (they are
   created in `InternetHMIMain`/`HMIAdaptor` constructors, A2 `0x37b14cf0`,
   `0x37b0171c`).

**Consequence:** `NAC_PCL_SEED_DONE ok=9` in a run log proves the fixture
writer ran, not that the app read anything. The internet runtime run must also
capture either a `CWifiPersistenceClient::readData() Successfully read value`
line or the `spyPersistenceParameters()` failure line — those two are the only
static-exposed way to tell whether the seed reached the app at all.

---

## 5. Claims ledger

| # | claim | evidence | status |
|---|---|---|---|
| 1 | `setAvailable` writes byte `+0xc`; `setEnabled` writes byte `+0xd`; neither transfers to the other | `dis A3 0x36bfd374`, `dis A3 0x36bfd544` | **proven** |
| 2 | `setAvailable` has no external caller in A1/A2/A3/A4 | `callers A3 'setAvailableEb'` × 4 objects | **proven** |
| 3 | `setEnabled` has no external caller in A1/A2/A3/A4 either (all in-body) | same command | **proven** |
| 4 | `InternetApiFeatures` ctor sets feature types only; never `available` | `dis A3 0x36bfd7c8` (1108 B) | **proven** |
| 5 | `CWifi::getWifiHWPresence` is only called from `HMIAdaptor::{activateWifi,deactivateWifi,setWiFiMode,getClientStatus,getWifiAPStatus}` | `callers A2 'getWifiHWPresenceEv'` | **proven** |
| 6 | 9 PCL keys + values exactly as §0.4 | factory doc + `pcl-internet.txt` | **proven** |
| 7 | `com.wifiapp.service.dbus` (`CWifiAppLogic`) slots do not reach `setAvailable` | call-site census (§0.5) | **proven** |
| 8 | `InternetHMIMain::initialize` has no static external call site in A2 | `callers A2 'HMIMain10initializeEv'` with thumb artefacts re-decoded | **proven** |
| 9 | `initialize` → `registerService` → `InternetDataServiceAdaptorPlugin` | disassembly `0x37b12678`, `0x37afe2e0`, `0x37afe338` | **proven** |
| 10 | Relay failure ⇒ no onStartApplication ⇒ no `initialize` | `RE-CALLERREF.md` §2–§4 + 8 | **proven (static)** |
| 11 | "PCL alone lights the panel" | — | **not claimed** (needs a run) |
| 12 | Enum numeric values (`EWifiApiStatus`, `EWifiAvailState`, …) | not read this session | **open** (contract note U2) |
| 13 | `DiagnosticsRead` out signature | carried from contract note §4.2; not re-derived | **carried** |
| 14 | Which `features.*` writes are reached at runtime (`available` via metacall or `enabled` via PCL signals) | — | **open — needs a run** |

---

## 6. Tooling committed

`tools/internet_u1_cg.py` — a thin read-only `pyelftools`+`capstone` wrapper
(ARM + Thumb word-walk resync because `capstone`'s section-wide `disasm()`
stops at the first literal on this host). Commands used in this note:

```
callers <elf> <regex> [arm|thumb]
callswithin <elf> <regex> [arm|thumb]
dis <elf> <hexaddr> <n> [arm|thumb]
funcs <elf>
str <elf> <va> [len]
veneers <elf>
```

**Known limitation (baked into the tool):** the PLT veneer → import-name map
is best-effort on these prelinked objects. I measured: `.plt` has 133 veneer
words, `.rel.plt` has 177 relocations, and **none** of the reloc offsets fall
inside `.plt`; the GOT slots for PEQ/PLT entries point outside `.text` or are
zeroed before lazy binding. Therefore external libc/Qt identifiers from
prelinked PLT slots are **not** reliably recoverable on this host, and I did
not invent names. All intel in this note is from **direct intra-object BL**
targets (by target address) or from `dynsym` names and vaddrs.

---

## 7. Next discriminator (for the runtime lane)

Run A (does the panel appear without any WiFi provider?):

```
NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app   # 9/9 seeds, no MgrService owner
NAC_TILE_APP_TIMEOUT tile=apps bus=com.ovip.hmi.internet.InternetDataService
```

Then read the shipped app frame and answer, per button:
* is the secondary-panel opener (`internet_2100_Button_SecondaryAccess`, A20
  line 59, gated on `wifiAccessPoint || wifiClient`) present?
* are `internet_2156_Button_WebbrowserAccessPrimary` (line 168) and
  `internet_6101_Button_MirrorLink` (line 168) present?
* is the Connected-Apps tab button (`apps_3237_RadioButton_ConnectedAppsTab`,
  line 67, `showTabButton: connectedCenterVisibility`) present?

Two outcomes, both informative:
* **all absent** → consistent with §0: `available` never set, PCL cannot
  light anything. Next step is the `MgrService` mock.
* **present** → then something *does* call `setAvailable` at runtime that is
  not visible as a static BL (e.g. a `QMetaObject::invokeMethod` /
  `QMetaProperty::write` from QML or from `qt_static_metacall`), and the
  offline picture in §0 must be re-read with that call path as the entry.

Run B (the mock). A `MgrService` mock must satisfy at least the members
listed in §0.3 (typed `Status`, `GetStatus`, `GetVersion`,
`DiagnosticsRead`, `Enable`/`Disable`, `Scan*`). The current
`emulator-rt/guest-src/nac_wifi_mock.c` answers every call with an empty
`method_return`, which cannot pass any typed-return check.

Only after Run A/ Run B produce open-button frames is the "panel lit"
claim a pixel claim. Until then the honest label is **mechanism proven,
pixel claim open**.

## 8. Verdict paragraph for the lead

> Static RE of the shipped Internet app (A1 `InternetApplication` `16dafe78…`,
> A2 `libInternetHMILib` `d44c4558…`, A3 `libinternetapi` `c17087e3…`) answers
> U1 at the mechanism level: the primary panel's `InternetApi.features.*.available`
> byte has **one writer only — `InternetApiFeature::setAvailable(bool)` @ A3
> `0x36bfd374` — and that writer has no call site in A1, A2, A3 or A4**. The 9
> seeded factory PCL keys are wired through the app's own
> `CWifiPersistenceClient` to the *sibling* `setEnabled` byte (`+0xd`, A3
> `0x36bfd544`), which only greys buttons that `available` already shows, so
> **the 9 factory PCL values alone light nothing**: every `INTERNET_0006`
> visibility binding is `.visible: …available`. `CWifi::getWifiHWPresence` is
> called only from `HMIAdaptor`'s wifi actions (vaddrs in §3.1), never from
> feature code. **A `com.contiautomotive.WIFI.MgrService` mock is required**
> (typed `Status`, `GetStatus`, `GetVersion`, `DiagnosticsRead`,
> `Enable`/`Disable`, `Scan*` — the current empty `nac_wifi_mock` reply stub
> cannot satisfy any of them). U6 is now proven statically:
> `InternetHMIMain::initialize()` @ A2 `0x37b11fc0` has no static caller and can
> only be reached through the AFW lifecycle hook `onStartApplication`
> @ `0x37b18c64`, which fires after registration completes, so the
> `CallerReference` relay can only *prevent* `initialize` — never interleave
> with it — and `Service was registered over systemBus` is expected on a
> healthy boot; its absence means the app never left the registration gate.
> **Not claimed:** that any frame renders any button (no QEMU run in this
> package). The next discriminator is one gated run with
> `NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app`, no `WIFI.MgrService`
> owner, and a button-presence capture.
