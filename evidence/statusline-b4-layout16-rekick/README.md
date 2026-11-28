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
