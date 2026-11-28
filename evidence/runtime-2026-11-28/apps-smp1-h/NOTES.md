# apps-smp1-h — NO-CLAIM (killed stall)

2026-11-28. This run was an Apps acceptance attempt with the full fixture set
and `NAC_RT_LUC_PROBE=1` (not silent). It stalled before the HMI started:
console showed `NAC_MOCK_PIDS t=160s master=840 hmi=none` with no
`NAC_RT_COMBINED_CAROUSEL_READY`, so the run was killed and the gate released.

Cause under test: the LUC probe's large log dumps flood the 115200 UART and
starve HMI start on TCG. The follow-up run uses the new
`NAC_RT_LUC_PROBE_SILENT=1`, which keeps the same read-only lifecycle calls but
writes the dumps to `/tmp/nac-luc-probe.log`.

No tile was launched, no frame was captured, and this directory is not
evidence of an app or HOME result. `vehicle_tested=false`, `installable=false`.
