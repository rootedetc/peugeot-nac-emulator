# Climate CFG values — what enables `ST_CLIM_TYPING_CFG`, `ST_CLIM_AC_MAX_CFG`, `ST_CLIM_TEMP_MIX_CFG`, `ST_CLIM_TEMP_ADJUST_CFG`, 2026-12-11

**Lane:** `zeron/dec11-wave15-climate-cfg`. **Mode:** OFFLINE static RE only.
**No QEMU, no `prepare_rt`, no gate lock, no firmware/QML/binary byte touched**
— the firmware tree was opened read-only at
`/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`
(the repo `firmware/` symlink is not present in this worktree).
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Every runtime statement is a no-claim; what
follows is disassembly + the kept 2026-12-10 DLT capture.

**Question:** which non-255 values of the four climate CFG signals make
`ClimateApplication` enable its controls?

## 0. Answer (short)

| signal | carries | enabling value | evidence |
|---|---|---|---|
| `ST_CLIM_TYPING_CFG` | 1-byte PCL value | **exactly `1`** | `getTypingModeCfg` returns `value == 1`; flag = `!= 0` (§2.1) |
| `ST_CLIM_AC_MAX_CFG` | 1-byte PCL value | **exactly `1`** | `getClimAcMaxCfgValue` returns `value == 1`; flag = `!= 0` (§2.2) |
| `ST_CLIM_TEMP_MIX_CFG` | raw config byte | **no gate exists in shipped code** | consumer getter has zero callers (§3.1) |
| `ST_CLIM_TEMP_ADJUST_CFG` | raw config byte | **no gate exists in shipped code** | presence flag is test-hook-only; getter has zero callers (§3.2) |

`255` is never an enabling value: it is the diagnosis-server "key absent"
default (§1.3) and it fails both `== 1` comparisons. So the board's
"config signals still default to 255" is exactly the disabled state, and the
fix is to make the PCL reads return `01` for the two keys that do gate.

## 1. The delivery chain (all four signals arrive from PCL, not the sensor plane)

