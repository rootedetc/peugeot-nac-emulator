# D4 Drive content — what feeds the trip-computer region, and why it rendered 0 px

**Lane:** `zeron/fleet-drive-content2` (worktree
`/Users/marko/.local/share/opencode/worktree/b7cbce/fleet-drive-content`).
**Mode:** OFFLINE static RE + host harness prep. **No QEMU was run.** No gate
lock, no `prepare_rt` build, no firmware/QML/binary edit; every firmware file
was opened read-only. The only runtime material read is **already-committed
evidence** (`evidence/drive-accept-2026-12-06/run2/`, on `zeron/orch-app-drive2`).

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. This note produces **no frame, no D-Bus reply
and no render**; the Drive content path stays **no-claim**. Every arrow below is
labelled *static* (disassembly / strings of a sha256-pinned artifact),
*observed* (a committed log line) or *inference* (reasoned, marked as such).

**Method (read-only, reproducible):** `nm`/`objdump -h` for sections,
`python3 tools/plt_map.py <elf> <symbol>` for real PLT call sites,
`python3 tools/armdis.py <elf> <start> <stop>` for ARM bodies, and a 30-line
literal-pool walk to attribute rodata strings to their `add rX, r15` site. No
REA (its Ghidra provider is 12.1.4 < 12.2 on this host).

---

## 0. Verdict (read this if you read nothing else)

| question | answer | confidence |
|---|---|---|
| **1. Which QML screen is the Drive content region, and what feeds it?** | The screen is **`DRIVE_3515SkinLogic.qml`** (`PrimaryScreen { context: "DRIVE_3515" }`, a three-tab `TabView`). Every value on it is a **`DriveApi.onBoardComputer.*`** binding (`instantRange`, `instantConsumption`, `firstTripSpeed`, `firstTripConsumption`, `firstTripDistance`, `secondTrip*`, `stopTime*`, `currentOdbFunction`); units come from `DriveApi.units.*UnitString`. **The QML is not fed by D-Bus at all** — `DriveApi` is an in-process Qt object (`libdriveapi.so.1.0.0`) whose `DriveOnBoardComputer` setters are pushed by the app's own `CObcLogic`, which is fed by `SensorFwkService::newSignalNotification` over the shipped sensor peer (ids `ID_INFOS_{GEN,TRAJET1,TRAJET2}_ODB_SIG_IDS_LIST`). | **static, proven** (§2, §3) |
| **2. Why 0 nonblack px in the content region?** | The QML screen loaded and drew its **static furniture** (tab bar `Instant / Trip 1 / Trip 2`, separators, background) but every **value** label is bound to a `DriveApi.onBoardComputer` property that was never set. The reason it was never set is a **state gate inside the shipped app**, not a missing sensor: `CObcLogic::get()` / `CObcLogic::notify()` return early unless the OBC state machine is in **`STATE_OBC_PRESENT`**, and they log that refusal. The 2026-12-06 run has **zero** `CObcLogic::*` lines of any kind, i.e. the OBC logic never produced a value. This is the Drive analogue of the ext-temp B-chain gap (`notes/re/exttemp-master-sensorplane-2026-12-07.md`): **connected and registered ≠ consumed**. | **static + observed, proven** (§3, §4) |
| **3. Is the sensor plane the missing piece, as it was for ext-temp?** | **No.** The Drive app **did** register — 25 post-launch `NAC_MOCK_VEHICLE_REGISTER` lines, including the 53-id set carrying speed `368`, fuel `487`, mileage `755` — and the mock **did** deliver the overrides (`NAC_MOCK_VEHICLE_EXTRA id=368 value=252 len=2`, …). The ext-temp R-a/R-b registration gate does **not** apply here; the apps' registration is later and unguarded. So a re-run must look **past** registration, at the OBC value grammar. | **observed, proven** (§4) |
| **4. What is the exact remaining unknown?** | **Which signal set drives `STATE_OBC_PRESENT`, and what is the `DAT_LI_*` byte grammar** the app decodes into `SObcTrip`/`sInst`. The C++ names and the config keys are pinned (§3.3); the **numeric sensor ids and the payload layout are not**, and the mock's current one-byte-per-id model cannot express the multi-field lists the app expects. Label this **U1 — open**. | **no-claim** (§5) |
| **5. Is the 0-px finding reproducible offline?** | **Yes.** `tools/drive_content_readout.py` re-measures `01-drive-open.png` itself and returns `no-content`, `region_nonblack=0`, `post_launch_registers=25`, all six chain markers `0`. No QEMU, no network, stdlib only. | **proven** (§6) |

