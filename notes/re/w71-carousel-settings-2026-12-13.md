# W71 | Stock HOME and Settings

Offline only. vehicle_tested=false, installable=false, installability_verified=false.

## Evidence and limits

Both W70 consoles (slot3-settings and slot4-apps under /tmp) show the same
Consumer replies immediately before HOME. GetNodeState returned **2**,
HmiSessionState **3**, ForegroundLUCRegisterSession **1**, each followed by
status 1 (slot 4 lines 1328–30). Neither sample shows node 3 and HMI 5.
The shipped NSC mapping in RE-LUC-CHAIN pairs 2 with BaseRunning, 3 with
LucRunning, 4 with FullyRunning and 5 with FullyOperational. rt-start sources
hmi-start.sh whose optional nsm_drive stops once org.ovip.uifwk is owned,
already true here. No evidence supports forcing 6 or changing session owners.

Both masters, internal and system apps ran. The internal service was owned.
The three HmiAfwk introspection checks returned zero, but they suppress bus
errors and test different paths from the working status groups. DLT shows
SettingsSharedMemory date/time reads. Neither proves SettingsHMI ownership.
The GAL skips W5 display/HMI overrides, retains the stock tree and masks
neither Settings nor a launcher or HmiAfwk unit. The masked SensorFramework
has a vehicle mock reporting both sensor names.

* HOME wrote 0f01240501 after a successful hotkey handshake. W68 identifies
  UserOn and command 32 as the local handler gates. Neither receipt nor
  UserOn was observed. The absent marker can follow a hidden zone 0 and
  missing player callback. It is not a direct HOME condition. W66 explains
  zero occupied detached slots even with a registered local HMI_2115.
  The six-tile witness uses extra carousel controls on a different path.
* The 2,213 changed left pixels and zero centre pixels after the right gear
  do not prove Settings dispatch. The sustained left notification list
  establishes a working touch and centre path in the other boot. Settings
  depends on a separate SettingsApp and SettingsHMI bus endpoint (see
  SIX-TILE-SHOW-PATHS §3.3). The stock unit is also the master's fallbackLUC
  target. W70 did not record its owner or a successful show request.

## Why run-real opens HOME

REAL-APPS.md lines 192–205 identify seat 1 HMI session 3 as product
Mode 3 Active. LucRunning is a node value in a different enum. The optional
hmi-start.sh nsm_drive stops at master ownership. When unowned it tries
application mode 4 and node 3 then 5. There is no evidence that changing
the active HMI session is required.

run-real.sh and six_tile_witness.py enable CAROUSEL_TEST, KEEP_OPEN and
SUPPRESS_ONOFF. In guest-src/nac_hmi_trace.h around 1315 a five-second
timer schedules openCarousel. The wrapper around 1692 directly calls
onEnterUserOnState, setRunupComplete and closeWelcomePanel before the real
open. This is diagnostic intervention in the HMI. No equivalent public
Launcher call is established by SIX-TILE-SHOW-PATHS, which covers app
selection after the carousel is available. The native lane retains the
stock applicationStarted and command 32 path without forcing UI state.

## Boundary changes and next witness

Coordinator W69 A/B evidence supersedes the earlier replay hypothesis.
Removing registration in 522514c4 lost chrome. Restore W1 and vehicle
mock replay as in 7a0bddcf plus ed8212b5. After group delivery, check
SettingsHMI and queue its stock service if unowned and HMI names are up.
Log ownership after at most 15 polls. No direct panel request.

Before HOME, only from confirmed BaseRunning, request application mode 4
and the missing NSC transitions 3, 4, 5 through real LifecycleControl.
Check status 1 and read back the expected predecessor before each step.
Stop on disagreement or error and retain the HOME attempt. The final
fully operational marker requires readback. This tests a missing lifecycle
transition, not a proven UserOn dependency.

Check NAC_STOCK_SETTINGS, NAC_STOCK_NSM, command receipt, zone 0 and
fallback selection on matched boots. Check whether prestarting Settings
changes the baseline. Require six visible tiles, chrome, sustained Settings
and Notification Center after their respective taps. No QEMU run or
visual recovery claim.
