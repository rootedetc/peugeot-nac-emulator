# B4 layout22b — reconnect wiring IS attempted; my connect interposer has an ABI bug

Command: TIMEGROUP_PROBE=1, ITEM_TREE=1, MOCK_VERBOSE=1, CLOCK_KICKS=9, HMI_MAPS=1,
QUIET=1, SMP=4, SHARED_LAYOUT=1. Attach LW/RW, frames=4 (HMI later failed).

## Fixed probe now sees the reconnect call

```
step=reconnect_entry self=0x20e1b60
step=getinterface self=0x20e1b80 ret=0x20e58c0      <- DateTime interface EXISTS
step=connect sender=0x7ed7ff50 signal=<garbage> ret=0x7ed7ff50     (x4)
step=reconnect_exit self=0x20e1b60 avail=0 valid=0
step=availability_signal self=0x20e1b60
```

- `getInterface` returns a non-null pointer inside the reconnect window, so the
  DateTime client obtains an interface object.
- Exactly four connects are attempted, matching 0x77a4/0x77d4.
- **But the connect results are not trustworthy**: the signal strings print as
  binary garbage and `ret` equals `sender`. That is the signature of a hidden
  return pointer: `QMetaObject::Connection` is non-trivial, so the real function
  returns via an sret argument and my wrapper's declared `void *` return shifts
  every argument by one register. The four connections may also have been
  corrupted by the interposer, so this run must not be used to judge wiring.
- `sltDateTimeStatusUpdated` still never ran; `avail=0 valid=0`; labels
  `Label_QMLTYPE_8` 70x85 / 33x49 / 320x85, all `vis=0`.

## Introspection capture did not fire

The block landed inside the CarPlay `if` in report.sh; it has been moved to top
level and will run in the next boot (`NAC_FULLOS_CARINFO_DT_XML_BEGIN … _END`).

## Next

Fix the connect wrapper's ABI (declare the sret parameter explicitly, or drop the
connect interposition and keep only getInterface + status_updated), then re-run.