This is the correction to the open question U1 in
`notes/re/climate-ownership-2026-12-07.md` §3.4 ("where `ST_CLIM_*_CFG` is
written from is still unknown; it is neither telecoding nor the sensor plane"):
for these four it **is** telecoding, via the diagnosis server.

```
PCL key (1 byte, default 00 in the shipped registry)
  -> libDiagnosisService: CClimateDiagnosisServer::readSimpleOneByteParameters
     (one readSimpleOneByteParameter(param, 0, key) call per parameter)
  -> CClimateDiagnosisServer map; getValue(param) returns it,
     0xFF pre-filled default when the key read fails (the 255 we see)
  -> ClimateApplication (decomp/climate-app.c):
       CClimateAcFunctionLogic::initialize()   model[2]=getValue(1), model[3]=getValue(10)
       (second init, FUN_0005a360)             model[4]=getValue(13), model[5]=getValue(20)
       CTemperatureFunctionLogic::initialize() tmodel[0]=getValue(2), tmodel[1]=getValue(14)
  -> libClimateHMILib: ClimateAcFunctionBLAdaptor::init() seeds the BL members
     from the model by calling sltClimateAcFunctionNotification(2..5) directly
  -> libclimateapi: ClimateApiLowerLayerOvip::initClimateFunctions() sets
     featurePresence.* from the BL getters
  -> QML gates (climate-ownership-2026-12-07.md §2.3)
```

### 1.1 EClimateDiagnosisParameter -> PCL key (measured from the binary)

Recovered from `CClimateDiagnosisServer::readSimpleOneByteParameters`
(`libDiagnosisService.so.1.0.0`, `0x36bf9024`, sha256
`88aef92c0be2f615e55715d2923c698d6aaf167384cb115079f8a5518c132e7b`) by
resolving each call's PC-relative key string:

| param | PCL key | feeds |
|---|---|---|
| 1 | `ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001` | `ST_CLIM_TYPE_CFG` (model[2]) |
| 2 | `ERG_OVIP_BTEL_ATT_DG_TYPE_MIX_000` | `ST_CLIM_TEMP_MIX_CFG` (tmodel param 0) |
| 10 | `ERG_OVIP_D9Y_BTEL_ATT_DG_PRES_TYPAGE_000` | `ST_CLIM_TYPING_CFG` (model[3]) |
| 13 | `ERG_OVIP_DBI_BTEL_ATT_DG_PRES_AC_MAX_000` | `ST_CLIM_AC_MAX_CFG` (model[4]) |
| 14 | `ERG_OVIP_DFV_BTEL_TEMP_ADJUST_000` | `ST_CLIM_TEMP_ADJUST_CFG` (tmodel param 1) |
| 20 | `ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000` | statusline (model[5]) |

(The same function reads ~50 more climate params; only the relevant rows are
listed. Two artifacts of the recovery: param 4 is read twice — once with
`..._PRES_MONO_000` and once with `ERG_OVIP_DFY_BTEL_CLIM_AUTO_000` — and
param 8/9 are `..._REAR_LOCK`/`..._ENERGY_SAVER_PUSH`.)

All four keys of interest are 1-byte resources with shipped default `00` in
`usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`
(family `Telecoding_Fct_CLIM`).

### 1.2 The app-side init (decomp/climate-app.c, from the shipped `ClimateApplication`)

| decomp | address | what it does |
|---|---|---|
| `FUN_0005a76c` (`CClimateAcFunctionLogic::initialize`) | `0x5a76c` | `model[2] = getValue(diag,1)`; `model[3] = getValue(diag,10)` (`CClimateDiagnosisServer::getValue` calls at decomp lines 32866/32920) |
| `FUN_0005a360` (second init) | `0x5a360` | `model[4] = getValue(diag,0xd)`; `model[5] = getValue(diag,0x14)` (lines 32659/32709) |
| `FUN_0004918c` (`CTemperatureFunctionLogic::initialize`) | `0x4918c` | `tmodel[0] = getValue(diag,2)`; `tmodel[1] = getValue(diag,14)`; `tmodel[5] = 0` (constant); `tmodel[6] = getValue(diag,39)` (raw disassembly at `0x49440`-`0x495dc`) |

The model index = `CGlobal::EClimAcStateHmiVar` value, pinned by the jump
table in `ClimateAcFunctionBLAdaptor::sltClimateAcFunctionNotification`
(`libClimateHMILib.so.1.0.0`, `0x378e88bc`-`0x378e88dc`, sha256
`af55c63b26a11852a126c8d99c8f61fc8998a67efa84a85278ed8d6e5f3099ce`):
`0=updateAirConditioningState, 1=updateAirConditioningMaxState,
2=updateclimTypeCfgValue, 3=updateTypingModeCfg, 4=updateclimAcMaxCfgValue,
5=updateclimStatusLinecfg`.

`ETempFunctionParameter` numbering is pinned two ways:
(a) the enum name blob in `ClimateApplication` (file offset `0xb464d`) reads
`INVALID_TEMP_PARAMETER, ST_CLIM_TEMP_MIX_CFG, ST_CLIM_TEMP_ADJUST_CFG,
ST_CLIM_TEMP_VALUE_FRONTLEFT, ...`;
(b) the startup DLT set order
(`set(ST_CLIM_TEMP_MIX_CFG,255)` → `set(ST_CLIM_TEMP_ADJUST_CFG,255)` →
`set(ST_CLIM_TEMP_CHGT_SLIDER,0)`, `evidence/climate-g4-filtered-dlt-2026-12-10-slot3/app-logs/nac-dlt-receive.log`
lines 109-111) matches the init order param 0, param 1, param 5 only when
`MIX=0, ADJUST=1, CHGT_SLIDER=5` (i.e. `INVALID` carries an explicit
non-zero value; the seat-heating cross-check `0x28e->8`, `0x286->9`,
`0x290->10` in `processSeatHeatingSignal` is consistent with the same
numbering read as HEATING_LEFT/RIGHT, AIRFLOW_LEFT/RIGHT).

### 1.3 Where the 255 comes from (measured, not guessed)

`CDiagnosisServer::getDiagnosisValue` (`libDiagnosisService.so.1.0.0`,
`0x36c0117c`) pre-fills the caller's byte with `mvn r2,#0; strb r2,[r8]`
(= 0xFF) at `0x36c011d4` before attempting `pclKeyReadData` (`0x36c011c0`).
If the key has no payload in the emulator's RCT (the fixture declares the
keys but seeds no value for them), the 0xFF survives and is stored as the
parameter value — exactly the `value: 255` the kept run shows for all four
signals (`evidence/climate-g4-filtered-dlt-2026-12-10-slot3/app-logs/nac-dlt-receive.log`
lines 109-110, 112-113, 115-116). `ST_CLIM_TYPE_CFG` reads `1` in the same
capture (line 114) because the fixture does seed
`ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001 = 01`
(`emulator-rt/guest/assets/pcl-climate.txt`).

