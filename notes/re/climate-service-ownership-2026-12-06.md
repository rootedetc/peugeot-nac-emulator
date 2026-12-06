# Climate service ownership — why `com.ovip.hmi.ClimateHMIService` is never owned (B4 / G4)

**Worker:** W11 · **date:** 2026-12-06 · **branch:** `zeron/orch-re-climate-svc`
**Mode:** OFFLINE static RE only. No QEMU, no gate lock, no `prepare_rt` build, no
firmware/QML/binary edits. `vehicle_tested=false`, `installable=false`.

**Short answer.** No shipped component ever registers `com.ovip.hmi.ClimateHMIService`
as a **bus name**, so B4's observation is true by construction and is not (only) a
runtime failure. In this build the Climate app's D-Bus service is published as
**`com.ovip.hmi.ClimateService`** with object `/OClimateHMIService` and interface
`com.ovip.hmi.ClimateHMIService`. `com.ovip.hmi.ClimateHMIService` is the
*interface* name (and a D-Bus activation alias in
`/usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.ClimateHMI.service`),
never an owned name. The emulator lane used to wait on — and send the show call
to — the impossible name, which converted "registration succeeded under another
name" into `NAC_TILE_APP_TIMEOUT` / `no owner`. The launcher, witness and home
bar are corrected on this branch (§5); the runtime verdict is still open (§3.5,
§6).

---

## 1. Artifact pins (sha256, ELF32 ARM, stripped)

| artifact | sha256 | size |
|---|---|---|
| `usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication` | `c53c7bce6ebc17bac05bf7fdc02b24d723f930db69e3b29ee8f6ed467d813780` | 1 022 616 B |
| `usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so` | `9aa05d6c4112f98532f936e64a0f3408ca90d4a560118718963b4d067bc97942` | 58 296 B |
| `usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0` | `af55c63b26a11852a126c8d99c8f61fc8998a67efa84a85278ed8d6e5f3099ce` | 421 328 B |

Supporting config (pins used below):

| file | sha256 |
|---|---|
| `usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` (QSF service DB, SQLite) | `6aa34532c5dc7885c3e4cfadca30ecdb4a29020ade9bd1e1316d5395e4c5ad42` |
| `usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.ClimateHMI.service` | `8b57e4da388b3befac17c03a769dd6bcecced82b82533b610fdab076c41d5156` |
| `etc/dbus-1/system.d.closed/com.ovip.interHMI.Communication.ClimateHMI.conf` | `bf94cb58581d8a83387254a939f25cd5a9cac1718c9b9f99220f9a63dca89739` |
| `usr/share/ovip/AppFwk/Vehicle/ClimateHMIService.xml` (QSF service XML, client side) | `021c2adf5ec0dd3f2b13b863644302583785f718ff275c65a2f91627f9aa2ad3` |
| `etc/dbus-1/system.d/punch.conf` (active policy) | `1298651f714359c19c922ee062836995c60afd06d3b59715122c83b444803f59` |
| `etc/systemd/system/ovip-sys-veh-climate.service` | `24c0c8fb4299afdce8278e72933d9d769ec31d5eef5c230f260933a647fd9de6` |
| `usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceBrokerLib.so` (client plugin) | `8ce204f60d63ad6a331064fd484fbce4a97ec4d4291ab31b3c2c56a2867766b5` |

Address bases: `libClimateHMILib.so.1.0.0` is linked at `0x378b0000`
(file offset = VMA − `0x378b0000`); `libClimateHMIServiceAdaptor.so` is linked so
that `.text`/`.rodata` VMA = file offset (`0x4714…`, `0xb560…`).

