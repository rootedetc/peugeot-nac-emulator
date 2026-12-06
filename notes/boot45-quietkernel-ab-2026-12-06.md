# BOOT45 — `NAC_RT_QUIET_KERNEL=1` A/B design (offline, no QEMU)

**Lane:** `zeron/orch-boot45-quiet` · **worker:** W32 · **date:** 2026-12-06 ·
**Host class of the reference pair:** owner-mac, QEMU 11.1.4, arm64, 10 vCPU ·
**Honesty:** `vehicle_tested=false`, `installable=false`. This note is an offline
design + static byte analysis. **No QEMU was started, no gate slot was taken, no
guest/build/run was executed for it.** Every number below either comes from a
committed evidence JSON/console log (path + sha256) or from a byte offset in the
shipped kernel image (path + sha256 + offset). Nothing is extrapolated as if
measured.

---

## 0. Verdict (up front)

1. **`NAC_RT_QUIET_KERNEL` already exists; no patch is needed.** It is a
   host-side switch read by `tools/qemu_rt3.py::kernel_args()`
   (`tools/qemu_rt3.py:104-118`, sha256
   `1b15932dba7f64da1741beaf58d36faa2f661ca41a07e578bb4d697a39f74336` on this
   branch; identical function at `8eb25d0`, file sha256
   `a17723324730f9487297dae839f2bfe2ac616ca8bc0522f1829aa8cd3ae5fa57`).
   It only rewrites `-append`: `ignore_loglevel` is dropped, **nothing else
   changes** (`console=ttymxc0,115200 clk_ignore_unused nowatchdog root=… rootwait`
   stay in both arms).
2. **Expected boot win: 0.0 s** (point estimate). The two committed console
   logs of the admissible 66.0/68.9 s pair contain **zero RCU-stall dumps**, and
   only `ignore_loglevel` is removed, which suppresses only
   `printk(KERN_DEBUG)` console output. In those two logs that is **5 confirmed
   lines / 284 bytes** (plus 2 `pcpu-alloc` lines / 108 bytes whose level is
   unresolved) out of 37,984–38,093 console bytes — **≈ 1.0 %** of the console,
   all inside the `NAC_ROOTFS_OK` phase. (The settled 64.7/63.4 s pair has no
   committed console log, so no RCU-line count is claimed for it; its phase
   shape is consistent.)
3. **Hard ceiling, even in the impossible case that all 24 KB of kernel console
   output disappeared:** 24,387 B × 10 bit/B ÷ 115200 baud = **2.12 s**, and only
   on `NAC_ROOTFS_OK`. The dominant phases (three dead waits 15.2–17.6 s, HMI
   Qt/QML init 11.6–14.6 s) contain **zero kernel log lines** and cannot be
   touched by this knob. It is **not** a path to the ≤ 45 s stage-1 budget
   (≈ 19 s gap).
4. **Run the A/B anyway, as a neutrality + mechanism proof** (it is cheap and it
   makes the negative result reproducible): 3 interleaved control/treatment
   pairs in one gate hold on slot 2. Pass criteria and stop rules in §6.

---

## 1. The knob as shipped (observation)

`tools/qemu_rt3.py`:

```python
KERNEL_ARGS = ('console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog '
               'root=/dev/mmcblk3 rootwait')

def kernel_args():
    if os.environ.get('NAC_RT_QUIET_KERNEL') == '1':
        return KERNEL_ARGS.replace(' ignore_loglevel', '')
    return KERNEL_ARGS
```

and it is used only here:

```python
'-kernel', str(IMG / 'zImage'), '-dtb', str(dtb), '-initrd', str(initrd),
'-append', kernel_args()
```

Consequences that matter for the design:

* The switch is read from the **host** process environment. `bench_boot.py
  --env NAC_RT_QUIET_KERNEL=…` puts it into the child env (`tools/bench_boot.py`
  lines 262-279/299) and `env_snapshot()` records every `NAC_RT_*` value into the
  result JSON (lines 42-50/378). It is **not** forwarded to the guest.
