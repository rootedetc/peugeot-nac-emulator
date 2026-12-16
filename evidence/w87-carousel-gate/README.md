# W87 — six-tile carousel gate discriminator

## Relocation-aware AEC witness, 2026-12-16

One fresh A0 run in `/tmp/w87-wide.LaScgq` on 455eb36f with the trace
change in this commit. Reused the prior run.sh and probe.py with
`NAC_STOCK_AEC_TRACE=1` exported. Slot 5, snapshot=on. The observer
checks translated ARM words at page-relative offsets and rechecks the
executing page SHA-256 in RAM. The firmware-backed host test checked all
18 words and page hashes in executable ELF segments. All five tests in
test_native_home_trace.py passed with NAC_ASSETS set.

[Observed order](wide-order.txt). The executable entry page (hmi) matched
before the call page (calls) became visible. Both matched at carousel
registration, the lifecycle start call, successful service load, metadata
call and registration-finished dispatch. The last event is the BL at
ControlService +0xad8c to the onRegistrationFinished PLT stub at +0x5b08.
At that instant control_pages=111 independently matched the reply,
registration and dispatch pages (+0x6000, +0x7000, +0xa000) at one bias.
The console maps InternalApp to PID 2561 and both HOME bus signals target
2561 (51878 and 60611 ms). Page identities alone do not establish PID.

The trace does not show a matching reply entry at +0x6e80. Both observed
reply entries lack the executable fingerprints and precede the matching
dispatch. The constructor and register controls also lack these fingerprints,
despite the later dispatch. Thus the first **observation gap after dispatch**
is the PLT transfer to the implementation. The actual resolved destination
and callback coverage there remain unknown. No missing AEC transition,
failed registration or SystemState value can be inferred. A next passive
check would compare the PLT destination and return site with the executing
implementation and count rejected page checks separately.

