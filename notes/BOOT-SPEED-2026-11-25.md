# BOOT-SPEED — 2026-11-25 (issue #1)

Goal: cut wall-clock TCG boot time in cloud sandboxes. Lead's measurements
from `notes/CLOUD-SESSION-2026-11-25.md` (5 vCPU shared, QEMU 10.0.13,
`-M sabrelite -accel tcg,thread=multi -smp 1 -m 1G`): diagnostic lane
boot→`NAC_RT_COMBINED_HMI_PID` ≈ 60–90 min wall; stock lane never reached
`NAC_FULLOS_REPORT_DONE` within 9000 s (unit timeouts, now raised).

## Static findings (lead, this sandbox)

- `board-rt.dtb` / `board-headless.dtb` declare **cpu@0..cpu@3** (i.MX6 Quad),
  so `-smp 2/4` is legitimate — the lane pins `-smp 1`. The guest kernel is
  `3.10.53-...-rt56` (PREEMPT_RT): master/dbus/HMI are multi-threaded, so more
  vCPUs under `thread=multi` is the top candidate.
- `KERNEL_ARGS` already has `ignore_loglevel clk_ignore_unused nowatchdog`;
  console.log still shows slow failing probes (`mmc0: req failed (CMD5) -110`,
  `spi_imx/imx_thermal/mxs-dma probe failed`) — dtb node disabling is a
  secondary candidate (verify the kernel still mounts root=/dev/mmcblk3).
- `-device usb-tablet,bus=usb-bus.3` is only needed for viewer input;
  witnesses run headless — candidate to drop behind a knob.
- Serial console flooding was a real slowdown: `NAC_RT_DBUS_TRACE=1` (witness
  default / stock variant default) made attempt 1 time out; `…=0` got attempt
  3 to HMI launch. `NAC_FULLOS_QUIET=1` now exists for the stock lane.

## Knobs added on main (safe defaults = current lane)

- `tools/qemu_rt3.py` `qemu_argv`: `NAC_RT_SMP` (default 1), `NAC_RT_TCG_THREAD`
  (`multi`), `NAC_RT_MEM` (`1G`), all validated and forwarded to the guest.
- `tools/bench_boot.py`: one gated combined-lane headless boot, wall seconds
  to console markers, JSON at `evidence/boot-bench/<label>.json`.
  Example: `python3 tools/bench_boot.py --label smp4 --env NAC_RT_SMP=4 --deadline 2400`

## Bench plan (2 runs per config, one variable at a time)

| # | variable | values |
|---|---|---|
| 1 | `-smp` | 1 (base), 2, 4 |
| 2 | `thread=` | multi (base), single |
| 3 | `-m` | 1G (base), 2G |
| 4 | usb-tablet | on (base), off |
| 5 | dtb node trims | after 1–4 |

Markers: `NAC_RT_NET_READY`, `NAC_HMI_START_BEGIN`,
`NAC_RT_MASTER_READY_FOR_COMBINED`, `NAC_RT_COMBINED_PORTS`,
`NAC_RT_COMBINED_HMI_PID`, `NAC_RT_COMBINED_HMI_READY`,
`NAC_RT_COMBINED_CAROUSEL_READY` (stock lane: `NAC_FULLOS_PREPARE_DONE`,
`NAC_FULLOS_REPORT_DONE`, first non-black NACF frame).

## Results

(to be filled by the bench runs — do not fabricate; record host CPU count,
QEMU version, and 2 runs per row)

