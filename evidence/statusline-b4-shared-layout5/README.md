# B4 layout5 — clock daemon masked: NO_CLAIM, and the failure mode changed

Command (240 s bound, unchanged except one var):

```sh
NAC_RT_DATETIME_DAEMON=0 NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 \
  NAC_RT_STATUSBAR_SHARED_LAYOUT=1 NAC_RT_STATUSBAR_COLUMNS=1 \
  sh tools/qemu_gate.sh python3 tools/stock_full_boot.py --with-display \
  --timeout 2400 --frame-wait 240 --evidence evidence/statusline-b4-shared-layout5
```

## Result

G3 NO_CLAIM. No attach, no group rows, `frames=0`, no PNG.

- Staging still correct: the three external plugins `staged=1`,
  `NAC_FULLOS_HMI_ASSETS_GROUPS=whd-columns`.
- `date-and-time.service` was genuinely masked: unit `inactive/dead`, process
  `pid=0`, and `com.contiautomotive.InfrastructureServices.DateAndTime=0`.
- The clock flood did NOT stop: 4,123 `Time has been changed` lines
  (layout2/3/4: 4,254 / 4,270 / 4,350). The stock clock daemon is therefore not
  the writer of that flood.
- The HMI failure mode changed. Without the mask it exits 1 silently; with the
  mask it aborts:

  ```
  Exception: Crash in HMIInternalAppl<2262>, thread 2262, signal 6,
             pc 35039c6c, lr 35ce1b98
  Exception: Report written to /tmp/crash_reports/tmp/crash.HMIInternalAppl-6.00h11m53s390-full.tar
  ```

  So the stock clock daemon is a dependency the HMI cannot start without: masking
  it converts "start refused" into SIGABRT. The mask is a probe, not a fix.

## Why pc/lr cannot be resolved from that report

`/usr/bin/exceptionh.sh` packages `core.lz4` plus `AdditionalInfo.tar.gz`, and
AdditionalInfo holds pstree/systemctl/dmesg/cgroup etc. but no `/proc/PID/maps`
and no backtrace. ASLR is active (the same HMI abort shows different pc values
across runs: 34f9eb9c, 34f59910, 35039c6c, ...), so a printed pc cannot be tied
to a module after the fact.

Fix for the next run: `bc12f56` adds `NAC_RT_HMI_MAPS=1`, which makes the HMI
preload print its own `/proc/self/maps` to stderr (the serial console) with a
`NAC_HMI_MAPS pid=… <line>` marker and a counted `NAC_HMI_MAPS_END`. With that
table, `pc - base` gives the offset in the owning module, and the module can be
disassembled from the read-only firmware tree.

## Comparison with the known-good run

`evidence/w6-stock-stable3` is the last stock run where the HMI unit stayed
active and the stream produced non-black 1920x720 frames. It has no HMI crash and
457 `Time has been changed` lines. It ran without any B4 flag.

Every B4 run so far (layout2..5) has `NAC_RT_STATUSBAR_COLUMNS=1`, i.e. the
ClimateApplication, PhoneApplication and HMINavStatusLineExtension group plugins
are bind-mounted into `/usr/lib/ovip/GroupsPlugins`. Nothing has yet run the
shared layout with only the internal clock/temperature provider. That is the
cheapest isolation step: the same bounded command without
`NAC_RT_STATUSBAR_COLUMNS=1`.

## Next experiments, in order

1. Shared layout, `NAC_RT_STATUSBAR_COLUMNS` unset (internal-only plugins) plus
   `NAC_RT_HMI_MAPS=1`. If the HMI stays up, the external group plugins are the
   cause of the exit 1 and the clock/temperature work continues on the internal
   provider alone.
2. If the HMI still exits 1, the maps table from that run plus a second run with
   the mask off gives both failure modes with resolvable addresses.
3. Only then revisit the flood: it survives masking the clock daemon and
   survives `NAC_MOCK_VEHICLE_CLOCK=0` (4,171 lines in layout4-nokick), so the
   writer is a client that re-writes the clock from the mock's 2 s sensor
   notify, not the daemon or the one-shot kick.