Both HOME handlers took gate → return_path. Six-tile HOME remains unverified.
P0 passed separately with sustained causal tablet input at (109,142).
Inspected pre-3 and post-3 show LOADING → Empty list. Launcher exit 0.
External and witness SHA-256 values matched before and after:
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`.
Gate, witness, wrapper and QEMU PIDs gone, no QEMU or slot 5 lock left.
See witness/result.json, witness/home-trace.local, process-during.txt,
cleanup.txt and tests.log. vehicle_tested=false, installable=false.

## AEC discriminator, 2026-12-16

One A0 boot at 1ac5af24 in `/tmp/w87-aec.NVaGit` with the temporary
`observer.patch` applied, using the recipe below. The earlier compile
failure in `preflight/` never launched QEMU. No runtime change retained.
The positive controls were carousel registration, two runup callbacks
and two HOME sequences. Command 32 bus signals at 51938 and 60502 ms
targeted PID 2555, matching the console InternalApp mapping. Both handlers
took gate → return_path. No start, pause or UserOn marker was observed.
This reproduces the blocked HOME path. It does not locate a failure in AEC.

**Coverage limit.** Zero `aec_sites` records, including zero positive
ControlService controls. The temporary translation filter covered
0x30000000–0x3fffffff and executable pages c/d. ControlService is a
relocatable ELF. Older Settings maps in `evidence/sol-settings/console-final.log`
place it at 0x6e46a000, outside that filter. Those maps cannot establish
the current InternalApp base. The broker map allowlist omits ControlService.
No inference about missing registration, errors, state or signal delivery
is warranted. Executable page d also lacked an independent control.
The extra page fingerprint labels a mapping, not a PID.

**Stock chain to instrument.** HMIInternalApplication 0xd58c calls
ApplicationLifecycle::start. In libBaseClasses, 0x36c2741c calls private
start when the private object exists. In onStartProcessing the loadServices
result at 0x36c29c30 gates the metadata virtual call at 0x36c29c88
(vtable +0x30). In libControlService the constructor writes 3 to +0x34
at 0x7fa4–ac. Thus an initial 0 differs absent an intervening write.
Check registerApplication 0x7b60, onCallError 0x7268, reply 0x6e80 and
forward 0x6fec separately. At 0x6cec r1 is the SystemState value. At
0x67d8 r1 is prior and r4 requested. Follow 0x68a8 through the LifecycleHandler
call at 0xd05c to the existing started marker. No boundary fix justified.

`followup.patch` in the same run directory is an **unrun** alternative
against 1ac5af24, syntax checked with cc -Wall -Wextra -Werror. It scans
user TBs for offsets and matching opcodes, verifies page hashes, and adds
the executable start call, service load result, metadata dispatch, constructor
and error controls. Require positive controls and independent map coverage
before interpreting silence. Neither patch is part of the default observer.

[Event order](aec-order.txt). Slot 5, snapshot=on, exit 0. P0 passed
with sustained causal tablet input (109,142). Inspected pre-3 and post-3
show LOADING → Empty list. Six-tile HOME remains unverified. External
before/after and witness hashes matched the Tier 2 SHA-256 below. Gate,
parent and QEMU PIDs gone, no QEMU or slot 5 lock left. See witness/result.json,
process-after.txt and observed-pids-after.txt. vehicle_tested=false,
installable=false.

## Tier 2 A0 witness, 2026-12-16

Tier 1 at `/tmp/w87-life.rgX4IP` retained zero lifecycle rows. Its probe
was copied unchanged to `/tmp/w87-tier2.uTeCCV` for one run of the A0
recipe below. The opt-in HOME plugin now checks 44 sites. Every carousel
hit checks the translated instruction and re-reads the executing RAM page,
including the opcode, SHA-256 and stable physical mapping. The trace mutex
orders events with validated HOME returns (`homes` counts those returns,
not read attempts). This is temporal correlation, without PID attribution
by the carousel callbacks. No witness acceptance logic changed.

[Filtered trace](tier2-order.txt) from `witness/home-trace.local` (identity
fields removed). No stop or gap. Registration at 0x3790de78 before HOME
and two runup entries at 0x37906a64 between returns validate coverage of
the d000 and 6000 pages. Neither lifecycle pair executed at the pinned
addresses. Each command 32 receipt (DLT ticks 505190 and 615779)
corresponds to handler → BNE at 0x3790cb4c → 0x3790cb50, with no pass or
show call. The epilogue alone would be ambiguous. This supports absent
start through both HOME events, with no evidence of a start then pause.

**Next blocker.** The console shows AEC ownership and seat 1 HmiSessionState
3. Neither proves an InternalApp registration reply or lifecycle transition.
Read-only disassembly of stock 44.07.33.32 AppFwk/Core/libControlService.so
shows onRegistrationFinished calling onUpdateReceived at 0x6fec.
At 0x6a64 the latter compares the context byte array with `SystemState`;
on equality 0x6ce8 loads the first context word for notifyClientToChangeState.
At 0x67d8 the previous state (+0x34) suppresses repeats. The jump table
0x6810–1c dispatches changed state 0 to startApplication (0x68a8), 1 to
stop, 2 to pause (0x68c0). These are library offsets. The stock
HMIInternalApplication executable calls applicationStarted at 0xd05c
and applicationPaused at 0xd33c. Next observe the InternalApp-specific
onRegisterApplication reply, initial and updated SystemState values,
prior state and start signal delivery into LifecycleHandler::onStartApplication.
This witness cannot separate missing registration, non-start context,
duplicate suppression or failed signal delivery. Broker replays cannot
establish which occurred.

**Independent checks.** Slot 5, snapshot=on, launcher exit 0. P0 pass=true,
causal tablet press/release at (109,142), LOADING to Empty list in pre-3
and post-3. Six-tile HMI_2115 remains unverified. External shasum before
and after matched the witness rootfs SHA-256
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`.
No remaining observed PIDs, QEMU or slot 5 lock. See process-during.txt,
process-after.txt, observed-pids-after.txt and witness/result.json in the
run directory. vehicle_tested=false, installable=false.
With NAC_ASSETS=/Users/marko/Documents/peugeot, python3 -m unittest
tools.test_native_home_trace tests.test_stock_home_watch tests.test_home_trace
passed 57 tests, including the pinned build and rejection of changed
opcodes and unrelated page-byte mutations at all 11 carousel markers.

