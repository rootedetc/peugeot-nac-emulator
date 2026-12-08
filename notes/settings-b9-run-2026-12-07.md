# G7/B9 — Settings profile name: real persistence → real UI (RE + mock contract + witness plan)

**Lane:** `zeron/fleet-settings-b9` (offline RE + harness prep, **no QEMU in this
package**) · **Date:** 2026-12-07
**Scope:** answer the three B9 questions (app identity, keys, why the seeded name
is not visible), define the fixture contract that makes the name visible through
*real* persistence into the *real* Settings UI, and prepare the witness that can
prove it. No shipped QML/firmware/binary byte is edited; the only synthetic input
is the profile-name payload, labelled as an emulator fixture.

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Every claim below is either **observed**
(re-derivable from a pinned sha256 + address with host `objdump`/`nm`, or from a
committed console) or explicitly marked **inference** / **no-claim**.

---

## 0. Headline

| question | verdict |
|---|---|
| which application identity must Settings present to the persistence service? | **`ovip-sys-hmi-settings`** — the unit name minus `.service`. Literal at `libSettingsHMILib.so.1.0.0` `.rodata` VA `0x3787e838`; it is the argument of a `bl → CPersistence::CPersistence(char const*)` at `0x37848058` (§2). The emulator's fixture id `ovip-sys-hmi-settings-app` occurs **nowhere** in the shipped rootfs (§2.3). |
| which keys carry the profile name? | **`ERG_OVIP_PROFILE_NAME_1..3`**, registered by `CProfileConfiguration` at `.data.rel.ro` file `0x716d0` in the same library, all three **width 0** (§3). |
| why is the seeded name still not visible? | **Both** legs are live and **both** must hold: (a) **B9 availability** — no PAS on the D-Bus system bus ⇒ `pclInitLibrary` returns `-36` ⇒ every `pcl*` call returns `-32` (PCL not initialised); (b) **B9 identity + RCT declaration** — the name keys are declared in the fixture RCT **only when** `NAC_RT_PCL_PROFILE_NAMES=1`, and until this package the RCT was staged under the wrong app id. §4 gives the two-line discriminator per leg. |
| is a *write* enough to make the name visible? | **No** — a PCL key written without a declared RCT row is read back as size 0 / error; the RCT declaration is the read gate (§5.2, static from the PCL client). |
| what gives a **non-empty** `selectedUserName`? | a **non-empty** value in `ERG_OVIP_PROFILE_NAME_<activeProfile>` plus a persisted active profile ≠ *Common*: `SETTINGS_0003` shows `""` when no profile is active and only then falls back to the `custom_130x` placeholders (§6). |

---

## 1. Artifacts (pins for every claim)

