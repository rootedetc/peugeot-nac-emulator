# RE: NAC LUC / Apps-show chain (2026-11-26 local session)

All findings below are from the **shipped** binaries in
`firmware/w4-44.07.33.32/` (decompiled locally with Ghidra, read-only; no
firmware/QML/binary bytes edited) plus the public GENIVI sources
(`node-startup-controller`, MPL-2.0) for cross-checking. This is the chain the
Apps/Nav tiles need; `vehicle_tested=false`, `installable=false`.

## The chain (verified pieces + still-open pieces)

1. **NSM session-state conductor → master.** `UIFwkMasterProcess`
   `NSMWrapper::sltSessionStateChanged(session, seat, state)`:
   - `session == "LUCRegisterSession" && state == 2` →
     `sgnBeginLUCRegistration` (→ `HMILc::sgnBeginLUCRegistration` →
     `HMIMaster::sltRegisterLUCtoNSC`), then the master calls NSM
     `Consumer.SetSessionState("ForegroundLUCRegisterSession", seat=1, state=2)`.
   - `session == "DiagnosisSessionType" && state == 0x40` → `sgnMode3Active`.
   `HMIMaster::sltRegisterLUCtoNSC()` builds `QMap<int, QStringList>`
   `{0: ["luc@<id>.service"]}` and calls the **NSC** service
   `org.genivi.NodeStartupController1.NodeStartupController.RegisterWithLUC`.
   It first requires `getBrokerBySSWApplicationId(0x16d8)` to be non-empty.
2. **NSC persists the LUC.** `BeginLUCRegistration` starts a candidate,
   `RegisterWithLUC(a{ias})` merges it, `FinishLUCRegistration` writes the
   `a{ias}` GVariant to `LUC_PATH`
   (`/var/lib/node-startup-controller/last-user-conext`) — the stock
   persistence file a previous session leaves behind.
3. **Next NSC start replays the LUC.** `luc_starter_start_groups()` asks NSM
   `LifecycleControl.CheckLucRequired` (NSMC `NsmcLucRequired()` returns true
   and logs `LC: LC NSM ask LUC`), reads `LUC_PATH`, and calls systemd
   `StartUnit("luc@<id>.service")` per entry. `luc@.service` runs
   `luc-client.sh <id>`, which writes the request into
   `/tmp/luc-manager.fifo` (the stock LUC manager then starts the real app
   unit; the manager is **not** needed for the StartUnit marker — it daemonizes
   only under a `/bin/systemd` parent and its dlt-adaptor pipeline froze the
   lane, so it stays off).
4. **NSC target monitor → NSM node state.** `target-startup-monitor.c`
   (upstream semantics, matches the shipped binary exactly): on
   `JobRemoved("focussed.target"/"unfocussed.target"/"lazy.target")` it calls
   `Manager.GetUnit`, reads the unit's `ActiveState`, and on `"active"` calls
   `NSM LifecycleControl.SetNodeState` with LUC_RUNNING(3) / FULLY_RUNNING(4) /
   FULLY_OPERATIONAL(5). `SetNodeState(BASE_RUNNING=2)` is set once at monitor
   construction.
5. **LUC completion.** `libNodeStateMachine.so` `LcCheckRegisterLUCStatus()`
   calls NSC `FinishLUCRegistration` when both the audio and foreground LUC
   register sessions are active (`AudioLUCRegisterSession`,
   `ForegroundLUCRegisterSession` — fed by `LcSetAudioLUCSessionState` /
   `LcSetForegroundLUCSessionState` from NSM `SessionStateChanged`).

## Where the diagnostic lane stood (2026-11-26 evening)

- Steps 2-4 are exercised end-to-end in `evidence/w6-luc-seed-1`: the seed
  helper makes the real Begin/Register/Finish calls, NSC writes the file,
  restarted NSC runs `StartUnit luc@ovip-sys-conn-internet-app.service`
  (systemd1 shim), and the shim's synthesized target startup moves NSM through
  BaseRunning(2) → LucRunning(3) → FullyRunning(4) → FullyOperational(5).
- Step 1 is the open piece: who sets `LUCRegisterSession` active. The master
  only registers `HmiSessionState` + `ForegroundLUCRegisterSession`; the
  string `LUCRegisterSession` also exists in `AudioSystemAdapter` (its
  `CLifecycleConsumerImplement::stlHandleSessionStateChanged`) and in
  `libNodeStateMachine.so`, so in production the audio lifecycle consumer /
  NSMC state machine drives it. The diagnostic lane does not run
  AudioSystemAdapter, so no one raises that session.
- Driving it through the **public NSM Consumer API**
  (`RegisterSession("LUCRegisterSession","HmiLc",1,1)` then
  `SetSessionState(...,2)`) is the emulation of that missing conductor and is
  the next measured step; NSM emits `SessionStateChanged` to the master,
  which is wired to `NSMWrapper::sltSessionStateChanged`.

## Method notes

- Ghidra scripts added: `tools/DecompileMatch.java` (regex-selected
  functions), `tools/DecompileStringRefs.java` (functions referencing an ASCII
  needle). Full dumps kept locally under `decomp/` (`master-all.c`,
  `nsmc-all.c`, `nsm-all.c`).
- `nm -D` symbols of the shipped binaries are rich (no full strip), which is
  what made this chain readable: `NSMWrapper::sgnBeginLUCRegistration`,
  `HMILc::sgnBeginLUCRegistration`, `LcCheckRegisterLUCStatus`,
  `LcRegisterSession`, `NsmcLucRequired`, etc.

## Round-2 additions (goal round 1, 2026-11-26 late evening)

