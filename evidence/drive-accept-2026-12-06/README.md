# Drive per-app acceptance — 2026-12-06

Target: Drive tile end-to-end on the AFW-native startup baseline
(`NAC_RT_AFW_NATIVE=1`, shim `d0245bdd…`), light guest (`512M`, `SMP=1`) on its
own gate slot, one boot.

| Run | Result | What it is |
|---|---|---|
| `run1-preflight/` | **pre-boot NO-CLAIM** | The gated command acquired slot 9 but `run_visible_emu` refused to start QEMU: the realistic `NAC_MOCK_VEHICLE_SIGNALS` fixture made the guest entry line 1223 bytes (> ~1015). No guest code ran. Fixed by treating `NAC_MOCK_VEHICLE_*` as preamble diagnostics. |
| `run2/` | **NO-CLAIM** | The actual one-boot acceptance attempt. Real Drive frame (19,599 px, bridge/GL/stream provenance), realistic OBC fixture loaded and registered through the stock sensor peer, stock HOME broker reply `ok`, but content region has 0 nonblack pixels and the counted carousel requestShow stayed 1 → 1. See `run2/VERDICT.md`. |

The run script is `run-drive-e2e.sh`; pass `DRIVE_E2E_EV` to choose a fresh
evidence directory (the default no longer overwrites `run2`).

`vehicle_tested=false`, `installable=false`. QEMU `snapshot=on`; rootfs SHA-256
unchanged; no QEMU or slot lock left behind.
