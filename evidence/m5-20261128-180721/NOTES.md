# ABORTED, accidental boot — do not cite as evidence

**Lane:** CarPlay display profiles (T-CARPLAY-7/8). **When:** 2026-11-28 18:07–18:09.

This directory is the artifact of a **mistaken command**, not a planned run.

- What happened: the lane needed only the *image build* step of
  `tools/stock_full_boot.py` and ran it with no `--inventory`/`--check` flag.
  `main()` treats a flagless invocation as "build **and boot**", so it
  re-exec'd under `tools/qemu_gate.sh`, acquired the gate and started
  `qemu-system-arm`.
- Containment: the process was killed ~90 s later
  (`qemu-stderr.log`: `terminating on signal 15`). No QEMU was left running,
  the gate lock was released (`/tmp/nac-qemu-gate.lock` absent), and no
  second QEMU was started while this one ran.
- Timing: the lead had **not** released the emulator gate for this lane. This
  boot must not be used for any claim. `console.log` stops in early userspace
  and has no `NAC_FULLOS_*` markers.
- Consequence for the lane: all image/behaviour checks were re-done offline
  (`--check`, direct `build_image()` calls, cpio inspection).
