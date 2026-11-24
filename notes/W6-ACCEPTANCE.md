# W6 — acceptance matrix for the entire-OS goal

Owner: integration lead. This is the machine-checkable contract for
`notes/END-TO-END-GOAL-2026-11-24.md`.

## 1. Lanes

| Lane | Command | Meaning |
|---|---|---|
| A — diagnostic | `./run-full.sh --levels a` | initramfs, real HMI + apps + `services.d` mocks |
| B — stock systemd | `python3 tools/stock_full_boot.py --with-display ...` | stock init, real units, mock units |

Both are snapshot-only QEMU. One guest at a time (`tools/qemu_gate.sh`).

## 2. Required evidence per screen

| Screen | Required runtime markers | Required visual |
|---|---|---|
| Carousel | `NAC_RT_COMBINED_CAROUSEL_READY`; left/right strip pixels > 1000 | 1920x720 PNG |
| Status line | `NAC_MOCK_STATUSLINE_*`; clock/temp data path | clock + outside temperature visibly rendered |
| Media | `NAC_TILE_APP_SHOW via=domain`, `NAC_RT_STREAM_CONNECTED=…5556` | real MEDIA QML, > 8000 app px |
| Phone | same on 5559 | real phone QML, “Bluetooth search” / no-phone |
| Settings | same on 5558 | real settings primary panel |
| Drive | same on 5561 | real drive/vehicle panel |
| Navigation | `NAC_SHMSHOW_SHOW` / `NAC_MOCK_SHOW_OK`, stream 5557 | real navigation screen |
| Applications | same on 5560 | real internet/apps screen |
| Radio | `NAC_MOCK_RADIO_*`, radio stream 5562 | real radio QML with mock station |
| Audio | `NAC_MOCK_AUDIO_*`, audio stream 5563 | real audio QML with mock source |
| Climate | vehicle mock values consumed | real climate QML with 21 C / outside temp |

A screen cannot pass on a launch marker alone: it needs the app's own stream
connection, a non-black app frame above its threshold, and a visual review of
the saved PNG. HOME must return focus to `hmi`.

## 3. Mock contract

* Vehicle: `com.contiautomotive.sensor` / `.sensorserver` + peer bus; values
  18.5 C, 62% fuel, 380 km range, 42,123 km, 90 C coolant, doors closed,
  climate 21 C auto, advancing clock.
* Radio: real brsCore names with mock FM stations/RDS/presets.
* Audio: PulseAudio null sink + real AudioManager.
* Nav: mock GPS/map; real NavKit/GenKit if the data is sufficient.
* Network: mock connman state, real InternetApplication.
* Every mock prints `NAC_MOCK_<AREA>_*`, never paints, never patches QML.

## 4. Pass rule

`tools/full_os_witness.py` exits 0 only if every requested target has:

1. the tile/app marker set;
2. a stream connection on the expected port;
3. an app frame above the threshold;
4. a saved PNG and console log;
5. no `Aborted`/`Segmentation fault`/`app died` marker.

Level B additionally requires `NAC_FULLOS_MULTIUSER`, 0 failed units,
`NAC_FULLOS_NAME` for master/NSM/CarInfo/DisplayManager/HMI internal service,
and a real streamed HMI frame from the stock lane.

## 5. Current known deltas (updated as workstreams report)

| Target | Diagnostic lane | Stock lane |
|---|---|---|
| Media | PASS | not yet streamed |
| Phone | PASS | not yet |
| Settings | SIGSEGV after EGL surface (`rc=139`); W1 diagnosing | not yet |
| Drive | no bus/swap; W1 diagnosing | not yet |
| Apps/Nav | W4 shm helper built; not yet shown | not yet |
| Status line | W2 mock names/clock up; visual TBD | not yet |
| Radio/Audio | W3 stack built; not yet rendered | units masked/missing |
| Entire OS | n/a | W5 multi-user PASS (headless), display+stream next |

This table is intentionally blunt; update it only from fresh evidence.
