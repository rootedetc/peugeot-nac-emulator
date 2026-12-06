# Settings profile name — `pers_admin_svc`, the PCL seed path (B9 / G7)

**Lane:** `zeron/orch-re-settings-b9` (W12, offline) · **Date:** 2026-12-06
**Scope:** offline RE + a data-only seed design. No QEMU, no build, no QML or
firmware edits, no host drawing. `vehicle_tested=false`, `installable=false`.
**Answers:** what `pers_admin_svc` is, how the shipped Settings UI actually reads
the profile name, and the minimal seed that makes the real screen show a real
name instead of the shipped `Profile N` placeholder.

All binaries are read from the pinned W4 rootfs
(`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`, read-only).
Every address below was re-derived in this session with `nm`/`objdump` on those
files and cross-checked against the committed decomp dumps (`decomp/persadmin-all.c`,
`decomp/pcl-all.c`, `decomp/perscommon-all.c`).

> **REA status (honest):** the REA MCP server could not analyse ELF on this
> host, so there are no REA evidence ids for these findings. `open_binary`
> returned `provider_unavailable`: the installed Ghidra is **12.1.4** and REA
> requires **≥ 12.2**; `inspect_binary_layout`'s pwntools profile is Linux-x64
> only; no Hopper/IDA/Kuna configured. The evidence here is the artifact
> SHA-256 + local `objdump`/`nm` addresses + the committed decomp dumps.
> Fix route: install Ghidra 12.2 (or newer) and re-run the same addresses.

---

## 0. Bottom line

| claim | verdict |
|---|---|
| `pers_admin_svc` is the GenIVI **PAS** and the car starts it as `pas-daemon.service`, `BusName=org.genivi.persistence.admin` | **observation** (§A) |
| the Settings profile name is read **in the SettingsApp process** from three PCL keys, after `pclInitLibrary()` succeeds | **observation** (§B) |
| `pclInitLibrary()` hard-fails (`-36`) when the PAS IPC cannot be established, so *every* PCL read/write in that process fails — including the privacy byte and the profile names | **observation** (§B.3) |
| PCL keeps a **per-app** RCT/data directory named after the init app id (`/Data/mnt-wt/<app>/…`), and the RCT rows carry `responsible=<app>` | **observation** (§C.1) |
| the SettingsApp's PCL app id is **`ovip-sys-hmi-settings`** (unit name minus `.service`) | **observation, static** — literal passed to `CPersistence::CPersistence(char const*)` (§B.2) |
| the emulator's Settings fixture/seeder use **`ovip-sys-hmi-settings-app`**, which matches no shipped unit and no shipped literal | **observation** (§C.3) |
| therefore "PAS up" alone cannot fix B9: with the current fixture the seed lands in a directory and `responsible` value that the Settings process never reads | **inference** (§C.4) — one runtime line discriminates it (§G) |
| the minimal seed is: PAS up **+** RCT rows for the three keys under the correct app id **+** a write through `pclKeyWriteData` from an init with that same id | **design**, data only (§D) |
| `NAC_MMS_PROVIDER_ENV` is a diagnostic *echo*, not an input; the real knob is `NAC_TILE_MMS_MODE` | **observation** (§E) |

---

## A. What `pers_admin_svc` is

**Artifact** `/usr/bin/pers_admin_svc` — ELF32 ARM, dynamic, stripped.
SHA-256 `3c6c4895428f5a078b2b7da12115aa630e89aa9c83ae522a797493ee6fa0d788`.
DLT context strings: `Persistence Administration Service`, `Persistence
Administration Service Context`; self-reported version string
`PersistenceAdminService version 1.0.11`.

**How the car starts it** — `etc/systemd/system/pas-daemon.service`
(in `oip-cpi-mandatory.target.wants/`):

```
BusName=org.genivi.persistence.admin
ExecStart=/usr/bin/pers_admin_svc
User=persist
WatchdogSec=60
Wants=Data-mnt\x2dwt.automount / After=Data-mnt\x2dwt.automount
```

