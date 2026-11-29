# B4 layout26 — CarInfo status id + DateTimeService ordering (no-claim until read)

Command: `NAC_RT_TIMEGROUP_PROBE=1`, `NAC_RT_ITEM_TREE=1`, `NAC_RT_MOCK_VERBOSE=1`,
`NAC_MOCK_VEHICLE_CLOCK_KICKS=9`, `NAC_RT_HMI_MAPS=1`, `NAC_RT_STATUSBAR_SHARED_LAYOUT=1`,
`NAC_FULLOS_QUIET=1`, `NAC_RT_SMP=1` (multi-slot window), internal-only groups,
`NAC_MOCK_BSI_CLOCK=1` (5-byte clock frame on 735,737,738,739,740), bounded 240 s.

Two questions, both answerable from the console:

1. **Ordering** — is `DateTimeService: onDisplayTypeUpdated` / `DateTimeClient: start
   synchronizing with CARINFO !` already visible when
   `NAC_RT_TIMEGROUP_PROBE step=reconnect_entry` fires? If the first instance traffic appears
   *after* the reconnect, TimeGroup connected to an `IDateTimeService` that did not exist yet
   (`CDateTimeServiceImpl` is created lazily by `CDateTimePlugin::createInstance`) and the
   `serviceAdded` edge that would re-run the reconnect has already been consumed.
2. **Sender** — did the packed clock frame change anything on CarInfo's side:
   `CarInfo - setDateTime, BSI info:`, `SensorProxy: processBsiDateTime with values:`,
   `-->SIG_ID_*_HORLOGE_REP value is valid`, and finally
   `CarInfo: emit signal DateTimeStatusUpdated:` → `DateTimeService: onDateTimeStatusUpdated
   with value:` → `void TimeGroup::sltDateTimeStatusUpdated(...)`.

Acceptance (all must hold in the same run): `NAC_RT_TIMEGROUP_PROBE step=status_updated_entry
… avail=1 valid=1`, `NAC_RT_GROUP side=RW … item_vis=1` with a real clock label, and a 1920x720
frame whose status line shows a legible HH:MM.

Anything less: label `no-claim`, record which of the two questions answered, and the next
discriminating observation (e.g. override `NAC_MOCK_BSI_CLOCK_IDS` from the ids CarInfo actually
registers).
