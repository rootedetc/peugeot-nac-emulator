# Status line — why CarInfo never emits DateTimeStatusUpdated (offline, 2026-11-29)

Scope: `/usr/bin/CarInfo`, `/usr/lib/ovip/GroupsPlugins/libInternalApplicationGroupPlugin.so`,
`/usr/lib/ovip/AppFwk/Domains/libAfwDateTimeService.so`, mock vehicle. Offline RE only;
every runtime claim in this note is still `no-claim` until a gated run shows it.

## 1. CarInfo: the sender side is complete, its input is not

The DateTime adaptor table (`.data.rel.ro` 0x42224, output of the GDBus-Common codegen for
`src/generated/DateTimeDBusAutogen.c`) declares the signal

```
com.contiautomotive.carinfo.DateTime.DateTimeStatusUpdated   ("y")
interface_data: date-time-status-updated / datetimestatusupdated / "y"
```

and the emit path is `/usr/bin/CarInfo` `CarInfo: emit signal DateTimeStatusUpdated:` with the
fallbacks `CarInfo: error emit signal DateTimeStatusUpdated, cause: ` and
`CarInfo: emitDateTimeStatusUpdated() - mpConnection is null` (`.rodata` 0x36445/0x36483/0x364b1).
**Nothing is missing on the provider's output side.** What is missing upstream is the *input*
that triggers `emitDateTimeStatusUpdated`.

The inputs are the sensor-framework listener (`SensorProxy`), whose log strings are the switch:

```
SensorProxy: processBsiTimeFormat received:
SensorProxy: processBsiDisplayType received:
SensorProxy: processBsiDateTimeStatus updates -->status=
-->DateTime status changed: old=      /  -->new=
-->SIG_ID_ANNEE_HORLOGE_REP value is valid
-->SIG_ID_MOIS_HORLOGE_REP value is valid
-->SIG_ID_JOUR_HORLOGE_REP value is valid
-->SIG_ID_HEURE_HORLOGE_REP value is valid
-->SIG_ID_MINUTE_HORLOGE_REP value is valid
-->nBSITimestamp, nSysTimestamp, nDelta:
```

Read together: the date/time sensor ids are `SIG_ID_{ANNEE,MOIS,JOUR,HEURE,MINUTE}_HORLOGE_REP`
(year, month, day, hour, minute of the BSI clock), and the status signal is whatever
`processBsiDateTimeStatus` consumes — it is **not** any of the five clock ids.

## 2. The five clock ids ARE delivered (evidence, not inference)

`evidence/*/console.txt` (carplay-stock-mac1, m5-* runs) contain the balanced exchange:

```
CarInfo: emit signal DisplayTypeUpdate with format: 0
DateTimeService: onDisplayTypeUpdated with value: 0
void TimeGroup::sltDisplayTypeUpdated(afw::datetime::EDisplayType) 0
DateTimeService: onDisplayTypeUpdated with value: 0
void CTimeHandler::sltDisplayTypeUpdated(afw::datetime::EDisplayType)
```

That value comes from the **same** `(iiay)` sensor stream as the clock: `signal_value()`
already encodes how it is chosen (a bare byte), not a timestamp. So the sensor plane does reach
CarInfo and does reach the HMI; the only thing the mock never supplies is the **status** id.

By contrast `DateTimeStatusUpdated` never appears in any console log (layout19/20/21/22b all
show only `DisplayTypeUpdate`). `CarInfo - completeDateTimeSettings with values:` also never
appears, and `NAC_MOCK_STATUSLINE_CLOCK_SET ... ok=0 error=org.freedesktop.DBus.Error.InvalidArgs`
(layout22b `statusbar-markers.txt:5`) says the mock's `SetTime` payload is rejected before the
handler runs.

## 2b. The historical gap is sharper than "status missing": the whole BSI date/time path never ran

`tools/statusline_clock_readout.py` (added with this note) reads the causal chain out of any
run's `console.log`. On the last full run (`evidence/statusline-b4-layout19-carinfo-gate`,
which DID have CarInfo owned and `GetDateTimeStatus value=1`):

| marker | line |
|---|---|
| `NAC_MOCK_VEHICLE_REGISTER n=1 ids=404` | 760 |
| `NAC_MOCK_STATUSLINE_CLOCK_SET … ok=0` | 572 |
| `DateTimeService: onDisplayTypeUpdated with value: 0` | 4336 |
| `void TimeGroup::sltDisplayTypeUpdated(...)` | 4337 |
| `CarInfo - setDateTime, BSI info:` | **absent** |
| `SensorProxy: processBsiDateTime with values:` | **absent** |
| `-->SIG_ID_*_HORLOGE_REP value is valid` | **absent** |
| `-->DateTime status changed: old=` | **absent** |
| `CarInfo: emit signal DateTimeStatusUpdated:` | **absent** |

So CarInfo's single-byte path works (DisplayType via id 736 → the HMI's TimeGroup literally
receives and logs it) and its **frame** path never executed. `processBsiDateTime` is the only
consumer of `nBSITimestamp`; without it there is no `pCurrentDateTime`, and
`processBsiDateTimeStatus` (whose own strings compare `old=/new=` and need a current value) has
nothing to compare — which is exactly the observed "status never changes". The mock has always
sent one byte per id, which is the wrong shape for a frame.