and the D-Bus activation file
`usr/share/dbus-1/system-services/org.genivi.persistence.admin.service`
(`Name=org.genivi.persistence.admin`, `SystemdService=pas-daemon.service`,
`Exec=/bin/false` — i.e. it is *not* meant to be dbus-activated, only
systemd-started). This is the service `hmi-start.sh` starts directly in
`app_services()` (`start_native persadm /usr/bin/pers_admin_svc`, gated by
`NAC_RT_APP_SERVICES=1` + `NAC_RT_PERSIST=1`).

**D-Bus surface (system bus).** The D-Bus code lives in `libpers_common.so.2`
(loaded by both PAS and every PCL client), not in the PCL client library — the
client library has no `libgio` dependency (`objdump -p`), so *all* persistence
D-Bus traffic goes through `libpers_common`.

| role | owner | object path | interface | members |
|---|---|---|---|---|
| PAS (server) | `pers_admin_svc` → `libpers_common` `persIpcInitPAS` | `/org/genivi/persistence/admin` | `org.genivi.persistence.admin` | method `PersistenceAdminRequest`, method `PersistenceAdminRequestCompleted` (sync), method `RegisterPersAdminNotification`, method `UnRegisterPersAdminNotification`, method `UnRegisterShutdownClient`, signal `ServiceRestart` |
| PCL client (object exported *by the app*) | `libpers_common` `persIpcRegisterToPAS` | `/org/genivi/persistence/pcl` | `org.genivi.persistence.pcl` | signal `PersistenceResChange`; handler for admin→client requests |
| PCL client (notification consumer) | same | `/org/genivi/persistence/adminconsumer` | `org.genivi.persistence.adminconsumer` | `handle-persistence-admin-request` |
| NSM lifecycle | same | `/org/genivi/NodeStateManager/LifeCycleConsumer` | `org.genivi.NodeStateManager.LifeCycleConsumer` | `LifecycleRequest` / `LifecycleRequestComplete` |

Key addresses (`libpers_common.so.2.1.6`, SHA-256
`584c23be94cc8e5da9ae676148720b4e5b410b29f159f93ff6ad76d630b45517`):

| symbol | vaddr |
|---|---|
| `persIpcInitPAS` | `0x356f6cb0` |
| `persIpcInitPAS_DBus_high` (owns the bus name) | `0x356fd00c` |
| `persIpcRegisterToPAS` / `_DBus_high` | `0x356f6e58` / `0x356fd758` |
| `persIpcSendRequestToPCL` / `_DBus_high` (PAS → client) | `0x356f6de0` / `0x356fd66c` |
| `persIpcSendConfirmationToPAS` / `_DBus_high` | `0x356f7034` / `0x356fe7a8` |

The name is **owned** with `g_bus_own_name(G_BUS_TYPE_SYSTEM=1,
"org.genivi.persistence.admin", …)` inside `persIpcInitPAS_DBus_high`
(`decomp/perscommon-all.c` line 11802). `pers_admin_svc`'s own `main`
additionally **watches** the same name (`decomp/persadmin-all.c` line 4114,
`FUN_00012c0c @ 0x12c0c`) — i.e. the daemon's main loop connects to the system
bus and waits for its IPC server thread to publish the name before it serves.

**Second, non-D-Bus control plane.** The admin also listens on POSIX message
queues + a named semaphore (`FUN_00029f5c @ 0x29f5c`):

```
/PersadminAccessLibSync      (sem_open, file offset 0x2cb08)
/PersadminAccessLibRequest   (mq_open, 0x2cb80)
/PersadminAccessLibResponse  (mq_open, 0x2cbe4)
```

Those are used by `libpers_admin_access_lib.so.0.1.0` (SHA-256
`2c1a8ee765da52dd6ffee9cf53511102d23465d7298c36738e8d3043c79aa910`, the library
behind `persadmin_tool`), **not** by the PCL client library. The PCL path is the
D-Bus one above. Do not mix them up: a message-queue endpoint alone does not
make PCL work.

