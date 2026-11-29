# Status line, fleet lane — layout24 (SetTime accepted; status byte still 0)

One QEMU through `tools/qemu_gate.sh`, `snapshot=on`, gate granted by the lead.
`vehicle_tested=false`, `installable=false`.

Command:

```sh
NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 \
NAC_RT_ITEM_TEXT=1 NAC_RT_MOCK_VERBOSE=1 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-fleet-layout24
```

## Proved (verbatim markers in `console.txt`)

- **The bare-struct SetTime is accepted** (the layout23 fix works):
  ```
  :894 NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:13:03 ok=1
  :895 NAC_MOCK_STATUSLINE_CLOCK_SET_REPLY sig=
  :899 NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1
  ```
  The reply body is empty (CarInfo's `SetTime` returns nothing) and
  `GetDateTimeStatus` now answers **1** instead of 0.
  (Earlier attempts in the same boot are the expected pre-CarInfo
  `ServiceUnknown` ones at `:561` and `:669`.)
- **A 12:13:03 SetTime acceptance reaches the kernel clock**: `Time has been changed`
  follows on the console.
- **The HMI still never receives a status pulse**: `status_updated` count = 0 in the
  whole console, and the reconnect slot exits with the status byte 0:
  ```
  :2326 step=reconnect_entry self=0x292c588
  :2327 step=getinterface self=0x292c5a8 ret=0x292f600     (DateTime proxy exists)
  :2328 step=reconnect_exit self=0x292c588 avail=0 valid=0
  :2329 step=availability_signal self=0x292c588
  ```
  The reconnect happened **after** CarInfo was live (`NAC_HMI_CARINFO_READY wait_s=0`
  at `:1147`), so ordering is no longer the explanation.
- **Labels stay hidden and the RW sidebar has no pixels**: item tree
  `:2394/:2396` LW labels 70x85 / 33x49 `vis=0`, `:2414` RW clock 320x85 `vis=0`.
  Frame check on `frame-1920x720-seq3-seq3.png`: region x1600..1920, y0..85 (the
  reparented RW clock slot) has **0 non-black pixels**; the carousel tiles at
  x0..320 do render (the LW box is the highlighted "Music" tile), `nonblack=130864`
  for the window overall.
- **`avail`/`valid` reproduce layout20**: the status byte is only ever written by
  the client inside `TimeGroup::getTime`/`sltDateTimeStatusUpdated`, so with no
  pulse the QML `visible: timeGroup.isTimeAvalaible` stays false.

## Noticed, not claimed

- `NAC_MOCK_STATUSLINE_COMPLETE ok=0 error=org.freedesktop.DBus.Error.NoReply` at
  `:913` - `CompleteDateTimeSettings` does not answer; not needed for the fix, but
  it means the mock cannot use it as a pulse.
- HMI unit ended `failed/failed` (SEGV, `libHMIUtils` frame, `:2520-2533`) after
  the captured swap; the frame above is from before that, real stock QML.
- `NAC_RT_ITEM_TEXT` still prints `text="<unread>"`; the text is therefore read
  from pixels, not from the item tree.

## Verdict

`no-claim` for "real HH:MM pixels". What is left is one observation:
whether CarInfo emits `SystemTimeUpdated`/`DateTimeStatusUpdated` on D-Bus at all
in this lane. Next discriminating step (no firmware change): capture the
system-bus traffic around CarInfo during the SetTime window
(`NAC_RT_DBUS_TRACE=1` is already on; look for a
`member=SystemTimeUpdated` signal on `/com/contiautomotive/carinfo/DateTime`).
If it is absent the emitter is inside CarInfo (its `mpServer` path); if present,
the client's slot wiring in `CDateTimeProxy` is the next target.
