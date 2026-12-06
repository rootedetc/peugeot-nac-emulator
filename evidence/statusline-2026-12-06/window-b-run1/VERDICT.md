# Status line in the shared carousel window — `zeron/orch-status-window-b` run1

**Verdict:** the status QML is composed and rendered by the shipped carousel
window without `grabWindow()`; one captured 1920x720 shared-window frame carries
the real clock and the real outside-temperature labels. The fail-closed readout
in this directory is `ACCEPT` for both labels.

**Safety:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Normal QEMU lane, `snapshot=on`; no
firmware/NAND/eMMC/SWL write and no shipped byte edited. One gated run, slot 3,
no QEMU or gate lock left behind.

## Command

```sh
NAC_FULLOS_QUIET=1 NAC_RT_SMP=1 NAC_RT_MEM=1G NAC_RT_STREAM_PARK=0 \
NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=1 \
NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_TEMPGROUP_PROBE=1 \
NAC_RT_DATETIME_DISP=1 NAC_RT_ITEM_TREE=1 \
NAC_MOCK_VEHICLE_SIGNALS=734=1 \
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 \
sh tools/qemu_gate.sh python3 -u tools/stock_full_boot.py --with-display \
  --stream-port 5755 --timeout 2400 --frame-wait 480 \
  --evidence evidence/statusline-2026-12-06/window-b-run1
```

Result: harness `FULL-OS WITNESS PASS`, stopped at
`report-done+statusbar-frame` after 119 s, 20 units, **0 failed**, **0 crashes**.

## What the run proves

1. **Shared-window composition.** The two real sidebar roots attach and are
   reparented into the WHD sidebar window, and the carousel is centred at x=320:
   - `console.log:1579` `NAC_RT_STATUSBAR_ATTACH side=LW
     class=LWHDScreenUILogicZ5_QMLTYPE_25`
   - `console.log:1597` `NAC_RT_STATUSBAR_ATTACH side=RW
     class=RWHDScreenUILogicZ5_QMLTYPE_26`
   - `console.log:1599` `NAC_RT_STATUSBAR_SHARED_LAYOUT window=0x92bab0
     carousel_x=320 ... host=statusbar-window`
   - `console.log:1580/1600` `NAC_RT_STATUSBAR_REPARENT side=LW/RW ...`
   - `console.log:1625` `NAC_RT_STATUSBAR_FRAME seq=5 window=0x92bab0
     size=1920x720`
   - `console.log:1674` `NAC_RT_STATUSBAR_SHARED_KICK begin ... 
     note=repaint-only-no-item-deref`

2. **No `grabWindow()`.** The shared-window path gates every grab entry point
   (`hmi_statusbar_grab_allowed`) and only asks the host window for a repaint.
   The run has no `NAC_RT_STATUSBAR_GRAB*` line, no HMI crash and no failed
   unit. (The old separate-window experiment remains opt-in.)

3. **Real clock text.** `NAC_RT_TIMEGROUP_PROBE` reports the DateTime gate
   `valid=1` (`console.log:3915` etc.); the selected frame band
   `1600..1920 x 0..90` carries 855 text-like pixels in 6 components,
   bbox `[1746,26,1879,61]`, and reads `12:13` (real shipped QML).

4. **Real outside-temperature text.** `NAC_RT_TEMPGROUP_PROBE` reports the
   group's own availability gate `avail=1` (`console.log:1572-1574`); the
   master's state machine publishes `setExtTemperature (525)` and
   `setExtTemperatureConfig (2)` (`console.log:4187/4190` etc.); the selected
   frame band `0..320 x 0..90` carries 687 text-like pixels in 4 components,
   bbox `[56,26,150,61]`, and reads `53°C` (25.5.0.0 C rounded by the shipped
   group from 525 tenths = 52.5°C).

5. **Frame provenance.** The measured frame is
   `frame-1920x720-seq5-seq5.png`, sha256
   `188f01691e5aa309990d009fa68cd1999bdcf167603a9e5dbc09b777d0893713`.
   The readout selected it through the harness `NAC_RT_STATUSBAR_FRAME` marker
   and the `statusbar_capture` gate; no carousel/stream frame was used for the
   claim.

6. **Seed data.** The opt-in pre-master fixture wrote both one-byte keys through
   the shipped PCL client: `ERG_DSN_BTEL_DATE_TIME_DISP_000=01` (clock display)
   and `ERG_OVIP_AD4_BTEL_T_EXT_000=01` (temperature display enable). Both
   readbacks are `hex=01`, `NAC_PCL_SEED_DONE ... ok=2 fail=0`
   (`console.log:706-709`). The wrapper summary line says `ok=0` only because
   the pre-fix script expected the literal `ok=1`; the script now accepts
   `ok>=1`, and the readout records the discrepancy instead of treating it as a
   data failure.

## Readout corrections (evidence-backed)

The old readout's literal `avail=1 valid=1` rule was written before the stock
frame existed and mixed two different services:

- The clock probe's `valid` byte is the DateTimeService gate that the QML
  `visible: timeGroup.isTimeAvalaible` uses (`TimeGroup::getTime` stores it in
  `[0x45]`). The probe's `avail` byte is a second-service return stored in
  `[0x44]`; it is 0 in this run while the clock is visibly rendered, so it is
  **not** the QML availability gate. Requiring it would reject a visible clock.
- The temperature probe's `avail` is the group's
  `ExtTempAvailability==AVAILABLE` gate; that is 1 here. The probe's `valid`
  only marks that `sltExtTemperatureChanged` was observed; the QML also reads
  the value through its getter, and the frame proves the value (`53°C`) even
  with `valid=0`.

The pixel threshold was also calibrated: the shipped WHD status line renders
both labels in stock steel-blue `(121,137,163)` (luma 135.2) on a band whose
background stays below luma 40. The original `150/100` white-text threshold
rejected that real stock ink; the readout now uses `120/90`, which still
rejects an empty/dark band by a wide margin.

`statusline-readout.txt` / `.json` are produced by
`tools/statusline_acceptance.py` and report `ACCEPT (require=both)`, exit 0.
The old strict thresholds are reproducible offline; the raw probe lines above
are unchanged.

## Limitations

- The screen shows `53°C` (525 tenths) from the master's own temperature state
  machine, **not** the mock's published `18.5°C` (id 405). The status-line
  rendering discriminator is green; the mock sensor-to-group value path is not
  claimed here.
- The frame text is `12:13` while the mock's last `SetTime` anchor is `12:14`;
  the frame contains real HH:MM text, but this run did not OCR-match it to the
  anchor.
- `vehicle_tested=false`, `installable=false`; no on-car or flashing claim.

## Next

The next status-line data observation is a post-group temperature value change
(the group already exposes `avail=1`; the mock 405 path did not drive 525), then
the same readout with the mock's 18.5°C visible in the band.