Other statics: pidfile `/tmp/pers_admin_svc.pid`, single-instance guard
(`PAS >> PAS process is already running! Only one instance allowed!`), install
root `/tmp/PAS/cfg/resource/{apps,groups,public}` with
`installRules.json` + `installExceptions.json`, RCT compatibility/recovery
(`pas_conf_*`, `persadmin_recovery_*`). The RCT/resource-install document
schema is already specced in `notes/re/rct-resource-install-schema.md`.

---

## B. Where the shipped Settings UI reads the profile name

### B.1 The chain

```
TabProfile.qml
  → SettingsApi.selectedUserName            (libsettingsapi.so.1.0.0)
  → SettingsApiLowerLayerOvip / setProfileConfiguration(CProfileConfiguration*)
  → UserProfiles::CProfileConfiguration     (libSettingsHMILib.so.1.0.0, in SettingsApp)
  → CPersistence::CKey::load(QString&)      (libHMIUtils.so.1.0.0)
  → pclKeyGetSize / pclKeyReadData          (libpersistence_client_library.so.7.3.10)
  → D-Bus client in libpers_common          → PAS (pers_admin_svc)
  → per-app RCT + data under /Data/mnt-wt/<app>/
```

`libSettingsAppLogic.so.1.0.0` (SHA-256
`9341e47d583a7004975277398f3aefedf1f989d41d91b6cca4a1566c4f2c02b0`) imports
`pclKeyGetSize`/`pclKeyReadData`/`pclKeyWriteData` but **not**
`pclInitLibrary` — it relies on the same process having initialised PCL
already. So the app id of the SettingsApp process is decided once, by
`libSettingsHMILib`.

### B.2 The keys, the table, and the app id

`libSettingsHMILib.so.1.0.0` — SHA-256
`cf3b110c00f07e956af88c9d95a1c7d4611f77f327bc7fc4eb6b3d7b9fad3a21`.

| item | address / offset |
|---|---|
| `CProfileConfiguration::CProfileConfiguration(ScreenManagerHandler*, QObject*)` | `0x3785a898` |
| 6 × `CPersistence::CKey::CKey(char const*, uint)` in the ctor (width argument **0** every time) | `0x3785aa3c`, `0x3785aa54`, `0x3785aa6c`, `0x3785aa88`, `0x3785aaa4`, `0x3785aac0` |
| `loadPersistenceKeys()` called from the ctor | `0x3785ae70` |
| `CProfileConfiguration::loadPersistenceKeys()` | `0x378558d0` |
| 3 × `CPersistence::CKey::load(QString&)` inside it | `0x37855960`, `0x37855a1c`, `0x37855aac` |
| `userNameChanged()` emitted after the loads | `0x37855b38` |
| getters returning the cached names: `getUser1Name` / `getUser2Name` / `getUser3Name` / `getUserName` | `0x37856b40` / `0x37856c88` / `0x37856dd0` / `0x37856764` |
| `getUserCustomUsername(Profiles)` (delegates to the three getters) | `0x37858560` |
| `getPersistencyUsername(Profiles)` | `0x37858700` |
| `saveKeysInPersistence()` (write side) | `0x37855c40` |

The key table is a `(key_ptr, width)` array in `.data.rel.ro` at **file offset
`0x716d0`** (VMA `0x378996d0`), verified byte-for-byte in this session:

| # | key | .rodata VMA (file off) | width |
|---|---|---|---|
| 0 | `ERG_OVIP_PROFILE_NAME_1` | `0x3787ebc8` (`0x5ebc8`) | 0 |
| 1 | `ERG_OVIP_PROFILE_NAME_2` | `0x3787ebe0` (`0x5ebe0`) | 0 |
| 2 | `ERG_OVIP_PROFILE_NAME_3` | `0x3787ebf8` (`0x5ebf8`) | 0 |
| 3–5 | `profilePicture1..3` | `0x3787ec10/20/30` | 255 |
| 8 | `ERG_OVIP_PRIVACY_MODE_VALUE` | `0x3787ec80` | 0 |
| 9 | `ERG_OVIP_PRIVACY_MODE_DISCLAIMER_DISPLAYED` | `0x3787ec9c` | 255 |

