# sbx-b3diag — B3 status-line readout attempt on the sandbox (2026-11-30)

`vehicle_tested=false`, `installable=false`. One gate slot (slot 1), QEMU
10.0.13 private prefix, `snapshot=on`, diagnostic combined lane, SMP=2,
`NAC_RT_HMI_TAIL=1`, probes on: `NAC_RT_TIMEGROUP_PROBE=1 NAC_RT_ITEM_TREE=1
NAC_RT_MOCK_VERBOSE=1 NAC_MOCK_VEHICLE_SIGNALS=736=9`. Command:
`run_b3.sh` (committed here). Boot reached `NAC_RT_COMBINED_CAROUSEL_READY`;
run stopped by the operator after the dumps; gate released, no QEMU left.

## Observed (verbatim markers in `console.log`)

- Mock vehicle owns the sensor bus and emits the full signal set on
  `com.contiautomotive.carinfo`: `SystemTimeUpdated`, `TimeFormatUpdated`,
  `DisplayTypeUpdated`, `DateTimeStatusUpdated` (the latter twice, in the
  server-start burst) — `NAC_MOCK_CARINFO_SIGNAL member=...` lines.
- The lane started the REAL CarInfo (`NAC_RT_SIDEBAR_SERVICES_STARTED ...
  carinfo=1`, pid file 636), but `pidof CarInfo` is empty later and
  `/tmp/nac-hmi-carinfo.log` is **0 bytes** — the real CarInfo exits silently
  at startup on this host; the mock owns the bus name instead
  (`:1.946` in ListNames). No `CarInfo: emit signal ... format:` lines exist.
- HMI side: `/tmp/nac-combined-hmi.log` (1,073,279 B) contains
  `NAC_RT_TIMEGROUP_PROBE step=availability_signal self=0x28c8578` and **no**
  `TimeGroup::sltDisplayTypeUpdated` / `DateTimeService: onDisplayTypeUpdated`
  / `onDateTimeStatusUpdated` / `status_updated` lines — the HMI's DateTime
  slot path does not log in this lane even though the bus carries the signals.
- The `NAC_MOCK_VEHICLE_SIGNALS=736=9` override did not produce any
  `format: 9` line anywhere (because the real CarInfo that would translate id
  736 into `DisplayTypeUpdate with format: 9` is not running).

## Conclusion / no-claim

B3's discriminator (does a changed value on id 736 reach the HMI as
`DisplayTypeUpdate with format: 9`; which ids the real CarInfo `registerFor`s)
needs the **real CarInfo alive**, which needs the stock lane (or a host where
stock Qt binaries survive startup — the owner Mac). On this sandbox the real
CarInfo dies at startup exactly like the master blocks (B8 class): stock
processes that initialise late don't survive here. The ready-to-run command
with the `736=9` override is `run_b3.sh`; on a healthy host also set
`NAC_RT_NSC_DELAY`/sidebar env per `notes/statusline-fleet-layout25` and grep
the console for `format:`, `processBsiDateTime`, `DateTimeStatusUpdated`,
`TimeGroup::slt*`.
