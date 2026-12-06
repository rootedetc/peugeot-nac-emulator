# DateTimeDisp fixture runtime — partial, no pixel claim

On 2026-12-06, owner Mac, QEMU 11.1.4, slot 2, `NAC_RT_SMP=1`,
`NAC_RT_STREAM_PARK=0`. Runtime branch `zeron/orch-status-fidelity-terra`
`8c3bfc3`; diagnostic image SHA-256
`42335fdc187eee84546f4dbd53d9a5dbea01294211b225150c24e39ceb97b2a4`.

The stock-lane fixture staged the RCT (`copies=15`), observed the persistence
service name (`owned=1`), and recorded:

```
NAC_PCL_SEED_INIT app=ovip-sys-hmi-uifwkmasterprocess rc=0
NAC_PCL_SEED_WRITE ... len=1 rc=1 ok
NAC_PCL_SEED_READ key=ERG_DSN_BTEL_DATE_TIME_DISP_000 len=1 hex=01
NAC_PCL_SEED_DONE ... ok=1 fail=0
NAC_DATETIMEDISP_DONE ok=1 ...
```

These are the **seeder's** write/readback, not proof the master consumed the
value or that clock pixels were painted. The run reported
`NAC_RT_TIMEGROUP_PROBE ... avail=0 valid=0`, failed
`ovip-sys-hmi-uifwkappprocess.service`, and
`statusbar-capture.json` = `NO_CLAIM`, reason `statusbar-frame-timeout`.
The guest also reported a Data automount setup failure and clock mock
`ServiceUnknown`/`NoReply`. No readable clock/temperature or zero-failed-unit
acceptance is claimed. Next: determine why the master/HMI does not consume the
seed and why the HMI unit fails, then re-run with a complete shared-window
capture. `vehicle_tested=false`; `installable=false`.