Width `0` means *the value size is not fixed by the caller*; `CKey::load` asks
the RCT for it (`pclKeyGetSize`) and then reads exactly that many bytes. This is
why the **RCT declaration size is the read length** — see §D.

**The app id is a shipped literal, not the unit name with `-app`:** inside
`HMIApplicationMain::HMIApplicationMain(HmiAfwkBase*, ISettingsAppFunctions*)`
the string at VMA **`0x3787e838`** (file `0x5e838`) — `"ovip-sys-hmi-settings"` —
is loaded (`ldr` at `0x3784804c` taking the literal-pool word at `0x37848e48`,
`add r1, pc, r…` at `0x37848054`) and passed as argument 1 to
`CPersistence::CPersistence(char const*)` at `0x37848058`. Its unit is `ovip-sys-hmi-settings.service`
(`usr/share/ovip/AppFwk/InstalledApplications/SettingsManifest.xml`:
`<AppUnitFile>ovip-sys-hmi-settings.service</AppUnitFile>`), i.e. the id is the
unit name minus `.service` — the same rule already recorded for the master
(`notes/RE-LUC-CHAIN-2026-11-26.md` §RCT lookup paths).

### B.3 Why PCL init fails without the PAS (the hard dependency)

`libHMIUtils.so.1.0.0` (SHA-256
`3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8`):

| symbol | vaddr |
|---|---|
| `CPersistence::CPersistence(char const*)` | `0x3754cac8` |
| `pclInitLibrary(name, 0)` call inside it | `0x3754cb98` |
| `CPersistence::CKey::load(QString&)` | `0x37550540` |
| `pclKeyGetSize` call | `0x3755061c` |
| `pclKeyReadData` call | `0x37550688` |

`libpersistence_client_library.so.7.3.10` (SHA-256
`7efeed9a6bd8364f705e7a919beee3ae91a8996cb723be983acfd3a01a08255a`):

| symbol | vaddr | behaviour |
|---|---|---|
| `pclInitLibrary` | `0x35623d1c` | calls `pers_admin_service_init_ipc()`; on non-zero it logs `pclInitLibrary => Failed to establish IPC protocol for PCL.` and **returns `-0x24` (−36)** |
| `check_if_rct_exists_for_app` | `0x35635ffc` | `stat()`s the per-app RCT directory; **warn only** (`The RCT is NOT available for application: <app>`), init continues |
| `pclKeyGetSize` | `0x35627e1c` | size from the RCT row |
| `pclKeyReadData` | `0x356280c8` | fails without a declared RCT row (`pclCheckDataAccess: Not RCT available for application`) |
| `pclKeyWriteData` | `0x356283bc` | returns bytes written (`rc > 0` = success; the `-1001` family is the failure path) |

So there are exactly two independent ways the name stays at the placeholder:
**no PAS → no PCL at all in the Settings process** (cause already on the board,
B9), and **no matching RCT row + wrong app id → PCL initialises but the key is
not accessible / is written and read in different places** (this note).

---

## C. PCL keys ↔ service ↔ HMI, and the write path the fixture uses today

### C.1 The per-app rule (observation)

`libpersistence_client_library` builds its paths from the app id passed to
`pclInitLibrary` — strings in the library:
`/Data/mnt-wt/%s/shared_group_%x%s`, `/Data/mnt-wt/%s/shared_public%s`,
`/Data/mnt-wt/`, `/Data/mnt-rd/%s%s`; and `check_if_rct_exists_for_app`
`stat()`s `<prefix>/<app>`. The RCT rows themselves carry `responsible[64]`
(`PersistenceConfigurationKey_s`, 212 bytes — `tools/make_rct_fixture.py`,
`notes/RE-LUC-CHAIN-2026-11-26.md`), which the existing fixtures set to the app
id. The same note records the live `NAC_RT_STAT_SPY` capture: the lookup path is
`/Data/mnt-wt/<app>/resource-table-cfg.itz`, `<app>` = unit name without
`.service`.

