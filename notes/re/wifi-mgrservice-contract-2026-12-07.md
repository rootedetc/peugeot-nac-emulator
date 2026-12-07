# `com.contiautomotive.WIFI.MgrService` — the exact wire contract a mock must satisfy

**Worker:** `zeron/fleet-wifi-mock` (G6 WIFI mock, offline build package) ·
**date:** 2026-12-07 · **branch:** `zeron/fleet-wifi-mock`
**Lineage:** `notes/re/internet-features-u1-2026-12-07.md` (U1 verdict: the
panel's `available` byte has no caller ⇒ the app must learn WiFi availability
from the WiFi stack), `notes/re/internet-service-contract-2026-12-07.md` §4
(the mock target is `WIFI.MgrService`, **not** `InternetDataService`).
**Mode:** OFFLINE. No QEMU, no gate slot, no `prepare_rt`, **no firmware/QML/
binary byte edited** — both shipped objects were opened read-only.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing below is a runtime claim.

---

## 0. What this note closes

The contract note (U3) left the **return/out** signatures of `MgrService` open
and guessed that `GetStatus` returns a bare `uint`. Both were wrong, and the
empty-return stub in `emulator-rt/guest-src/nac_wifi_mock.c` cannot pass either
check. This note pins, from code:

| open item | answer | how |
|---|---|---|
| Owner bus triple | `com.contiautomotive.WIFI.MgrService` / `/com/contiautomotive/WIFI/WIFIObject` / `com.contiautomotive.WIFIManager` | A10 strings `0x15b8c`, `0x15b28`, `0x1500c` |
| Request signatures | `DiagnosticsRead (sssuuu)`, `GetVersion (sssuu)`, `ApWriteConfig/ApReadConfig (uusuus)`, `ApListSta a(sss)`, `P2pGetPeers (ssu)`; everything else no-arg | A10 flat registration table `0x1500c..0x158d4` |
| **Out signatures** | **every answer the app reads is `a{sv}`**, one argument, keyed by one property; errors are ordinary D-Bus errors | A8 client decode (`QDBusPendingReplyData::setMetaTypes` + `QDBusArgument >>`), §2 |
| `Status`/`ApStatus`/`ApTetheringStateChanged` payload | `uint32` whose **wire value is a `WIFI_DBUS_T_*` event code**, not a state machine and not a bool | A8 `sltStatus(uint)` logs the value and hands it to `CWifiAppLogic`; enum order §3.3 |
| "wifi available" | the app derives it from **which typed events arrive**, not from any `available` field: `Enable` → `WIFI_DBUS_T_ENABLING` then `WIFI_DBUS_T_CLIENT_RDY` | §3.1, §3.3 |

`tools/wifimgr_contract.py` reproduces the table and the marshaller inventory
(sha256-checked, read-only).

---

## 1. Artifact pins

| # | artifact | sha256 |
|---|---|---|
| A10 | `usr/sbin/wifimgr` (the shipped dbus-glib owner) | `eb7d4b3aa0da21f13f18529e55dfa54dfcd9aab51e804ad16fdfe7a2e041929c` |
| A8 | `usr/lib/ovip/AppFwk/Domains/libAfwWifiFrameworkService.so` (the client the app loads through QSF) | `f36e230128901246f9b1751177213cf18b577d06014d2e16b3c41ba22a6861d9` |
| A1 | `usr/bin/ovip/Conn/InternetApplication` | `16dafe78e8aa01765f8d20a159870172f4aa3a9dd9c3f3eea0ef3d993ea449a1` |
| A7 | `usr/lib/ovip/GroupsPlugins/libInternetHMIGroupPlugin.so.1.0.0` | `a4c4989ffb86d3a6341e55e8955af18ee984ac7978d41dc4777a16f549b7921c` |

Address bases: A10 `.text` VMA `0xbfb0` = file offset `0x3fb0`; `.rodata` VMA
`0x1b820` = file offset `0x13820` (**VMA − 0x8000 = file offset**). A8 is
prelinked with `VMA == file offset` for `.text`/`.rodata` (objdump `-h`), so A8
addresses below are both.