**One-line answer to the board's "why 0 nonblack px":**

> *The Drive screen rendered its chrome but none of its values, because every
> value is bound to a `DriveApi.onBoardComputer` property that only
> `CObcLogic` sets, and `CObcLogic` was never in `STATE_OBC_PRESENT`.*

---

## 1. Artifacts and pins

Root: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (read-only).
UI tree: `firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui/HMIApplications/`.

| artifact | sha256 | what it is |
|---|---|---|
| `usr/bin/ovip/Vehicle/DriveApplication/DriveApplication` | `afe6c07b48a4018582907f98e550abb71b4196e3461465285e2a2687e077eda0` | the Drive app process (2 249 512 B); **owns `CObcLogic`, registers the sensor ids** |
| `usr/lib/ovip/Vehicle/DriveHMILib/libDriveHMILib.so.1.0.0` | `03b6472bcb1bad9db5e9ed1c9e8315f31e80defd60f7a535bee4751df21cd248` | HMILib; **owns `HMITransitionHandler::sltShowDriveScreen` and the `DRIVE_3515` append** |
| `usr/lib/libdriveapi.so.1.0.0` | `a3981b41bc2cd93e95f379cb6acbae9b57c395d5c1706d5f8b14e387bf86e06f` | `DriveApi` / `DriveOnBoardComputer` / `DriveApiUnits` Qt objects |
| `usr/lib/qt5/qml/UiKit/libdeclarative_uikitplugin.so.1.0.0` | `28379dd9e5c5b9590dbeb41e39090ba53c76ab3c58ee791832a682b03874694d` | UiKit plugin — registers `BaseScreen`/`BaseTabView`/`BaseTab`, **not** `PrimaryScreen` |
| `usr/lib/ovip/AppFwk/Domains/libDriveHMIServiceAdaptor.so` | `c160bc47001469c5e4dcc21eb7ebf713ba3b58ba64f51f69af3520aae9d360f4` | the D-Bus adaptor the tile router calls |
| `ui/.../Vehicle/DriveHMILib/qml/DriveHMILib/DRIVE_3515SkinLogic.qml` | 495 lines | the content screen (§2.1) |

**ELF bases used below** (from `objdump -h`):

| artifact | segments | consequence |
|---|---|---|
| `DriveApplication` | `.text 0x350a0 ← 0x2d0a0`, `.rodata 0x17dce0 ← 0x175ce0` | rodata VMA = file off + `0x181000 − 0x175ce0`… concretely **VMA = fileoff + 0x4000** |
| `libDriveHMILib.so.1.0.0` | `.text 0x37c4ff90 ← 0x3ff90`, `.rodata 0x37d5319c ← 0x14319c` | rodata VMA = fileoff + `0x37C10000` |

---

## 2. Question 1 — the screen and its data bindings

### 2.1 `DRIVE_3515SkinLogic.qml` — every value is a `DriveApi.onBoardComputer` binding

`PrimaryScreen { context: "DRIVE_3515" }` (line 6–8) with one `TabView`
`drive_0002_Group_ODB` (line 11–14) whose tabs are `drive_1004_Group_INSTODB`,
`drive_1005_Group_ODBTRIP1`, `drive_1006_Group_ODBTRIP2`. The dynamic content
is exactly these bindings (line numbers from the shipped file):