* `run-real.sh` does not mention it; nothing else in `tools/` sets it except
  `tools/carplay-wireless-harness/run_harness.py` (a different lane).
* `nowatchdog` is **already present in both arms**. The quiet knob does **not**
  disable or re-enable the watchdog; do not attribute a watchdog effect to it.
* `clk_ignore_unused`, `console=ttymxc0,115200`, `root=/dev/mmcblk3`,
  `rootwait`, `rdinit=/bin/sh` are identical in both arms, so the boot path and
  all guest scripts are unchanged.
* The bench lane always opens the SD rootfs `snapshot=on` and read-only
  (`tools/qemu_rt3.py:331-332`); this switch does not change that.

---

## 2. Evidence base

| Artifact | sha256 | Role |
|---|---|---|
| `evidence/boot-bench/boot45-smp2-r1.json` (+`.console.log`) on `zeron/orch-boot45` | console `5557196982cd702b9183650b979710e57ad2b5bde713512dab08188cff3877aa` | admissible control run, 66.0 s |
| `evidence/boot-bench/boot45-smp2-r2.json` (+`.console.log`) | console `833dca7d08d94de5a951fef189f9be7b1cc1ca6254fecdc13f871ac385b0ac96` | admissible control run, 68.9 s |
| `evidence/boot-bench/boot45-settle-r{1,2}.json` on `zeron/orch-boot45` `8eb25d0` | — | settled pair 64.7 / 63.4 s |
| `firmware/w4-44.07.33.32/emulator/images/zImage` | `6b20aa706a3d155c95b538c8e9d58c6b178ff6819c8b7db995c706612648c852` | shipped kernel actually booted |
| `…/images/kernel.bin` | `e62b0624c9034f4835e9b3925d344df713f04cecc2e19462a8f00a85d1af5a37` | raw ARM kernel image used for the printk-level offsets below (entry `0x80008000`) |
| `…/images/kernel.config` | `095b8feeb7d84e8bacffbe8b289e09536c2e562357c14deea600f97b5bbc2d23` | build-time loglevel/debug facts |
| `tools/qemu_rt3.py` (this branch) | `1b15932d…f74336` | knob implementation |
| `tools/bench_boot.py` on `8eb25d0` | `0eee16ab605666126dad7bdbb035179fbbfdf1c9dcc2d40bbf004d33563864de` | bench with `--frame/--frame-settle` |
| `run-real.sh` (this branch) | `b1938f4337a7affa461c0747edf3a1cd8080722ae044f2d4109e28f407b2a4ed` | no quiet-kernel handling |

Phase-marker definitions used by the bench (`DEFAULT_MARKERS`, all seven):

`NAC_RT_NET_READY`, `NAC_HMI_START_BEGIN`,
`NAC_RT_MASTER_READY_FOR_COMBINED`, `NAC_RT_COMBINED_PORTS`,
`NAC_RT_COMBINED_HMI_PID`, `NAC_RT_COMBINED_HMI_READY`,
`NAC_RT_COMBINED_CAROUSEL_READY`.

All seven are plain shell `echo` writes to the console, not `printk`/`logger`:
`emulator-rt/guest/enter-guest.sh:16` (`NAC_ROOTFS_OK`),
`rt-start.sh:33,538,553,618,634,645,798`, `hmi-start.sh:53`. A kernel loglevel
therefore cannot drop an acceptance marker (see §7).

---

## 3. What the knob can remove — phase accounting on the admissible pair

Counts below are `grep`-level facts from the two committed `.console.log` files
(kernel lines = lines matching `^\[ *<seconds>.<micro>\]`), cross-checked against
the phase timestamps in the JSONs.

### 3.1 Admissible pair 66.0 / 68.9 s (`boot45-smp2-r{1,2}`)