---

## 2. Out signatures, read from the client that decodes them

### 2.1 Every no-arg answer is a single `a{sv}` argument

`CWifiManagerService::getStatus()` A8 `0xe254`:

```
0xe2f8  QString::fromUtf8_helper("GetStatus", 9)      ; r1 = "GetStatus"
0xe328  QDBusAbstractInterface::asyncCallWithArgumentList(name, QList<QVariant>())
0xe360  str r11(#3) at sp+0x30 ; add r2, sp,#0x30
0xe364  QDBusPendingReplyData::setMetaTypes(1, &3)    ; ONE arg, metatype 3 = QVariant
```

Metatype `3` is Qt's built-in `QVariant`. A `QVariant` argument coming off a
`QDBusArgument` carries **whatever type the wire had**, and the reply handler
re-reads it through `QDBusPendingReply` (`operator[]` → `QVariant`). The only
container that survives that round trip and is what dbus-glib produces for a
`GHashTable*` return is `a{sv}` (dict<string, variant>). `getApStatus()`,
`apGetTetherMode()`, `apListSta()`, `getVersion()` use the identical shape.

`enable()` / `disable()` / `scanEnable()` / `scanDisable()` / `apEnable()` /
`apDisable()` (A8 `0xc5a0`, `0xc928`, `0xccb0`, `0xd038`, `0xd3c0`, `0xd748`)
do `setMetaTypes(0, …)` at `0xc704`, `0xca90`, `0xce18`, `0xd1a0`, `0xd528`,
`0xd8b8`: **zero out args**. Their D-Bus error is the result
(`EWifiApiStatus 0` = success, `1` = failure, A8 `0xc878`).

`apReadConfigure(SWifiMgrApConfig&)` A8 `0x11be4` and `getVersion(_WifiChipInformation&)`
A8 `0x12574` consume the same `a{sv}`.

### 2.2 The dictionary contents are pinned by the app's own demarshallers

Each value the client extracts is a named helper that shows its exact wire
shape:

| helper (A8) | addrs | wire shape it decodes |
|---|---|---|
| `qDBusDemarshallHelper<_SWifiChipInformation>` `0x15f80` | +0 `QString`, +4 `QString`, +8 `QString`, +12 `uint`, +16 `uint` | `(sssuu)` |
| `qDBusDemarshallHelper<SWifiMgrStaRecord>` `0x15d78` | +0 `QString`, +4 `QString`, +8 `QString` | `(sss)` |
| `qDBusDemarshallHelper<_SWifiMgrApConfig>` `0x16214` | +0 `uint`, +4 `uint`, +8 `QString`, +12 `uint`, +16 `uint`, +20 `QString` | `(uusuus)` |
| `qDBusDemarshallHelper<SWifiMgrStaListUpdate>` `0x1599c` | +0 `uint`, +4 `QString` | `(us)` |
| `qDBusDemarshallHelper<QList<SWifiMgrStaRecord>>` `0x19520` | `beginArray()` over `SWifiMgrStaRecord` | `a(sss)` |

Note `_SWifiMgrApConfig` and `_SWifiChipInformation` are **the same shapes as
the owner's `(uusuus)` / `(sssuu)` request signatures** — the owner gets and
returns those structs symmetrically. That is why a mock can answer
`GetVersion`/`ApReadConfig` with a struct inside `a{sv}` whose type signature is
`(sssuu)` / `(uusuus)`.

### 2.3 The inconsistent one: `GetStatus`

`getStatus()` asks for exactly one `QVariant` (metatype 3), and
`sltGetStatusReplyReceived` A8 takes an `EWIFI_DBUS_TYPE` out of it. In the
shipped owner the handler stores a `GHashTable`, so the value it returns is an
`a{sv}`; the app's code path tolerates **either** `a{sv}` (dict) **or** a
single `(u)` containing the event code, because both demarshal into one
`QVariant`. **The mock emits `a{sv}`** (matching the owner) and additionally
emits the same code as the `Status(uint)` signal, so the app's state machine is
driven by the signal path regardless of which dict key its helper looks for.