That makes the layout26 change a **falsifiable** test rather than a guess: if CarInfo accepts the
packed 5-byte frame, the console must show `processBsiDateTime with values:` and
`SIG_ID_*_HORLOGE_REP value is valid`; if it does not, the shape or the id set is wrong and the
next step is to read the ids CarInfo actually registers instead of trusting the default set.

## 3. Status id is NOT derivable offline — and must not be guessed

Nothing in the offline set publishes the `ESignalId` enum value:

* CarInfo has no `SIG_ID_*` name→number table (only the strings above; the numeric switch is not
  in the stripped `.text` reachable from `strref`-style scanning).
* `libAfwDateTimeService.so` (the QSF client the HMI uses) exposes DateTimeStatusUpdated as a
  **Qt signal** (`CDateTimeProxy::DateTimeStatusUpdated(unsigned char)`, slot
  `CDateTimeServiceImpl::onDateTimeStatusUpdated`), i.e. it is fed by the D-Bus signal, not by a
  sensor id. Its own log string `DateTimeService: onDateTimeStatusUpdated with value:` is the
  guest-side witness we can grep for.
* `libInternalApplicationGroupPlugin.so` `TimeGroup::sltDateTimeStatusUpdated(EStatus)` likewise
  only consumes the D-Bus signal.

So the next discriminator is **runtime**, not static: which ids does the real CarInfo
`registerFor` ask for, and does CarInfo's `SensorProxy` accept a status byte? The mock already
prints `NAC_MOCK_VEHICLE_REGISTER n=… ids=…` for every registration, and
`NAC_MOCK_VEHICLE_SIGNALS="<id>=<value>"` overrides any id. That gives a sweep without guessing:
override every candidate to a non-zero byte, and watch for `CarInfo: emit signal
DateTimeStatusUpdated:` / `DateTimeService: onDateTimeStatusUpdated with value:` on the console.

## 4. Second, independent gap: the DateTimeService instance is created late

In `libAfwDateTimeService.so` the service instance is created **on demand** by
`CDateTimePlugin::createInstance` (new CDateTimeServiceImpl after the interface-name compare),
not in the plugin constructor. `CDateTimeServiceImpl`'s constructor (0x9ed4) is where
`m_pProxy = new CDateTimeProxy(...)` (0xa448), the `IMPORT` marshallers and the *business signal*
connections (`connectImpl` at 0xa714/0xa7ac/0xa844) are wired. The object at `this+0x8` is that
proxy, and `this+0x2c` stores the last status.

Consequence to verify at runtime: if the HMI's TimeGroup reconnects to `IDateTimeService`
**before** the first client forces the plugin instance to exist, the signal source has no
listeners, and nothing re-runs `TimeGroup::sltReconnectToDateTimeService` because the QSF
`serviceAdded` edge already fired. The enabling witness is the existing
`DateTimeService: onDisplayTypeUpdated` cadence: if it is absent around the TimeGroup reconnect
(`NAC_RT_TIMEGROUP_PROBE step=reconnect_entry`) and present later, ordering is the gap; if it is
present from the start, the sender (CarInfo) is the gap.

## 5. Mock changes landed with this note (host-side only, guest input plane)

`emulator-rt/guest-src/nac_mock_vehicle.c`:

* `NAC_MOCK_VEHICLE_SIGNALS` and `setSignals` can carry **multi-byte** payloads (already legal in
  `(iiay)`; `store_signal_list` kept only byte 0).
* `signal_value_ex(id, buf, max)` builds the 5-byte BSI clock minute payload and, for ids named
  in `NAC_MOCK_BSI_CLOCK_IDS` (default `735,737,738,739,740`), returns it all at once — the
  plausible encoding for `nBSITimestamp` frames.
* nothing about the semantics is asserted: the ids are a **default hypothesis**, configurable,
  and the run's own logs decide.

Next runtime step (§4 ordering + §3 sweep) is in the fleet report, not here.

## 6. The probe that decides it (one bounded run)

Two independent questions, both answered by markers that already exist or that this change adds:

1. **Sender**: does CarInfo accept a status byte? The mock logs every registration
   (`NAC_MOCK_VEHICLE_REGISTER n=… ids=…`); the ids CarInfo asks for are the ground truth for
   the `SIG_ID_*` set. Then `NAC_MOCK_VEHICLE_SIGNALS` writes a non-zero byte to candidates and
   the console answers with `CarInfo: emit signal DateTimeStatusUpdated:` /
   `DateTimeService: onDateTimeStatusUpdated with value:`.
2. **Ordering**: is `DateTimeService: onDisplayTypeUpdated` already flowing when
   `NAC_RT_TIMEGROUP_PROBE step=reconnect_entry` fires? If yes, the client exists and the gap is
   the sender; if the first instance-creation/signal traffic comes later, the gap is that
   `TimeGroup` connected before any `CDateTimeServiceImpl` existed.

Marker set the run must contain (grep targets): `NAC_MOCK_VEHICLE_REGISTER`,
`NAC_MOCK_BSI_CLOCK`, `CarInfo: emit signal DateTimeStatusUpdated`,
`DateTimeService: onDateTimeStatusUpdated`, `TimeGroup::sltDateTimeStatusUpdated`,
`NAC_RT_TIMEGROUP_PROBE step=status_updated_entry … avail=1 valid=1`,
`NAC_RT_GROUP side=RW … item_vis=1` and a legible HH:MM in the frame.
