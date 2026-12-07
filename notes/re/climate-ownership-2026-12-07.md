# Climate (G4) — owner of `com.ovip.hmi.ClimateService`, the QML binding surface, and the mock-provider contract

**Lane:** `zeron/fleet-re-climate` (worktree
`/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-re-climate`,
branch `zeron/fleet-re-climate`).
**Mode:** OFFLINE static RE only. **No QEMU was run** (runtime slots are owned by
the lead); no gate lock, no `prepare_rt` build, no firmware/QML/binary edit — the
firmware trees were opened read-only.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Every runtime-dependent statement below is
marked **no-claim**; nothing here is a frame, a D-Bus reply or a render.

**Firmware root (all pins):**
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (rootfs) and
`firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui` (the UI partition that
ships the QML). Read-only.
**Disassembler:** repo-local `tools/armdis.py` (no capstone/pyelftools on this
host; `llvm-objdump` is absent). **REA MCP:** not used for this note — the
Ghidra provider on this host is 12.1.4 while REA requires ≥12.2, so no REA
evidence ids exist beyond artifact binding; the fallback allowed by
`GOALS.md` §5.6 (artifact SHA-256 + function addresses) is what is used.

**Supersedes/extends:** `notes/re/climate-service-ownership-2026-12-06.md`
(contract + guard table, still correct) and
`notes/re/climate-ownership-plan-2026-12-07.md` (consolidated verdict, U1–U3).
**Corrections carried in:** `re-2026-11-28.md` §C.1 and
`data-providers-2026-11-28.md` §C.1 say the show name is
`com.ovip.hmi.ClimateHMIService`; that is the **interface** name and a D-Bus
activation alias. The **owned bus name is `com.ovip.hmi.ClimateService`** —
re-verified independently below (§1.2, §1.3).

---

## 0. Verdict (read this if you read nothing else)

| question | answer | confidence |
|---|---|---|
| **1. Which process must own `com.ovip.hmi.ClimateService`?** | The shipped **`ClimateApplication`** (`/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication`, started by the shipped unit `ovip-sys-veh-climate.service`), through `libClimateHMIServiceAdaptor.so`'s `ClimateHMIServiceStub::createAdaptor` — the only `registerService` caller in the whole climate stack. | **static, proven** (§1) |
| **1b. Why doesn't it, today?** | **Not a policy and not a name problem.** Ownership is attempted unconditionally at `main()` → `CClimateHMIMain` ctor, *before* the Qt event loop and *before* any LUC show. The name is allowed by policy (`punch.conf` `<allow own="*"/>`, and the lane's bus is a `dbus-daemon --session` that loads no `system.d` policy at all). The gates that can actually stop it are **local**: the QSF lookup `getLocalServiceInterface("ClimateHMIServiceAdaptor","continental.services.IClimateHMIServiceAdaptor")` → `loadInterface` dlopen of the adaptor plugin (G3), and `registerService` returning false (G6). **Which one fires in the emulator lane is NOT OBSERVED — no kept run has ever printed an ownership line** (§1.7, §6 U1). | **static proven / runtime no-claim** |
| **2. What does the shipped climate QML bind to?** | Two distinct surfaces: **(a)** the status-line group QML (`ClimateGroup` — in-process QML type from `libClimateApplicationGroupPlugin.so`), driven by the **id-based sensor plane**; **(b)** the full-screen panel QML (`ClimateApi` — in-process QML type from `libdeclarative_climateapiplugin.so`), 26 `ClimateApi` properties + a 21-flag `featurePresence` block, all fed from the same plane through the BL adaptors. Full property lists and QML line pins in §2. | **static, proven** (§2) |
| **3. What is the mock-provider contract?** | **One** provider is needed and it already exists: the sensor plane (`com.contiautomotive.sensor` / `com.contiautomotive.sensorserver` + the peer socket). The 24 ids the app registers are known from a kept run; `nac_mock_vehicle.c` already serves that plane. The missing piece is **24 named climate values + the CFG side of the plane**, not a new D-Bus service. Full spec in §3. | **static + run-id list proven; per-id value semantics partly no-claim** (§3.4) |

**The single most useful actionable fact:** the D-Bus interface on
`/OClimateHMIService` carries **no climate data at all** (§1.4). Its only
data-bearing member is `getStructuredata() → (bbbbssssssssssssssssssssbii)`,
which is the *status-line* structure. Temperature, fan speed, A/C state and the
presence flags travel on the **sensor plane by integer id**, not on D-Bus. A
mock that only owns `com.ovip.hmi.ClimateService` will produce an AC screen with
zero values — that is the trap this note exists to close.

---

## 1. Question 1 — owner of `com.ovip.hmi.ClimateService`

### 1.1 Artifact pins (sha256)

| artifact | sha256 |
|---|---|
| `usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication` | `c53c7bce6ebc17bac05bf7fdc02b24d723f930db69e3b29ee8f6ed467d813780` |
| `usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so` | `9aa05d6c4112f98532f936e64a0f3408ca90d4a560118718963b4d067bc97942` |
| `usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0` | `af55c63b26a11852a126c8d99c8f61fc8998a67efa84a85278ed8d6e5f3099ce` |
| `usr/lib/libclimateapi.so.1.0.0` | `1bf64ed1651490db6f1bb8c04ff82ea30b5db4ff302a53d0cd78ec607723fd51` |
| `usr/lib/qt5/qml/ClimateApi/libdeclarative_climateapiplugin.so.1.0.0` | `6009fd4ec008a258ab6b67219eb474c92305ae8d0559b541ef371ba707e03b51` |
| `usr/lib/ovip/GroupsPlugins/libClimateApplicationGroupPlugin.so` | `f5d3f50f13de6f61564c6cbe02f3dc17d5a39e2faa5f2a23f23cc5f0745df690` |
| `usr/lib/ovip/Vehicle/libClimateFunctionLib.so.1.0.0` | `cb446e98365c0ccde89ce56ca2b1ab77e510195c831c38e39005860887869a2d` |
| `usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db` (SQLite) | `6aa34532c5dc7885c3e4cfadca30ecdb4a29020ade9bd1e1316d5395e4c5ad42` |
| `usr/share/dbus-1/system-services/com.ovip.interHMI.Communication.ClimateHMI.service` | `8b57e4da388b3befac17c03a769dd6bcecced82b82533b610fdab076c41d5156` |
| `etc/dbus-1/system.d/punch.conf` | `1298651f714359c19c922ee062836995c60afd06d3b59715122c83b444803f59` |
| `etc/systemd/system/ovip-sys-veh-climate.service` | `24c0c8fb4299afdce8278e72933d9d769ec31d5eef5c230f260933a647fd9de6` |