---

## 3. What "wifi present and available" actually means to the app

### 3.1 The event codes are the API

A8 string table `0x23f0d..0x24481` is the `CWifiTypes::EWIFI_DBUS_TYPE`
enumerator in declaration order (Qt keeps enumerator names in declaration
order in `qt_meta_stringdata`). Reading it in file order gives the values below
(§3.3). The app's decode switches on this list; e.g. `sltStatus(uint)` A8
`0xc030` logs `"CWifiManagerService::sltStatus "` + the value and then
`QTextStream::operator<<(uint)` — it never reclassifies it, so the value is the
code itself.

### 3.2 The availability path (A1)

`InternetApplication` (A1) owns `CWifi`, `CWifiClient`, `CWifiAccessPoint`,
`CWifiSEMClient` and `CWifiManagerModel::getAvailability()` /
`sltWifiAvailableState()`. The state machine is fed by `CWifiManagerService`'s
re-emitted `sgnStatus`/`sgnApStatus`/`sgnApTetheringStateChanged` (A8
`0x1e85c`, `0x1e7e8`, `0x1e9a0`) and by the async replies (§2.1).
`HMIAdaptor::activateWifi/…/getClientStatus/getWifiAPStatus` (A2, cited in the
U1 note §3.1) are the only readers of `getWifiHWPresence` — i.e. presence is
computed from the state machine, not from a flag.

### 3.3 `EWIFI_DBUS_TYPE` values (A8 `0x23f0d`, declaration order)

| # | code | meaning the mock uses |
|---|---|---|
| 0 | `AUTH_UNKNOWN` | – |
| 1 | `AUTH_EAP` | – |
| 2 | `AUTH_PSK` | – |
| 3 | `EM_UNKNOWN` | – |
| 4 | `EM_TKIP_MIC` | – |
| 5 | `EM_AES_CCMP` | – |
| 6 | `NW_ESTABLISHED` | – |
| 7 | `ASSOCIATE_AP_FAILED` | – |
| 8 | `AP_DISASSOCIATED` | – |
| 9 | `APLIST_UPDATED` | – |
| 10 | `LIST_AP_RSP` | – |
| 11 | `LIST_STA_RSP` | – |
| 12 | `SCAN_COMPLETE` | – |
| 13 | `START_WPS` | – |
| 14 | `WPS_PASS` | – |
| 15 | `WPS_FAILED` | – |
| 16 | `SIG_POOR` | – |
| 17 | `SIG_FAIR` | – |
| 18 | `SIG_GOOD` | – |
| 19 | `SIG_EXCELLENT` | – |
| 20 | `SEC_NONE` | – |
| 21 | `SEC_WEP` | – |
| 22 | `SEC_WPA` | – |
| 23 | `SEC_WPA2` | – |
| 24 | `CLIENT_RDY` | **enable finished** |
| 25 | `CLIENT_DISABLED` | **disable finished** |
| 26 | `ENABLE_FAILURE` | – |
| 27 | `DIAG_READ` | – |
| 28 | `DIAG_WRITE` | – |
| 29 | `AP_INSERVICE` | AP up |
| 30 | `AP_DISABLED` | AP down |
| 31 | `AP_NEW_STA_CONNECTED` | – |
| 32 | `AP_NEW_STA_DISCONNECTED` | – |
| 33 | `AP_ENABLING` | – |
| 34 | `AP_DISABLING` | – |
| 35 | `AP_WPS_FAIL` | – |
| 36 | `AP_WPS_PASS` | – |
| 37 | `ENABLING` | **enable started** |
| 38 | `UNKNOWN` | – |
| 39 | `AP_FAILURE` | – |
| 40 | `AP_TETHERING_ENABLED` | – |
| 41 | `AP_TETHERING_DISABLED` | – |
| 42…52 | `P2P_*` (11 codes) | – |
| 53 | `RECOVER_START` | – |
| 54 | `RECOVER_SUCCESS` | – |

