# BOOT45 — clean SMP=2 stage-1 pair, 2026-12-06 (owner Mac, slot 2)

**Lane:** `zeron/orch-boot45` · **worker:** W-h (D0 boot stage-1) ·
**Host class:** `host_class=owner-mac qemu=11.1.4` (Apple M5, macOS 27.0.1,
Darwin arm64, 10 vCPU) · **Honesty:** `vehicle_tested=false`,
`installable=false`. No firmware/QML/binary bytes were edited; the guest runtime
was rebuilt from the tree (`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`,
`packed rt.cpio.gz: 49,678,785 bytes`, payload launcher check OK).

## 1. Gate and command

Granted `GO slot=2`; the orchestrator verified the gate clear. The pair ran
inside **one** gate hold, so neither run waited, and the bench recorded the wait
itself (`gate_wait_seconds=0.0` in both JSONs, `gate.slot=2`,
`gate.hmi_port=5655`, `gate.nested_reuse.via=wrapper-env`).

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_STREAM_PARK=0 \
  sh tools/qemu_gate.sh sh -c '<bench r1> && <bench r2>'
```

Each bench run:
`python3 tools/bench_boot.py --label boot45-smp2-r1 --deadline 240 --watch all
--frame --env NAC_RT_SMP=2 --env NAC_RT_NO_TABLET=1 --env NAC_RT_DBUS_TRACE=0
--env NAC_RT_STREAM_PARK=0`

Concurrency: W9 held slot 1 (bounded B8 probe) during the pair; the two runs
differ by 2.9 s (66.0 / 68.9 s) and no phase blows up, so the window is treated
as quiet. Label applies to every number below.

## 2. Result — both runs admissible, target not met

| label | gate wait | 7/7 markers | CAROUSEL | wall | SMP | STREAM_PARK |
|---|---:|---:||---:|---:|---:|---:|
| `boot45-smp2-r1` | 0.0 | yes | **66.0 s** | 71.2 s | 2 | 0 |
| `boot45-smp2-r2` | 0.0 | yes | **68.9 s** | 74.1 s | 2 | 0 |

No manual guest commands: the only guest-side interaction is the harness's
optional `extra.cmd` file, which this lane never writes; all seven acceptance
markers appear on the console once each (`*.console.log`).

**Budget verdict:** D0 stage-1 ≤ 45 s is **not met** in this tree/host today
(66.0 / 68.9 s). Stretch ≤ 30 s is not met. Both runs are still a valid
measurement (no queue, no park hostfwd, all markers, byte-identical captures).

## 3. Phase split (`--watch all`)

| phase | r1 t | r1 Δ | r2 t | r2 Δ |
|---|---:|---:|---:|---:|
| QEMU start → `NAC_ROOTFS_OK` (kernel+initramfs+EXT4) | 21.7 | 21.7 | 22.6 | 22.6 |
| → `NAC_RT_NET_READY` / `NAC_HMI_START_BEGIN` | 22.7 | 1.0 | 23.1 | 0.5 |
| → `NAC_RT_SYSTEMD_USER_TIMEOUT` (dead wait) | 30.8 | **8.1** | 33.2 | **10.1** |
| → `NAC_RT_SIDEBAR_SERVICES_STARTED` / `NSC_STARTED` | 31.3 | 0.5 | 33.2 | 0.0 |
| → `NAC_HMI_START_END` (rest of staging) | 39.3 | 8.0 | 40.8 | 7.6 |
| → `NAC_RT_DISPCFG_FAIL` (dead wait) | 41.3 | **2.0** | 43.3 | **2.5** |
| → `NAC_RT_DISPMGR_TIMEOUT` (dead wait) | 46.4 | **5.1** | 48.3 | **5.0** |
| → `NAC_RT_MASTER_READY_FOR_COMBINED` | 46.9 | 0.5 | 49.3 | 1.0 |
| → `NAC_RT_COMBINED_HMI_PID` | 49.4 | 2.5 | 51.8 | 2.5 |
| → `NAC_RT_COMBINED_HMI_READY` (HMI Qt/QML init) | 64.0 | **14.6** | 65.9 | **14.1** |
| → `NAC_RT_COMBINED_CAROUSEL_READY` | 66.0 | 2.0 | 68.9 | 3.0 |

**Dominant single phase:** shipped HMI Qt/QML init (HMI_PID → first swap),
14.6 / 14.1 s. **Largest removable block:** the three waits that expire without
their name ever appearing — `systemd1` (8.1 / 10.1 s), `DisplayConfigurationService`
(2.0 / 2.5 s) and `DisplayManager` (5.1 / 5.0 s) — **15.2 / 17.6 s** of pure
timeout in a 66–69 s boot. The systemd `--user` manager segfaults on this kernel
(already documented in `emulator-rt/guest/hmi-start.sh`), and the 2026-11-28 note
measured that the display-manager name is not the master's gate.

## 4. Frame capture — byte-identical, but PRE-PAINT (sidebar leg not proven)

Both runs saved the frame their markers scored (`*.png`, `*.ppm`):

| field | r1 | r2 |
|---|---|---|
| full sha256 | `916529ee073a…8ae72f85` | identical |
| `sidebars_sha256` | `2b0a7f9dcd2f…ba199e7c` | identical |
| left nonblack | 788 | 788 |
| right nonblack | 0 | 0 |
| centre nonblack | 13,195 | 13,195 |

The captures are **byte-identical**, which proves capture determinism, but they
are **not settled**: the T-BOOT-4 settled baseline is 168,267 left / 167,624
right (466,755 total) and this capture shows 788 / 0. The bench stops ~2 s after
the last marker, so the shipped sidebars had not painted yet. **No sidebar
fidelity claim is made from this pair**; the next run uses
`--frame-settle 8` (added to `bench_boot.py`) to capture the painted frame.

## 5. Not claimed

- The 2026-11-28 clean SMP=2 readings (54.7 / 58.9 s) are **not** reproduced
  today (66.0 / 68.9 s). Different commit and QEMU 11.1.3 vs 11.1.4; no
  like-for-like comparison is made and no regression is asserted.
- One concurrent guest (W9, slot 1) during the pair.
- `rc=130` in both JSONs is the bench's own SIGTERM teardown, not a guest fault.
