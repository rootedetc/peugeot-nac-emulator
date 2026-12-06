# run1 — pre-boot tooling abort (NO-CLAIM)

The gated command acquired slot 9, but `run_visible_emu` refused to start QEMU:
the guest entry line was 1223 bytes, over the serial shell's ~1015-byte input
buffer. No QEMU process was started and no guest code ran.

Cause: `NAC_MOCK_VEHICLE_SIGNALS` (the realistic OBC fixture) was forwarded on
the entry line instead of the diagnostic preamble. Fix: add
`NAC_MOCK_VEHICLE_` to `tools/qemu_rt3.py` `DIAG_ENV_PREFIXES`; the next run is
the actual acceptance attempt. No verdict is claimed here.