## Original offline study, 2026-12-15

Safety: `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Offline only: no QEMU run in this task, no
firmware/QML/binary bytes touched or committed. Raw W84 run dirs stay local;
this directory holds a sanitized extraction (`timeline.csv`, `summary.json`,
regenerated by `extract.py`) plus one opt-in observer change with offline
tests (below). No runtime claim is made here; the proposed witness was not run.

## Original offline analysis

The stock chain to six tiles is `CCarouselHandler::sltInputCommandReceived`
@0x3790ca04 (`libHMIInternalApplication.so.1.0.0`, SHA-256
`aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6`): it logs
entry, calls `ScreenManager::restartTimer`, then **returns silently if
`this[0x54]==0`** (UserOn byte, `ldrb [r4,#0x54]` @0x3790cb44); only past that
gate does `getHmiCommand()==0x20` branch to `requestShow` (BL @0x3790cdc4).
`+0x54` is set to 1 only by `onEnterUserOnState` @0x3790d2f0 (strb @0x3790d3b0),
called solely from `CHMIInternalApplicationMain::applicationStarted`
@0x3790619c, and cleared to 0 by `onEnterVisualOffState` @0x3790d1b8 (strb
@0x3790d278) from `applicationPaused` @0x37906064. In every W84 factorial arm
the handler was entered twice on command 32 and no carousel
`requestShow` token/zone pair followed, while the screen-category DLT bucket
was **not** saturated (9 of 12 in-window rows in every arm) — so the fall-through
is at the UserOn gate with high confidence, not at registration, filtering,
broker forwarding, NSM, Settings ownership, or the loading-panel cache. The
one thing retained DLT cannot distinguish is whether `applicationStarted`
never fired in the native lane or fired and was later cleared by
`applicationPaused`: the old observer kept only the first 4 pre-window
`state` rows and could not even classify `triggerCachedKey` /
`processInputEvent` / `applicationPaused` lines. The fix committed here gives
lifecycle lines their own retention bucket; the exact next gated run and the
execution-level (plugin) follow-up are specified below.

## What the actual lines prove (observation)

Source: local raw W84 runs (`/tmp/w84fact-*` per
`evidence/w84-factorial-2026-12-15/summary.json`), sanitized in
`timeline.csv` (258 retained rows) with per-arm accounting in `summary.json`.
DLT tick = guest 100 µs units. All five arms (`a0/a1/a2/a3/a0b`) show the same
skeleton; ticks below are A0 unless stated.

1. **Dispatch is complete, twice per arm.** Guest HOME write
   `NAC_STOCK_HOME_WRITE=0f01240501` → bus listener
   `NAC_HOME_BUS_SIGNAL … body=(('-#-#',), <(32, 0, uint32 178)>, <(uint32 5,
   true, uint32 N)>)` (N=1,2 in a0/a1/a0b; 1,3 in a2/a3) → DLT
   `CommandManagerImpl::inputCmdReceived( INTER_HMI_OPEN_Z0SELECTION ,
   APP_COMMAND_NONE , 178 , 5 , TRUE )` → 
   `HMIMasterClientLib::sgnInputCmdReceived(out: SOutputLine( 32 , 0 , 178 ) ,
   param: SExtraParam( 5 , TRUE ))` → 
   `CCarouselHandler::sltInputCommandReceived( ( 32 , 0 , 178 ) , ( 5 , true , N ))`.
   `signals=2`, `matches=99..104 shown=52..53` per arm. Registration/filter/
   broker/listener are closed questions (also W82 combined evidence).
2. **Registration lines are the only `HMI_2115` hits.** Retained screen rows
   before HOME: `ScreenManager::registerScreen( 1 , …/MenuPopup_GeneralMenuLogic.qml ,
   HMI_2115_MenuPo…`, `CCarouselHandler::registerInputCommands()`,
   `sltRegisterInputCommand(in: SInputLine( 15 , 0 , 36 , 5 , 0 ,
   ( HMI_2115_MenuPopup_GeneralMenu ) , 1 ) , out: SOutputLine( 32 , 0 , 178 ))`.
   Full-console `HMI_2115` count is 4/arm (3 DLT registration + the host-side
   `NAC_SHMSHOW_NO_MATCH name=HMI_2115 slots=0`, a detached-registry scan that
   W66 showed is expected-empty for local screens). No retained line ever
   names `MenuPopup_GeneralMenuLogic.qml` in a `ZoneManagementUser::requestShow(`
   call or its `SR_SHOWN_FOCUSED` result.
3. **Every `requestShow` line is accounted for without the carousel.** 9
   retained `requestShow` lines per arm. A0 in-window screen rows (9 of cap 12):
   `ScreenManager::requestShow with token` @472832 → 
   `ZoneManagementUser::requestShow( ONOFF_0017_ModuleIsCharging.qml …)` @526647
   → `result= SR_SHOWN_FOCUSED` @526933; token @526947 → `LWHDScreenUILogicZ5.qml`
   @529329/@529413; token @529415 → `RWHDScreenUILogicZ5.qml` @529723/@529807.
   A2 replaces the ONOFF pair with SETT-token @548134 →
   `SETTINGS_0003SkinLogic.qml` @604906/@610158, keeping the L/R pairs. Per
   `ScreenManager::requestShow` decompilation (scrlib.c:19338+), the
   `with token` line is logged synchronously at request entry and the zone
   line follows inside `ZoneManagementUser::requestShowPriv`; the external-
   screen variant would log `external screen with token` (also screen-kind).
   Neither a carousel token line at handler-entry time (≈471440) nor any
   external-variant line exists in the unsaturated in-window bucket.
4. **First HOME drives a parallel Master fallback, not the carousel.**
   A0/A1/A0b: `CHMIInternalApplicationMain::sltShowLoadingPanel()` @472831
   (~0.14 s after handler entry) → ONOFF shown-focused (above). A2/A3:
   `LUCHandler::sltShowMainScreen( 2 )` + `ScreenManagerHandler::sltShowMainScreen()`
   (SETT, ~260 ticks after handler entry) → SETTINGS_0003 shown-focused.
   This is the W84 Settings effect at line level: Master
   `fallbackLUC`→`notifyShowMainScreen`→Settings app shows its main screen.
   It is independent of the handler (handler entry precedes both).
5. **Runup follows the shown fallback screen; second HOME still does
   nothing.** `createRunupCompleteNotificationFile() once` @529828 (A0) lands
   after ONOFF/LWHD/RWHD shown-focused; `sltSetFirstTimeRunupIsDone()` @529836;
   `SettingsSharedMemory::getBlackPanelRequest : 4` ×2. HOME retry (bus seq 2,
   handler @589214) post-dates all of it and is followed by no screen row.
   Preconditions already met by HOME2: filters pass, HK guard armed
   (`sltSetFirstTimeRunupIsDone`), runup file present, a zone-0 screen shown
   focused, NSM=5 (A1/A3) and/or Settings owned (A2/A3) — carousel still absent.
6. **Lifecycle/loading-cache strings:** zero retained hits in every arm for
   `applicationStarted`, `applicationPaused`, `onEnterUserOnState`,
   `onEnterVisualOffState`, `UserOn`, `closeLoadingPanel`,
   `loadingPanelWasHidden`, `triggerCachedKey`, `processInputEvent`,
   `sgnInputCommand`, `notifyShowMainScreen`, `fallbackLUC`, `sltLucTimedOut`,
   `unsuported hmi command` (full-console counts in `summary.json`). Weight
   varies by bucket (see accounting): screen in-window 9/12 (absence strong);
   panel in-window 3/12 (absence of close/hide strong); state in-window 12/12
   saturated and pre-window only 4 kept (absence weak); input in-window 12/12
   in A0-family (a warning emitted immediately after handler entry would still
   have landed in an early in-window input slot — none did);
   `triggerCachedKey`/`processInputEvent`/`applicationPaused`/
   `onEnterVisualOffState` were **unclassifiable** by the old observer, so
   their absence proves nothing either way.
7. **NSM/Settings markers:** A1/A3 verified `FullyOperational(5)` with
   readback, A2/A3 `NAC_STOCK_SETTINGS=queued owner=1 waits=2`; observable
   difference limited to item 4. `secondStageInitialization() runup stage 2
   started` retained pre-HOME in a0/a1/a2/a0b (dropped by cap in a3).

## Static chain (pinned, offline)

From checked-in decompilation plus read-only disassembly of the local
44.07.33.32 tree (`libHMIInternalApplication.so.1.0.0` above;
`libHMIApplicationBaseClassLib.so.1.0.0` SHA-256
`7acf4d9fcc71055a96e4cc3a3a2b8e87d4c3608540b24ae23a82d2fefe86c2f0`):

- Handler @0x3790ca04: entry log → `restartTimer` BL @0x3790cb40 →
  `ldrb r1,[r4,#0x54]` @0x3790cb44, `cmp` @0x3790cb48, `bne` pass @0x3790cb4c
  → fall-through return @0x3790cb50 (handler-entry tick in DLT is the entry
  log, printed before the gate). Pass: `getHmiCommand` BL @0x3790cbc8,
  `cmp r0,#32` @0x3790cbcc, `beq` @0x3790cbd0 → requestShow BL @0x3790cdc4;
  `#105` branch also ends at the same BL; `#2` emits `sgnSelectNextApp`;
  else logs `unsuported hmi command` (string @0x379374d8, resolved offline).
  Command 32 is certain: registration constructs `SOutputLine(0x20,0,0xb2)`
  (decomp:12933) and every bus/DLT tuple prints `(32, 0, 178)`.
- `+0x54`: written 0 in CCarouselHandler ctor (decomp:13410, handler object at
  main+0x15c); 1 only in `onEnterUserOnState` @0x3790d2f0; 0 only in
  `onEnterVisualOffState` @0x3790d1b8. Callers in this library:
  `applicationStarted`→UserOn (decomp:8124), `applicationPaused`→VisualOff
  (decomp:8070). `openCarousel` @0x3790d028 and
  `sltHandleMultiFingerTap` @0x3790c3c8 are also UserOn-gated — no alternate
  stock route to `HMI_2115` bypasses the byte.
- Who calls `applicationStarted`: `HMIApplicationMainBase` lifecycle
  (AFWK/AEC). Base `sltRegistrationDone` @0x377f13e4 (base lib) does
  `setAppId` + `HMIMasterClientLib::sltApplicationIdAvailable` + virtual
  `onRegistrationDone` (vptr+0x3c; empty in base, not overridden by CHMI).
  In the combined-lane log (`evidence/w6-luc-watch-1/console-final.log`
  lines 1953–1956) the stock sequence `onRegisterApplication` (AEC) →
  `registerMe` (ProfileManagement) → `NAC_HMI_TRACE applicationStarted` (the
  emulator trace wrapper in `nac_hmi_trace.h:1706`, logging after the real
  call) proves the virtual does fire on that lane; the carousel there was
  opened by the opt-in `CAROUSEL_TEST` forcing (`activate stock carousel`),
  which is exactly the intervention the native lane must not use as evidence.
- Master side: `Launcher::processInputEvent` loading branch emits
  `sgnShowLoadingPanel` (→ InternalApp `sltShowLoadingPanel`, observed);
  accepted branch emits close(2)/close(1) and clears the cache;
  `loadingPanelWasHidden`→`triggerCachedKey` replay is gated on zone 3.
  `sltLucTimedOut`→`fallbackLUC`→`notifyShowMainScreen` or
  `showInternalPanel(0)` (w68 disasm note). None of these Master strings were
  retained in W84 (wording/classifier), but their downstream effects are
  visible in items 4–5.

## Hypotheses, ranked

H1. **UserOn gate closed at both HOME entries (leading; inference).**
   `applicationStarted`/`onEnterUserOnState` had not run (H1a), or ran and was
   cleared by `applicationPaused`/`onEnterVisualOffState` (H1b), before HOME.
   For: handler entered (entry log precedes gate); no carousel token/zone/external
   line in an unsaturated screen bucket; all 9 requestShow lines paired to
   ONOFF/SETTINGS/LWHD/RWHD; no `unsuported hmi command` where the cmd-branch
   warning would land; NSM=5 and Settings-owned arms identical for carousel.
   Against H1a specifically: run-real lane fires `applicationStarted` at
   startup, and AEC owns its bus name in the native report
   (`NAC_FULLOS_NAME name=com.ovip.afw.ApplicationExecutionControl owner=1`,
   A0 console) — so never-fired needs a mechanism (registration/session not
   completing in the native sequence), which Tier-1/Tier-2 below identify.
H2. **Loading-panel cache never completes (real, but not the carousel gate).**
   Panel shown, never hidden in-window (panel bucket unsaturated, no
   close/hide lines); `triggerCachedKey` invisible to the old classifier.
   But HOME2 is a fresh write that also reaches the handler — a working
   replay would only re-deliver command 32 to the same gated handler. H2
   explains a missing *third* entry, not the missing carousel.
H6. **Gate passed but ScreenManager swallowed the show.** Would still log a
   token (or external-token) line synchronously — none unaccounted. Weak;
   settled definitively by the Tier-2 requestShow-BL execution site.
H3/H4/H5/H7. Settings fallback, NSM state, registration/filter/broker,
   wrong-instance: ruled out for the carousel by items 1–5 (see Answer).

## Change made here (Tier-1 observer, opt-in by construction)

`emulator-rt/guest/stock-overlay/gal-shim/home-watch.sh` (only staged into
the guest when `NAC_STOCK_HOME_TRACE=1`, per
`tools/build_gal_shim_overlay.py`): lifecycle lines
(`applicationstarted|applicationpaused|useron|visualoff`) now classify as
kind `life` with their own bucket (12 in-window / 16 pre-window rows instead
of competing for `state`'s 4); `unsuported|triggercachedkey|processinputevent`
added to `input` (the `vuc_key` CommandReader line `native_home_trace.py`
correlates on is unchanged). Passive post-report DLT read; no guest behavior
or witness verdict changes. Offline: `tests/test_stock_home_watch.py` 4/4
(incl. new `test_lifecycle_bucket_and_launcher_patterns`), plus
`tools.test_native_home_trace` + `tests.test_home_trace` 53 OK (1 skipped).

## A0 experiment recipe

One arm — the A0 configuration on the integrated WINDOW-default base (single
variable vs W84/W86 is the observer above; NSM/Settings already factorially
null for the carousel). Slot per coordinator; `snapshot=on` via gate:

```sh
out=$(mktemp -d /tmp/w87-life.XXXXXX)   # fresh private run dir; copy W86 probe.py into it
env -u NAC_STOCK_GAL_FILTER_DAMAGE -u NAC_GAL_FILTER_DAMAGE \
  NAC_ASSETS=/Users/marko/Documents/peugeot \
  NAC_STOCK_GAL_TRACE=1 NAC_STOCK_HOME_CALL=1 \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 \
  NAC_STOCK_GAL_SHIM=1 NAC_STOCK_GALCORE_STUB=1 NAC_STOCK_LVDS=1 \
  NAC_STOCK_INPUT=1 NAC_STOCK_MT_TOUCH=1 NAC_STOCK_HOME_PLUGIN=1 \
  NAC_STOCK_HOME_TRACE=1 NAC_STOCK_HOME_BUS=1 NAC_STOCK_HOME_RETRY=1 \
  NAC_STOCK_VUC_WATCH=1 NAC_STOCK_NSM_ADVANCE=0 NAC_STOCK_VUC_PERSIST=0 \
  sh tools/qemu_gate.sh python3 "$out/probe.py" --out "$out/witness" \
    --deadline 360 --click-x 109 --click-y 142 > "$out/launcher.log" 2>&1
```

Expected marker outcomes (`NAC_HOME_DLT life …` rows vs HOME ticks):
applicationStarted+onEnterUserOnState present pre-HOME with no
applicationPaused/onEnterVisualOffState → H1a/H1b refuted, go to Tier-2
(requestShow-BL execution / ScreenManager). Started+UserOn then Paused+
VisualOff before HOME → H1b; next target is who pauses InternalApp
(AEC/session). Neither started nor paused in a 16-deep life bucket →
H1a (never fired, or DLT-filtered); Tier-2 execution sites settle it.
`unsuported hmi command` after a handler entry → cmd-mapping surprise
(not expected). `triggerCachedKey/processInputEvent` rows finally visible
for H2 bookkeeping.

## Tier-2 site design

Extend `tools/native_home_trace.c` (already opt-in via
`NAC_STOCK_HOME_PLUGIN=1`, default off in `run-native-qemu.sh`) with
execution sites in `libHMIInternalApplication` (page-hash pinned like the
existing ENTER/BROKER mapping; extend `translate()` TB ranges to the
0x37906000 and 0x3790d000 pages):

| site | VA | word | page SHA-256 |
|---|---|---|---|
| applicationStarted entry | 0x3790619c | 0xe59f3128 | 0x37906000 `60e962889c0122e6aea7b87b07c9ff311ef49f60ee661ef6bb67ce1b2b4fea93` |
| applicationPaused entry | 0x37906064 | 0xe59f3120 | 0x37906000 (same) |
| onEnterUserOnState entry | 0x3790d2f0 | 0xe59f3120 | 0x3790d000 `add0b3e383cfb22b763642027dd6a2cfa3c3db7071dcf23a732321a1e8b6f872` |
| onEnterVisualOffState entry | 0x3790d1b8 | 0xe59f3120 | 0x3790d000 (same) |
| handler UserOn-pass target | 0x3790cbc4 | 0xe1a00009 | 0x3790c000 `46bf99e6f679730e0ae430f4867be679ed7808735158e950a4d71cbcda8cfa59` |
| handler requestShow BL | 0x3790cdc4 | 0xebffb036 | 0x3790c000 (same) |

Count/order relative to the plugin's existing HOME `seq=` returns; gate-pass
without BL = cmd-branch surprise; BLOCKED return (handler entry then
0x3790cb50 with no pass/BL) = H1 execution-proven. Opcode mismatch keeps the
existing fail-visible `stop("opcode")` behavior. No guest change.

## Source index

- Boards: `notes/STATUS-2026-12-14.md` (W80–W86), `notes/STATUS-2026-12-13.md`
  (W61–W81 detail); experiment design `notes/re/w83-home-prereq-loading-to-home-2026-12-15.md`.
- Evidence: `evidence/w84-factorial-2026-12-15/` (summary + README),
  `evidence/w86-window-2026-12-15/` (WINDOW default command/result),
  `evidence/w6-luc-watch-1/console-final.log` (combined-lane applicationStarted).
- Static: `decomp/libHMIInternalApplication.c` (handler 12130, openCarousel
  12344, onEnter* 12413/12468, applicationStarted 8080, applicationPaused 8026,
  registration ctor args 12933), `decomp/scrlib.c` requestShow 19338,
  `decomp/hmiafwk-luc.c` InternalAppImpl ctor; notes `w64-astra-*`,
  `w66-shm-screens-*`, `w68-carousel-disasm`, `w68-runup-carousel`,
  `w70-useron-6tile`, `w71-carousel-settings`, `home-0x20-rootcause`.
- Code: `emulator-rt/guest/stock-overlay/gal-shim/home-watch.sh` (observer,
  changed here), `emulator-rt/guest/stock-overlay/stock-home.sh` (HOME writes,
  runup retry), `emulator-rt/guest/stock-overlay/broker.sh` (foreground
  sequence incl. sltAlive/sltMainScreenActive under `NAC_STOCK_FOREGROUND=1`
  from `stage.sh`), `tools/native_home_trace.c` (Tier-2 extension point).

Carousel acceptance remains red (`pass=false` stands) until a gated run
shows retained six-tile `HMI_2115` content on `/dev/fb0` scanout.
