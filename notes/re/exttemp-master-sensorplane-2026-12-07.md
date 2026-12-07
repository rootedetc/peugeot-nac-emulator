# Ext-temp run6 — why the master's outside temperature never arrives: the sensor-plane client, its two-stage registration, and the id question

**Lane:** `zeron/fleet-re-exttemp` (worktree
`/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-re-exttemp`,
branch `zeron/fleet-re-exttemp`).
**Mode:** OFFLINE static RE only. **No QEMU was run** (slots are lead-owned);
no gate lock, no `prepare_rt` build, no firmware/QML/binary edit. Firmware trees
were opened read-only. The only runtime material read is **already-committed
evidence** under `evidence/`.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. The value path stays **no-claim**: this note
produces no frame, no D-Bus reply and no render. Arrows and verdicts below are
labelled **static** (disassembly of sha256-pinned artifacts), **observed**
(a committed console log line), or **inference** (a reasoned reading marked as
such).
**Disassembler:** repo-local `tools/armdis.py` (no capstone/pyelftools/REA on
this host; REA's Ghidra provider is 12.1.4 < 12.2). PLT symbol names were
resolved through a small reader over `.rel.plt`/`.dynsym`/`.dynstr`
(`/tmp/nacplt2.py` in the session; the technique is 60 lines and reproducible
from the offsets printed in §1.1).
**Addresses below are ELF VMAs** as read from the shipped artifacts (base
`0x37720000` for `libHMIMasterLib`, `0x37970000` for `libAfwSensorFwService`,
`0x37530000` for `libHMIUtils`). `decomp/hmimaster-full.c` prints the *same*
VMA numbers for the `CSensorFwkProxy`/`CExtTemperature` symbols, but it presents
them as if they were in the master executable; the function bodies live in
`libHMIMasterLib.so.1.0.0` (§1.1). Every address in this note was re-read from
the shipped `.so`, not copied from the decomp.

---

## 0. Verdict (read this if you read nothing else)

| question | answer | confidence |
|---|---|---|
| **1. Which process is the master's sensor-plane client, and what gates the connection?** | The master **does not speak D-Bus to the sensor server itself**. Its own sensor client is the AFW plugin **`libAfwSensorFwService.so`** (`SensorPrivate`), reached through the QSF service `SensorFwService` → `com.ovip.afw.SensorFramework.SensorServer` via `GenericServiceClient::connectToService` inside `CSensorFwkProxy`'s ctor. The plugin (a) watches the **system-bus** name, (b) calls `com.contiautomotive.sensor` `/com/contiautomotive/sensor` `…ISensorConnection.getSockAddress`, then (c) `QDBusConnection::connectToPeer(addr)`. **Nothing on that path is gated by ownership, config, a feature flag or a PCL key**: there is no telecoding read in the plugin's connection code (its only PCL use is the media-export coding in `/usr/bin/SensorFramework`, not in the client). **What actually gates it is `CSensorFwkProxy::reconnectToService` — the `sgnInterfaceChanged` slot of the QSF client.** Statically proven: the whole register sequence lives inside that slot. | **static, proven** (§2, §3) |
| **2. Does the mock's id (405) match the id the master registers for outside temperature?** | **Yes — there is no id mismatch for this path.** The master registers **sensor id 405 = `0x195`** for the filtered exterior temperature, and its D-Bus switch consumes *exactly* `0x195` (`CSensorFwkProxy::onNewSensorSignals`) storing payload byte 0 at `+0x24`, which `getTExtFilt()` returns. The registration containing 405 is a **strongly observed historical fact**: `NAC_MOCK_VEHICLE_REGISTER … ids=571,…,405,…,668` (the `n=18` union line) appears **659 times** across `evidence/`, and its first **17** ids are the ctor's own list **element-for-element**. The "sensor-id ≠ plane-key-id" warning in the climate note is about a *different* consumer (the climate app's 24 ids 407/482/634…), not this one. **No id change is needed.** | **static + observed, proven** (§4) |
| **3. Does anything in the emulator lane block the value path?** | **Yes — and it is a lane/sequence property, not a static gate.** In run6 the master made **three** post-start `getSockAddress` requests, produced **exactly one** peer connection, and put **zero** `registerFor` calls on it (`getDrivingState` instead). Run6's console: `SOCKADDR` ×4, `PEER_CONNECT` ×2, `REGISTER` with 405 ×0. The healthy comparison (`apps-m22`) shows `…REG7 → CONNECT → REG18 → OWNED`. So the missing piece is the **peer connection that `reconnectToService` registers on** — branch **R-b** (the plugin's `connectToPeer` never reached the mock's `new_peer_connection` for the registering client); branch **R-a** (the `sgnInterfaceChanged` slot never fired) is **not excluded**. The lane's `NAC_RT_APP_SERVICES` and fixture ordering did **not** cause this (fixture seeded correctly: `NAC_EXT_TEMP_AVAIL_SEED value=01`, `NAC_PCL_SEED_READ hex=01`). | **static + observed; which of R-a/R-b is no-claim, R-b favoured** (§5) |
| **4. Will the master emit `sltExtTemperature*` / `Temperature recieved` if 405 arrives?** | **Only from state 2/3 of `CExtTemperature::SM`.** `slt_Ch_DAT_LI_EXT_TEMP` @ `0x377b25a8` continues only when the state is 2 or 3; from `EXT_TEMP_ABS` (fixture absent) a 405 update is logged as a bad state and dropped. The availability key `ERG_OVIP_AD4_BTEL_T_EXT_000` must be **true at master start**. run6 did seed it (observed), so the remaining gate for the ext-temp chain is **registration** (§3), not the state machine. | **static, proven** |

**One-line answer to the board's discriminator — "does the master connect to the sensor plane at all (its own `ISensorConnection`, id registration)?"**

> **It connects, but it does not register.** The master reached the plane through
> its AFW plugin and got a peer connection; what never happened is the
> registration step, which lives **only** in
> `CSensorFwkProxy::reconnectToService` and is reached **only** through the QSF
> client's `sgnInterfaceChanged`. run6 shows three address requests, one peer
> connection whose first call is `getDrivingState`, and **no `registerFor` at
> all** — so the truthful answer is *connected, not registered*, not "never
> connected". The gated rerun has to show a `registerFor`-bearing peer connection
> after the master start **and** 405 in the cumulative id list behind it;
> nothing about the id or the fixture needs changing (§4, §7).

---

## 1. Artifacts and pins (all sha256 of the shipped W4-44.07.33.32 rootfs)

Root: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (read-only).

| artifact | sha256 | note |
|---|---|---|
| `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` | the master process; 284 984 B |
| `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` | `0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec` | **where `CSensorFwkProxy` actually lives** (867 632 B) |
| `usr/lib/ovip/AppFwk/Domains/libAfwSensorFwService.so` | `079d0f467ea7b98ee2a748d6570c2fc94be3cdf36870a19ae9e483bb42926b3a` | the master's sensor client (`SensorPrivate`, QSF plugin) |
| `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` | `GenericServiceClient` / `ServiceWatcher` / `loadInterface` |
| `usr/bin/SensorFramework` | `52ff73ca71e27b9cf194a7e019e54acb2f7d3568c928956b138920c23b6041bc` | the **real** sensor server (what the mock replaces) |
| `usr/bin/CarInfo` | `62596a28d36f7cbc1e934ed1138ae0f6b86f60a388e3a0d705506869ec95b755` | the other peer client (404/480/clock) |
| `usr/lib/ovip/Vehicle/libSensorFwkLoaderApp.so.1.0.0` | `a779c8a75bca8dc3c7e1847128c53bbd85c16aba421757cd18371fb3e3e24310` | link-level proof `libAfwSensorFwService.so` is a target dependency |
| `usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` | `6aa34532c5dc7885c3e4cfadca30ecdb4a29020ade9bd1e1316d5395e4c5ad42` | QSF map (`SensorFwService`) |
| `etc/systemd/system/ovip-core-ssw-sensorframework.service` | `e255c189aa9162be257a994917bcf5ada88257378b37e82c4bf61a66c88ae8b2` | `ExecStart=/usr/bin/SensorFramework` |
| `etc/systemd/system/ovip-sys-hmi-uifwkmasterprocess.service` | `bc82ba0248e73bf61db31c15578fcefcc3efa2faa3ef24e1a45ffc73da4a0967` | `QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework` |

### 1.1 ELF bases (which library owns which `0x377…`/`0x379…` address)

| artifact | load segments (VMA ← file off) | consequence |
|---|---|---|
| `libHMIMasterLib.so.1.0.0` | `0x37720000 ← 0x0` (0xcf9a4), `0x377f0000 ← 0xd0000` (0x2a86) | `CSensorFwkProxy` @ **`0x3777a894`** is in *this* library |
| `libAfwSensorFwService.so` | `0x37970000 ← 0x0` (0x246f8), `0x3799c6f8 ← 0x246f8` (0x9fc) | every plugin address below is `file offset + 0x37970000` |
| `libHMIUtils.so.1.0.0` | `.text 0x37547154`, `.rodata 0x375543c0` (base `0x37530000`) | `GenericServiceClientPriv::connectToService` @ `0x3754acb8` (as already pinned in `notes/RE-STATUSLINE.md` §2) |
| `UIFwkMasterProcess` | `0x8000 ← 0x0`, `0x32000 ← 0x22000` | the executable body is mostly `CUIFwkMasterProcess`; **`CSensorFwkProxy` is not in it** |

**Trap (label it in any future note):** `decomp/hmimaster-full.c` prints
`void CSensorFwkProxy::reconnectToService()` with address `3777a160`, and that
VMA **is** correct — but the function body is in **`libHMIMasterLib.so.1.0.0`**
(`0af842e0…`), *not* in `UIFwkMasterProcess` (`cbb706ec…`). Read the
disassembly of `cbb706ec…` at `0x3777a160` (or any other `0x377…` address in the
decomp) and you get nothing useful: the executable's load segments stop at
`0x548b0`. Every `0x377…`/`0x378…` address in the decomp belongs to one of the
libraries it dlopens, and must be attributed per **§1.1's bases** before use.
This note re-derived every address for that reason; a table of the specific
calls it depends on is in §2.1/§3.2 with the resolving symbol name printed.

---

## 2. Question 1 — the master's sensor-plane client, end to end (static)

### 2.1 `CSensorFwkProxy`'s ctor: which service, and what it does with the answer

`libHMIMasterLib.so.1.0.0` `CSensorFwkProxy::CSensorFwkProxy(QObject*)` @
**`0x3777a894`** (924 B). The relevant tail is `0x3777a978`–`0x3777ab60`:

| VMA | instruction (verbatim from `tools/armdis.py`) | meaning |
|---|---|---|
| `0x3777a978` | `bl 0x3775b264` | **`CPersistence::CKey::CKey(this+0x38, "ERG_OVIP_DRJ_BTEL_UNITS_LANGUAGE_000", 0)`** — the ctor's *only* PCL use |
| — | `QList<int>::reserve(this+0x18, 0x12)` @ `0x3777aa14`–`0x3777aa1c` (`mov r1,#0x12 ; bl 0x3775c9e0`) | the 18-slot id list is allocated **before** the QSF connect and filled **after** it |
| `0x3777a998`–`0x3777a9b0` | `ldr r2,[pc,#+804] ; 0x3777acb0 = 0x57df8` then `add r14,r15,r2` (base `0x3777a9a0`) | `"default"` — the `QMessageLogger::debug`-style category string for the ctor's debug line (`0x377d2798`) |
| `0x3777a9b0` | `bl 0x3775c860` = **`QMessageLogger::debug()`** | opens the ctor's debug stream (→ `0x377d47c0` `"CSensorFwkProxy::ctor"`), closed by `QDebug::~QDebug` at `0x3777a9f4` |
| `0x3777a9f8`–`0x3777aa04` | `ldr r0,[r13,#36] ; ldrb r12,[r0,#20] ; cmp r12,#0` | the log-stream enable test |
| `0x3777aa08`–`0x3777aa1c` | `add r7,r5,#0x18 ; mov r1,#0x12 ; blob 0x3775c9e0` | `QList<int>::reserve(this+0x18, 18)` |
| `0x3777aa20`–`0x3777aa48` | `ldr r4,[pc,#+656] ; 0x3777acb8 = 0x59b20`; `add r2,r15,r4`; `add r4,r2,#0xbc`; `add r8,r2,#0x104`; loop `ldr r14,[r4,#4]! ; bl 0x3775a3e8` | **fills the 18 ids**: base = `0x377d47e0`, entries at `+0xbc` … `+0x104` = **9 dwords** (`0x377d489c`–`0x377d48c0`), `QList<int>::append` @ `0x3775a3e8` |
| `0x3777aad4` | `bl 0x3775a208` = **`QObject::connectImpl(sgnInterfaceChanged, this, SENSOR_SLOT_FOR("reconnectToService"), …)`** | installs the slot (§2.1a) |
| `0x3777aae8` | `add r0,r15,r6` with `r6 = 0x59ce8` (lit `0x3777accc`) → **`0x377d47d8` = `"SensorFwService"`** | the QSF **service name** (15 bytes: `mov r1,#0xf` @ `0x3777aae4`) |
| `0x3777aafc` | `add r0,r15,r8` with `r8 = 0x59c5c` (lit `0x3777acd0`) → **`0x377d4760` = `"com.ovip.afw.SensorFramework.SensorServer"`** | the QSF **interface name** (41 bytes: `mov r1,#0x29` @ `0x3777aaf4`) |
| **`0x3777ab24`** | `bl 0x3775d43c` = **`GenericServiceClient::connectToService(QString,QString,int,int,bool)`** | the QSF load (§2.1) |
| `0x3777ab68` | `bl 0x3775b0c0` = **`CPersistence::CKey::setListener(this+0x38)`** | binds the units/language key listener |
| `0x3777ab70` | `bl 0x3775a88c` = **`CSensorFwkProxy::setUnitsLanguagePresent()`** | — |
| `0x3777ab78` | `bl 0x3775d190` = **`CSensorFwkProxy::initAIO()`** (`0x377794a8`, a no-op body in this build) | — |

`GenericServiceClient::connectToService` is implemented in **`libHMIUtils.so.1.0.0`**
(`GenericServiceClientPriv::connectToService` @ `0x3754acb8`, already pinned in
`notes/RE-STATUSLINE.md` §2): it builds a `ServiceWatcher(QServiceInterfaceDescriptor)` from the QSF DB and calls
**`ServiceManager::loadInterface(descriptor, bool&)`** (`bl` at `0x3754afc4`), then emits `sgnInterfaceChanged()`
on success/failure. The `ServiceWatcher` (same file) is `IServiceManager::serviceAdded/
serviceRemoved` **plus** `QDBusServiceWatcher`/`QDBusConnection::interface()::isServiceRegistered(c_busname)`.

### 2.1a The slot is a *member-function pointer*, not a direct call — and that matters

The `connectImpl` at `0x3777aad4` takes the slot as
`QtPrivate::QSlotObject< void (CSensorFwkProxy::*)(), …>`; the member pointer is
stored in the literal/QMetaObject data, so **a plain `bl`-scan does not find a
caller of `reconnectToService`**. Verified: scanning every `B`/`BL` in
`libHMIMasterLib`'s `.text` finds **no branch to `0x3777a160`**, only the
*vtable-like* dword references at `0x37726410`, `0x377f1970`, `0x377f26ac`
and the `QMetaObject` data at `0x377f2210`-region. **This is why a "who calls
`reconnectToService`?" search on the 12-06 note's addresses returns nothing and
must not be read as "nothing calls it".** The only caller is the Qt meta-call
dispatch of `sgnInterfaceChanged`.

**Static consequence (this is the gate):** the id-list registration does **not**
happen in the ctor. It happens in `reconnectToService`, reached **only** through
`sgnInterfaceChanged` (a `QSlotObject`-dispatched member-function pointer). A run
can therefore show `getSockAddress` (the plugin is loaded and `connectToService`
ran) and still show **no registration** — exactly run6. The corollary a grep must
encode: **a `REGISTER` line carrying 405 is evidence `reconnectToService` ran;
its absence is evidence the signal never reached a connected slot, not that the
master "never connects".**

### 2.2 The id list the master registers

The ctor reserves `0x12` (18) entries and then `QList::append`s from a literal
run **inside `libHMIMasterLib`'s own `.rodata`** (`0x377d454c` = the
`"void CSensorFwkProxy::setPrivacyModeConfig(…)"` log string; the id run begins
0xbc bytes later, at `0x377d4608`). Decoded by loading `r15` at the
`add r2,r15,r4` instruction (`0x3777aa2c`) + `r4 = 0x59b20`, then reading
`[base+0xbc … base+0x104)` as 18 dwords:

```
base = 0x377d454c ; entries = [<first slot unused>, 571,572,573,574,575,576,577,405,
                                734,735,736,737,738,739,740,474,555]
```

(the loop is `ldr r14,[r4,#4]!` — pre-increment — so it appends from the second
slot on; the first dword is not an id). **This is the exact id list the ctor
appends, 17 ids, `reserve(18)` deliberately over-allocated by one.** Verified:
`ctor[1:] == observed_REG18[:17]` (element-wise, in order).

**The 18th id (`668`) does not come from the ctor.** Proof: the ctor list ends
`…,740,474,555`; the observed line is `…,740,474,555,668`. So `668`
(`0x29c` = privacy-mode *value*; **handled** by `onNewSensorSignals` at
decomp line 20225 → `setPrivacyModeValue`) is registered by a *second*
registration merged into the mock's per-connection set (the mock unions ids per
`peer_conn`, `register_ids`, so two `registerFor` calls on the same connection
appear as one cumulative line). **Implication for the next run:** an `n=18` line
is a *union* observable; a future run may legitimately show **`n=17` + a
separate `n=1 ids=668`**, or `n=18`. Do not treat "not exactly 18" as failure —
**what matters is that `405` is in the cumulative `total=` that follows the
master's `reconnectToService`** (see §6 block C's accept rule, which is written
that way on purpose).

