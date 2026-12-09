# Evidence - climate L8 variant (a) rerun post-B21

**Lane:** `zeron/w5-climate-a3` · worktree `/private/tmp/nac-w5/cl-a3` ·
worktree base `origin/main` `d83cccf7` · **slot 10** · run dir
`/tmp/nac-climate-climate-a-10` · witness out `/tmp/w5/climate-a-10`.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. One QEMU boot through `tools/qemu_gate.sh`;
no firmware/QML/binary byte touched.

## Command

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=10 NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G \
NAC_RT_AFW_NATIVE=1 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1 NAC_PROFILE_DET=1 \
sh tools/qemu_gate.sh python3 -u tools/climate_witness.py --out /tmp/w5/climate-a-10 --secs 900 \
  --luc-unit ovip-sys-veh-climate --probe-mode none
```

## Image (built once in this worktree, `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`)

See `image.sha256`: `rt.cpio.gz`
`577ff8331ff6e3cc475cc4efa2568464fbe9057abb600d78345e770a0c2b3f0e`,
`rt-stock.cpio.gz`
`ba5526febfbb64a31b8730382a426a170e0f30cc4f86d31915ad2647defa8cce`.

## What this evidence says

- **Port reached (B21 verified at runtime):** guest entry line carries
  `NAC_TILE_PORT_BASE=6455 NAC_TILE_CLIMATE_PORT=6462`, the launcher line is
  `NAC_TILE_APP_LAUNCH tile=climate pid=3179 port=6462`, and the climate
  report's stream section is `NAC_RT_STREAM_CONNECTED=10.0.2.2:6462` (the
  witness listened on `127.0.0.1:6455,6462`). No 5562 anywhere in this run.
- **First climate stream frame:** `CLIMATE FRAME nb=15737
  same_as_hmi=False stock_show=True`; `CLIMATE FRAME_RULE … accepted=1`
  (rule: not byte-identical to the HMI frame, same size, ≥4000 non-black).
  The frame is sparse and confined to x ≤ 1279 - see
  `climate-frame-profile.txt`; it is neither the HMI mirror nor a full AC
  control surface.
- **Ownership:** `NAC_TILE_CLIMATE_OWNER name=com.ovip.hmi.ClimateService
  owned=1` (alias `…ClimateHMIService owned=0`), `NAC_TILE_CLIMATE_OWNER_PID …
  uint32 3187`, and the driver's `CLIMATE SERVICE … owned_expected=True`
  agrees (the B21 `_service_verdict` fix works). The owner PID is 8 above the
  launcher-reported app PID (3179) - unexplained here; see the lane note's
  no-claim section.
- **Sensor plane:** `NAC_MOCK_VEHICLE_REGISTER peer=1 on=1 n=24 total=24
  ids=407,482,634,641,...,741`; 9 `setSignals` calls; real climate DLT values
  (`SIG_ID_ETAT_ASR_PLUS value: 24`, temperature ids 655=18, 654=17, 646=9,
  656=19, `SIG_ID_TYPE_DIR value: 1`, `SIG_ID_TYPAGE value 5`).
- **R2 readout: unread** (QML property dump did not reach the console) - the
  temperature surface (min/max/step) is unmeasured.
- **No crash:** 0 crash lines, no `NAC_TILE_APP_EXIT`, no rc=127/139; the app
  was `State: S (sleeping)` at the witness stop and `NAC_TILE_START_RC rc=0`.

## Files

| file | what |
|---|---|
| `driver-tail.log` | the retained tail of the witness stdout (the launching session kept only the tail; provenance header says so; its R1/R2/R3 lines were diffed equal to the readout artifacts) |
| `console-excerpt-launch-ownership.log` | guest console: launch, START_RC, owner lines |
| `console-excerpt-show-ports.log` | guest console: port env, show call, stream connection |
| `console-excerpt-det-arm.log` | det stub arm-live lines |
| `climate-frame-02-climate-final.png` | the frame (all three snapshots are byte-identical) |
| `climate-frame-profile.txt` | objective row/column/colour profile of the frame |
| `climate-service-02-climate-final.txt`, `climate-readout-02-climate-final.txt`, `climate-report-02-climate-final.txt`, `sensor-register-02-climate-final.txt`, `received-signal-02-climate-final.txt`, `dbus-calls-02-climate-final.txt`, `climate-clhm-02-climate-final.txt` | witness artifacts snapshotted at `02-climate-final` |
| `markers-excerpt-02-climate-final.txt` | bounded guest-marker excerpt |
| `qemu-stderr.log` | QEMU stderr (clean SIGTERM from the gate after the witness returned 0) |
| `image.sha256` | image pins |
