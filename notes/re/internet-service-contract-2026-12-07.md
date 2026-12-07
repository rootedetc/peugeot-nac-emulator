# Internet app (G6/D7) — which shipped service owns its data, and the mock connectivity contract

**Worker:** `zeron/fleet-re-internet` (G6/D7 Internet, offline RE package) ·
**date:** 2026-12-07 · **branch:** `zeron/fleet-re-internet`
**Mode:** OFFLINE static RE only. **No QEMU, no gate lock, no `prepare_rt`
build, no firmware/QML/binary edits.** `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

**Environment limit (read before trusting the method).** The REA MCP server
(`tools.rea.*`) accepts the target (`open_binary` → `kind=executable
format=elf architecture=arm`, sha256 recorded below) but **every decompiler /
procedure-inventory operation is refused** on this host: `ghidra` is
12.1.4 and REA requires ≥12.2, `hopper`/`ida`/`kuna` are not configured
(`provider_unavailable`). Evidence therefore comes from
(a) shipped files on disk, (b) `objdump -d --triple=armv7-linux-gnueabihf`
(ARM32, symbols present, so call sites are named), and (c) the `craft-anything`
builtin clean-room engine (`engine=builtin 0.6.1`) for function inventory and
instruction listings, whose evidence ids are quoted. No decompiler output is
paraphrased anywhere below; where I read a control flow it is from
instruction text with the VMA cited.

---

## 0. Short answer

| Question | Answer | Confidence |
|---|---|---|
| Which shipped service owns the **primary panel content**? | **`CWifiAppLogic`, inside `InternetApplication` itself.** The app hosts its own connectivity/business layer (`CWifiAppLogicMain` ← `WifiAppLogicMainWrapper::getWifiAppLogicIF()` → `SWifiAppLogicIF`) and publishes it on the system bus as **`com.wifiapp.service.dbus`** / `/WifiAppServiceObj` / interface `com.wifiapp.service.dbus` (`getAvailability`, signal `sgnWifiAvailableState`). | proven (imports, symbols, embedded adaptor XML) |
| Does the shipped **`com.ovip.hmi.internet.InternetDataService`** feed the panel? | **No — it is an *export*, not an input.** The app declares 0 occurrences of `InternetDataService` in its own binary and `libInternetHMILib` consumes no `IInternetDBusClient`; instead the app **owns** that bus name through the shipped adaptor (`InternetHMIMain::initialize` → `InternetDBusServer::registerService` → QSF `loadAdaptor("InternetDataServiceAdaptorPlugin")`), exporting WiFi state it already computed. Its only foreign consumer is the **status-line group plugin**. | proven (§2.1, §3.4) |
| Who **publishes** `InternetDataService`'s three signals, and from what data? | The **app's own `InternetDBusServer`** (A2), fed by its in-process `HMIAdaptor` ← `CWifiAppLogic`. The shipped adaptor (A5) does `registerObject`/`registerService` on the system bus and relays the server's `sgnWiFi*` through `QDBusAbstractAdaptor::setAutoRelaySignals(true)` (`0x41bc`). Nothing else in the image implements or emits the interface. | proven (§3.2–§3.4) |
| So what makes **connected content** appear? | **PCL telecoding, read by the app**, not a D-Bus signal. `InternetApi.features.*.available` gates every tab/button in `INTERNET_0006`, and `libInternetHMILib` carries **no** PCL key literal — the keys live in `InternetApplication` (`ERG_DUU_BTEL_HW_WIFI_000` … `ERG_DUH_BTEL_OBC_000`). The 9 factory values are already seeded by the RFC fixture lane. | feature set: proven; *which mechanism writes `features.*` at runtime*: **partly open** (§5 U1) |
| What must a mock connectivity provider implement? | **`com.contiautomotive.WIFI.MgrService`** — the name the app's WiFi layer proxies — with the `CWifiManagerService` member set of §4.2. **Not** `InternetDataService`. | proven (§4) |

**One line:** `InternetDataService` is real but it is the app's **export** (WiFi state for the status line), not the panel's input. The primary panel is gated by `InternetApi.features.*` and fed by the app's own `CWifiAppLogic` ← `com.contiautomotive.WIFI.MgrService`; so the mock to build is **`WIFI.MgrService`** (§4) plus the existing PCL telecoding — **not** an owner for `InternetDataService`.

---

## 1. Artifact pins (sha256, W4 `44.07.33.32`, read-only)

Root: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (`ROOTFS`) and
`firmware/w4-44.07.33.32/unpacked/ui` (`UI`). Sizes from the shipped tree.

| # | artifact | sha256 | bytes |
|---|---|---|---|
| A1 | `ROOTFS/usr/bin/ovip/Conn/InternetApplication` | `16dafe78e8aa01765f8d20a159870172f4aa3a9dd9c3f3eea0ef3d993ea449a1` | 1 099 032 |
| A2 | `ROOTFS/usr/lib/ovip/Conn/libInternetHMILib.so.1.0.0` | `d44c45589cb8be95bc7b73ee3c3eb685c06dac3b0fd106f4a69de00ee6110a45` | — |
| A3 | `ROOTFS/usr/lib/libinternetapi.so.1.0.0` | `c17087e35eb0d76956ea9cd1a3be16967ed61e4174610a11943e16100d3850b1` | — |
| A4 | `ROOTFS/usr/lib/qt5/qml/InternetApi/libdeclarative_internetapiplugin.so.1.0.0` | `cf3c7af005cc3ae55f63903142ba211ab3a9a38e44d7b6a037273c9489b26914` | — |
| A5 | `ROOTFS/usr/lib/ovip/AppFwk/Domains/libInternetDataServiceAdaptorPlugin.so` | `952f5481da0aedd9f3e49f0e2f99cfa2d6304e27a2212bf76042e488219659e0` | 49 260 |
| A6 | `ROOTFS/usr/lib/ovip/AppFwk/Domains/libInternetDataServicePlugin.so` | `3a2440679fb7f0cb08d34be089e971f71130b06706d8bc90e538c3cf6239dd16` | 85 000 |
| A7 | `ROOTFS/usr/lib/ovip/GroupsPlugins/libInternetHMIGroupPlugin.so.1.0.0` | `a4c4989ffb86d3a6341e55e8955af18ee984ac7978d41dc4777a16f549b7921c` | — |
| A8 | `ROOTFS/usr/lib/ovip/AppFwk/Domains/libAfwWifiFrameworkService.so` | `f36e230128901246f9b1751177213cf18b577d06014d2e16b3c41ba22a6861d9` | — |
| A9 | `ROOTFS/usr/lib/ovip/AppFwk/Domains/libAfwWifiAppService.so` | `706113c673b1b6d175e1191dcd84fdb33956ddc3fdd211ad5a51403b9cfc04b1` | — |
| A10 | `ROOTFS/usr/sbin/wifimgr` | `eb7d4b3aa0da21f13f18529e55dfa54dfcd9aab51e804ad16fdfe7a2e041929c` | — |
| A11 | `ROOTFS/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` | `6aa34532c5dc7885c3e4cfadca30ecdb4a29020ade9bd1e1316d5395e4c5ad42` | 205 824 |
| A12 | `ROOTFS/usr/share/ovip/AppFwk/Conn/InternetDataService.xml` | `fd9b6ca3e17024199019ed2f178224c17526a2b13f3684af3c3a8d89f2b8d956` | — |
| A13 | `ROOTFS/usr/share/ovip/AppFwk/InstalledApplications/InternetAppManifest.xml` | `ed73534479ac823f8dd8d83e2be96231ae8c7a2842fd9bba36be2e58ad7e83f6` | — |
| A14 | `ROOTFS/etc/systemd/system/ovip-sys-conn-internet-app.service` | `6881abac838bbc3c6a8f700d2bcb9412a3e785c645bdda4a9fe573bcaf3f5db2` | — |
| A15 | `ROOTFS/usr/share/dbus-1/system-services/com.wifiapp.service.dbus.service` | `436d1e1acf4fc63a60ef7d5f366d7dfc0fd3621582c7e83cd6ae8458d4c4f444` | — |
| A16 | `ROOTFS/usr/share/dbus-1/system-services/com.ovip.hmi.internet.InternetDataService.service` | `bb6ebbb2215974b83efabb80ba30500c291c5c26d6476dd73a8376e5f51fe0b1` | — |
| A17 | `ROOTFS/etc/dbus-1/system.d.closed/com.ovip.hmi.internet.InternetDataService.conf` | `dc617ed350859170229022aff6dbe35aa19e018896c44bb95b5c71da66710a25` | — |
| A18 | `ROOTFS/etc/dbus-1/system.d.closed/com.connectivity.wifial.wifiappservice.conf` | `5517adc68f1c1478659a684824ecdf5b64e2fb6100a657fdda99af011b25cf2d` | — |
| A19 | `ROOTFS/etc/dbus-1/system.d/punch.conf` (active policy) | `1298651f714359c19c922ee062836995c60afd06d3b59715122c83b444803f59` | — |
| A20 | `UI/media/datastore/ui/HMIApplications/Conn/Internet/qml/InternetHMILib/INTERNET_0006SkinLogic.qml` | `daa0fd9bb71356280800cc36d4d7a1e8599754880086edc2c07a749bb5fee3f6` | — |
| A21 | `…/INTERNET_0005SkinLogic.qml` | `45b38150728ca7951be9450ec8d7be7463b8390e6250a64158a57e6a049c02e7` | — |
| A22 | `ROOTFS/usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` | `e83eca1d264a736ae21ac9fdec562474705986ee2666137327a2183587c3a820` | — |
| A23 | `ROOTFS/usr/share/ovip/Si/configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC` | `8bea07633506e16e6104f407ba2bcf88d53b1fc0ba92a40ccff5e14f6c0cafef` | — |

Address bases: every ARM32 object below has `.text`/`.rodata` VMA equal to its
file offset (`objdump -h`: e.g. A1 `.text` VMA `0x18b3c`, `.rodata` VMA
`0xbc5c8`), so **VMA = file offset** for A1, A5, A6. A8 is linked at a
non-zero base; its addresses are named only where a string offset is quoted.

**REA / craft-anything evidence ids:** target binding
`t_16dafe78e8aa` (A1, `sha256 16dafe78…`); `core_overview_show`
`ev_37157cb8…` (1424 functions, 3580 strings, 360 unresolved indirect jumps);
`native_strings_find` `ev_a4deb895…` (the two `WIFI.MgrService` strings and
their addresses); `native_functions_search("Wifi")` `ev_8fe535bd…` (132
functions, 1 import); `native_function_callers_list` for
`_ZN5IWifi9sgnStatusE…` `ev_0e958f5e…`. These are *inventory* facts only —
the pseudo-C of the builtin lifter is **not** used as evidence here.

---

## 2. Where the app's data actually comes from

### 2.1 The app is its own connectivity provider (proven)

`InternetApplication` (A1) has no dependency on the data service:

| probe (`strings -a | grep -c`, re-verified) | A1 `InternetApplication` | A2 `libInternetHMILib` | A8 `libAfwWifiFrameworkService` |
|---|---|---|---|
| `InternetDataService` occurrences | 0 | **4** (exports it: §3.4) | 0 |
| `IInternetDBusClient` occurrences (the *client* interface) | 0 | **0** | 0 |
| `IInternetDBusServer` occurrences (the *server* interface) | 0 | **17** (symbols + XML, §3.4) | 0 |
| `com.contiautomotive.WIFI.MgrService` occurrences | 2 | 0 | 1 |
| `getAvailability` occurrences | 23 | 0 | 0 |

**Reading the table:** the app (A1) is the `WIFI.MgrService` ***client*** and
carries no data-service string at all; `libInternetHMILib` (A2) is the
data-service ***server side*** and never the `IInternetDBusClient`. Neither
direction is the panel's input — that is §2.2/§4.

(craft-anything `native_strings_find` on A1 `ev_a4deb895…`:
`com.contiautomotive.WIFI.MgrService` at file `0xbfbfc` and
`serviceName is other then com.contiautomotive.WIFI.MgrService` at `0xca3b8`;
armdis on `0xbfbfc` shows the literal bytes of the name.)

Instead the app hosts its own WiFi business layer and **publishes it**:

| role | value | static evidence (A1) |
|---|---|---|
| own bus name | `com.wifiapp.service.dbus` | embedded adaptor XML block at `0xc0bb0` |
| object path | `/WifiAppServiceObj` | literal next to the XML |
| interface | `com.wifiapp.service.dbus` | XML `<interface name="com.wifiapp.service.dbus">` |
| method | `getAvailability() → y availState` | XML (A1 `0xc0bde`) |
| signal | `sgnWifiAvailableState(y availState)` | XML (A1 `0xc0c48`) |
| adaptor class | `CWifiAppServiceAdaptor` | symbol `sgnWifiAvailableState` |
| internal wiring | `CWifiAppLogicMain` ← `WifiAppLogicMainWrapper::getWifiAppLogicIF()` → `const SWifiAppLogicIF&` | symbols `_ZN20CWifiAppLogicMain…`, `_ZN22WifiAppLogicMainWrapper19getWifiAppLogicIFEv` |
| QSF plugins the app itself loads | `WifiAppService` (`com.ovip.afw.WifiApp.IWifiAppService`) and `WifiFrameworkService` (`com.ovip.afw.WifiFramework.IWifiManagerService`) | literals + QSF DB rows §2.3 |

The HMI side is fed from that same in-process object, not from a bus:
`libInternetHMILib` (A2) constructs `HMIAdaptor(const SWifiAppLogicIF&,
HmiAfwkBase*, CInternetCmdManager*, QObject*)` and calls
`HMIAdaptor::connectToWifiAppLogicSignals()`; A2 imports
`QDBusAbstractInterface` **0** times.

### 2.2 The panel is gated by `InternetApi.features.*`, all telecoding

`INTERNET_0006SkinLogic.qml` (A20) — the app's primary screen
(`PrimaryScreen`, `context: "INTERNET_0006"`):

| QML expression | QML line | what it hides/shows |
|---|---|---|
| `connectedCenterVisibility = features.mirrorLink.available \|\| features.internetBrowser.available \|\| features.carPlay.available \|\| features.androidAuto.available \|\| features.baidu.available` | 44–46 | tab 1 content + its tab button |
| `myAppsTabVisibility = features.tripComputer \|\| hybrid \|\| fragrance \|\| multiDrive \|\| idvr \|\| ioniser \|\| precondition \|\| ecoCoaching .available` | 35–42 | tab 2 |
| `TabView.buttonAreaVisible = features.wifiAccessPoint.available \|\| features.wifiClient.available` | 58 | secondary-panel opener |
| each button `visible: features.<x>.available` | 137,162,172,182,193,236,…,350 | the button itself |

`INTERNET_0005SkinLogic.qml` (A21, `SecondaryScreen`) gates on
`features.wifiClient.available`, `features.wifiAccessPoint.available`,
`features.wifiHardware.available`, plus `InternetApi.wifiState` /
`InternetApi.wifiConnectionState`.

Feature tokens exist in `libinternetapi.so.1.0.0` (A3):
`FeatureType_WifiHardware, FeatureType_WifiClient, FeatureType_WifiAccessPoint,
FeatureType_CarPlay, FeatureType_MirrorLink, FeatureType_InternetBrowser,
FeatureType_AndroidAuto, FeatureType_Baidu, FeatureType_TripComputer,
FeatureType_Hybrid, FeatureType_Fragrance, FeatureType_Ioniser,
FeatureType_IDVR, FeatureType_Precondition, FeatureType_EcoCoaching,
FeatureType_MultiDrive, FeatureType_None` and they are set through
`InternetApiFeature::setAvailable(bool)`.

**The 9 factory flags that light up MirrorLink / Web Browser / WiFi screens**
are already declared by `tools/pcl_fixture_spec.py` and produced the
`NAC_PCL_SEED_DONE … ok=9 fail=0` line in
`evidence/app-internet2-2026-12-06/VERDICT.md`. They are read by **A1**
(`InternetApplication`), not by A2/A3 — so the seeding must happen in the
**app's** PCL context (`NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app`,
which that run already used).

### 2.3 QSF rows that decide who can own what (A11, read-only SQLite)

```
Service ('{99cf6fca-…}','InternetDataService','/usr/lib/ovip/AppFwk/Domains/libInternetDataServicePlugin.so')
  Interface ('{aefb3f1e-85e2-41f8-a27c-fabf2c39eadd}',
             'com.continental.services.internet.InternetDataService.IInternetDBusClient', 1, 1)
    Props: c_bustype=dbus_system  c_busname=com.ovip.hmi.internet.InternetDataService  c_servicetype=system