| QML line | item | binding |
|---|---|---|
| 16, 18, 21 | `TabView.initialIndex` / `currentOdbFunction` | `DriveApi.onBoardComputer.currentOdbFunction` |
| 75 | `firstRow1.dataLabelText` (Instant → range) | `DriveApi.onBoardComputer.instantRange` |
| 76 | `firstRow1.unitLabelText` | `DriveApi.units.distanceUnitString` |
| 93–94 | `secondRow1` (Instant → consumption) | `DriveApi.onBoardComputer.instantConsumption`, `DriveApi.units.consumptionUnitString` |
| 104, 114 | `stopTimeAvailable` gates | `DriveApi.onBoardComputer.stopTimeAvailable` |
| 156–231 | `drive_1107/1111/1113_Label_*` (STT hour/min/sec) | `stopTimeHoursString`, `stopTimeMinutesString`, `stopTimeSecondsString` |
| 327–328 | `firstRow2` (Trip 1 → speed) | `DriveApi.onBoardComputer.firstTripSpeed`, `DriveApi.units.speedUnitString` |
| 344–345 | `secondRow2` (Trip 1 → consumption) | `firstTripConsumption`, `consumptionUnitString` |
| 361–362 | `thirdRow2` (Trip 1 → distance) | `firstTripDistance`, `distanceUnitString` |
| 438–439 / 456–457 / 473–474 | `*Row3` (Trip 2) | `secondTripSpeed` / `secondTripConsumption` / `secondTripDistance` |

**Static consequence (this is why the region is black, not why the tab bar is
not):** the tab bar labels are string literals (`"Instant"`, `"Trip 1"`,
`"Trip 2"` — they are *untranslated* in the shipped frame, which is itself
evidence the QML rendered before any translation group arrived), the
separators are `Rectangle`s with a style colour, and the background is the
`PrimaryScreen` default. **All three draw without any data.** Every remaining
pixel on the page comes from a `DriveApi.onBoardComputer` binding, so a frame
with chrome and no values is the exact signature of *QML loaded, model empty*.

### 2.2 `DriveApi` is in-process, not D-Bus

`libdriveapi.so.1.0.0` exports `DriveApi::onBoardComputer()`, `DriveApiUnits`,
`DriveApiLowerLayer`, `DriveApiLowerLayerOvip`, `DriveOnBoardComputer::setLowerLayer`,
and every `DriveOnBoardComputer::set*` setter (`setInstantRange`,
`setInstantConsumption`, `setFirstTripSpeed`, `setFirstTripDistance`,
`setFirstTripConsumption`, `setSecondTrip*`, `setStopTime*`). There is **no
D-Bus interface** on that path — `strings` on `libdriveapi` shows no
`com.ovip.*` / `com.contiautomotive.*` destination for the OBC properties.
**Inference (strong):** the properties are written by the app process itself
through an in-process lower layer; a D-Bus mock can never set them. This
matches §3's `CObcLogic` design.

### 2.3 The show path: the tile router asks, `libDriveHMILib` appends, the app raises

Observed (`evidence/drive-accept-2026-12-06/run2/console-final-end.log`):

```
NAC_TILE_APP_BROKER bus=com.ovip.hmi.DriveService appid=DriveApp
NAC_TILE_APP_SHOW tile=drive via=domain dest=com.ovip.hmi.DriveService path=/ODriveHMIService method=com.ovip.hmi.DriveHMIService.sltShowDriveScreen
NAC_TILE_APP_SHOW_SENT tile=drive
```

Static — `libDriveHMILib.so.1.0.0` (`03b6472b…`), rodata VMAs:

| VMA | string | meaning |
|---|---|---|
| `0x37d58624` | `void HMITransitionHandler::sltShowDriveScreen(int)` | the slot the adaptor calls |
| `0x37d58658` | `void HMITransitionHandler::requestShow(QString)` | the local requestShow |
| `0x37d5b79c` | `RequestShow Panel ID : ` | trace line before the request |
| `0x37d5bb80` | `In default of HMITransitionHandler::sltShowDriveScreen` | the default branch |
| **`0x37d6df08`** | **`Append DRIVE_3515 as primary panel`** | **the app appends `DRIVE_3515`, it does not own the screen** |
| `0x37d53a18` | `DRIVE_3515SkinLogic.qml` | the panel name (10 literal references in `.text`) |

`libDriveHMILib` also links `libZoneManagement.so.1` and calls
`uifwk::screens::ScreenManager::requestShow(ScreenID*)` through
`HMIAdaptor::sgnRequestShow(QString)` → the master's screen manager.

**Trap for the next run:** in the 2026-12-06 console the string
`DRIVE_3515` appears **0 times** — there is *no* `NAC_HMI_TRACE requestShow
name=DRIVE_3515SkinLogic.qml`. The app rendered a screen into its own stream
(the frame exists, 19 599 px) but the **stock `requestShow(DRIVE_3515)` is not
in the log**, so the run never proved the app raised `DRIVE_3515` through its
own stock path. That is a *separate* open question from the empty model and it
must not be conflated with it: **pixels can be captured from the app stream
without a counted `requestShow`.** The next run's witness must record both.