Address bases: `libClimateHMIServiceAdaptor.so` and
`libClimateApplicationGroupPlugin.so` are linked at VMA == file offset;
`libClimateHMILib.so.1.0.0` and `libclimateapi.so.1.0.0` are linked high
(`libClimateHMILib` at `0x378b0000`; `libclimateapi` at `0x37857000`), so for
those two file offset = VMA − base. Addresses below are the ELF VMAs as printed
by `tools/armdis.py`.

### 1.2 The shipped unit names the process — and only that process

`etc/systemd/system/ovip-sys-veh-climate.service`:

```
ExecStart=/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication -platform wayland
Type=notify
Requires=wayland.service
After=wayland.service
[Service] User=stdOVIPuser  Group=root  SupplementaryGroups=graphic persistency stdOVIP   (restrict.conf)
```

`usr/share/ovip/AppFwk/InstalledApplications/ClimateManifest.xml` binds the app
to that unit: `<ApplicationName>ClimateApp</ApplicationName>`,
`<AppUnitFile>ovip-sys-veh-climate.service</AppUnitFile>`,
`<StartMode>autostart</StartMode>`, `<LastContextStart>yes</LastContextStart>`.
`LastContextStart=yes` is why the master re-arms it as a LUC app (§1.6).

No other shipped unit or binary starts `ClimateApplication`. The **D-Bus
activation files are aliases, not owners**:

* `com.ovip.interHMI.Communication.ClimateHMI.service` →
  `Name=com.ovip.hmi.ClimateHMIService`, `SystemdService=ovip-sys-veh-climate.service`
* `org.vehicle.climate.service` → `Name=org.vehicle.climate`, same systemd unit

Neither declares `com.ovip.hmi.ClimateService`. A client calling the *alias* can
therefore only *start the unit*; the call is not delivered to
`/OClimateHMIService` and the alias name stays unowned — which is exactly the
observation that started B4 on 2026-11-29.

### 1.3 The only `registerService` call site (re-verified)

`ClimateHMIServiceStub::createAdaptor(QObject*)` —
`libClimateHMIServiceAdaptor.so` **`0x6b5c`** (2884 B), dynsym
`_ZN21ClimateHMIServiceStub13createAdaptorEP7QObject`. Independently
re-disassembled for this note:

| VMA | instruction | meaning |
|---|---|---|
| `0x6b80` | `cmp r0,#0` on `[this+8]` | idempotence: second call returns the existing adaptor |
| `0x6bb0` | `bl 0x4498` | `QDBusConnection::systemBus()` |
| `0x6bb4/0x6bb8/0x6bc0` | literal `0x4b94`, `mov r1,#19`, `bl 0x439c` | `QString::fromAscii(pc+0x4b94, 19)` = **`/OClimateHMIService`** |
| `0x6bdc` | `bl 0x4450` | `registerObject(path, parent, flags=1)` (`mov r3,#1` at `0x6bcc`) |
| `0x6d58/0x6d5c/0x6d60/0x6d64` | literal `0x4a34`, `mov r1,#0x1b` (27), `bl 0x439c` | `QString::fromAscii(…, 27)` = **`com.ovip.hmi.ClimateService`** |
| **`0x6d74`** | `bl 0x45c4` | **`QDBusConnection::registerService("com.ovip.hmi.ClimateService")`** |
| `0x6d98/0x6d9c` | `cmp r11,#0` branch | success vs failure |
| `0x6da0/0x6da4` | `bl 0x4378` then `b 0x6b90` | on failure: destroy the connection and **return `[this+8]` = NULL** (no adaptor, no object) |

Failure ⇒ `createAdaptor` returns null; the caller (`ClimateDataServiceRegister`)
does not check the return (G4 in the 12-06 guard table).

**Static re-confirmation of the 30-byte name having no code reference:** the
interface string `com.ovip.hmi.ClimateHMIService` appears only inside the
embedded introspection XML at file offset `0xbb15` (3452 bytes) — no
`add rX,pc,rX` literal in `.text` resolves to it. Its sibling object path
`/OClimateHMIService` and the owned name are the only two literals in the stub.

### 1.4 The complete interface contract on `/OClimateHMIService`

Extracted verbatim from the embedded XML at `0xbb15`:

```
interface com.ovip.hmi.ClimateHMIService
  signals
    sgnClimateDataNotification(i id, s value)
    sgnClimateProgrammingFeaturePresenceChanged(b featurePresence)
    sgnClimateProgrammingStatusChanged(b status)
    sgnClimateProgrammingConfirmation()
    sgnProgramValuesChanged()
    sgnClimateProgrammingStateChanged((iiiii) state)      [ClimateProgrammingState]
    sgnClimateProgrammingTimersChanged((iiii) timers)     [ClimateProgrammingTimers]
    sgnProgramPresenceChanged(i id, b presence)
  methods
    sltShowClimateScreen(i purpose)                       NoReply   <-- the tile show call
    climateProgrammingRestore()                            NoReply
    requestClimateProgrammingFeaturePresence()             NoReply
    getClimPrecondVariant() -> i climPrecondVariant
    requestClimateProgrammingStatus()                      NoReply
    getStructuredata() -> (bbbbssssssssssssssssssssbii) datastructure  [climateStatusline]
    scheduleProgram(i programId, (ii) program)             NoReply   [ProgramPreset]
    toggleProgram(i programId, i programState)
    deleteProgram(i programId)
    climateProgrammingSave((iiiii) state, (iiii) timers)   NoReply
    programPresence(i id) -> b presence
    updateProgramPresence(i id, b presence)
```