Service ('{67f37ca2-…}','WifiFrameworkService','/usr/lib/ovip/AppFwk/Domains/libAfwWifiFrameworkService.so')
  Interface ('{edc8568e-…}','com.ovip.afw.WifiFramework.IWifiManagerService', 1, 0)
Service ('{5aef1db0-…}','WifiAppService','/usr/lib/ovip/AppFwk/Domains/libAfwWifiAppService.so')
  Interface ('{11bde488-…}','com.ovip.afw.WifiApp.IWifiAppService', 1, 0)
Defaults: 'com.continental.services.internet.InternetDataService.IInternetDBusClient' → {aefb3f1e-…}
          'com.ovip.afw.WifiFramework.IWifiManagerService' → {edc8568e-…}
          'com.ovip.afw.WifiApp.IWifiAppService'            → {11bde488-…}
```

`libAfwWifiAppService.so` is the AFW app-side **client** of the app's own
`com.wifiapp.service.dbus` (it owns the `com.wifiapp.service.dbus` /
`/WifiAppServiceObj` / `com.ovip.afw.WifiApp.IWifiAppService` triple in its own
binary), i.e. the shipped "second app" path into the same provider. So the app
never needs a foreign owner for its content.

---

## 3. `com.ovip.hmi.internet.InternetDataService` — exact contract, and why it is not the panel's provider

### 3.1 Bus triple and members (A5, introspection XML at file `0xa791`)

| role | value |
|---|---|
| bus name (owned) | `com.ovip.hmi.internet.InternetDataService` (`0xa228`) |
| object path | `/com/ovip/hmi/internet/InternetDataService` (`0xa1a8`) |
| interface | `com.ovip.hmi.internet.InternetDataService.IInternetDBusServer` (`0xa41c`) |
| signal | `sgnWiFiAvailabilityChanged(out b value)` |
| signal | `sgnWiFiStateChanged(out i value)` |
| signal | `sgnWiFiSignalStrengthChanged(out i value)` |
| method | `sltRequestUpdateInformations()` `org.freedesktop.DBus.Method.NoReply` |

Owner-side code (A5): `InternetDataServiceAdaptorPlugin::createAdaptor(QObject*)`
(`0x42c8`) calls `QDBusConnection::systemBus()` (`__cplusplus` shim
`_ZN15QDBusConnection9systemBusEv@plt`), `registerObject("/com/ovip/hmi/internet/InternetDataService", …)`
at `0x4c0c`, `registerService("com.ovip.hmi.internet.InternetDataService")` at
`0x52fc`. Success markers in the string pool: `Object was registered over
systemBus` (`0xa1d4`), `Service was registered over systemBus` (`0xa254`),
`DBus service config OK, create adaptor` (`0xa2a8`); failure:
`DBus service config NOT OK, adaptor not created` (`0xa2d0`),
`m_pAdaptor is NULL; failed to allocate` (`0xa300`).

### 3.2 Adaptor signal bodies emit (proven)

`InternetDataServiceAdaptor::sgnWiFiStateChanged(int)` at A5 `0x8eec`:
`mov r2, #2` (`0x8f00`) is the `QMetaObject::activate` signal index, and the body
tail-calls `QMetaObject::activate` at `0x8f34` — the same shape as
`sgnWiFiAvailabilityChanged(bool)` `0x8e04` (`mov r2, #0`) and
`sgnWiFiSignalStrengthChanged(int)` `0x8e78` (`mov r2, #1`). The adaptor
constructor (`0x417c`) then calls `QDBusAbstractAdaptor::setAutoRelaySignals(true)`
at **`0x41bc`** (`mov r1, #1`).