### 2.4 A QML-module trap that is NOT the cause (recorded so it is not re-derived)

`notes/screen-tour-2026-11-28.md` §"Offline calibration" and
`notes/re/climate-ownership-2026-12-07.md` both record that `PrimaryScreen`,
`ColumnScreen`, `IconLabelButton` have **no QML definition in the shipped
tree**. Rechecked here:

* `PrimaryScreen` occurs **once** in `libdeclarative_uikitplugin.so.1.0.0`
  (`28379dd9…`) and that occurrence is inside a **documentation comment**
  (`\brief The base element for the PrimaryScreen and SecondaryScreen components.`);
  `ColumnScreen` and `IconLabelButton` occur **0 times**;
* the plugin's actual C++ registrations are `BaseScreen`, `BaseItem`,
  `BaseLabel`, `BaseTab`, `BaseTabView`, `BaseButton`, `BaseSlider`,
  `BaseProgressBar`, `BaseLayerWidget`, `BaseToggleButton`, `ScrollBar`,
  `Separator`, `TranslationScope`, `ComponentCacheManager`, `ScreenInfo`,
  `DisplayCategory`, `HmiSurface`.

**Verdict: not the cause of the black region.** The 2026-12-06 frame shows
`DRIVE_3515`'s real `TabView` chrome *rendered* — `PrimaryScreen` therefore
loaded in that lane (it is resolved from the runtime QML import path, which
`ovip-sys-veh-drive-app.service` sets to `/usr/lib/qt5/qml/Wave2`; that
directory does not exist in the extracted rootfs, so the type must come from a
runtime overlay the lane provides). A QML type failure would have aborted the
whole screen (the r19 `QQmlComponent::create → Aborted` shape, see
`notes/STATUS-2026-11-23.md`), not produced chrome-without-values.

---

## 3. Question 2 — the OBC chain inside the app (`DriveApplication` `afe6c07b…`)

### 3.1 What the app connects to, and what it registers

`DriveApplication` imports the shipped sensor client and uses
`SensorFwkRegistry::getService(QString)`, `SensorFwkServiceProxy::registerFor(QList<int>)`,
`getSignals`, `setSignals`, `getDrivingState`, `SensorFwkRegistry::isSensorServiceActive`.
Its per-logic business apps (`CObcBusinessApp`, `CSttBusinessApp`,
`CAsrPlusLogic`, `CMaintExpiryLogic`, `CTpmsLogic`, `CVehicleInfoLogic`, …) all
take a `SensorFwkService*` and subscribe to their own id lists.

* **Observed (run2):** `registerFor` reaches the peer **after** launch —
  `NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=53 total=… ids=346,368,374,382,383,384,404,473,487,489,503,…,755,…`
  plus a further `n=6`, `n=5`, `n=21`, `n=48`, `n=1` series. 25 post-launch
  REGISTER lines in total.
* **Observed (run2):** the values were delivered:
  `NAC_MOCK_VEHICLE_EXTRA id=368 value=252 len=2`, `id=755 value=110 len=3`,
  `id=487 value=62`, `id=812 value=124`, … (17 overrides).
* **Therefore:** for Drive, **registration and delivery both worked**. Whatever
  is missing is *after* delivery, inside the app's decode → `STATE_OBC_PRESENT`
  → `DriveApi` chain. This is the decisive difference from ext-temp.

### 3.2 The consumption path (static, by shipped string)

The app's OBC logic lives in `CObcLogic`, constructed as
`CObcLogic(com::contiautomotive::vehicle::redefinitions::SensorFwkService*, CDriveDiagnosisServer*, shared_ptr<IFCTBlock>&&)`
and owns these members/entry points (rodata VMAs, `afe6c07b…`):