**Consequence for B9:** the name, the RCT row and the write must all use the
same app id. Anything else is a different persistence database.

### C.2 The write path the existing fixture uses (observation)

1. `hmi-start.sh` (`NAC_RT_SEED_RCT=1` + `NAC_RT_SEED_RCT_FACTORY=1`) copies
   `rct-factory-<tag>.itz` to
   `/Data/mnt-wt|/Data/mnt-rd|/Data/mnt-c/<unit>[/node|/defaultData|/user/1|/shared_public]/resource-table-cfg.itz`
   — directory name = the unit as listed in `nac_rct_units`, today
   `ovip-sys-hmi-settings-app`.
2. `emulator-rt/guest/services.d/17-pcl-fixture.sh` (`NAC_RT_PCL_FIXTURE=1`)
   waits for `pidof pers_admin_svc`, then per unit:
   `LD_PRELOAD=/tmp/nac/libNacPclSeed.so NAC_PCL_SEED_APP=<unit>
   NAC_PCL_SEED_FILE=<pcl-<tag>.txt> /bin/busybox sleep 2`.
3. `libNacPclSeed.so` calls `pclInitLibrary(<app>,0)`, then per line
   `pclKeyWriteData(0, key, 0, 0, buf, len)`, then reads every key back and logs
   `NAC_PCL_SEED_INIT/WRITE/READ/DONE`.
4. `tools/pcl_fixture_spec.py` builds the RCT and the value list. For `settings`
   it declares only `SETTINGS_PCL_KEYS` (privacy + theme/ambiance/units) — the
   three `ERG_OVIP_PROFILE_NAME_*` keys are **not in the RCT**; the profile-name
   payload file (`emulator-rt/guest/assets/pcl-settings-userprofile.txt`,
   opt-in `NAC_RT_PCL_PROFILE_NAMES=1`) only appends write attempts.
5. `tests/test_pcl_fixture_spec.py` pins the fixture, and
   `evidence/settings-profile-1/NOTES.md` records the no-claim run:
   `NAC_RT_APP_SERVICES_SKIPPED` + `NAC_PCL_FIXTURE_NO_PERSADMIN wait=30s`.

### C.3 Two concrete mismatches for Settings (observation)

| # | emulator today | shipped SettingsApp | effect |
|---|---|---|---|
| 1 | app id `ovip-sys-hmi-settings-app` (fixture list, RCT dir, `NAC_PCL_SEED_APP`) | `ovip-sys-hmi-settings` (literal `0x3787e838`) | RCT found at a path the app never looks at; rows' `responsible` also differs |
| 2 | RCT declares no `ERG_OVIP_PROFILE_NAME_*` row | reads all three via `CKey::load` | `pclKeyGetSize`/`pclKeyReadData` fail even in the right directory |

`ovip-sys-hmi-settings-app` does not occur anywhere in the shipped rootfs
(`grep -r` over `usr/`+`etc/`), while `ovip-sys-hmi-settings` occurs in
`SettingsApp`, `libSettingsHMILib`, `libHMIMasterLib`, the SettingsHMI D-Bus
service file, `SettingsManifest.xml` and `etc/systemd/system/cgroups/config/`.
The other three fixture ids **do** match shipped units
(`ovip-sys-conn-internet-app.service`, `ovip-sys-media-app.service`,
`ovip-sys-veh-climate.service`); Settings is the odd one out.

### C.4 What that implies (inference, not yet observed at runtime)

