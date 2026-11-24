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
| Settings tile | Real Settings primary panel (“Audio settings”, profiles), 33,786 px, SettingsHMI owner, HOME | `evidence/guard-settings` |
| Drive tile | Real Drive panel (Flow/Statistics/Charge), 22,428 px, DriveService owner, HOME | `evidence/guard-drive` |
| Stock sidebars/status art | Real LW/RW Pixel_hd sidebars + carousel, 466,755 px, 0 failed units | `evidence/m5-20261124-233616`, `evidence/m5-20261125-004600` |
| Status-line group registry | `NAC_STATUSLINE_SHM` group 0/1 records written with the stock Time/Temperature QRC paths | `evidence/m5-20261125-004600` |
| Radio | Real RadioApp frame (Band/Options/Frequency/Presets/SOURCES), 20,978 px; mock tuner answers the real RadioMessageService protocol | `evidence/m3-radio-audio` |
| FOM popup | Native `FORGE_0007SkinLogic.qml` popup visibly injected over the carousel | `evidence/r28` |
| Mock vehicle/CarInfo | Real sensor names/peer bus; CarInfo clock + outside temperature data; master registers all sensor ids | `evidence/m2-vehicle` |
| Master show helper | Reads `shm.screens.uifwk.ovip` and calls `ScreenManagerServer.requestShow(int32)` | `notes/W4-NAV-INTERNET.md` |

## What is still blocked

| Area | Blocker |
|---|---|
| Settings/Drive SIGSEGV | **FIXED**: `libNacStrlenGuard.so` interposes `strlen`, which the stock OVIP logger called with address `0x1` (`pc=libc+0x79e00`, `lr=libOvipLogger+0x2dd4`). Both apps now render. |
| Status line text | CarInfo clock data is live, sidebars/art render, and group 0/1 SHM records are written, but the time/temperature QML still does not paint; HmiAfwk remote objects remain absent (`internal=0 settings=0 com=0`). W5's latest PASS is `evidence/m5-20261125-004946`. |
| Master HmiAfwk | QSF DB says these are remote `org.ovip.uifwk` objects. The corrected appId is `V:s:HMIInternalApplication` (variant containing `(s)`), but even that sequence does not create `/com/ovip/afw/HmiAfwk/*`. The profile mock can make the master own `org.ovip.uifwk`, yet the adaptors are still missing. |

| Navigation / Internet | App bus can start, but no app frame yet; `requestShow` helper not proven in a stable-carousel boot. Nav also needs map data (stock `PSA.NKS` absent). |
| Radio/Audio data | Radio screen renders; station/frequency/RDS parsing is incomplete. AudioApp frame not captured; AudioSystemAdapter/SoundGenerator names not owned. |
| Stock display stack | `DisplayConfigurationService`/`DisplayManager` do not own their bus names; `SurfaceManager` SIGSEGVs; HMI Type=notify READY not observed (process/frame live). Sidebars/status bar absent in stock-systemd frame. |
| CarPlay | Still requires an iPhone + car/bench for wired/wireless proof; service state only. |

## Immediate next steps (ordered)

1. **HmiAfwk/status line:** use `V:s:HMIInternalApplication` on the real stock master, verify `/com/ovip/afw/HmiAfwk/*`, and get a PNG with clock/temperature text. This is the current W5 task.
2. **Nav/Internet:** rerun the W4 `requestShow` test on the stable carousel; stage a mock `PSA.NKS`/GPS for nav. Current W4 task.
3. **Stock display:** sidebars/art now render; only clock/temp text and HMI Type=notify readiness remain.
4. **Radio data:** finish the tunerTuneInformation/deserializeListMessages field layout and the `0xd1 0x04` poll payload.
5. **Acceptance:** run all six tiles on the stable defaults (Media/Phone/Settings/Drive PASS, Apps/Nav pending), then the stock lane. Only mark a tile PASS with a saved PNG + markers.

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