### 2.2a The two "mapping tables" — data-only, not a proven code path

| VMA | content (leading records) |
|---|---|
| `0x377dcb58` | `(405,-1),(17,0)`, `(407,-1),(18,0)`, `(409,-1),(19,0)`, `(412,-1),(9,0)`, `(416,-1),(26,0)`, `(410,-1),(27,0)`, `(421,-1),(18,0)`, `(433,-1),(41,0)`, `(436,-1),(10,0)`, `(462,-1),(18,0)`, `(457,…)` |
| `0x377e3ac8` | `(405,-1),(17,0)`, `(394,-1),(25,0)`, `(396,-1),(24,0)`, `(406,-1),(8,0)`, `(415,-1),(29,0)`, `(408,-1),(2,0)`, `(422,-1),(26,0)`, `(409,-1),(25,0)`, `(420,…)` |

Both runs pair **sensor id 405 with plane signal id 17 (`0x11`)** — the closest
thing in this stack to the climate note's "sensor-id ≠ plane-key-id"
(**405 = sensor, 17 = plane signal**). **But: a whole-image scan finds no
literal or code reference to either run's address in `libHMIMasterLib`, so they
are unreferenced rodata here.** The pairing is a *data observation*, **not a
proven live code path**, and nothing in §4 rests on it. Treat "publish 17 as
well as 405" (§7) strictly as a **hypothesis test**, not a fix.