Full decompile of `libHMIMasterLib` (1162/2614 functions; helper scripts in
`tools/`, local dump `decomp/hmimaster-full.c`) closes the show question:

- **Only writer of `mRequestedAppId`:** `HMIMaster::setMainScreenActive(QString)`
  -> `writeLastUserContext(QString)`; `setMainScreenActive` is reached from
  `ClientBroker::sltMainScreenActive(clientId, appId)` for broker clients of
  descriptor type 1/2. `writeLastUserContext` assigns `mRequestedAppId` **only
  after `CPersistence::CKey::save` succeeds**.
- **Only show trigger:** `HMIMaster::notifyAlive(clientId, unit)` (from
  `ClientBroker::sltAlive`) requires
  `mRequestedAppId.indexOf(unit) != -1`; on match it calls `startLUCApp()`
  immediately (LUC-delay flag clear) or arms the QTimer at `master+0x4b8`
  ("LUC delay start"); `startLUCApp()` -> `ClientBroker::notifyShowMainScreen`
  -> `sgnShowMainScreen`. `ClientBroker::sltLUCEnable` is one-shot and only
  calls `startLUCApp` while its delay flag is set.
- **Compiled factory fallbacks** (static QString init in libHMIMasterLib):
  `readLastUserContext()` cold fallback = **`ovip-sys-radio-app.service`**;
  `fallbackLUC()` factory app = **`ovip-sys-hmi-settings.service`**. On a cold
  rootfs the master's requested app is therefore the radio unit, which no
  Internet/Navigation app unit can match.
- **The Internet app exports no show method.** A recursive live D-Bus walk of
  every name owned by the app pid found only `/WifiAppServiceObj` with
  `com.wifiapp.service.dbus.getAvailability` (plus standard
  Introspectable/Properties/Peer); no `sltShowMainScreen`-style method exists
  on the bus, so the domain-show shortcut used by Media/Phone/Settings/Drive
  cannot be applied to it.
- **The W1 internal-app broker hook does not publish HmiAfwk objects**
  (`NAC_W1_HMIAFWK_NODE com=0 internalapp=0 settings=0`), so it cannot be used
  to induce a show either.
- **Where the missing data comes from:** the shipped
  `/usr/bin/run_after_Full_SWL.sh` documents factory provisioning:
  `persadmin_tool -c install -p PSA_NAC_WAVE2_ALL_ResourceInstallation.tar.gz`
  plus a `genivi-pers_4096.ubifs.fsn` image flashed to the NAND persistency
  volume. Both are factory/USB-key artifacts and are **not shipped** with the
  emulator firmware/rootfs, which is exactly why PCL reports
  `Not RCT available for application ovip-sys-hmi-uifwkmasterprocess` and why
  `readLastUserContext()` falls back to the radio unit.

Consequence: the Apps/Nav show half cannot be completed from the shipped
artifacts without either (A) the vendor persistency/resource-installation
data, or (B) an explicitly authorized runtime fixture that injects the missing
persisted Last-App-Id into the master (documented workaround, not a
stock-flow proof).

## RCT data format (goal round 2) — recovered from the public upstream source

The emulator has no factory `/Data` persistency partition, so PCL's RCT gate
was the last blocker. The missing data format is public: the persistence stack
is Continental's, open-sourced as Tizen IVI
`profile.ivi.persistence-common-object` (MPL-2.0). Recovered facts (verified in
the shipped binaries by decompilation):

- RCT/local DBs are **SQLite 3** files. Exact schema used by
  `pers_lldb_open`/`pers_lldb_write_key` (`libpers_common`):
  ```sql
  CREATE TABLE IF NOT EXISTS LocalDB (ResourceID TEXT PRIMARY KEY, DataSize INTEGER, Data BLOB);
  INSERT OR REPLACE INTO LocalDB (ResourceID, DataSize, Data) VALUES('<id>', <size>, ?);
  SELECT * FROM LocalDB WHERE ResourceID='<id>';
  DELETE   FROM LocalDB WHERE ResourceID='<id>';
  ```
- A row's `Data` blob is `PersistenceConfigurationKey_s` — exactly **212
  (0xd4) bytes**, which is also the success size PCL's `get_db_context()`
  checks for:
  ```c
  int policy;        /* 0 wc, 1 wt, 2 na */
  int storage;       /* 0 local, 1 shared, 2 custom */
  int type;          /* 0 key, 1 file */
  int permission;    /* 0 rw, 1 ro, 2 wo */
  unsigned max_size;
  char responsible[64];
  char custom_name[64];
  char customID[64];
  ```
- RCT lookup paths (captured live with the `NAC_RT_STAT_SPY` preload):
  `/Data/mnt-wt/<app>/resource-table-cfg.itz` and
  `/Data/mnt-rd/<app>/resource-table-cfg.itz`, where `<app>` is the systemd
  unit name without `.service` (so `ovip-sys-hmi-uifwkmasterprocess`).
- Path/data organisation (same source): local data
  `/Data/mnt-wt/<app>/wt.itz`, cached `/Data/mnt-c/<app>/cached.itz`,
  shared public `/Data/mnt-wt/shared/public/`, node/user/seat subfolders
  (`node`, `user/<n>`, `seat/<n>`).

With that, `tools/make_rct_fixture.py` generates a valid RCT (rows for
`ERG_OVIP_HMI_LAST_APP_ID` — the key HMIMaster's writeLastUserContext writes —
and `hmi-ovip-luc-application.txt`) as an emulator **data fixture**
(`NAC_RT_SEED_RCT=1`). No shipped binary or byte is modified; this is the
factory data a real car has on its persistency partition.
