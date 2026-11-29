# B4 layout20 — TimeGroup: status slot never runs, client-valid byte is 0

Command adds NAC_RT_TIMEGROUP_PROBE=1 to the usual set. Attach LW/RW, frames=4.

## The probe fired, and it is decisive

```
NAC_RT_TIMEGROUP_PROBE step=reconnect_entry self=0x19205f8
NAC_RT_TIMEGROUP_PROBE step=reconnect_exit  self=0x19205f8 avail=0 valid=0
NAC_RT_TIMEGROUP_PROBE step=availability_signal self=0x19205f8
```

- Interposition demonstrably works in this process (two different members were
  caught), so silence is not an artifact of local symbol binding.
- `sltDateTimeStatusUpdated` was **never called**: there is no
  `step=status_updated_entry` line at all. The provider never receives a DateTime
  status update in this lane, even though the mock's own D-Bus `GetDateTimeStatus`
  answered `value=1` before the HMI started (layout19).
- The client-valid byte (`this+0x45`) is **0** right after the reconnect slot, and
  the availability byte (`this+0x44`) is 0. With availability 0 the QML binding
  `visible: timeGroup.isTimeAvalaible` keeps every label hidden, which is exactly
  what the item tree shows: `Label_QMLTYPE_7` 70x85 / 33x49 / 320x85, all vis=0.

## What this rules in

The mock's D-Bus status call is not the channel the provider listens on. The
provider's availability follows a different path: `sgnTimeAvailabilityChanged`
was emitted once (so something recomputed availability), but with the client-valid
byte still 0 the recomputation concluded "not available". The missing piece is the
writer of the TimeGroup DateTime client state, not the HMI's visibility binding.

## Next probe

Find what is supposed to call `sltDateTimeStatusUpdated` (the plugin's own
DateTime client / broker path) and why it never runs in this lane: log the
plugin's client construction and its subscribe/connect result.