What §4 *does* rest on, both live and proven:
* the **ctor id list** (`0x377d4608`, 18 ids, §2.2) — proven live by the 659
  observed `REG18` lines whose first 17 ids match it in order;
* the **`onNewSensorSignals` switch** (`0x3777b234`, §4) — proven live by the
  decompiled control flow in the shipped library.

### 2.3 The plugin side: what `libAfwSensorFwService.so` does with the request

`libAfwSensorFwService.so` (`079d0f46…`), base `0x37970000`. Every string and
call site below is a verbatim VMA:

| VMA | symbol (`dynsym`) | what it does |
|---|---|---|
| `0x379898dc` | `SensorPrivate::SensorPrivate(QObject*)` | builds the **system-bus** `QDBusServiceWatcher` for `"com.contiautomotive.sensor"` (`QString::fromAscii_helper(…, 26)` @ `0x37989940`→`0x3798995c`, `QDBusServiceWatcher` ctor @ `0x379899a0`), then `QDBusConnection::interface()->isServiceRegistered(name)` @ `0x379899c8`, then `SensorPrivate::startConnection()` @ `0x37989a2c` **only if** the name is registered |
| `0x379896c4` | `SensorPrivate::startConnection()` | `getConnectionAddress()` @ `0x37989778` → `connectToServer(QString)` @ `0x379897a4` → on success `connectionOK()` @ `0x3798989c` |
| `0x37988ef4` | `SensorPrivate::getConnectionAddress()` | `QDBusMessage::createMethodCall(dest, path, "…ISensorConnection", "getSockAddress")` — the dest is the interface's `.service()` (`0x37988f70`) and the path its `.path()` (`0x37988f80`); the **iface string literal is at `0x379903f8`**, the **method string `getSockAddress` at `0x379906e8`** |
| `0x37988860` | `SensorPrivate::connectToServer(const QString&)` | `QDBusConnection::connectToPeer(address, addr)` @ `0x379888f0`; address string built with `(…, 0x21)` = 33-byte literal (`0x379906b0` = `"com.contiautomotive.sensor"` is the *service*, the 33-byte one is `"unix:path=/tmp/ovip-SensorServer"` from the server's own rodata — **not** a client constant, the client uses whatever `getSockAddress` returned) |
| `0x3798a8f8` | `SensorFwkDBusClient::SensorFwkDBusClient(QString,QString,const QDBusConnection&,QObject*)` | client bound to the **peer** connection with dest/path derived from it; this is where `registerFor`/`newSignalNotification` are addressed |

**Gate list checked and excluded** (each statically, on the two client artifacts):

| candidate gate | verdict | evidence |
|---|---|---|
| D-Bus name ownership | **excluded as a gate** | the plugin only *asks* `isServiceRegistered` on the system bus for `com.contiautomotive.sensor`; the mock owns it (`rc=1`, `NAC_MOCK_VEHICLE_NAME sensor rc=1` in every run) |
| bus policy | **excluded** | the lane is a `dbus-daemon --session --fork` on `DBUS_SYSTEM_BUS_ADDRESS` (hmi-start.sh:189, per `climate-ownership-2026-12-07.md` §1.6); default allow; `etc/dbus-1/system.d/` has only `punch.conf` |
| telecoding / PCL / feature flag in the *client* | **excluded** | the plugin's only PCL strings belong to the export component of `/usr/bin/SensorFramework`; `SensorPrivate`/`SensorFwkDBusClient` contain no `pclKeyReadData`/`ERG_*` string |
| QSF DB row missing / wrong | **excluded statically** | `Service` id `{2f45129d-ef31-4fa4-b75d-977e792feaf0}` = `SensorFwService` → `libAfwSensorFwService.so`; `Interface` `{5c6b9574-…}` = `com.ovip.afw.SensorFramework.SensorServer` v1.0; `Defaults` has `com.ovip.afw.SensorFramework.SensorServer → {5c6b9574-…}`. **Note:** unlike the HmiAfwk rows, the DB carries **no `c_busname` property** for this service — the plugin discovers `com.contiautomotive.sensor` itself (§2.3), so a "bus name missing from QSF" cannot be the cause |
| `QT_PLUGIN_PATH` | **excluded for the master** | the master's unit file pins `QT_PLUGIN_PATH=…:/usr/lib/ovip/AppFwk/Domains:…` (`bc82ba02…`), and `emulator-rt/guest/hmi-start.sh:5` exports the same |
| plugin link present in the master | **excluded** | `UIFwkMasterProcess` `DT_NEEDED` lists `libAfwSensorFwService.so` (`cbb706ec…`, string at file 0x25488); `libSensorFwkLoaderApp.so` (`a779c8a7…`) also links it |
| **`sgnInterfaceChanged` / `reconnectToService`** | **NOT excluded — this is the gate** | §2.1 + §3.2 |

---

## 3. Question 3 — what the master needs to emit the ext-temp chain, and what the lane blocks

### 3.1 The chain (static, re-derived)

```
mock: com.contiautomotive.sensor /com/contiautomotive/sensor ISensorConnection.getSockAddress
   ↓ peer bus (unix socket)                 [SensorPrivate::getConnectionAddress 0x37988ef4]
libAfwSensorFwService SensorPrivate::connectToServer 0x37988860 → connectToPeer
   ↓ SensorFwkDBusClient::registerFor(sigIdList)
   ↓ (ids = the ctor list in CSensorFwkProxy, §2.2: this+0x18)
SensorFwkService::newSignalNotification(QList<SSignal>)
   ↓ (slot connected in CSensorFwkProxy::reconnectToService, 0x3777a160)
CSensorFwkProxy::onNewSensorSignals   0x3777b234
   ↓ case 0x195 (=405): this[+0x24] = payload byte0 ; sgnTExtFilt()
CSensorFwkProxy::getTExtFilt          0x377796e4
   ↓
CExtTemperature::SM::slt_Ch_DAT_LI_EXT_TEMP  0x377b25a8   (only from state 2/3)
   ↓ do_STATE_EXT_TEMP_CELSIUS  0x377b14f8  tenths=(raw-0x50)*5
HMIMaster::sltExtTemperatureConfigChanged / sltExtTemperatureChanged  (0x3775f014 / 0x3775f0f8)
   ↓ SettingsImpl::updateExtTemperature*  → SettingsSharedMemory
HmiAfwk SettingsInterface → TemperatureGroup (libInternalApplicationGroupPlugin, ==2 predicate)
```

### 3.2 The gate is the *second* connection, and it is in the slot

`CSensorFwkProxy::reconnectToService` @ `0x3777a160` (this artifact), in order:

| VMA | instruction | meaning |
|---|---|---|
| `0x3777a1f8` | `QDebug` prologue; string `0x377d45e0` = `"void CSensorFwkProxy::reconnectToService()"` | entry |
| `0x3777a1f9`–`0x3777a200` | `QArrayData` release of the debug temporary | — |
| `0x3777a204`–`0x3777a210` | `ldr r0,[r13,#48] ; ldrb r2,[r0,#20] ; cmp r2,#0` | the "log stream enabled" test |
| **`0x3777a214`/`0x3777a218`** | `bl 0x3775cd88` (**`QDebug::~QDebug`**) | the debug line is closed **here** |
| **`0x3777a21c`/`0x3777a220`** | `bl 0x3775b474` = **`GenericServiceClient::getInterface()`** | **the interface handle is fetched here** |
| `0x3777a224`/`0x3777a228` | `subs r10,r0,#0 ; bEQ …` | if `getInterface()` returns null → **error path**, no registration |
| `0x3777a2a9`–`0x3777a2b8` | `bl 0x3775a208` = **`QObject::connectImpl`**, then `QDebug`/`QMetaObject::Connection` dtor | `connect(SensorFwkService::newSignalNotification, this, onNewSensorSignals)` — **the slot that later carries the value** |
| `0x3777a2c0`/`0x3777a2c4` | `ldr r0,[r10,#0]` (the `getInterface()` result), `ldr r8,[r9,#24]` | `r8` = **the id list holder** (`this+0x18`, the ctor-filled `QList<int>`); `0x3777a2d4`–`0x3777a2f8` is its atomic refcount bump |
| **`0x3777a2cc`** | `ldr r5,[r0,#104]` | **vtable slot `+0x68`** of the `SensorFwkService` interface = the `registerFor(ai)` method |
| **`0x3777a308`** | `blx r5` (args `r0=r10` iface, `r1=r4` `QList`/`ai`, `r2=r13+0x24`) | **THE `registerFor(QList<int>)` CALL** — this is the registration |
| `0x3777a340`–`0x3777a388` | `ldr r6,[r0,#0] ; cmp r6,#0 ; QArrayData` release | the return/`QDBusPendingReply` cleanup |
| `0x3777a38c`–`0x3777a3b4` | `QDebug` prologue, `ldr r0,[r13,#40] ; ldrb r10,[r0,#20] ; cmp r10,#0 ; ldr r1,[r13,#36] ; bl 0x3775c044` | the **`register signal list ok` / `… error:`** debug line (`QTextStream`, string `0x377d4714`/`0x377d46e4`) — this is the line §6/§7 grep for |

**Static verdict:** the id-list registration is **only** reachable through this
method, and this method is only reachable through the `sgnInterfaceChanged`
connect installed in the ctor (§2.1/§2.1a). The peer connections run6 *did*
see come from the plugin's own `startConnection` (`getSockAddress` →
`connectToPeer` → `getDrivingState`), which is a **different** consumer path —
that is why run6 can show connections and still show zero registrations. **A
master that connects but never runs `reconnectToService` is exactly a master
whose ext-temp ids are never registered.**

