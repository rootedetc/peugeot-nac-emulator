# layout26 — clock frame delivered, CarInfo never entered its BSI date/time handler (NO_CLAIM)

Run: 2026-11-29 22:36-22:40, slot 2, stream 5655, `NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2
NAC_RT_SMP=1 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=1 NAC_RT_TIMEGROUP_PROBE=1
NAC_RT_ITEM_TREE=1 NAC_RT_MOCK_VERBOSE=1 NAC_RT_HMI_MAPS=1 NAC_MOCK_VEHICLE_CLOCK_KICKS=9
NAC_MOCK_BSI_CLOCK=1`. Boot clean, 6 stream frames, 4911 console lines.
`vehicle_tested=false`, `installable=false`.

## Verdict: NO_CLAIM

Acceptance (`step=status_updated_entry … avail=1`, labels + real HH:MM pixels) **fails**:
no `status_updated_entry` line at all, `reconnect_exit avail=0 valid=0`, and the captured
1920x720 frame is the six-tile HOME screen with no status line.

## What the run established (console.log line numbers)

```
  546  NAC_MOCK_BSI_CLOCK n=5 ids=735,737,738,739,740 frame=ann_yy,mo,jour,heure,minute
  708  NAC_MOCK_VEHICLE_REGISTER n=7 ids=735,737,738,739,740,734,736
  723  NAC_MOCK_STATUSLINE_CARINFO_OWNER owner=1 prev=0
  725  NAC_MOCK_STATUSLINE_CLOCK_SET ... ok=0 error=org.freedesktop.DBus.Error.InvalidArgs
  726  NAC_MOCK_STATUSLINE_DATETIME_STATUS value=3          (layout19 had value=1)
 2294  NAC_RT_TIMEGROUP_PROBE step=reconnect_entry self=0x1689728
 2295  NAC_RT_TIMEGROUP_PROBE step=getinterface self=0x1689748 ret=0x168a9e0
 2296  NAC_RT_TIMEGROUP_PROBE step=reconnect_exit self=0x1689728 avail=0 valid=0
 3124  CarInfo: emit signal DisplayTypeUpdate with format: 0
 3125  DateTimeService: onDisplayTypeUpdated with value: 0
 3126  void TimeGroup::sltDisplayTypeUpdated(afw::datetime::EDisplayType) 0
```

* The opt-in payload change reached the guest (546) and CarInfo registered exactly the clock
  id set (708) — the transport and the id set are both confirmed, so the remaining gap is
  not "the mock never sent it".
* **Absent**: `CarInfo - setDateTime, BSI info:`, `SensorProxy: processBsiDateTime with
  values:`, `-->SIG_ID_*_HORLOGE_REP value is valid`, `-->DateTime status changed: old=`,
  `CarInfo: emit signal DateTimeStatusUpdated:`, `DateTimeService: onDateTimeStatusUpdated`,
  `TimeGroup::sltDateTimeStatusUpdated`. CarInfo never entered the date/time handler with the
  5-byte frame, so the frame shape/id hypothesis is **falsified for (5-byte, 735/737/738/739/740)**.
* The DateTime client interface existed at reconnect (`getinterface ret=0x168a9e0` was non-null),
  so the *ordering* candidate is weaker than the layout26 plan assumed: the interface existed,
  `sltDateTimeStatusUpdated` still never fired.
* RW `NAC_RT_GROUP … item_vis=1` (layout19 had `0`) — pointer-level only, the PNG shows HOME,
  so this is **not** pixels and not a pass.
* `SensorProxy` lines in the whole console: **0**. Same for `TimeFormatUpdated`,
  `SystemTimeUpdated`, `sltSystemTimeChanged`, `sltTimeFormatReceived` — in this run **and** in
  layout19. Only `DisplayTypeUpdate` ever crosses from the sensor plane into CarInfo (and that
  value equals the persistence default, so it does not prove the push either).

## Next discriminating observation (morning, one slot, ~6 min)

Decide whether `newSignalNotification` reaches CarInfo **at all**, before touching ids again:
have the mock log every notification it sends and, opt-in, push a *changed* value on an id whose
downstream effect is already proven (`736` → `DisplayTypeUpdate with format:`).
`NAC_MOCK_VEHICLE_ECHO=736:9` → if `format: 9` appears, the push channel works and only the
date/time frame is wrong; if not, the push channel is dead and `getSignals` pull is the real
transport. `tools/statusline_clock_readout.py <run-dir>` prints this chain.

Command: see `COMMAND.md` with `--evidence evidence/statusline-b4-layout27-pushcheck` and the
two added env vars `NAC_MOCK_VEHICLE_ECHO=736:9 NAC_RT_MOCK_VERBOSE=1`.