Second interface on the same object: `continental.services.IClimateHMIServiceAdaptor`
(same XML).

**Interpretation (labelled inference from the type list):**
`getStructuredata`'s 22×`s` + `b` + `ii` matches the *status-line* struct
(`CClimateDefinitions::StatuslineStruct` in the 2026-11-29 note: temperature
strings, presence byte, level ints). So the D-Bus surface is a **status-line /
programming** API. **No member of this interface carries the panel's
temperature, fan speed or A/C state.** Those arrive on the sensor plane (§3).

### 1.5 Ownership happens at process startup, before any show

`ClimateApplication::main` (ELF32 ARM, `.text` `0x196e0`+`0x85bb8`):

```
0x197b4  cmp r6,#0        ; app-logic object null check
0x197c0  cmp r5,#0        ; worker QThread null check
0x19820  bl 0x19068       ; operator new (CClimateHMIMain)
0x19830  bl 0x19548       ; CClimateHMIMain::CClimateHMIMain(SClimateAppLogicIF&, HmiAfwkBase&)
0x19898  bl 0x19170       ; QGuiApplication::exec()   <-- event loop only after this
```

The ctor chain is the one pinned on 2026-12-06 and not contradicted by any
evidence since:

```
CClimateHMIMain ctor            libClimateHMILib 0x378d73a0
 └ initializeStatuslineAdaptorService()   0x378d6f30   (only call site, at 0x378d7954)
    ├ new ClimateDataServiceRegister(+0x14c, this)      0x378d720c
    └ m_ServiceRegister->registerService()              0x378d7098 -> 0x378d70a4
       ClimateDataServiceRegister::registerService()    0x378d3ac8
        ├ guard [this+0xc]==0          0x378d3b68   -> "m_pServiceImpl is NULL"        (G2)
        ├ getLocalServiceInterface("ClimateHMIServiceAdaptor",
        │        "continental.services.IClimateHMIServiceAdaptor")   0x378d3bd8
        │   └ QServiceManager::findInterfaces   0x378d3594
        │     QServiceManager::loadInterface    0x378d3878  (dlopen of the adaptor .so)
        │   guard null -> 0x378d3c3c/0x378d3c44 -> "m_pClimateAdaptorPlugin is NULL,
        │                                          AdaptorPlugin not initialized"      (G3)
        └ invokeMethod(stub,"createAdaptor",QObject*,&m_pServiceImpl)  0x378d3ddc   (G4)
           └ ClimateHMIServiceStub::createAdaptor                 adaptor 0x6b5c
```

**Consequence for G4:** ownership does **not** depend on the LUC show, on
telecoding, on `featurePresence`, or on the master's ordering. LUC gates the
*screen*; `registerService` gates the *name*. They are independent failures and
must be read separately in any run.

### 1.6 Why the emulator can and cannot be blamed for a missing owner

Checked and **excluded** as causes (each with its evidence):

| candidate | verdict | why |
|---|---|---|
| D-Bus policy rejects the name | **excluded** | Active include dir `etc/dbus-1/system.d/` contains only `punch.conf` (`1298651f…`): `<policy context="default"><allow own="*"/>…`. The climate `.conf` sits in `system.d.closed/` (not included) and only names the *alias*. |
| The lane's bus honours `system.d` at all | **excluded, and stronger** | `emulator-rt/guest/hmi-start.sh:189` starts `dbus-daemon --session --fork --address="$DBUS_SYSTEM_BUS_ADDRESS"` — a **session** bus with no `--config-file`. Session policy files are not read from `/etc/dbus-1/system.d`, and permissive default ownership applies. Policy cannot be the gate in the lane. |
| app runs as a different user than the unit | **excluded** | The unit says `User=stdOVIPuser`, but the lane runs the whole HMI stack as root via `busybox env -i` (`emulator-rt/guest/nac-tile-apps.sh` climate launch block). With `<allow own="*"/>` and a session bus, user identity is not a gate. |
| QSF DB missing/unreadable | **excluded statically** | `QtServiceFramework_5.5_system.db` (`6aa34532…`) contains `Service`=`ClimateHMIServiceAdaptor` → `libClimateHMIServiceAdaptor.so`, and `Interface` `{7c4db3ae-…}` = `continental.services.IClimateHMIServiceAdaptor` v1.1. `/usr` is not tmpfs-overlaid in the lane. |
| `QT_PLUGIN_PATH` lacks the Domains dir | **excluded statically** | The climate launch sets `QT_PLUGIN_PATH=$qtp:/usr/lib/qt5/plugins` where `qtp` includes `/usr/lib/ovip/AppFwk/Domains`. |
| client-side proxy name | **excluded** | QSF rows for `ClimateHMIService` carry `c_busname = com.ovip.hmi.ClimateService`, `c_bustype = dbus_system`, matching the adaptor. |
| registration deferred to LUC/domain show | **excluded** | §1.5: main() → ctor → registerService, before `exec()`. |

**What is left as the plausible runtime cause (no-claim):** G3 (QSF
`loadInterface`/`dlopen` of `libClimateHMIServiceAdaptor.so` fails inside the
app process) or G6 (`registerService` returns false). Static analysis cannot
distinguish them, and **no kept evidence contains an ownership line** — verified:

```
$ grep -rah 'NAC_TILE_CLIMATE_OWNER|NAC_TILE_CLIMATE_BUS|DBus service config OK|
            Service was registered over systemBus|Interface found|m_pClimateAdaptorPlugin is NULL|
            m_pServiceImpl is NULL' evidence/ | sort | uniq -c
   1 `Interface found … createAdaptor`) or stopped earlier.        <-- a note, not a run line
```

Zero matches from real runs. Any statement of the form "the app does not own
`ClimateService`" is therefore a **harness/measurement statement, not an app
statement** — the pre-2026-12-06 lanes waited on `com.ovip.hmi.ClimateHMIService`,
which no process can ever own, so those runs could not have observed ownership
even if the app had registered correctly (`climate-service-ownership-2026-12-06.md`
§3.5 lists each capture and what it cannot show).

### 1.7 The corrected harness contract (as used by the launcher today)

| item | value |
|---|---|
| **owned name (wait on this)** | `com.ovip.hmi.ClimateService` |
| object path | `/OClimateHMIService` |
| interface for the show method | `com.ovip.hmi.ClimateHMIService` |
| show call | `--dest=com.ovip.hmi.ClimateService /OClimateHMIService com.ovip.hmi.ClimateHMIService.sltShowClimateScreen int32:0` |
| name that is **never** owned | `com.ovip.hmi.ClimateHMIService` (interface + activation alias) |

`emulator-rt/guest/nac-tile-apps.sh` names these once
(`CLIMATE_SERVICE` / `CLIMATE_ALIAS` / `CLIMATE_PATH`) and probes both names in
`climate_report`; `tools/climate_witness.py` and
`emulator-rt/guest/nac-home-bar.sh` use the same. Success log lines the app
itself prints, in order, once the door opens:

```
Interface found …            (libClimateHMILib 0x379060d0)
accessGranted: %1            (0x379060e4)
invoking method createAdaptor of m_pClimateAdaptorPlugin   (0x379060f8)
Service was registered over systemBus      (adaptor 0xb7b8)
DBus service config OK, create adaptor     (adaptor 0xb7e0)
```

---

## 2. Question 2 — exactly what the shipped climate QML binds to

### 2.1 Where the climate QML actually lives

The climate QML is **not** in the rootfs. It ships on the UI partition:

```
firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui/HMIApplications/
  Vehicle/ClimateHMILib/qml/ClimateHMILib/       43 .qml files
```

and the app loads it from `/media/datastore/ui/HMIApplications/Vehicle/ClimateHMILib/qml/ClimateHMILib/`
(that literal path is in `libClimateApplicationGroupPlugin.so`; the second half
of the path, `_Logic.qml` / `_DS.qml` templates, is in
`libClimateHMILib.so.1.0.0`). The launcher sets
`QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave2:/usr/lib/qt5/qml` for climate; note
`/usr/lib/qt5/qml/Wave2` is an **empty directory** in this image and
`/usr/lib/qt5/qml/ClimateGroup` **does not exist** — `ClimateGroup` is not a
QML module on disk, it is registered in-process (see §2.3). Do not chase a
missing `ClimateGroup` module directory; there isn't one on the car either.

QML pins (UI partition, relative to `…/ClimateHMILib/qml/ClimateHMILib/`):

| file | sha256 |
|---|---|
| `CLIMATE_0062SkinLogic.qml` (main panel) | `6f8ad0d1bd575f02268847f6cc552ea9a6106f78111b2824d278c32d31ecced6` |
| `CLIMATE_0062_BottomArea.qml` | `00b2116bf9720e6a7d7f3d1c6e32bdc9d8bbc3c45c6817b0f3514d8689e277bf` |
| `CLIMATE_XXXX_TEMPERATURE.qml` | `7d205ca4ace32bbda5e7a96b1fa13e734b25d751d2714de891acb66649a9ae7d` |
| `CLIMATE_XXXX_AIRFLOW.qml` | `7931e2b9c0240fdc590fc2d9ed17300a430dc317da26f8c4b0b0a82cd0304d53` |
| `CLIMATE_OPTIONS.qml` | `a927124b1e260b7fdf7a5f5be4fbdefc9ac6eaff4d5e1a672e2a3205d3e558bf` |
| `CLIMATE_COMMON_0001_Group_ClimateLogic.qml` (status line) | `faf660409aa18b34db89142d8468ffa161c13c43ffd8e10549d5741bb49a8aa0` |
| `CLIMATE_XXXX_FANSPEED_DS.qml` | `d326a61498b405f5fd57d19b949a49a1ba2ccec0697ebba66d93cabb5feb4599` |

### 2.2 Surface (b) — the full-screen panel: `ClimateApi` (26 properties)

`import ClimateApi 1.0`; the type is registered by
`libdeclarative_climateapiplugin.so.1.0.0` (`6009fd4e…`, `ClimateApiPlugin` per
`usr/lib/qt5/qml/ClimateApi/qmldir`) over `libclimateapi.so.1.0.0`
(`1bf64ed1…`). The QML-facing property table parsed from the `ClimateApi`
`staticMetaObject` stringdata (77 entries) is:

**Value properties (QML reads these directly)**