The `.console.log` siblings exist only for this pair, so the line/byte columns
are measured there. The settled 64.7 / 63.4 s pair has the same marker order and
the same "kernel output ends at `NAC_ROOTFS_OK`" shape (its r1 `ROOTFS_OK` is at
24.3 s, NET_READY +1.0 s, SYSTEMD_USER_TIMEOUT +8.6 s, HMI Qt/QML +11.6 s), so
the reach conclusion transfers; the Δ columns below are the measured pair's.

| phase | r1 Δ (s) | r2 Δ (s) | kernel lines in phase (r1/r2) | kernel bytes (r1/r2) | quiet can reach? |
|---|---:|---:|---:|---:|---|
| QEMU start → `NAC_ROOTFS_OK` (kernel + initramfs + EXT4) | 21.7 | 22.6 | 367 / 366 | 24,003 / 23,984 | **yes** |
| → `NAC_RT_NET_READY` / `NAC_HMI_START_BEGIN` | 1.0 | 0.5 | 3 / 3 | 245 / 245 | yes (FEC PHY) |
| → `NAC_RT_SYSTEMD_USER_TIMEOUT` | 8.1 | 10.1 | 2 / 3 | 139 / 197 | yes (systemd kmsg) |
| → `NAC_RT_SIDEBAR_SERVICES_STARTED` | 0.5 | 0.0 | 0 | 0 | no |
| → `NAC_HMI_START_END` | 8.0 | 7.6 | 0 | 0 | no |
| → `NAC_RT_DISPCFG_FAIL` (dead wait) | 2.0 | 2.5 | 0 | 0 | no |
| → `NAC_RT_DISPMGR_TIMEOUT` (dead wait) | 5.1 | 5.0 | 0 | 0 | no |
| → `NAC_RT_MASTER_READY_FOR_COMBINED` | 0.5 | 1.0 | 0 | 0 | no |
| → `NAC_RT_COMBINED_PORTS` | 1.0 | 0.5 | 0 | 0 | no |
| → `NAC_RT_COMBINED_HMI_PID` | 1.5 | 2.0 | 0 | 0 | no |
| → `NAC_RT_COMBINED_HMI_READY` (Qt/QML init) | 14.6 | 14.1 | 0 | 0 | no |
| → `NAC_RT_COMBINED_CAROUSEL_READY` | 2.0 | 3.0 | 0 | 0 | no |

r1 totals: 608 console lines / 38,093 B, 372 kernel lines / 24,387 B.
r2 totals: 607 console lines / 37,984 B, 372 kernel lines / 24,426 B.
**Kernel output stops at `NAC_ROOTFS_OK` + 5–6 lines; it is 0 lines for every
phase after `NAC_RT_SYSTEMD_USER_TIMEOUT`.** The settled pair shows the same
shape in its phase markers (no kernel output after `NAC_ROOTFS_OK` can be
inferred only indirectly there, because that pair has no committed console log —
the smp2 pair is the one with byte evidence).

The 5–6 post-`NAC_ROOTFS_OK` kernel lines are, verbatim (r1):

```
[  484.947712] libphy: fec_enet_mii_bus: probed
[  485.010346] fec 2188000.ethernet eth0: registered PHC device 0
[  485.687990] fec 2188000.ethernet eth0: Freescale FEC PHY driver [Generic PHY] (mii_bus:phy_addr=2188000.ethernet:06, irq=-1)
[  487.716170] libphy: 2188000.ethernet:06 - Link is Up - 100/Full
[  594.544320] systemd[569]: preload_units: unit_pack_file = /sys-uni
```

### 3.2 No RCU-stall dumps in the reference pair (observation)

