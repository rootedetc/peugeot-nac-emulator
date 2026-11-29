# B4 layout18 — owner flip achieved; SetTime now InvalidArgs; status answers value=1

Command: ITEM_TREE=1, MOCK_VERBOSE=1, CLOCK_KICKS=9, HMI_MAPS=1, QUIET=1, SMP=4,
SHARED_LAYOUT=1, internal-only, bounded 240 s. Attach LW/RW, frames=4.

## The owner-tick works

```
NAC_MOCK_STATUSLINE_CARINFO_OWNER owner=0 prev=-1
NAC_MOCK_STATUSLINE_CARINFO_OWNER owner=1 prev=0
```

The mock now sees the name arrive and kicks on the transition, which is exactly
what layout17 could not do.

## But the call still fails, and the error changed

```
CLOCK_SET y=2026-11-24 12:11:07 ok=0 error=org.freedesktop.DBus.Error.ServiceUnknown   (pre-owner)
CLOCK_SET y=2026-11-24 12:11:46 ok=0 error=org.freedesktop.DBus.Error.ServiceUnknown   (pre-owner)
CLOCK_SET y=2026-11-24 12:12:30 ok=0 error=org.freedesktop.DBus.Error.InvalidArgs      (post-owner kick)
```

So with CarInfo owning the name the call reaches it and is rejected on arguments.
The SetTime payload the mock builds is not the signature this CarInfo accepts for
CarInfo DateTime.

## The status call now answers

```
DATETIME_STATUS error=ServiceUnknown   (x2, pre-owner)
DATETIME_STATUS value=1                (post-owner)
```

value=1 is the first non-error answer seen in this lane. Labels still do not show:
`Label_QMLTYPE_7` 70x85 / 33x49 (LW) and 320x85 (RW), all `vis=0`, no pixels.

## Next

1. Resolve the SetTime argument signature (InvalidArgs is a reply, not a timeout, so
   this is a marshalling mismatch we can pin statically against the stock
   interface XML).
2. Decode what `GetDateTimeStatus value=1` means for availability: if 1 is not
   "valid", the provider still has nothing to publish; if it is, the missing link
   is between the status reply and `sgnTimeAvailabilityChanged`.
