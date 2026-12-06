# Climate (AC) lane — handover to fleet-climate, 2026-11-29

> **Corrected 2026-12-06 (see `notes/re/climate-service-ownership-2026-12-06.md`).**
> The owned bus name is `com.ovip.hmi.ClimateService`; the 30-byte
> `com.ovip.hmi.ClimateHMIService` is the interface name and D-Bus activation
> alias, never an owned name. The runs below that waited on or looked for the
> alias could not observe ownership even if the app had registered correctly.
> The launcher/witness/home bar now use the owned name and report both; no run
> in this note is evidence that the app never registered. Everything else here
> is preserved as the 2026-11-29 record.

Branch `zeron/falcon-data`, tip `875b3f5` (pushed). Everything below is done and
in the repo; nothing is running and nothing is half-written.

## Where the AC screen stands

**Not rendered. No run has owned `com.ovip.hmi.ClimateHMIService` yet.** Do not
describe any earlier frame as the AC screen: the run1/run2 "6181-px" captures
and run5's "15737-px" capture are the app bridge mirroring the master's
carousel, not the climate app's own surface.

| run | outcome | lesson |
|---|---|---|
| run1 | `NAC_TILE_APP_TIMEOUT` | the app starts and registers, but no domain |
| run2 | `APP_DIED` (60 s fast-fail) after 10/10 `sltMainScreenActive reply=ok` | boot-time LUC unit is what the master gates on |
| run3 | `APP_TIMEOUT`, alive 2x150 s | the fake-unit cgroup (PCL unit resolution) changes lifetime |
| run5 | 24 ids registered, ~3526 `setSignals` dropped by the mock, no domain, probes starved | the sensor write path must be a real data plane |
| run5 (1st try) / run6 (1st try) | guest entry never landed | the serial shell caps the entry line at ~1024 B |
| run6 | clean entry (996 B), 24-id registration, **zero stream frames**, probes starved again | the shell stops reading `extra.cmd` after the tile start |

## What is proven

* The master only runs `CClimateAppLogicMain::onStartApplication()` for its Last
  User Context app id; seeding `NAC_RT_SEED_HMI_LUC_UNIT=ovip-sys-veh-climate`
  makes `sltMainScreenActive` answer `ok` 10/10 and the master re-arm.
* The app registers 24 sensor ids in one call:
  `407,482,634,641-656,659,718,719,720,741`.
* PCL writes work through the real client (`pclKeyWriteData` returns the byte
  count, so success is `rc > 0`; values read back).
* The climate RCT has 50 rows, all `storage=0` (pinned by a test); ten
  single-byte keys carry `01` as a **documented emulator fixture choice**, not
  the car's coding. The shipped registry CSV
  (`usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`) is the source
  for the keys, sizes and the shipped default (`00`).
* The serial entry cap: `qemu_rt3.guest_entry_command()` now refuses a line
  over 1015 bytes before QEMU starts.

## What run7 has that earlier runs lacked

1. `climate_report` in `nac-tile-apps.sh`: the **guest** prints the diagnostics
   itself (process watch, exit report, app-log tail, `STREAM_CONNECTED`,
   `Received signal`, `presence`, bus names) on both the failure and success
   paths — no `extra.cmd` dependency, which is what starved runs 5 and 6.
2. `NAC_MOCK_VEHICLE_TAGIDS=1`: every id a client registers gets the value of
   its position in that call, so the app's own "Received signal <NAME> with
   value: N" lines measure the id→signal map instead of a guessed enum.
3. `setSignals` is a real write in the mock (stores id/value/bytes, feeds
   `getSignals`), logged rate-limited (first 5, then every 50th).
4. `NAC_MOCK_VEHICLE_VERBOSE=0` in the witness: the verbose CALL flood was what
   starved the guest shell.

## Run7 (dawn, only when the gate is held)

```sh
cd <worktree> && NAC_RT_DLT=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_SEED_RCT_FACTORY=1 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
  --out evidence/climate-2026-11-28/run7 --secs 900 \
  --luc-unit ovip-sys-veh-climate
```

Read, in order: `NAC_TILE_CLIMATE_REPORT begin/end` blocks in the console (they
carry everything the console command channel used to lose), then the frame
verdict: a pass is a frame that differs from the HMI frame **and** from the
carousel mirror, with the `left/centre/right/bottom/top` band counts printed
next to the reference photos `evidence/reference-real-ui-2026-11-28/04-climate.jpeg`
/`05-climate2.jpeg`.

## The three questions run7 must answer

1. Does the app own `com.ovip.hmi.ClimateHMIService` now that the fixture
   values are in its own RCT? If not, the report says whether the process is
   alive, what it logged, and whether the domain ever appears on the bus.
2. Does the app stream at all (`STREAM_CONNECTED`)? run6 had none; run5's
   mirror proves the bridge can connect.
3. Do the `Received signal` lines name the `ST_CLIM_*`/`INFO_CLIM_*` flags, and
   does `featurePresence` follow? Any row not confirmed by the app's own log
   stays unproven — `tools/climate_signal_map.py` prints the map and the
   measurement line, `notes/data-providers-2026-11-28.md` §C.5–C.8 the state.

## Rules that still apply

`vehicle_tested=false`, `installable=false`; no QML or firmware edits; no
invented telecoding values (the ten `01`s are labelled fixture choice); one
QEMU at a time through `tools/qemu_gate.sh`; leave none running.
