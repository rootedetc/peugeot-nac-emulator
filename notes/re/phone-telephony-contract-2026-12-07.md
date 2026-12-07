# Phone tile (D6) — telephony `reqError=4`, stock state dependencies, and the
# guest-side mock contract that makes the REAL Phone UI leave "No phone
# connected."

**Lane:** `zeron/fleet-re-phone` (offline RE, **no QEMU**, no gate, no
`prepare_rt`, no firmware/QML/binary edit).
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is a rendered frame, a D-Bus
reply captured at runtime, or an on-car observation. "PROVEN" below means
**static**: a byte offset in a named, sha256-pinned shipped artifact, verified
by linear disassembly of that offset. "INFERRED" and "UNKNOWN" are labelled
where the static evidence stops.

---

## 0. Method and its hard limit (read this before citing anything)

1. **No decompiler ran.** The REA MCP server is connected (`binary_session`
   reports a healthy engine and one opened target: `usr/bin/TelephonyService`
   sha256 `3c730667…`) but **every static-analysis provider is rejected**
   (`binary_overview`, `read_bytes`, `address_to_file_offset`):
   - `ghidra`: `unsupported_version` — installed
     `/Users/marko/Applications/ghidra_12.1.4_PUBLIC` (12.1.4); REA accepts
     `12.x (>=12.2)`;
   - `hopper`: launcher missing; `ida`: `REA_IDA_MCP_CONFIG` unset;
     `kuna`: `REA_KUNA_COMMAND` unset.
   No other provider advertises native ARM code reading, so `procedure_pseudo_code`
   / `analyze_function` are not reachable. This is an environment blocker, not a
   target refusal; the fix is a Ghidra ≥ 12.2 install outside this offline lane.
2. **What ran instead:** read-only capstone/pyelftools helpers written for this
   lane (throwaway, under the approved temp directory; nothing committed as a
   repo tool — see §9 for the exact one-liners if the lead wants them
   committed):
   - literal-pool/label xref and ARM/Thumb linear disassembly of `.text`
     (`0xcf68`–`0x91cc0` for `TelephonyService`);
   - data-flow over `movw`/`movt`/`ldr [pc,#n]` to a call, so the **DLT log
     template but not the "fmt%d" shorthand convention** is decoded: the
     binaries pass every template string to `dlt_user_log_write_string`
     (`0xdcd64`…) explicitly, so a semantic log line like
     `"CPluginManagerHandler::" "SetActivation" "(" "phoneID =" …, "activ ="
     … "reqError =" <int>` can be reconstructed verbatim;
   - GDBus string-run harvesting (`gdbus_signs.py`-style) for interface/member
     signatures.
3. **Line-number parity:** the shipped DLT templates carry the source line as a
   separate `dlt_user_log_write_int(0x1c8 = 456)` element
   (`TelephonyService` `0x64088`→`0x6408c`), which lets a future runtime log be
   matched to a static site exactly.
4. All addresses below are **file-virtual** addresses of the named artifact.
   `TelephonyService` has one PT_LOAD-style `.text` at `0xcf68`…`0x91cc0`
   (VMA == file offset for this binary, checked), so `address == file offset`.

### Artifact pins (all claims below cite these)