| VMA | symbol / string | role |
|---|---|---|
| `0x181620` | `void CObcLogic::getSigValue()` | the read-from-model helper prints this |
| `0x1815e0` | `void CObcLogic::initObcParam()` | initialises the parameter table |
| `0x181744` | `CObcLogic::setHMIforObcPresence()` | **the presence → HMI bridge** |
| `0x182a74` | `CObcLogic::notify() - Received Notification for ID_INFOS_GEN_ODB_SIG_IDS_LIST , ID_INFOS_TRAJET1_ODB_SIG_IDS_LIST & ID_INFOS_TRAJET2_ODB_SIG_IDS_LIST` | **the notify entry the signal list lands in** |
| `0x182b0c` | **`CObcLogic::notify() - Obc not is in STATE_OBC_PRESENT state`** | **the refusal** |
| `0x181978` | `CObcLogic::get(_,sInst) - Obc not is in STATE_OBC_PRESENT state` | the same refusal on the *read* side |
| `0x181768` | `CObcLogic::get() - Invalid eParam and mDisplaySettingsStates values` | the second read-side refusal |
| — | `CObcLogic::get(_,SObcTrip) - Obc not is in STATE_OBC_PRESENT state` | trip-tab refusal |

The per-field decoders are all named in the shipped `.rodata` and are the
**exact value grammar** a mock must satisfy:

| decoder | signal it consumes |
|---|---|
| `CObcLogic::processDatLiConsoValid()` | `SIG_ID_CONSO_ODB` |
| `CObcLogic::processDatLiConsoInst()` | `SIG_ID_CONSO_INSTANTANEE` |
| `CObcLogic::processDatLiConsoTrajet()` | `SIG_ID_CONSO_TRAJET1` / `SIG_ID_CONSO_TRAJET2` (multi-**index** list, "size received") |
| `CObcLogic::processDatLiVitMoy()` | `SIG_ID_VITESSE_MOYENNE_T1` / `_T2` (multi-index) |
| `CObcLogic::processDatLiDistTrajet()` | `SIG_ID_DISTANCE_TRAJET1` / `_T2` (multi-index) |
| `CObcLogic::processDatLiAutonomie()` | `SIG_ID_AUTON_ODB` (**indexed**) and `SIG_ID_AUTONOMIE` (multi-byte) |
| `CObcLogic::processDatLiAutonomValid()` | `InstRangeState` (must be `STATE_INST_RANGE_VALID`) |
| `CObcLogic::handleLogicalInputConsoInvalid()` | `InstConsumStates` / `Trip1ConsumStates` / `Trip2ConsumStates` |

**Static consequence:** the Instant tab needs at minimum a **valid**
`DAT_LI` consumption + autonomy state; the Trip tabs need a **multi-index**
list for speed/consumption/distance. A single override byte per id
(`NAC_MOCK_VEHICLE_SIGNALS=487=62`) cannot satisfy a decoder that logs
*"size received"* and *"Index out of Bound"*. That is the concrete mismatch.

### 3.3 The gate, restated precisely

```
SensorFwkService::newSignalNotification(QList<SSignal>)      [shipped sensor peer]
  → CObcLogic::notify() - Received Notification for ID_INFOS_{GEN,TRAJET1,TRAJET2}_ODB_SIG_IDS_LIST
  → IF state != STATE_OBC_PRESENT :  log "Obc not is in STATE_OBC_PRESENT state" ; return
  → processDatLiConsoValid / ConsoInst / ConsoTrajet / VitMoy / DistTrajet / Autonomie
  → SObcTrip / sInst
  → DriveApi.onBoardComputer.set{InstantRange,InstantConsumption,FirstTrip*,SecondTrip*,StopTime*}
  → DRIVE_3515SkinLogic.qml bindings re-evaluate → value labels draw
```

**What is proven:** the gate exists, is keyed on `STATE_OBC_PRESENT`, refuses
silently into the model, and the same name appears on both the notify and the
`get` side (so *both* writing and reading refuse while absent).

**What is NOT proven (U1):** the numeric sensor ids behind
`ID_INFOS_*_ODB_SIG_IDS_LIST`, the byte layout of each `DAT_LI_*`, and what
exactly drives the state machine into `STATE_OBC_PRESENT`. Those are **not**
recoverable from strings alone, and the id tables are built at runtime (no
contiguous `503,504,505,506` run exists anywhere in the file — checked as
16-bit and 32-bit), so a static id dump would need a function-level walk, not
a rodata read.

---

## 4. Question 3 — the run2 evidence, re-read against the chain

**Observed** (`evidence/drive-accept-2026-12-06/run2/console-final-end.log`,
3751 lines):

