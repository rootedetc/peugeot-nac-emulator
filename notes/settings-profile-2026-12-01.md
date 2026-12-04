# Settings profile name — the RCT declaration is the blocker (2026-12-01)

**Lane:** `zeron/f3-settings-b9` (slot pin 2) · continues
`notes/settings-profile-2026-11-29.md` and B9 of `notes/STATUS-2026-11-29.md`.
`vehicle_tested=false`, `installable=false`. No QML/firmware edits; the name
payload stays a labelled emulator fixture.

## 0. Bottom line

| claim | verdict |
|---|---|
| the fixture is wrong (bytes / encoding / file) | **not supported** — the seeder wrote them (`ok=3 fail=0`) once it ran |
| why `pers_admin_svc` was absent in `settings-profile-1` | that run had `NAC_RT_APP_SERVICES` **unset** (`NAC_RT_APP_SERVICES_SKIPPED` from the bare `hmi` mode), so `app_services()` never ran — a lane-setup cause, not a daemon fault |
| why the profile row would still stay `No profile` after that | **the three keys are not rows of the settings RCT** (`SETTINGS_PCL_KEYS` has 10 entries, no `ERG_OVIP_PROFILE_NAME_*`) |
| can a key written only by `pclKeyWriteData` ever be read back | **no** — see §1 (static, from the shipped PCL binaries) |
| fix | declare the keys in the settings RCT (`tools/pcl_fixture_spec.py`), stage them, seed before the master, then open the tile |
| status | probe tooling landed + offline-pinned; **runtime run pending** (no-claim until the markers exist) |

## 1. Static root cause (decomp/pcl-all.c, decomp/perscommon-all.c, perscommon-rct.c)

`pclKeyWriteData` → `get_db_context(db, key, …)`:

* the row is read with `persComRctRead(tbl, key, cfg[212])`; a hit must return
  `0xd4` (212). It does not, for a key that is not in the RCT;
* it then falls to `if (*param_1 != 0xff) → return 0xfffffc17`
  ("resource not in PRCT"), after which — only when the PCL context is 0xff —
  the row is created with `param[3]=0` (storage), `param[4]=0` (type/key),
  `param[6]=0`, `param[7]=0x4000`, `custom_name="default"`.

A locally created row therefore has a **zeroed `PersistenceConfigurationKey_s`**.
`persComRctRead` asks `pers_lldb_read_key(…, 0xd4)` and `lldb_sql_readKey`
(`FUN_356f3ec4`) fails with `0xffebfffd` when fewer than 212 bytes come back —
and `lldb_sql_getKeySize` (`FUN_356f3160`) fails the same way. Net effect:
`pclKeyGetSize() == 0` and `pclKeyReadData() == error` for such a key, while a
`pclKeyWriteData()` on it still reports the byte count (`rc > 0`).

`get_db_context` also rewrites the whole 212-byte config from the RCT on the
read path, so even a row seeded correctly before a client's first open is
re-read from the file, not from RAM.

The consequence for this goal: **`CPersistence::CKey::load()` cannot deliver
`ERG_OVIP_PROFILE_NAME_*` unless those keys are declared in the settings RCT**,
whatever the seeder does. A `pclKeyGetSize` of 0 makes `TabProfile.qml` fall
back to `custom_1305` (`No profile`) — this is the same absence the note of
2026-11-29 already identified, one layer lower.

## 2. What this lane changed