`grep -c 'rcu_sched\|rcu_preempt\|self-detected stall\|INFO: rcu\|Detected stall'`
returns **0** for both `boot45-smp2-r{1,2}.console.log`. The knob's documented
purpose — stopping TCG RCU-stall task dumps from flooding the 115200 line and
dropping `extra.cmd` input (`notes/HANDOVER-DELTA-2026-11-27.md` §4; `nav-rct-7`)
— is **not exercised** by this boot configuration. The knob is a diagnostic aid
for slow/contended TCG hosts, not a boot-time lever here.

### 3.3 What is *not* removed

The knob does **not** remove/shorten: the systemd `--user` timeout (8.6/7.0 s in
the settled pair, 8.1/10.1 s in the earlier pair), `DisplayConfigurationService`
wait (2.0/2.5 s), `DisplayManager` wait (5.1/5.6 s), master wait, the four
sidebar processes, HMI Qt/QML init (11.6/12.1 s), carousel window. Those are
userspace timeouts and Qt work; kernel command-line loglevel has no bearing on
them. Enumerating them here is deliberate: a quiet-kernel result must not be
used to imply progress on those blocks.

---

## 4. Static printk-level analysis — what actually disappears

### 4.1 Build facts (observation, `kernel.config`)

| config | value | line | consequence |
|---|---|---|---|
| `CONFIG_DYNAMIC_DEBUG` | **not set** | 3197 | `pr_debug()`/`dev_dbg()` compile to `no_printk()`; they emit nothing at any loglevel. Only explicit surviving `printk(KERN_DEBUG …)` can be level-7 output. |
| `CONFIG_DEFAULT_MESSAGE_LOGLEVEL` | `4` | 3118 | an unprefixed `printk` maps to level 4 (warning) → still printed. |
| `CONFIG_DEBUG_INFO` | not set | 3158 | no symbols; addresses below are file offsets only. |
| `CONFIG_CMDLINE` | `"noinitrd console=ttymxc0,115200"` | 503 | no `CMDLINE_OVERRIDE/FORCE` in the config; the console log proves QEMU's `-append` is what the guest sees. |

`ignore_loglevel` bypasses the console level check; without it the kernel uses
its default `console_loglevel` (7 in upstream 3.10 — **inference**, no config
knob for it in this tree). Practically: **only level-7 (`KERN_DEBUG`) lines stop
printing**; level 0–6 still print. Levels are encoded in the kernel image as
`\x01` + ASCII digit immediately before the format string.

### 4.2 The level-7 lines that actually occur in the pair (observation)

Byte offsets in `kernel.bin` (sha256 `e62b0624…d1af5a37`); the printed log lines
are the ones counted in §3.

| format string (offset) | level tag | log line (r1) |
|---|---|---|
| `0x3b18bb` `On node %d totalpages: %lu` | `\x01 7` | `On node 0 totalpages: 262144` |
| `0x3b18d9` `free_area_init_node: node %d, pgdat %08lx…` | `\x01 7` | `free_area_init_node: node 0, pgdat 80485e80, node_mem_map 804c4000` |
| `0x3b1946` `  %s zone: %lu pages used for memmap` | `\x01 7` | `  DMA zone: 2048 pages used for memmap` |
| `0x3b199b` `  %s zone: %lu pages reserved` | `\x01 7` | `  DMA zone: 0 pages reserved` |
| `0x3b19c0` `  %s zone: %lu pages, LIFO batch:%u` | `\x01 7` | `  DMA zone: 262144 pages, LIFO batch:31` |
| `0x3b2948` `%spcpu-alloc: s%zu r%zu…` | level passed as `%s` argument — **unresolved offline** | `pcpu-alloc: s7872 r8192 d12608 u32768 alloc=8*4096` + `pcpu-alloc: [0] 0 [0] 1` (108 B) |

Total **5 confirmed level-7 lines = 284 bytes** (7 lines / 392 bytes if the
`pcpu-alloc` pair is also level 7). That is **1.2–1.6 % of the kernel console**,
**0.7–1.0 % of the whole console**.

