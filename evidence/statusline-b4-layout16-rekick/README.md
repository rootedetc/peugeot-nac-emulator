# B4 layout16 — nine CarInfo kicks, status still not valid

Command (bounded 240 s): ITEM_TREE=1, MOCK_VERBOSE=1, CLOCK_KICKS=9, HMI_MAPS=1,
QUIET=1, SMP=4, SHARED_LAYOUT=1, internal-only.

Attach worked (LW+RV true), frames=4. Nothing about the labels changed:

```
LW Label_QMLTYPE_6 pos=25,-5  size=70x85  vis=0
LW Label_QMLTYPE_6 pos=95,25  size=33x49  vis=0
RW Label_QMLTYPE_6 pos=0,0    size=320x85 vis=0
```

## The deciding datum: the DateTime status is an error

```
NAC_MOCK_STATUSLINE_CLOCK_SET y=...                 (the kick is sent)
NAC_MOCK_STATUSLINE_DATETIME_STATUS error=org.freedesktop.DBus.Error.ServiceUnknown
NAC_MOCK_STATUSLINE_DATETIME_STATUS error=org.freedesktop.DBus.Error.NoReply
```

So the CarInfo date-time call never returns a valid status. `sltDateTimeStatusUpdated`
therefore never publishes an availability change and `timeGroup.isTimeAvalaible`
stays false — a kick cannot help, exactly as the static finding predicted.

## Sensor plane: CarInfo registers ids the mock does not drive as a set

```
NAC_MOCK_VEHICLE_REGISTER n=7  ids=735,737,738,739,740,734,736          <- mock's clock set
NAC_MOCK_VEHICLE_REGISTER n=18 ids=571,572,573,574,575,576,577,405,
                                   734,735,736,737,738,739,740,474,555,668
```

CarInfo (or the sensor server it fronts) subscribes 571..577 (units/language/
ambiance, including 576 temperature unit), 405 (external temperature), 474, 555,
668 plus the clock set 734..740. The mock has handlers for 571..577 but the
date-time *status* path is a D-Bus call, and that call is failing with
ServiceUnknown/NoReply.

## Next target

Find who owns the date-time status service and why it is absent or not replying
when the mock calls it (`ServiceUnknown` = name not owned at call time,
`NoReply` = owned but silent). That is the value the provider needs; visibility
forcing cannot substitute for it.

## Morning queue: layout17 (the discriminating run)

```sh
NAC_RT_ITEM_TREE=1 NAC_RT_MOCK_VERBOSE=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
  NAC_MOCK_VEHICLE_CLOCK_KICKS=9 NAC_RT_HMI_MAPS=1 NAC_FULLOS_QUIET=1 \
  NAC_RT_SMP=4 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-b4-layout17-carinfo
```

Three-way reading of `NAC_MOCK_STATUSLINE_CARINFO_NAME owner=` together with
`NAC_MOCK_STATUSLINE_CLOCK_SET … ok=`:

1. `owner=1` and `ok=1` with a status value: availability can flip. Then check the
   Label nodes for `vis=1` and a frame for real text pixels — that is the first
   possible G3 pass, judged on pixels, not markers.
2. `owner=1` but `ok=0` with `NoReply`: CarInfo owns the name but its loop is
   starved or blocked. Stop kicking; the next probe is CarInfo's own log/DLT.
3. `owner=0`: the name is genuinely unowned when the mock asks, so the target is
   the provider / call target, not the HMI.

## State at the end of the night

- B7 (drop-in never loaded) is fixed: the cpio now emits parent directories, and
  the stock lane loads `-platform minimalegl` with the bridge.
- B8 (status line does not render) is reduced to a provider problem: both rows
  attach, are visible, opaque, parented and in the shared window, but their
  `Label_QMLTYPE_6` children are `vis=0` because the DateTime status call returns
  `ServiceUnknown` then `NoReply`, so `timeGroup.isTimeAvalaible` never turns true.
- `ITEM_TEXT` is removed: the QString accessor SEGV'd the HMI twice; `<unread>`
  must never be read as empty text.