| property | type | getter VMA (`libclimateapi`) | bound in QML (examples, with line) |
|---|---|---|---|
| `frontLeftTemperature` | `ClimateTemperature*` | `0x3785db34` | `CLIMATE_0062SkinLogic.qml:48,53,56,63,67,69` |
| `frontRightTemperature` | `ClimateTemperature*` | `0x3785d9b4` | `CLIMATE_0062SkinLogic.qml:175,180,184,190,194,196` |
| `fanSpeed` | `ClimateTypes::FanSpeedLevel` | `0x3785d858` | `CLIMATE_0062SkinLogic.qml:18,95,142,143`; `CLIMATE_0062_BottomArea.qml` |
| `temperatureLevel` | `ClimateLevel*` | `0x3785c264` | `CLIMATE_0055SkinLogic.qml:54-57,61,65,70`; `_DS` variants |
| `airQuality` | `AirQualityApi*` | `0x3785f7bc` | `CLIMATE_0061_BottomArea.qml:41,44,57,59` |
| `featurePresence` | `ClimatePresence*` | `0x37861354` | **51 references across 21 files** — the dominant binding |
| `heatedSeatLeft` / `heatedSeatRight` | `ClimateHeatedSeat*` | `0x3785dcb4` / `0x3785ddec` | heated-seat group QML |
| `temperatureSeats` | `TemperatureSeatsApi*` | `0x3785df24` | seat-temperature QML |

**State booleans (toggle `checked` state, read at `Component.onCompleted`)**

`climaAutomaticEnabled` `0x3785c3e4` · `airConditionEnabled` `0x3785c55c` ·
`recycleAirEnabled` `0x3785c6d4` · `typingModeEnabled` `0x3785c84c` ·
`rearLockEnabled` `0x3785c9a8` · `energySaverEnabled` `0x3785cb20` ·
`monoEnabled` `0x3785cc98` · `rearOnModeEnabled` `0x3785ce10` ·
`aqsModeEnabled` `0x3785cf88` · `headPositionEnabled` `0x3785d100` ·
`bodyPositionEnabled` `0x3785d278` · `feetPositionEnabled` `0x3785d3f0` ·
`maxAirConditionEnabled` `0x3785d568` · `monoModeEnabled` `0x3785d6e0`

**Action slots (QML invokes these on press/release; not data)**

`fanUp`, `fanDown`, `climateAutomaticCalled`, `airConditionCalled`,
`recycleAirCalled`, `rearLockCalled`, `energySaverCalled`, `monoCalled`,
`rearOnModeCalled`, `aqsModeCalled`, `climateTypingChangeCalled`,
`headPositionCalled`, `bodyPositionCalled`, `feetPositionCalled`,
`maxAirConditionCalled`, `monoModeCalled`, `climateAirFlowLevel0Called`,
`openClimateProgramming`

Signals (changes): `...EnabledChanged` ×14, `fanSpeedChanged`,
`frontLeftTemperatureChanged`, `frontRightTemperatureChanged`,
`temperatureLevelChanged`, `featurePresenceChanged`, `heatedSeat*Changed`,
`temperatureSeatsChanged`, `temperatureMinChanged`, `temperatureMaxChanged`.

### 2.3 Surface (b') — the 21-flag `ClimatePresence` block

`ClimateApi.featurePresence` is a `ClimatePresence*` QML type with **exactly 21
`bool` properties** (stringdata order; this is the whole surface):

```
tempAdjustment  maxAirConditioning  headPosition  bodyPosition  feetPosition
autoMode  airRecycling  rearLock  energySaver  mono  rearOnMode  aqsMode
typingMode  airflowByLevelByIncDec  airFlowLevel0  airConditioning
monoMode  cleanCabin  climateOptions  climateProgrammingVisible  climateProgrammingEnabled
```

Each gates `visible:` on a control, so **an unset flag removes the control, it
does not blank the screen** — the panel will render with fewer buttons, which is
why "the AC screen looks sparse" is not evidence of a data problem.

Representative bindings (line-pinned):

| flag | gates | file:line |
|---|---|---|
| `climateOptions` | `leftButtonAreaVisible` (whole bottom button row) | `CLIMATE_0062_BottomArea.qml:15`, `CLIMATE_0061_BottomArea.qml:15`, `CLIMATE_0053/0055:15` |
| `airRecycling` | recycling toggle | `CLIMATE_0062_BottomArea.qml:45`, `0061:68`, `0062:68` |
| `airConditioning` | A/C toggle | `CLIMATE_0062_BottomArea.qml:61`, `0061:84`, `0155SkinLogic:137/150` |
| `autoMode` | AUTO toggle | `CLIMATE_0062_BottomArea.qml:77`, `0061:100`, `0151SkinLogic:157` |
| `monoMode` | mono toggle | `CLIMATE_0062_BottomArea.qml:93`, `0062:108` |
| `airFlowLevel0` | fan-off toggle | `CLIMATE_0061:131`, `0062:108`, `0151/0153/0155` |
| `maxAirConditioning` | MAX A/C | `CLIMATE_0061:116`, `0053_BottomArea:94` |
| `cleanCabin` | clean-cabin control | `CLIMATE_0061_BottomArea.qml:53`, `0061:68` |
| `airflowByLevelByIncDec` | level stepper | `CLIMATE_0062SkinLogic.qml:117/119`, `0061SkinLogic:45`, `0151-0155` |
| `typingMode` / `aqsMode` / `mono` | OPTIONS panel | `CLIMATE_OPTIONS.qml:29`, `:58`, `:82` |
| `climateProgrammingVisible` / `Enabled` | programming entry | `CLIMATE_OPTIONS.qml:15`, `:16` |

**Where the 21 flags come from (unchanged from 2026-11-29, re-confirmed):**
`ClimateApiLowerLayerOvip::initClimateFunctions()` `0x3787621c` (and the
`slt*` re-evaluations) sets each from an adaptor getter reading the **plane**
(`ST_CLIM_*_CFG`, `INFO_AirQuality_CFG`). **Nothing reads telecoding**: no
`pcl*` import, no `ERG_*` literal in the app, `libClimateHMILib` or
`libclimateapi`. `libplf_coding_climatefunction.so` writes `/opt/ovip/climate`
whose `ConditionPathExists=` in the unit is **commented out**
(`ovip-sys-veh-climate.service`, line 20) — it gates nothing.

