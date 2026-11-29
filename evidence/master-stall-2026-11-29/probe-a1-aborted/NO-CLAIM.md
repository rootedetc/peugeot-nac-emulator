# probe-a1 (was probe-a) — NO-CLAIM: the lane never started (no QEMU boot)

2026-11-29, slot-2 grant, `--alternative A`, `NAC_RT_SMP=1`.

`console.log` holds one line:

    [Errno 2] No such file or directory: '<tmp>/run/console.log'

Cause (found offline afterwards): `qemu_rt3.py` sets the child QEMU's `TMPDIR`
to `--run-dir`; the probe had created that directory itself but not the
console file, and `qemu_rt3` then failed before QEMU started. Nothing about the
master stall is concluded. `vehicle_tested=false`, `installable=false`.
