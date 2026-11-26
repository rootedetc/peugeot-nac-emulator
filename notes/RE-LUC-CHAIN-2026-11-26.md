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