## 2. The two gates that exist

### 2.1 `ST_CLIM_TYPING_CFG` = 1 → `featurePresence.typingMode` → OPTIONS panel

* `ClimateAcFunctionBLAdaptor::getTypingModeCfg`
  (`libClimateHMILib.so.1.0.0` `0x378e7f94`): reads member `[this+0x20]`
  (written raw by `updateTypingModeCfg`, `0x378e8744`: `str r1,[r0,#0x20]`)
  and returns `value == 1` — the `subs r1,r5,#1; rsbs r0,r1,#0; adcs r0,r0,r1`
  sequence at `0x378e80b4`-`0x378e80c8` is the "== 0 after subtracting 1"
  idiom. Anything other than exactly 1 (0, 2, 3, ..., 255) returns 0.
* `ClimateApiLowerLayerOvip::initClimateFunctions`
  (`libclimateapi.so.1.0.0` `0x3787621c`, sha256
  `1bf64ed1651490db6f1bb8c04ff82ea30b5db4ff302a53d0cd78ec607723fd51`):
  `0x378763c4` calls the getter, `subs r5,r0,#0; beq` skips, else
  `setTypingMode(true)` at `0x378763dc`. So the flag is
  `getTypingModeCfg() != 0` = (`ST_CLIM_TYPING_CFG` **== 1**).
* QML: `typingMode` gates the OPTIONS panel entry
  (`CLIMATE_OPTIONS.qml:29`, per `notes/re/climate-ownership-2026-12-07.md` §2.3).

### 2.2 `ST_CLIM_AC_MAX_CFG` = 1 → `featurePresence.maxAirConditioning` → MAX A/C button

* `ClimateAcFunctionBLAdaptor::getClimAcMaxCfgValue` (`0x378e7b6c`): same
  shape — reads member `[this+0x18]` (written raw by
  `updateclimAcMaxCfgValue`, `0x378e86b4`), returns `value == 1`
  (`0x378e7c8c`-`0x378e7ca0`).
* `initClimateFunctions`: `0x37876244` getter → `0x3787625c`
  `setMaxAirConditioning(true)` only when non-zero.
* QML: `maxAirConditioning` gates the MAX A/C button
  (`CLIMATE_0061:116`, `CLIMATE_0053_BottomArea:94`).

So: **the enabling value for both is exactly `1`** — not "any non-255", and
not "non-zero" at the signal level (a raw `0x02` also disables).

## 3. The two that gate nothing (the gap, stated precisely)

### 3.1 `ST_CLIM_TEMP_MIX_CFG` (ETempFunctionParameter 0, PCL `..._TYPE_MIX_000`)

The value reaches `CTemperatureFunctionModel` param 0 raw (255 = absent).
The only dedicated getter, `TemperatureFunctionBLAdaptor::getClimateTempMixCfg`
(`libClimateHMILib.so.1.0.0` `0x378e2ab4`), returns member `[this+0x20]`
raw — and **has zero callers** in `libclimateapi`, `libClimateHMILib`,
`libdeclarative_climateapiplugin`, `libClimateApplicationGroupPlugin` and the
`ClimateApplication` binary (dynsym cross-check, no `bl` to its PLT). The
model value is read inside `CTemperatureFunctionLogic` arithmetic
(`FUN_0004565c` etc.) with no `== 255`/`!= 255` gate. **No shipped comparison
turns this value into a control enable**; which byte value "enables" anything
is therefore not determinable from the shipped code, and none of the 21
`featurePresence` flags reads it.

