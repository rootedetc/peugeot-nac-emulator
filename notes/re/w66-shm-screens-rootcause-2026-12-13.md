# W66 | Stock Wayland runup and screen ownership

Offline on 35af4a69, W65 carousel-touch slot3 and carousel-touch-diag slot4
console logs, results, PNGs and shipped 44.07.33.32 ARM libraries.
vehicle_tested=false, installable=false, installability_verified=false.

## Empty detached registry

libHmiScreenManager registerScreen at 0x377578d4 gets the creation strategy
at 0x377579e4. Lookup 0x377559c4 uses populateCreationStrategyData once
and returns 0 at 0x37755a14 on a miss. The shipped
/usr/share/ovip/ScreenManager/UIFWKCreationStrategy.txt has only two
commented examples. Strategy 0 calls ScreenContainer::registerScreen at
0x37757084. Only strategy 1 branches at 0x37756fc8 to 0x377573c8 and
calls 0x377a8574 at 0x37757484, reaching addNewScreen at 0x377a85b8
when the connection field at +0x18 is present. The internal app uses the
two-argument overload (0x37907d78 and 0x3790eefc). Its ELF contains
HMI_2115 and qml/Carousel/MenuPopup_GeneralMenuLogic.qml. The local
CCarouselHandler input path requires UserOn and command 32 (W64).

Slot 3 lines 1221/1740 and slot 4 line 3518 show the HMI-created segment
with one attachment. nac_shm_show.c counts occupied before filtering.
MAX_SLOTS limits printing only. Zero is consistent with local screens,
even after startup. The scan ended before the report. six_tile_witness.py
1435 dumps SHM for diagnostics and 2465–66 enables carousel test, keep-open
and ONOFF suppression. These Xvfb results do not prove stock readiness.
The stock app runs on Wayland with Wave1 imports and HMISystemApplication
is separately active. No evidence requires extra mocks or strategy edits.

## Adaptor probes

report.sh 604–613 counts matching journal errors. Zero means no matches
returned, including if journal output was unavailable. broker.sh 65–69 and
192–201 separately introspects org.ovip.uifwk and suppresses bus errors.
Slot 3 lines 1188–1208 show the internal service and group methods on
com.ovip.uifwk.internalApplicationService. The stock QSF database Service
row resolves HmiAfwkService to /usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.
Both processes opened the database and mapped the plugin. No specific
QSF, PCL or asset failure follows, nor proof of every remote adaptor.

## Loading panel

HMIInternalApplication/qml/LoadingPanel/ONOFF_0017_ModuleIsCharging.qml
is MessagePopup context ONOFF_0017, title onoff_1019_Label_PanelLoadingTitle,
body onoff_1020_Label_PanelLoadingMessage, with sltLoadingPanelWasHidden on hide.
libHMIInternalApplication sltShowPanel case 0 at 0x37905954 calls
showLoadingPanel at 0x379059f4 and requestShow at 0x3790471c.
libHMIMasterLib Launcher::processInputEvent calls hkBoost at 0x3779bf10
and emits sgnShowLoadingPanel at 0x3779c014 on its loading branch.
Launcher strings describe caching the command until the popup closes.
Early HOME is plausible, without a captured panel signal or delivery proof.
Slot 4 HOME line 2653 precedes the 0x3720 blits at 2983/3004, already
before report end at 3759 and both net wait expiries at 3898/3902.
Clock updates recur throughout both runs. No unique missing service is proven.

setRunupComplete (0x37906cb4, called from player state and zonesChanged)
calls createRunupCompleteNotificationFile at 0x37906d00. QFile opens
the ELF's UTF-16 /tmp/uifwk.internalapp.runup_complete at 0x37906bd0.
LUC remains first. HOME waits up to 30 seconds for this stock marker
and skips on timeout. This observes runup, without proving UserOn.
Detached lookup is immediate. Both net hooks use the same marker for shim
boots, retain EGL checks otherwise and report timeouts honestly.
Both runs had HMI_ASSETS_OPT rc=1. prepare.sh now mounts tmpfs on the
empty read-only /opt mountpoint for existing stock extraction. Check rc=0
separately. No evidence makes this the cause of the popup.

## Blackout remains unresolved

Slot 3 pre-1/2 have empty centre and 338224 lit pixels. The entire RGB
bounding box vanishes at pre-3 before touch and stays empty through post-3.
Slot 4 pre-2 through post-3 remain lit at 16331. QMP screendump lacks
per-frame offsets, surface alpha and power transitions. Stock sltShowPanel
has a distinct black-panel case 3 (0x37905960), with no proof it ran.

Compare NAC_STOCK_FB uptime, pan, blank, virtual size and consoleblank
with captures and GAL destination rectangles. The new read-only service
samples once per second after report completion for up to 60 seconds.
Unknown or constant values cannot exclude fast switches or compositor clears.
Check NAC_STOCK_HOME_RUNUP or runup_timeout and require actual carousel
pixels and stable controls. No forced unblank, timer suppression or pan.

build_gal_shim_overlay.py already refreshes stage.sh, prepare.sh,
stock-home.sh and scripts/mocks. The services.d counterpart mirrors
the wait logic. Five sh -n checks and 60/60 requested unit tests passed.