### 3.3 `qt_static_metacall` dispatch (A5 `0x8f60`)

| case (`r2`) | target | meaning |
|---|---|---|
| 0 | `sgnWiFiAvailabilityChanged` | emit |
| 1 | `sgnWiFiSignalStrengthChanged` | emit |
| 2 | `sgnWiFiStateChanged` | emit |
| 3 | `sltRequestUpdateInformations` | forwarded to the server object (below) |

and for **`r1 == 10`** (a D-Bus *method call* arriving over the bus) the code
takes `[r3+0]`, `[r3+4]`, compares them against two type tokens and the int
metatype and — for the int case with value `0` — rewrites it to `2`, then falls
through the same emit path (`0x8fac`–`0x90c4`). **Read:** the three signals are
reachable over D-Bus **only** as callbacks of a remote method call or as an
auto-relayed server signal; the adaptor itself offers no `sltWiFi*` D-Bus
method (the `IInternetDBusServer` introspection block also lists none).

### 3.4 Who actually owns it: the Internet app, via the shipped adaptor (proven)

**Correction of an earlier draft of this note.** My first pass concluded
"nothing in the shipped tree implements the server". That was wrong — I had
counted occurrences of the *interface* name and missed the concrete server
class in A2. The real chain is below; it is proven, and it changes the
recommendation.

