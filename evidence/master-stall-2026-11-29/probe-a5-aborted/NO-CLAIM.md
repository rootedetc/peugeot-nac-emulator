# probe-a5 — NO-CLAIM (boot attempt on slot 1, QEMU died early, probe crashed saving it)

2026-11-29, slot 1, `--alternative A`, `NAC_RT_SMP=1`, port 5555, tree =
main `d8f5827` + probe.

| fact | value |
|---|---|
| did it boot? | no guest markers; `lane-stdout.log` ends at `waiting for initramfs shell` then `[Errno 32] Broken pipe` |
| stop line | QEMU exited by itself before the guest entry |
| verdict | none |
| dump | none |

Two defects, both in the probe, not in the lane:
1. the early-abort path read `<evidence>/console.log`, which no longer exists
   (qemu_rt3's output goes to `lane-stdout.log`), so the probe raised
   `FileNotFoundError` instead of writing a record (this file is that record);
2. no `qemu-stderr.log` was captured, so QEMU's own reason for exiting is not
   in evidence. The next boot captures it via `_quote_qemu_error`, which now
   also runs for a lane that dies later than 90 s.

Nothing about the master stall is concluded. `vehicle_tested=false`,
`installable=false`.
