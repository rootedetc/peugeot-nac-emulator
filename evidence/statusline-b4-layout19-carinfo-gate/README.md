# B4 layout19 — CarInfo owned and status valid BEFORE the HMI starts; labels still vis=0

Command: ITEM_TREE=1, MOCK_VERBOSE=1, CLOCK_KICKS=9, HMI_MAPS=1, QUIET=1, SMP=4,
SHARED_LAYOUT=1, internal-only, bounded 240 s. Attach LW/RW, frames=4.

## Ordering (line numbers in console.log)

```
743  NAC_MOCK_STATUSLINE_CARINFO_OWNER owner=1 prev=0
750  NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1
2828 NAC_RT_STATUSBAR_ATTACH side=RW class=RWHDScreenUILogicZ5_QMLTYPE_26
```

So the name was owned and the DateTime status was already valid ~2000 lines
before the HMI attached. The `NAC_HMI_CARINFO_READY` marker itself did not appear
because ExecStartPre writes to stdout (journal), not the console; the variant now
redirects that marker to /dev/console for the next run. The ordering above is from
the mock's own independent poll, so it holds regardless.

## Labels are still invisible

```
LW Label_QMLTYPE_8 25,-5 70x85 vis=0
LW Label_QMLTYPE_8 95,25 33x49 vis=0
RW Label_QMLTYPE_8 0,0  320x85 vis=0
```

SetTime still fails with InvalidArgs after ownership (not this lane's target: the
clock text comes from ASN_getDateTime / system time, and status is what gates
visibility).

## Conclusion

Starting the HMI only after CarInfo is owned did not flip the labels, so the gap is
in the availability binding itself (`timeGroup.isTimeAvalaible` and its
`sgnTimeAvailabilityChanged` path), not in service timing. Next probe is the
getTime path inside the provider as agreed.
