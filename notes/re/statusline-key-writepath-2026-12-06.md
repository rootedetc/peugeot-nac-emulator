# Exact write path for the status-line `DateTimeDisp` gate (B3 / G3)

**Lane:** `zeron/orch-re-status-writepath` (W27, offline) · **Date:** 2026-12-06
**Scope:** static RE of the pinned W4 rootfs + the committed decomp dumps; no QEMU,
no build, no runtime run, no firmware/QML/binary byte touched.
`vehicle_tested=false`, `installable=false`.

---

## 0. Verdict

The gate that keeps the clock/temperature invisible is a **PCL persistence key read
by the HMI master process**, not a Settings-app value and not a D-Bus settings write:

| item | value |
|---|---|
| PCL resource id | **`ERG_DSN_BTEL_DATE_TIME_DISP_000`** (1 byte, `00`/`01`, nonzero = on) |
| owning PCL app id | **`ovip-sys-hmi-uifwkmasterprocess`** — the HMI master (`UIFwkMasterProcess`), i.e. **not** `ovip-sys-hmi-settings` and not an "HMI app" id |
| reader | `CSettingsManager::CSettingsManager` during `HMIMaster` construction (`libHMIMasterLib.so.1.0.0` `0x377a0e3c`) → `CPersistence::CKey::load(bool&)` (1-byte read) |
| effect | nonzero → `SharedMemoryManager::setDateTimeDisp(true)` (`0x377ae314`) → `SettingsSharedMemory::setDateTimeDisp` (QSharedMemory byte, `libHmiCommon.so.1.0.0` `0x375a1b98`) |
| downstream getter | `uifwk::InternalAppImpl::isDateTimeDisp()` (`libHmiAfwkService.so.1.0.0` `0x376f0fa8`) → `SettingsSharedMemory::getDateTimeDisp` (`0x375a1c78`) |
| why `valid=0` today | the key is **not declared in the master's RCT** (the emulator ships 4 rows, none is this key), so the ctor's `CKey::load` gets PCL "resource not in PRCT" (−1001) and the flag stays 0 |

**Minimal real write procedure:** declare the key in the master's RCT, then, after
`pers_admin_svc` is up and **before `UIFwkMasterProcess` starts**, write one byte
`0x01` with `pclInitLibrary("ovip-sys-hmi-uifwkmasterprocess",0)` +
`pclKeyWriteData(0,"ERG_DSN_BTEL_DATE_TIME_DISP_000",0,0,"\x01",1)` (rc = 1 =
bytes written). A **post-start** write only takes effect if the RCT row is
`storage=1` (shared), because PCL emits `PersistenceResChange` only for storage 1/2.

This supersedes one attribution in W26's note (`notes/re/status-datetimedisp-shm-2026-12-06.md`):
the string `SettingsImpl::sltSettingsValueChanged DateTimeDisp` lives in
`libHmiAfwkService`, is a **notification consumer** (bitmask of changed settings),
and is not the source of the value. The source is the PCL key below.

---

## 1. The reader chain, with addresses

