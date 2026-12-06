# B3/G3 status line — one gated stock-lane attempt (clock+temperature)

**Verdict: NO_CLAIM.** The DateTimeDisp fixture reached the real PCL client and
its own readback is green, but the shipped HMI died in
`QQuickWindow::grabWindow -> QOpenGLContext::makeCurrent` before the first
status pulse. No master-consumption marker, no TimeGroup/TemperatureGroup
availability exit, no accepted shared-window frame, and no bright clock or
temperature text exist in this run. `vehicle_tested=false`,
`installable=false`.

## Run

| item | value |
|---|---|
| branch | `zeron/orch-spec-status-frame` (base `73964a3` + the offline changes in the same commit) |
| host | owner Mac, 24 GiB / 10 cores, QEMU 11.1.4 |
| gate | `NAC_QEMU_SLOTS=10`, gate-assigned slot 2 (`NAC_QEMU_SLOT=2`) |
| QEMU | TCG `-smp 1 -m 1G`, `snapshot=on`, `NAC_RT_STREAM_PARK=0` |
| diagnostic image | `emulator-rt/images/rt.cpio.gz` sha256 `1ba60175ccdbbb575542165d33b82f1cdc9bcfc8c51f23bad024e2ba76222569` |
| stock-lane image | `emulator-rt/images/rt-stock-full.cpio.gz` sha256 `9d4d97b60a0e2c4f0e97deeb7dec0b26eba5c2fa6af9c411765ea8272b4edb7d` (display variant, B3 marker) |
| stopped | `statusbar-frame-timeout` after 240 s |
| run dir | `/var/folders/bb/j8gc4rz549x90lwz8yzzjjym0000gn/T/nac-fullos-rwhcmhyz` |
| console | `console.log` (307,397 bytes) |
| readout | `statusline-readout.txt` / `statusline-readout.json` |

Command (host env is both the build-time marker and the guest-unit switches):

```sh
NAC_QEMU_SLOTS=10 NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_FULLOS_QUIET=1 \
NAC_RT_DATETIME_DISP=1 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
NAC_RT_STATUSBAR_B4=1 NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_GRAB_STATUSLINE=1 \
sh tools/qemu_gate.sh sh -c 'python3 -u tools/stock_full_boot.py --with-display \
  --stream-port $((5555 + 100*(${NAC_QEMU_SLOT:-1}-1))) \
  --timeout 2400 --frame-wait 240 \
  --evidence evidence/statusline-2026-12-06/spec-status-frame-run1'
```

## What the run proved

1. **Fixture data path is green (stage `seeded` PASS for both labels).**
   The stock unit staged the RCT (`copies=15`), found PAS already owning the
   persistence admin name (`wait=0s pid=1175 owned=1`), and wrote through the
   shipped PCL client:

   ```
   NAC_PCL_SEED_INIT app=ovip-sys-hmi-uifwkmasterprocess rc=0
   NAC_PCL_SEED_WRITE ... key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 rc=1 ok
   NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01
   NAC_PCL_SEED_DONE app=ovip-sys-hmi-uifwkmasterprocess ok=1 fail=0
   NAC_DATETIMEDISP_DONE ok=1 ... value=01
   ```

   The clock mock also reached `NAC_MOCK_STATUSLINE_CLOCK_SET ... 12:14 ok=1`;
   the mock vehicle published `ext_temp:18.5C(temp_id405)`.

2. **No master consumption is observed.** The console contains no
   `CSettingsManager::ctor mDateTimeDispKey`, no
   `SettingsSharedMemory::getDateTimeDisp`, and no
   `ExtTempAvailability`/`getExtTemperatureConfig` line. The HMI had not made
   its first status update when it died.

3. **The HMI process crashed in the grab path.**
   `crashes.tsv` records `HMIInternalAppl pid=2649 signal=11`; the console
   shows `QOpenGLContext::makeCurrent` -> `QQuickWindow::grabWindow` and then
   `ovip-sys-hmi-uifwkappprocess.service ... status=11/SEGV` at 194 s.
   `NAC_RT_GRAB_STATUSLINE=1` was enabled; the crash happened after the
   status-bar attach/reparent and before the first post-attach clock pulse.
   This is the same minimalegl single-EGL-surface failure seen in
   `terra-dt-disp-run1`, now reproduced from the remaining
   `QCoreApplication::sendPostedEvents` trigger after the `afterRendering`
   trigger was removed.