**REA note (evidence ids).** `tools.rea.open_binary` accepted the adaptor
(`sha256 9aa05d6c…`, `kind=executable format=elf architecture=arm`). The
decompiler/layout providers are unusable on this host: `ghidra` is 12.1.4
(REA requires ≥12.2) and the native layout profile is Linux-x64 only
(`capability_unavailable` on darwin/arm64). So there are **no REA evidence ids
beyond the artifact binding**; the static evidence here is `llvm-objdump`
disassembly pinned by the sha256 table above, which is the fallback allowed by
`GOALS.md` §5.6 ("artifact SHA-256 + function addresses"). No decompiler output
was invented or paraphrased as decompilation.

---

## 2. The real D-Bus contract for the Climate screen

| role | value | static evidence |
|---|---|---|
| **bus name to own** | `com.ovip.hmi.ClimateService` (27 B) | `libClimateHMIServiceAdaptor.so` `0xb79c`; the only literal passed to `QDBusConnection::registerService` (`0x6d64→0x6d74`, and teardown `0x7800→0x7814`) |
| object path | `/OClimateHMIService` (19 B) | same binary, `0xb758`, `registerObject` at `0x6bdc`; unregister `0x77a8` |
| interface | `com.ovip.hmi.ClimateHMIService` (30 B) | `0xbae2` — used only in the embedded introspection XML at `0xbb15`, **no code reference** |
| second interface on the same object | `continental.services.IClimateHMIServiceAdaptor` | same XML |
| show method | `sltShowClimateScreen(i)` NoReply | XML block `0xbb15`, method name `0xbef4`; slot `ClimateDataServiceAdaptor::sltShowClimateScreen` `0x5e78` |
| **client** side | `QDBusAbstractInterface(service="com.ovip.hmi.ClimateService", path="/OClimateHMIService", iface="com.ovip.hmi.ClimateHMIService")` | `libClimateHMIServiceBrokerLib.so` `ClimateHMIServicePlugin::connectToService` `0x3784c6a0`: strings at `0x37864470`/`0x3786448c`, interface pool right after |
| D-Bus activation alias | `Name=com.ovip.hmi.ClimateHMIService` → `SystemdService=ovip-sys-veh-climate.service` | `usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.ClimateHMI.service` |
| bus policy for the alias | `<allow own="com.ovip.hmi.ClimateHMIService"/>` | `etc/dbus-1/system.d.closed/com.ovip.interHMI.Communication.ClimateHMI.conf` — **in `.closed`, not in the included `system.d` dir** |
| QSF (service side) | service `ClimateHMIServiceAdaptor` → `lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so`, interface `continental.services.IClimateHMIServiceAdaptor` | `QtServiceFramework_5.5_system.db` rows `{79872875-…}` / `{7c4db3ae-…}` |
| QSF (client side) | service `ClimateHMIService` → `…/libClimateHMIServiceBrokerLib.so`, interfaces `continental.services.IClimateHMIService{,Programming…}`, `c_busname=com.ovip.hmi.ClimateService` | same DB rows `{04ca9443-…}` / `{cb1ac17e-…}` / `{0bf7be17-…}`; `usr/share/ovip/AppFwk/Vehicle/ClimateHMIService.xml` |

**Observation, not inference:** the 30-byte string `com.ovip.hmi.ClimateHMIService`
has **no code xref** in `libClimateHMIServiceAdaptor.so` (resolver over all
`ldr rX,[pc,#…]` + `add rX,pc,rX` pairs; the only literals in
`ClimateHMIServiceStub::createAdaptor` are `/OClimateHMIService` and
`com.ovip.hmi.ClimateService`). The same holds for `libClimateHMILib.so.1.0.0`
(no code xref). `ClimateApplication` contains neither literal.

**Inference (labelled):** the activation file only makes a client call to
`com.ovip.hmi.ClimateHMIService` *trigger* `ovip-sys-veh-climate.service`; after
activation the name is still unowned, so the call cannot be delivered to
`/OClimateHMIService` until the caller uses `com.ovip.hmi.ClimateService`. On a
real unit the app must therefore be started by systemd ordering, not by that call.

