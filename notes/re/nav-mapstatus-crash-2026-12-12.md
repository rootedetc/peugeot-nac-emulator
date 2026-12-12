# `requestMapVisibilityStatus+0xc8`: the null is the `IMapUpdateMapUpdate` service-client interface

Date: 2026-12-12 · Lane: static RE, read-only analysis of the shipped binaries
(no QEMU, no `prepare_rt`, no byte edits). Complements
`notes/re/nav-post-fdwatch-2026-12-12.md` §4 ("name the dereferenced object").

**TL;DR.** The faulting load at `+0xc8` dereferences `this->[0xc]` of
`CMapUpdateController` — the `IMapUpdateMapUpdate&` stored by the constructor —
which is **null** because `NavigationAppLogicBuilder::getGeniviMapUpdate()`
returned null. That getter is `GenericServiceClient::getInterface()` on the
map-update service client (`builder+296`), whose interface is only created when
`ServiceClient::connectToService` finds and loads the Qt Service Framework
interface `com.genivi.afw.MapUpdate.MapUpdate` — the in-process proxy for the
**`com.tomtom.mapupdate.MapUpdate`** D-Bus service at `/com/tomtom/mapupdate`,
owned on the car by GenKit (`genkit.service`, never reaches name request in the
emulator lane). The stock build's own assert (`getGeniviMapUpdate != NULL`) is
non-fatal, so the null flows into the controller and detonates at the first
virtual call. Fix is emulator-side: own the bus name and/or make the QtSF
interface load succeed — zero shipped-byte edits.

## 1. Artifacts pinned (read-only)

| role | path | SHA-256 |
|---|---|---|
| logic lib (crash site) | `usr/lib/ovip/Nav/libNavigationAppLogicLib.so.1.0.0` | `656c5469…f31fb` (full: `656c54691cf840ab43aa67b01378dd50108bc83565bac09a068d4d6c5c1f31fb`) — matches the sha the post-FDWatch note pinned |
| map-update QtSF plugin | `usr/lib/ovip/AppFwk/Domains/libMapUpdateServicePlugin.so.1.0.0` | `3c6755f4f89c9747ce577b945f1dbe04600641e486d2ad56a0f42e07b643ea74` |
| service-client base | `usr/lib/ovip/Conn/libServiceClient.so.1.0.0` | (not re-pinned; functions cited by vaddr) |
| AppFwk ServiceManager | `usr/lib/ovip/AppFwk/Core/libAfwServiceMgt.so.1.0.0` | (not re-pinned; functions cited by vaddr) |
| QtSF registration | `usr/share/ovip/AppFwk/Nav/MapUpdateService.xml` + `usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` | shipped db contains the `MapUpdateService` / `com.genivi.afw.MapUpdate.MapUpdate` entry (verified by sqlite strings) |
| D-Bus activation | `usr/share/dbus-1/system-services/com.tomtom.mapupdate.MapUpdate.service` | `Name=com.tomtom.mapupdate.MapUpdate`, `SystemdService=genkit.service` |

