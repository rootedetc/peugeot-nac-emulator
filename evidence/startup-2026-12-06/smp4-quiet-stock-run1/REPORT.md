# startup-2026-12-06 / smp4-quiet-stock-run1 — NO-CLAIM

**Lane:** `zeron/orch-spec-startup-b` · **commit:** `4716761` ·
**date:** 2026-12-06 18:49–18:54 local · **host:** owner Mac, arm64, macOS
27.0.1, 10 vCPU / 24 GiB, QEMU 11.1.4 · **honesty:** `vehicle_tested=false`,
`installable=false`, `installability_verified=false`. No firmware, NAND/eMMC or
SWL bytes were written; the SD rootfs was opened `snapshot=on`.

## Verdict

**NO-CLAIM for a stock-lane PASS.** The variant did run gated, and it *did*
capture master ownership (`org.ovip.uifwk` owned, `UIFwkMasterProcess` alive,
master unit active/running). It did **not** produce a usable stock boot:

- `ovip-sys-hmi-uifwkappprocess.service` failed (`status=134`, SIGABRT in
  `libHMIUtils`), `HMIInternalApplication` is not running at report time, and
  `com.ovip.uifwk.internalApplicationService` is unowned;
- one failed unit (`node-startup-controller.service`), no non-black 1920×720
  frame, and both status bars unattached;
- the measured wall time (269 s) is not a clean timing result: it includes a
  120 s post-report frame wait, and the current tree's userspace signal logging
  added ~916 KB of serial output (≈ 80 s of wire time at 115200 8N1) that
  `NAC_RT_QUIET_KERNEL=1` cannot suppress.

The only affirmative capability claim is the narrow master-ownership fact. No
HMI, frame, stock-lane reliability, or speed claim follows.

## What ran

One gated stock-systemd boot, exactly one QEMU, slot 1:

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 \
NAC_RT_SMP=4 NAC_RT_QUIET_KERNEL=1 NAC_RT_STREAM_PARK=0 \
sh tools/qemu_gate.sh python3 -u tools/stock_full_boot.py \
  --with-display --timeout 2400 --skip-build \
  --evidence evidence/startup-2026-12-06/smp4-quiet-stock-run1
