# B3 push-vs-pull — status-line runs 2026-12-06 (W2 / `zeron/orch-status-d1`)

`vehicle_tested=false`, `installable=false`. Every run through
`sh tools/qemu_gate.sh`, `snapshot=on`, one guest at a time, `NAC_RT_STREAM_PARK=0`,
`NAC_RT_SMP=1`, no QEMU or slot lock left behind. Host class for all runs:
**`host_class=owner-mac qemu=11.1.4`** (Apple M5, macOS 27.0.1, Darwin arm64).

| Run | Slot | Stream | Verdict |
|---|---|---|---|
| `orch-status-d1-run1` | 2 | 5655 | **no-claim** — HMI probe/shared-layout env not baked into the image (host env only reaches the harness). Still showed `DATETIME_STATUS value=1` and `sltDisplayTypeUpdated(9)`. |
| `orch-status-d1-run2` | 2 | 5655 | **readout PASS, pixels no-claim** — all four TimeGroup slots enter; every post-slot `avail=0 valid=0`; CarInfo status 1; no bright clock/temp pixels. |
| `orch-status-d1-run3` | 3 | 5755 | **replication of run2 on a different slot** — same result, exact counts below. |

## Common command (run3; run2 differs only by slot/port 2/5655)

```sh
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=3 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_FULLOS_QUIET=1 NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_B4=1 \
NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1 NAC_RT_MOCK_VERBOSE=1 \
NAC_MOCK_VEHICLE_ECHO=736=9 NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_GETS=1 \
NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS=60000 NAC_MOCK_CLOCK_STATUS_PULSE_MS=6000 \
NAC_MOCK_CLOCK_STATUS_PULSE_MAX=6 NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS=60000 \
NAC_MOCK_CLOCK_STATUS_PULSE_ID=737 \
sh tools/qemu_gate.sh python3 -u tools/stock_full_boot.py --with-display --skip-build \
  --stream-port 5755 --timeout 2400 --frame-wait 240 \
  --evidence evidence/statusline-2026-12-06/orch-status-d1-run3
```

`NAC_MOCK_BSI_CLOCK` is deliberately **unset**: the 7-byte packed frame is the
shape CarInfo parses, but the shipped per-id dispatch passes only byte 0 of the
payload to each clock handler, so the packed frame is the wrong *delivery*. The
one-byte-per-id path is the valid one (year 26, month 11, day 24, hour 12,
minute 11).

## 1. Push channel: all four signals reach TimeGroup (run3, `console.log`)

Entry/exit counts (probe in `emulator-rt/guest-src/nac_hmi_trace.h`):

| slot | entries | exits after the real slot |
|---|---:|---|
| `sltSystemTimeChanged` (SystemTimeUpdated) | 926 | 926 × `avail=0 valid=0` |
| `sltTimeFormatReceived` (TimeFormatUpdated) | 453 × `fmt=0` | 453 × `avail=0 valid=0` |
| `sltDisplayTypeUpdated` (DisplayTypeUpdated) | 453 × `value=9` | 453 × `avail=0 valid=0` |
| `sltDateTimeStatusUpdated` (DateTimeStatusUpdated) | 9 (5 × `status=1`, 4 × `status=3`) | 9 × `avail=0 valid=0` |

Verbatim first occurrences:

```
NAC_RT_TIMEGROUP_PROBE step=time_format_entry fmt=0 self=0x16e79d0
NAC_RT_TIMEGROUP_PROBE step=time_format_exit self=0x16e79d0 avail=0 valid=0
NAC_RT_TIMEGROUP_PROBE step=system_time_entry self=0x16e79d0
NAC_RT_TIMEGROUP_PROBE step=system_time_exit self=0x16e79d0 avail=0 valid=0
NAC_RT_TIMEGROUP_PROBE step=display_type_entry value=9 self=0x16e79d0
NAC_RT_TIMEGROUP_PROBE step=display_type_exit self=0x16e79d0 avail=0 valid=0
NAC_RT_TIMEGROUP_PROBE step=status_updated_entry status=1 self=0x16e79d0
NAC_RT_TIMEGROUP_PROBE step=status_updated_exit self=0x16e79d0 avail=0 valid=0
```

The id-736 echo and the resulting CarInfo emission:

```
NAC_MOCK_VEHICLE_ECHO_FIRE id=736 value=9 clients=1
CarInfo: emit signal DisplayTypeUpdate with format: 9
void TimeGroup::sltDisplayTypeUpdated(afw::datetime::EDisplayType) 9
```