| file | change |
|---|---|
| `tools/pcl_fixture_spec.py` | `SETTINGS_PCL_KEYS` gains the three `ERG_OVIP_PROFILE_NAME_1..3` rows (declared, 4096-byte room = the same "declared but unseeded" form the other ten use; **no payload in the RCT**) |
| `emulator-rt/guest/assets/rct-factory-settings.itz` | regenerated from the spec (data fixture, `tools/pcl_fixture_spec.py --out …`) |
| `emulator-rt/guest-src/nac_rct_ls.c` (+ `build_rct_ls.sh`, `prepare_rt.build_rct_ls`) | **new.** Read-only RCT lister (`nac-rct-ls <file> [key…]`): walks `sqlite_master` → `LocalDB` and prints `NAC_RCT_LS*`, so the guest can answer "is the key a row of THIS RCT?" without sqlite3 |
| `emulator-rt/guest-src/nac_pcl_seed.c` | `NAC_PCL_SEED_SIZE key=… declared=…` on every key (the RCT's declaration width), `NAC_PCL_SEED_READ_WIDTH` to re-read a stored key at its written width, and `rct_declared=` on `NAC_PCL_SEED_INIT` |
| `emulator-rt/guest/services.d/17-pcl-fixture.sh` | `NAC_PCL_PROBE_RCT`/`NAC_RCT_LS*` block (shared_public RCT first: `libpers_common` `gLinkedSharedPublicWtPath`), `NAC_PCL_FIXTURE_POSITION`, run-once guard for the pre-master order |
| `emulator-rt/guest/hmi-start.sh` | `NAC_RT_PCL_FIXTURE_PRE_MASTER=1` runs hook 17 **before the master**; `NAC_RT_PERSIST_UP/DOWN` per persistence daemon; `NAC_PERSIST_ORDER stage=pre_master persadmin=… perscache=… rct_files=…` |
| `emulator-rt/guest/service-hooks.sh`, `rt-start.sh` | the gated loader takes an optional hook-number filter (in-process, same environment) |
| `emulator-rt/guest/nac-tile-apps.sh` | `NAC_RT_PCL_FIXTURE_RESEED=1`: re-assert the rows right before the app starts |
| `tests/test_rct_ls_layout.py` | **new.** The C lister's algorithm restated in Python and compared against sqlite3 on every shipped RCT fixture (all 8), plus the pin that the profile keys are *not* in the old settings RCT |

Offline: `python3 -m unittest tests.test_rct_ls_layout tests.test_pcl_fixture_spec` → 20 tests OK.

## 3. Markers a run must show (acceptance)

Order matters; each line is emitted by shipped code or this lane's helpers.

```
NAC_RT_PERSIST_START persadm                     # app_services (combined mode)
NAC_RT_PERSIST_UP name=pers_adm_svc pid=…        # alive one second later
NAC_RT_PERSIST_UP name=ssw_pers_cache_svc pid=…
NAC_PCL_FIXTURE_POSITION early=1                 # hook 17 ran before the master
NAC_PCL_FIXTURE_PERSADMIN wait=Ns
NAC_PCL_PROBE_RCT unit=ovip-sys-hmi-settings-app path=/Data/mnt-wt/…/shared_public/resource-table-cfg.itz
NAC_RCT_LS_KEY id=ERG_OVIP_PROFILE_NAME_1 found=1 size=212 blob=212 maxsize=4096
NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings-app rc=0 rct_declared=?
NAC_PCL_SEED_SIZE key=ERG_OVIP_PROFILE_NAME_1 declared=4096
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings-app key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok
NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f
NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings-app ok=3 fail=0
NAC_PERSIST_ORDER stage=pre_master persadmin=… perscache=… rct_files=N
```

then the tile: `NAC_TILE_ROUTER tile=settings`, `NAC_TILE_APP_LAUNCH`,
`NAC_TILE_APP_SHOW_SENT`, `NAC_RT_STREAM_CONNECTED`, a real frame.

Discriminators, in the order they can fail:
1. `NAC_RCT_LS_KEY … found=0` → the RCT regenerated did not reach the guest
   (staging), not a reader problem.
2. `found=1` but `NAC_PCL_SEED_READ_FAIL/READ_SIZE_FAIL` → the reader path
   (contract §1) rather than the declaration.
3. seed all OK but `No profile` on screen → then the remaining candidates are
   the app's PCL namespace (`sd_pid_get_unit` of `SettingsApp`) and the
   `SettingsApi::selectedUserName` path, not the fixture.

## 4. Runtime result (2026-12-01, f3-run5 + f3-run8, evidence/settings-2026-12-01/)

Stored so the next lane does not re-derive it:

```
NAC_PCL_FIXTURE_PRE_MASTER
NAC_PCL_FIXTURE_RCT pre_master=1 src=/tmp/nac/assets/rct-factory-settings.itz (boot fixture, staged early)
NAC_RCT_ROWS file=/Data/mnt-wt/ovip-sys-hmi-settings-app/shared_public/resource-table-cfg.itz bytes=32768 profile_key_strings=6
NAC_PCL_SEED_SIZE key=ERG_OVIP_PROFILE_NAME_1 declared=4
NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings-app key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok
NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f
NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings-app ok=3 fail=0
```

`profile_key_strings=6` = the three row ids plus the three occurrences inside the
table's `CREATE TABLE` text (verified offline against the same file).

**Still no-claim:** the Settings frame. Eight runs, all ended before the tile —
B8 (`NAC_MASTER_WAIT owned=0 wait=60s` ×2) or the carousel-ready preflight
deadline. Nothing about the UI is claimed from them.

**Lane notes for the next run:** the guest cannot exec a freshly linked
`-nostdlib` ARM helper (three link strategies, three faults before any output —
entry 0, hand-written `_start`, entry=main under the loader); verify with
busybox `grep -a` instead. The host→guest env forwarder is an allow-list
(`tests/test_rt_env_forwarding.py` now guards it). `NAC_TILE_PCL_STACK=1` brings
PAS/cache up at tile time because `app_services()` starts them before the master
has a bus and `pers_adm_svc` was seen dying one second later.