```

- Gate: `qemu-gate: acquired slot 1 (pid 32968)`; no queue wait was printed.
- QEMU argv (`qemu-argv.txt`): `-smp 4`, `-m 1G`, rootfs
  `snapshot=on`, no `ignore_loglevel` in `-append` — the quiet-kernel knob did
  reach QEMU. `NAC_FULLOS_QUIET` was unset.
- Image: `emulator-rt/images/rt-stock-full.cpio.gz`, 50,143,828 B, sha256
  `649560738bed0f2df91e511c9a748c4c6d9f9ff2aa8e417d65adfc0f3cea8a21`
  (display=1, built from this commit). Firmware inputs: zImage
  `6b20aa70…c852`, rootfs-sd.img `6c83c8b1…387d`, board-rt.dtb
  `805fa06a…7c52`.
- Co-tenancy: another QEMU (`orch-spec-home-a`, `-smp 1`, diagnostic lane) and
  a sibling host test suite were active during part of the run. Timing is not
  a quiet-host measurement.

## Master ownership (PASS on this narrow point)

Exact lines from `console.log` / `markers.json`:

```
NAC_FULLOS_BROKER_MASTER owner=1 wait=2s
NAC_FULLOS_NAME name=org.ovip.uifwk owner=1
NAC_FULLOS_PROC pattern=UIFwkMasterProcess pid=2486 comm=UIFwkMasterProc
```

`units.tsv` records `ovip-sys-hmi-uifwkmasterprocess.service active=running`.
The broker's master wait was 2 s, the same as the SMP=1 baseline below. The
harness does not timestamp the master's wall-clock arrival. The master marker is
at byte 90,317 of `console.log`, so at 115200 8N1 at least ~7.8 s of serial
traffic had been emitted before it; that is a wire-time lower bound, not a
wall-clock boot measurement. The master name/process/unit are all live at
report time. No other wall-time claim is made for ownership.

## Timing

`summary.md` records `stopped: report-done after 269s`. That total includes the
harness's fixed `--frame-wait 120` because no non-black frame ever arrived:

- **measured total:** 269 s (QEMU start → report + 120 s frame wait)
- **report-done (derived):** ≈ 149 s (269 − 120; 1 s poll granularity)
- **master ownership wall time:** not timestamped by this harness

The derived 149 s is still slower than every SMP=1 stock-lane PASS below
(125–134 s total, frames included), and much slower than the prior SMP=4
`p0-stock-mac7` PASS (82 s total). Two caveats prevent a speed verdict:

1. The console is **1,309,988 B** (`console.txt` 1,286,667 B), versus
   189,049–199,015 B in the baselines. `NAC_MOCK_CARINFO_SIGNAL` alone is
   **9,272 lines / 915,765 B**; `Time has been changed` adds 4,450 lines /
   109,674 B. At 115200 8N1, 1.31 MB is ≈ 114 s of wire time; the baselines are
   ≈ 16–17 s.
2. Kernel output is only 640 lines / 44,660 B here versus 738 lines / 48,952 B
   in the SMP=1 `221017` console — a ~4.3 KB (≈ 0.4 s wire) difference on
   different trees. The quiet knob's target is negligible here, and no
   RCU-stall dump appears in either console; it is not the lever.

The 2026-11-29 unconditional CarInfo-signal watch in the vehicle mock
(`4ef9696`, `nac_mock_vehicle.c` `drain_conn`) is the dominant serial source.
It is userspace `stderr`, so dropping `ignore_loglevel` cannot remove it. This
is consistent with the separate offline `NAC_RT_QUIET_KERNEL` A/B note's
0 s expectation for kernel-only output, but it is a **new** userspace load the
note did not cover. The flood is a plausible contributor to HMI serial
starvation, but that mechanism is not proven here.

## Comparison with SMP=1 stock-lane baseline evidence

All are the same stock-systemd lane (`tools/stock_full_boot.py --with-display`),
historical owner-Mac runs (QEMU version not recorded in those summaries),
`-smp 1`, `ignore_loglevel` present, 0 failed units:

| run | SMP | result | stopped | failed units | master | HMI app |
|---|---:|---|---:|---:|---|---|
| `evidence/m5-20261126-221017` | 1 | PASS | 125 s | 0 | `org.ovip.uifwk=1`, pid 2100 | active/running; internal service=1 |
| `evidence/m5-20261126-212903` | 1 | PASS | 129 s | 0 | `org.ovip.uifwk=1`, pid 2122 | active/running; internal service=1 |
| `evidence/m5-20261126-212545` | 1 | PASS | 134 s | 0 | `org.ovip.uifwk=1`, pid 2206 | active/running; internal service=1 |
| `evidence/p0-stock-mac7` (context) | 4 | PASS | 82 s | 0 | `org.ovip.uifwk=1`, pid 2329 | active/running; internal service=1 |
| **this run** | **4** | **PARTIAL** | **269 s (≈149 s report +120 s wait)** | **1** | `org.ovip.uifwk=1`, pid 2486 | **failed, status=134**; internal service=0 |

Baseline frame/status-bar facts: `statusbar attach LW/RW True/True` and 2–4
non-black 1920×720 frames in each baseline. This run: `frames=1`,
`nonzero_bytes=0`, `nonblack_1920x720_ppm=null`, LW/RW `False/False`.

The SMP=1 baselines predate the 2026-11-29 mock signal watch, so their 125–134 s
totals and 189–199 KB consoles are not same-tree controls. `p0-stock-mac7`
also predates it and additionally used `NAC_FULLOS_QUIET=1`. This run is a
current-tree observation, not a controlled SMP A/B.

## Failures observed in this run

- **HMI app:** `NAC_FULLOS_HMI_UNIT prop=ExecStart … pid=3013 ; code=exited ;
  status=134`; unit `ovip-sys-hmi-uifwkappprocess.service` `failed/failed`.
  The console's abort backtrace names
  `/usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1[0x37552ecc]` and
  `[0x3755305c]`; the in-guest crash line was
  `NAC_RT_CRASH sig=6 pc=00000000 lr=00000000 … pc_sym=unknown`, so no
  symbolized crash site is claimed.
- **Failed unit table:** `node-startup-controller.service failed/failed`
  (`failed-units.txt`), although a process named `node-startup-controller`
  (pid 8016) was also observed in `procs.tsv`. The unit failure and the live
  process are reported as observed; no single cause is inferred.
- **Other crashes:** `crashes.tsv` records `sem_cfg` pid 1266 signal 6 and
  `sem_dm_server` pid 7655 signal 6. `sem_cfg` also appears in the historical
  `p0-stock-mac7`; `sem_dm_server` is additional here.
- **Frame/status bars:** host listener connected and received one 1920×720
  frame with zero non-zero bytes; no non-black PNG exists. `NAC_FULLOS_HMI_STREAM
  connected=0` at report time. `NAC_FULLOS_FAILED_COUNT n=1`.

## What this proves / does not prove

Proven (this run, this image, this host):

- The gated stock lane can boot with `-smp 4` and without `ignore_loglevel`,
  and the shipped systemd stack owns `org.ovip.uifwk` with a live
  `UIFwkMasterProcess` at report time.
- The quiet-kernel knob does not remove the current tree's dominant serial
  load, because that load is userspace `NAC_MOCK_CARINFO_SIGNAL` output.

Not proven / not claimed:

- A usable HMI or a stock-lane PASS (HMI app aborted, no non-black frame,
  status bars unattached, one failed unit).
- A speedup or regression from `NAC_RT_SMP=4` or `NAC_RT_QUIET_KERNEL=1`
  relative to SMP=1. The baselines are historical and the host was shared.
- A root cause for the HMI SIGABRT or the `node-startup-controller` unit state.

## Next discriminating observation

1. Make the per-signal `NAC_MOCK_CARINFO_SIGNAL` logging opt-in/rate-limited
   (the existing `NAC_RT_MOCK_VERBOSE` / `NAC_MOCK_VEHICLE_VERBOSE` path is the
   natural gate), rebuild, and repeat this exact gated command on a quiet host.
   That isolates the serial-flood hypothesis without changing firmware or QML.
2. Capture the HMI SIGABRT with the opt-in maps/crash instrumentation and a
   symbolized `libHMIUtils` backtrace before another HMI claim.
3. Re-check `node-startup-controller.service` in the same run; it may be a
   downstream timeout from the serial load, but that is a hypothesis, not a
   finding.

## Evidence index

- `summary.md` — harness verdict `PARTIAL`, 269 s, failures.
- `console.log` / `console.txt` — full serial log (1.31 MB / 1.29 MB).
- `markers.json` — parsed `NAC_FULLOS_*` marker lines.
- `names.tsv` — `org.ovip.uifwk	1`; `procs.tsv` — `UIFwkMasterProcess	2486`;
  `units.tsv` — master unit `active/running`, HMI unit `failed/failed`.
- `crashes.tsv`, `failed-units.txt` — crash/unit facts above.
- `qemu-argv.txt` — `-smp 4`, no `ignore_loglevel`; `stream.json` / `stream.log`
  — one black frame; `qemu-stderr.log` — clean QEMU termination.
- `RUN-META.json` — machine-readable provenance and comparison record.
- `harness-stdout.log` — harness stdout including the gate slot and final
  `FULL-OS WITNESS PARTIAL` table.
- Baseline: `evidence/m5-20261126-221017/`, `…-212903/`, `…-212545/`,
  `evidence/p0-stock-mac7/`.
