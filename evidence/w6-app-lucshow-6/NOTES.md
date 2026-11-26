# w6-app-lucshow-6 — **Apps tile OPENS** (first real Internet-app frame)

Same lane as w6-app-lucshow-5 with two fixes:
1. `NAC_W1_ONCE=1`: only the foreground internal-app broker sequence runs
   (`NAC_W1_ONCE_SKIP_BACKGROUND`), so the `HMIInternalApplication` broker
   descriptor keeps the type set by `setHMIInternalAppId` and the tile
   router's stock `sltMainScreenActive` call is accepted.
2. The generated RCT fixture now also declares `ERG_OVIP_HMI_LAST_APP_ID_VALID`
   and `ERG_PKV_NSM_CURRENT_APPMODE`.

## Result

```
UIMP UPer log info [ CPersistence::CKey::save(QString: HmiSessionState ): TRUE]
UIMP UPer log info [ CPersistence::CKey::save(bool: TRUE ): TRUE]
NAC_TILE_APP_LAUNCH tile=apps pid=2695 port=5560 bin=/usr/bin/ovip/Conn/InternetApplication
NAC_TILE_LUC_SET_APP tile=apps unit=ovip-sys-conn-internet-app.service
SIX apps open pixels=4316 {'nonblack': 340207, 'w': 1920, 'h': 720, ...} focus=apps
SIX SUMMARY {"apps": {"open": true, "pixels": 4316, "connected": true,
                      "connected_frame": true, "errors": [], ...}}
```

- Persistence is fully working for the master (both writes TRUE) thanks to the
  recovered RCT schema + the corrected `/Data/mnt-wt/<app>/shared_public/`
  path.
- The stock LUC-context call (`ClientBroker::sltMainScreenActive` with the
  app's unit, made by the tile router **before** the app registers) gives
  `HMIMaster::writeLastUserContext(unit)` = TRUE, so
  `mRequestedAppId` contains the Internet app unit; the app's own
  `sltAlive` then matches in `HMIMaster::notifyAlive` and the master's own
  `startLUCApp` -> `ClientBroker::notifyShowMainScreen` path shows the app.
- `01-apps-open.png` is the real InternetApplication UI: its content window
  in the content zone with the OPTIONS bar and the WHD sidebars around it
  (pixels 4316 > 2000 threshold). Stream connected and the frame is captured.
- Tile **open = PASS**. `pass=False` only because the witness's HOME click did
  not return focus to the HMI (mid-sidebar click is swallowed while a LUC app
  owns the content zone). The witness now additionally clicks the real stock
  sidebar HOME icon at the top of the left sidebar and dumps
  `sgnShowMainScreen` from the D-Bus watcher into the evidence.

vehicle_tested=false, installable=false.
