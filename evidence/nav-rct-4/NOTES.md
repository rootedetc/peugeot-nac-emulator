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