| step | site | what it does |
|---|---|---|
| 1 | A2 `InternetHMIMain::initialize()` `0x37b11fc0` (image base `0x37ac0000`) | `InternetDBusServer::setHMIAdaptor(HMIAdaptor*)` at `0x37b12668`, `connectSignals()` at `0x37b12670`, **`registerService(QObject*)` at `0x37b12678`** |
| 2 | A2 `InternetDBusServer::registerService(QObject*)` `0x37afe2e0` | `ServiceManager` ctor `0x37afe310`; `QString::fromAscii("InternetDataServiceAdaptorPlugin", 32)` `0x37afe31c` (literal `0x37b85bc8`); **`ServiceManager::loadAdaptor(QObject*, QString)` `0x37afe338`** — resolves the QSF adaptor and hands it the app's own server object |
| 3 | A5 `InternetDataServiceAdaptorPlugin::createAdaptor(QObject*)` `0x42c8` | `registerObject("/com/ovip/hmi/internet/InternetDataService")` `0x4c0c`, `registerService("com.ovip.hmi.internet.InternetDataService")` `0x52fc`, on the **system bus** |
| 4 | teardown | `InternetHMIMain::onStopApplication()` `0x37b198a4` → `InternetDBusServer::unregisterService()` `0x37b19f60` |

