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

## 6. 2026-12-07 — reproducible acceptance entry point (D9, offline this wave)

New `tools/acceptance_run.sh` wraps a witness in the QEMU gate with one
pinned slot and one evidence dir, then prints a per-tile PASS/NO-CLAIM table
from the witness's own `summary.json` (fail-closed: anything without
`open=true` AND `home=true` prints NO-CLAIM):

```sh
# dry-run (offline, starts nothing):
sh tools/acceptance_run.sh --dry-run --slot 9 --tag smoke [--witness six_tile|full_os] [--tiles media,apps] [--deadline 2400] [--mem 512M] [-- KEY=VAL ...]

# one gated run (slot 9 stays clear of the runtime lanes on 1..8):
sh tools/acceptance_run.sh --witness six_tile --slot 9 --tag run1
# writes evidence/acceptance-<date>-<tag>/{command.txt,runner.log,summary-table.txt,qemu-after.txt,gate-state-after.txt}
```

Env matrix (the single definition of the lane, recorded verbatim into
`command.txt` on every run):

| var | value | why |
|---|---|---|
| `NAC_QEMU_SLOTS` | 10 | owner Mac capacity (2026-12-06 verified) |
| `NAC_QEMU_SLOT_PREF` | `--slot`, default 9 | gate pin; ports shift 100*(slot-1) via `tools/qemu_slots.py` (`MAX_SLOT=10` since main `53adc13`) |
| `NAC_RT_STREAM_PARK` | 0 | every lane except fleet-instant |
| `NAC_RT_SMP` | 1 | multi-slot TCG lanes must not starve the host |
| `NAC_RT_MEM` | 512M default, `--mem` to override | light guest under contention |
| `SIX_EVIDENCE` | `evidence/acceptance-<date>-<tag>` | witness output dir |
| `SIX_TILES` / `SIX_DEADLINE` | `--tiles` / `--deadline` | six_tile knobs |

Offline checks green on `zeron/fleet-acceptance`: `sh -n` + `--dry-run`
(prints env+cmd, starts nothing), `python3 tools/full_os_witness.py --help`,
`--self-test` (12 checks, 0 QEMU), `python3 tests/test_qemu_slots.py` 21/21.
The gated runtime validation of this entry point is NEXT wave (needs a slot);
`vehicle_tested=false`, `installable=false`.