All vaddrs below are file vaddrs of the stripped lib (`nm -D` addresses; the
runtime base was never printed by the crash handler, but `pc=0x38c2986c`
matches `symbol+0xc8` exactly, confirming base `0x0`-relative identity used by
the shipped handler's symbolizer).

## 2. The crash site (exact instructions)

`objdump -d` around `_ZN20CMapUpdateController26requestMapVisibilityStatusEv`
(`0x38c297a4`):

```
38c29858: cmp  r1, #0                     ; QDebug stream enabled?
38c2985c: bne  +0x118                     ; -> QTextStream::operator<<(char)
38c29860: mov  r0, sp
38c29864: bl   0x386bf9f0 <QDebug::~QDebug@plt>     ; <-- LR origin (crash LR = QDebugD1Ev+0x64)
38c29868: ldr  r0, [r8, #0xc]             ; r0 = this->[0xc]   (r8 = this)
38c2986c: ldr  r8, [r0]                   ; <-- FAULT: SIGSEGV fault=0, r0==NULL
38c29870: ldr  r12, [r8, #0x44]            ; vtable slot 0x44 of the object
38c29874: blx  r12                        ; virtual call: proxy->requestMapVisibilityStatus()
```

- The function first logs its own entry (`QMessageLogger(...).debug() <<
  QString::fromUtf8("ual void CMapUpdateController::requestMapVisibilityStatus()",
  63)`, string at `0x38f25318`) — the `QDebug` dtor at `0x38c29864` is the last
  call before the fault, which is exactly why the shipped handler reports
  `NAC_RT_CRASH_LR sym=_ZN6QDebugD1Ev+0x64`. The crash is **not** inside the
  logging path; the log merely set the LR.
- `fault=00000000` + `ldr r8,[r0]` ⇒ the dereferenced null is `this->[0xc]`
  itself.

## 3. What `this->[0xc]` is (constructor + call chain)

1. `CMapUpdateController::CMapUpdateController(IMapUpdateMapUpdate&)`
   (`0x38c2a1c8`) stores the constructor argument at `this+0xc`:
   `0x38c2a238: str r6, [r5, #0xc]` (r6 = the `IMapUpdateMapUpdate&`).
2. The only in-lib construction is in `CGeniviAbstractions::initialise()`
   (`0x38b042ac`), at `0x38b044a8–0x38b044c8`:
   ```
   38b044a8: ldr  r1, [r0]            ; vtable of IControllerContainer
   38b044ac: ldr  r8, [r1, #0x94]     ; slot +0x94
   38b044b0: blx  r8                  ; -> IMapUpdateMapUpdate*  (r10 = result)
   38b044c0: mov  r1, r10
   38b044c8: bl   CMapUpdateController::CMapUpdateController(IMapUpdateMapUpdate&)@plt
   ```
3. `IControllerContainer` here is `NavigationAppLogicBuilder` itself
   (its `C2Ev` at `0x389018f4` constructs `CGeniviAbstractions(*this)`).
   Builder vtable `_ZTV25NavigationAppLogicBuilder` = `0x390471c0`; entry at
   `0x3904725c` (offset `+0x94`) = `_ZNK25NavigationAppLogicBuilder18getGeniviMapUpdateEv`
   (`0x388f6408`). Neighbouring slots decode the same way (`+0x90`
   `getGeniviMapInfo`, `+0xcc` `getApplicationSettings`), so the slot→getter
   mapping is unambiguous.
4. `getGeniviMapUpdate()` (`0x388f6408`):
   ```
   388f6418: add  r5, r0, #296        ; the GenericServiceClient member at builder+296
   388f6430: bl   GenericServiceClient::getInterface()@plt
   ...
   388f6468: adds r0, r0, #0 ; movne r0, #1
   388f6470: bl   NNavApp::NAppUtils::HandleAssert(bool, char const*, ...)@plt
   388f6490: b    GenericServiceClient::getInterface()@plt   ; returns the (null) interface anyway
   ```
   The assert message is literal: `In function %s, file %s +%d, the following
   assert failed: %s` / `getGeniviMapUpdate` / `!= NULL` (strings decoded from
   the literal pool). In the emulator lane `HandleAssert` returns without
   aborting (the run continued all the way to the +0xc8 fault), so the null
   interface is returned and stored by the ctor.

## 4. Why the interface is null: the QtSF dependency chain

`ServiceClient` (`libServiceClient.so.1`) is a Qt Service Framework client:

- `ServiceClient::getInterface()` (`0x37af3220`) = `return priv->iface`
  (`[this+8] → [priv+0x20]`; `ServiceClientPriv` ctor nulls it at `0x37af331c`).
- `ServiceClient::connectToService(QString, QString, int, int, bool)`
  (`0x37af4ad0` → priv `0x37af39ec`) does:
  `ServiceManager::findInterfaces(QServiceFilter)` (`libAfwServiceMgt.so.1`,
  `0x36c566b4`) → if a descriptor is found, `loadInterface(descriptor)`
  (`0x37af4278` → `ServiceManager::loadInterface` `0x36c55bb8` →
  `checkAccess` gate + `QServiceManager::loadInterface`) which **loads
  `libMapUpdateServicePlugin.so` in-process** and instantiates the wrapper; if
  nothing found, it only installs a `ServiceWatcher` and emits
  `sgnInterfaceChanged` later — `iface` stays null until then.
- `ServiceManager::loadInterface` additionally passes
  `ServiceManager::checkAccess(QServiceInterfaceDescriptor)` (`0x36c55834`) —
  an AppFwk access gate (descriptor attribute → `QMetaObject::indexOfClassInfo`
  capability match) before the QtSF load.
- The map-update client at `builder+296` is connected by
  `NavigationAppLogicBuilder::loadMapUpdateServiceInterfaces()` (`0x388fd83c`),
  called unconditionally from `loadInterfaces()` (`0x388fdcd4`):
  `connectToService(<name>, <path>, toInt(...), toInt(...), true)` with the
  strings/ints from the builder's runtime config table (`.bss`, filled at
  runtime — not statically decodable).
- The registered interface (shipped `MapUpdateService.xml`, mirrored in
  `QtServiceFramework_5.5_system.db`):
  - service: `MapUpdateService`, plugin
    `/usr/lib/ovip/AppFwk/Domains/libMapUpdateServicePlugin.so`
  - interface: **`com.genivi.afw.MapUpdate.MapUpdate`** (v1.1),
    `servicetype=system`, `bustype=dbus_system`,
    `busname=`**`com.tomtom.mapupdate.MapUpdate`**
  - object path: **`/com/tomtom/mapupdate`** (plugin string)