The concrete server class exists and is complete in A2: `InternetDBusServer`
with `setHMIAdaptor`, `connectSignals`, `registerService(QObject*)`,
`unregisterService`, and the handler slots `sltRequestUpdateInformations`,
`sltWiFiAvailabilityChanged(bool)`, `sltWiFiStateChanged(int)`,
`sltWiFiSignalStrengthChanged(int)` — `_ZTI18InternetDBusServer`,
`_ZTV18InternetDBusServer` and the `QSlotObject<InternetDBusServer, …>` entries
are all present. Its private strings are the block
`com.ovip.hmi.internet.InternetDataService`,
`/com/ovip/hmi/internet/InternetDataService`, `state= `, `signalStrength= `,
`available= `, `Data retrieved with value `.

**Therefore, corrected verdict:**

* **The Internet app itself owns
  `com.ovip.hmi.internet.InternetDataService`** (through the shipped adaptor)
  as soon as `InternetHMIMain::initialize()` runs — i.e. once AFW registration
  completes and the HMI core is created.
* The **producer of the values is the app's own WiFi layer**
  (`HMIAdaptor` ← `CWifiAppLogic`). `InternetDBusServer` *exports* state the app
  already computed; it does not import it.
* The only **foreign** consumer is the status-line group plugin (A7), which is
  why the interface is on the bus at all.

**Consequence for mocking:**

1. A mock owning `com.ovip.hmi.internet.InternetDataService` would **collide**
   with the app's own registration (the app would log the A5 failure strings
   `Failed to register Object over systemBus` `0xa1fc` /
   `Failed to register Service over systemBus` `0xa27c`) **and cannot** fill the
   primary panel: §2.1/§2.2 show the panel reads `InternetApi.features.*` and
   the app's in-process `SWifiAppLogicIF`, never this bus interface.
2. The real lever is **upstream of the export** — whatever makes the app's WiFi
   layer report connected/available, i.e.
   `com.contiautomotive.WIFI.MgrService` (§4), plus the PCL telecoding behind
   `features.*.available`.
3. `NAC_TILE_APP_TIMEOUT tile=apps bus=com.ovip.hmi.internet.InternetDataService`
   (in `evidence/app-internet2-2026-12-06/VERDICT.md`) is **not** "the app
   failed to publish its data service". On this chain the app never reaches
   `InternetHMIMain::initialize()` until AFW registration completes, so waiting
   on that name is a valid *proxy* for "HMI core created" — but it must be read
   that way (§5 U6).

Negative facts that still hold:

* `_ZTV19IInternetDBusServer` points at `__cxa_pure_virtual`: the *interface*
  has no implementation of its own; the implementation is the concrete
  `InternetDBusServer` in A2.
* `grep -rl` for `sgnWiFiStateChanged` or `sltWiFiStateChanged` over the rootfs
  returns exactly A2, A5, A6, A7 — server (A2), adaptor (A5), QSF client plugin
  (A6), status-line group (A7). **No other shipped process touches this
  interface.**
* A6 `libInternetDataServicePlugin.so` (`InternetDataService::connectSignals()`,
  `Created interface:` / `Could not create interface:` /
  `Failed to allocate mInternetDataServiceProxy`) is a **client** that proxies
  A5's bus triple back into the shipped QSF graph (`IInternetDBusClient`); its
  `InternetDataService::sltWiFi*` are the receiving side. It is not a producer.

### 3.5 Activation / policy facts (why "owner = ok" is not the blocker)

* A16 `com.ovip.hmi.internet.InternetDataService.service` →
  `SystemdService=ovip-sys-conn-internet-app.service`, `Exec=/bin/false`.
* A15 `com.wifiapp.service.dbus.service` → **the same unit**
  (`ovip-sys-conn-internet-app.service`). So a **method call** to either name
  activates `InternetApplication`; a mock that only owns the name blocks
  activation for that name.
* A17/A18 are in `etc/dbus-1/system.d.closed/` (not loaded); the **active**
  policy A19 `punch.conf` is `<policy context="default"><allow own="*"/>` — so
  bus-side ownership is **not** the gate in this image.

---

## 4. The mock connectivity contract that matters

### 4.1 Which name

**`com.contiautomotive.WIFI.MgrService`** — the name `InternetApplication`
checks before it builds its WiFi objects (`CWifi`/`CWifiClient`/
`CWifiAccessPoint`/`CWifiSEMClient` all log `sltServiceAdded/Removed` with
`serviceName is other then com.contiautomotive.WIFI.MgrService`;
`CWifiManagerModel::initialize()` logs `HardwareCapValue is`). It is the
**WiFi manager**, i.e. the *data* behind the app's own provider — not a UI
surface.

There are two distinct mock options and only one of them is plausible in this
image:

