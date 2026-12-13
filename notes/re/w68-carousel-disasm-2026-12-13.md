# W68 · Native HOME, runup and black panel

vehicle_tested=false, installable=false, installability_verified=false.

Offline ARM disassembly (LLVM, ELF virtual addresses in hex) of 44.07.33.32
NAND usr/lib/ovip. A = HMIInternal/HMIInternalApplication/libHMIInternalApplication,
M = UIFramework/HMIMasterLib/libHMIMasterLib (actual location),
F = AppFwk/Domains/libHmiAfwkService, all .so.1.0.0. A has SHA-256
aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6.
The specified root has neither target QML file loose and the application
directory contains only the library and aliases. Screen identities come
from registration and ELF strings, with decomp/libHMIInternalApplication.c
as cross-check. QML internals and tile visibility were not verified.

## 1. What the missing marker measures

Two direct setter calls in A's ARM text (PLT 378f8f58).

* Player callback 37906d3c, state 0 and incomplete → 37906fac.
  State 2 and complete closes welcome at 37906e80. Other states do
  not set completion.
* Second stage calls watch at 37907310 then zonesChanged at 37907318.
  The latter also has callback thunk 379071ec. After snapshot and status
  update, isShown(0) at 37907120 and incomplete at 37907180 lead to
  the file helper at 37907190. Only then does isScreenShown(manager
  +0xa0, ID +0x318) test the **black panel** (SETTINGS_0004, decomp
  lines 9880–9903). If absent, 379071ac calls the setter. Flags +338
  and +339 select play when the former is true and the latter false,
  otherwise close welcome. The separate tail checks and requests +304.

Setter 37906cb4 skips if complete, calls the helper at 37906d00, writes
+330, emits sgnRunupCompleteChanged and calls virtual +30 if +2fc exists.
Neither caller directly requires NSM, CarInfo, persistence, broker reply,
frameSwapped or QQuickWindow. The helper latches before QFile::open
(37906bc0, 37906bd0, mode 2), then resizes to zero and closes without
checking success. Subsequent attempts skip. Thus black alone cannot
explain a missing marker once the shown-zone branch ran.

W67 console.log in w67-p0-touch-slot3 and w67-p0-touch-diag-slot4
(lines paired below) reports 30 s timeouts 1416/2348 and network
timeouts 2094–96/3044–49. These samples cannot establish continuous
absence in W66/67. If creation would succeed and remain visible, the
leading explanation is neither a shown zone 0 while incomplete nor
a state-0 callback while incomplete. No callback or file result is logged.

## 2. Loading and HOME take separate paths

M sltLucTimedOut enables hard keys at 3776494c, snapshots zones and
tests zone 0 at 37764960. Hidden with broker +29c present calls
fallbackLUC at 377649d0. Its BrokerDescriptor vector +ec scan skips
null and zero first doubleword entries, compares descriptor +c against
the fallback name case-sensitively (37764088–f4). Match generates a
token and calls notifyShowMainScreen at 377641f4. Exhaustion requests
showInternalPanel(0) at 3776416c. **A hidden zone and missing eligible
fallback registration could jointly explain loading and stalled runup.**
A match only requests the app. It does not show HOME automatically.

Another producer is Launcher::processInputEvent (3779bc3c), which
emits sgnShowLoadingPanel with a selected panel at 3779c014.
Close emissions 3779c4e0/ec specify 2 and 1. M trigger/close slots
forward to broker show/hide at 3775f504/3775f38c. F imports
ClientBrokerProxy::sgnShowInternalPanel(int) and its hide peer.
InternalAppImpl::sltEmitShowPanel emits IInternalApp::sgnShowPanel
at 376f136c. A connects sltShowPanel (decomp 6650). Case 0 calls
showLoadingPanel at 379059f4 and requests +30c at 3790471c
(ONOFF_0017_ModuleIsCharging, decomp 9782–9809). Hide requests
+30c at 37904c5c. W65 pre-2's message fits this path. The W65 centre
note reports panel 0 in slot 3. It cannot identify slot 4's producer
or uniquely associate the popup with buffer 0x61199000.

The earlier home-0x20-rootcause note lines 109–122 documents the
0f01240501 VUC → commandReceived → triggerCommand → SSW (1,36,5)
filter pass in a separate run. A registers HMI_2115
(qml/Carousel/MenuPopup_GeneralMenuLogic.qml) at 3790eefc and saves
the ID at +10. applicationStarted calls onEnterUserOnState at 37906254
(flag +54 written 3790d3b0). After restarting the timer, the input
slot requires +54 at 3790cb44 and getHmiCommand()==32 at 3790cbc8–d0
for this HOME branch. It calls requestShow(manager +c, ID +10) at
3790cdc4. No direct marker or loading flag test. W67 LUC enable
1306/2248 and HOME reply/write 1418–19/2360–61 establish neither
delivery nor acceptance. Empty detached lookup 1421/2363 cannot
exclude local registration (W66 SHM note). No single NSM or settings
switch from loading to HOME is established.

## 3. Blackout remains unassigned

A case 3 dispatches to showBlackPanel at 379059d0. When absent it
closes welcome and requests +318 (37905804/10), hidden via 37904db0.
M has BSI and NSM request paths (3775eb78 and 3775ff54) and a separate
sltBlackPanelInformRequest at 3775ebb4 calling shared-memory
requestBlackPanel and sensor setEtatBPDark. These do not prove case 3.

Both DLT excerpts (1837–1966/2775–2898) contain 120 ECU1 records
each, 114 UIAP clock/settings, three CARI and three DMDM “clear
Display Defects 1”. Neither captures panel selection, NSM transition,
VUC power, zone state or surface opacity. All 49 framebuffer samples
per run show pan 0,0, virtual 1920x1440, blank and consoleblank unknown
(1970–2172/2902–3114). Slot 4 lines 2020–22 show 335891 lit pixels,
zero centre. Slot 3 lacks equivalent GAL tracing. W66 SHM and W68
timing notes place the W65 loss before touch and W67 slot 3 already
black at pre-1. The common timeout cannot by itself distinguish slots.
Neither a shared W65–67 cause nor a slot-specific power event is proven.

## Boundary-only next check

Compare matched boots with identical tracing, collecting full early DLT
and passive broker traffic for LUC timeout, registered fallback name,
notifyShowMainScreen versus panel 0/3, zone and player changes and HOME
receipt. Correlate guest file-open result and mount visibility with
the watcher. Timestamp virtual display power, source RGB/alpha, compositor
destination and scanout against each capture. Correct only observed
virtual device readiness, filesystem visibility or display timing faults.
Do not inject registration, synthesize completion, suppress panels or
force unblank. Require six visible tiles and stable chrome after real input.
