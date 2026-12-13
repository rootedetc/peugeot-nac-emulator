# W68 · Native HOME timing and screen key

Offline only. vehicle_tested=false, installable=false, installability_verified=false.
No firmware directory in this worktree. Addresses below use the checked-in
decomp/libHMIInternalApplication.c and W66's file-path identification.
Fresh ARM disassembly and exhaustive indirect call coverage remain unavailable.

## Why the marker cannot diagnose the blocked branch

* secondStageInitialization (379071f4) calls watch then zonesChanged
  (lines 8845–46). The callback thunk 379071ec adjusts this by -0x98.
  zonesChanged (379070e0) snapshots zones and updates status. Zone 0
  shown and incomplete triggers file creation BEFORE testing screen +0xa0.
  Only if that screen is absent does this branch call setRunupComplete,
  then close welcome if !+338 or +339, else play video. A separate
  trailing test requests the screen if absent.
* sltPlayerStateChanged (37906d3c) calls setRunupComplete for state 0
  when incomplete. State 2 closes welcome only when already complete.
  Other values exit. These are the two explicit setter calls (8703, 8735).
  Neither directly checks NSM, CarInfo, Settings, broker or frameSwapped.
  applicationStarted (3790619c) enters carousel UserOn separately (8124).
* setRunupComplete (37906cb4) if incomplete tries the file, sets +330,
  emits the change and conditionally calls through +2fc. The helper
  (37906a64, lines 8479–8536) latches DAT_3794d7a8 BEFORE QFile::open
  mode 2, ignores the result and skips subsequent attempts. Even a failed
  first open can coexist with completion. Neither timeout observes zone 0,
  player state, file errors or +330. The exact false predicate is unknown.

## W67 console lines in slot 3 / diagnostic slot 4 order

Touch ready 615/661, DLT FIFO recreation warning 658/612, opt extraction
rc=0 670/627, internal owner 1167/2109, status signals 1270–71/2212–13,
LUC 1306/2248, timeout 1416/2348, handshake and HOME 1418–19/2360–61,
screen key 1420/2362, zero failed units 1466/2402. Both network workers
still time out at 2094,2096/3044,3049. The available key precedes these
timeouts. Status signals alone do not prove visible chrome or input delivery.
Both logs have 49 pan=0,0 virtual=1920,1440 samples with blank and
consoleblank unknown. No causal difference in NSM or /Data is established.

W67 pre-1…3 and post-3 RGB counts are 0 / 335891 with empty centre
x=320…1599. Slot 3 result has null first genuine frame. Slot 4 GAL
2020–22 already has whd-rgb=0x52013 (335891), centre-rgb=0 before
status signals or HOME. This source lacks centre content upstream of
the blit. Slot 3 lacks comparable GAL diagnostics. W64 slot 3 pre1
338098 also has empty centre. W65 diagnostic pre-2 has 16331 lit pixels
including centre, opt rc=1 line 580 and HOME line 2653. W66 records
W65 slot 3 black by pre-3. Blackout thus predates the new delay and opt
mount. Neither the later sampling window nor bridge scheduling is isolated.

## Change and remaining witness

Observe the file before and after the single HOME sequence without
holding nac-broker ExecStartPost for 30 seconds. Both network hooks
wait for the actual screen key consumed next on shim boots, logging
KEY_FOUND independently of HMI readiness. Missing keys retain the
configured timeout. Diagnostic EGL logic remains. No synthetic runup.
Builder refreshed_script_members matched stock-home and stock mock
bytes. All three scripts passed sh -n and both requested suites passed
66 tests. A matched live run still needs zone/player and file-open
observations, input receipt, stable chrome and six visible tiles.
