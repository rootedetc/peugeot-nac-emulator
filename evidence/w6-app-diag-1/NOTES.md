# w6-app-diag-1 — Apps-show live diagnostics (first attempt)

Boot: apps tile with seed + LUC sessions + fake systemd units + seeded HMI LUC
file + `NAC_W1_BROKER_HOOK=1` + `NAC_RT_APP_DIAG=1`. App still FAIL (0 px).

Findings:
- The W1 internal-app broker sequence ran (`allocateBroker`,
  `sltStartSession`, `sltInitializationDone`, `setHMIInternalAppId`,
  `sltLUCEnable`, `sltAddStatusLineGroup`, `sltAlive`, `sltMainScreenActive`)
  but the HmiAfwk objects still do not appear
  (`NAC_W1_HMIAFWK_NODE com=0 internalapp=0 settings=0`), and the app still
  never shows.
- The app owns only `com.wifiapp.service.dbus` (interface
  `com.wifiapp.service.dbus.getAvailability`), its private `:1.x`
  connections, and `com.ovip.hmi.internet.InternetDataService` at the top
  level; a shallow introspection only showed the standard
  Introspectable/Peer interfaces (children were not walked).
- Reading the master's two static fallback QStrings failed because this
  busybox `od` has no `-A` option (fixed in the next build: little-endian
  word assembly + recursive object-tree walk).

vehicle_tested=false, installable=false.
