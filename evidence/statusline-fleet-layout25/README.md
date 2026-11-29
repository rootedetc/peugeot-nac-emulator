# Status line, fleet lane — layout25 (service emits status; client misses it)

One QEMU, gate slot, `snapshot=on`. `vehicle_tested=false`, `installable=false`.

Command:

```sh
NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 \
NAC_RT_MOCK_VERBOSE=1 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-fleet-layout25
```

## Proved (verbatim markers in `console.txt`)

- Re-kicks fire while CarInfo owns the name:
  `:1041/1154/1269/1376/1442/1535 NAC_MOCK_STATUSLINE_CLOCK_REKICK n=1..6 after_owner_s=30..180`;
  n=2..6 are `CLOCK_SET ... ok=1`, `CLOCK_SET_REPLY sig=`, `DATETIME_STATUS value=1`
  (`:1156-1157`, `:1272-1274`, `:1378-1380`, `:1445-1447`, `:1537-1539`).
  n=1 (`:1063`) got `NoReply` - the same emulation gap seen for
  `CompleteDateTimeSettings`; it is not a signature problem.
- CarInfo's DateTime signal stream is visible on the bus (7084 signals):
  `member=SystemTimeUpdated ... sig=` (3554), `TimeFormatUpdated ... sig=y` (1764),
  `DisplayTypeUpdated ... sig=y` (1764), and **`DateTimeStatusUpdated ... sig=y`
  exactly twice (`:929`, `:949`)** - the `onServerStarted` burst right after the
  owner 0->1 kick (`:894`), i.e. **before** `NAC_HMI_CARINFO_READY` (`:1322`).
  None of the 18 later `ok=1` SetTime calls re-emit `DateTimeStatusUpdated`.
- The HMI client still never runs its slot: `status_updated` count = 0,
  `:3426 step=reconnect_exit self=0xfbc470 avail=0 valid=0`.
- Labels hidden: `:3504/:3506` LW `Label_QMLTYPE_7` 70x85/33x49 `vis=0`,
  `:3528` RW clock 320x85 `vis=0`; no shared-window frame -> NO_CLAIM.

## Conclusion

The TimeGroup status byte is only written from a published DateTime status; CarInfo
publishes one only when its DateTime server object starts, and that instant precedes
the HMI's subscription. Emission is not the missing piece - *timeliness* is: the
pulse has to be produced after the client connects (`CompleteDateTimeSettings`/BSI
status path, or restarting the CarInfo DateTime server object).

## Noticed

- `:634 NAC_MOCK_CARINFO_SIGNAL_WATCH add_match_failed err=(none)` - libdbus refused
  the match without an error; signals still arrived because the connection is the
  HMI's own bus connection. A separate consumer must add its own match.
- No matching non-black shared-window frame this run -> capture NO_CLAIM.