With the PAS up and today's fixture, the seeder succeeds (`NAC_PCL_SEED_INIT
app=ovip-sys-hmi-settings-app rc=0` is in 18 recorded runs) but writes into
`/Data/mnt-wt/ovip-sys-hmi-settings-app/…`. The Settings window, initialised as
`ovip-sys-hmi-settings`, reads
`/Data/mnt-wt/ovip-sys-hmi-settings/resource-table-cfg.itz` (fallback
`/Data/mnt-rd/…`), finds no RCT (warn only), and every `CKey::load` fails →
`selectedUserName` stays empty → `TabProfile.qml` falls back to
`custom_1305..1307` = the `Profile N` placeholders. That is one discriminating
runtime line (§G), not something this offline note can prove.

---

## D. Minimal emulator-side seed (data only, real interfaces)

Target: the *real* Settings screen shows a seeded name, with no fake render and
no D-Bus invention. Everything below uses the shipped services and the shipped
API; the only synthetic input is the name payload (user data — no shipped
document carries it, §C of `notes/settings-profile-2026-11-29.md`).

1. **PAS up (the B9 prerequisite).** Start the lane so `app_services()` runs
   (`NAC_RT_APP_SERVICES=1`, `NAC_RT_PERSIST=1` — both default in `app|combined`)
   and confirm ownership before any seeding:
   ```
   pidof pers_admin_svc
   dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus \
     org.freedesktop.DBus.NameHasOwner string:org.genivi.persistence.admin
   ```
   Expected: pid present, `boolean true`. (The single-shot `NAC_RT_PCL_FIXTURE`
   wait in `17-pcl-fixture.sh` is a convenience, not the gate.)
2. **RCT with the right app id and the three rows.** Generate the settings RCT
   with responsible/app id **`ovip-sys-hmi-settings`** and declare
   `ERG_OVIP_PROFILE_NAME_1..3` with an explicit size (see 3). Land it where the
   client looks, mirroring what `hmi-start.sh` already does for other units:
   `/Data/mnt-wt/ovip-sys-hmi-settings/resource-table-cfg.itz`
   (copy to `/Data/mnt-rd/…` too; `mnt-c` is only the cache root).
3. **Size = read length.** `CKey::load(QString&)` does `pclKeyGetSize` →
   `QByteArray(size)` → `pclKeyReadData(size)`. Declare a size the payload
   fills exactly (e.g. `size = len(name)+1`, or a comfortable `32`/`64` and pad
   with NULs) so the read-back length matches.
4. **Write through the shipped API.** Same app id, same size:
   ```
   LD_PRELOAD=/tmp/nac/libNacPclSeed.so \
   NAC_PCL_SEED_APP=ovip-sys-hmi-settings \
   NAC_PCL_SEED_FILE=/tmp/nac-pcl-settings.txt \
   /bin/busybox sleep 2
   ```
   with lines `ERG_OVIP_PROFILE_NAME_1<TAB><hex>`, … The seeder already does
   `pclInitLibrary(app,0)` → `pclKeyWriteData(0,key,0,0,buf,len)` → read-back.
5. **Then open Settings** through the stock tile path. The window's
   `CProfileConfiguration` ctor runs `loadPersistenceKeys()` and emits
   `userNameChanged()`; the QML takes `SettingsApi.selectedUserName`.

**Code changes this implies (deliberately not made here — the Settings lane
`zeron/f3-settings-b9` is reserved, and W6 owns the media/settings scripts):**

| file | change |
|---|---|
| `tools/pcl_fixture_spec.py` | rename the settings app-spec key `ovip-sys-hmi-settings-app` → `ovip-sys-hmi-settings`; add `ERG_OVIP_PROFILE_NAME_1..3` to `SETTINGS_PCL_KEYS` (declared; payload only under the opt-in profile-name file) |
| `emulator-rt/guest/services.d/17-pcl-fixture.sh` | `nac_pcl_tag()` case for `ovip-sys-hmi-settings`; default app list entry |
| `emulator-rt/guest/hmi-start.sh` | `nac_rct_units` default + the `case` tag mapping for `ovip-sys-hmi-settings` |
| `tests/test_pcl_fixture_spec.py` | pin the new id and that the three rows exist in `rct-factory-settings.itz` |

**Markers to read off one gated settings run** (existing seeder vocabulary plus
the shipped DLT line that proves the id):

```
NAC_PCL_FIXTURE_PERSADMIN wait=Ns
NAC_PCL_FIXTURE_PROFILE_NAMES file=… (EMULATOR FIXTURE, not car data)
NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings rc=0
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings key=ERG_OVIP_PROFILE_NAME_1 len=N rc=N ok
NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=N hex=44656d6f
NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings ok=3 fail=0
pclInitLibrary => Application: ovip-sys-hmi-settings     (shipped PCL DLT, SettingsApp pid)
```

and a Settings frame whose profile-name row has non-zero pixels (compare with
`evidence/cloud-20261125-settings7/01-settings-open.png`, which shows
`No profile`). Any `NAC_PCL_SEED_WRITE … fail` on the name keys means the RCT
row/size is still wrong; `-36` means the PAS was not up.

---

## E. `NAC_MMS_PROVIDER_ENV` (B9 media datum) — brief

* It is an **echo, not a knob**: `emulator-rt/guest/nac-tile-apps.sh` prints
  `NAC_MMS_PROVIDER_ENV mode=<NAC_TILE_MMS_MODE> alias=<NAC_MMS_MODE> diagenv=…`
  as the first action of `start_media_provider()`. The datum exists so a missing
  knob is a measured fact instead of a silent early return (`data-fleet-2/3`).
* The real input is **`NAC_TILE_MMS_MODE=mock`** (alias `NAC_MMS_MODE`). It must
  be `NAC_TILE_*`-prefixed to ride the gate's typed `export` preamble — the
  original bug was exactly that a plain `NAC_MMS_MODE` never reached the
  launcher (`CHANGELOG.md` 2026-12-01).
* Status after the passthrough fix: `evidence/data-2026-12-01/f3-media-run8/`
  shows `NAC_MMS_PROVIDER_ENV mode=mock alias=unset diagenv=present` and the
  provider owning `com.contiautomotive.Multimedia`, but the shipped Media app
  made **zero** calls (`NAC_MMS_MOCK_CALL` absent) — the remaining gap is the
  app→`IMediaServices` call path, which the media lane attributes to in-process
  CAS (`MMS_DB_*` in `libAfwMediaAppFrameworkService.so`), not to PCL.
* Relation to the PCL/PAS map: **none at runtime**. Media's PCL keys are device
  memory / play mode (declared-only in the media RCT); the track list comes from
  the MMS service. The two B9 halves share only the RCT/PCL tooling, not a data
  path.

---

## F. Observations vs inferences, and no-claim

**Observations (static, this session):** §A service/unit/bus/objects/methods and
the mqueue side-channel; §B the read chain, the key table, the width-0 semantics,
`CKey::load`'s `pclKeyGetSize`→`pclKeyReadData` sequence, `pclInitLibrary`'s
hard `-36` on IPC failure, the Settings app id literal and the code site that
passes it; §C the per-app directory rule and the current fixture's Settings app
id / missing RCT rows; §E the echo vs knob and the run8 outcome.

**Inferences:** §C.4 (name mismatch is what keeps the placeholder once the PAS is
up) — one runtime line discriminates it; §D's exact RCT size choice is a design
recommendation, not a measurement.

**No-claim:** no runtime run was made (offline worker); nothing here proves the
Settings screen renders a seeded name, that the SettingsApp logs
`pclInitLibrary => Application: ovip-sys-hmi-settings`, or that the shipped RCT
size for these keys is any particular number. `vehicle_tested=false`,
`installable=false`; no firmware/QML/binary byte was modified.

## G. Single next observation for B9

**One gated settings run** with the PAS confirmed *and* the corrected app id/RCT
(§D): read `NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings ok=3 fail=0` **and** the
shipped `pclInitLibrary => Application: ovip-sys-hmi-settings` line from the
SettingsApp pid. Two lines settle it: if both appear and the name still shows
`Profile N`, the failure is downstream of PCL (QML binding / `userNameChanged`
ordering); if the SettingsApp line shows a different id, that id is the RCT key.