| artifact | sha256 |
|---|---|
| `usr/bin/TelephonyService` | `3c730667ba1b0517663ec51fcda75393e1889285ae92e1cc10a137aa1d873682` |
| `usr/bin/PhonePluginBtWrapper` | `45f8e4d9bd21c016f00a68c655ed8759b4a52d0e12ad10af6bef7704c97932c8` |
| `usr/bin/hfc` | `1052c9c6f2966ddbdab1a6d67dc86e8f676b3d27516a1cb90163f87f395713ad` |
| `usr/bin/ovip/Conn/PhoneApplication` | `9b1017c67fef4195a5c74ac678dc5038441738a101a53b5310e7548440919074` |
| `usr/lib/ovip/AppFwk/Domains/libAfwPhoneFrameworkService.so` | `8c82c36e33840d04ec6f3fa431fc46dadc9ea8b3dca065947d9f9abfacd82bb7` |
| `usr/lib/ovip/AppFwk/Domains/libAfwPhoneAppService.so` | `7372449261183e7d7ae36f4f6e34dfd841f9d13cc3b9c0e895e4bb579171f01e` |
| `usr/lib/ovip/AppFwk/Domains/libPhoneHMIServiceBrokerLib.so` | `9a2c8e0e450769c6dfaefe961919a4b799d2e580669346dc25cd03063d351bad` |
| `usr/lib/ovip/Conn/libPhoneHMILib.so.1.0.0` | `414cd00aae1e177f056e219dcc5126bf91e9754926c4bbaacb1c85a927c066eb` |

