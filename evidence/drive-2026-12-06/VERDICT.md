# Drive tile acceptance — 2026-12-06: NO-CLAIM (real frame, no data, no counted HOME)

**Verdict: NO-CLAIM.** The drive tile produced a real shipped-app frame with
bridge/EGL provenance, but the frame is not the driving-functions screen with
realistic data, and the stock HOME command produced no new counted carousel
show. `vehicle_tested=false`; `installable=false`. No firmware, NAND/eMMC or
shipped-byte edits; all QEMU runs used `snapshot=on` and the owner gate.

## Configuration (baseline)

Owner Mac (24 GiB / 10 cores), QEMU 11.1.4, gate slot 9, branch
`zeron/orch-app-drive`. Light guest under contention:
`NAC_RT_MEM=512M`, `NAC_RT_SMP=1`, `NAC_RT_STREAM_PARK=0`. Startup variant A:
`NAC_RT_AFW_NATIVE=1`, rebuilt `libNacAfwInit.so` sha256
`d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`
(the same shim hash as the variant-A evidence), `NAC_MASTER_OWN_WAIT_SECS=180`.
Ports were slot-9 shifted (`6355` HMI / `6361` drive) after fixing the stale
`qemu_slots.MAX_SLOT=3` cap to the verified ten-slot host class.

Drive data fixture: `rct-factory-drive.itz` + `pcl-drive.txt` (unit
`ovip-sys-veh-drive-app`, the exact string the shipped DriveApplication passes
to `pclInitLibrary` at DriveApplication `.text:0x69798`). It declares the
shipped factory telecoding document (136 resources) plus the shipped registry
rows, seeds the 136 factory values through the real
`pclKeyWriteData()`, and seeds the documented ICE fixture
`ERG_OVIP_DRIVE_HYBRID_LUC_KEY=00`. Marker evidence: `NAC_PCL_SEED_INIT
app=ovip-sys-veh-drive-app rc=0`, 136 `NAC_PCL_SEED_WRITE ... ok`, and
`NAC_PCL_FIXTURE_DONE apps=ovip-sys-veh-drive-app`.

## Runs

| Run | Verdict | Frame | Data | HOME | Evidence |
|---|---|---|---|---|---|
| run3 | **open only** | `01-drive-open.png`, 23,428 px, `swap=True`, `stream_connected=True` — **HYBRID_0110** (Flow/Statistics/Advice/Charge) | no rows; hybrid power-flow screen empty | `home_proof=host-focus-only (rejected)`; counted `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1` (no delta) | `run3/` |
| run4 | no-claim (tooling) | none | — | — | `run4/` |
| run5 | no-claim | none (app registered, no EGL surface within 260 s) | — | — | `run5/` |
| run6 | no-claim | none (no-show path; falsified "primary screen renders without a show") | — | — | `run6/` |
| run7 | no-claim (pre-boot) | guest entry line 1017 B > 1015 B; no guest boot | — | — | `run7/` |
| **run8** | **open only** | `01-drive-open.png`, 19,599 px, `swap=True`, `stream_connected=True` — shipped **DRIVE_3515 trip computer** (Instant / Trip 1 / Trip 2) | tabs render, **no value rows** | `home_proof=host-focus-only (rejected)`; `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1` (no delta) | `run8/` |

Run8's app exited its own normal path (`NAC_TILE_APP_EXIT tile=drive rc=0
secs=301`) after the witness finished its HOME attempt; the frame is therefore
not a crash artefact.

## What was proved

1. **Variant A startup repeated:** `NAC_MASTER_WAIT owned=1 wait=28s attempt=1`
   in run8 (and `owned=1` attempt 1 in runs 3/4/5/6); carousel ready; no failed
   units/claims of failure in these runs.
2. **Shipped drive app frame:** the real stream bridge loaded inside the app,
   `NAC_RT_GLDIAG swap#…` and `NAC_RT_STREAM_CONNECTED` fired, and the viewer
   captured real frames. The `open_verdict` accepted run3 and run8
   (`bridge_loaded`, `gl_swap`, `stream_connected`, 1920×720, matching stream
   and sha256).