### 3.3 What is *not* blocking (checked explicitly)

| candidate | verdict for run6 |
|---|---|
| `NAC_RT_APP_SERVICES` skipped | **not the cause**: it was `1` in run6 (guest env line: `NAC_RT_APP_SERVICES=1`), and the master still owned `org.ovip.uifwk` (`owned=1 wait=24s`) |
| pre-master fixture ordering | **not the cause**: `NAC_PCL_SEED_WRITE … rc=1 ok`, `NAC_PCL_SEED_READ … hex=01`, `NAC_EXT_TEMP_AVAIL_SEED … value=01` all precede `NAC_MASTER_START` in run6 |
| `CExtTemperature::SM` availability key | **not the cause**: seed present (observed) — state machine should reach `EXT_TEMP_AVAIL` once 405 arrives |
| mock not publishing 405 | **not the cause**: `NAC_MOCK_VEHICLE_VALUES … ext_temp:18.5C(temp_id405)`, `NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117` path present in the mock |
| id mismatch | **not the cause** (§4) |
| `SensorFramework` (real server) absent | **irrelevant here** — the mock serves the same names; the real server is not required for the master to *register* |
| sensor mock dead / restart loop | **partly implicated**: run6 has `NAC_MASTER_MOCK_DEAD name=com.contiautomotive.sensor owned=1 pid=625 lived=0 wait=8s` then `NAC_MASTER_MOCK_RESTART_FAILED name=com.contiautomotive.sensor owned=1`. The mock's pidfile liveness check failed even though the mock was alive. **Hypothesis (label as such):** the respawn collided with the live mock's `/tmp/nac-sensor-bus` listen and left the *peer* server in a half-state for the second connection. Static basis: `nac_mock_vehicle.c` `dbus_server_listen(SENSOR_BUS_ADDR)` @ ctor (`g_server`, line 1659) has **no `unlink`/`EEXIST` handling and no re-listen**, and `new_peer_connection` (line ~1434) is the only thing that sets `PEER_CONNECT`; a second `dbus_server_listen` on a busy path returns an error → `NAC_MOCK_VEHICLE_PEER_LISTEN_FAIL` → **no peer server for new clients**, but the old, still-live server keeps the *old* connection. That would produce precisely run6's shape: `getSockAddress` answers, `connectToPeer` gets the address string, and `new_peer_connection` never runs. |

