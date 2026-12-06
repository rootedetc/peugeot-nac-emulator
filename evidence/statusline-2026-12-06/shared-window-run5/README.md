# Shared-window status line — run5, 2026-12-06 (NO_CLAIM)

**Lane:** `zeron/orch-status-shared-window` · **Run code:** `ba14db7`
(`statusline: host the bars in the stable WHD sidebar window`) · **Host:**
owner Mac (24 GiB / 10 cores), QEMU 11.1.4 · **Gate:** slot 2, stream 5655,
released at exit; no QEMU left running. `vehicle_tested=false`,
`installable=false`.

This is the clean composition observation after the grabWindow crash was
removed. It **does not** accept the clock or temperature: the real status
groups reach one shared window and a real 1920x720 frame is captured, but the
stock statusbar screen is destroyed before the data arrives and the captured
bands contain no text-like bright ink. No pixel is drawn, synthesized or
relabelled here.

## Exact command

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_DATETIME_DISP=1 \
NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=1 \
NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_TEMPGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 \
NAC_RT_MOCK_VERBOSE=1 NAC_RT_HMI_MAPS=1 NAC_RT_AFW_NATIVE=1 \
NAC_RT_GRAB_STATUSLINE=1 \
NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_GETS=1 \
NAC_MOCK_VEHICLE_ECHO=736=9 \
NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS=60000 \
NAC_MOCK_CLOCK_STATUS_PULSE_MS=6000 \
NAC_MOCK_CLOCK_STATUS_PULSE_MAX=8 \
NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS=45000 \
NAC_MOCK_CLOCK_STATUS_PULSE_ID=737 \
NAC_FULLOS_QUIET=1 \
sh tools/qemu_gate.sh python3 -u tools/stock_full_boot.py --with-display \
  --stream-port 5655 --timeout 2400 --frame-wait 600 \
  --evidence evidence/statusline-2026-12-06/shared-window-run5
```

Image: `emulator-rt/images/rt-stock-full.cpio.gz`,
sha256 prefix `cf16dfcf0f5ad21e…` for the run5 build (the run metadata is in
`summary.md` / `qemu-argv.txt`).

## What the run proves

1. **No grabWindow in the shared status-bar path.** The HMI unit stayed active;
   `NAC_RT_STATUSBAR_GRAB_SKIP reason=shared-window` appears and there is **no**
   `NAC_RT_GRAB_AFTERREND` or `NAC_RT_STATUSBAR_GRAB` line. The old
   `NAC_RT_GRAB_STATUSLINE=1` host env was deliberately left set to prove the
   shared mode gates it out.
2. **Shared-window composition.** Both real WHD statusbar roots attached and
   were reparented into the stable 1920x720 sidebar window:
   `NAC_RT_STATUSBAR_SHARED_LAYOUT window=0x1b44c10 carousel_x=320 …
   host=statusbar-window`; the LW/RW `NAC_RT_GROUP` records report
   `item_window == loader_window == 0x1b44c10` and `item_vis=1`.
   `statusbar-capture.json` selected `seq=5` with reason
   `visual review required`; `statusline_acceptance.py` reports
   `shared_window_composition PASS` for both labels.
3. **Clock data path.** The DateTimeDisp fixture and the real getter gate are
   green: `SettingsSharedMemory::getDateTimeDisp : TRUE`; the TimeGroup slot
   exits are `avail=0 valid=1` (all four slots). The availability byte remains
   0 because the shipped `TimeGroup::getTime` availability compare is tied to a
   `GenericServiceClient::getInterface` return, not to the DateTimeDisp gate.
4. **Temperature data path is still late.** `getExtTemperatureConfig` was 0
   when the group bound; the settings fixture later wrote
   `NAC_SETTINGS_SHM state=write … avail=2 temp=185` after the group/screen
   was already gone. `getExtTemperatureConfig : 2` and the group availability
   getter `avail=1` were observed in run3 after that write, not before.
5. **No readable pixels.** The selected real frame `frame-1920x720-seq5-seq5.png`
   measures 0 bright pixels in both 0..90 bands. The composed frame is real but
   the status text is not present in it.

## Acceptance readout (merged tool, unchanged)

`statusline-acceptance.txt` in this directory, exit 1:

```
clock:       seeded PASS · master_consumption PASS · timegroup_validity FAIL
             (avail=0 valid=1) · shared_window_composition PASS ·
             bright_text_pixels FAIL (0 bright pixels)
temperature: seeded PASS · master_consumption FAIL (getExtTemperatureConfig 0) ·
             timegroup_validity FAIL · shared_window_composition PASS ·
             bright_text_pixels FAIL (0 bright pixels)
overall:     NO_CLAIM
```

## Exact blockers and next discriminator

The stock `CStatusLineManager`/ScreenManager presents the two WHD statusbar
screens **transiently** in this lane: the host `QQuickWindow` is created,
attached, asked to show, renders once, and is then destroyed. The real status
QML is in that window for that one render; the clock/temperature data arrives
after it is gone. The run5 frame is therefore the honest end of the current
path, not a pixel pass.

The next observation must keep the stock statusbar screen alive while the data
lands (or seed the data before the first show). A re-show keepalive was tried
in run7 (`NAC_RT_STATUSBAR_KEEPALIVE=1`): it recreated the host
(`NAC_RT_STATUSBAR_REPARENT state=host-stale-reset`, new host `0x6db07340`) but
the HMI faulted before a frame marker; it is **not** the default and does not
turn this run into a claim. See `../shared-window-run7/NO-CLAIM.md`.

Safety: no firmware/QML/binary byte was edited; QEMU ran only through
`tools/qemu_gate.sh` with `snapshot=on`; the gate released slot 2 and no QEMU
remains. `vehicle_tested=false`; `installable=false`.