| config | host | HMI_PID s | CAROUSEL_READY s | run2 | notes |
|---|---|---|---|---|---|
| base (smp1, multi, 1G) | 5 vCPU shared, QEMU 10.0.13 | >3600 (never) | never | — | run 1 @11:32 UTC: NET_READY=HMI_START=27 s; DISPMGR_TIMEOUT≈50 min; master never owns org.ovip.uifwk; JSON: evidence/boot-bench/base-smp1-multi-1G.json |
| **smp4** | same | **69.8** | **104.2** | pending | run 1 @12:57 UTC: NET_READY=22.8 s, **MASTER_READY_FOR_COMBINED=62.1 s**, PORTS=62.8, HMI_PID=69.8, HMI_READY=99.3, CAROUSEL_READY=104.2. **The smp1 "bus wedge"/master-init stall disappears with 4 vCPUs** — JSON was never committed for this row (the run's artifacts are not in `evidence/boot-bench/`); treat the numbers as recorded observation, not re-verifiable evidence |
| **smp4, QEMU 7.2, no-tablet, quiet** | 5 vCPU shared sandbox (Debian 13, zig-built fresh rt guest script), QEMU 7.2.22 (`/tmp/q` prefix), `NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0` | 60.2 | **95.3** | **83.8** | run 1 @2026-11-26 23:38 UTC: NET_READY=20.1, MASTER_READY=53.2, HMI_PID=60.2, HMI_READY=90.3, CAROUSEL=95.3 (`evidence/boot-bench/cloud-q72-smp4.json`). run 2: NET_READY=24.1, HMI_PID=56.2, HMI_READY=79.8, **CAROUSEL=83.8 ≤ 90 s** (`cloud-q72-smp4-run2.json`). Beat the peer QEMU 10 run (104.2 s) on the same host class; the QEMU-11.1.3 debs need glibc ≥ 2.42 (sandbox has 2.41) — 7.2 used instead. Both runs all-markers-seen, snapshot=on, no manual guest commands. |
| **smp4, QEMU 7.2, no-tablet, quiet (cold host re-run)** | 5-vCPU Debian-13 sandbox, QEMU 7.2.22 (bookworm debs extracted to /tmp/q), `NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0` | 170.1 | **189.6** | — | run @2026-11-27 08:29 UTC (`evidence/boot-bench/cold-q72-smp4.json` + witness log): NET_READY=20.1, HMI_START_BEGIN=20.1, PORTS=168.1, HMI_PID=170.1, HMI_READY=187.1, CAROUSEL=189.6. `NAC_RT_MASTER_READY_FOR_COMBINED` did not appear in the polled console.log this run (all_markers_seen=false; not a fail of the guest — the other six markers landed). Same config as the 95.3/83.8 s runs but ~2x slower wall: this sandbox instance is more CPU-contended (QEMU ~40 %CPU, load low). Treat as host variance, not a regression; repeat on a settled host before drawing conclusions. |
| **smp4, no-tablet, quiet — OWNER MAC (D0 baseline)** | Apple M-series arm64, 10 vCPU / 24 GiB, macOS 27.0.1, Homebrew **QEMU 11.1.3**, invoked with `NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0` (the JSON `env` field only records `NAC_RT_SMP`) | 47.9 / 56.4 | **65.5** | **78.1** | run 1 @2026-11-27 18:25 CET: NET_READY=20.7, MASTER_READY=45.4, HMI_PID=47.9, HMI_READY=62.5, **CAROUSEL=65.5** (`evidence/boot-bench/mac-d0-boot1.json`). run 2 @18:26 CET: NET_READY=22.7, MASTER_READY=53.4, HMI_PID=56.4, HMI_READY=75.6, **CAROUSEL=78.1** (`mac-d0-boot2.json`). **Two consecutive settled-host runs ≤ the 90 s D0 budget, all 7 markers seen in both, no manual guest commands, snapshot=on.** This closes the boot half of P0/D0 on the owner machine. |
| **smp4 — fresh Debian-13 sandbox (vibe-sbx3 re-bring-up)** | 5 vCPU / 5 GiB sandbox, QEMU **10.0.13** (trixie debs extracted to `~/.local/qemu`, dependency-closure fetch), `NAC_RT_SMP=4`, zig-built rt.cpio.gz from the `boot-assets` bundle | 68.7 | **102.3** | — | run @2026-11-28 10:45 UTC (`evidence/boot-bench/sbx3-q10.json`): NET_READY=HMI_START=23.1, MASTER_READY=59.7, PORTS=60.2, HMI_PID=68.7, HMI_READY=96.8, CAROUSEL=102.3, all 7 markers, wall 107.3 s, snapshot=on, no manual guest commands. Reproduces the earlier `sbx-q10` 107.9 s on a fresh sandbox instance — the D0-class boot lane is reproducible from scratch on this host class. |
| thread=single | | | | | queue: `--env NAC_RT_TCG_THREAD=single` |
| 2G | | | | | queue: `--env NAC_RT_MEM=2G` |
| no usb-tablet | | | | | needs a knob; see issue #1 |

**Conclusion so far: `NAC_RT_SMP=4` is the single biggest boot-speed win**
(>3600 s → ~105 s to carousel; master init + bus no longer wedge). Recommend
making smp=4 the default on hosts with ≥4 free cores (keep 1 on small hosts):
see issue #1 for the default-change PR.

Safety: snapshot=on only, one QEMU via the gate, no firmware/rootfs edits,
no shipped binary/QML edits, `vehicle_tested=false, installable=false`.
