# Settings profile name — where `selectedUserName` really comes from

**Lane:** `zeron/fleet2-settings` (fleet agent, 2026-11-29 evening push) ·
**Scope:** data contract + opt-in fixture for the Settings profile block. No QML
or firmware edits, no host drawing, no invented interface signatures.
`vehicle_tested=false`, `installable=false`.

**Answers the open question** left by `notes/data-providers-2026-11-29.md` §B.2
("whether `SettingsApi.selectedUserName` is served by
`com.ovip.afw.ProfileManagement`"). Static reading says: **it is not.**

---

## 0. Bottom line

| claim | verdict |
|---|---|
| the profile name comes from `com.ovip.afw.ProfileManagement` | **no** — that name is a login/user-switch backend only |
| the profile name comes from **PCL persistence** | **yes** — `ERG_OVIP_PROFILE_NAME_1..3` |
| a car's names are in any shipped document | **no** — so the value is user data and stays an opt-in fixture |
| `libNacProfileMock` needs a change for this | **no** — it is already the right stand-in for its own contract |

---

## A. `ProfileManagement` does not carry names

`libProfileManagementService.so`
(SHA-256 `ffc1efbcb2e9689f9f45b47b9986f20159ddd283edd70ddec760eda5ce16c4ad`) is
a QSF client for `IProfileManagementService`, whose whole surface is the
user-switch handshake the master needs:

* `setUser()` / `unsetUser()` → D-Bus `onSetUser` / `onUnsetUser` on
  `com.ovip.afw.ProfileManagement`
  (`/com/ovip/afw/ProfileManagement/ProfileManagementService`,
  `…ProfileManagementServiceInterface`), replies `onSetUserFinished(…)` /
  `onUnSetUserFinised(…)` carrying `NProfileManagement::EProfileManagementRetCodes`;
* nothing reads or returns a name. `private/Extensions/libProfileManager.so`
  (SHA-256 `5b194abd30c5beea89b421876eae8e669c6e65ea72d5598891e082a5b17adfa8`)
  resolves the current **user id** and persists it
  (`CProfileManager::onUserProfileRead(): Current user id is:`), which is
  exactly what `libNacProfileMock.so` already stands in for
  (`registerMe` + `notifyClient(user, op)`).

So `com.ovip.afw.ProfileManagement` answers *"which seat/user is active"*, not
*"what is that user called"*.

## B. The name is a PCL key

`libsettingsapi.so.1.0.0`
(SHA-256 `765336c8414b4df621973b0a85e527b387963bda86810532d8c6de52ca871d78`) has
`SettingsApi::requestSelectedUserName(QString)`,
`SettingsApiLowerLayerOvip::requestSelectedUserName(QString)` and
`SettingsApiLowerLayerOvip::sltUserNameChanged()`, and links
`libssw_pers_erg_access.so.0` — the persistence (ERG container) access layer.
The layer behind it is Settings' own HMI lib.

`libSettingsHMILib.so.1.0.0`
(SHA-256 `cf3b110c00f07e956af88c9d95a1c7d4611f77f327bc7fc4eb6b3d7b9fad3a21`)
exports `UserProfiles::CProfileConfiguration::getPersistencyUsername(CProfiles::Profiles)`
and `loadPersistenceKeys()`, and registers a `CPersistence` key table. That table
is in `.data.rel.ro` as `(key_ptr, width)` pairs, file offset **0x716d0**:

| pair | key | width |
|---|---|---|
| 0 | `ERG_OVIP_PROFILE_NAME_1` | 0 |
| 1 | `ERG_OVIP_PROFILE_NAME_2` | 0 |
| 2 | `ERG_OVIP_PROFILE_NAME_3` | 0 |
| 3–5 | `profilePicture1..3` | 255 |
| 8 | `ERG_OVIP_PRIVACY_MODE_VALUE` | 0 |
| 9 | `ERG_OVIP_PRIVACY_MODE_DISCLAIMER_DISPLAYED` | 255 |

The key strings are at `.rodata` file offsets `0x5ebc8/0x5ebe0/0x5ebf8`
(vaddrs `0x3787ebc8/0x3787ebe0/0x3787ebf8`); the reader is
`CPersistence::CKey::load(QString&)` (impl in
`usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0`). Width 0 on the name
keys is the same width the privacy key has, and the app writes the privacy key
as a raw byte through `pclKeyWriteData`, so a PCL read/write round-trip is the
contract.

`TabProfile.qml` then takes `SettingsApi.selectedUserName` when it is non-empty
and its first code unit is not `0x00`, else falls back to `custom_1305..1307`
(the `Profile N` placeholders). **The placeholder is the absence of these three
PCL keys** — nothing in the D-Bus plane can change it.

## C. Why there is nothing to copy from the shipped images

* `usr/share/ovip/Si/configurableDefaultData-factory-settings-nac-eu-hd.json_NAND-eMMC`
  — 136 resources, **no** key matching `PROFILE`.
* `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv` — 1233 rows; the
  only profile row is `ERG_OVIP_BTEL_CURRENT_PROFILE_001` (size 1, shipped
  default `00`, i.e. the *index*), and **no** `PROFILE_NAME` row.

A car's profile names are therefore user data written by SettingsApp itself, not
factory telecoding. Inventing a "factory" value would be a fake reading, so the
name payload is an explicitly-labelled emulator fixture.

## D. What this lane changed (opt-in only)

| file | change |
|---|---|
| `emulator-rt/guest/assets/pcl-settings-userprofile.txt` | **new.** The three keys with plain-text payloads (`Demo`, `Profile 2`, `Profile 3`), header states it is an emulator fixture and why no shipped value exists |
| `emulator-rt/guest/services.d/17-pcl-fixture.sh` | new clause: `NAC_RT_PCL_PROFILE_NAMES=1` copies the base settings seed to `/tmp/nac-pcl-settings.txt`, appends the fixture lines (and the privacy byte if also given), logs `NAC_PCL_FIXTURE_PROFILE_NAMES file=… (EMULATOR FIXTURE, not car data)`. Requires the existing `NAC_RT_PCL_FIXTURE=1` gate |
| `tests/test_pcl_fixture_spec.py` | `UserProfileNameFixture`: the fixture keys are exactly the three keys the lib registers, payloads are non-empty ASCII, no key is a factory/registry resource, they stay out of `app_specs()`, and the hook gate is opt-in |

Nothing is seeded by default: without `NAC_RT_PCL_PROFILE_NAMES=1` the run is
byte-identical to today's.

## E. What is proved and what is not

**Proved (static, this note):** the name is not on the ProfileManagement
surface; it is the three PCL keys; no shipped document carries them.

**Proved (offline):** `python3 -m unittest tests.test_pcl_fixture_spec` — 16
tests OK, including the four new pins.

**No-claim:** that the shipped SettingsApp, with `NAC_RT_PCL_FIXTURE=1
NAC_RT_PCL_PROFILE_NAMES=1`, renders a named profile instead of `No profile`.
That needs one gated run; the markers to require are

```
NAC_PCL_FIXTURE_PERSADMIN wait=Ns
NAC_PCL_FIXTURE_PROFILE_NAMES file=/tmp/nac-pcl-settings.txt (EMULATOR FIXTURE, not car data)
NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings-app rc=0
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings-app key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok
NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f
NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings-app ok=3 fail=0
```

plus a Settings frame with non-zero pixels in the profile-name row. If the RCT
row for `ERG_OVIP_PROFILE_NAME_*` is missing, the seeder's
`NAC_PCL_SEED_WRITE … fail` line is the discriminating observation — then the
keys must be declared in `pcl_fixture_spec.SETTINGS_PCL_KEYS` (declared-only, no
payload) and `rct-factory-settings.itz` regenerated.

**Second no-claim:** the plain-bytes payload. `load(QString&)` also offers
`fromUtf8`/`fromLatin1` paths; ASCII names round-trip identically under either,
so the run above cannot tell them apart — that only matters for non-ASCII names
and is not needed for the acceptance.

## F. Next command (one QEMU, inside the gate)

`six_tile_witness.py` takes no CLI flags; it is driven by env vars
(`SIX_TILES`, `SIX_EVIDENCE`, `SIX_DEADLINE`). Settings-only run:

```
NAC_QEMU_SLOT=<slot> NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 \
SIX_TILES=settings SIX_EVIDENCE=evidence/settings-profile-1 SIX_DEADLINE=900 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

Acceptance to read off that evidence: the `NAC_PCL_SEED_DONE … ok=3 fail=0`
line, the `NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 … hex=44656d6f`
read-back, and the `settings` frame with a non-zero profile-name row (compared
against `evidence/cloud-20261125-settings7/01-settings-open.png`, which shows
`No profile`).