Firmware tree: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`
(staged read-only; not modified).

---

## 1. Which D-Bus method returns `reqError=4`

**PROVEN (static).** `reqError` is the **first out-argument of
`com.contiautomotive.TelephonyService.PluginManager.*`**, not an error code
invented by the launcher:

| interface | member | signature in | out | evidence |
|---|---|---|---|---|
| `com.contiautomotive.TelephonyService.PluginManager` | `SetActivation` | `nb` (i.e. `s` + `b`) | `i` named `reqError` | `TelephonyService` `.rodata` `0x956d8` `"phoneID"`, `0x956e0` `"reqError"`, `0x956f8` `"phoneId"`, `0x95700` `"activate"`, member strings `0x9484c` `"SetActivation"`, `0x94864` `"GetActivation"`, `0x948cc` `"GetDeviceConnection"`, `0x94908` `"GetPhoneType"`, `0x94890` `"GetPhoneName"`, `0x94934` `"SelectPhoneAudio"`; arg-name table `0x95890`–`0x95940` (`errorCode`, `availOps`, `SuppServices`, `activ`, `a(sis)`, `count`, `errorCodeCme`, `serviceCall`, `devC…`) |
| `…PluginManager` | `SelectPhoneAudio` | `s` | `i` named `reqError` | same table; the only two `Region`-style `i`-out members of the parent are `SetActivation`, `SelectPhoneAudio`, `SetMicroGain`, `SetSpeakerGain`, `SetECNREnabled`, `SetPrivacyMode`, `SetCallWaitingEnabled`, `SetVoiceRecognition` |

**Where the parent answers.** `CPluginManagerHandler` is the object that
handles the parent call. Its `SetActivation` command object logs exactly the run
the STATUS board quotes:

```
TelephonyService 0x63ebc  (CPluginManagerHandler::SetActivation, ARM)
 0x63ee0  mov   r2, #4
 0x63ee0  str   r2, [r3]          ; *out_err   = 4   <-- the default reqError
 0x63ee4  beq   0x64024           ; no plugin loaded  -> log 712-ish, return 4
 0x63ee8  ldr   r1, [r0, #0x38]   ; plugin pointer
 0x63eec  adds  r4, r1, #0
 0x63ef0  movne r4, #1            ; r4 = (plugin != 0)
 0x63ef4  cmp   r4, r6            ; r6 = requested `activ`
 0x63ef8  beq   0x63ff8           ; already in that state -> *out_err = 0
 0x63efc  ldr   lr, [ip]          ; ip = plugin->vtable
 0x63f08  add   r2, r0, #8        ; phoneID std::string
 0x63f14  ldr   ip, [lr, #0x2c]   ; vtable + 0x2c = SetActivation forwarder
 0x63f18  blx   ip
 0x63f1c  mov   r2, #0
 0x63f20  str   r2, [r5]          ; *out_err = 0 after a successful forward
 0x63f24→0x64018 log "…(phoneID =, activ =, reqError =)" and return
```
and the log template is reproduced verbatim from the same block
(`0x63f64` `"CPluginManagerHandler::"`, `0x63f98`/`0x63f9c` `"): phoneID ="`,
`0x63fb8` `"activ ="`, `0x63fd4` `"reqError ="`). The **only** value written to
the `reqError` slot in this function before the forward is the literal `4`
(`0x63ee0`); after a forward it is overwritten with `0` (`0x63f20`).

**So `reqError=4` means: "the requested activation state is not reachable by
this handler path for that key"** — concretely, the `bytes` the app-side
`SetActivation` call returns, either because the handler has **no plugin for
that `phoneID`** (`0x63ee4` branch) and falls through to its error log, or
because the **forwarded call to the plugin returned an error** (the value is
left/rewritten on that path and logged at `0x63fd4`; the plugin-side error
type is the shipped `com.contiautomotive.Telephony.Error.*` GDBus error domain,
24 members harvested from `PhonePluginBtWrapper` `.rodata` `0x38f00`-area,
e.g. `PhoneFailure`, `NoConnection`, `NotAllowed`, `NotSupported`). The exact
numeric mapping of each `Telephony.Error.*` member is **not** in the binary as a
plain constant table (the wrapper maps them in
`convertTelephonyErrorToPluginError`, `.rodata` string present) — **UNKNOWN**
without a decompiler; it does not matter for the mock, because the mock is the
plugin and answers `(0,0)` on success (§5).

**Why run 12 got `reqError=4` and never reached the plugin stand-in** —
**INFERRED from the code above plus run 12's own evidence**:
- run 12 called `SetActivation` with the **bus name**
  `com.contiautomotive.PhonePlugin_BT` as `phoneID`
  (`evidence/phone-2026-12-06/app-phone-run12/`, `NAC_TILE_PHONE_ACTIVATE …
  reqError=4`). The plugin-side `SetActivation` never logged, so the forward at
  `0x63f18` never happened: the handler's plugin lookup for that key failed and
  it took the `0x63ee4`/error branch, which leaves `4` in the out slot.
- The key the plugin loader uses is not the bus name: `PhonePluginBtWrapper` is
  launched with an **object-path argument**
  (`oip-pi-phoneplugin0.service`: `ExecStart=/usr/bin/PhonePluginBtWrapper
  /com/contiautomotive/Telephony/BtObject0`) and that literal also appears
  inside the TelephonyService binary (`.rodata`
  `"/com/contiautomotive/Telephony/BtObject0"`), next to
  `"/com/contiautomotive/PhonePlugin_BT/PPObject"` and
  `"/com/contiautomotive/PhonePlugin_BT2."`. So
  `phoneID ∈ {"/com/contiautomotive/Telephony/BtObject0",
  "/com/contiautomotive/PhonePlugin_BT/PPObject",
  "com.contiautomotive.PhonePlugin_BT"}` is the three-way discriminator the
  next runtime run must print (the launcher already probes exactly these three
  after run 12 — `NAC_TILE_PHONE_KEY_PROBE`).

**Does the app even need `SetActivation` to leave the disconnected screen?** —
**INFERRED no**: the plugin loader already probes `GetActivation`,
`GetDeviceConnection`, `GetPhoneType` on proxy construction
(`onReturn_BluetoothManager_GetDeviceList_ForInitialState` and
`phoneReadyInitialization` strings in `PhonePluginBtWrapper` `.rodata`), and
run 10 already showed `TelephonyService.GetPhoneDeviceList → count=1`. The app
branch is therefore better attacked by making `GetDeviceConnection` and the
device-list fields answer the "connected" values (§4) — `SetActivation` is a
secondary path (`CCommandSerializer` `]: activate =` bool, `0x6f7c0`).

---

## 2. What the stock Phone app actually requires (service graph)

**PROVEN (static, XML + binaries):**

```
PhoneApplication  (usr/bin/ovip/Conn/PhoneApplication, PhoneAppManifest.xml, StartMode=autostart)
 ├── QSF service "PhoneHMIService" (usr/share/ovip/AppFwk/Conn/PhoneHMIService.xml)
 │     → usr/lib/ovip/AppFwk/Domains/libPhoneHMIServiceBrokerLib.so
 │     → continental.services.IPhoneHMIService  v1.1
 │     → bus name com.ovip.hmi.PhoneService, object /OPhoneHMIService
 │       (policy etc/dbus-1/system.d.closed/com.ovip.hmi.PhoneService.conf;
 │        the launcher's show call is
 │        com.ovip.hmi.PhoneHMIService.sltShowPhoneScreen(int32:0))
 ├── QSF service "PhoneDataService" (status-bar mirror, PhoneDataServiceLoaderPlugin)
 ├── TelephonyService client: libAfwPhoneFrameworkService.so proxies
 │     com.contiautomotive.TelephonyService  /com/contiautomotive/TelephonyService/TSObject
 │       interfaces .PluginManager, .Phone, .BasicCall, .ThreeWayCall, .Apple, .Audio*
 └── sibling data services the phone screens read (same domain dir):
       AddressBookHMIService, MessagingHMIService, ConnectivityHMIService,
       InternetDataService, USBFrameworkService, TelematicBoxFrameworkService
```

* `PhoneDataService.xml` and `PhoneHMIService.xml` are the **only** two phone
  QSF services; the status-line phone icons are `<unknown>`-safe (no phone bits
  are required there — the status line has its own CarInfo path, G3).
* **The plugin boundary (what makes "connected" possible)** — `PhonePlugin_BT`:
  `usr/share/dbus-1/system-services/com.contiautomotive.PhonePlugin_BT.service`
  (systemd `oip-pi-phoneplugin0.service`, `After=oip-pi-telephonyservice.service`,
  `User=contel`), binary `usr/bin/PhonePluginBtWrapper`, bus name
  `com.contiautomotive.PhonePlugin_BT` (+ `…_BT2`), object
  `/com/contiautomotive/PhonePlugin_BT/PPObject`, interfaces
  `.Plugin .Phone .Audio .BasicCall .ThreeWayCall .Apple`.
* **TelephonyService** (`usr/bin/TelephonyService`, unit
  `oip-pi-telephonyservice.service`, `BusName=com.contiautomotive.TelephonyService`,
  `WatchdogSec=10`, `sd_notify`), object
  `/com/contiautomotive/TelephonyService/TSObject`, and it is the component
  that **aggregates** every plugin into
  `PluginManager.GetPhoneDeviceList → (q count, a(sis) list)` where the struct
  is `(s phoneId, i phoneType, s name)` (signature string `(q@a(sis))` at
  `.rodata` `0x94878`-area; `a(sis)` string at `0x958c0`).
* **D-Bus policy is not a gate**: the active config dir `etc/dbus-1/system.d/`
  holds only `punch.conf` (`<allow own="*"/>`, `<allow send_destination="*"
  eavesdrop="true"/>`); the phone policies sit in `system.d.closed/`.
* **hfc** (`usr/bin/hfc`) is the hands-free controller the phone app talks to
  for audio routing (`com.contiautomotive.hfcd.ihfc` proxy, `TelephonyService`
  `.rodata` `0x9c590`); it is **not** on the state path to "connected".

**Stock reactivity (what the UI listens to)** — **PROVEN (static, string
tables)**: `libAfwPhoneFrameworkService.so` exposes the QSF slots
`sltActivationChanged`, `sltDeviceConnectionChanged`, `sltPhoneDeviceListChanged`,
`sltAvailableServicesChanged`, `sltSupportedServicesChanged`,
`sltPhoneStatusChange`, `sltCallStatusChange`, `sltRingStateChanged`,
`sltBatteryChanged`, `sltSubscriberChanged`, `sltSignalStrengthChanged`
(`…Changed` for operator/model/IMEI/manufacturer/SW version), i.e. the app is
**push-driven** by these signals and **pull-driven** by the getters; a mock
that answers only getters and never emits the signals will look stale until the
app re-polls. The status bar replica reads `PhoneDataService`, not
`TelephonyService` directly.

**App-side enum mapping** — **UNKNOWN** (no decompiler): the numbers come from
`libphoneapi.so` "`translateDbusToQt*`" helpers. What is fixed is the
*meaning* per interface: `GetDeviceConnection → i` "devConnected",
`GetPhoneType → i`, `GetActivation → i` "activ"/"active", battery and signal on
the shipped `0..5` scale (used by run 10–12 fixtures 3 / 4). Values must be
taken from the shipped `PhonePlugin.Plugin.DeviceConnectionChanged(si)`
documented signature (`s` key + `i` state) rather than assumed: **state 2 =
"connected" is a run-12 hypothesis, not a proof**; the mock must be able to
sweep `0..4` from the launcher (`NAC_PHONE_MOCK_DEVICE_CONNECTION`).

---

## 3. `DeviceConnectionChanged` payload — the one contract bug found here

**PROVEN (static).** The TelephonyService side declares the parent signal with
**two** arguments, `(s, i)`:

```
TelephonyService .rodata 0x94a46 "PluginManagerSkeleton"
                          0x94a5c "(ss)"          <- SetActivation in-args (s,b) blit form
                          0x94a64 "MacAddressChanged"
                          0x94a78 "(si)"
                          0x94a80 "DeviceConnectionChanged"   <- (s phoneID, i state)
                          0x94a98 "LastUnsolicitedErrorChanged"
                          0x94ab4 "(siii)"
                          0x94abc "LastServiceErrorChanged"
                          0x94ad4 "(su)"
                          0x94adc "AvailableServicesChanged"
                          0x94af8 "SupportedServicesChanged"
                          0x94b14 "ActivationChanged"
                          0x94b28 "PhoneDeviceListChanged"
```
and its own `get-property` string echoes it: `(ss)…MacAddressChanged…(si)…
DeviceConnectionChanged…(siii)…LastServiceErrorChanged…(su)…
AvailableServicesChanged…SupportedServicesChanged…ActivationChanged…
PhoneDeviceListC…`.

The **plugin** side (provider) declares the same signals **with one argument
each** (`PhonePluginBtWrapper` `.rodata`, `man` runs after each skeleton name):

```
0x38e07 PluginSkeleton   → MacAddressChanged, LastUnsolicitedErrorChanged,
                           ActivationChanged(?), SupportedServicesChanged(?),
                           DeviceConnectionChanged(?)          [no inline sigs]
0x39087 PhoneSkeleton    → VoiceRecognitionActive, CountryCodeChanged,
                           OperatorNameChanged, SignalStrengthChanged,
                           RoamingStatusChanged, ServiceAvailabilityChanged,
                           BatteryChanged, SubscriberChanged
0x3928f AudioSkeleton    → SampleRateSelected, AudioActiveChanged, HandsfreeActive,
                           ECNREnabledChanged, SpeakerGainChanged, MicroGainChanged
```
The `PTree` argument groups in `TelephonyService`'s own parent interface are
therefore `(si)` on `DeviceConnectionChanged` while the plugin emits
`DeviceConnectionChanged(i)`. **Consequence for the mock: the mock is the
plugin, so it must emit the plugin form; `TelephonyService` re-emits the
parent form.** The existing `NAC_PHONE_MOCK_*` stand-in
(`emulator-rt/guest-src/nac_phone_mock.c` on `zeron/orch-phone-complete`)
already emits `DeviceConnectionChanged(i)` — correct — but it emits it at
fixed ticks (10/30/60 × 200 ms) and only once with the current state, which is
weaker than §5's cadence requirement.

---

## 4. Full mock contract (exact, from the shipped GDBus metadata)

Reproduce the strings exactly; names are case-sensitive, including the shipped
typos (`GetMircroGain`, `manufacter`).

### 4.1 Bus names / objects (PROVEN, string runs)

| role | bus | object | who owns it normally |
|---|---|---|---|
| plugin (mock target) | `com.contiautomotive.PhonePlugin_BT` | `/com/contiautomotive/PhonePlugin_BT/PPObject` | `usr/bin/PhonePluginBtWrapper` (argv `…/BtObject0`) |
| plugin #2 | `com.contiautomotive.PhonePlugin_BT2` | `/com/contiautomotive/PhonePlugin_BT2` | second wrapper instance (out of scope) |
| aggregator (stock) | `com.contiautomotive.TelephonyService` | `/com/contiautomotive/TelephonyService/TSObject` | `usr/bin/TelephonyService` |
| BT manager (stock, for `phoneReady`) | `com.contiautomotive.Bluetooth.MgrService` | `/com/contiautomotive/Bluetooth/BtObject` | BT manager |
| phone app (stock) | `com.ovip.hmi.PhoneService` | `/OPhoneHMIService` | `PhoneApplication` |
| hfc (stock) | `com.contiautomotive.hfcd.ihfc` | `/hfcd/ihfc` | `usr/bin/hfc` |

### 4.2 `com.contiautomotive.PhonePlugin.Plugin` (provider side)

| method | in | out |
|---|---|---|
| `SetActivation` | `b active` | `(ii)` |
| `GetActivation` | — | `b` |
| `GetDeviceConnection` | — | `i` |
| `GetPhoneType` | — | `i` |
| `GetPhoneName` | — | `s` |
| `GetSupportedServices` | — | `u` |
| `GetLastUnsolicitedError` | — | `i` |
| `GetMacAddress` | — | `s` |

signals (plugin form): `ActivationChanged(i)`, `DeviceConnectionChanged(i)`,
`SupportedServicesChanged(u)`, `LastUnsolicitedErrorChanged(i)`,
`MacAddressChanged(s)`.

### 4.3 `com.contiautomotive.PhonePlugin.Phone`

| method | in | out |
|---|---|---|
| `GetBattery` | — | `i` |
| `GetSubscriber` | — | `(is)` |
| `GetModel` | — | `s` |
| `GetIMEI` | — | `s` |
| `GetManufacturer` | — | `s` |
| `GetSWVersion` | — | `s` |
| `GetServiceAvailability` | — | `i` |
| `GetRoamingStatus` | — | `i` |
| `GetSignalStrength` | — | `i` |
| `GetOperatorName` | — | `s` |
| `GetCountryCode` | — | `q` |
| `SetVoiceRecognition` | `b activate` | `(ii)` |

signals: `SubscriberChanged(@(is))`, `BatteryChanged(i)`,
`ServiceAvailabilityChanged(i)`, `RoamingStatusChanged(i)`,
`SignalStrengthChanged(i)`, `OperatorNameChanged(s)`, `CountryCodeChanged(u)`,
`VoiceRecognitionActive(b)` (inline gdbus signatures harvested at
`PhonePluginBtWrapper` `0x39087`–`0x39134`; the `SubscriberChanged` signature is
literally `(@(is))` at `.rodata` `0x38f60` — verified again after the tool
output dropped the leading `@`).

### 4.4 `…PhonePlugin.Audio`, `.BasicCall`, `.ThreeWayCall`, `.Apple`

Same member set the contract note pinned
(`PhonePluginBtWrapper` `.rodata` `0x39148`–`:39380`), e.g. `SetMicroGain(@(uuuu))`,
`…`, `GetCalls() → (q@a(qiii(si)b))`, `Dial(s) → (ii)`, `GetSiriStatus() → i`.
The mock needs them **only** to answer `UnknownMethod` cleanly on paths the app
probes during startup; none gates the connected state.

### 4.5 `org.freedesktop.DBus.Properties` — **empty is correct**

No `GDBusPropertyInfo` exists for any `PhonePlugin.*` interface (both binaries
carry NULL property arrays → the only property string is the generated
`No property with name %s`), so `GetAll` must return `a{sv}` with **zero**
entries. A `Get` on any name must return the standard
`org.freedesktop.DBus.Error.UnknownProperty`.

---

## 5. Cadence the mock must keep (so the real UI is not stale)

Derived from the push-pull split in §2; each item is testable with
`dbus-monitor --system` on the mock's connection:

1. **Name acquisition first**, then answers. The wrapper requests its bus name
   at startup (`.rodata` `on_bus_acquired` / `on_name_acquired`); the mock
   should request `…PhonePlugin_BT` before `TelephonyService` starts the scan,
   otherwise the loader sees no plugin (the `0x63ee4` path → `reqError=4`).
2. **On every method call, answer with current state**, never with a stale
   snapshot: getters must be side-effect free and cheap.
3. **Emit `DeviceConnectionChanged(i)` on every state transition**, and
   re-announce `ActivationChanged` + `DeviceConnectionChanged` +
   `SupportedServicesChanged` after TelephonyService's proxy appears (the
   existing stand-in's tick 10/30/60 pattern is acceptable but should be driven
   by `NameOwnerChanged` for `com.contiautomotive.TelephonyService` and
   `com.ovip.hmi.PhoneService`, not by wall-clock ticks).
4. `PhoneDeviceListChanged` is **parent-only**: the mock never emits it; it is
   `TelephonyService` who re-emits `(su)`-family signals to the app. The mock's
   job is to make `GetActivation`/`GetDeviceConnection` return connected so the
   aggregate list is non-empty.
5. **hfc is optional** for the frame: only call audio (`SelectPhoneAudio`)
   routes through it.

---

## 6. CarPlay service-state visibility (in scope, state only)

**PROVEN (static, XML):**
* `usr/share/ovip/AppFwk/Conn/CarPlayQtService.xml` — QSF service
  `CarPlayQtService`, lib `usr/lib/ovip/AppFwk/Domains/libCarPlayQtService.so`,
  interface `com.ovip.carplay.CarPlayQtService.CarPlayQtServiceInterface` v1.1,
  `bustype=dbus_system`, **`busname=com.ovip.carplay.CarPlayQtService`**,
  `implements=ICarPlayQtService` — this is the name the Phone/CarPlay HMI
  reads for "CarPlay available" state (the DAEMON side is
  `usr/bin/CarPlayApplication` + `libCarPlayAppFwkService.so`).
* `usr/share/ovip/AppFwk/Conn/CarPlayService.xml` — AFW `CarPlayService`
  (`libCarPlayAppFwkService.so`) exposes interface objects on bus
  `com.contiautomotive.cedc` (interfaces `…CarPlayService.CEDevice`,
  `.Configuration`, `.ResourceSynchronization`, `.ServiceControl`, `.System`).
  `com.contiautomotive.cedc` is the CED controller daemon (also drives
  `libBluetoothAL.so`/`libCarPlayAL.so` in `usr/lib/ovip/Conn/`).

**Status on the board** (`GOALS.md` §3, 2026-11-27): `CarPlayApplication` is
alive in the stock lane but **no live owner of
`com.ovip.carplay.CarPlayQtService`** has been observed.
**Contract for a state-only mock:** own `com.ovip.carplay.CarPlayQtService`,
answer the `ICarPlayQtService` members with "not connected / not available"
(default `libCarPlayQtService.so` constants, which the Phone UI already tolerates
in today's frames), and emit its state-change signal only when a real session
exists. **Real iPhone session out of scope** (needs MFi; `CARPLAY-FEASIBILITY-2026-11-27.md`).
**UNKNOWN**: the exact member list of `ICarPlayQtService` (interface is not in
the 5 interfaces of `CarPlayService.xml`; it is generated from the QSF
`.so` metadata, which needs either the decompiler or a runtime
`org.freedesktop.DBus.Introspectable.Introspect` on the daemon).

---

## 7. Launcher / stand-in status in the tree (read-only check)

The existing stand-in `emulator-rt/guest-src/nac_phone_mock.c` (branch
`zeron/orch-phone-complete`, 857 lines) implements §4.1–4.5 correctly
(bus name, PPObject, 5 interfaces, empty `GetAll`, `SetActivation→(ii)` with
`ActivationChanged`). **It is not on `main`/this branch**; the tips that carry
it are `zeron/orch-phone-complete`, `zeron/orch-app-phone`. Its deltas against
§5 are: tick-based re-announcement instead of `NameOwnerChanged`-driven, and a
single `DeviceConnectionChanged` value (2) instead of a sweep knob.

---

## 8. Verified / not verified

**PROVEN (static, addresses above):** D-Bus member/signature tables for both
parent and plugin; `reqError` is `SetActivation`/`SelectPhoneAudio`'s out arg
and 4 is the handler's "activation not reachable" default written at
`TelephonyService 0x63ee0`; the parent-vs-plugin `(si)`/`(i)` signal asymmetry;
the device-list aggregate signature `(q@a(sis))`; XML service graph;
CarPlay bus-name split (`com.ovip.carplay.CarPlayQtService` HMI name vs
`com.contiautomotive.cedc` AFW objects); D-Bus policy `punch.conf` only.

**INFERRED:** the `phoneID` key space (`BtObject0` object path /
`PPObject` / bus name) that decides `reqError=4`; that the app leaves the
disconnected area on `GetDeviceConnection`+list rather than on `SetActivation`.

**UNKNOWN / no-claim:** the numeric `DeviceConnection`/`PhoneType` enum the
`libphoneapi.so` branch treats as connected (must be swept at runtime); the
`Telephony.Error.*` → `4` mapping; `ICarPlayQtService` member list; whether
`libAfwPhoneAppService.so` (the AFW domain side) adds another state gate before
the QML — `PhoneDataService` feeds the status bar, `PhoneHMIService` the app, and
neither is proven to forward `TelephonyService` state.

**Runtime evidence deliberately not produced here** (offline package): no
frame, no `dbus-monitor` capture, no `NAC_TILE_PHONE_*` line.

---

## 9. Next discriminator (one gated run, slot 7)

```sh
cd <worktree on zeron/fleet-phone-activate or a rebased stand-in branch>
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=7 \
NAC_RT_MEM=512M NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_TILE_PHONE_MODE=paired NAC_TILE_PHONE_KEY_PROBE=1 \
NAC_PHONE_MOCK_DEVICE_CONNECTION=2 NAC_PHONE_MOCK_TYPE_SWEEP=0,1,2 \
SIX_TILES=phone SIX_EVIDENCE=evidence/phone-2026-12-07/run13 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Read, in this order — the first line that disagrees localises the failure:

1. `NAC_TILE_PHONE_ACTIVATE try=… key=… reqError=…` for the three keys of
   §1 → one of them must give **`reqError=0`**; then
2. `NAC_PHONE_MOCK_SET_ACTIVATION active=1` (proves the forward at `0x63f18`
   reached the plugin);
3. `NAC_TILE_PHONE_AGGREGATE` → `connection` must not be `255`, `type` must not
   be `0`, name must not be `""`;
4. `dbus-monitor --system "interface='com.contiautomotive.PhonePlugin.Plugin'"`
   in the guest (`NAC_RT_DBUS_TRACE=1`) to confirm the **plugin-form**
   `DeviceConnectionChanged(i)` and the parent re-emit `(si)`;
5. only then `01-phone-open.png` — the connected content area (operator name,
   phone name, battery/signal) with pixel count **≠ 11,904** (the shipped
   disconnected frame's count from `evidence/r32`, `evidence/final-phone`).

A changed frame without markers 1–4 is not a provider pass; markers 1–4
without a changed frame is a **no-claim with the exact missing member**.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