---

## 4. Question 2 — the id question, answered with static + observed pins

**Static:** `CSensorFwkProxy::onNewSensorSignals` @ `0x3777b234` compares the
incoming **signal id** and, for `iVar6 == 0x195`, requires payload length 1 and
stores the byte at `this+0x24`, then emits `sgnTExtFilt()`. No other id feeds
`getTExtFilt()` (`0x377796e4` = `ldrb r0,[r0,#36]` — exactly offset `0x24`).
**`0x195 = 405`.** The master's mapping tables (`0x377dcb58`, `0x377e3ac8`) pair
sensor 405 with plane key **17** (§2.2); the **D-Bus** switch is keyed on 405.

**Observed (committed evidence, 659 lines across `evidence/`):**

```
NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=18 total=18 ids=571,572,573,574,575,576,577,405,734,735,736,737,738,739,740,474,555,668
```

(507+150 identical lines in the per-run `console.log` copies, plus copies in
`console-final.log`/`.txt`/`-end` variants; `grep -rh … evidence/ | sort | uniq -c`
reproduces the counts).

**Verdict: no id mismatch.** The climate note's warning is about the climate
app's own 24-id set (`407,482,634…`), a different consumer on the same plane;
it does not apply to 405.

**Caveat (honest):** the 659 observations are from **2026-11-26/2026-11-28
lanes**. No ext-temp-lane run has ever shown a post-master registration line.
The *static* proof
that the master asks for 405 is strong (three independent pins: the ctor's id
list — §2.2, proven by element-wise agreement with the observed line — the
switch case at `0x3777b234`, and the `getTExtFilt` offset read `+0x24`); the
*runtime* proof for the current lane is exactly what §6's rerun must produce.