| option | what it is | verdict |
|---|---|---|
| **B — mock `WIFI.MgrService`** | stand in for `usr/sbin/wifimgr` (A10, needs CSR/unifi1 hardware) so the app's own `CWifiManagerService` proxy is loaded in-process by the app and *its* answer feeds `InternetApi` | **the contract to implement** (§4.2) |
| A — mock `com.wifiapp.service.dbus` | would replace `CWifiAppLogicMain` (`HMIAdaptor`/`CWifi`), which the app itself hosts | **not viable**: the app probes/loads that QSF plugin in-process (`WifiAppService` row + `QServiceManager::loadInterface` import), so a second owner means duplicate providers, and the probe is the app's own object, not a bus lookup |

Shipped production implementation of option B: `usr/sbin/wifimgr` (A10), driven
by `wifi.service`; QSF/proxy wrapper `libAfwWifiFrameworkService.so` (A8), which
is what the app loads through QSF (`WifiFrameworkService` row).

### 4.2 `WIFI.MgrService` member set a mock must answer (proven names)

From A8 (`libAfwWifiFrameworkService.so`), the client half of the same service,
which is the authoritative list of members the app's stack calls:

| role | value | evidence |
|---|---|---|
| bus name | `com.contiautomotive.WIFI.MgrService` | A8 string; **A10 `0x15b8c`** (the production owner `RequestName`s it) |
| object path | `/com/contiautomotive/WIFI/WIFIObject` | A8 string; **A10 `0x15b28`** |
| interface | `com.contiautomotive.WIFIManager` | A8 string; **A10**, one string per method at `0x1500c`…`0x158ad` |
| implementation kind | **dbus-glib** (`dbus_g_connection_register_g_object`, `dbus_glib_marshal_wifi_object_*`) | A10 imports + marshaller names |

**Authoritative method table (A10 `wifimgr`).** `wifimgr` is the shipped
dbus-glib owner and stores its registration table verbatim in `.rodata` as
`<iface> <member> [arg names…] [request signature]`. Reading
`0x1500c`–`0x158ad` in file order gives:

| member | arg name(s) in A10 | request signature (A10) |
|---|---|---|
| `Enable` | — | no args |
| `Disable` | — | no args |
| `GetStatus` | `status` | — (out only) |
| `GetApStatus` | `status` | — (out only) |
| `DiagnosticsRead` | `config_data` | **`(sssuuu)`** |
| `ApEnable` | — | no args |
| `ScanEnable` | — | no args |
| `ScanDisable` | — | no args |
| `ApDisable` | — | no args |
| `ApWriteConfig` | `wifi_ap_config_data` | **`(uusuus)`** |
| `ApReadConfig` | `wifi_ap_config_data` | **`(uusuus)`** |
| `ApListSta` | `sta_list` | **`a(sss)`** |
| `ApWpsStart` | `clientwpspin`, `method`, `apwpspin` | — |
| `GetVersion` | `versioninfo` | **`(sssuu)`** |
| `ApSetTetherMode` | `mode` | — |
| `ApGetTetherMode` | `mode` | — |
| P2P family: `P2pEnable`, `P2pDisable`, `P2pConnectCancel`, `P2pConnect`, `P2pFind`, `P2pEnablePersistentGroup`, `P2pGroupRemove`, `P2pGroupAdd`, `P2pGetPeers` `(ssu)`, `P2pListen`, `P2pProvDisc`, `P2pStopFind`, `P2pAuthorize`, `GetP2pStatus`, `P2pInvite`, `P2pSetWfdIe`, `P2pUnsetWfdIe` | `p2pdeviceaddr`, `intent`, `wpsmethod`, … | — |

**Signals the mock must publish** (same A10 table, `0x15800`–`0x158ad`):
`Status`, `ApStatus`, `ApStaListChanged`, `ApWpsStatus`,
`ApTetheringStateChanged`. A10 emits them from `wifi_mgr_emit_dbus_signals`
with the event names `scan_result`, `device_list`, `quit_client`,
`association_status`, `ap_status`, `ap_wps_status`, `ap_sta_list_changed`,
`ap_tethering_state_changed` (`0x16dbc`–`0x16e30`). The app-side consumer (A8)
receives them as `sltStatus(quint32)`, `sltApStatus(quint32)`,
`sltApTetheringStateChanged(quint32)`, `sltAPStationListChanged(SWifiMgrStaListUpdate)`
and re-emits `sgnStatus`/`sgnApStatus`/`sgnApTetheringStateChanged`.

**Name correction (important for implementers):** the wire members are
`ApWriteConfig` / `ApReadConfig`, **not** `ApWriteConfigure` /
`ApReadConfigure`. A8 references the `Config` spelling twice each and never
`…Configure`; the `…Configure` spelling is only A8's *internal Qt slot* name
(`apWriteConfigure`, `apReadConfigure`), which is where the older repo wording
came from. A mock must use the wire spelling.

Client-side handlers in A8 (one per async reply):
`sltGetStatusReplyReceived`, `sltGetApStatusReplyReceived`,
`sltApGetTetherModeReplyReceived`, `sltApReadConfigureReplyReceived`,
`sltApListStaReplyReceived`, `sltgetVersionReplyReceived` — all take
`QDBusPendingCallWatcher*`, i.e. **every one of these calls is asynchronous**.
A mock that never replies leaves the app's model at its initial value
(`Can't get wifi status since dbus reply for GetStatus() is invalid…`,
`Could not get AP status since dbus reply for GetApStatus() is invalid…`).