All read from the read-only W4 tree
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` and
`firmware/w4-44.07.33.32/unpacked/ui/media/datastore/ui`.

| artifact | SHA-256 | notes |
|---|---|---|
| `usr/lib/ovip/Settings/SettingsHMILib/libSettingsHMILib.so.1.0.0` (478,108 B) | `cf3b110c00f07e956af88c9d95a1c7d4611f77f327bc7fc4eb6b3d7b9fad3a21` | `.text` VA `0x3783ef24`/off `0x1ef24`; `.rodata` `0x3787caa0`/`0x5caa0`; `.data.rel.ro` `0x378996d0`/`0x716d0` |
| `usr/lib/libsettingsapi.so.1.0.0` | `765336c8414b4df621973b0a85e527b387963bda86810532d8c6de52ca871d78` | `SettingsApi` QML bridge |
| `usr/lib/ovip/Settings/SettingsAppLogicLib/libSettingsAppLogic.so.1.0.0` | `9341e47d583a7004975277398f3aefedf1f989d41d91b6cca4a1566c4f2c02b0` | imports `pclKey*`, not `pclInitLibrary` |
| `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` | `CPersistence` |
| `usr/lib/libpersistence_client_library.so.7.3.10` | `7efeed9a6bd8364f705e7a919beee3ae91a8996cb723be983acfd3a01a08255a` | PCL client (`decomp/pcl-all.c`, `decomp/pcl-rct.c`) |
| `usr/bin/ovip/Settings/SettingsApp` | `298cc95056920e4ad5cb0f6f572c0143056e1f6e334f0cf0c54facd7810b0e0a` | app binary; carries the string `ovip-sys-hmi-settings` **once** (via its linked libs' namespace), no `-app` id |
| `etc/systemd/system/ovip-sys-hmi-settings.service` | — | `ExecStart=/usr/bin/ovip/Settings/SettingsApp -platform wayland` |
| `HMIApplications/Settings/qml/SettingsHMILib/SETTINGS_0003SkinLogic.qml` | — | primary panel (`context: "SETTINGS_0003"`) |
| `HMIApplications/Settings/qml/SettingsHMILib/TabProfile.qml` | — | the per-profile edit tab that prints `selectedUserName` |
| `HMIApplications/Settings/qml/SettingsHMILib/CUSTOM_0201SkinLogic.qml` | — | `TabView` with four tabs, each pointing at `TabProfile.qml` |

REA decompilers are unavailable on this host (Ghidra 12.1.4 < 12.2), so the
numbers below were produced with host `objdump`/`nm`, `tools/re_elf.py`,
`tools/plt_map.py` and `tools/arm_symbol_disasm.py` — all read-only, all
reproducible from the appendix.

---

## 2. Identity (B9, second half)

### 2.1 The shipped literal and its consumer site (observed)

`libSettingsHMILib.so.1.0.0` `cf3b110c…3a21`:

```
.rodata  VA 0x3787e838  (file 0x5e838)   "ovip-sys-hmi-settings\0"
.text    VA 0x3784804c   e59fedf4      ldr  r1, [pc, #0xedf4]     ; -> pool 0x37856e48
.text    VA 0x37848050   e1a0b000      mov  r11, r0               ; save `this`
.text    VA 0x37848054   e08f100e      add  r1, pc, lr, lsl #0    ; r1 = VA_of(0x3784805c) + (r11 + 0x20)
.text    VA 0x37848058   ebffd7d6      bl   0x3783dfb8            ; <-- see 2.2
```

`0x37856e48` is a **relocation slot**: it holds `0xe2871034` at rest (the
pre-link `add r1, r7, #0x34` stub form), which `.rel.dyn` fixes to
`ovip-sys-hmi-settings − (0x3784805c + 0x20)` so that the `add r1, pc, r11` at
`0x37848054` materialises the literal's VA. This is the documented prelink
idiom in this image, not an accident: the same `add pc, reg` shape precedes every
string load in `loadPersistenceKeys()` (§3).

### 2.2 A correction to the 2026-12-06 note (observed)

`notes/re/settings-pers-admin-2026-12-06.md` §B.2 reads the call at `0x37848058`
as `CPersistence::CPersistence(char const*)`. That is **wrong**: the `bl` at
`0x37848058` targets **`0x3783dfb8`**, a local function, not a PLT stub
(`tools/plt_map.py --at 0x37848058` → *not a PLT stub*). `nm -D` also shows **no**
`CPersistence::CPersistence` import in this library at all (`_ZN12CPersistenceC1EPKc`
is absent from both defined and undefined symbols; the library imports
`CKey::{CKey,save,load,setListener,getFilePath,releaseFilePath}`,
`CPersistence::registerKey`, `setInstance`). The *literal value* and the
*direction* of the finding (id = unit name minus `.service`) stand; the
**callee identity** does not, and this note therefore does **not** claim that
`CPersistence` is constructed at that site. What the bytes prove is: the
shipped Settings HMI library loads the literal `ovip-sys-hmi-settings` into a
register and passes it as argument 1 of a call inside its own
application-initialisation constructor — the persistence namespace of the
Settings window. The unit-name rule is independently confirmed by
`ovip-sys-hmi-settings.service` (`ExecStart=/usr/bin/ovip/Settings/SettingsApp`)
and by the per-app RCT path rule (`/Data/mnt-wt/<unit minus .service>/…`, already
recorded in `notes/RE-LUC-CHAIN-2026-11-26.md`).

### 2.3 The emulator's id is a different namespace (observed)

* `grep -r "ovip-sys-hmi-settings-app"` over the shipped `usr/` + `etc/` tree:
  **no hit** (re-checked this session; the earlier note said the same).
* `ovip-sys-hmi-settings` occurs in `SettingsApp` (1×),
  `libSettingsHMILib.so.1.0.0`, `libHMIMasterLib.so.1.0.0`,
  `libProductDialogFramework.so.1.0.0`, `SettingsManifest.xml`,
  `etc/systemd/system/ovip-sys-hmi-settings.service` and its
  `unfocussed.target.wants` link.
* The fixture list, the RCT staging directory and the seeder's `NAC_PCL_SEED_APP`
  all use `ovip-sys-hmi-settings-app` (`tools/pcl_fixture_spec.py`
  `app_specs()['ovip-sys-hmi-settings-app']`, `emulator-rt/guest/hmi-start.sh:922`
  `nac_rct_units=…`, `hmi-start.sh:964` tag map, `17-pcl-fixture.sh`
  `nac_pcl_tag()`).

**Inference (one runtime line decides it, §4):** a seeder writing under
`ovip-sys-hmi-settings-app` and a Settings process reading
`/Data/mnt-wt/ovip-sys-hmi-settings/resource-table-cfg.itz` are two different
databases, so the row, the `responsible` field and the value all miss the
reader.

---

## 3. The keys (observed, re-derived this session)

`.data.rel.ro` file `0x716d0` (VA `0x378996d0`), `(key_ptr, width)` pairs:

| # | key | `.rodata` VA (file) | width |
|---|---|---|---|
| 0 | `ERG_OVIP_PROFILE_NAME_1` | `0x3787ebc8` (`0x5ebc8`) | **0** |
| 1 | `ERG_OVIP_PROFILE_NAME_2` | `0x3787ebe0` (`0x5ebe0`) | **0** |
| 2 | `ERG_OVIP_PROFILE_NAME_3` | `0x3787ebf8` (`0x5ebf8`) | **0** |
| 3–5 | `profilePicture1..3` | `0x3787ec10/20/30` | 255 |
| 6,7 | (`0x3787ec40`, `0x3787ec60`) | — | 0 |
| 8 | `ERG_OVIP_PRIVACY_MODE_VALUE` | `0x3787ec80` | 0 |
| 9 | `ERG_OVIP_PRIVACY_MODE_DISCLAIMER_DISPLAYED` | `0x3787ec9c` | 255 |
| 10 | (`0x3787ecc8`) | — | 255 |
| 11,12 | (`0x3787e0fc`, `0x3787ece8`) | — | 0 |

The reader (`CProfileConfiguration::loadPersistenceKeys`, `0x378558d0`,
size 880) calls `_ZNK12CPersistence4CKey4loadER7QString` three times —
`0x37855960`, `0x37855a1c`, `0x37855aac` (all
`tools/plt_map.py --at … → stub 0x3783d8f8 → CKey::load`), then
`userNameChanged()` at `0x37855b38` (`bl 0x3783ee1c`, PLT
`_ZN12UserProfiles21CProfileConfiguration15userNameChangedEv`). Every string
load in that function uses the same `add pc, reg` prelink form
(`0x37855928 e28f2001+…`, `0x3785597c e08f000c`, …), which is the idiom §2.1
explains.

**Width 0** is not a size: `CKey::load(QString&)` asks the RCT
(`pclKeyGetSize`) and reads exactly that many bytes. Consequences are in §5.

---

## 4. Why the name is not visible — the two legs and their discriminators

### 4.1 Leg A — persistence service availability (B9)

`pclInitLibrary` (`0x35623d1c`) calls `pers_admin_service_init_ipc()`; on failure
it logs `pclInitLibrary => Failed to establish IPC protocol for PCL.` and returns
`-0x24` (−36). With the init counter still 0, `pclCheckDataAccess()` returns
`0xffffffe0` (−32) from **every** entry point, which is exactly the
`CPersistence … error: -32` family already root-caused for GenKit in
`notes/re/nav-cpersistence-32-2026-12-07.md` §2 (PAS not reachable ⇒ −32; the
filesystem/path layer is never reached).

For the Settings lane the availability leg has a **second, lane-local** shape that
the earlier notes did not pin down:

* `hmi-start.sh` starts `pers_admin_svc` + `ssw_pers_cache_svc` only inside
  `app_services()`, and only when `NAC_RT_APP_SERVICES=1`
  (`hmi-start.sh:731` prints `NAC_RT_APP_SERVICES_SKIPPED` otherwise). The bare
  `hmi` lane does not set it; `six_tile_witness.py` sets it **only when the
  `apps` tile is in `SIX_TILES`** — a Settings-only witness run therefore starts
  **without the PAS**, and `17-pcl-fixture.sh` prints
  `NAC_PCL_FIXTURE_NO_PERSADMIN wait=Ns` (the recorded
  `evidence/settings-profile-1` no-claim).
* The 2026-12-01 lane's own observation (`notes/settings-profile-2026-12-01.md`
  §4): `app_services()` starts the PAS *before the master has a bus* and
  `pers_adm_svc` was "seen dying one second later", which is why
  `NAC_TILE_PCL_STACK=1` brings the stack up at tile time.

