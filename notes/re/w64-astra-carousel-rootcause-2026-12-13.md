# W64 Astra — stock HOME ingress and the blank centre

Offline only. vehicle_tested=false, installable=false, installability_verified=false.

The W63 slot 3 pre-1 PNG has 168267 nonblack RGB pixels at x=0…319,
zero at 320…1599, and 167624 at 1600…1919. The 335891 total proves
the centre is black. It cannot identify where content disappeared.

## The confirmed mismatch

* W63 console lines 1261–1262 show LUC and HOME. HMIMaster::sltLUCEnable
  (0x37761890) only calls startLUCApp when +0x4d1 was set and the signed
  index at +0x4c0 is nonnegative. W63 HOME used nac_dbus_call.c without
  NAC_DBUS_CALL_WAIT_MS. Its success means send/flush only.
* ClientBroker::sltForceInputNotification (0x3778b560) takes an integer.
  As documented in home-0x20-rootcause-2026-12-12, that path generates
  0f 00 24 05 00. If it reaches triggerCommand the steering type 0
  fails SSWFilter. Earlier gates include the hotkey guard. There is no
  W63 trace proving which gate fired. The real CommandReader constructor
  (0x3776ee18) opens /dev/vuc_key with 0x800 and readCommand (0x3776e934)
  reads five bytes. W64 supplies 0f 01 24 05 01 there via a private-mode
  devtmpfs FIFO with a persistent writer to prevent EOF notifications.
  A non-FIFO device is left untouched. stock-home.sh checks the Master fd
  and waits for the broker hotkey handshake (0x37760804 checks client ID)
  before writing. The handshake models runup at the broker only.
* run-real.sh exports NAC_RT_CAROUSEL_TEST=1. nac_hmi_trace.h directly
  invokes onEnterUserOnState, setRunupComplete and closeWelcomePanel.
  It separately requests LW/RW status windows and supports reparenting.
  Those captures cannot establish native startup. In stock code,
  applicationStarted (0x3790619c) enters UserOn (0x3790d2f0) setting
  carousel +0x54. sltInputCommandReceived (0x3790ca04) requires that byte
  before command 32 can request HMI_2115. Status visibility also depends
  on zones (establishStatusBarStateWHD 0x378ffb34).

## Limits of the logs

W63 lines 1225–1239 show named group signals and negative introspection.
All three broker.sh probes precede LUC and suppress D-Bus errors. Master
2257 mapped libHmiAfwkService and opened QSF DB fd 16. Ownership and
mapped libraries cannot establish remote adaptor publication or an
NSM session transition. The IPC inventory has settings size 1428 and
no size 3213. nac_statusline_shm.c exits 1 on absence, which broker.sh
also labels TIMEOUT. UIAP DLT 15389–15399 shows display format 0 and
getDateTimeDisp TRUE separately. No evidence makes 0 a visibility veto
or establishes that a status QML window actually attached.

W62 Mesa diag slot 4 has four FilterBlits. XRGB 0xd3 at 0x60000000 and
alternating ARGB 0xd4 at 0x60a8d000 / 0x6151a000 matched, target
0x45700000. trace_cpu_surface reads only (0,0) on lock/unlock.
Opaque black there cannot establish a full black source or count windows.
The earlier W62 timeline's single registered zone cannot be extrapolated
to W63. Neither QML/asset failure nor compositor loss is established.

## Coordinator check

Rebuild libGAL and regenerate the shim overlay (REFRESHED_SCRIPTS now
includes stock-home.sh). Enable NAC_STOCK_GAL_DIAG=1. Compare
NAC_STOCK_HOME_HK, NAC_STOCK_HOME_WRITE and subsequent NAC_SNIFF_SIGNAL
member=sgnInputCmdReceived with fresh frames. Check gal: whd-source,
whd-rgb, centre-rgb and centre-alpha-rgb (hex counts before clipping on
owned WHD sources only). Zero centre RGB there places the blank upstream
of that blit. Nonzero RGB with zero alpha requires checking transparency.
Visible source colour lost downstream warrants tracing clip, blend and
presentation. Missing diagnostics prove nothing. Require actual carousel,
icons and legible clock/temperature before promotion.

Offline unittest discovery passed soft2d 8, native shim 50, carousel 7.