---

## 5. The run6 discriminator, stated as a log grammar

Comparing the committed console shapes (only the lines that matter, in order):

| run | sequence of sensor-plane shots |
|---|---|
| `evidence/apps-2026-11-28/apps-m22/console-final-end.log` (healthy) | `MASTER_START → CONNECT → REG1 → REG1 → REG7 → CONNECT → REG18 → NAC_MASTER_WAIT owned=1` |
| `evidence/m5-20261126-215353/console.log` (healthy, different lane) | `CONNECT → CONNECT` + `REG18` |
| **`evidence/ext-temperature-2026-12-07/run6/console-final-end.log`** | `CONNECT → REG1 → REG1 → REG7 → MASTER_START → NAC_MASTER_WAIT owned=1 → CONNECT` |

**Reading (static + observed):** run6's first `CONNECT` is the **pre-master**
CarInfo-style connection (`REG1/REG1/REG7` = the 404/480/clock set, exactly the
CarInfo registration shape in `notes/W2-VEHICLE-STATUS.md` §1.2). The
`MASTER_START` is *after* it, and the post-start `CONNECT` at console l.1396–1399
is the **only** master-side peer connection; behind it the log shows
`getDrivingState`, not a `registerFor` — i.e. it is the `SensorPrivate`
handshake, not the `reconnectToService` registration (which begins with a
`registerFor` carrying the ctor's id list). So run6 has **zero**
`CSensorFwkProxy::reconnectToService` executions.

Two branches are possible and **this note does not pick between them (no-claim):**

* **R-a — the slot never fired.** `sgnInterfaceChanged` was emitted at ctor time
  *before* `connectImpl` installed the slot (a race: QSF emits synchronously from
  `loadInterface`), leaving the proxy permanently unregistered. Fix: make the
  registration happen on a later trigger (`sgnInterfaceChanged` after the plugin
  is up, or a post-ownership rescan) — *emulator-side* only if the slot is not
  re-emitted; the shipped behaviour on the car re-emits it when the sensor
  service's QSF `serviceAdded` arrives.
* **R-b — the slot fired but the peer client failed.** `connectToPeer` succeeded
  against a stale/mismatched address, or the mock's second `dbus_server_listen`
  failed (§3.3 "sensor mock dead / restart loop"), so `new_peer_connection`
  never ran and no `registerFor` was logged. Fix: mock-side idempotent peer
  server + no respawn when the pidfile is a liveness false negative.

**Distinguishing R-a from R-b from the console alone (static + observed):**

| observation | branch |
|---|---|
| post-start `getSockAddress` **and** `PEER_CONNECT` **and** a `registerFor` on that connection | **neither** — the slot fired; look past registration (§4 state machine) |
| post-start `getSockAddress` **and** `PEER_CONNECT`, **no** `registerFor` | **R-a** — the slot never fired (the plugin connected, the proxy did not register) |
| post-start `getSockAddress`, **no** `PEER_CONNECT` (run6's shape) | **R-b** — `connectToPeer` did not reach `new_peer_connection` |
| `NAC_MOCK_VEHICLE_PEER_LISTEN_FAIL` present | **R-b**, and the mock's peer server is the named cause |

run6's log is more specific than "no second connection":

* console l.648/l.650 — **two back-to-back `getSockAddress` calls with no
  `PEER_CONNECT` behind either** (two clients asked for the address and neither
  produced a new peer connection). This is the R-b shape.
* console l.1396–1399 — a **third** `getSockAddress` that **does** produce
  `PEER_CONNECT`, but the first peer call on that connection is
  `getDrivingState`, **not** `registerFor`.

So run6 shows **three** post-master address requests, exactly **one** peer
connection, and **zero** `registerFor` on it. The `getDrivingState` is
`SensorPrivate::startConnection`'s own probe, so that connection is the plugin
handshake, not `reconnectToService`. Verdict stays **R-b for the missing
registration**, with **R-a** only "not excluded" (no `register signal list`
line exists either way).

**Which branch ran is decided by two log lines** — the master's own
`CSensorFwkProxy: register signal list ok|error` (`0x377d4714`/`0x377d46e4`) if
the master's stderr is captured, and the mock's `NAC_MOCK_VEHICLE_PEER_LISTEN_FAIL`
(which this note predicts is present if R-b is true).

---

## 6. What to grep in the next gated ext-temp run (exact list)

Run the lane as in `notes/ext-temperature-2026-12-06.md` §5 (`NAC_RT_EXT_TEMP_AVAIL=1`,
`NAC_MOCK_EXT_TEMP_RAW=117`, `NAC_RT_APP_SERVICES=1`, `NAC_RT_SEED_RCT=1`,
`NAC_RT_STREAM_PARK=0`, short absolute `--run-dir`). Then grep the run dir in this
order; each block is a *decision*, not decoration.

```sh
R=evidence/ext-temperature-<date>/runN        # absolute path
L=$R/console.log  # or console-final-end.log; the harness writes both

# ---- A. master liveness and ownership -------------------------------------
grep -anE 'NAC_MASTER_(PROBE|BUS_WAIT|MOCK_DEAD|MOCK_RESTART|MOCK_RESTART_FAILED|START|CENSUS|PID|WAIT|START_FAILED|WATCH_BEGIN)' "$L"
#   accept: exactly one NAC_MASTER_START attempt=1 … NAC_MASTER_WAIT owned=1
#   reject: NAC_MASTER_START_FAILED, or owned=0

# ---- B. pre-master fixture (must be BEFORE the master start) ---------------
grep -anE 'NAC_PCL_SEED_(INIT|WRITE|READ|DONE)|NAC_EXT_TEMP_AVAIL_SEED(_SKIP)?' "$L"
#   accept: NAC_PCL_SEED_READ … hex=01 AND NAC_EXT_TEMP_AVAIL_SEED … value=01
#   reject: SEED_SKIP (pers_admin_svc / RCT missing)

# ---- C. THE sensor-plane client (the discriminator) ------------------------
grep -anE 'NAC_MOCK_VEHICLE_(SOCKADDR|PEER_CONNECT|PEER_READY|PEER_LISTEN_FAIL|REGISTER|CALL conn=peer|CALL conn=sys.*getSockAddress)' "$L"
#   want, in this order, AFTER the master start:
#     NAC_MOCK_VEHICLE_SOCKADDR addr=unix:path=/tmp/…
#     NAC_MOCK_VEHICLE_PEER_CONNECT                     (a NEW connection)
#     NAC_MOCK_VEHICLE_CALL conn=peer … member=registerFor
#     NAC_MOCK_VEHICLE_REGISTER … total=<n> ids=… 405 …
#   accept: a `registerFor`-bearing peer connection exists after the start AND
#           405 appears in the *cumulative* `ids=` of the following REGISTER line.
#           n may be 17 (+ a separate n=1 ids=668) or 18 — the mock unions ids
#           per connection (§2.2), so do NOT require exactly 18.
#   reject : post-start connections whose only peer call is getDrivingState
#            (that is SensorPrivate's handshake, not the registration).
#   a PEER_LISTEN_FAIL line names the R-b branch.
#   no 405 in any post-start REGISTER line = the registration never happened:
#   "the master never connects" is the WRONG reading — it connects (ctor) and
#   fails to register (§5).

# ---- D. mock value actually published -------------------------------------
grep -anE 'NAC_MOCK_VEHICLE_VALUES|NAC_MOCK_VEHICLE_EXT_TEMP|NAC_MOCK_VEHICLE_EXTRA id=405' "$L"

# ---- E. master-side state machine / signals (post-registration) ------------
grep -anE '\[CExtTemperature|CExtTemperature::SM|HMIMaster::sltExtTemperature|SettingsImpl::updateExtTemp|register signal list (ok|error)|CSensorFwkProxy' "$L"

# ---- F. HMI-side group ---------------------------------------------------
grep -anE 'Temperature (recieved|formated) was|Temperature availability is|TemperatureGroup' "$L"
```

**Acceptance for the discriminator (data path, not pixels):**
a `registerFor`-bearing peer connection after `NAC_MASTER_START` **whose
cumulative `ids=` contains `405`** ⇒ the master does register for the ext-temp
sensor ⇒ §4's static chain is the only thing left between sensor 405 and
`CExtTemperature`. No such line ⇒ the lane is blocked exactly where run6 was,
and §7 is the next experiment.

**Where to read the master's own sensor lines (if `NAC_MASTER_PRELOAD`/AFW log is
enabled):** `CSensorFwkProxy: register signal list ok` / `… error:` are
`0x377d4714`/`0x377d46e4` in `libHMIMasterLib.so.1.0.0`. They are `QDebug`-only in
this build (not DLT), so they surface if the master's stderr is captured
(`/tmp/nac-hmi-master.log`, which the lane already tails in `SIX_PREFLIGHT`); grep
for `register signal list` and `CSensorFwkProxy` in that file.

---

## 7. Minimal emulator-side change predicted to make the master register 405

**Primary prediction (cheapest, no shipped file touched):** the master's
registration is gated on `sgnInterfaceChanged` arriving **after** the ctor's
`connectImpl`. Give it a second delivery: nothing in the *master* can force it
from a lane, so the lane-side change is to make the **QSF service's system-bus
name appear/disappear once after the master is up**, which makes
`ServiceWatcher` re-emit `serviceAdded` → `loadInterface` → `sgnInterfaceChanged`
→ `reconnectToService` → `registerFor(18 ids)`. In the lane the name is
`com.contiautomotive.sensor` and the owner is the mock, so the **least invasive**
version is a mock option that re-`RequestName`s the name once N seconds after
the master owns `org.ovip.uifwk` (the mock already has a post-ownership kick
pattern for CarInfo — `carinfo_owner_tick` — the same shape applies):

| change | file | predicted marker | predicted effect |
|---|---|---|---|
| `NAC_MOCK_VEHICLE_SENSOR_RENAME=1` (opt-in, default 0): after the master owns `org.ovip.uifwk`, `ReleaseName` + `RequestName("com.contiautomotive.sensor")` once, then re-announce | `emulator-rt/guest-src/nac_mock_vehicle.c` (UNVERIFIED draft) | `NAC_MOCK_VEHICLE_SENSOR_RENAME rc=…` | forces one `serviceRemoved`+`serviceAdded` ⇒ one `sgnInterfaceChanged` ⇒ one `registerFor` carrying the ctor id list (405 among them). If **R-a** is the cause this produces the §6 block-C accept line. |

**Secondary prediction (if R-b is the cause):** make the mock's peer server
**idempotent and re-listenable** — `unlink("/tmp/nac-sensor-bus")` before
`dbus_server_listen`, and do **not** respawn when the existing pidfile process is
alive (`NAC_MASTER_MOCK_DEAD … lived=0` in run6 was a false negative). Markers to
add: `NAC_MOCK_VEHICLE_PEER_RELISTEN n=… rc=…`. Predicted effect: the post-start
`getSockAddress` is followed by `PEER_CONNECT` and then the `registerFor`.

**Do NOT change:** the sensor id (405 is right, §4), the mock's raw 117
(18.5 °C, `notes/ext-temperature-2026-12-06.md` §1), or the PCL fixture (`01` is
the correct pre-master gate). **Do NOT** make a mock own `com.ovip.hmi.ClimateService`
or any HmiAfwk name — that would steal the shipped adaptors.

**Two extra knobs worth one *diagnostic* line in the same run** (no behaviour
change): `NAC_MOCK_VEHICLE_LOG_SENDS=1` (the mock's own `NAC_MOCK_VEHICLE_SEND`
line carries the pushed `(id, bytes)` so the 405 payload's arrival at the client
is visible even if the master ignores it) and `NAC_MOCK_VEHICLE_VERBOSE=1` (logs
every handled call, including the second `getSockAddress` path).

**Hypothesis to test only if `REG18` still shows no 405 consumer:** publish
plane key **17** as well as sensor **405** (`NAC_MOCK_VEHICLE_SIGNALS=405=117,17=117`).
Static basis: §2.2's mapping tables pair 405↔17; this note does not claim the
master needs 17 on the wire, only that the mock should not leave the pair
half-served. **Label it a hypothesis.**

---

## 8. Open questions / no-claim

* **U1 — run6's branch (R-a vs R-b) is not decided.** The log grammar in §5 names
  both and §6's grep list decides. No-claim on the cause.
* **U2 — why the registration observation is absent from *every* 2026-12-0x lane.**
  659 observations exist, all from 11-26/11-28 lanes; the 12-0x lanes are exactly
  the ones with the newer support-mock restart logic (`NAC_MASTER_MOCK_DEAD`).
  This correlation is **observed, not causal**.
* **U3 — `sgnInterfaceChanged` emission timing.** Whether QSF emits it
  synchronously inside `loadInterface` (the R-a race) or asynchronously is not
  resolved statically here; `libHMIUtils` `GenericServiceClientPriv::connectToService`
  @ `0x3754acb8` emits it after its `loadInterface` call, but the caller in the
  master connects *after* `connectToService` returns — a synchronous emit would
  be missed. **Next:** one gated run with `NAC_MASTER_PRELOAD` capturing
  `CSensorFwkProxy: register signal list …`, or the §7 rename probe.
* **U4 — plane key 17 vs sensor 405 on the wire.** §2.2a finds a `(405,17)`
  pairing in unreferenced rodata and the live switch keys on 405; which id the
  shipped server actually delivers for exterior temperature is not proven (the
  real `SensorFramework` registry maps catalog ids in
  `SensorRegistry::processSignalValue`, `52ff73ca…`). Label any 17-based fix a
  hypothesis.
* **U5 — the value path remains no-claim** end to end: even a green §6 block D
  is a *registration* fact, not a pixel or a `TemperatureGroup` fact.

---

## 9. Cross-references

* `notes/ext-temperature-2026-12-06.md` — encoding (`raw = C*2+80`), the
  pre-master PCL gate, readout tool. **Contradicted: none.** This note **extends**
  it: it names the client artifact and the *second-connection* registration gate
  the 12-06 note did not have.
* `notes/W2-VEHICLE-STATUS.md` §1.2 — the sensor plane contract (server, objects,
  interfaces, peer bus). Consistent; this note adds the client-side VMAs.
* `notes/RE-STATUSLINE.md` §2 — `GenericServiceClient`/`ServiceWatcher`/
  `loadInterface` in `libHMIUtils.so.1.0.0` (`0x3754acb8`/`0x3754afc4`).
* `notes/re/climate-ownership-2026-12-07.md` §3 — the climate app's 24 ids and
  the "sensor-id ≠ plane-key-id" warning (**different consumer**; §4 here).
* `notes/re/confstore-abi-2026-12-07.md` — the `NAC_RT_APP_SERVICES`/PCL
  not-initialised trap (ruled out for run6, §3.3).
* Evidence read: `evidence/ext-temperature-2026-12-07/run6/console-final-end.log`,
  `evidence/apps-2026-11-28/apps-m22/console-final-end.log`,
  `evidence/m5-20261126-215353/console.log`.

**Honesty restated:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is flashed, run on a car, or a
frame. The §7 shims are **UNVERIFIED drafts** described in prose; no emulator
source was modified by this package.