3. **Real PCL data path:** 136 shipped factory values were written through the
   real persistence client into the drive unit's RCT. The app continued past
   its PCL init (no `Not RCT available` abort in the run8 app log).
4. **Purpose semantics (RE + runtime):**
   `HMITransitionHandler::sltShowDriveScreen` in
   `libDriveHMILib.so` (sha256
   `03b6472bcb1bad9db5e9ed1c9e8315f31e80defd60f7a535bee4751df21cd248`)
   calls `ElectricalBusinessApp::writeHybridLucKey(true)` for purpose 0 and
   falls into the hybrid branch, then shows HYBRID_0110. Purpose 1 writes the
   key false and shows the DRIVE_3515 trip computer. Neither purpose shows
   DRIVE_0001; the default branch (>3) only logs *In default of
   HMITransitionHandler::sltShowDriveScreen* and returns without a show.

## What was not proved (why no-claim)

- **Realistic drive data is absent.** run8's DRIVE_3515 frame shows the tab
  bar only; the Instant/Trip value rows are empty because the OBC values
  (`DriveApi.onBoardComputer.*`) are not populated. The app's
  `CVehicleInfoLogic` consumes sensor-framework signals, and no OBC value
  signals were published by the mock. The factory telecoding values are
  present but do not themselves populate the OBC numbers.
- **No counted stock HOME return.** The stock command itself landed
  (`NAC_TILE_HOME_CMD sent=1 command=36 client=HMIInternalApplication
  reply=ok`, then the bounded 0x20 re-press), and `NAC_HMI_HOME_COUNT` was
  readable, but it stayed equal to the pre-command baseline (`1`). The HMI was
  still serving the carousel image, but it did not request the carousel again.
  The app is a separate stream surface raised by the domain show, so the
  master/HMI carousel context was never left; host-focus-only is correctly
  rejected by the witness.
- **DRIVE_0001 was not opened.** The only real frames are HYBRID_0110
  (purpose 0) and DRIVE_3515 (purpose 1). The non-hybrid master LUC attempt
  (run5) left the app alive but without an EGL surface inside the 260 s
  window; the no-show attempt (run6) also produced no surface.

## Next discriminating observations (not blind retries)

1. **Purpose map 2/3:** run the same lane with
   `NAC_RT_DRIVE_SHOW_ARG=2` and `=3` (the switch is implemented) and capture
   the panel name from the app/HMI log and the frame. This identifies which
   stock enum value, if any, shows `DRIVE_0001SkinLogic.qml`. If none does,
   trace `registerScreens`/`showPanel` in `libDriveHMILib` to the primary
   screen registration and use the correct master requestShow.
2. **OBC value IDs:** run `NAC_RT_DRIVE_SHOW_ARG=1` with
   `NAC_RT_DLT=1 NAC_MOCK_VEHICLE_TAGIDS=1` and read the app's own
   `Received signal <name> with value: <position>` lines to map speed,
   mileage, autonomy, fuel-level and consumption IDs. Then publish those IDs
   through the existing mock sensor framework (real `newSignalNotification`
   path) and re-capture the DRIVE_3515 values. `NAC_MOCK_VEHICLE_SIGNALS` can
   pin the mapped IDs without another code change.
3. **Counted HOME:** the domain show does not change the master's carousel
   context. Use the stock master LUC path with the drive unit
   (`ovip-sys-veh-drive-app.service`) and capture `NAC_HOME_TRACE=1` from the
   master and HMI in one run; require a strictly larger counted
   `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` after the
   stock 0x20 command. If the master's `startLUCApp` path cannot be made to
   show the drive app, the next question is whether the HMI's own
   `CCarouselHandler` can be driven by the stock input command while a
   domain-shown app surface is focused.

## Safety / limitations

No vehicle test, no installability claim, no firmware/NAND/eMMC/SWL write, no
shipped QML or binary bytes edited. The only guest-side changes are emulator
shims under `emulator-rt/guest/` (documented, opt-in) and data fixtures under
`emulator-rt/guest/assets/` generated from shipped documents. QEMU slot 9 was
released and no QEMU was left running after each run.
