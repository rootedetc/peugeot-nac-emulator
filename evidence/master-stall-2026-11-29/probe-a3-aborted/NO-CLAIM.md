# probe-a3 — NO-CLAIM (booted, but aborted by my own probe before any verdict)

2026-11-29, slot 3, `--alternative A`, `NAC_RT_SMP=1`, port 5755, merged main
`2042cd0` (multi-slot gate).

The lane started for real this time: the guest acknowledged the entry
(`guest confirmed the entry (NAC_ROOTFS_OK)`, attempt 1/3) and the private run
directory held `console.log`, `qmp.sock` and `extra.cmd`. The probe then
stopped the boot after ~2 minutes because its stop condition searched the
console for `NAC_MASTER_WAIT owned=1` / `NAC_MASTER_STALL_POINT`, strings that
also appear in the text of `hmi-start.sh` and of the probe's own scripts as
they are copied into the initrd and echoed/paged on the console.

No master verdict, no dump, no timings. Nothing about the stall is concluded.
Fix: the probe now stops only on a verdict line
(`NAC_MASTER_WAIT owned=[01] wait=<n>s attempt=` or
`NAC_MASTER_START_FAILED attempts=`), with a contract test.

`vehicle_tested=false`, `installable=false`.