> Correction to `notes/re-2026-11-28.md` §C.1 ("show bus
> `com.ovip.hmi.ClimateHMIService`") and `notes/data-providers-2026-11-28.md`
> §C.1 ("service names (both owned by the app)"): only
> `com.ovip.hmi.ClimateService` is registered by this build;
> `com.ovip.hmi.ClimateHMIService` is the interface name. The emulator launcher
> and witness inherited the wrong name (see §4).

---

## 3. Ownership path, component by component (with addresses)

**Who owns it:** `ClimateHMIServiceStub::createAdaptor(QObject*)` in
`libClimateHMIServiceAdaptor.so` (`0x6b5c`, dynsym
`_ZN21ClimateHMIServiceStub13createAdaptorEP7QObject`). It is the only code in
the climate stack that calls `QDBusConnection::registerService`.

**Call chain (all static):**

1. `main()` of `ClimateApplication`
   (`0x19830`, call to `CClimateHMIMain::CClimateHMIMain(SClimateAppLogicIF&, HmiAfwkBase&)`),
   **unconditional after** the allocation null checks at `0x197b4` / `0x197c0` and
   before `QGuiApplication::exec()` (`0x19898`).
   → the registration attempt happens **at process startup**, not at LUC/domain show.
2. `CClimateHMIMain::CClimateHMIMain` (`libClimateHMILib` `0x378d73a0`): creates the
   BL adaptors (`0x378d7600…0x378d77a0`, incl. `ClimateProgrammingBLAdaptor` stored
   at `+0x14c`), `HMIAdaptor` (`+0x98`, `0x378d78a8`), `LUCHandler` (`+0xac`,
   `0x378d78c8`), `HMITransitionHandler` (`+0x9c`, `0x378d794c`), then calls
   `initializeStatuslineAdaptorService()` at **`0x378d7954`**, then
   `instantiateLowerLayers()` `0x378d7978`, then `initializationDone()` `0x378d79b0`.
   This is the **only** call site of `initializeStatuslineAdaptorService`
   (single reference to its PLT stub `0x378cc8ac`).
3. `CClimateHMIMain::initializeStatuslineAdaptorService()` (`0x378d6f30`):
   - `+0xb0` (`m_ServiceRegister`) is initialised to 0 in the ctor (`0x378d7458`),
     so the first guard at `0x378d6f50` takes the *create* branch `0x378d7180`;
   - `m_ServiceRegister = new ClimateDataServiceRegister(+0x14c, this)` at
     **`0x378d720c`**, stored at `+0xb0` (`0x378d7210`);
   - `+0xb4` = `qobject_cast<ClimateDataServiceDBusServer*>(getServiceImplementaion())`
     (`0x378d7228…0x378d7234`); null → log `m_ServiceDbusServer is null!`
     (`0x378d723c`, string `0x379065a4`);
   - connects the status-line signals (`QObject::connectImpl` `0x378d708c`);
   - **`0x378d7098`: `if (m_ServiceRegister) m_ServiceRegister->registerService();`**
     (call at `0x378d70a4` to PLT `0x378cc624`);
   - `0x378d70a8`: `initializeStatusLineStruct()`.
4. `ClimateDataServiceRegister::ClimateDataServiceRegister` (`0x378d31b8`): `+0x8=0`,
   `+0xc = new ClimateDataServiceDBusServer(programmingBLAdaptor, parent)`
   (`0x378d32d4`, stored `0x378d32e4`). `ClimateDataServiceDBusServer` is a plain
   QObject in `libClimateHMILib` — **that library imports no QDBus symbol at all**,
   so the in-process server never touches the bus.
5. `ClimateDataServiceRegister::registerService()` (`0x378d3ac8`):
   - guard `[+0xc]==0` → `0x378d3b68`/`0x378d3b6c` → `0x378d3f40`, logs
     `ClimateDataServiceRegister::registerService:m_pServiceImpl is NULL`
     (string `0x37906190`), returns;
   - `QObject *iface = getLocalServiceInterface("ClimateHMIServiceAdaptor",
     "continental.services.IClimateHMIServiceAdaptor")` at **`0x378d3bd8`**
     (keys at `0x37906084` / `0x379060a0`; resolution of the two static QStrings to
     these keys is the one inference in this step);
   - guard `iface==0` → `0x378d3c3c/0x378d3c44` → `0x378d3ea0`, logs
     `m_pClimateAdaptorPlugin is NULL, AdaptorPlugin not initialized`
     (string `0x37906150`), returns;
   - logs `invoking method createAdaptor of m_pClimateAdaptorPlugin` (`0x378d3c8c`,
     string `0x379060f8`) and calls
     `QMetaObject::invokeMethod(stub, "createAdaptor", …, QGenericArgument("QObject*",
     &m_pServiceImpl))` at **`0x378d3ddc`** (method-name literal `createAdaptor`
     `0x37906140`, arg type `QObject*` `0x37906134`, argument = `[+0xc]` set at
     `0x378d3cf0/0x378d3d04`).
6. `ClimateDataServiceRegister::getLocalServiceInterface(QString,QString)`
   (`0x378d34bc`) — the QSF half:
   - `QServiceManager` ctor `0x378d3570`;
   - `findInterfaces(<service name>)` `0x378d3594`;
   - loop comparing `QServiceInterfaceDescriptor::interfaceName()` `0x378d3644`;
   - on match `QServiceManager::loadInterface(desc, &ok)` **`0x378d3878`** →
     dlopen `/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so` and
     `ClimateHMIServiceAdaptorPlugin::createInstance` (`0x69f4`) → `new
     ClimateHMIServiceStub(nullptr)`;
   - logs `Interface found …` (`0x379060d0`) and `accessGranted: %1` (`0x379060e4`).
7. `ClimateHMIServiceStub::createAdaptor(QObject*)` (`0x6b5c`):
   - `0x6b80`: `if ([this+8] != 0) return [this+8];` (idempotent, `+8` = adaptor);
   - `0x6bb0`: `QDBusConnection bus = QDBusConnection::systemBus();`
   - `0x6bb8/0x6bc0`: `QString::fromAscii("/OClimateHMIService", 19)` (`0xb758`);
   - `0x6bdc`: `bus.registerObject("/OClimateHMIService", parent, /*flags=*/1)`
     (`mov r3,#1`); result only selects a log line (`0x6c00` → success log
     `0x6c08…`, string `0xb774`; failure path silently joins at `0x6d58`);
   - `0x6d5c/0x6d64`: `QString::fromAscii("com.ovip.hmi.ClimateService", 27)`
     (`0xb79c`);
   - **`0x6d74`: `bus.registerService("com.ovip.hmi.ClimateService")`**;
   - `0x6d98`: `if (ok) { … }` else `0x6da0` destroys the local `QDBusConnection`
     and returns `[this+8]` (= NULL) — i.e. **a rejected name yields no adaptor and
     no object exposure**;
   - success: logs `Service was registered over systemBus` (`0x6ebc`, `0xb7b8`) and
     `DBus service config OK, create adaptor` (`0x6ffc`, `0xb7e0`), registers the
     marshall operators, then `new ClimateDataServiceAdaptor(parent)` (`0x7108`) and
     stores it at `+8` (`0x710c`).
8. Teardown `ClimateHMIServiceStub::unRegisterService()` (`0x76a0`) confirms the name:
   `interface().isServiceRegistered("com.ovip.hmi.ClimateService")` (`0x76fc`/`0x771c`),
   `unregisterObject("/OClimateHMIService")` (`0x77a8`/`0x77c0`),
   `unregisterService("com.ovip.hmi.ClimateService")` (`0x7800`/`0x7814`).

### 3.1 Every guard / early return that can stop ownership

| # | site (VMA) | condition | consequence | marker in the app log |
|---|---|---|---|---|
| G0 | `ClimateApplication 0x197b4`, `0x197c0` | post-`new` null checks (app-logic object `r6`, worker thread `r5`) | main() aborts before `CClimateHMIMain` | Qt `qFatal`/abort, no CLHM lines |
| G1 | `libClimateHMILib 0x378d6f50` | `m_ServiceRegister == 0` | **normal** first pass: creates it | `ClimateDataServiceRegister` (`0x37906568`) |
| G1b | `0x378d7228…0x378d7238` | `qobject_cast(getServiceImplementaion()) == 0` | logs, **continues to G3** (does not return) | `m_ServiceDbusServer is null!` |
| G2 | `0x378d3b68` | `[+0xc] == 0` | returns before any D-Bus | `…registerService:m_pServiceImpl is NULL` |
| G3 | `0x378d3bd8` → `0x378d3c3c/0x378d3c44` | `getLocalServiceInterface() == 0` | returns; **no plugin, no name** | `m_pClimateAdaptorPlugin is NULL, AdaptorPlugin not initialized` |
| G3a | `0x378d3594` | `QServiceManager::findInterfaces(<service>)` empty (QSF DB not found / unreadable) | ⇒ G3 | same as G3 |
| G3b | `0x378d3644` | no descriptor with `interfaceName()==continental.services.IClimateHMIServiceAdaptor` | ⇒ G3 | same as G3 |
| G3c | `0x378d3878` | `loadInterface(desc,&ok)` fails (dlopen/`createInstance`) | ⇒ G3 | same as G3 |
| G4 | `0x378d3ddc` | `invokeMethod("createAdaptor")` returns null | nothing owned; caller does not check | (no line beyond G3's) |
| G5 | `0x6b80` | `[this+8] != 0` (second call) | returns the existing adaptor | — |
| G6 | `0x6d74` → `0x6d98` | `bus.registerService("com.ovip.hmi.ClimateService")` false | destroys connection, returns null ⇒ G4 | only the Qt `QDBusConnection` warning |
| G7 | `0x6bdc` | `registerObject("/OClimateHMIService")` false (path already registered) | **not fatal** — only the `Object was registered` log line is skipped; the name is still attempted | ` Object  was registered over systemBus` (success line, `0xb774`) |

Not on this path (explicitly checked):

* **Telecoding / RCT:** `ClimateApplication`, `libClimateHMILib`, and the adaptor
  import no `pcl*` symbol and reference no `ERG_*` key (already established in
  `notes/climate-feature-presence-2026-11-29.md`; re-confirmed here by symbol scan).
  `libplf_coding_climatefunction.so` writes `/opt/ovip/climate`, whose only consumer
  is the **commented-out** `ConditionPathExists` in the unit — it gates nothing.
* **`featurePresence` (21 getters):** set in
  `ClimateApiLowerLayerOvip::initClimateFunctions` (`libClimateHMILib`
  `0x378763ec…`, `slt*` re-evaluation) from adaptor getters; they choose *controls*
  on the screen, not whether the service is registered. The registration runs
  before any QML screen exists.
* **LUC / master:** the previous story ("the HMI and its adaptor are created from
  `CClimateAppLogicMain::onStartApplication()` which the master triggers") is
  contradicted by `main()` `0x19830`: `CClimateHMIMain` (and therefore
  `initializeStatuslineAdaptorService`) is constructed before the event loop, so
  ownership does not depend on the LUC show. LUC still gates the **screen**.
* **D-Bus policy:** the active include dir is `etc/dbus-1/system.d`, which here
  holds only `punch.conf` with `<allow own="*"/>` (`0x…` table above). The climate
  policy file (alias name only) sits in `system.d.closed`, which is *not* included.
  So policy permits owning `com.ovip.hmi.ClimateService`; it is not the gate.
* **Environment:** the lane already launches the app with `HOME=/home/root`,
  `XDG_RUNTIME_DIR=/tmp`, `QT_PLUGIN_PATH=…/AppFwk/Domains…`, `QML2_IMPORT_PATH`,
  `DBUS_SYSTEM_BUS_ADDRESS` (`emulator-rt/guest/nac-tile-apps.sh`, the `busybox env -i`
  block that starts the app), and `/usr` (with the QSF DB) is not tmpfs-overlaid — so
  G3a's preconditions are met.

---

## 3.5 Run-evidence reconciliation (2026-12-06, offline)

The kept climate runs were re-read for this note before changing the harness.
**None of them observed ownership of either name**, so the static contract is
not contradicted — and the causal role of the wrong-name wait in those runs is
not proven either:

| evidence | what it actually shows | what it cannot show |
|---|---|---|
| `evidence/climate-2026-11-28/run5/` | the app registered its 24 sensor ids in one call; ~3526 `setSignals` writes; no launcher report (serial shell starved); frame at timeout is the carousel mirror | whether `com.ovip.hmi.ClimateService` was owned |
| `evidence/climate-2026-11-28/run6/` | same 24-id registration; no stream frames; no `NAC_TILE_*` report (shell stopped consuming `extra.cmd`) | same |
| `evidence/climate-fleet-run7/` | 1500 sensor-plane writes, host-side QEMU termination; the launcher's RAM log was never readable | same; the writer is not attributable to the climate app |
| `evidence/climate-2026-12-06/run8/` (branch `zeron/orch-climate`) | B8 master stall (`NAC_MASTER_START_FAILED`), no launcher trace, no 24-id registration, no frame | same; a B8 boot cannot answer B4 |
| `evidence/climate-2026-12-01/f3-run1/` | master owned; `wait_owner` fast-fail declared the app dead at 60 s because pidof and `/proc/*/comm` missed it, and the report stayed empty | how far the app got after exec |
| `evidence/climate-2026-12-01/f3-run2-attempt3/` | start line delivered, but zero `NAC_TILE_*` output (mangled mailbox / silent launcher) | same |

A grep over the kept evidence finds **no** `com.ovip.hmi.ClimateService`, no
`ClimateDataServiceRegister`/`Interface found`/`DBus service config OK` line,
and no `NAC_TILE_CLIMATE_OWNER` line. Run5/run6 are the only kept runs that
captured the app's own sensor registration, and both lack the launcher report
that would distinguish G3/G6 from the wrong-name wait.

Conclusion for this note: the wrong-name wait is a **real harness contract bug**
(static, §2/§4), but "the app was healthy and owned `ClimateService` in run5/6/7/8"
remains an **inference**. A runtime claim needs the ownership line in §6, not a
later re-reading of these captures.

---

## 4. Why the lane saw "no owner" — the measurement, not the app

`emulator-rt/guest/nac-tile-apps.sh` and `tools/climate_witness.py` waited for
and addressed the impossible name:

* `nac-tile-apps.sh` `show_one()` climate branch — `owner_or_fail climate
  com.ovip.hmi.ClimateHMIService` (both waits) and `show_domain climate
  com.ovip.hmi.ClimateHMIService /OClimateHMIService
  com.ovip.hmi.ClimateHMIService.sltShowClimateScreen int32:0`
* `tools/climate_witness.py` — the same dest in the docstring/contract
* `emulator-rt/guest/nac-home-bar.sh` — `CLIMATE_BUS=com.ovip.hmi.ClimateHMIService`

With the correct contract the wait is on `com.ovip.hmi.ClimateService`, and the
show call is `--dest=com.ovip.hmi.ClimateService` with the **unchanged** path
`/OClimateHMIService` and **unchanged** interface
`com.ovip.hmi.ClimateHMIService` (that is exactly what
`libClimateHMIServiceBrokerLib.so` does, §2). That is now what all three files
do (§5).

**Inference (no-claim):** this alone probably explains run5/6/7 and
`climate-2026-12-01/f3-run1` (`NAC_TILE_APP_TIMEOUT` / `NAC_TILE_APP_DIED` /
`NAC_TILE_APP_NO_OWNER`): the app can be healthy and registered as
`com.ovip.hmi.ClimateService` while every probe looked at a name nobody owns. It
cannot be promoted to a proven cause without one runtime observation (§6),
because G3/G6 could also be firing — and the kept runs never printed the
ownership line at all (§3.5).

---

## 5. Verdict — minimal emulator-side change (implemented 2026-12-06)

**Guest harness text only; no telecoding, no firmware/QML/binary edit, no RCT key.**
The app needs nothing to own the name beyond what the shipped code already does —
the name it owns is `com.ovip.hmi.ClimateService`.

Implemented on branch `zeron/orch-wave-climate-impl` (offline; no QEMU run):

1. `emulator-rt/guest/nac-tile-apps.sh` `climate` branch: waits on
   `com.ovip.hmi.ClimateService` (`owner_or_fail`, both occurrences) and sends the
   show call to `--dest=com.ovip.hmi.ClimateService` with the unchanged
   `/OClimateHMIService com.ovip.hmi.ClimateHMIService.sltShowClimateScreen`.
   `CLIMATE_SERVICE` / `CLIMATE_ALIAS` / `CLIMATE_PATH` are named once at the top
   of the file.
2. Same file, `climate_report`: probes **both** names, prints
   `NAC_TILE_CLIMATE_BUS expected=… alias=… path=… iface=…`, one
   `NAC_TILE_CLIMATE_OWNER name=… owned=0|1` per name, the owner pid, the real
   introspection (only when the expected name is owned), and the app's CLHM
   ownership-step lines. It writes to stdout **and** `/dev/console` (`cprint`), so
   the RAM-log redirection the witness uses can no longer hide the verdict.
   `NAC_TILE_START_BEGIN`, `APP_LAUNCH`, `APP_SHOW`, `APP_NO_OWNER/DIED/TIMEOUT`,
   `LUC_ARM`, `PRE_MASTER_WAIT` and `PRELAND_DEADLINE` are mirrored to the console
   for the same reason (run8's silent launcher).
3. `tools/climate_witness.py`: corrected contract in the docstring; saves
   `climate-service-<tag>.txt` and prints
   `CLIMATE SERVICE tag=… expected=… owned_expected=… owned_alias=…`; detects a
   B8 master stall (`NAC_MASTER_START_FAILED`) as a labelled no-claim and aborts
   early instead of burning the slot; re-delivers one short labelled start
   (`NAC_DIAG_RESTART`) if no `NAC_TILE_START_BEGIN` appears within 90 s.
4. `emulator-rt/guest/nac-home-bar.sh` + `tools/home_bar.py`: the AC button waits
   on and addresses `com.ovip.hmi.ClimateService`, keeping
   `com.ovip.hmi.ClimateHMIService` only as the interface method prefix.
5. Offline tests: `tests/test_climate_contract.py`,
   `tests/test_climate_run7.py`, `tests/test_climate_service_contract.py`
   (drives the real launcher functions against a `dbus-send` fixture and checks
   the destination/path/interface), `tests/test_home_bar.py`,
   `tests/test_home_bar_witness.py`.

Nothing here is a data fixture the app consumes; it is the *address* of the shipped
service. The AC screen itself still needs `featurePresence`/sensor values
(`notes/climate-feature-presence-2026-11-29.md`), which is a separate, already
planned measurement. The vehicle mock already serves the sensor plane through the
same `com.contiautomotive.sensor` interfaces; its `NAC_MOCK_VEHICLE_TAGIDS=1`
mode is the opt-in data fixture used to map ids to names, not to fake a screen.

---

## 6. What static analysis cannot decide (no-claim) + next observation

No-claim: **which** of G3/G3a-c/G6 stops the chain in the lane today. No kept run
has printed either ownership answer, so the static contract is the only evidence
for the wrong-name diagnosis; §3.5 lists what each capture can and cannot show.

**Precondition (B8):** the boot must own `org.ovip.uifwk`. A boot with
`NAC_MASTER_START_FAILED` is a labelled no-claim, not a B4 result; the witness now
aborts it early as `CLIMATE MASTER_STALL`.

**Single next observation (B4):** rebuild the guest payload (the launcher text
changed), then one gated `climate_witness.py` run and read the guest report it now
prints to the console:

```sh
# payload must contain the corrected launcher (this branch)
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py

# one QEMU through the gate; slot 1 keeps the 5555/5562 window
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_SMP=1 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-12-06/b4-run1 --secs 900 \
  --luc-unit ovip-sys-veh-climate

# required markers, in order
grep -aE 'NAC_MASTER_START_FAILED|NAC_RT_COMBINED_CAROUSEL_READY|NAC_TILE_START_BEGIN tile=climate|NAC_TILE_APP_LAUNCH tile=climate|NAC_TILE_CLIMATE_BUS|NAC_TILE_CLIMATE_OWNER|NAC_TILE_APP_SHOW tile=climate' \
  evidence/climate-2026-12-06/b4-run1/console-exit.log

# the app's own ownership-step lines (the report already includes them)
grep -aE 'Interface found|accessGranted|invoking method createAdaptor|m_pClimateAdaptorPlugin is NULL|m_ServiceDbusServer is null|m_pServiceImpl is NULL|Service was registered over systemBus|DBus service config OK' \
  evidence/climate-2026-12-06/b4-run1/climate-report-*.txt
```

Note the show call's interface argument is still
`com.ovip.hmi.ClimateHMIService.sltShowClimateScreen`; only the destination is
`com.ovip.hmi.ClimateService`.

Decision table:

| read-out | verdict |
|---|---|
| `owned_expected=1`, introspect lists `sltShowClimateScreen`, `DBus service config OK` present | ownership is fine; B4 was a name-contract error → close B4, keep G4 for the screen. The frame must still differ from the HMI/carousel mirror before any AC-screen claim |
| `owned_expected=0`, `owned_alias=0`, no CLHM lines at all, `NAC_MOCK_VEHICLE_REGISTER n=24` present | the app ran but never constructed the adaptor (G0-class / QSF); read the app log head before calling it a service-name issue |
| `owned_expected=0` + `m_pClimateAdaptorPlugin is NULL` | G3/G3a — QSF lookup; then check `QT_PLUGIN_PATH`, DB readability, `loadInterface` dlopen error |
| `owned_expected=0` + `invoking method createAdaptor` but no `DBus service config OK` | G6 — `registerService` rejected/failed; capture the `QDBusConnection` warning |
| `NAC_MASTER_START_FAILED` / `CLIMATE MASTER_STALL` | B8 host-state no-claim; retry, never count as B4 |

A frame that equals the HMI frame is the app bridge mirroring the carousel, not
the AC screen; it does not satisfy G4 even if every ownership marker above is
green.

---

## 7. Reproduce (offline, no QEMU)

```sh
FW=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
shasum -a 256 "$FW"/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication \
  "$FW"/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so \
  "$FW"/usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0

# names and call sites
objdump -T "$FW"/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so | grep -i registerService
objdump -d --no-show-raw-insn "$FW"/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so \
  | sed -n '/ClimateHMIServiceStub13createAdaptor/,/^$/p'
objdump -d --no-show-raw-insn "$FW"/usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0 \
  | sed -n '/ClimateDataServiceRegister15registerService/,/^$/p'

# strings with offsets (VMA = offset + 0x378b0000 for libClimateHMILib)
strings -t x "$FW"/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so | grep -E 'OClimate|ClimateService'
strings -t x "$FW"/usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0 | grep -E 'ClimateHMIServiceAdaptor|createAdaptor|accessGranted|ServiceDbusServer'
```

Host tool used: Apple `llvm-objdump` 21.0.0 (ELF32 little-endian ARM, ARM mode).