### 2.4 Surface (a) — the status line: `ClimateGroup` (a *different* object)

`CLIMATE_COMMON_0001_Group_ClimateLogic*.qml` (`import ClimateGroup 1.0`) is
the status-line/group representation. `ClimateGroup` is **not** `ClimateApi`:
it is registered as `QQmlPrivate::QQmlElement<ClimateGroup>` by
`libClimateApplicationGroupPlugin.so` (`f5d3f50f…`), which is loaded by the
HMI/master group-plugin path (`GroupsPlugins`), not by `ClimateApi`.

Its QML-facing members (counted over the 43 files):

```
groupType (73)  climvalueFrontleft (50)  climairFlowdirectionFrontleft (42)
climvalueFrontright (26)  isClimTempvalueFrontLeftVisible (13)
climtempairFlowlevel (10)  isClimTempvalueFrontRightVisible (7)  climAuto (7)
airQualityCfg (6)  climtempAdjustcfg (5)  interiorAirQualityLevel (4)
climHeatedSeatAirflowLeft/Right (4/4)  climAqs (4)  climairConditioning (4)
exteriorAirQualityLevel (3)  climtemplevelFrontleft (3)  climairRecycling (3)
climHeatedSeatHeatingLeft/Right (2/2)
```

Getters are `_ZNK12ClimateGroup…` in the group plugin (VMAs in that binary,
linked low): `climvalueFrontleft` `0x8168`, `climAuto` `0x82d8`,
`climairFlowdirectionFrontleft` `0x8290`, `climtemplevelFrontleft` `0x8490`,
`climHeatedSeatHeatingLeft` `0x85f8`; its slots are `sltClimAqs(int)` `0xa450`,
`sltClimHeatedSeatHeatingRight(int)` `0xbf38` — i.e. **also id-driven**,
mirroring the plane. The status-line variant of the climate UI is therefore
already fed by the same mock (consistent with G3's accepted clock/temperature
frame).

### 2.5 What the panel needs to *show a value*, in the QML's own terms

From `CLIMATE_0062SkinLogic.qml` + `CLIMATE_XXXX_TEMPERATURE.qml`:

* **Temperature text** = `frontLeftTemperature.temperatureType` selecting
  `temperatureInteger` / `temperatureDecimal` / `Low` / `High` / `Off`
  (lines 48-65). So a value only paints if the *type* is set as well as the
  number: `TemperatureType_Float` ⇒ integer + `.` + decimal;
  `TemperatureType_Integer` ⇒ integer only; `TemperatureType_Off` ⇒ nothing.
* **Fan A/C text** = `fanSpeed` mapped through
  `ClimateTypes.FanSpeedLevel_Level0..Level8 | Auto`; `Level0` renders the
  literal `"OFF"`, `Auto` renders `"AUTO"` (`:95-99`).
* **Fan bar** = `fanSpeed` compared against each segment index (`:142-143`).
* **Slider** (`CLIMATE_0055*`, `CLIMATE_0155*`) = `temperatureLevel.min`,
  `.max`, `.stepSize`, `.value` — an **integer** level (`ClimateLevel::min/max`
  are `int`, `setMin` `0x37866dac`, `setMax` `0x37866e20`).
* **Temperature slider cursor** on the status line uses
  `climtemplevelFrontleft` against `ClimTempAVG_TempAVG{LO,Cold1,Cold2,Middle,Heat1,Heat2,HI}`.

`ClimateTemperature` interface (from its `staticMetaObject` stringdata):
`temperature` (qreal, `setTemperature(qreal)` `0x37865cb0`), `temperatureInteger`,
`temperatureDecimal`, `min`, `max`, `step`, `temperatureType` +
`temperatureUp`/`temperatureDown`. Both `min`/`max`/`step` are **double**
(`_ZNK18ClimateTemperature3maxEv`, `4stepEv`).

> **No-claim:** the *numeric* `min`/`max`/`step`/unit that the app passes to
> `ClimateTemperature` for this vehicle are not pinned. The ctor
> `ClimateTemperature(QObject*,double,double,double,double,double,bool,
> ClimateTypes::TemperatureType)` `0x37865858` exists but its call site is not
> in `libclimateapi`'s `.text` as a direct `BL`, and no `-1.0`/`0.5` double pair
> exists in `libClimateHMILib`'s rodata. They must be read at runtime from
> `ClimateApi.frontLeftTemperature.min/max/step` (§5, step R2). Do **not**
> hardcode 15.0–30.0/0.5 as "the" range.

---

## 3. Question 3 — the mock-provider contract

### 3.1 The decisive shape: values are **id-indexed plane values**, not D-Bus

`ClimateApplication` owns its own sensor client:

```
ClimateApplication dynsym:  SensorFwkServiceProxy::registerFor(QList<int>&)
                            SensorFwkServiceProxy::getSignals(QList<int>&)
                            SensorFwkServiceProxy::setSignals(QList<SSignal>)
                            SensorFwkRegistry::{getInstance,getService,setRegistrationLevel,
                                                isSensorServiceActive,releaseSensorServiceInstance}
libClimateFunctionLib.so:   SensorFwkService::newSignalNotification(QList<SSignal>)
```

The plane itself is the one `emulator-rt/guest-src/nac_mock_vehicle.c` already
speaks (`com.contiautomotive.sensor` / `.sensorserver`, and the peer socket from
`getSockAddress`), documented in that file's header (`:8-24`) — **no new D-Bus
name is required for climate data.**

### 3.2 The 24 ids the app registers (measured, from a kept run)

```
NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=24 total=24 ids=
407,482,634,641,642,643,644,645,646,647,648,649,650,651,652,653,654,655,656,
659,718,719,720,741
```
(`evidence/climate-2026-11-28/run5/sensor-register-timeout.txt`)

