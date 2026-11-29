# Status line, fleet lane — layout23 (probe present, status pulse absent, SetTime rejected)

Worktree `fleet-status`, branch `zeron/fleet-status`. One QEMU, through
`tools/qemu_gate.sh`, `snapshot=on`. `vehicle_tested=false`, `installable=false`.

Command (exactly as run, run 2 = the valid one):

```sh
NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 \
NAC_RT_ITEM_TEXT=1 NAC_RT_MOCK_VERBOSE=1 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-fleet-layout23
```

Run 1 without those env vars is kept in `../statusline-fleet-layout23-envmismatch/`.

## Proved by this run (markers in `console.txt`)

- **The TimeGroup probe is clean and the DateTime interface is obtained**:
  ```
  :2330 NAC_RT_TIMEGROUP_PROBE step=getinterface self=0xf0a8e8 ret=0xf09e48
  :2329 NAC_RT_TIMEGROUP_PROBE step=reconnect_entry self=0xf0a8c8
  :2331 NAC_RT_TIMEGROUP_PROBE step=reconnect_exit self=0xf0a8c8 avail=0 valid=0
  :2332 NAC_RT_TIMEGROUP_PROBE step=availability_signal self=0xf0a8c8
  ```
  `ret` equals the QSF proxy object logged immediately before
  (`:2327 NAC_HMI_QSF ... end iface=com.ovip.afw.carinfo.DateTime object=0xf09e48 error=0`),
  so the client resolves the interface; the reconnect slot then exits with
  `avail=0 valid=0`.
- **`sltDateTimeStatusUpdated` never runs in this run either**: `grep -c
  status_updated console.txt` = 0. The client's status byte stays 0.
- **Labels stay hidden**: `:2398/:2399/:2400` LW `Label_QMLTYPE_6` 70x85, 33x49,
  320x85 `vis=0`; `:2419` RW clock `Label_QMLTYPE_6` 320x85 `vis=0`
  (`text="<unread>"`, `NAC_RT_ITEM_TEXT` did not decode text this run).
  The B4 capture is `NO_CLAIM` (`statusbar-capture.json`).
- **The mock's SetTime signature is wrong, and CarInfo says so**:
  ```
  :860 NAC_MOCK_STATUSLINE_CLOCK_SET ... ok=0 error=org.freedesktop.DBus.Error.InvalidArgs
  :861 NAC_MOCK_STATUSLINE_CLOCK_SET_MSG Type of message, `(v)', does not match expected type `((qyyyyy))'
  :863 NAC_MOCK_STATUSLINE_DATETIME_STATUS value=0
  ```
  i.e. GDBus built CarInfo's skeleton for a single **struct** argument
  `(qyyyyy)`. The mock sent `v` (a variant), so the call was rejected and the
  time was never set: `GetDateTimeStatus` still answers **0** after the attempt.
  This is the one-line cause the task hinted at.

## Static corroboration (offline, shipped plugin)

`libInternalApplicationGroupPlugin.so` `TimeGroup::getTime` @0x79fc:
`strb #1,[r4,#0x45]` -> vtable+0x5c -> `strb r0,[r4,#0x45]`, and
`strb #1,[r4,#0x44]` only when `status == 1` (0x7bfc–0x7c50). So
`isTimeAvalaible` (QML `visible:` binding) is exactly "client status byte == 1",
and the byte is refreshed only from the client mirror inside `getTime` /
`sltDateTimeStatusUpdated`. A rejected SetTime plus status 0 explains `vis=0`
without any QML defect.

## Fix landed (offline, not yet run)

`nac_mock_vehicle.c`: `append_struct_clock` now appends the bare
`STRUCT "(qyyyyy)"` (no top-level variant). Commit `3c0e1ee` + follow-up.

## Next discriminating run (needs a slot)

Same command as above. Accept: `NAC_MOCK_STATUSLINE_CLOCK_SET ... ok=1`,
`NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1`, a
`step=status_updated_entry status=1` line, `reconnect_exit ... avail=1 valid=1`
(or `render_tick avail=1`), and the clock Label `vis=1` with HH:MM text plus a
legible frame PNG.
