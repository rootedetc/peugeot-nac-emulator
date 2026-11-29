# B4 layout17 — outcome 3: CarInfo does not own its name when the mock asks

Command: ITEM_TREE=1, MOCK_VERBOSE=1, CLOCK_KICKS=9, HMI_MAPS=1, QUIET=1, SMP=4,
SHARED_LAYOUT=1, internal-only. Bounded 240 s. Both sidebars attached, frames=4.

## Three-way reading: outcome 3

```
NAC_MOCK_STATUSLINE_CARINFO_NAME owner=0
NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:11:02 ok=0 error=org.freedesktop.DBus.Error.ServiceUnknown
NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:11:38 ok=0 error=org.freedesktop.DBus.Error.ServiceUnknown
NAC_MOCK_STATUSLINE_DATETIME_STATUS error=org.freedesktop.DBus.Error.ServiceUnknown
...
NAC_FULLOS_NAME name=com.contiautomotive.carinfo owner=1     <- at report time
```

So the name is unowned when the mock asks and owned by the end of the boot. The
labels follow: `Label_QMLTYPE_8` at 25,-5 (70x85), 95,25 (33x49) and RW 320x85,
all `vis=0`. No text pixels.

## Two anomalies worth fixing before the next kick experiment

1. Only **2 of 9** requested kicks happened (12:11:02 and 12:11:38), although
   `NAC_MOCK_VEHICLE_SECS` defaults to 36000 s and `mono_ms()` is CLOCK_MONOTONIC.
2. The kicks stop exactly where the sensor clients start: the mock logs its
   REGISTER set (n=7 at line 822, n=18 at 1143) after the last kick and never
   kicks again.

Both point at the mock's own loop being consumed by client D-Bus traffic once
CarInfo subscribes, so it never asks again after CarInfo owns the name. The next
fix is on the mock side: drive the ownership check and the kick from a timer that
cannot be starved by dispatch (or kick on the NameOwnerChanged for
com.contiautomotive.carinfo), then re-check `owner=1` + `ok=1` before touching
visibility at all.