Earlier partial registrations in the same run show the grouping (also useful):
`404`, `480`, `735,737,738,739,740,734,736` (clock), `571-577,405,474,555,668`
(status line), then `482,646,650,653,654,655,656,718,719,720,741`. The 24-id
call is the climate set; grouping is by registering subsystem, not by
temperature vs fan.

### 3.3 The emulator-side provider contract (what to implement)

| element | value | status |
|---|---|---|
| bus names | `com.contiautomotive.sensor`, `com.contiautomotive.sensorserver` | **exists** in `nac_mock_vehicle.c:9-10` |
| objects | `/com/contiautomotive/sensor`, `/com/contiautomotive/sensorserver` | **exists** (`:11-12`) |
| interfaces | `com.contiautomotive.sensor.ISensorServer` (`registerFor/unRegisterFor/getSignals/setSignals/getHistory/getSensorInfo/getSensorList/getDrivingState/getCanVersion/getControllerList`, signals `newSignalNotification/sensorStateChanged/drivingStateChanged`) and `…ISensorConnection` (`getSockAddress/getGNSSockAddress/getSNSSockAddress`) | **exists** (`:13-20`) |
| peer bus | `unix:path=/tmp/nac-sensor-bus` — CarInfo/`SensorFwkService` call `getSockAddress` then `QDBusConnection::connectToPeer` | **exists** (`:21-24`) |
| payload form | `SSignal{ int id, byte payload }`; the app consumes `(id, value)` notifications | **observed**: `ClimateDataServiceDBusServer::sltStatusLineDataChanged(int, QString)` `0x378d06b4` and `sgnClimateDataNotification(int, QString)` `0x378faed4` |
| climate ids to serve | the 24 above | **known** (§3.2) |
| value encoding | per-id byte(s); multi-byte payloads supported by the mock (`NAC_MOCK_VEHICLE_SIGNALS id=v,v,v`) | **partly no-claim** (§3.4) |
| update cadence | the mock's `notify_all()` re-pushes registered ids; the app is edge-triggered (`newSignalNotification` → `slt*Changed` slots), so **any steady cadence works**; push on change is the faithful choice | **static** |
| discovery mode | `NAC_MOCK_VEHICLE_TAGIDS=1` gives each registered id the value of its position in the call so the app's own `Received signal <NAME> with value: N` lines measure the id→signal map | **exists** (`:45-48`) |

### 3.4 What is *not* proven about the values (labelled no-claim)

1. **Which of the 24 ids carries which quantity.** `ST_CLIM_*`/`INFO_*` **names
   are not compared as strings** anywhere in `libClimateHMILib` or
   `libclimateapi` — the getters read **integer key ids**. Observed ids in the
   disassembly: **56** (`0x38`) in `sltClimateTempFrontleft` `0x378739ec`
   (front-left temperature), **58** (`0x3a`) in `sltClimTempLevelForSlider`
   `0x37873374`, **60** (`0x3c`) in `ClimateApi::frontLeftTemperature`
   `0x3785db34`, **34** (`0x22`) in `AutoMonoFunctionBLAdaptor::getClimAutoCfg`
   `0x378f31e0`, **22** (`0x16`) as a secondary " left level" id. These are
   **plane key ids**, and mapping them onto the 24 *sensor* ids is the open
   step (U2). Do not equate them.
2. **`TemperatureType` / units.** Whether the app writes `Float` (x.y) or
   `Integer` and in °C or °F comes from `HmiAfwk SettingsInterface` (temperature
   unit — the 2026-11-28 probe listed `com.ovip.afw.HmiAfwk.SettingsInterface`
   as a climate peer), which is only live after the HMI's broker allocation.
3. **Range defaults** (`min`/`max`/`step` doubles) — see §2.5 no-claim.
4. **`featurePresence` CFG provenance (U1).** Where `ST_CLIM_*_CFG` is written
   from is still unknown; it is neither telecoding nor (statically) the sensor
   plane.

### 3.5 The full set of real service paths a climate mock may touch

| path | who | what | status |
|---|---|---|---|
| sensor plane (above) | `ClimateApplication` itself | **all values + most flags** | ready |
| `com.ovip.hmi.ClimateService` `/OClimateHMIService` | `ClimateApplication` (adaptor) | show/LUC + status-line + programming. **Not needed to feed the panel.** A mock must **not** own this name — it would steal it from the app and destroy G4. | hands off |
| `com.ovip.afw.HmiAfwk.SettingsInterface` | HMI master (in-process) | temperature unit | gated on broker allocation |
| `com.contiautomotive.carinfo` | CarInfo | clock/status line | already served |
| `com.continental.thermal.sem` / `.shm`, `com.vehicle.airq`, `com.contiautomotive.SPC.IQtSpcClimateControl` | listed in `ClimateApplication` strings | thermal/air-quality peers; **call list never observed** | **no-claim** — do not implement speculatively |

---

## 4. Why the previous attempts produced no AC frame (summary, no new claim)

1. Waited on / called `com.ovip.hmi.ClimateHMIService` — unownable ⇒
   `NAC_TILE_APP_TIMEOUT` / `no owner` regardless of app health (§1.7).
2. Even with the right name, a working panel needs the **plane**, not D-Bus
   values (§3.1). Run5's "15737-px" capture and run1/run2's ~6181-px captures
   are recorded in `notes/climate-handover-2026-11-29.md` as the **app bridge
   mirroring the carousel**, not the AC screen.
3. Sparseness of the panel is a `featurePresence` effect, not a data effect
   (§2.3) — a missing flag removes a control silently.

---

## 5. Next discriminating observation (for the lead's runtime slot)

Ordered; each step is one gated boot, and each has a decision table.

