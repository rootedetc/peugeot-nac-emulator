# nav-rct-4 — genkit RCT with file-type POI rows: CreatePath still -32

Change vs nav-rct-3: the genkit RCT preset now also declares GenKit's
**file-type** resources (`Fuel|EMI|Parking/dynamic_poi.sqlite`,
`important-cities.dat`, `navigation/dynamic_poi_{chargingpark,fuel,parking}`,
type=1 rows) — recovered from the shipped GenKit's string cluster around
`CPersistencePaths::CreatePath` ("Created path: " / "Failed to create path,
error: "; also confirmed `CPersistence::KApplicationName = "genkit"` from the
"genkit" string next to "pclLifecycleSet result: ").

## Observed (console-final.log)

```
NAC_RCT_SEED units=... genkit navkit navapp
NAC_TILE_NAV_STACK launch=GenKit
CPersistence::CPersistence(): unable to initialize persistence library
std::string CPersistencePaths::CreatePath(const string&): Failed to create path, error: -32   (x3)
NAC_TILE_NAV_STACK timeout=MapMatchedPosition
... ServiceUnknown - The name org.genivi.navigationcore.MapMatchedPosition ...
NAC_TILE_APP_EXIT tile=nav rc=134
```

## Conclusion (honest)

Declaring the file resources in the RCT is **not sufficient** — CreatePath
still returns -32 three times (one per POI path) and GenKit never reaches
the navigationcore D-Bus registration. The exact -32 source requires the
`CPersistencePaths::CreatePath` decompile in the shipped GenKit (vaddr of
the log strings: 0x68ac48 region; REA/Ghidra next step) to see which PCL
call it wraps and which parameter the -32 comes from (candidate suspects:
pclFileCreatePath policy/permission fields of our synthesized 212-byte
PersistenceConfigurationKey_s blob, or a missing writable base dir).
Fixture v2 is committed (`rct-nav-genkit.itz`, 24 rows); the failure is
reproducible and pinned. nav open=false. vehicle_tested=false,
installable=false.

## Addendum (same session): -32 DECODED in the shipped PCL

`decomp/pcl-all.c` (shipped libpersistence_client_library):
`pclLifecycleSet` returns **-0x20 (-32)** when `_DAT_6ac9a598 == 0`
("pclLifecycleSet => PCL not initialized."), and `pclDeinitLibrary`
returns the same when its init counter is 0. So GenKit's CreatePath -32
means **pclInitLibrary never succeeded for the GenKit process** — the
file-resource RCT rows were never the blocker. Next step for the nav
lane is therefore: find why `pclInitLibrary` fails for GenKit (unit-name
resolution form? missing /Data base dirs? PCL app-registration detail)
— the master's working path (fake-unit cgroup + seeded RCT +
`NAC_RT_STAT_SPY` PCL traces in notes/RE-LUC-CHAIN-2026-11-26.md) is the
template; instrument the same way for GenKit.
