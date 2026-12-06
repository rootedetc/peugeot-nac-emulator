# Status window B — shared-carousel status QML without grabWindow (2026-12-06)

**Lane:** `zeron/orch-status-window-b` (parallel to the existing status lane;
this worktree only). **Run:** one gated stock-lane run, slot 3.
**Verdict:** both real status labels (clock + outside temperature) are rendered
inside the shared WHD carousel window; no `grabWindow()`, 0 failed units,
0 crashes. Fail-closed readout: `ACCEPT` (both labels).

Evidence: `evidence/statusline-2026-12-06/window-b-run1/` (`VERDICT.md`,
`statusline-readout.{txt,json}`, `console.log`, PNG frames, markers).

## What changed on this branch

The shared-window composition implementation was cherry-picked from
`zeron/orch-status-shared-window` (`56a0743a..ba14db7f`), then extended:

- `emulator-rt/guest/assets/rct-master-datetimedisp.itz` now declares the
  second one-byte master key `ERG_OVIP_AD4_BTEL_T_EXT_000` (temperature display
  enable) next to `ERG_DSN_BTEL_DATE_TIME_DISP_000`.
- `emulator-rt/guest/datetimedisp-seed.sh` (+ unit, `hmi-start.sh`) writes both
  keys through the shipped PCL client and accepts the seeder's multi-key
  `ok=<count>` summary.
- `tools/stock_full_boot.py` forwards `NAC_MOCK_VEHICLE_SIGNALS` into the mock
  unit, and the capture loop waits for visible ink in **both** status bands
  before it stops (per-band `_band_ink` stop hint).
- `tools/statusline_acceptance.py` records the real QML gate instead of the
  pre-frame byte guess:
  - clock `valid` = DateTimeService gate; the probe's `avail` byte is a second
    service value and is reported but not required (the stock clock renders
    with it 0);
  - temperature `avail` = `ExtTempAvailability==AVAILABLE`; the value is proved
    by the captured text, not only by the `sltExtTemperatureChanged` probe;
  - stock-ink threshold calibrated to the real `(121,137,163)` status-line
    colour (`120/90`, background <40), replacing the uncalibrated white-text
    `150/100`;
  - multi-key PCL seed rows are selected by key, and the pre-fix wrapper
    `DONE ok=0` is overridden only when every per-key readback is green.

## Frame and data

- Selected shared-window frame: `frame-1920x720-seq5-seq5.png`, sha256
  `188f01691e5aa309990d009fa68cd1999bdcf167603a9e5dbc09b777d0893713`.
- Clock band `1600..1920 x 0..90`: 855 text-like pixels, bbox
  `[1746,26,1879,61]`, reads `12:13`.
- Temperature band `0..320 x 0..90`: 687 text-like pixels, bbox
  `[56,26,150,61]`, reads `53°C` (master `setExtTemperature (525)` = 52.5 °C,
  rounded by the shipped group).
- Both labels use the shipped status-line ink `(121,137,163)`; the band
  background is <40 luma.

## Honest boundaries

- The mock's published `18.5 °C` (sensor 405) is **not** the rendered value;
  the frame shows the master's own 52.5 °C state. The shared-window rendering
  discriminator is green; the mock sensor-to-group value path is not claimed.
- The clock frame text is `12:13` while the mock `SetTime` anchor is `12:14`;
  the frame is real QML text, not OCR-matched to the anchor.
- `vehicle_tested=false`, `installable=false`; no firmware/NAND/eMMC/SWL write.
- The QEMU gate slot was released; no QEMU or lock remains from this lane.

## Next discriminating observation

Make the group receive a **post-connect** temperature change (the mock 405 path
does not currently drive the master's 525 tenths), then re-run the same readout
and require the mock value in the band. No retry of this observation is claimed
here.