**R1 — ownership read-out (closes §1.6).** Not this package's to run (offline).
Build the payload with the corrected launcher, then:

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<free> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_MEM=512M sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-12-07/b4-run1 --secs 900 --luc-unit ovip-sys-veh-climate
```

Read in order: `NAC_MASTER_START_FAILED` (B8 → labelled no-claim, retry) →
`NAC_TILE_CLIMATE_BUS expected=com.ovip.hmi.ClimateService alias=…` →
`NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService owned=0|1` →
the app's own `Interface found`/`accessGranted`/`invoking method createAdaptor`/
`Service was registered over systemBus`/`DBus service config OK`, or the G2/G3/G6
line.

| read-out | verdict |
|---|---|
| `owned=1` + `DBus service config OK` | B4 closed as a name-contract error; proceed to R2 |
| `owned=0` + `m_pClimateAdaptorPlugin is NULL` | **G3** — QSF `loadInterface`/dlopen of the adaptor inside the app |
| `owned=0` + `invoking method createAdaptor` but no `DBus service config OK` | **G6** — `registerService` rejected; capture the `QDBusConnection` warning |
| `owned=0`, no CLHM line at all, but `NAC_MOCK_VEHICLE_REGISTER n=24` present | app ran but never built the adaptor — read the app-log head before blaming the name |

**R2 — the temperature object's real range/types (closes §2.5 no-claim).**
With ownership green, introspect the QML property tree the app already dumps
(`OVIP_UIFWK_DUMP_QML_TREE=1` is set in the launcher) or read at runtime:
`frontLeftTemperature.{min,max,step,temperatureType,temperature,temperatureInteger,
temperatureDecimal}` and `temperatureLevel.{min,max,stepSize,value}`. Record the
numbers; they are the mock's required ranges.

**R3 — id→quantity map (closes U2 of §3.4).** `NAC_MOCK_VEHICLE_TAGIDS=1` in one
run gives every registered id a distinct value; the app's own
`Received signal <NAME> with value: N` lines then bind id→signal. **This is the
only sound way** (the plane is id-based, so names cannot be inferred from the
binary). Then publish realistic values for those ids and take the frame.

**Frame rule (restated, to prevent a false G4):** an app frame identical to the
HMI/carousel mirror is **not** the AC screen. A G4 pass needs a PNG that differs
from both the carousel reference and `evidence/reference-real-ui-2026-11-28/04-climate.jpeg`
/`05-climate2.jpeg` band counts.

---

## 6. Open questions (unknowns, explicitly not claims)

* **U1 — CFG provenance.** Where `ST_CLIM_*_CFG` / `INFO_AirQuality_CFG` are
  written from (not telecoding; not statically the sensor plane).
  *Next:* xref the key-id literals (`0x22`, `0x38`, `0x3a`, `0x3c`) in
  `libClimateHMILib` to the BL adaptor reader, or read the plane key ids at
  runtime.
* **U2 — plane-key-id ↔ sensor-id.** §3.4(1). *Next:* R3.
* **U3 — runtime gate identity.** G3 vs G6 in the lane. *Next:* R1.
* **U4 — panel selection.** Which of `CLIMATE_0053/0055/0061/0062/0151/0153/0155/2168`
  the app instantiates for *this* vehicle depends on
  `HMITransitionHandler::determineConfiguredPanels(EClimDistTypeValues,
  EClimConfiguration, …)` `0x378da39c` + `registerScreens` `0x378df734`, which
  read the `ST_CLIM_*_CFG` set — i.e. U1 again. The panel file that renders is
  therefore a **consequence of the config values the mock supplies**, not a
  fixed choice. *Next:* after R2/R3, read which `CLIMATE_*` QML the app loads
  (`QML_IMPORT_TRACE=1`).
* **U5 — temperature range/units.** §2.5. *Next:* R2.
* **U6 — thermal/airq peers.** `com.continental.thermal.sem/.shm`,
  `com.vehicle.airq`, `com.contiautomotive.SPC.IQtSpcClimateControl` appear as
  strings but their members were never observed. Do not implement them
  speculatively; capture a real call list first.

---

## 7. Reproduce (offline, no QEMU)

```sh
FW=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
UI=firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui/HMIApplications/Vehicle/ClimateHMILib/qml/ClimateHMILib

shasum -a 256 "$FW"/usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication \
              "$FW"/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so \
              "$FW"/usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0 \
              "$FW"/usr/lib/libclimateapi.so.1.0.0

# ownership: the one registerService, and the two literals
python3 tools/armdis.py "$FW"/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so \
  0x6b5c 0x6e00                       # look for bl 0x45c4 at 0x6d74, mov r1,#0x1b
strings -t x "$FW"/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so \
  | grep -E 'OClimate|ClimateService'  # 0xb758 / 0xb79c / 0xbae2

# the interface contract (embedded XML at 0xbb15)
python3 - <<'PY'
d=open("firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Domains/libClimateHMIServiceAdaptor.so",'rb').read()
i=d.find(b'<interface'); s=d.rfind(b'\x00',0,i)+1; print(d[s:d.find(b'\x00',i)].decode())
PY

# QML binding surface
grep -ohE 'ClimateApi\.[A-Za-z_][A-Za-z0-9_]*' "$UI"/*.qml | sort | uniq -c | sort -rn
grep -n  'featurePresence' "$UI"/*.qml
grep -ohE 'climateGroup\.[A-Za-z_][A-Za-z0-9_]*' "$UI"/*.qml | sort | uniq -c | sort -rn

# QSF rows + policy
python3 -c "import sqlite3;c=sqlite3.connect('$FW/usr/etc/xdg/Nokia/QtServiceFramework_5.5_system.db');
[print(r) for r in c.execute('select * from Service') if 'limate' in str(r)]"
cat "$FW/etc/dbus-1/system.d/punch.conf"
```

---

*No runtime claim is made by this note. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`. No QEMU was started; no
firmware, QML or binary byte was modified.*