### 3.2 `ST_CLIM_TEMP_ADJUST_CFG` (ETempFunctionParameter 1, PCL `..._TEMP_ADJUST_000`)

Same picture, confirmed twice: `featurePresence.tempAdjustment` has **no
production setter** — its only caller is
`ClimatePresenceTest::setTempAdjustment` (`0x378661ec`, already recorded in
`tools/climate_feature_presence.py` FLAG_ROWS) — and
`TemperatureFunctionBLAdaptor::getClimateTempAdjCfg` (`0x378e2838`, returns a
`QVariant`) also has zero callers. The value does reach the status-line group
as a string (`IClimateHMIService::sgnClimtempAdjustcfg(QString)` →
`ClimateGroup::sltClimtempAdjustcfg` in `libClimateApplicationGroupPlugin.so`),
which displays, not gates. **No enabling value exists.**

## 4. What this means for the emulator (pin-ready command)

The two live gates are fed by PCL, so the fix is fixture-side (emulator data
only, no firmware edit): seed `01` for the two keys. They are already declared
in the climate RCT (the fixture declares every registry key; these two match
the `CLIM` filter in `tools/pcl_fixture_spec.py::registry_defaults`), so the
change is exactly:

* `tools/pcl_fixture_spec.py`: add to `CLIMATE_FIXTURE_PRESENT`
  `ERG_OVIP_D9Y_BTEL_ATT_DG_PRES_TYPAGE_000` and
  `ERG_OVIP_DBI_BTEL_ATT_DG_PRES_AC_MAX_000` (the fixture-01 list is a
  documented emulator choice, not car coding — keep that comment true);
* `emulator-rt/guest/assets/pcl-climate.txt`: the same two keys with `01`;
* rebuild the payload (`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`) and re-run.

`ST_CLIM_TEMP_MIX_CFG` / `ST_CLIM_TEMP_ADJUST_CFG` stay at their shipped
default: there is no gate to satisfy, and inventing a value would claim
semantics the shipped code does not have.

Gated run (unchanged from `notes/climate-r1-run-2026-12-07.md` §3, slot chosen
by the lead; 2 slots during the build):

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_MEM=512M sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-12-11/cfg-run1 --secs 900 \
  --run-dir /tmp/nac-clim-<slot> --luc-unit ovip-sys-veh-climate --probe-mode none
```

Success lines to grep (decision rule):

* `getHmiParameter(... ST_CLIM_TYPING_CFG) value: 1` and
  `getHmiParameter(... ST_CLIM_AC_MAX_CFG) value: 1` in the DLT/app log
  (was 255 in `evidence/climate-g4-filtered-dlt-2026-12-10-slot3/`);
* the frame, if any, stays subject to the §6 accept rule of
  `notes/climate-r1-run-2026-12-07.md` — pixels + R1, never pixels alone.

Until that run: `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. The values above are static facts about the
shipped binaries, not a claim that the screen renders.

## 5. Provenance

| artifact | sha256 (prefix) | role |
|---|---|---|
| `usr/lib/libclimateapi.so.1.0.0` | `1bf64ed1…` | `initClimateFunctions` comparisons (§2) |
| `usr/lib/ovip/Vehicle/ClimateHMILib/libClimateHMILib.so.1.0.0` | `af55c63b…` | BL getters `== 1` tests, update/jump-table (§1.2, §2) |
| `usr/lib/ovip/Vehicle/libDiagnosisService.so.1.0.0` | `88aef92c…` | param→key map, 0xFF default (§1.1, §1.3) |
| `usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication` | `c53c7bce…` | app-side init + plane handlers (decomp/climate-app.c) |

The first two and the fourth match the pins in
`notes/re/climate-ownership-2026-12-07.md` §1.1 (same build). Disassembler:
system `objdump` (Apple LLVM 21, ELF32 little-endian ARM) — the repo-local
`tools/armdis.py` was not needed.