`SetTime` / status (the 5-byte-frame poisoning is gone):

```
NAC_MOCK_STATUSLINE_CLOCK_SET y=2026-11-24 12:11:26 ok=1
NAC_MOCK_STATUSLINE_DATETIME_STATUS value=1        (7/7 reads = 1 in run3)
```

Bounded post-subscribe status transitions (mock sensor input, real CarInfo emit):

```
NAC_MOCK_CLOCK_STATUS_PULSE phase=invalid n=1 id=737 value=127
NAC_MOCK_CLOCK_STATUS_PULSE phase=valid n=1 id=737
... n=2..6 ...
```

## 2. Pull path: getTime runs, but availability is gated

Every `slt*` slot calls `TimeGroup::getTime` (`0x79fc`), which pulls
`IDateTimeService` getters and `ASN_getDateTime`. In both run2 and run3 the
**post-slot bytes are `avail=0 valid=0` even when the entry status is 1**.

* `avail` = `this[0x44]` = `(getDisplayTypeFormat() != 1)` (vptr `+0x50` →
  vtable `+0x58`).
* `valid` = `this[0x45]` = time availability. `getTime` starts it at 1 and then
  overwrites it with the `IInternalApp` getter at vptr `+0x5c` (vtable `+0x64`).

Offline identification of that getter (`libHmiAfwkService.so.1.0.0`,
`_ZTVN5uifwk15InternalAppImplE` @ `0x3770e680`):

```
vtable +0x64 -> _ZNK5uifwk15InternalAppImpl14isDateTimeDispEv  @ 0x376f0fa8
```

`InternalAppImpl::isDateTimeDisp()` reads a settings/shared-memory value
(`QSettings`-style get + int conversion), i.e. the master's date-time-display
flag is not set in this lane. **This, not the D-Bus signal plane, is what keeps
the clock hidden.** Status 0 would also zero availability; status is 1 here, so
the gate is `isDateTimeDisp() == 0`.

## 3. Pixels: no-claim

`statusbar-capture.json` in run2/run3:

```json
{"g3": "NO_CLAIM", "reason": "missing visible clock or temperature group on the shared window", "seq": null}
```

Direct measurement of every captured 1920x720 PNG (luma ≥ 150, clock band
1600..1920×0..90, temperature band 0..320×0..90): **0 bright pixels in both
bands for every frame** (run1/run2/run3). The frames are real shipped-UI
carousel frames; the status-bar art is not composited and the labels are not
painted.

Marker ordering that produces the harness reason (run3):

```
NAC_RT_STATUSBAR_SHARED_LAYOUT window=0xd7b680 carousel_x=320 ...
NAC_RT_GROUP side=LW ... item_vis=1 ... item_window=0xd7b680 loader_window=0xd7b680 item_pos=35,0 in_frame=1
NAC_RT_GROUP side=RW ... item_vis=1 ... item_window=0xd7b680 loader_window=0xd7b680 item_pos=50,-5 in_frame=0
# at the frame-time dump the reparented items report window=(nil):
NAC_RT_GROUP side=LW ... item_window=(nil) loader_window=(nil) ...
NAC_RT_GROUP side=RW ... item_window=(nil) loader_window=(nil) ...
NAC_RT_STATUSBAR_FRAME seq=5 window=0xd7b680 size=1920x720 swap=0
```

So the reparented sidebar items are detached from any QQuickWindow at render
time (the D1 window/attach issue); `in_frame=1` holds for the temperature item
geometry (`35,0`) but not for the clock item (`50,-5`, clipped by the shipped
layout).

## 4. Next discriminating observation

1. **Availability flag (offline then one run):** resolve the settings key behind
   `InternalAppImpl::isDateTimeDisp()` (`0x376f0fa8`) and set it through the
   real persistence/master path (or the stock `sgnDateTimeDispChanged` chain).
   Then `display_type_exit` must show `valid=1`.
2. **Sidebar pixels:** with availability 1, capture the sidebar QQuickWindows
   with the documented safe grab (`NAC_RT_GRAB_STATUSLINE=1`,
   `hmi_grab_statusbars()` at the event-loop hook) so the clock/temperature
   labels can be composited at factory positions; only then can the frame
   satisfy `item_vis=1 in_frame=1` + non-black clock/temp text.

Neither is a D-Bus-signal problem: the push plane and the `getTime` pull
trigger are proven; the remaining gate is the status-line availability state and
the cross-window presentation.