Modelled state the app then derives (A1 symbols):
`CWifi::getWifiState(CWifiDataTypes::EWifiState&)`,
`CWifi::getWifiHWPresence`, `getWifiClientPresence`, `getWifiAPPresence`,
`getTetheringAvailability`, `getAndroidAutoAppAvailability`,
`getBaiduCarlifeAvailability`, `getVehcileAppState`,
`CWifi::setInternetBrowserTrigger`, plus `CWifiManagerModel::getAvailability()`
and `CWifiManagerModel::sltWifiAvailableState(CWifiTypes::EWifiAvailState)`.

**Honest limits on §4.2.** The **argument/return signatures of the `MgrService`
methods are not pinned** in this session: A8 holds the names but the
signature strings are built by its own proxy layer, and A10 (`wifimgr`) was not
decompiled (no working decompiler on this host, §0). Two independent
signatures would be needed to call any of them, so the next discriminator is
`objdump` on A10 around the `QDBusAbstractAdaptor`/introspection block — that
is where the real XML lives (`wifimgr` is the production owner).

**QML-visible enums for the mock's modelled state** (A3):
`WifiState_{Default, Inactive, AccessPoint, Client, OngoingClient,
OngoingAccessPoint, RecoveryInProgress, RecoverySuccessful}`;
`WifiConnectionState_{Deactivated, Activating, Activated, Deactivating,
RecoveryStarted}`; `WifiMode_{None, Client, AccessPoint, LastUser}`;
`WifiSignalLevel_{Invalid, NoSignal, Poor, Fair, Good, Excellent}`.
**Their integer values are open** (§5 U2) — do not guess; read them where the
emitter writes them.

### 4.3 Signal payload rules that follow from the code above

1. **Type order is fixed**: availability `b` (bool), state `i` (int), strength
   `i` (int) — for `IInternetDBusServer` (A5 XML); `uint` for the
   `MgrService` `Status`/`ApStatus`/`ApTetheringStateChanged` (A8 slots take
   `quint32`).
2. **Availability is a separate signal from state.** The app keeps
   `CWifi::sgnWifiAvailableState(EWifiAvailState)` distinct from `sgnStatus`
   (`CWifi::sltStatus` vs `CWifi::handleSgnStatusCount`). A mock that only
   sends status leaves availability at its initial value.
3. **State cycles must be pushed, not polled.** A1 has
   `CWifi::applyWifiRestoreStrategy()`, `applyWifiAPEnablingStrategy`,
   `applyWifiAPDisablingStrategy`, and `CRestoreWifiStateStrategy::enable/disable`
   — the app drives the mock through `Enable/Disable/ApEnable/ApDisable` and
   expects the corresponding `Status(uint)`/`ApStatus(uint)` signal back.
   `Operation queue is empty. restoring wifi state` is the steady-state log.
4. **No fake "connected" flag exists.** `InternetApi.wifiConnectionState` is
   derived from the state machine above; a mock that jumps straight to
   `WifiConnectionState_Activated` without a matching `WifiState` still shows
   the deactivated text branch (`INTERNET_0005` line 132–135 keys the label off
   `wifiConnectionState` only, but the *icon* keys off `wifiState`, line 138).

---

## 5. Open unknowns (each with the one next observation)

| # | Unknown | Why it matters | Next discriminator |
|---|---|---|---|
| **U1** | Whether the app's `features.{wifi*, mirrorLink, internetBrowser, …}.available` are written **only** from the PCL reads in A1, or also from `CWifi::getWifiHWPresence/getWifiClientPresence/getWifiAPPresence` at runtime (the two paths can disagree). | Decides whether the 9 factory values alone light the panel, or a `MgrService` mock must also report hardware presence. | Offline: `objdump -d` A1 around the call sites of `CWifi::getWifiHWPresence` / `getWifiClientPresence` / `getWifiAPPresence` and follow the store into `InternetApiFeature::setAvailable(bool)` (A3). Runtime: one gated run with `NAC_PCL_SEED_DONE ok=9` **and** no `WIFI.MgrService` owner — if the buttons stay hidden, presence is the missing input. |
| **U2** | Integer values of `EWifiState`, `EUserSetWifiMode`, `WifiConnectionState`, `WifiSignalLevel`, `EWifiAvailState`. | A mock must emit the numbers the app compares against. | Offline: the `mov r, #imm` immediately before each `sgnWifiAvailableState`/`sgnStatus` emit in A1, or the `CWifiDataTypes` enum initialiser in `libinternetapi`/A1 `.rodata`. |
| **U3** | ~~`MgrService` method signatures~~ **CLOSED** — see §4.2 (A10 registration table, `(sssuuu)`/`(uusuus)`/`a(sss)`/`(ssu)`). Still open: the **return**/`out` signature of the no-arg calls (`GetStatus`/`GetApStatus`/`ApGetTetherMode`/`ApSetTetherMode`/`Enable`/`Disable`/`ApEnable`/`ApDisable`/`ScanEnable`/`ScanDisable`/`ApWpsStart`) and the **signal** arg types. | A mock must reply with the exact `out` types or the app logs "invalid reply". | `objdump -d` A10 the dbus-glib registration block (around `wifi_mgr_init_mac_list`/`dbus_reg_signals`, `0x16a54`/`0x15fd4`) and read the `GType`/`DBusGMethodInfo` array (`n_param_values == 2/3/4/5` strings at `0x15a6c`–`0x15aa8` are its marshaller assertions — 2/4 values = no-arg-with-out, 3/5 = one-in-one-out). Cross-check against A8's `sltGetStatusReplyReceived` value extraction. |
| **U4** | Whether `CWifiClient`/`CWifiAccessPoint` reach connman (`net.connman`) for the **hotspot list**, independent of `MgrService`. | The secondary panel (`INTERNET_0005`) shows only buttons, but the client screen (`Z4_0`) lists networks. | A1 symbols `ConnmanManager/ConnmanService/ConnmanTechnology` (present) — read which screen they feed. |
| **U5** | Whether the real app ever owns `com.wifiapp.service.dbus` in the emulator lane (no run observed that far). | If not, why — the adaptor lives in the app, so a missing owner means the app's adaptor never ran. | Runtime: after AFW registration completes, `busctl list | grep wifiapp` on the guest system bus. |
| **U6** | Whether the app actually reaches `InternetHMIMain::initialize()` in the emulator lane (AFW registration → HMI core). | It gates *everything*: the app's own `InternetDataService` ownership (§3.4), its `com.wifiapp.service.dbus` export, and therefore the stock launcher's `owner_or_fail apps com.ovip.hmi.internet.InternetDataService` gate (`emulator-rt/guest/nac-tile-apps.sh`, `tile_app_bus`). If it never runs, no connectivity mock can help. | Runtime (one gated run): grep the guest console for A2's `InternetDBusServer` path — a successful A5 line (`Service was registered over systemBus`, `0xa254`) means the HMI core ran and the export is live; its absence plus the known AFW `Cannot relay … CallerReference` line means registration never completed. |

