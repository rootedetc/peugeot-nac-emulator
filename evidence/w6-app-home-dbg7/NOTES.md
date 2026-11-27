# w6-app-home-dbg7 — B2 repro with live (unbuffered) D-Bus watch capture at open stage

**Date:** 2026-11-27 · same lane as dbg5 + unbuffered watcher (`nac_dbus_watch.c`
setvbuf/fflush). Result: `open=true home=false` again (pixels=4316, connected).
The SIX_WATCH dump at app-open now shows real traffic, incl.
`sgnShowMainScreen s'ovip-sys-conn-internet-app.service' u1` (the master showing
the LUC app) — but NO screenmanagerserver lines and nothing yet around the HOME
click (dumped before it). dbg8 adds a second watch dump after the HOME clicks.
vehicle_tested=false, installable=false.