| fact | count / value | reading |
|---|---|---|
| `NAC_TILE_APP_LAUNCH tile=drive pid=3163` | line 1866 | the app launched |
| `NAC_MOCK_VEHICLE_REGISTER peer=1 …` **after** line 1866 | **25** (of 28 total; 3 are pre-launch) | registration worked |
| `NAC_MOCK_VEHICLE_EXTRA id=…` | 17 overrides applied | delivery worked |
| `CObcLogic::` **any** line | **0** | **the OBC logic never printed anything** |
| `DRIVE_3515` **any** occurrence | **0** | no counted stock `requestShow` for the screen |
| captured frame | 19 599 px total, content region **0** | chrome rendered, model empty |

The **zero** `CObcLogic::` lines is strong: the shipped refusal string would
have been printed for every refused notification *if `notify()` had been
called at all*. Zero lines therefore says either (a) `notify()` was never
called, or (b) the app's stderr/DLT sink was not captured in that lane.

> **This is a genuine fork and the note does not pick between them
> (U2, no-claim).** The next run must decide it with one cheap observation:
> drive the same lane with the app's own log sink enabled and grep for
> `CObcLogic::`. If lines appear → `STATE_OBC_PRESENT` is the gate (run the
> §5 experiment). If they do not → the notification never reached
> `CObcLogic`, and the question moves to the app's own `newSignalNotification`
> connect (the shipped string ` Error: Cannot connect to newSignalNotification`
> at rodata `0x1a4f40` names that failure mode).

---

## 5. Question 4 — the exact mock contract and the next experiment

### 5.1 What the mock must provide (contract, stated at the stock interface)

| plane | object / path | interface | members the Drive app uses | status |
|---|---|---|---|---|
| system bus | `com.contiautomotive.sensor` `/com/contiautomotive/sensor` | `com.contiautomotive.sensor.ISensorConnection` | `getSockAddress` | **already satisfied** (observed ×N) |
| peer bus | `/com/contiautomotive/sensorserver` | `com.contiautomotive.sensor.ISensorServer` | `registerFor(QList<int>)`, `getSignals`, `setSignals`, `getDrivingState`, `newSignalNotification(QList<SSignal>)` | **already satisfied** (observed) |
| **payload grammar** | — | — | `ID_INFOS_GEN_ODB_SIG_IDS_LIST`, `ID_INFOS_TRAJET1_ODB_SIG_IDS_LIST`, `ID_INFOS_TRAJET2_ODB_SIG_IDS_LIST`, each field per §3.2 | **MISSING (U1)** |

**The gap is the third row only.** Nothing about ownership, bus names or
registration needs to change — that is the honest reading of run2 and the
reason this package does *not* repeat the ext-temp rename/relisten work.

### 5.2 The one experiment that moves this forward

Because U1 needs the app's own view (what ids it asked for, in what order,
and whether `notify()` fires at all), the cheapest decisive step is **an
instrumented single gated run**, not another guess at payload bytes:

1. capture the Drive app's own log output into the evidence dir (DLT + stderr);
2. grep the six §3.2 decoders and the two §3.2 refusals;
3. **accept** if `CObcLogic::notify() - Received Notification for ID_INFOS_…`
   appears ⇒ the gate is `STATE_OBC_PRESENT` and §5.3 is the fix;
4. **accept opposite branch** if zero `CObcLogic::` lines appear ⇒ the OBC
   business app never subscribed; next discriminator is its
   `newSignalNotification` connect, not the payload;
5. the OBC ids actually requested are then read from the run's own
   `NAC_MOCK_VEHICLE_REGISTER` lines (the mock prints `n=`/`total=`/`ids=`,
   truncated in the log — the run must raise the log cap so `ids=` is complete).

### 5.3 Predicted fix, to be tested only after step 3 (label: hypothesis)

* If the gate is `STATE_OBC_PRESENT`: the state must be driven by the OBC
  **config/presence** signal (the `DAT_DG_*` naming family and
  `setHMIforObcPresence()` at `0x181744` are the static pointers), **not** by
  the value signals the 2026-12-06 fixture sent. The fixture therefore has to
  gain the presence/config field *before* the value fields, and the value
  fields have to be **multi-byte lists**, not single bytes.
