# Climate `featurePresence` — flag ↔ key ↔ signal (offline), 2026-11-29

Companion to `notes/climate-handover-2026-11-29.md` and §C.7 of
`notes/data-providers-2026-11-28.md`. **Offline only: no QEMU was run, no
firmware was written.** `vehicle_tested=false`, `installable=false`.

Tool: `tools/climate_feature_presence.py` ·
Tests: `tests/test_climate_feature_presence.py` (19, all offline) ·
Commit: `7db220e` on `zeron/fleet2-climate-features`.

## The finding that changes the plan

**`featurePresence` never reads telecoding.** `ClimateApplication` and
`libClimateHMILib.so.1.0.0` import no `pcl*` symbol and reference no `ERG_*`
key. So the ten `01` bytes in the climate RCT fixture cannot turn a single AC
control on, and "seed the PCL keys" is not a route to the AC screen. The flags
are filled from adaptor members the vehicle plane updated.

The one real telecoding path in climate is
`libplf_coding_climatefunction.so.1.0.0`, which reads
`ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000` (plus `…_DUR_BTEL_CLIM_PRECOND_000`,
`…_CLIM_PRECOND_PHEV`) and writes `/opt/ovip/climate`. In this build its only
consumer, `ConditionPathExists=/opt/ovip/climate` in
`ovip-sys-veh-climate.service`, is **commented out** — the unit starts either
way, so that key gates nothing. A test fails if a future build re-enables it.

## The table (21 flags, which is the whole surface)

`ClimateApi.featurePresence` is 21 bool properties — read from the
`ClimatePresence` meta-object in `libclimateapi.so.1.0.0`, first property
`tempAdjustment`. All are set in
`ClimateApiLowerLayerOvip::initClimateFunctions()` (or re-evaluated in a
`slt*` slot), each from one adaptor getter:

| flag | set at | plane key | kind |
|---|---|---|---|
| airflowByLevelByIncDec | init `0x378763ec`/`0x37876540` | `ST_CLIM_AIRFLOW_BY_INC_CFG` **and** `…_BY_LEVEL_CFG` (both non-zero) | CFG |
| airFlowLevel0 | init `0x37876418` | OFF-button CFG (wired to the level-0 property) | STATE |
| autoMode | init `0x378762b4` | `ST_CLIM_AUTO_CFG` | CFG |
| airConditioning | init `0x37876438` | `ST_CLIM_AIR_CONDITIONING`, display 0..2 ∧ zone type | STATE |
| cleanCabin | slot `0x37875ff8` | `INFO_AirQuality_CFG` | CFG |
| airRecycling | init `0x378762dc` | `ST_CLIM_AIR_RECYCLING_CFG` | CFG |
| maxAirConditioning | init `0x37876244` | `ST_CLIM_AC_MAX_CFG` | CFG |
| typingMode | init `0x378763c4` | `ST_CLIM_TYPING_CFG` | CFG |
| rearOnMode | init `0x37876374` | `ST_CLIM_REAR_ONOFF_CFG` | CFG |
| rearLock | init `0x37876304` | `ST_CLIM_REAR_LOCK_CFG` | CFG |
| mono | init `0x37876354` | `ST_CLIM_MONO_CFG` (**`== 2`**) | CFG |
| energySaver | init `0x3787632c` | `ST_CLIM_ENERGY_SAVER_CFG` | CFG |
| aqsMode | init `0x3787639c` | `ST_CLIM_AQS_CFG` | CFG |
| head/body/feetPosition | init `0x3787626c` | `ST_CLIM_AIRFLOW_DIRECTION_ADJUST_CFG` | CFG |
| climateOptions | slot `0x3787006c` | OR of six (below) | derived |
| monoMode | slot | `getClimMonoZoneMode` (current mode, not CFG) | STATE |
| tempAdjustment | test hook only | `ST_CLIM_TEMP_ADJUST_CFG` | CFG |
| climateProgrammingEnabled/Visible | other object | `Wave4::ClimateProgrammingBusinessApp` | derived |

`climateOptions` = `typingMode≠0 ∨ aqsMode≠0 ∨ mono==2 ∨ rearLock≠0 ∨
rearOnMode≠0 ∨ airQuality≠1`.

## Four flags that were being carried but are **not** presence flags

`heatedSeat` (lives on `ClimateApi`/`ClimateGroup` — the seat buttons in the
owner photos come from the ClimateGroup screens, i.e. the
`libClimateApplicationGroupPlugin` tree), `statusline` (the
`CClimateDefinitions` StatuslineStruct), `offButton` (no such property; its
getter feeds `airFlowLevel0`), `zoneType` (no such property).

## Run plan (after fleet-climate's run7; needs the gate and the lead's GO)

Signal names do not cross D-Bus (the plane is id-based), so a key↔id binding
can only come from the app's own `Received signal <NAME> with value: N` line,
with N the value we published. Therefore:

1. `NAC_MOCK_VEHICLE_DEFAULT=0` pass (absence baseline): every CFG flag 0,
   `climateOptions` 0.
2. Publish distinct values for the registered ids and compare: only flags whose
   keys appeared in the log may flip.
3. Cross-check `climateOptions` against the OR of six in both passes.

Declared no-claim up front: `airFlowLevel0`/`airConditioning`/`monoMode` are
state-flavoured; `tempAdjustment` has no production setter;
`climateProgramming*` come from another object; any key that never appears.

Exact command and decision rules: `python3 tools/climate_feature_presence.py
--plan`.

## Housekeeping

Committing was blocked by a pre-existing unmerged tracked build artifact
`emulator-rt/build/bridge.o` (instant-boot lane, commit `231a50f`). Resolved by
taking the HEAD side of that file only, with the lead's approval; nothing else
in the instant-boot lane was touched. That artifact should probably stop being
tracked.