Counter-example (why visible boot noise stays): `ccm: ldb_di_sel workaround only
for top mux` is `\x013` at `kernel.bin:0x3a8504` (the neighbouring message
`ccm: ldb_di_sel already changed from reset value` is `\x014` at `0x3a84d0`);
`GPT::CR/PR …` is `\x016`; `unsupported boot GPT-freq` is `\x014`. All print in
both arms.

### 4.3 The one deterministic console difference (control → treatment)

`debug: ignoring loglevel setting.` is `\x016` at `kernel.bin:0x3aa9ce`
(level 6, printed) and exists **only when `ignore_loglevel` is on the command
line**. So the control console must contain it and the treatment console must
not. This, plus the `Kernel command line:` line, is the cheapest proof that each
arm actually got its intended cmdline.

---

## 5. Expected win range (derived, not measured)

Let `B` = console bytes the knob can remove in the `NAC_ROOTFS_OK` phase.

| case | B | serial-limit time (×10 bit/B ÷ 115200) |
|---|---:|---:|
| confirmed level-7 lines only | 284 B (+50 B for the `debug:` line) | **0.029 s** |
| + `pcpu-alloc` pair | 392 B | 0.034 s |
| all kernel bytes (impossible: most are level 0–6) | 24,387 B | **2.12 s** |

