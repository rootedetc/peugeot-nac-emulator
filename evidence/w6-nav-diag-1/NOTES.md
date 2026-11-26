# w6-nav-diag-1 — why the Nav tile aborts (live guest diagnosis, 2026-11-26)

Diagnosis taken in the interactive foreground lane (`./run-real.sh --scale 2`
with the Apps-show kernel/data fixtures), by running the nav tile and then
inspecting the live guest over the console:

```
NAC_TILE_APP_LAUNCH tile=nav pid=7977 port=5557 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_TILE_LUC_SET_APP tile=nav unit=navapp.service
...
terminate called after throwing an instance of 'std::runtime_error'
  what():  4 - org.freedesktop.DBus.Error.ServiceUnknown - The name
            org.genivi.navigationcore.MapMatchedPosition was not provided by
            any .service files
NAC_TILE_APP_EXIT tile=nav rc=134      # SIGABRT
```

Guest state at that moment:

- `/test /media/nav/map` contains `PSA.NKS` (map container present);
  `/media/nav/navengine` does **not** exist (the tile router copies the navkit
  config there, `start_nav_stack`).
- `GenKit` **is** running (`/usr/bin/GenKit -c deauville-genkit-config.xml`), but
  its log shows persistence is uninitialised:
  `CPersistence::CPersistence(): unable to initialize persistence library`,
  then many `error -32` key accesses — i.e. GenKit needs the same missing RCT
  data that the master used to need (see `notes/RE-LUC-CHAIN-2026-11-26.md`).
- `NavKitApp` crashes in a libNavKit.NDS.so backtrace loop (`navkit.log`), i.e.
  the NDS engine never reaches a usable state.
- The D-Bus names that `NavigationApp` expects from the nav stack are
  `org.genivi.navigationcore.{Session,MapMatchedPosition}`; neither provider is
  up when NavigationApp initialises.

Conclusion: the Nav tile is **not** an HMI show-path problem any more (the LUC
context call ran); it is the nav stack: GenKit persistence data missing +
NavKitApp NDS crash. Next steps recorded in `notes/STATUS-2026-11-27.md`:
seed the RCT fixture for the GenKit/NavKit units, then either get NavKitApp
healthy or provide the `navigationcore.*` providers at the D-Bus interface
level (mock services only, never fake UI).

vehicle_tested=false, installable=false.