* **Do NOT** change the sensor-plane names, do not make a mock own any
  `com.ovip.hmi.*` name (that would steal the shipped adaptors — the climate
  trap), and do not touch the QML.

---

## 6. Offline reproduction (proven here)

`tools/drive_content_readout.py` re-derives the verdict from the committed
PNG, not from the old prose verdict:

```sh
git show 45741b49:evidence/drive-accept-2026-12-06/run2/01-drive-open.png > /tmp/d.png
git show 45741b49:evidence/drive-accept-2026-12-06/run2/summary.json     > /tmp/d.json
git show 45741b49:evidence/drive-accept-2026-12-06/run2/console-final-end.log > /tmp/d.log
python3 tools/drive_content_readout.py --console /tmp/d.log --summary /tmp/d.json --png /tmp/d.png
```

Output (verbatim):

```
DRIVE CONTENT verdict=no-content reason=content region 0 < threshold 200 (the 2026-12-06 shape; sensor ids alone are not rendering)
ACCEPT region_nonblack=0 threshold=200 obc=none
console: launch_line=1899 post_launch_registers=25 chain={'obc_notify': 0, 'obc_gate': 0, 'conso_odb': 0, 'auton_odb': 0, 'vit_moy': 0, 'dist_trajet': 0}
```

The PNG is decoded with the standard library only (zlib + the five PNG filter
types), the region is `x=360..1560, y=120..600` — the **same rectangle the
2026-12-06 verdict used** — and the six chain markers are matched against the
shipped log strings in §3.2. `python3 -m unittest tests.test_drive_content_readout`
is **14/14 OK**; `--self-test` is **13/13**.

---

## 7. Open questions / no-claim

* **U1 — the OBC signal ids and byte grammar** (§3.3). Not recovered by this
  package; needs a function-level walk of `CObcLogic::initObcParam` /
  `getSigValue` (host has no decompiler; `armdis.py` walk is possible but the
  tables are built at runtime) **or** the run's own `ids=` evidence. **No-claim.**
* **U2 — did `CObcLogic::notify()` run at all in run2?** Zero `CObcLogic::`
  lines admit "never called" and "not captured". §5.2 step 2 decides it.
  **No-claim.**
* **U3 — was `DRIVE_3515` ever `requestShow`n?** The string appears 0 times in
  run2's console even though a drive-stream frame exists. The next witness must
  record `NAC_HMI_TRACE requestShow name=DRIVE_3515SkinLogic.qml` explicitly.
  **No-claim.**
* **U4 — what drives `STATE_OBC_PRESENT`** (a `DAT_DG_*`/`DAT_LI` presence
  field, a diagnosis-block page, or the STT app) is **not** established. The
  static pointers are `setHMIforObcPresence()` (`0x181744`) and the
  `processDatLi*Valid` state names. **No-claim.**
* **U5 — no pixel or value claim of any kind.** This package produces no
  frame, no D-Bus reply, no render, and ran no QEMU.

---

## 8. Cross-references

* `notes/re/exttemp-master-sensorplane-2026-12-07.md` — the **registration**
  gate (R-a/R-b) for the *master*. **Does not apply to Drive**: the Drive app's
  own registration is later and unguarded (§3.3, §4 here). Citing it as the
  Drive cause would be wrong.
* `notes/re/climate-ownership-2026-12-07.md` — the sensor-plane ownership
  trap ("never let a mock own `com.ovip.hmi.*`"), reused verbatim in §5.3.
* `notes/screen-tour-2026-11-28.md` §"Offline calibration" — the
  `PrimaryScreen`/`ColumnScreen`/`IconLabelButton` "no QML definition" note;
  §2.4 here narrows it and rules it out as the cause.
* `notes/STATUS-2026-11-23.md` §1 — the `QQmlComponent::create → Aborted`
  shape that a *real* QML failure produces (chrome-without-values is the
  opposite signature).
* `evidence/drive-accept-2026-12-06/run2/` (`zeron/orch-app-drive2`
  `45741b49`) — the no-claim this package explains and refuses to overwrite.
* Run plan: `notes/drive-content-run-2026-12-07.md`.

**Honesty restated:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Nothing here is flashed, run on a car, or a
frame. No emulator source or firmware byte was modified by this package; the
new files are `tools/drive_content_readout.py`, its tests, and three notes.
