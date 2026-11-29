# probe-a4 — NO-CLAIM (booted; the probe read the wrong console and timed out)

2026-11-29, slot 3, `--alternative A`, `NAC_RT_SMP=1`, port 5755.

The lane booted again (`guest confirmed the entry (NAC_ROOTFS_OK)`, attempt
1/3). The probe ran the full 900 s window and stopped on its own timeout
without a verdict. Cause, found afterwards: the probe polled its *evidence*
file (`<evidence>/console.log`), but qemu_rt3 writes the guest console to its
private run directory; the evidence file only ever holds qemu_rt3's six
startup lines ("Console: …", "QMP: …", …). So the verdict-matching fix from
probe-a3 never had any console text to match.

Not concluded: nothing about the master stall. The dump/markers that a real
boot produces were never copied into evidence either.

Fixes: the probe now polls the run dir's guest console and copies it to
`<evidence>/guest-console.log` (the evidence of record). Contract test added.
`vehicle_tested=false`, `installable=false`.
