# END-TO-END STATUS — 2026-11-24 (post-orchestration)

Scope: the real nac Wave 4 firmware under QEMU. This is the honest matrix after
the W1–W6 workstreams and the stock-systemd lane work. `vehicle_tested=false`,
`installable=false`, `installability_verified=false`.

## What now works

| Area | State | Evidence |
|---|---|---|
| Real combined HMI lane | Carousel + sidebars + real Media/Phone apps | `evidence/baseline-media`, `evidence/final-phone` |
| Stock-systemd entire-OS lane | Real `/sbin/init`, systemd multi-user, **0 failed units** in the no-display PASS; real HMI frame in `--with-display` | `evidence/m5-20261124-214519`, `evidence/m5-20261124-225331` |
| Stock HMI frame | Genuine 1920×720 carousel rendered by shipped HMIInternalApplication; NACF stream on 5555 | `evidence/m5-20261124-225331/frame-1920x720-nonblack-seq0.png` |
| Media tile | Real Media UI, 10,712 px, sidebar HOME | `evidence/r25`, `evidence/verify-media-hooks` |
| Phone tile | Real Bluetooth-search/no-phone UI, 11,904 px, HOME | `evidence/r32`, `evidence/final-phone` |
| Radio | Real RadioApp frame (Band/Options/Frequency/Presets/SOURCES), 20,978 px; mock tuner answers the real RadioMessageService protocol | `evidence/m3-radio-audio` |
| FOM popup | Native `FORGE_0007SkinLogic.qml` popup visibly injected over the carousel | `evidence/r28` |
| Mock vehicle/CarInfo | Real sensor names/peer bus; CarInfo clock + outside temperature data; master registers all sensor ids | `evidence/m2-vehicle` |
| Master show helper | Reads `shm.screens.uifwk.ovip` and calls `ScreenManagerServer.requestShow(int32)` | `notes/W4-NAV-INTERNET.md` |

## What is still blocked

| Area | Blocker |
|---|---|
| Settings | `SettingsApp` SIGSEGVs (`rc=139`) after EGL surface/pbuffer, inside HMIApplicationMain construction; no PC/LR captured because stock `libGAL.so` replaces the handler. |
| Drive | Same SIGSEGV, earlier (before pbuffer/D-Bus); never owns `com.ovip.hmi.DriveService`. |
| Master HmiAfwk | The exact ClientBroker sequence (`allocateBroker`, `sltStartSession(HmiSessionState)`, `sltInitializationDone`, `setHMIInternalAppId`, LUC/groups) did not publish `/com/ovip/afw/HmiAfwk/*`; closer static analysis suggests the provider is a client-side QSF plugin/shared-memory path, not remote objects. |
| Status line | CarInfo clock data is live, but time/temperature text never becomes visible; no verified clock/temp PNG. |
| Navigation / Internet | App bus can start, but no app frame yet; `requestShow` helper not proven in a stable-carousel boot. Nav also needs map data (stock `PSA.NKS` absent). |
| Radio/Audio data | Radio screen renders; station/frequency/RDS parsing is incomplete. AudioApp frame not captured; AudioSystemAdapter/SoundGenerator names not owned. |
| Stock display stack | `DisplayConfigurationService`/`DisplayManager` do not own their bus names; `SurfaceManager` SIGSEGVs; HMI Type=notify READY not observed (process/frame live). Sidebars/status bar absent in stock-systemd frame. |
| CarPlay | Still requires an iPhone + car/bench for wired/wireless proof; service state only. |

## Immediate next steps (ordered)

1. **Settings/Drive crash:** run the apps under a small guest `ptrace` supervisor or enable core dumps, get PC/LR and the mapped library; inspect the first fault after `HMIApplicationMain` construction. The stock `libGAL.so` handler masking is why `libNacCrash` did not fire.
2. **Client HmiAfwk:** trace QSF `loadInterface("HmiAfwkService", ...)` in the HMI/app process: does `libHmiAfwkService.so` load, does `HmiAfwkService::createInstance` return `InternalAppImpl`/`SettingsImpl`, and does `GenericServiceClient` use `/Public/Broker` + shared memory? Do not chase remote `/com/ovip/afw/HmiAfwk/*` until that trace says it is expected.
3. **Carousel regression A/B:** with `15-app-services.sh` default-off, baseline/Media pass. Remaining suspects if it recurs: `NAC_RT_APP_SERVICES`, `NAC_RT_NSM_DRIVE`, `NAC_MOCK_BROKER`, `NAC_RT_PROFILE_MOCK`. Run one per boot.
4. **Stock display:** fix `SurfaceManager` SIGSEGV (`pc=360f3be4 lr=37674f30`) and the DisplayManager/DisplayConfiguration 250 ms sleep loop; then the stock carousel should get sidebars/status bar.
5. **Nav/Internet:** rerun the W4 `requestShow` test on a stable-carousel boot; stage a minimal mock `PSA.NKS`/GPS for nav.
6. **Radio data:** finish the tunerTuneInformation/deserializeListMessages field layout and the `0xd1 0x04` poll payload.
7. **Acceptance:** `./run-full.sh` and `tools/stock_full_boot.py --with-display`; only mark a tile PASS with a saved PNG + markers.

## Repro

```sh
# diagnostic lane, one target at a time
SIX_TILES=media python3 tools/six_tile_witness.py
SIX_TILES=phone python3 tools/six_tile_witness.py

# native UI proof
python3 tools/fom_popup_witness.py

# stock-systemd entire-OS lane
python3 tools/stock_full_boot.py --timeout 1200
python3 tools/stock_full_boot.py --with-display --timeout 1800

# all six tiles / acceptance
./run-full.sh --tiles media,phone
```

QEMU is always snapshot/read-only; no NAND/SWL writes. `vehicle_tested=false`,
`installable=false`.