---

## 6. What a correct G6/D7 mock package looks like (no UI drawing)

1. **Mock** `com.contiautomotive.WIFI.MgrService` on the guest system bus
   (object `/com/contiautomotive/WIFI/WIFIObject`, interface
   `com.contiautomotive.WIFIManager`), implementing §4.2 members and
   publishing `Status`/`ApStatus`/`ApTetheringStateChanged` — data and services
   only. Extend `emulator-rt/guest-src/nac_wifi_mock.c`, which today answers
   **every** call with an empty `method_return` (its header already says "the
   app treats the data as unavailable"); empty returns cannot satisfy typed
   replies and that is exactly what must change.
2. **Keep the PCL factory fixture** for the app unit
   (`NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app`), 9/9 values.
3. **Do not** add an owner for `com.ovip.hmi.internet.InternetDataService`: the
   app already owns it (§3.4), so a second owner both collides with the app and
   cannot fill the panel. If the status-line WiFi widget needs a value before the
   Internet app has ever started, that is a *separate* G3-side task
   (`libInternetHMIGroupPlugin`), and it must not pre-own the name while the app
   is running.
4. **Acceptance** stays pixel-based and honest: the shipped app frame
   (centre region above the 2,560-px empty-surface baseline recorded in
   `evidence/app-internet2-2026-12-06/VERDICT.md`) plus a DBus-watch line
   proving the mock's `Status` was consumed by `InternetApplication`.

---

## 7. Claim ledger

| claim | evidence | status |
|---|---|---|
| `InternetDataService` bus triple/4 members as in §3.1 | A5 introspection XML `0xa791`; `tests/test_data_interfaces.py` already pins it | **proven** |
| The adaptor registers path `0x4c0c` + service `0x52fc`; signals at indices 0/1/2 | A5 `0x42c8`, `0x4c0c`, `0x52fc`, `0x8e04/0x8e78/0x8eec` | **proven** |
| **The app owns `InternetDataService`**: `InternetHMIMain::initialize` → `InternetDBusServer::registerService` → QSF `loadAdaptor("InternetDataServiceAdaptorPlugin")` → A5 `registerObject`/`registerService` | A2 `0x37b12678`, `0x37afe2e0`, `0x37afe338`, literal `0x37b85bc8`; A5 `0x42c8`, `0x4c0c`, `0x52fc` | **proven** |
| Only four shipped files touch the interface: A2 (server), A5 (adaptor), A6 (QSF client), A7 (status-line group) | rootfs-wide `grep -rl` for `sgnWiFiStateChanged`/`sltWiFiStateChanged` | **proven** |
| **A1 (`InternetApplication`) itself** never references `InternetDataService`/`IInternetDBusServer` — the server lives in A2, reached through the QSF adaptor | `strings -a \| grep -c` = 0/0 (§2.1) | **proven** |
| `libInternetHMILib` implements the **server** interface and never the client one | 0 `IInternetDBusClient`, 17 `IInternetDBusServer`, 0 `QDBusAbstractInterface` imports | **proven** |
| The app exports `com.wifiapp.service.dbus` `/WifiAppServiceObj` + `getAvailability`/`sgnWifiAvailableState` | A1 XML `0xc0bb0` | **proven** |
| The app hosts `CWifiAppLogic`/`CWifiAppLogicMain` in-process | A1 symbols + `WifiAppLogicMainWrapper::getWifiAppLogicIF()` | **proven** |
| The primary panel is 100 % gated by `InternetApi.features.*.available` | A20 lines 35–58 | **proven** |
| `MgrService` name/path/interface + member name list | A8 strings; A10 registration table `0x1500c`–`0x158ad` | **proven (names)** |
| `MgrService` request signatures `(sssuuu)`, `(uusuus)`, `a(sss)`, `(ssu)` | A10 `.rodata` registration table | **proven** |
| `MgrService` no-arg calls + `out`/signal signatures | `n_param_values == 2/3/4/5` marshaller assertions at `0x15a6c`–`0x15aa8` (not yet decoded) | **open (§5 U3 rest)** |
| QML feature/enum token names | A3 strings | **proven (names)**; values open (§5 U2) |
| Which mechanism writes `features.*` at runtime | — | **open (§5 U1)** |
| That a `MgrService` mock makes the panel render | — | **not claimed** (needs a runtime run; this package is offline) |
| Any frame/pixel claim | — | **none** — no QEMU was run, no screen was produced |