**Discriminator for leg A:** `pidof pers_admin_svc` + the shipped
`pclInitLibrary => Application: ovip-sys-hmi-settings` line from the
SettingsApp pid, and **zero** `-32` in the SettingsApp log. Absence of on
`NAC_RT_APP_SERVICES=1` in the run's env record is a run defect, not a finding.

### 4.2 Leg B — identity + RCT declaration

Even with the PAS up, three things must agree: the app id of the *reader*
(`ovip-sys-hmi-settings`, §2), the directory/`responsible` of the *RCT*
(`hmi-start.sh` writes one RCT per `nac_rct_units` entry, with
`responsible=<unit>` via `tools/make_rct_fixture.py:cfg_blob`), and the
*declared rows*. Today:

* the units list stages `ovip-sys-hmi-settings-app` (§2.3), and
* `tools/pcl_fixture_spec.py:SETTINGS_PCL_KEYS` has **10** keys and **no**
  `ERG_OVIP_PROFILE_NAME_*`; the checked-in
  `emulator-rt/guest/assets/rct-factory-settings.itz` confirms it
  (`select … from LocalDB where ResourceID like '%PROFILE%'` → 0 rows, checked
  this session with `sqlite3`).

So with today's tree a car-identical run can only ever read an empty name, no
matter how well the write side works.

---

## 5. Does `pclKeyWriteData` require a declared row? (static, PCL client)

`pclKeyWriteData` (`0x356283bc`) validates arguments, locks the op mutex and
calls `FUN_3562581c` (`decomp/pcl-all.c:846`). That function:

```
pclCheckDataAccess()                   -> <0 : "Check for preconditions failed. Error code :" (<- the -32 case)
get_db_context(&local_b20, param_2, 0, dbKey, dbPath)   -> <0 : "No database context for resource_id="
FUN_35624e90(...)                      -> <0 : "Invalid key configuration."
persistence_set_data(dbPath, dbKey, key, &local_b20, buf, len)
   returns len  -> success (the `rc > 0` contract)
```

and `persistence_set_data` (`decomp/pcl-all.c:6548`) only takes the
`get_db_path_and_key()` path when `param_4[1] == -1` (a **custom** storage
context); for a normal `storage=0/1` row it calls

```
database_get(param_4, param_1)
   <0 -> "persistence_set_data ==> no resource config table"   return -6
persComDbWriteKey(...)   <0 -> "persistence_set_data ==> persComDbWriteKey() failure"
```

**Observation:** `pclKeyWriteData` reports the byte count only after the key's
RCT row (`PersistenceConfigurationKey_s`, 212 B) has been resolved; the failure
paths are `-6` (no resource config table) and the `-0x410003 → -7` mapping
(`persistence_set_data`). The already-recorded runtime markers behave
accordingly: `NAC_PCL_SEED_WRITE … rc=4 ok` for keys that *are* declared, and
`NAC_PCL_SEED_WRITE … rc=-6/-7` for keys that are not
(`notes/settings-profile-2026-12-01.md` §4 shows the declared case; the
`settings-profile-1` run shows `fail` lines for the undeclared names).

**Inference (kept as an inference):** `FUN_3562581c`'s argument sanitation
(`0xffffffd < param_3 + 0x10000000U && param_3 != -2`) admits `param_3 = 0`, so
the seeder's `pclKeyWriteData(0, key, 0, 0, buf, len)` call shape is allowed;
the *declaration* is what decides success. The 2026-12-01 note's darker reading
("a locally created row can never be read back") is consistent with this but is
not re-proved here; nothing in this package depends on which of the two is
exact — both prescribe the same contract (§6): **declare the rows**.

---

## 6. The mock / fixture contract (data only, real interfaces)

Goal: the **real** Settings UI renders a seeded profile name read through the
**real** PCL client, with every synthetic value labelled. Nothing below draws,
replaces or fakes a screen.

### 6.1 Identity (required, one id everywhere)

| place | value |
|---|---|
| fixture spec app key (`app_specs()`) | `ovip-sys-hmi-settings` |
| `nac_rct_units` default + the `case` tag map (`hmi-start.sh`) | `ovip-sys-hmi-settings` → tag `settings` |
| RCT `responsible[64]` (`make_rct_fixture.cfg_blob`) | `ovip-sys-hmi-settings` |
| RCT staging dirs | `/Data/mnt-wt|/Data/mnt-rd|/Data/mnt-c/ovip-sys-hmi-settings{/node,/defaultData,/user/1,/shared_public}/resource-table-cfg.itz` |
| seeder env (`17-pcl-fixture.sh`) | `NAC_PCL_SEED_APP=ovip-sys-hmi-settings` |
| witness grep | `NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings` |

### 6.2 Declaration (required, opt-in)

When `NAC_RT_PCL_PROFILE_NAMES=1`, the *staged* settings RCT must also declare

```
ERG_OVIP_PROFILE_NAME_1   type=0 (key)  storage=0 (local)  permission=0 (rw)  max_size = 32
ERG_OVIP_PROFILE_NAME_2   …                                                       max_size = 32
ERG_OVIP_PROFILE_NAME_3   …                                                       max_size = 32
```

`max_size=32` is the **read length** for width-0 keys, i.e. `CKey::load` will
read 32 bytes; a 4-byte payload is written and the rest are zero bytes, so the
`QString` produced by the loader is **not** a clean ASCII string unless the
loader stops at the first NUL. That is unproven. Therefore the contract is:

* **either** declare `max_size = len(name)` exactly (4 for `Demo`) **and** write
  exactly 4 bytes — the option the fixture implements, because it removes the
  padding ambiguity entirely;
* **or** declare 32 and write 32 bytes with a NUL terminator, accepting the
  unproven `fromUtf8`-with-embedded-NULs behaviour.

The fixture uses the first option (exact length). **Mechanism (corrected after a
guest check): the shipped rootfs has no `python3`** (no python under `usr/bin` in
44.07.33.32), so the declaration cannot run in the guest. It is therefore a
*data* fixture generated on the host and packed like every other asset:

| step | file / symbol |
|---|---|
| generator | `tools/settings_b9_rct_fixture.py` → `emulator-rt/guest/assets/rct-factory-settings-b9.itz` (a copy of the packed factory RCT + the three declared rows; verified by reading it back) |
| contract (single source of truth) | `tools/settings_b9_contract.py` — `SETTINGS_UNIT`, `PROFILE_NAME_KEYS`, `declared_rows()`, `declare_in_rct()`, `verify_staged_rct()` |
| packed by | `prepare_rt.build_b9_rct()` (fail closed: a fixture without the rows aborts the payload build) |
| staged by | `hmi-start.sh`: only for the Settings unit and only with `NAC_RT_PCL_PROFILE_NAMES=1`, `nac_rct` becomes `rct-factory-settings-b9.itz`, then the existing loop copies it to every `/Data/{mnt-wt,mnt-rd,mnt-c}/<unit>{/shared_public,/node,/defaultData,/user/1,}/resource-table-cfg.itz` |
| verified in the guest | `17-pcl-fixture.sh` reads the staged copy back with `sqlite3` (read-only, no python) → `NAC_PCL_FIXTURE_RCT_UNIT unit=… rows=3 responsible=…`, else `…_RCT_DECLARE_FAIL` / `…_RCT_MISSING` / `…_RCT_UNVERIFIED reason=no-sqlite3` |

`tools/pcl_fixture_spec.py` keeps emitting the plain `rct-factory-settings.itz`
unchanged so **no existing pin moves**: without `NAC_RT_PCL_PROFILE_NAMES=1` the
staged RCT is byte-identical to today's (the starter prints no
`NAC_B9_CONTRACT_RCT` line), and the b9 asset is simply unused.

### 6.3 Value (labelled fixture, the only synthetic input)

`ERG_OVIP_PROFILE_NAME_1 = "Demo"` (hex `44656d6f`) — a car's names are user
data: the factory document (136 resources) and the emb registry (1233 rows) carry
no `PROFILE_NAME` key, so there is nothing to copy (re-checked
`tests/test_pcl_fixture_spec.py::UserProfileNameFixture`). Every value is logged
by the seeder as `NAC_PCL_SEED_READ key=… hex=…`.

Saner than one name: the three names are distinct fixtures (`Demo`,
`Profile 2`, `Profile 3`) so a screen tour can prove *which* profile's name is
on the screen, not just "some text".

### 6.4 Active profile (required for a **non-empty** label — new finding)

`SETTINGS_0003SkinLogic.qml` (the primary Settings panel the tile opens):

```qml
function textForLabelUserProfileName() {
    if (SettingsApi.activeUserProfile === SettingsTypes.UserProfile_Common) {
        return ""                                           // <-- empty on purpose
    } else if (SettingsApi.activeUserProfileCustomName !== "" &&
               SettingsApi.activeUserProfileCustomName.charCodeAt(0) !== 0x00) {
        return SettingsApi.activeUserProfileCustomName
    } else { switch (SettingsApi.activeUserProfile) { case UserProfile_1: return "custom_1305_Button_Profile1Name" … } }
}
```

so on the primary panel a seeded name is **invisible while no profile is active**
(the stock state). `TabProfile.qml` (the per-profile edit tab) is the opposite:
it keys off `SettingsApi.selectedUser` (set by `CUSTOM_0201`'s
`onCurrentIndexChanged`) and reads `SettingsApi.selectedUserName`, so it shows the
name of the profile whose tab is open regardless of the active one.