- On the car the bus name is owned by **GenKit** (`genkit.service`, unit
  requires/after `navkit.service`; activation file `Exec=/bin/false` +
  `SystemdService=genkit.service`). In the emulator lane GenKit starts but never
  requests its names (`notes/re/navigationcore-interfaces.md` B3) — the
  same gap, one interface family over.

So the chain is:

`com.tomtom.mapupdate.MapUpdate` not owned / QtSF interface not loaded →
`GenericServiceClient::getInterface()==null` → non-fatal assert ignored →
`CMapUpdateController` ctor stores null at `this+0xc` →
`requestMapVisibilityStatus` logs its entry, then
`ldr r0,[r8,#0xc]; ldr r8,[r0]` → `SIGSEGV fault=0` at `+0xc8`.

(The proxy's method is confirmed by the plugin's watcher class
`mapupdate::mapupdate::CWatcherFor_RequestMapVisibilityStatus` and the vtable
slot `+0x44` indirect call; the reply slot is
`CMapUpdateController::sltMapVisibilityStatus(bool)` at `0x38c29b94`.)

## 5. Concrete next fix (emulator-side only, no shipped-byte edits)

In fidelity order, all inside the existing emulator-rt fixture patterns:

1. **Own the name** (same pattern as `nac_navcore_mock.c`, which already owns
   the `org.genivi.navigationcore.*` names data-only): a small
   `nac_mapupdate_mock` provider (or an extra entry in the navcore mock's name
   table) that requests **`com.tomtom.mapupdate.MapUpdate`** on the system bus
   and answers at **`/com/tomtom/mapupdate`**. Minimum viable method table:
   `RequestMapVisibilityStatus` (reply feeds
   `sltMapVisibilityStatus(bool)`), plus the sibling members the controller
   calls elsewhere (`RequestUpdatesList`/`GetAvailableUpdates`,
   `RequestRegionSelectionStatus`, `RequestRegionSelectionDetails`,
   `Install`) — log every call (`NAC_MAPUPDATE_CALL`) like the navcore mock
   does and extend from what NavigationApp actually sends. Data only; no
   pixels.
2. **If `getInterface()` is still null with the name owned**, the failing gate
   is upstream in `ServiceClient::connectToService`:
   (a) `ServiceManager::findInterfaces` returning empty — probe whether the
   guest resolves `/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` (the
   QtSF db path comes from Qt's build-time sysconfdir via
   `DatabaseManager::initDbPath` + `QSettings(SystemScope)`, not from env, so
   the `env -i` tile launches should *not* matter — verify with an
   `strace`/open-log or a `ls` from inside the guest);
   (b) `ServiceManager::checkAccess` denying (AppFwk class-info capability
   match) — capture the lib's own DLT/log lines
   (`ServiceClient::connectToService: srv:`/`alive:`) by routing the app's
   logger output into the captured logs (the current run logs contain none).
   Both probes are passive/log-only.
3. **Verify**: with the interface non-null, `getGeniviMapUpdate` stops asserting
   and `requestMapVisibilityStatus+0xc8` executes the virtual call against the
   proxy instead of faulting; the expected witness is no
   `NAC_RT_CRASH … requestMapVisibilityStatus+0xc8` and NavigationApp
   progressing past the map-viewer stage toward bus ownership (the stage
   `nav.log` shows it dying before).

Not levers (unchanged): shipped-byte edits; PCL seeding; owner-map staging.
This crash is independent of the NavKitApp fixture (`nav-post-fdwatch-2026-12-12`
§2 falsified that causality), and independent of map content at the call site —
the dereferenced value is a service-client interface, not map data.

## Observations vs inferences

- Observed (static): all instructions/vaddrs/symbols/strings quoted above, read
  from the pinned binaries with `nm -D`/`objdump -d`/literal-pool decoding;
  the QtSF db registration rows and `MapUpdateService.xml` contents; the
  D-Bus activation file.
- Observed (dynamic, prior runs): `NAC_RT_CRASH … pc=38c2986c …
  requestMapVisibilityStatus+0xc8 fault=00000000` and the `QDebugD1Ev` LR
  (`evidence/nav-astra-fdwatch-2026-12-12-slot8/`,
  `notes/w5-nav-fallback-2026-12-09.md` run 6c — same PC).
- Inferred: that `HandleAssert` is non-fatal in the emulator lane (the run
  reached the +0xc8 fault, so the assert did not abort); that the emulator
  rootfs still serves the shipped QtSF db (same rootfs image; not verified
  inside the guest this session).
- Unknown: which of the three upstream gates (bus-name absence, findInterfaces
  empty, checkAccess deny) fires first in the emulator — §5.2's probes decide
  that; and whether `loadMapUpdateServiceInterfaces`' config table (runtime
  `.bss`) carries the same literal service/interface strings (the XML/db
  registration says it must).

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
