W2 boot-5 (final) evidence — 2026-11-24 22:08–22:11
====================================================

Source run dir: /tmp/nac-visible-mj4yakk2 (guest console + statusbar captures).
Files here:
  console.log                 full serial console
  01-carousel.png             real WHD carousel, first capture
  02-final-statusbar.png      final composite (real carousel + both sidebars)
  03-left-statusbar.png       left 320x720 status bar crop
  04-right-statusbar.png      right 320x720 status bar crop

Key markers (grep console.log):
  NAC_RT_COMBINED_HMI_READY=1 first_swap_wait=32s
  NAC_RT_COMBINED_CAROUSEL_READY
  NAC_MOCK_PIDS t=120s master=645 hmi=1588
  NAC_MOCK_PIDS t=140s master=645 hmi=1588
  NAC_MOCK_BROKER_GATE master=1 broker=1 hmi=0 attempt=3 traffic=0
  NAC_MOCK_BROKER_ROUND n=1 master_pid=645
  NAC_MOCK_BROKER_DONE n=1 master_pid=645
  NAC_MOCK_PIDS t=160s master=645 hmi=1588
  NAC_MOCK_PIDS t=180s master=645 hmi=1588
  NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1   (repeated, clock advances)
  W2_MASTER_TREE -> only Public + shutdownclient nodes (no /com)
  W2_GROUP2 -> UnknownObject '/com/ovip/afw/HmiAfwk/SettingsInterface'

Interpretation:
- The mock owns com.contiautomotive.sensor/.sensorserver; CarInfo and the
  master connect over the peer sensor bus and register the expected ids
  (CarInfo: 404,480,734,735,736,737,738,739,740; master: 571..577,405,
  734..740,474,555,668).
- CarInfo DateTimeStatus is valid (1), so the clock data path works.
- HMI and master survive the single gated ClientBroker round (PIDs unchanged).
- The sidebars still render only the genuine WHD background art; no clock or
  temperature text, because the master does not publish
  /com/ovip/afw/HmiAfwk/SettingsInterface (or InternalAppInterface).
- Boot 5's one broker round used the older sltStartSession arguments. The
  corrected RE-HMIAFKW §6 sequence (HmiSessionState name/base, then
  sltInitializationDone, then setHMIInternalAppId) is in the current
  libNacMockVehicle.so/rt.cpio.gz and was not re-booted here.
- No vehicle_tested / installable claim.

Run history:
  run1/  earlier boot before peer servicing fix (status 0, no register)
  run2/  peer fix + monotonic clock; status 1, HMI alive, no broker
  run5/  final gated one-round broker; status 1, HMI/master alive,
         master provider objects still missing (this directory)
