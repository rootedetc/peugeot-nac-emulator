# p0-stock-sbx1 — first stock-lane run in this cloud sandbox (Linux x86_64)

**Date:** 2026-11-28 (UTC) · **Host:** Debian 13, 5 vCPU / 5 GiB, no KVM, TCG
`thread=multi`, QEMU **10.0.13** hand-extracted from Debian .debs into
`~/.local/qemu` (no apt lists in this sandbox; see HANDOVER-DELTA).
**Lane:** `NAC_FULLOS_QUIET=1 NAC_RT_SMP=4 NAC_RT_NO_TABLET=1
NAC_RT_DBUS_TRACE=0 python3 tools/stock_full_boot.py --with-display
--timeout 2400 --evidence evidence/p0-stock-sbx1`

## Verdict — PARTIAL, explicitly NOT a P0 PASS (no-claim for stock-lane green)

- result: **PARTIAL**; report-done at 284 s; `failed units: 3`
  (`dlt.service`, `nac-broker.service`, `ovip-sys-hmi-uifwkappprocess.service`)
- `org.ovip.uifwk` owned=1, `org.ovip.uifwk.hmilc` owned=1, master running
  (pid 2118), `HMISystemApplication` running (pid 2933)
- **HMI stream never connected** (`NAC_RT_STREAM_CONNECTED` missing, 0 frames,
  NACF listener idle on 127.0.0.1:5555) → no PNG
- `HMIInternalApplication` (pid 2226) was aborted by a timed-out systemd job:
  console sequence
  `ovip-sys-hmi-uifwkappprocess.service operation timed out. Aborting with crashDump.`
  → `Exception: Occurred for PID 2226` → `wd_trigger@2226.service` →
  `FINAL_SIGABRT timed out. Terminating.` → `stopping timed out (2). Killing.`
  The abort was at guest monotonic **~908 s**, i.e. NOT our 3600 s
  `TimeoutStartSec` (the built image contains the `zz-nac-qemu.conf` drop-in
  with `TimeoutStartSec=3600s`; verified by unpacking
  `emulator-rt/images/rt-stock-full.cpio.gz`). The firing timer is suspected to
  be a stop/restart job (`TimeoutStopSec=600s`) or a stock unit timeout; which
  job timed out is unknown — sbx2 (verbose console) re-runs to identify it.
- The owner-Mac reference run `p0-stock-mac7` (QEMU 11.1.3, 10 vCPU) remains the
  only 0-failed-units PASS. Differences here: QEMU 10 vs 11, 5 vCPU host
  (4-vCPU guest) → roughly 2× slower guest than the Mac.

## Other observations

- `sem_cfg`/`sh` SIGABRT pair at boot = the dlt offline-config
  `timeout -t 15 -s SIGABRT /usr/bin/sem_cfg` chain (also present in mac7 —
  expected noise).
- `bluetooth.service` restart loop and 284× `Failed to enqueue OnFailure= job:
  Cannot assign requested address` appear only AFTER the report (post-noise;
  mac7 has neither — unexplained, recorded as unknown).
- Lots of `Time has been changed` stepping (~4162 lines) — date-and-time
  service; harmless but floods the console.

No firmware writes; snapshot=on; QEMU terminated at run end.