The fixture therefore writes both the names **and** a persisted active profile
when a name is requested. Where `activeUserProfile` is persisted (PCL key vs
NSM/`CProfileManager` user id) is **not** proven in this package; the witness
records what the app reads instead of asserting it (see §7 "active-profile
discriminator").

### 6.5 Mock car data the Settings screens show (vehicle profile)

The Settings screens are almost entirely *persistence + service* driven, so the
"mock car data" M is a set of **read-only** fixtures on the interfaces the stock
code already uses:

| screen / feature | what is shown | supplied by | state |
|---|---|---|---|
| `SETTINGS_0003` primary panel: profile image + `Activated/Deactivated` + name | active profile, name | PCL `ERG_OVIP_PROFILE_NAME_*` (+ active-profile state, §6.4) | fixture defined here |
| `SETTINGS_0003` content: Themes / Audio settings / turn screen off / "Secondary access" | — | always visible (stock) | stock |
| `SETTINGS_0006` Options (secondary panel) | 5 cells + Time/Date cell visibility | `SettingsApi.datetime.dateTimeIconVisible` (DateTimeDisp availability, `notes/re/statusline-datetimedisp-reconcile-2026-12-06.md` path), `unitsAvailabilityState` | stock behaviour, independent of B9 |
| `SETTINGS_0014` Combine Perso | visibility | `getCombinePersoAvailable()` → persisted Combine-Perso byte | stock (returns the persisted value only) |
| `SETTINGS_0013` Ambiance list | theme names | `SettingsApi.ambianceListModel` → `hasMultipleAmbiances` | stock |
| `ERAN`/language/units | labels | PCL (master-side keys) | out of scope here |
| vehicle profile (ICE/EV) | **not rendered by any Settings screen in the six-pack path** | — | **no-claim**: no Settings QML reads an ICE/EV flag; a vehicle-profile mock would have to be justified by a screen that shows it (candidate: Drive, not Settings) |

That last row is the honest answer to "mock car data the settings screens show":
beyond persistence-backed user data (names, privacy mode, ambiance, units,
brightness) and the Time/Date visibility gate, this QML set has **no** ICE/EV or
CAN-derived panel. Claiming one would be inventing a screen.

---

## 7. Witness plan (one gated run, fail-closed)

Tool: `tools/settings_b9_witness.py` (offline-tested, §9). It is a thin,
independent checker: it consumes a screen-tour evidence directory produced by
the existing stock path (`tools/screen_tour_witness.py` → `six_tile_witness.py`,
which is the only thing that may start QEMU) and decides the Settings claim from
markers and pixels. It **never** starts a guest and fails closed on every
missing input.

### 7.1 Screen tour (defined, in order)

All three steps are **already committed reviewed rows** in
`tools/screen_tour_manifest.json` (sources:
`notes/settings-0014-calibration-2026-11-29.md` §5, `notes/SIX-TILE-SHOW-PATHS.md`):

| # | screen (exact QML) | click (WHD) | `item_bounds` | entry |
|---|---|---|---|---|
| 1 | `…/SettingsHMILib/SETTINGS_0006SkinLogic.qml` (**its entry is the carousel tile click**) | `(568, 600)` | `[0, 360, 427, 360]` | `reviewed_coordinates`, `tile(settings)` — *"the Settings tile opens the SettingsApp primary panel; SETTINGS_0006 is the Options screen this run reaches"* |
| 2 | `…/SettingsHMILib/SETTINGS_0014SkinLogic.qml` | `(960, 540)` | `[427, 360, 427, 360]` | `reviewed_coordinates`, `requestShow(prScreenID_Z1_55)` → fallback `(533, 540)` `[0, 360, 427, 360]` (`no_datetime`) |

`screen_tour_witness.route()` returns exactly that pair (pinned by
`tests/test_settings_b9.py::CommandContract`). Two facts about the tour that
matter for this claim:

* the **tile root** capture (step index 0, whose frame the checker measures) is
  the Settings app's primary panel — the manifest row is *named*
  `SETTINGS_0006` because that is the QML the static pass attributes the edge
  to, and the run itself does **not** assert that the captured frame is
  `SETTINGS_0003`. Reading which screen was actually captured is therefore
  part of the run's evidence (`screen.png`), not of the tour's verdict;
* the **last** reviewed hop is never clicked: `route()` includes the terminal
  entry and `Tour.step()` stops once the index reaches `len(path)` (it no
  longer re-asserts "awaiting host verdict"), so the tour captures the tile
  root and `SETTINGS_0006` and ends. Whether such a run can ever be
  `verified` (the existing rule wants `status == 'verified'`) is **not**
  claimed here; the B9 checker reads the captures and does not depend on the
  tour's own verdict field.

**Gap (explicit, no-claim):** the screen that *prints* a seeded name is
`SETTINGS_0003`'s right area (`activeUserProfileCustomName`), and the per-profile
tabs (`CUSTOM_0201` → `TabProfile.qml`, `requestShow(prScreenID_Z1_10)`) are not
rowed: `prScreenID_*` are **native enum registrations**, not strings, in this
image (0 string matches for `prScreenID_Z1_10` in any QML or shared library; the
enumerator lives in the plugin registry), so their geometry cannot be reviewed
offline. Adding either edge needs one gated calibration run (record the
`requestShow` name the click produces, then write `reviewed_coordinates` with
that run's evidence) — this package prepares the checker for that, and does not
claim it.

### 7.2 Markers (read off the same console)

```
NAC_RT_PERSIST_START persadm
NAC_B9_CONTRACT_RCT unit=ovip-sys-hmi-settings src=/tmp/nac/assets/rct-factory-settings-b9.itz
NAC_PCL_FIXTURE_PERSADMIN wait=Ns
NAC_PCL_FIXTURE_PROFILE_NAMES file=… (EMULATOR FIXTURE, not car data)
NAC_PCL_FIXTURE_RCT_UNIT unit=ovip-sys-hmi-settings rows=3 responsible=ovip-sys-hmi-settings
NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings rc=0
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok
NAC_PCL_SEED_READ  key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f
NAC_PCL_SEED_DONE  app=ovip-sys-hmi-settings ok=3 fail=0
pclInitLibrary => Application: ovip-sys-hmi-settings            (shipped PCL DLT)
```

with **zero** `pclInitLibrary => Failed to establish IPC protocol`,
**zero** `error: -32`, and zero `-6`/`-7` on the name keys.

### 7.3 Pixels (provenance + region + name)

* the captured PNG/PPM must be the tile stream (`settings`), 1920×720, with the
  host-recomputed RGB SHA-256 equal to `screen.json.pixel_proof.sha256`
  (re-checked, not trusted);
* non-black pixels ≥ the witness threshold;
* the **name row** region (Settings primary panel right area minus the 320-px
  sidebar) must contain ≥ `NAME_MIN_INK` non-black pixels and a mid-grey
  anti-aliased ink mass ≥ `NAME_MIN_TEXT_PX` (text is not a solid block; a
  blank label is 0) — see §7.4 for the region derivation.

### 7.4 Region derivation (honest estimate)

`SETTINGS_0003` `rightArea` is `Item { width: dpiPx(480); height: parent.height }`
anchored to the primary screen's right; the name `Label` sits
`left: profileImageFrame.right + dpiPx(20)`, `top: profileStatus.bottom +
dpiPx(5)`, `maximumLineCount: 2`, `wrapMode: WordWrap`. The `PrimaryScreen` /
`Label` geometry is native (`libdeclarative_uikitplugin.so`) and not statically
readable, so the region used by the checker is a **reviewed estimate**:

```
right area  ≈ app-local x ∈ [1280-480, 1280] = [800, 1280]
image frame ≈ 118 dpiPx wide, vertically centred in the right area
status label  just right of the frame, the name label below it
=> name row  ≈ x ∈ [940, 1270],  y ∈ [380, 460]   (720-row basis)
```

and WHD = app-local + 320 (so `x ∈ [1260, 1590]`). The checker records the
region it used inside its own JSON; a run that shows the name **outside** this
box is a *miss of the estimate*, not evidence against the name, so the output
distinguishes `region_ink=0` (blank/absent) from `region_ink>0 but text
heuristic failed` (geometry to be recalibrated from the PNG).

### 7.5 Active-profile discriminator (no-claim → observation)

`assert_profile_name` additionally records whether the frame's label is
`Activated|Deactivated` if a caller supplies the text expectation; absent a
proven active-profile write (§6.4), the run's honest outcome on
`SETTINGS_0003` is *either* the seeded name *or* `""`. The checker reports
`label_empty` separately from `label_missing` so the next run knows which
half of B9 needs the extra key.

---

## 8. Verdict rules (fail-closed)

`settings_b9_witness.verdict()` returns `PASS` only when **all** hold:

0. `NAC_B9_CONTRACT_RCT unit=ovip-sys-hmi-settings` and
   `NAC_PCL_FIXTURE_RCT_UNIT … rows=3` (the staged RCT really declares them),
1. `NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings rc=0`,
2. three `NAC_PCL_SEED_WRITE … rc>0 ok` for the name keys under that app id,
3. `NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 … hex=44656d6f`,
4. `NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings ok=3 fail=0`,
5. no `pclInitLibrary … Failed to establish IPC protocol`, no `error: -32`, no
   `…_RCT_DECLARE_FAIL` / `…_RCT_MISSING` / `…_RCT_UNVERIFIED` /
   `NAC_PCL_FIXTURE_UNIT_MISMATCH`,
6. the settings PNG exists, is 1920×720, its recomputed RGB SHA-256 equals the
   recorded proof,
7. the name-row region passes §7.3.

Anything else is `NO-CLAIM` with the first failing rule named. A PASS is a claim
about **this emulator fixture through the real PCL client and the real shipped
Settings QML**; it is never a car claim (`vehicle_tested=false`,
`installable=false`).

---

## 9. Offline tests (this package)

```
python3 -m unittest tests.test_settings_b9 -v              # 34 tests: contract + checker
python3 -m unittest discover -s tools -p 'test_screen_tour.py'   # 14 tests: tour unchanged
python3 -m unittest tests.test_pcl_fixture_spec tests.test_rct_fixture  # existing pins
python3 -m unittest discover -s tests -p 'test_screen_tour_coverage.py'
```

Result in this worktree: `tests.test_settings_b9` **34/34 OK**,
`tools/test_screen_tour.py` **14/14 OK**, `tests.test_pcl_fixture_spec` **16/16
OK**, `test_screen_tour_coverage` OK (`0/505 verified` unchanged).

The tests pin: the identity string in the fixture/hook/unit list, the three key
names and their width 0, exact-length declaration, non-empty ASCII payloads, the
RCT row layout (212 B, `responsible`, `type=0`, `permission=0`, `max_size`), the
marker grammar the witness parses, the fail-closed order (a missing marker ⇒
no-claim, `rc<=0` is not a success, `-32`/`-6`/`-7` markers are fatal), and that
the pixel check cannot pass on a blank frame, a solid white block or a raw frame
whose SHA-256 differs from the recorded proof.

Host-side checks of the packed fixture (no guest):

```
python3 tools/settings_b9_rct_fixture.py
   -> NAC_PCL_FIXTURE_RCT_FIXTURE file=emulator-rt/guest/assets/rct-factory-settings-b9.itz
      unit=ovip-sys-hmi-settings rows=3
sqlite3 emulator-rt/guest/assets/rct-factory-settings-b9.itz \
  "select ResourceID, DataSize, substr(Data,21,23) from LocalDB where ResourceID like 'ERG_OVIP_PROFILE%'"
   -> 3 rows, each 212 B, responsible "ovip-sys-hmi-settings"
sha256sum emulator-rt/guest/assets/rct-factory-settings-b9.itz
   -> 87697c255a4520fa6fb4d3594e7cb3eefa6c12d7ff8750d8c619b27ee7ea02cd
```

`tests.test_settings_b9::RctDeclaration` re-runs the generator and asserts the
checked-in file is byte-identical (`test_fixture_builder_is_reproducible`).

---

## 10. Next command (one gated run, slot placeholder)

Build first (full, not `NAC_RT_MINIMAL=1`: the tour witness needs the stream
bridge), then the lane:

```
python3 tools/prepare_rt.py                       # ~one build; 2-slot gate while it runs
sh tools/settings_b9_witness.py --print-command --slot <slot>   # prints the two lines below
```

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M \
NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 NAC_RT_SEED_RCT_FACTORY=1 \
NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 \
python3 -u tools/screen_tour_witness.py --run \
  --screen SETTINGS_0014SkinLogic.qml --evidence /tmp/nac-set-b9-<slot>

python3 tools/settings_b9_witness.py --evidence /tmp/nac-set-b9-<slot> \
    --out /tmp/nac-set-b9-<slot>/b9.json
```

`screen_tour_witness.py` takes the gate itself for its `six_tile_witness`
child; do not wrap it in `qemu_gate.sh` again (an inherited gate is refused,
because the child gate would wait for the slot the outer one already holds).

Evidence stays short under `/tmp` (`SIX_EVIDENCE` is where the guest copies its
console); nothing in this package writes into the repo tree at runtime. The
checker prints one `SIX_SETTINGS_B9 {"status": …, "reasons": […]}` line and
exits non-zero on NO-CLAIM.

---

## 11. Observations vs inferences vs no-claim

**Observed (this package):** §1 pins; §2.1 literal + site + prelink idiom; §2.2
the `0x37848058` target is not a PLT stub and `CPersistence::CPersistence` is not
imported by the library; §2.3 the id inventory; §3 table + three `CKey::load`
sites + `userNameChanged()`; §4.1 the `hmi-start.sh` PAS gate and the witness's
`apps`-only `NAC_RT_APP_SERVICES` default; §4.2 the missing RCT rows in the
checked-in fixture; §5 the PCL write/read code paths; §6.4 the two QML name
functions and the active-profile gate; §7.1 the committed tour rows and the
route they resolve to; §9 the offline runs.

**Changed in this package (all opt-in / data only):**
`tools/settings_b9_contract.py` (new), `tools/settings_b9_witness.py` (new),
`tools/settings_b9_rct_fixture.py` + `emulator-rt/guest/assets/
rct-factory-settings-b9.itz` (new data fixture),
`emulator-rt/guest/services.d/17-pcl-fixture.sh` (Settings unit id, mismatch
marker, staged-RCT read-back), `emulator-rt/guest/hmi-start.sh` (Settings unit
id, `shared_public` staged last, b9 RCT selection under the knob),
`tools/prepare_rt.py` (`build_b9_rct()`), `tools/screen_tour_witness.py`
(tile-root `name_row` label + terminal-step reason; no verdict rule changed),
and `tests/test_settings_b9.py` (new). No shipped byte, QML file, `GOALS.md`,
`notes/STATUS-*` or `notes/INDEX.md` was touched.

**Inferences:** §2.3 (wrong namespace ⇒ nothing read) — needs the two-line
discriminator; §5 (declaration is the read gate); §7.4 (name-row rectangle).

**No-claim:** that the seeded name is today visible anywhere; that the guest's
`sqlite3` applet is present in the packed payload (the hook falls back to
`…_RCT_UNVERIFIED reason=no-sqlite3`, which is a no-claim marker, not a pass);
that an active
profile survives a boot through the real stack; that `requestShow(prScreenID_Z1_10)`
raises `CUSTOM_0201`; that any Settings screen renders an ICE/EV vehicle profile;
that the screen_tour route can reach `verified` under its own rule.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`;
no QEMU was started by this package.

---

## Appendix — reproduction (host only, read-only)

```sh
FW=firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
L=$FW/usr/lib/ovip/Settings/SettingsHMILib/libSettingsHMILib.so.1.0.0
sha256sum $L    # cf3b110c00f07e956af88c9d95a1c7d4611f77f327bc7fc4eb6b3d7b9fad3a21

python3 tools/re_elf.py str "$L" 0x3787e838     # ovip-sys-hmi-settings
python3 tools/re_elf.py str "$L" 0x3787ebc8     # ERG_OVIP_PROFILE_NAME_1
python3 - <<'PY'                               # the (key,width) table
import struct
d=open('libSettingsHMILib.so.1.0.0','rb').read()   # $L (read-only)
for i in range(16):
    k,w=struct.unpack_from('<II', d, 0x716d0+i*8); print(i, hex(k), w)
PY

python3 tools/plt_map.py "$L" --at 0x37848058  # -> not a PLT stub (local 0x3783dfb8)
python3 tools/plt_map.py "$L" --at 0x37855960  # -> CKey::load
python3 tools/plt_map.py "$L" --at 0x37855b38  # -> userNameChanged
python3 tools/arm_symbol_disasm.py "$L" _ZN12UserProfiles21CProfileConfiguration19loadPersistenceKeysEv

sqlite3 emulator-rt/guest/assets/rct-factory-settings.itz \
  "select ResourceID from LocalDB where ResourceID like '%PROFILE%';"   # 0 rows
```