* Point estimate: **0.0 s**. QEMU's imx serial model does not pace the 115200
  baud rate (**inference** from QEMU's model, not proven in this repo); the
  contiguous console volume is already emitted inside a 22–24 s wall phase with
  the guest clock running ~20× wall, so the serial limit is not observable as a
  phase.
* Detection limit of the experiment: the same-config spread already recorded is
  **1.3 s** (settled pair 64.7/63.4) and **2.9 s** (66.0/68.9). A ≤ 0.04 s effect
  is therefore **below resolution** even with 3+3 runs. The A/B can only prove
  *neutrality within ±2 s* and prove the mechanism fired.
* A treatment win > 2.1 s at `NAC_ROOTFS_OK` would **contradict** the byte
  accounting and must be treated as a confounder (another lane on the host,
  cache state, CPU frequency), not as a quiet-kernel win.

---

## 6. Exact ready-to-run A/B

### 6.1 Preconditions

* Run from the tree that owns the boot evidence, **`zeron/orch-boot45` @
  `8eb25d0`** (its `bench_boot.py` has `--frame/--frame-settle`; sha256
  `0eee16ab…3864de`). The guest scripts are otherwise identical to this branch
  (`git diff zeron/orch-boot45-quiet 8eb25d0 -- emulator-rt/guest` = only removal
  of `f3-carousel-entry.sh`, not used by the boot lane).
* Runtime already built; **no `prepare_rt` in the same window** (capacity rule:
  three guests max, and never three guests + a build).
* One gate hold on **slot 2**, ports `5655/5660`. `NAC_RT_STREAM_PARK=0` in both
  arms (no park hostfwd). The bench takes/reuses the gate itself
  (`gate_wait_seconds` recorded separately); wrapping it in
  `tools/qemu_gate.sh` once is the proven nested pattern (wrapper-env reuse,
  `gate_wait_seconds=0.0` in every boot45 JSON).
* Same `NAC_RT_SMP=2`, `NAC_RT_NO_TABLET=1`, `NAC_RT_DBUS_TRACE=0` as the
  admissible pair. Do not add `NAC_RT_TB_SIZE`, `NAC_RT_MASTER_EARLY`,
  `NAC_RT_DISPMGR_EARLY`, or any other knob: this A/B changes **one** variable.

### 6.2 Command (3 interleaved pairs; control first in each pair)

```sh
cd ~/.local/share/opencode/worktree/b7cbce/orch-boot45   # 8eb25d0
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=2 NAC_RT_STREAM_PARK=0 \
sh tools/qemu_gate.sh sh -c '
for i in 1 2 3; do
  python3 tools/bench_boot.py --label qk-ctl-r$i --deadline 240 --watch all \
    --frame --frame-settle 8 \
    --env NAC_RT_SMP=2 --env NAC_RT_NO_TABLET=1 --env NAC_RT_DBUS_TRACE=0 \
    --env NAC_RT_STREAM_PARK=0 --env NAC_RT_QUIET_KERNEL=0
  python3 tools/bench_boot.py --label qk-trt-r$i --deadline 240 --watch all \
    --frame --frame-settle 8 \
    --env NAC_RT_SMP=2 --env NAC_RT_NO_TABLET=1 --env NAC_RT_DBUS_TRACE=0 \
    --env NAC_RT_STREAM_PARK=0 --env NAC_RT_QUIET_KERNEL=1
done'
```

If the lead grants only one pair, run `qk-ctl-r1` then `qk-trt-r1` in one hold
and label the result "single pair, direction-only" — it can still prove the
mechanism and neutrality-within-noise, not a magnitude.

Control is explicit `NAC_RT_QUIET_KERNEL=0` so the JSON records the arm (the
boot45 pair JSONs predate that and have no such key — a reproducibility gap this
design closes).

### 6.3 Mechanism checks (must pass before any timing sentence)

Run against each run's `console.log`:

1. Control: `Kernel command line:` line **contains** `ignore_loglevel`;
   treatment: it **does not**. (Direct proof of the `-append` change.)
2. Control: contains `debug: ignoring loglevel setting.`; treatment: absent.
3. Treatment: the five level-7 lines in §4.2 are **absent**
   (`On node 0 totalpages`, three `DMA zone:`, `free_area_init_node:`).
   Control: all five present.
4. Treatment: `pcpu-alloc:` presence/absence is recorded but makes no claim
   (its level is unresolved offline); either way it documents the level.
5. Both: `NAC_ROOTFS_OK`, `NAC_RT_NET_READY`, `NAC_RT_SYSTEMD_USER_TIMEOUT`,
   `NAC_RT_SIDEBAR_SERVICES_STARTED`, `NAC_HMI_START_END`,
   `NAC_RT_DISPCFG_FAIL`, `NAC_RT_DISPMGR_TIMEOUT` still present (regression
   guard for the console parser).

If (1) or (3) fails, the run is **void** (`no-claim`) — the arm did not take
effect or QEMU's `-append` was overridden.

### 6.4 Pass criteria

A run is **admissible** iff all of:

* `gate_wait_seconds == 0.0` (bench-owned/nested, never counted as boot time);
* `all_markers_seen == true` and all 7 acceptance markers timestamped;
* `env.NAC_RT_QUIET_KERNEL` equals the arm (0/1) and
  `env.NAC_RT_STREAM_PARK == "0"`, `env.NAC_RT_SMP == "2"`;
* no manual guest commands, no `extra.cmd` (the lane writes none);
* `rc == 130` (bench's own SIGTERM teardown) and the console shows no guest
  fault before the carousel marker.

Timing sentence:

* **Neutral** (expected): treatment − control at `NAC_RT_COMBINED_CAROUSEL_READY`
  and at `NAC_ROOTFS_OK` is within **±2.0 s** in all three interleaved pairs
  (and the sign does not consistently favour one arm). Report it as
  "quiet kernel is neutral within the same-config noise; ≤ 0.04 s is the
  serial-limit expectation".
* **Possible small win**: consistent sign and ≥ 2.0 s at `NAC_ROOTFS_OK` in ≥ 2
  of 3 pairs. Re-run once before any claim; still label it "above the console
  bound, confounder unchecked".
* **Regression**: treatment slower by ≥ 2.0 s consistently → no claim; check
  host load and re-run. Do not drop outliers.

Frame (secondary, optional): `--frame-settle 8`. A settled pair is one where
both arms report `left_nonblack=168267`, `right_nonblack=167624`, full-frame
nonblack ≈ 466,755. **`--frame-settle 8` is not sufficient by itself**:
`boot45-settle-r2` still captured `0 / 0 / 130,864` (pre-paint) on the same
config that produced a settled r1. Timing admissibility must **not** depend on
frame pixels; if the frame is pre-paint, label only the frame `no-claim` (as the
boot45 note did) and keep the timing run.

### 6.5 Evidence to commit

`evidence/boot-bench/qk-{ctl,trt}-r{1,2,3}.json` (+ `.witness.log`, `.png`,
`.ppm` if frames), plus the run's `console.log` copies, plus a short
`BOOT45-QUIET-NOTES.md` with:

* the mechanism-check table (§6.3) per run;
* a console-volume table per run: total lines/bytes, kernel lines/bytes,
  count of the five level-7 lines, `pcpu-alloc` count, `debug: ignoring` count;
* the three Δ values for `NAC_ROOTFS_OK` and `CAROUSEL`;
* the verdict (`neutral`, `possible win — confounder unchecked`, or `void`).

---

## 7. Risks — markers that could go missing, and claim traps

1. **Acceptance markers cannot be lost by loglevel.** All seven are guest shell
   `echo` writes to the console, not `printk`/`logger`; the exact emitting lines
   are listed in §2. The only way one disappears is a guest-script change, which
   this A/B does not make. The §6.3 regression check covers a future change.
2. **`NAC_ROOTFS_OK` is also an `echo`** (`enter-guest.sh:16`); it is not a
   kernel marker. It can move only because the kernel phase before it did less
   work, not because the message was filtered.
3. **Diagnostics disappear from the saved console.** The 5 level-7 lines
   (page-allocation addresses) are gone from the treatment console. They remain
   in the kernel ring buffer (`dmesg`), but the bench does not dump dmesg. If a
   later experiment needs `pgdat`/`node_mem_map`, use the control arm or add a
   `dmesg` capture; do not re-enable `ignore_loglevel` inside a timing run.
4. **Watchdog confusion.** `nowatchdog` is in both arms. Removing
   `ignore_loglevel` does not re-arm the watchdog, so a hang would behave the
   same in both arms; do not read a quiet run as "watchdog suppressed".
5. **Host sharing.** The admissible pair already ran with one concurrent guest
   (W9, slot 1). Always record `gate.slot`, `host`, and note any other live
   guest; a 3+3 A/B on a shared host can lose 2–3 s to a neighbour. Interleaving
   is chosen so drift hits both arms.
6. **Do not claim the 2.12 s ceiling as a win.** It assumes every kernel byte
   (including level-6 info) is filtered and baud-paced; neither is true.
7. **No `run-real.sh` change.** The knob is read by `qemu_rt3` from the host env;
   adding it to `run-real.sh` would only change interactive defaults and is out
   of scope. This lane must not touch `tools/` while QEMU is live.
8. **Snapshot/honesty invariants unchanged:** `snapshot=on` on the read-only
   `rootfs-sd.img` in both arms (`qemu_rt3.py:331-332`); `vehicle_tested=false`,
   `installable=false`.

---

## 8. Observations vs inferences

**Observations (reproducible from the files cited):**

* `NAC_RT_QUIET_KERNEL=1` rewrites only the `-append` string, dropping
  `ignore_loglevel` (`qemu_rt3.py:104-118`).
* In `boot45-smp2-r{1,2}` (the only pair with committed console logs), kernel
  console output is confined to `QEMU start → NAC_ROOTFS_OK` (366–367 lines
  before it) plus 5–6 lines after; every phase from `NAC_RT_SYSTEMD_USER_TIMEOUT`
  to carousel has 0 kernel lines. The settled pair has no committed console log,
  so no kernel-line count is claimed for it; its phase shape is consistent.
* Zero RCU-stall/`rcu_sched`/`rcu_preempt` dumps in either reference console.
* Kernel image level tags: the five §4.2 formats are `\x017`; `debug: ignoring
  loglevel setting.` is `\x016`; `ccm: ldb_di_sel workaround only for top mux`
  is `\x013`; `GPT::CR/PR` is `\x016`.
* `kernel.config` has `CONFIG_DYNAMIC_DEBUG` unset and
  `CONFIG_DEFAULT_MESSAGE_LOGLEVEL=4`.
* All seven acceptance markers are shell `echo` to the console.

**Inferences (labelled, not proven here):**

* Default `console_loglevel` is 7 in Linux 3.10, so only `KERN_DEBUG` (7) is
  suppressed when `ignore_loglevel` is removed.
* QEMU's imx UART does not pace the guest to 115200 baud, so the serial-limit
  numbers are upper bounds, not expected times.
* `pcpu-alloc`’s level (6 vs 7) is unresolved offline; the A/B console diff
  decides it.

**Not claimed / no-claim:**

* Any boot-speed change of `NAC_RT_QUIET_KERNEL=1` — **unmeasured**, expected
  0.0 s; no runtime was started.
* `pcpu-alloc` level/bytes.
* Frame/sidebar fidelity of the future A/B runs (the reference settled r2 was
  itself pre-paint).
* REA evidence ids: the REA provider chain is unavailable here (Ghidra 12.1.4 at
  `/Applications/ghidra_12.1.4_PUBLIC` is rejected as `<12.2`; Hopper/IDA/Kuna
  not configured), and a headerless raw `kernel.bin` is rejected by the
  remaining providers. The byte-level claims above were therefore produced with
  direct offset inspection (commands below) and the provider error is the
  recorded reason; no REA evidence id is attached.

---

## 9. The single next observation

**Boot `qk-ctl-r1` and `qk-trt-r1` (or the full 3+3) and diff the two console
logs.** The discriminating facts are, in order: (a) treatment lacks
`ignore_loglevel` in `Kernel command line:`; (b) treatment lacks
`debug: ignoring loglevel setting.` and the five level-7 lines; (c) whether
`pcpu-alloc:` is absent (level 7) or present (level 6); (d) the `NAC_ROOTFS_OK`
and `CAROUSEL` deltas. (a)–(c) decide whether the knob works at all; (d) then
decides "neutral within ±2 s" versus a confounded outlier. This observation
either closes the quiet-kernel question as a **neutral diagnostic knob** or
produces the first measured counter-example to the byte accounting.

---

## 10. Offline reproduction of this note’s numbers

```sh
# level tags and offsets in the raw kernel image
python3 - <<'PY'
d=open('firmware/w4-44.07.33.32/emulator/images/kernel.bin','rb').read()
for s in (b'On node %d totalpages', b'free_area_init_node:',
          b'  %s zone: %lu pages used for memmap',
          b'  %s zone: %lu pages reserved',
          b'  %s zone: %lu pages, LIFO batch',
          b'%spcpu-alloc:', b'debug: ignoring loglevel setting',
          b'ccm: ldb_di_sel'):
    i=d.find(s); print(hex(i), d[i-3:i])
PY

# console volume and phase accounting
git show zeron/orch-boot45:evidence/boot-bench/boot45-smp2-r1.console.log > /tmp/r1.log
python3 - <<'PY'
import re
L=[l.rstrip(b'\r') for l in open('/tmp/r1.log','rb').read().split(b'\n')]
k=[l for l in L if re.match(rb'^\[\s*\d+\.\d+\]',l)]
print('total',len(L),sum(len(l)+1 for l in L),'kernel',len(k),sum(len(l)+1 for l in k))
for m in (b'NAC_ROOTFS_OK',b'NAC_RT_SYSTEMD_USER_TIMEOUT'):
    print(m, next(i for i,l in enumerate(L) if m in l))
PY
```

---

*End of note. No QEMU, no gate lock, no build, no guest command was run for this
deliverable; `vehicle_tested=false`, `installable=false`.*