4. **No accepted frame.** A shared-window marker did appear
   (`NAC_RT_STATUSBAR_FRAME seq=5 window=0x257c930 size=1920x720`), but the
   group snapshot at that point has `item_window=(nil)` for both sides, so the
   harness gate correctly rejected it (`statusbar-capture.json`: `missing
   visible clock or temperature group on the shared window`). The committed
   PNGs are the real carousel/stream frames; their 0..90 bands contain 0 bright
   pixels. They are context only and are never status-line acceptance
   evidence.

## Fail-closed readout

`tools/statusline_acceptance.py` (merged `6a799ce`) reports:

| stage | clock | temperature |
|---|---|---|
| `seeded` | PASS (readback `01`, anchor 12:14) | PASS (18.5 °C, id 405) |
| `master_consumption` | NO_CLAIM | NO_CLAIM |
| `timegroup_validity` | NO_CLAIM (only `reconnect_exit avail=0 valid=0`, pre-signal) | NO_CLAIM (no probe exit) |
| `shared_window_composition` | FAIL (group items not live on the shared window) | FAIL (same) |
| `bright_text_pixels` | NO_CLAIM (no selected frame) | NO_CLAIM (same) |

Overall `NO_CLAIM`, blocked at `master_consumption` for both labels. Exit 1.
The readout is read-only and did not write into the run directory; the two
`statusline-readout.*` files are the captured stdout.

## Offline changes exercised by this attempt

- `tools/stock_full_boot.py`: fixed the `PACKED_SCRIPTS` source resolution so
  `startup-order.list` is read from `stock-overlay/scripts/` instead of the
  overlay root. Without this the stock image build aborted before QEMU
  (`FileNotFoundError`), which is why the first gate acquisition produced no
  boot. The build now passes `W5 STATIC PASS (0 warnings)`.
- `emulator-rt/guest/stock-overlay/report.sh`: the DLT dump now also surfaces
  `DateTimeDisp`, `isDateTimeDisp`, `ExtTemp`, `TemperatureGroup` and `CKey`
  lines, so the real shipped processes' own getters can be read by the
  acceptance tool instead of being filtered out.
- `emulator-rt/guest-src/nac_hmi_trace.h`: added an opt-in
  `NAC_RT_TEMPGROUP_PROBE` wrapper around
  `TemperatureGroup::sltExtTemperatureAvailabilityChanged` (avail=1 when the
  slot runs, valid=1 when the enum is 2 = AVAILABLE) and a call to the real
  `TemperatureGroup::getTemperatureAvailability`; removed the
  `afterRendering` grab trigger. The remaining event-loop grab is still
  no-claim after this run's crash.
- `emulator-rt/guest-src/nac_stream_bridge.c`: grab-triggered recompositions
  record the shared window as the rendered source so the frame marker is
  emitted; comments now pin the unresolved crash.
- `emulator-rt/guest-src/nac_statusline_shm.c`: the broker's temperature
  fixture now writes `ExtTempAvailability::AVAILABLE` (2), not 0. The shipped
  group getter compares with 2 (group plugin `0x9b64`); the old 0 could never
  show the label.

None of these changes touched firmware/QML/binary bytes, NAND/eMMC/SWL, or the
board. The firmware SD image was opened read-only with `snapshot=on`; the
base-hash invariant is unchanged by the lane.

## Next discriminating observation (not claimed)

Do not enable `NAC_RT_GRAB_STATUSLINE` in the stock lane until the minimalegl
grab crash is fixed. The next single observation should either:

1. get the stock status-bar QML to render in the shared carousel window
   without `grabWindow` (the `item_window=(nil)` reparent/window-pointer
   problem), then read `NAC_RT_GROUP` and the frame bands; or
2. rework the grab to a safe deferred/offscreen read, then prove the HMI stays
   alive through the post-attach clock pulse and the group availability slots.

In both cases the acceptance readout must show a real
`SettingsSharedMemory::getDateTimeDisp : TRUE`, a clock
`display_type_exit avail=1 valid=1`, a live shared-window group pair, and
text-like bright ink in the two 0..90 bands before G3/D1 can be called
accepted.

`vehicle_tested=false`, `installable=false`.