All paths are under
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/` (read-only).

| # | artifact (sha256) | symbol / site | vaddr | observation |
|---|---|---|---|---|
| 1 | `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` (`cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4`) | `FUN_00010270` | `0x10270` | `CPersistence::CPersistence(this,"ovip-sys-hmi-uifwkmasterprocess")` (decomp `master-all.c:804`); string vaddr `0x236ec`. Then `registerKey` table, `setInstance`, and `HMIMaster::HMIMaster` (decomp `master-all.c:848`). |
| 2 | same | key table `.data.rel.ro` | `0x32230` | pair `(0x24020, 0)` = `ERG_DSN_BTEL_DATE_TIME_DISP_000`, size arg **0** (dynamic). `registerKey` itself is local bookkeeping — 0 `pcl*` calls in `0x37550ce4..0x375513d0`, so it does **not** create an RCT row. |
| 3 | `usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` (`0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec`) | `HMIMaster::HMIMaster()` | `0x37766158` | constructs `CSettingsManager` at `this+0x338` (decomp `hmimaster-full.c:5942`). |
| 4 | same | `CSettingsManager::CSettingsManager` | `0x377a0e3c` (1880 B) | three `CPersistence::CKey(char const*, uint)` ctor calls: `ERG_OVIP_HMI_ANIMATION_SETTINGS` (vaddr `0x377d737c`), `ERG_OVIP_HMI_SCROLLING_SETTINGS` (`0x377d739c`), **`ERG_DSN_BTEL_DATE_TIME_DISP_000` (`0x377d73bc`)**; then `CKey::load(bool&)`; `setDateTimeDisp`; `CKey::setListener` (decomp `hmimaster-full.c:43029-43303`). |
| 5 | same | `CSettingsManager::onValueChanged(CPersistence::CKey&)` | `0x377a0988` (1076 B) | loads the key again, and if the byte changed calls `SharedMemoryManager::setDateTimeDisp` (decomp `hmimaster-full.c:42853-43015`). |
| 6 | same | `SharedMemoryManager::setDateTimeDisp(bool)` | `0x377ae314` (108 B) | calls `SettingsSharedMemory::setDateTimeDisp` (decomp `hmimaster-full.c:53005`). |
| 7 | `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` (`3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8`) | `CPersistence::CKey::load(bool&)` | `0x3754d6a0` | `pclKeyReadData(ldbid=0, key, user=0, seat=0, buf, 1)` at `0x3754d78c`; return must be 1; byte→bool = `b != 0` at `0x3754d954..0x3754d95c`. |
| 8 | same | `CKey::setListener` | `0x375519fc` | `pclKeyRegisterNotifyOnChange(ldbid, key, user, seat, callback)` at `0x37551bc8`. |
| 9 | `usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1.0.0` (`2bc00a67463cad20bdf6024cbd5638ed434c7a8a3d29a45d999b5d4a0639f8a8`) | `SettingsSharedMemory::setDateTimeDisp` / `getDateTimeDisp` | `0x375a1b98` / `0x375a1c78` | QSharedMemory-backed byte (lib imports `QSharedMemory::create/attach/data`). |
| 10 | `usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0` (`b3dd9081676e12ff9ce16e60e750a0c100db7199f56487a4748ac966e8ebc607`) | `uifwk::InternalAppImpl::isDateTimeDisp()` | `0x376f0fa8` (268 B) | calls `SettingsSharedMemory::getDateTimeDisp` (undefined import in this .so). |

The key literal also exists in `libHMIMasterLib` only at `0x377d73bc`; a rootfs-wide
`grep` finds `ERG_DSN_BTEL_DATE_TIME_DISP_000` in exactly: `UIFwkMasterProcess`,
`libHMIMasterLib.so.1.0.0`, `usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`
(sha256 `e83eca1d264a736ae21ac9fdec562474705986ee2666137327a2183587c3a820`, line 436)
and `etc/SysCfg/SysCfgMapCodingFile.xml` (sha256
`99158f334f7abf3619fedd2d1b8203809aedfa8258368c8740190646730bb4a8`, line 3023).
**No Settings-app binary contains it** — the shipped Settings UI does not write this key.

### 1.1 Registry row (the key is a telecoding/SSW coding byte)

```
1;ERG_DSN_BTEL_DATE_TIME_DISP_000;0x0100a48d;1;1;;ovip-core-ssw-diag-telecoding;SSW;PSA_NAC_WAVEX;uidw6369;;;Coding;Telecoding_Fct_OBC; --- ;default;;;"ERG_DSN_BTEL_DATE_TIME_DISP_000":{"size":"1","data":"00"}
```

`SysCfgMapCodingFile.xml` maps the same resource to `Group=Telecoding_Fct_OBC`,
`Size=01h`, `Type User=SYS Seat=0h`, SSW address `0x0100a48d`.

So the **on-car origin** is a 1-byte telecoding/SSW coding value (owner unit
`ovip-core-ssw-diag-telecoding`), and the HMI master mirrors it as the PCL key above.
That is why the value is not a user toggle in the Settings UI.

---

## 2. Persistence mechanics (what has to exist before the read succeeds)

### 2.1 RCT row

`pclKeyReadData`/`pclKeyWriteData` go through `pclCheckDataAccess` (`0x35636540`,
needs PCL initialised + the per-app RCT file present) and `get_db_context`
(`0x35635d04` → `persComRctRead` of the 212-byte `PersistenceConfigurationKey_s`).
A resource that is **not** in the RCT is refused with `-1001`
(`get_db_context`: "resource not in PRCT - not allowed to create shared resource",
decomp `pcl-all.c:8833-8897`). LDB id 0 is used by `CKey`, so the row is mandatory.

Row format (already specced in `notes/re/rct-resource-install-schema.md` and
`tools/make_rct_fixture.py`): SQLite `LocalDB(ResourceID, DataSize, Data)` with the
212-byte blob `policy, storage, type, permission, max_size, responsible[64],
custom_name[64], customID[64]`.

Minimal row for this key (emulator fixture, `tools/make_rct_fixture.py` defaults):

| field | value | why |
|---|---|---|
| `policy` | 1 | same as the other master rows; writable |
| `storage` | **0 (local)** for the deterministic pre-start test; **1 (shared)** only if you need the post-start notification | see §2.2 |
| `type` | 0 (key) | 1 = file resources |
| `permission` | 0 (rw) | `FUN_35624e90` rejects permission=1 as read-only |
| `max_size` | 1 | registry size is 1 byte |
| `responsible` | `ovip-sys-hmi-uifwkmasterprocess` | the app id the reader uses |

The master's RCT today is `emulator-rt/guest/assets/rct-localdb.itz`
(sha256 `6f2cea2ae0238934743ecaeaf73b961fc485cbf052a3414e7d86cd6ae81787d2`), seeded by
`hmi-start.sh` for `ovip-sys-hmi-uifwkmasterprocess`. It contains exactly 4 rows
(`ERG_OVIP_HMI_LAST_APP_ID`, `ERG_OVIP_HMI_LAST_APP_ID_VALID`,
`hmi-ovip-luc-application.txt`, `ERG_PKV_NSM_CURRENT_APPMODE`) — **no
`ERG_DSN_BTEL_DATE_TIME_DISP_000`**.

The CSV/XML "owner" column value `ovip-core-ssw-diag-telecoding` is the **registry
entry's** owner (the SSW diag/telecoding unit); the **PCL app id** is fixed by the
reader process and is `ovip-sys-hmi-uifwkmasterprocess`. Do not use the CSV owner as
the PCL app id.

### 2.2 storage=0 vs storage=1 (this decides the write timing)

`pcl_internKeyWriteData` (`0x3562581c`) → `persistence_set_data` (`0x35631698`):

* `storage < 2`: open the app data DB (`database_get`), write via `persComDbWriteKey`;
  **then `if (storage != 1) return;`** (decomp `pcl-all.c:6638`) — i.e. a **local
  (0) write emits no change notification**;
* `storage == 1` (shared): same write, then `FUN_3562fa48` (`0x3562fa48`) →
  `persIpcSendChangeNotification(...)` (`libpers_common.so.2.1.6`
  `0x356f73d4` → `persIpcSendChangeNotification_DBus_high` `0x35700708`), which emits
  `org.genivi.persistence.pcl.PersistenceResChange` **directed at each client that
  registered interest in that resource name** (decomp `perscommon-all.c:15202`,
  receiver `FUN_356fc3a4` `0x356fc3a4`);
* `storage == 2` (custom): routed to a custom plugin (`A_CUSTOM_ID` / plugin name);
  notification likewise sent.

The master registers interest for this key at ctor time (`CKey::setListener`), so a
shared write is delivered to `CSettingsManager::onValueChanged` without a restart.

**Consequence:** with a `storage=0` row the value must be written **before** the
master's `CSettingsManager` ctor; with `storage=1` it may be written after start and
is delivered by `PersistenceResChange` (the reservation: the emulator has a known
A/B correlation where `storage=1` on `ERG_OVIP_HMI_LAST_APP_ID` coincided with the
master not owning `org.ovip.uifwk`, so test the local row first).

### 2.3 PAS dependency

`pclInitLibrary` (`0x35623d1c`) calls the persistence IPC init; on failure it logs
"pclInitLibrary => Failed to establish IPC protocol for PCL." and returns **−0x24
(−36)** (`pcl-all.c:209`). So PAS (`pers_admin_svc`, GenIVI PAS,
`org.genivi.persistence.admin`, started by `hmi-start.sh` `app_services()` in
`app|combined` lanes) must own the name before the seeder or the master initialises
PCL. `pclKeyWriteData` returns the **bytes written** (`rc == len` = success; `rc < 0`
= failure). The value lives in the app's sqlite store under
`/Data/mnt-wt/ovip-sys-hmi-uifwkmasterprocess/` (libpers_common path strings
`/Data/mnt-wt/%s%s` + store suffixes `/wt.itz`, `/cached.itz`, …; RCT file
`/Data/mnt-wt/<app>/resource-table-cfg.itz`).

---

## 3. Minimal write procedure (exact order)

1. **RCT row (offline/data fixture).** Regenerate the master RCT with the key
   declared (keeps the 4 default rows):
   ```
   python3 tools/make_rct_fixture.py --out emulator-rt/guest/assets/rct-localdb.itz \
     --app ovip-sys-hmi-uifwkmasterprocess \
     --data ERG_DSN_BTEL_DATE_TIME_DISP_000=01
   ```
   (`--data` declares the row with `max_size = 1`; it does **not** store the value —
   the value is written through PCL below.) Verify the row:
   ```
   sqlite3 emulator-rt/guest/assets/rct-localdb.itz \
     "select ResourceID, DataSize from LocalDB where ResourceID='ERG_DSN_BTEL_DATE_TIME_DISP_000';"
   ```
2. **PAS up.** Lane `NAC_RT_MODE=combined` (or `app`) so `app_services()` starts
   `pers_admin_svc`; verify `pidof pers_admin_svc` and
   `NameHasOwner org.genivi.persistence.admin` == true.
3. **Write the byte, before the master starts.** In `hmi-start.sh` the RCT seed
   block and `start_master_guarded` both run **after** `app_services()`
   (`hmi-start.sh:772` vs `:983`), so a pre-master step inserted after the RCT copy
   has PAS up and the RCT present. Do **not** try to do this from a `services.d`
   hook: `rt-start.sh` sources them after the master is up, i.e. too late for the
   `storage=0` row. Payload file + helper (the existing `libNacPclSeed.so` already
   does exactly this call):
   ```
   printf 'ERG_DSN_BTEL_DATE_TIME_DISP_000\t01\n' > /tmp/nac/pcl-datetimedisp.txt
   LD_PRELOAD=/tmp/nac/libNacPclSeed.so \
     NAC_PCL_SEED_APP=ovip-sys-hmi-uifwkmasterprocess \
     NAC_PCL_SEED_FILE=/tmp/nac/pcl-datetimedisp.txt /bin/busybox sleep 2
   ```
   Expected markers:
   ```
   NAC_PCL_SEED_INIT app=ovip-sys-hmi-uifwkmasterprocess rc=0
   NAC_PCL_SEED_WRITE app=ovip-sys-hmi-uifwkmasterprocess key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc=1 ok
   NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01
   NAC_PCL_SEED_DONE app=ovip-sys-hmi-uifwkmasterprocess ok=1 fail=0
   ```
4. **Start the master.** `UIFwkMasterProcess` → `HMIMaster` ctor →
   `CSettingsManager` ctor: `CKey::load(bool&)` reads `01` → nonzero →
   `SharedMemoryManager::setDateTimeDisp(true)` → shared-memory flag 1 →
   `InternalAppImpl::isDateTimeDisp()` returns 1 → the TimeGroup pull no longer
   zeroes `this[0x45]`, so `display_type_exit valid=1` (W2's readout vocabulary).
5. *(Optional, runtime-change variant)* If the row is `storage=1`, the same write may
   be issued **after** the master is up (e.g. from `services.d/17-pcl-fixture.sh`);
   PCL emits `PersistenceResChange`, `CSettingsManager::onValueChanged` fires and
   calls the setter. This variant needs the shared data path (`/Data/mnt-wt/shared/…`,
   strings in `libpers_common`) to exist and is the one to use only if the
   no-restart behaviour is required.

**App id discipline:** the seeder, the RCT row (`responsible`), and the reader must
all be `ovip-sys-hmi-uifwkmasterprocess`. Writing under `ovip-sys-hmi-settings` (or
any other unit) puts the RCT/data under a different `/Data/mnt-wt/<app>/` namespace
and the master's read still fails → `valid=0`.

---

## 4. Why the current lanes show `valid=0` (mapping to W2 run3)

W2's readout: all four `TimeGroup::slt*` slots fire, every exit `avail=0 valid=0`;
the availability byte `this[0x45]` is zeroed by `isDateTimeDisp()`. With this note's
chain the cause is now a concrete, single missing datum: the master's RCT has no
`ERG_DSN_BTEL_DATE_TIME_DISP_000` row, so the `CSettingsManager` ctor's
`CKey::load(bool&)` cannot read a byte, logs
`CSettingsManager::ctor mDateTimeDispKey.load(temp) FAILED` (literal at
`libHMIMasterLib` file offset `0xb7358`), and calls `setDateTimeDisp(false)`. The
getter therefore returns FALSE — corroborated by shipped-log lines in the committed
evidence `evidence/w6-luc-watch-1/console-final.log` (`SettingsSharedMemory::getDateTimeDisp : FALSE`,
7×, and `isDateTimeDisp()` per pull).

Nothing in the chain requires a Settings-app write, telecoding telemetry, or a D-Bus
method on PAS; the only D-Bus piece is the optional `PersistenceResChange` signal for
the shared-row variant.

---

## 5. Observations vs inferences vs no-claim

**Observations (static, this session; artifact sha256 in §1):**
- key literal, owning app id literal, and the `CSettingsManager` → `CKey::load(bool)`
  → `setDateTimeDisp` → `SettingsSharedMemory` → `isDateTimeDisp` chain (§1);
- 1-byte read and `byte != 0 → true` conversion (§1 row 7);
- `pclKeyWriteData`/`pclKeyReadData` require an RCT row (`get_db_context` −1001),
  PAS-up for `pclInitLibrary` (−36 otherwise), and return bytes written (§2);
- change notifications are emitted by `persistence_set_data` **only** for storage
  1/2 (`pcl-all.c:6638` + `FUN_3562fa48`); local writes are silent;
- the shipped Settings-app binaries do not contain the key; the registry CSV and
  `SysCfgMapCodingFile.xml` own it as an SSW telecoding byte `0x0100a48d`, size 1,
  default `00` (§1.1);
- the emulator's master RCT asset has 4 rows and not this key (§2.1).

**Inferences (need the run):**
- value `01` = "display enabled" (1-byte on/off convention of sibling registry rows
  such as `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000`; code proves any nonzero byte is true,
  not that `01` is the car's on value);
- with a `storage=0` row the pre-master write is picked up by the ctor; with
  `storage=1` the same value is delivered by `PersistenceResChange`;
- writing under the settings app id cannot work (per-app `/Data/mnt-wt/<app>/`
  namespacing).

**No-claim / not established here:**
- no runtime run: `display_type_exit valid=1`, `SettingsSharedMemory::getDateTimeDisp : TRUE`
  and any clock/temperature pixels are **not** proven;
- the on-car storage class/`custom_name` of this key's RCT row (SSW ERG registry →
  PCL bridge) is not in the rootfs artifacts — `/Data` is absent, so the shipped
  row's `storage`/`customID` fields are unknown;
- the exact QSharedMemory key string/offset was not re-derived (W26's evidence;
  this note only re-verifies the getter/setter symbols and the QSharedMemory imports);
- the polarity `01` vs another nonzero encoding is not proven.

**REA status (honest):** the REA MCP server is present but unusable on this host —
Ghidra 12.1.4 < the required 12.2 (`provider_unavailable` / `unsupported_version`),
same blocker as W12. There are **no REA evidence ids**; every claim above is
`nm`/`objdump` on the pinned rootfs plus the committed decomp dumps
(`decomp/hmimaster-full.c`, `decomp/master-all.c`, `decomp/pcl-all.c`,
`decomp/perscommon-all.c`) at the quoted vaddrs.

---

## 6. Single next observation

One gated run with (a) the RCT row above, (b) the pre-master seeder, (c)
`NAC_RT_GRAB_STATUSLINE=1`: read, in order,
`NAC_PCL_SEED_WRITE … rc=1 ok` → `SettingsSharedMemory::getDateTimeDisp : TRUE` →
`display_type_exit … avail=1 valid=1` → bright clock/temperature pixels in the two
0…90 status bands. Each failure has one discriminator: `rc<0` → RCT row/app-id
mismatch; seeder ok but getter still `FALSE` → the ctor read ran before the write or
the shared-memory key differs (re-open W26); getter `TRUE` but `valid=0` → the gate
is not `isDateTimeDisp` after all (re-open W2's conclusion).

`vehicle_tested=false`, `installable=false`.
