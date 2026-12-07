# Outside temperature — sensor encoding and availability reconciliation

**Lane:** `zeron/orch-wave-temperature` · **date:** 2026-12-06 ·
**Scope:** the outside-temperature data path only (sensor id 405 →
`CSensorFwkProxy` → `CExtTemperature` → `SettingsSharedMemory` →
`HmiAfwk.SettingsInterface` → `TemperatureGroup`). The Date/Time path and the
`DateTimeDisp` clock fixture are a different chain and are not touched here.
`vehicle_tested=false`, `installable=false`. No firmware/QML/binary bytes are
modified; the new data comes only from emulator-side fixtures.

**Bottom line:** the sensor mock and the shipped master disagreed about the
encoding of id 405, and the availability gate had never been supplied.
`CExtTemperature` reads a raw half-degree byte with a **+40 °C offset**
(`raw = C*2 + 80`), not tenths; the mock published `185` while claiming 18.5 °C,
which the shipped code reads as **52.5 °C**. Separately, the state machine only
leaves `EXT_TEMP_ABS` when the persistence key
`ERG_OVIP_AD4_BTEL_T_EXT_000` was already true at master start, so a later
sensor value could never make the group visible. Both are now addressed by a
pre-master, opt-in fixture plus a read-only run readout. **No runtime pass is
claimed:** the next gated run decides.

## 1. Sensor 405: raw half-degree with a +40 °C offset

The mock's old comment/value (`emulator-rt/guest-src/nac_mock_vehicle.c`) said
`405 = 185 = 18.5 °C (tenths)`. The shipped master says otherwise:

| shipped artefact | evidence | consequence |
|---|---|---|
| `CSensorFwkProxy::onNewSensorSignals` @ `0x3777b234` (`decomp/hmimaster-full.c`) | id `0x195` (=405) stores the **first byte** of the payload in `this+0x24`; no scaling | the sensor plane carries a raw byte |
| `CSensorFwkProxy::getTExtFilt` @ `0x377796e4` | returns that byte | `CExtTemperature` sees the raw value |
| `CExtTemperature::SM::get_DAT_LI_EXT_TEMP` @ `0x377b0e60` | `if (0xfa < raw) raw = 0x7fffffff` | raw `251..255` means *unavailable*; `0..250` is valid |
| `CExtTemperature::SM::do_STATE_EXT_TEMP_CELSIUS` @ `0x377b14f8` | `tenths = (raw - 0x50) * 5` | `raw = C*2 + 80`; raw 117 → 185 tenths = **18.5 °C** |
| `CExtTemperature::SM::do_STATE_EXT_TEMP_FAHRENHEIT` @ `0x377b1564` | `tenths = raw*9 - 400` | same raw, °F conversion |
| `TemperatureGroup::getTemperature` @ `0x96d0` in `libInternalApplicationGroupPlugin.so` | divides by 10, rounds when remainder > 4 | 185 tenths → displayed **19** |

So the historical value `185` is not 18.5 °C on this path: it is
`(185-80)*5 = 525` tenths = **52.5 °C**. The mock source now documents the
formula, logs `NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=… tenths=… source=…`, and
accepts `NAC_MOCK_EXT_TEMP_RAW=0..255`. Its **default stays 185** so an
unchanged lane reproduces the old input; `NAC_MOCK_EXT_TEMP_RAW=117` (after the
payload rebuild) or the existing `NAC_MOCK_VEHICLE_SIGNALS=405=117` (no rebuild
needed for the mock binary) supplies the correct byte. The latter is logged as
`NAC_MOCK_VEHICLE_EXTRA id=405 value=117 len=0`.

## 2. Availability is a pre-master persistence gate

`CExtTemperature::SM::SM` @ `0x377b201c` registers the key
`ERG_OVIP_AD4_BTEL_T_EXT_000` (and `ERG_OVIP_HMI_DAT_DG_ICE_WARNING_TEMP`).
The state machine at start does:

| state | code | SHM `ExtTempAvailability` |
|---|---|---|
| `EXT_TEMP_ABS` | `do_STATE_DISPLAY_SETTING` @ `0x377b1ba8`, `CKey::load` fails/false | **0** |
| `EXT_TEMP_UNAVAIL` | `do_STATE_EXT_TEMP_UNAVAIL` @ `0x377b1488` | **1** |
| `EXT_TEMP_AVAIL` | `do_STATE_EXT_TEMP_AVAIL` @ `0x377b1a90` | **2** |

`slt_Ch_DAT_LI_EXT_TEMP` @ `0x377b25a8` only continues when the current state is
2 or 3; from `EXT_TEMP_ABS` (state 1) a sensor 405 update is logged as a bad
state and ignored. That is why the key must exist **before** the master is
started: the emulator has no factory `/Data` partition, so the key is absent
in a default run and availability stays 0 forever.

The HMI predicate is an equality, not an inequality. `W2-VEHICLE-STATUS.md`
§1.3 said `getTemperatureAvailability()` returned `!= 2`; the shipped plugin
says otherwise. At `0x9b64` (`TemperatureGroup::getTemperatureAvailability`,
artifact sha256 `c6b05000…`, see below) the code does:

```
9ba0  blx  [vtable+0x60]      ; getExtTemperatureAvailability()
9ba4  mov  r2, #2
9bc8  subs r8, r7, r2         ; r8 = availability - 2
9bd0  rsbs r5, r8, #0
9bd4  adcs r6, r5, r8         ; r6 = (r8 == 0)
...
9d40  mov  r0, r5             ; return r6
```

i.e. **available only when availability == 2**. The QML gate is
`visible: temperatureGroup.isAvailable` in
`SETTINGS_0002_Group_OutsideTemperatureLogic_WHD.qml`.

### Fixture choice

The shipped registry (`usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`)
declares `ERG_OVIP_AD4_BTEL_T_EXT_000` with size 1 and **shipped default 00
(absent)**, responsible unit `ovip-core-ssw-diag-telecoding`. No shipped
document carries the owner car's coding, so `01` is an explicit **emulator
fixture choice**, not a claimed factory value. It is written through the real
PCL client, and every seed/read is logged.

## 3. What changed (opt-in only)

| file | change |
|---|---|
| `tools/make_rct_fixture.py` | declares `ERG_OVIP_AD4_BTEL_T_EXT_000` in the master RCT (`DEFAULT_RESOURCES`, type 0, read/write). Declaration only; no value |
| `emulator-rt/guest/assets/rct-localdb.itz` | regenerated from that builder (now 5 rows) |
| `emulator-rt/guest/assets/pcl-master-exttemp.txt` | **new.** One fixture line: `ERG_OVIP_AD4_BTEL_T_EXT_000<TAB>01`, header states it is an emulator fixture |
| `emulator-rt/guest/hmi-start.sh` | new pre-master, opt-in block (`NAC_RT_EXT_TEMP_AVAIL=1`): waits briefly for `pers_admin_svc`, verifies the master RCT exists, and writes the key with `libNacPclSeed.so` + `pclKeyWriteData` before `start_master_guarded`. Markers: `NAC_EXT_TEMP_AVAIL_SEED` / `_SKIP` |
| `emulator-rt/guest-src/nac_mock_vehicle.c` | documents the shipped formula and adds the opt-in `NAC_MOCK_EXT_TEMP_RAW` override + derived `NAC_MOCK_VEHICLE_EXT_TEMP` marker. The default stays the historical 185 (52.5 °C on this path); the run passes 117 |
| `tools/ext_temperature_readout.py` | **new.** Read-only causal-chain report/checker over `console.log`; `--check` fails closed; `--json` for witnesses. It flags `NAC_SETTINGS_SHM state=write` (the direct-SHM diagnostic) as a confounder |
| `tools/qemu_rt3.py` | forwards `NAC_RT_EXT_TEMP_AVAIL`, `NAC_RT_EXT_TEMP_WAIT` and `NAC_MOCK_EXT_TEMP_RAW` to the guest (the new knobs were otherwise silently dropped) |
| `tests/test_ext_temperature_fixture.py` | **new.** 14 offline tests: encoding, RCT declaration, fixture payload/gate/order, host env forwarding, readout pass/fail/confounder cases |

No value changes by default: the mock's id-405 default remains the historical
185, and the extra RCT row is a declaration without a payload. The fixture is
enabled only by `NAC_RT_EXT_TEMP_AVAIL=1`. The **fixture hook and asset require
the next `prepare_rt` / `./run-real.sh --build`** because they live in the guest
payload; the same build makes the new `NAC_MOCK_EXT_TEMP_RAW` knob available.
The observation below uses that knob (with the legacy-compatible
`NAC_MOCK_VEHICLE_SIGNALS=405=117` as the no-rebuild fallback).

## 4. Offline verification

```
$ python3 -m unittest -v tests.test_ext_temperature_fixture
Ran 14 tests ... OK
$ python3 -m unittest -v tests.test_rct_fixture tests.test_pcl_fixture_spec
... OK (test_pcl_fixture_spec still skips firmware-dependent cases when the
       firmware tree is not staged)
```

The tests pin:

* `raw 117 → 185 tenths → 19 °C` and `raw 185 → 525 tenths → 53 °C` (the old
  mock's real meaning);
* `raw > 250` is the unavailable sentinel, not a temperature;
* the RCT row is a local read/write key resource declared for
  `ovip-sys-hmi-uifwkmasterprocess`;
* the fixture payload is exactly `01` and the shipped registry default is `00`;
* the seed block runs after the RCT seed and before the master start, gated on
  `NAC_RT_EXT_TEMP_AVAIL=1`, `libNacPclSeed.so`, `resource-table-cfg.itz` and
  `pers_admin_svc`;
* the readout accepts a complete synthetic chain and fails closed on a missing
  fixture, a raw/observed mismatch, or an unavailable raw byte.

**No runtime claim:** none of the markers in §5 has been observed yet. The
`TemperatureGroup` strings (`Temperature recieved was:` etc.) exist in the
shipped plugin but have not appeared in any committed run log, which is exactly
the gap this package is meant to close.

## 5. Next observation (one gated run; guest payload rebuild required)

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 \
NAC_RT_SEED_RCT=1 NAC_RT_APP_SERVICES=1 \
NAC_RT_EXT_TEMP_AVAIL=1 \
NAC_MOCK_EXT_TEMP_RAW=117 \
sh tools/qemu_gate.sh ./run-real.sh --build --scale 2 \
  --run-dir evidence/ext-temperature-2026-12-06/run1
```

`--build` is required: `hmi-start.sh`, the RCT asset and the new
`pcl-master-exttemp.txt` are guest payload files. The build runs before the
guest boots; no other lane should share the host during it.

Then:

```
python3 tools/ext_temperature_readout.py \
  evidence/ext-temperature-2026-12-06/run1 --check
```

Acceptance for this lane (data path, not pixels): `--check` exits 0, with

```
NAC_EXT_TEMP_AVAIL_SEED key=ERG_OVIP_AD4_BTEL_T_EXT_000 value=01
NAC_PCL_SEED_READ key=ERG_OVIP_AD4_BTEL_T_EXT_000 len=1 hex=01
NAC_MOCK_VEHICLE_EXT_TEMP id=405 raw=117 tenths=185 source=NAC_MOCK_EXT_TEMP_RAW
[CExtTemperature::SM] action: do_STATE_EXT_TEMP_AVAIL
[CExtTemperature::SM] set_INFO_SET_EXT_TEMP_CFG: 2
[CExtTemperature::SM] set_INFO_SET_EXT_TEMP: 185 185
HMIMaster::sltExtTemperatureConfigChanged: 2
HMIMaster::sltExtTemperatureChanged: 185 0
SettingsImpl::updateExtTemperatureAvailability() mExtTemperatureAvailability: 2
SettingsImpl::updateExternalTemperature() mExtTemperature: 185
Temperature recieved was: 185 ; Temperature formated is: 19
Temperature availability is : 2
```

Interpretation table:

| observation | meaning | next step |
|---|---|---|
| `NAC_EXT_TEMP_AVAIL_SEED_SKIP` / no `PCL_SEED_READ` | fixture never ran (persistence/RCT absent) | check `NAC_RT_SEED_RCT=1`, `NAC_RT_APP_SERVICES=1`, `NAC_PCL_SEED_INIT rc` |
| seed ok, `DAT_DG_EXT_TEMP load error` | key not visible to `CKey::load` despite the write | read back the master RCT/resource table; do not add a sensor id |
| `do_STATE_EXT_TEMP_ABS` only | key loaded false or still absent | inspect the `NAC_PCL_SEED_READ` hex and the RCT row |
| `EXT_TEMP_UNAVAIL` | raw 405 is >250 or unit >=2 | check `NAC_MOCK_VEHICLE_EXT_TEMP id=405` and id 576 |
| `EXT_TEMP_AVAIL` but no `TemperatureGroup` line | master side ok, HMI/SettingsInterface side open | inspect `SettingsImpl::updateExtTemperatureAvailability` and the HMI `CTemperatureHandler` reconnect |
| all markers, formatted 19 | data path green | capture a real right-sidebar frame; pixel proof remains a separate acceptance |

**Do not combine this observation with `NAC_RT_STATUSLINE_FORCE=1` or
`libNacStatuslineShm` `settings-write`.** That diagnostic writes
`avail=0, temp=185` straight into `shared.hmicommon.syshmi.ovip`, bypasses
`CExtTemperature`, and uses the old value; its own comment calls 0
"available", which contradicts the shipped `== 2` predicate. The readout
reports such a run as `shm-standin` and fails `--check`. The real path is the
sensor id 405 → master → SettingsInterface chain above.

**Pixel claim is out of scope here.** Even a green readout does not prove the
right sidebar paints `19`; the status-bar capture/frame witness must still
produce the shipped-UI pixels. The clock chain remains separate and is not
affected by this fixture.

## 6. Evidence pins

* `libInternalApplicationGroupPlugin.so` sha256
  `c6b050004989b3e126b9583ae40cc00aa957775598cda959ce5681919b4f3282`
  (`TemperatureGroup::getTemperatureAvailability` @ `0x9b64`,
  `getTemperature` @ `0x96d0`).
* `libHMIMasterLib.so.1.0.0` / `libHmiAfwkService.so` symbols and log strings:
  `CExtTemperature::SM` states, `HMIMaster::sltExtTemperature*`,
  `SettingsImpl::updateExtTemperature*`;
  `decomp/hmimaster-full.c` function addresses as cited above.
* Registry row: `ERG_OVIP_AD4_BTEL_T_EXT_000;…;size 1;data 00;
  responsible ovip-core-ssw-diag-telecoding`.
* Regenerated RCT sha256:
  `d51f28936f231e546e1df647fad3e380e48bb2418caccc748aa35cd7009673c8`.