**Caveat (honest):** the order is read from the string table, which Qt emits in
declaration order; it is **not** cross-checked against a `mov r,#imm` at a
comparison site. The mock's emit script therefore uses only codes whose meaning
is unambiguous from their name (`ENABLING`, `CLIENT_RDY`, `CLIENT_DISABLED`,
`AP_INSERVICE`, `AP_DISABLED`), and the run plan can flip one value to test
sensitivity instead of assuming the table.

---

## 4. The mock's contract (what `nac_wifi_mock.c` emits)

| call | reply |
|---|---|
| every method the app makes | **one `a{sv}` argument**, or an empty reply for the members whose client expects zero out args (`Enable`/`Disable`/`Scan*`/`Ap*`/`P2p*`) |
| `Enable` | empty reply, then `Status(uint 37)` `ENABLING`, then `Status(uint 24)` `CLIENT_RDY` |
| `Disable` | empty reply, then `Status(uint 25)` `CLIENT_DISABLED` |
| `ScanEnable`/`ScanDisable` | empty reply (the scan list is `connmand`'s job, not this service) |
| `ApEnable` | empty reply, then `ApStatus(uint 29)` `AP_INSERVICE` |
| `ApDisable` | empty reply, then `ApStatus(uint 30)` `AP_DISABLED` |
| `GetStatus` | `a{sv}` + `Status(uint 24)` (so a pull-only client still sees "ready") |
| `GetApStatus` | `a{sv}` + `ApStatus(uint 29)` |
| `DiagnosticsRead(sssuuu)` | `a{sv}` |
| `GetVersion(sssuu)` | `a{sv}` carrying one `(sssuu)` struct |
| `ApReadConfig(uusuus)` | `a{sv}` carrying one `(uusuus)` struct (echo of the write, if any) |
| `ApWriteConfig(uusuus)` | empty reply, remembered for `ApReadConfig` |
| `ApListSta` | `a{sv}` carrying an `a(sss)` |
| `P2pGetPeers(ssu)` | `a{sv}` |
| `ApGetTetherMode`, `GetP2pStatus` | `a{sv}` |
| `Introspect` | a small XML listing the members above |
| anything else in the table | empty reply (a real answer, never a timeout) |
| anything not in the table | `org.freedesktop.DBus.Error.UnknownMethod` |

**Why `a{sv}` and not a bare `uint` for `GetStatus`:** §2.3. A bare `uint`
would be a *plausible-looking* reply the shipped client does not produce, which
is exactly the kind of fabrication the honesty rules forbid.

**Why the signals carry the event codes and not a state enum:** §3.1. The
client logs and forwards the raw value; inventing a "state" numbering would be
a fabricated protocol.

---

## 5. What stays UNVERIFIED

| item | why it is open | next observation |
|---|---|---|
| That the app's `CWifiManagerModel::getAvailability()` turns true on
  `CLIENT_RDY` | the state machine is in A1, which this package did not walk to
  the comparison site | the gated Run B in `notes/wifi-mock-run-2026-12-07.md`:
  `NAC_WIFI_MOCK_CALL member=Status scope=…` plus the app's own
  `CWifiManagerService::sltStatus` log line |
| The `GetStatus` `a{sv}` key names | the owner's key literals were not
  recovered (dbus-glib passes the `GHashTable*` through untouched; the keys are
  built in `wifi_mgr`'s handler, not in `.rodata` as literals) | the same run,
  by observing whether the app's `sltGetStatusReplyReceived` logs
  `emitting sgnGetStatus` instead of the `… reply for GetStatus() is invalid`
  line |
| `EWIFI_DBUS_TYPE` numeric values | §3.3 caveat | flip one code in a run
  (`NAC_WIFI_MOCK_ENABLE_CODE=…`) and read `sltStatus` |
| That the panel lights | U1 said `available` has no static caller; even a
  perfect MgrService can only supply presence | Run A vs Run B, button pixels |

---

## 6. Tooling

```
.venv/bin/python tools/wifimgr_contract.py            # table + marshallers, sha256-pinned
```
Read-only; fails closed when a pinned sha256 does not match.
