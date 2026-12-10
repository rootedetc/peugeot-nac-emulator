# ICE mode (non-EV) vehicle configuration — provenance and implementation
(2026-12-10, offline)

**Lane:** `zeron/dec10-wave11-ice-mode`. **Mode:** OFFLINE static RE + host
fixture implementation. **No QEMU, no `prepare_rt` run, no firmware/QML/binary
edits.** Every claim below is labelled *static* (committed decomp / pinned
shipped strings), *observed* (committed evidence), *inference* (marked), or
*no-claim*.

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

---

## 0. Verdict

| question | answer | confidence |
|---|---|---|
| Why does the VM present as an EV in the Drive/Car tile? | The shipped Drive app renders its **hybrid skin** (tab set `Flow / Statistics / Advice / Charge`, observed in the committed open frames) because the telecoding plane its selector reads — above all the hybrid-presence key `ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000` — is **absent** in the emulator (PCL refuses it at runtime), and the emulator's existing ICE knobs (`NAC_RT_VEHICLE=ice` et al.) only gate emulator-side hooks and mock log markers; **no shipped read path ever sees an ICE value**. | *observed + static, key-level proven; the "absent → hybrid default" step is inference* |
| Which exact key(s) select ICE vs EV/Hybrid? | Key **identities** are proven from committed material (§2): `ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000` (the selector plane) and `ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000` (single-byte energy type, read by AndroidAuto and NavKit). | *static, proven* |
| Which exact **value** encodes ICE? | **No-claim.** No committed document carries a value for either key. The shipped registry CSV / `configurableDefaultData` documents live uncommitted on the owner Mac and carry no non-default energy coding for this build (per `tools/pcl_fixture_spec.py`'s registry handling). The byte encoding is therefore **operator-supplied**, never invented. | *no-claim* |
| What was implemented? | An opt-in ICE-mode PCL data fixture: `tools/ice_pcl_fixture.py` + declaration RCT `rct-factory-drive-ice.itz` + guest staging/seeding + env forwarding, following the proven ext-temp / privacy-byte patterns (§4). | *implemented, offline-tested* |

---

## 1. Symptom: the Drive/Car tile shows the hybrid screen

Committed frames show the Drive tile open with the **hybrid** tab row
`Flow / Statistics / Advice / Charge` (the `HYBRID_*` QML plane, §2):

| frame | sha256 (file) |
|---|---|
| `evidence/drive-obc-observer-2026-12-10-slot2/01-drive-open.png` | `dd5d9686…72047a06` |
| `evidence/wave5-drive-run3c-2026-12-09/zz-final.png` | `a8896d7e…7a67d4bb` |

The slot-2 run ran with the full existing ICE profile active — its console
prints `NAC_RT_VEHICLE_PROFILE kind=ice ev=0` — **and still rendered the
hybrid tabs**, with `NAC_TILE_EV_PANEL_UNKNOWN tile=drive reason=app_exited`.
That is the core finding: **the existing ICE-mode lane (commit `4de05b4`,
2026-11-28) gates only emulator-side hooks and mock markers; the shipped
Drive selector reads a data plane that lane never populates.**

## 2. Proven key identities (committed material only)

### 2.1 `ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000` — the selector plane

*Static:* the shipped `usr/lib/ovip/Vehicle/libPpsApplicationLogic.so.1.0.0`
carries this key string next to the `Hybrid present: ` log, and
`usr/lib/ovip/Vehicle/CarEasyApps/plugins/libVehicleDataProvider.so.1.0.0`
carries the same key plus `ERG_OVIP_DYNAMIC_{HYBRID,HYBRID_ECO,ZEV,EAWD}` and
`CEA.Engine.OtherEnergyType` / `CEA.LEV.*`; the Drive side consumers are
`getHybridPresence()` / `setElectricMotorPresence()` in
`libDriveHMILib.so.1.0.0` / `usr/lib/libdriveapi.so.1.0.0` with the
`Hybrid0110PanelID` registration. Source: `notes/UX-LOGS-VEHICLE-2026-11-28.md`
§A.3 (static string inventory of the pinned shipped tree).

*Observed:* the shipped code's PCL read of the key fails at runtime —
`evidence/apps-2026-11-28/apps-m5/console-final.log:1020` (and :1127):

```
PCL- log error V 2 [get_db_context => resource not in PRCT - not allowed to create shared resource : ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000]
```

*Inference (strong, labelled):* with the selector key unreadable and no
CEA/EV provider in the lane, the shipped app settles on its hybrid skin —
exactly what the frames in §1 show. Whether absence selects hybrid through a
default value, an unguarded panel registration, or the dynamic/CEA plane
instead is **not distinguished by committed material**; the runtime
witness (§5) is the discriminator.

### 2.2 `ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000` — the energy-type byte

*Static:* `decomp/libAndroidAutoAppLogic.c`, function
`connsvc::androidauto::al::CAAPVehicleInfo::readAAPVehicleInfo()` @
`0x37ee2ee4` (size 3220): `CAAPDiagnosis::readSingleByteKeyFromPCL(pCVar4, 0,
"ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000", (uchar *)(this + 0x12))` (read at
decomp line 105699; the byte is only ever logged:
`QTextStream::operator<<(local_50,(uint)(byte)this[0x12])`). No value
comparison exists anywhere in the committed decomp.

*Observed:* NavKit's `CPersistenceSetting` registers and reads the same key at
start and fails with Error -32 (undeclared):
`evidence/wave5-nav-run5wd-2026-12-09/console.log:1395/:1398`. The committed
genkit RCT fixture
(`emulator-rt/guest/assets/rct-nav-genkit.itz`, via `tools/make_rct_fixture.py`
`GENKIT_RESOURCES`) **declares** it (policy wt, type key, max 16 B,
responsible `genkit`) with **no payload**.

### 2.3 The value encoding — what is NOT proven

* No committed document carries a value for either key.
* `tools/pcl_fixture_spec.py` handles the shipped registry/factory documents;
  they carry no non-default energy coding for this build.
* The `ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000` byte that AndroidAuto logs is never
  branched on in the committed decomp.
* The A.3 inventory does not pin **which guest process** evaluates
  `HY_PRESENT` at boot (the PCL error line alone does not name the unit).

**Consequence:** no default byte is written anywhere. Payloads are opt-in,
operator-supplied, logged as fixtures end to end.

## 3. What already existed (audit)

`NAC_RT_VEHICLE=auto|ice|bev|phev|hev` (`tools/vehicle_profile.py`, commit
`4de05b4`) resolves a profile, exports `NAC_RT_VEHICLE_KIND` /
`NAC_RT_EV_ENABLED` / `NAC_MOCK_VEHICLE_POWERTRAIN`, gates `NAC_RT_HOOK_VEHICLE=`
scopes in `service-hooks.sh`, and `nac-tile-apps.sh` watches the Drive log for
hybrid-panel registration (`NAC_TILE_EV_PANEL_*`). The mock
(`emulator-rt/guest-src/nac_mock_vehicle.c`) validates the powertrain knob but
**gates no published signal with it** — the sensor plane (368 speed, 487 fuel,
755 mileage…) is powertrain-neutral either way. The witness lane already pins
ICE env on every Drive run (e.g. `notes/w5-fu2-drive-run3c-2026-12-09.md`).

The gap was the data plane: the Drive unit got only `rct-empty.itz`, and
`17-pcl-fixture.sh` did not know the Drive unit at all.

## 4. Implementation (opt-in, data-only)

| piece | what it does |
|---|---|
| `tools/ice_pcl_fixture.py` | host builder/validator. Builds the declaration-only drive RCT and composes the `libNacPclSeed` input; refuses to write a seed file without explicit operator bytes; refuses to run at all when the resolved profile declares an EV kind; `--check-seed` validates an existing file (only the two ICE keys, TAB/`=` form, 1..16-byte payload). |
| `emulator-rt/guest/assets/rct-factory-drive-ice.itz` | committed declaration RCT for `ovip-sys-veh-drive-app`: `ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000` + `ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000`, type key, no payload (sha256 `ae4ef515…34799af2`; regenerated by `prepare_rt`'s `build_ice_rct()`, needs no firmware tree). |
| `emulator-rt/guest/hmi-start.sh` | under `NAC_RT_SEED_RCT=1` + `NAC_RT_PCL_ICE=1`: adds the Drive unit to the staged units and stages the ICE RCT (marker `NAC_PCL_ICE_RCT`); without the knob the Drive unit keeps `rct-empty.itz` byte-for-byte. |
| `emulator-rt/guest/services.d/17-pcl-fixture.sh` | maps `ovip-sys-veh-drive-app` → `drive`; under `NAC_RT_PCL_ICE=1` composes `/tmp/nac-pcl-drive-ice.txt` from the operator bytes `NAC_RT_PCL_ICE_HY_PRESENT_BYTE` / `NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE` (decimal 0..255; **no default**) and marks `NAC_PCL_ICE_SEED … (EMULATOR FIXTURE, encoding unverified)`; with no bytes it prints `NAC_PCL_ICE_SEED_SKIP reason=no_operator_bytes` and skips the seeder for that unit. |
| `tools/qemu_rt3.py` | forwards `NAC_RT_PCL_ICE`, `NAC_RT_PCL_ICE_HY_PRESENT_BYTE`, `NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE` in the prefixed allowlist (next to `PCL_PRIVACY_BYTE`). |
| `tools/prepare_rt.py` | `build_ice_rct()` regenerates the committed asset on payload builds. |
| `tests/test_ice_pcl_fixture.py` | 15 offline tests: RCT declaration shape (exactly the two keys, 212-byte header, drive unit responsible), committed asset == generator output, seed composition/roundtrip/refusals, EV-profile guard, guest wiring greps, env-forwarding classification. |

The mechanism reuses the proven ext-temp fixture path end to end: RCT row
(`tools/make_rct_fixture.py` format) + `libNacPclSeed.so` → real
`pclKeyWriteData()`; the seeder logs every written key as
`NAC_PCL_SEED_READ`. No shipped byte is touched.

**Open runtime questions (not settled offline):** (a) which byte encoding,
if any, makes the shipped selector take the ICE skin; (b) whether the
declaration must be `storage=1` (shared) rather than the safe local form used
here — the 2026-11-28 master side-effect concern applies to the master unit,
not the Drive unit, but it is untested; (c) whether the hybrid default comes
from PCL absence or from the dynamic/CEA plane (§2.1 inference).

## 5. Pin-ready gated Drive witness command

Run from a lane worktree with the payload built
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` — **not run for this note**).
The ICE fixture is opt-in and inert without the two byte values; set them only
when you accept an explicitly-unverified encoding experiment. Expected new
markers: `NAC_PCL_ICE_RCT`, `NAC_PCL_ICE_SEED`, `NAC_PCL_SEED_READ` (per key),
and the discriminating `NAC_TILE_EV_PANEL_ABSENT` (vs the historical
`_UNKNOWN`/hybrid tabs).

```sh
ICE_HY_BYTE=<0..255>       # ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000 (encoding UNVERIFIED)
ICE_ERG_BYTE=<0..255>      # ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000 (encoding UNVERIFIED)
SLOT=<1..10>
cd <lane-wt> && EV=/tmp/ice-drive-$SLOT && mkdir -p "$EV" && \
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$SLOT \
NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_RT_CRASH_PRELOAD=1 \
NAC_RT_STATUSLINE_FORCE=0 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_APP_SERVICES=1 NAC_RT_FAKE_UNITS=1 \
NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 \
NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app \
NAC_RT_PCL_ICE=1 NAC_RT_PCL_ICE_HY_PRESENT_BYTE=$ICE_HY_BYTE \
NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE=$ICE_ERG_BYTE \
NAC_RT_VEHICLE_KIND=ice NAC_RT_EV_ENABLED=0 \
NAC_MOCK_VEHICLE_POWERTRAIN=ice NAC_MOCK_VEHICLE_DEFAULT=1 \
NAC_MOCK_VEHICLE_LOG_SENDS=1 \
'NAC_MOCK_VEHICLE_SIGNALS=368=252.33,404=0,755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0' \
SIX_TILES=drive SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0 \
SIX_APP_WAIT=300 SIX_HOME_WAIT=45 SIX_DEADLINE=1800 \
SIX_DUMP_WAIT=120 SIX_DUMP_RETRY_WAIT=60 SIX_EVIDENCE="$EV" \
NAC_PROFILE_DET=1 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Declaration-only variant (proves the RCT staging without writing any value):
same command with `NAC_RT_PCL_ICE=1` but **both byte vars unset**; expect
`NAC_PCL_ICE_RCT` + `NAC_PCL_ICE_SEED_SKIP reason=no_operator_bytes` and a
frame identical in meaning to today's hybrid default (no value changed).

**First run recommendation (no invented value):** run the declaration-only
variant and the witness with `NAC_RT_DLT=1`/app-log export to capture which
unit evaluates the selector; only then choose byte experiments.
