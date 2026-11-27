# w6-app-home-dbg6 — stall again on this contended host (no-claim); watcher now unbuffered

**Date:** 2026-11-27 ~11:35 UTC · same lane as dbg5 plus the unbuffered-watcher
rebuild (`nac_dbus_watch.c` setvbuf/fflush). Result: `open=false` (app timeout,
no stream connect within SIX_APP_WAIT=420), home=false, pass=False.
**Labelled no-claim** (stall trap on this intermittently-contended sandbox;
dbg5 on the same host/config got open=true home=false). The screenmanagerserver
capture still needs one clean run; the watcher log is now live-readable mid-run.
vehicle_tested=false, installable=false.
