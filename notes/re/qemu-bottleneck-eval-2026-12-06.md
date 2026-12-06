# QEMU bottleneck eval — machine type/virtualization vs guest-side for intermittent master startup

**Worker:** `zeron/orch-qemu-eval` · **Date:** 2026-12-06 · **Mode:** OFFLINE
(no QEMU, no gate slot, no `prepare_rt` build, no workers).
**Honesty:** `vehicle_tested=false`, `installable=false`. Nothing here is a
runtime pass; no shipped firmware/QML/binary byte was edited. This note does not
edit `GOALS.md`, `notes/STATUS-*.md` or `notes/INDEX.md`.

**Scope:** answer the lead's question only — is the intermittent
master-startup failure caused by the QEMU machine type / virtualization layer,
or by guest-side code? The separate guest-code REA worker owns the detailed
master/AFW root cause; this note establishes what the QEMU layer can and cannot
explain, and what experiment discriminates the remaining hypotheses.

---

## 0. Verdict (up front)

**NO — the intermittent master-startup failure is not caused by the QEMU
machine type (`sabrelite`) or by the TCG virtualization layer as a correctness
defect. It is a guest-side startup-ordering / ownership-wait failure.**

**PARTIAL** applies only in two narrow senses:

1. **TCG speed is an environmental amplifier.** The guest runs 6–8× slower than
   native and its virtual clock is irregular; that stretches the guest's own
   startup ordering and fixed timeouts. It is not a machine-model fault and it
   does not decide pass/fail by itself — boots on the same `sabrelite`/TCG
   launcher and the same recorded lane images both pass and fail.
2. **A separate, real QEMU-layer defect is proven for instant boot.** Fresh
   `-loadvm` restores (resumes 1–6, 2026-12-06) leave the vCPU in an abort loop
   at `PC=0xffff000c` and never execute guest code. That is a QEMU loadvm /
   CPU-state restoration problem, but it is **not** the cold-boot
   master-startup lottery.

**`-M virt` is not a candidate fix or a valid A/B:** the shipped kernel has no
PSCI, ARM arch timer, virtio, PL011 or PCI, so it cannot boot on `virt`.
`sabrelite` is the only QEMU machine that runs the shipped image.

**What would fix startup (all guest-side, ordered; B8-A/B in §6 prove which
step is sufficient):** start the NSM lifecycle drive **before** the guarded
master start; enable `NAC_RT_NSM_DRIVE=1` in every lane; fix the guard's
15-vs-16-character liveness check and raise/rework its 60 s wait; make the
ProfileManagement/sensor mock ownership reliable; rebuild the AFW shim with
`RTLD_NEXT=-1`. None of these is a QEMU machine change.

---

## 1. Evidence base and method

Offline scan of the committed evidence only. No new QEMU run was made.

| Corpus | Count / finding |
|---|---|
| `evidence/**/qemu-argv.txt` and `*argv*.txt` containing `qemu-system-arm` | **119 unique** files; **119/119** `-M sabrelite`; **119/119** `-accel tcg,thread=multi`; `-smp` 1 (66) and 4 (53) only; kernel always `zImage` |
| Directories with at least one `NAC_MASTER_WAIT owned=` marker | **49**: **19** no-master (12 at `NAC_RT_SMP=1`, 3 at `NAC_RT_SMP=2`, 4 unrecorded), **30** owned (18 at SMP=1, 12 unrecorded) |
| `summary.json` with an explicit `tag` | **12** `no-master` (9 SMP=1, 3 SMP=2), **13** `final`/`guest-exit` successes (SMP=1) |
| Recorded QEMU versions | 11.1.3, 11.1.4, 10.0.13; no-master runs are recorded on 11.1.3 and 11.1.4; owned runs are recorded on 11.1.3 and the owner-Mac 11.x class (exact version is not recorded in every directory) |
| Machine/accel alternatives in the tree | none for this image; `-M virt` appears only in the KVM/HVF research note (`notes/virtualization-2026-11-28.md`) |

The scan deliberately does not count a boot as a success because a PNG exists;
it counts the `NAC_MASTER_WAIT owned=1` marker and then checks the master's own
stderr. A `no-master` label is treated as a **symptom**, not a root cause.

Line numbers in this note are `grep -n` counts on the committed files. The
console logs contain CR characters, so some editors (which split on CR) display
different numbers; use `grep -n` when checking a citation.

---

## 2. Task 1 — correlate machine type / SMP / TCG with no-master boots

### 2.1 There is no machine-type or accelerator variance to correlate

The launcher has used `-M sabrelite -accel tcg,thread=multi` since the initial
import (`tools/qemu_rt3.py`; `git log -S"0x02098000"` shows the same argv from
the first commit). The only knobs that changed across evidence are `-smp`,
`-m`, `tb-size`, `thread=multi|single`, and device omissions:

- `NAC_RT_SMP` 1/2/4; no-master occurs at **1 and 2**, owned at **1 and 4**;
- `NAC_RT_TCG_THREAD` is `multi` in every recorded run (the `single` option
  exists but has no committed no-master evidence);
- `NAC_RT_TB_SIZE` changes exist in boot-bench evidence, not in the B8 corpus;
- QEMU 11.1.3/11.1.4/10.0.13 all run the same `sabrelite` model; failures and
  successes occur on the same versions.

A machine-type defect would be deterministic for a fixed binary/kernel/DT, or
would vary with a specific device/instruction path. The observed failure is a
~50 % lottery **within one branch and the same launcher defaults**, and the
next boot produces `owned=1`. That pattern is a guest race/timeout, not a
machine-model defect.

### 2.2 The guest kernel and device model are healthy in the failing boots

The kernel dmesg is effectively identical between failing and passing boots:

- `Machine: Freescale i.MX6 Quad/DualLite (Device Tree), model: Continental
  Wave3 NAC Board`; `CPU identified as i.MX6Q, silicon rev 1.0`;
- with `NAC_RT_SMP=4`: `Brought up 4 CPUs`, `SMP: Total of 4 processors
  activated`; with `NAC_RT_SMP=1`: `RCU restricting CPUs ... nr_cpu_ids=1`;
- `imx6q-pinctrl`, `imx6q-gpt`, `sdhci-esdhc-imx 219c000.usdhc`, `fec
  2188000.ethernet`, `ttymxc0` all probe; the rootfs mounts from `/dev/mmcblk3`;
- the known model gaps (`imx-mmdc -16`, `mxs-dma -110`, `caam_jr -5`,
  `spi_imx -22`/DMA fallback, `imx_thermal -22`, `mmc0 CMD5 -110` retries)
  appear in **both** pass and fail logs; they are not the differentiator;
- no `Out of memory`, `oom-killer`, `Kernel panic`, `Unable to handle kernel`,
  `RCU CPU stall` or `soft lockup` in the no-master corpus.

Quantitative checks also fail to separate the classes:

| Check | no-master | owned |
|---|---|---|
| Guest timestamp at `NAC_HMI_START_BEGIN` (last dmesg stamp before it) | median ≈ 690 s, min 167 s, max 1203 s | median ≈ 683 s, min 442 s, max 757 s |
| Max `hrtimer: interrupt took` in the log | 4.3–42.7 ms | 0.5–67.5 ms |
| QEMU version | 11.1.3/11.1.4 | 11.1.3/11.1.4 |

Some failures are *faster* than some successes (e.g. `mac-home-probe1`
HMI-start ≈ 570 s fails; `nav-f3-fdt-run4` ≈ 571 s passes). Boot speed is not a
discriminator by itself.

### 2.3 The decisive stock-lane pass/fail pair: m23 vs m24

`evidence/apps-2026-11-28/home-fleet-m23` and `.../home-fleet-m24` are a
near-perfect natural experiment:

- same recorded lane config (`NAC_RT_SMP=1`, `tcg,thread=multi`) and the same
  kernel version / DT model in the guest logs; the exact initrd and QEMU binary
  hash are not recorded in either directory, so this is a same-lane control,
  not a hash-pinned A/B;
- same `NAC_RT_AEC_DEBUG=1` → **real ApplicationFwkCore is skipped** in both
  (`NAC_RT_AFW_SKIPPED`), so the `34f49eac` loader crash is not in either run;
- same `NAC_RT_NSM_DRIVE=1` in the guest env line.

| marker | m23 (master-owned control) | m24 (no-master) |
|---|---|---|
| `NAC_MASTER_WAIT` | `owned=1 wait=33s attempt=1` (line 532) | `owned=0 wait=60s attempt=1` (538), then `owned=0 wait=60s attempt=2` (573) |
| `NAC_MASTER_START_FAILED` | absent | line 574 |
| `NAC_RT_NSM_DRIVE_STARTED` | line 533 — **after** the master already owned | line 575 — **after** `NAC_MASTER_START_FAILED` |
| NSM drive result | `NAC_RT_NSM_DRIVE_MASTER_READY attempts=1` (537; name already owned) | `NAC_RT_NSM_DRIVE attempt=1` (577) … `NAC_RT_NSM_DRIVE_TIMEOUT attempts=120` (603) |
| Master's own stderr (`SIX_MASTER_TAIL` = `tail -n 150 /tmp/nac-hmi-master.log`, `emulator-rt/guest/nac-evidence.sh:71-73`) | master-owned; tail at 1304 (not used as the discriminator) | lines 1054–1095 contain the init sequence and a **`method=RequestName` call at line 1080**; the log is not timestamped, so whether that call happened before or after the guard verdict is no-claim |

The same structure appears in:

- `home-fleet-m26`: `START_FAILED` 597, `NSM_DRIVE_STARTED` 598,
  `NSM_DRIVE_TIMEOUT` 604; master tail 1055–1096, `RequestName` at 1081.
- `home-fleet-m22b`: `START_FAILED` 574, `NSM_DRIVE_SKIPPED` 575; master tail
  1052–1093, `RequestName` at 1078.
- `apps-m19`: `START_FAILED` 556, `NSM_DRIVE_SKIPPED` 558.
- `apps-2026-11-30/mac-home-probe1`: `START_FAILED` 825,
  `NSM_DRIVE_SKIPPED` 826.
- `evidence/master-stall-2026-12-06/probe-a1/guest-console.log` (branch
  `zeron/orch-b8-stall`): `START_FAILED` 551, `NSM_DRIVE_STARTED` 552,
  `NSM_DRIVE attempt=1` 600.
- `evidence/master-stall-2026-12-04/probe-a2/guest-console.log`: same order at
  509/510/521.

**Interpretation:** in the stock no-master runs the master's own log shows that
it started and executed a substantial D-Bus init sequence, with no crash/error
line. The log is not timestamped, so whether its `RequestName` call happened
before or after the guard verdict is **no-claim**. What is proven is that the
master did not own the name by the verdict (or by the witness's 120 s
preflight), and that the lifecycle drive supplying the master's NSM Mode3/LUC
gate is started **after** `start_master_guarded` (current source: guard call at
`emulator-rt/guest/hmi-start.sh:989`, `nsm_drive &` at 1042–1044), so it cannot
help the guard's wait. This is a guest userspace init/ownership issue, not a
QEMU CPU/device casualty; the exact blocking call is the guest-code lane's
question.

**Caveat (no-claim):** `SIX_MASTER_TAIL` is the master log, but the tracer lines
are not pid-tagged; a child process sharing the log could in principle be the
`RequestName` sender. The exact sender and whether the reply granted ownership
need a pid/comm-tagged trace. This does not change the QEMU-layer conclusion:
the process tree is alive and executing guest userspace after the verdict.

### 2.4 The guard's own liveness check is broken (evidence-quality finding)

`emulator-rt/guest/hmi-start.sh:495-500` reads `/proc/<pid>/comm` and compares it
with `UIFwkMasterProce` (16 characters). Linux truncates `comm` to **15**
characters, so the actual value is `UIFwkMasterProc`; the comparison is always
false and `lived=0` is printed for a live master. The contract test bakes the
bug in: `tests/test_master_guard.py:185` asserts the 16-character string.

Consequences:

- `NAC_MASTER_WAIT ... lived=0 comm=?` in the 2026-12-04/06 probes is **not**
  evidence that the master died. The independent `NAC_MASTER_WATCH`, `MAPS_GONE`
  and `SIX_MASTER_TAIL` lines are the authority.
- The 2026-12-06 probe-a1 attempt 2 **does** have independent death evidence
  (`NAC_MASTER_MAPS_GONE pid=1328 after=3s`, `DUMP_EARLY gone pid=1328 n=1`),
  but that run also preloads two observers into the master; it is not a clean
  stock measurement. Attempt 1 was killed by the observer's `signal()` bug
  (fixed on `zeron/orch-b8-stall` `01bdd2e`, not merged/tested).

**Timing note:** the guard's `sleep 1`, its `dbus-send
--reply-timeout=1000`, and the master's own D-Bus timeouts are guest-clock
timers. Under TCG the guest clock is not host wall-clock (the boot logs show
guest dmesg stamps far ahead of host elapsed time), so a 60 "second" guard is
not 60 host seconds. This is a timing amplifier, not a machine-model fault; it
is why the same guest code can pass one boot and fail the next.

### 2.5 Loader fault pins — real, but not the master and not the no-master cause

Firmware pins (read-only; hashes re-checked):

| artifact | sha256 |
|---|---|
| `usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess` | `cbb706eca74ff9927617e03ec4809f395ea38454e3813320c3d070eb841ee5f4` |
| `lib/ld-2.18.so` | `410c348cc9fe79d0d85ee826711a6497b7d72850d6056f1dbd2d1b0c9654ca70` |
| `lib/libc-2.18.so` | `dfe6371966bc0cb94fdf1531943e423279235743aa670bba7fbfc41a661316cc` |
| `usr/lib/ovip/UIFramework/HMIUtils/libHMIUtils.so.1.0.0` | `3df06609f6ca617d4c528b529341cbd78a0be536055debd29435f20fba5ca1b8` |
| tracked `emulator-rt/guest/libNacAfwInit.so` (pre-fix build) | `535bdc57b7b2136053f35021f03e2148c37de6dc45b6b0a1e32fe418bea76319` |

Static check:

- `ld-2.18.so` file offset `0x9eac` = `e594c000` = `ldr r12,[r4]`; this is
  `_dl_lookup_symbol_x+0x94` (the `ld+0x9eac` line in the crash reporter).
- `libc-2.18.so` offset `0x104e18` = `e1a04000` (`mov r4,r0`), the return after
  `blx r6` at `0x104e14`; the generic branch computes `r3 = r6 + 0x1d0` at
  `0x104df0`. `r4 = 0x1ce` ⇒ `handle = 0xFFFFFFFE = (void *)-2`.
- The only in-tree producer of `-2` is `emulator-rt/guest-src/nac_afw_init.c`
  (pre-fix `#define RTLD_NEXT ((void *)-2l)`; now fixed to `-1` on current
  source, but the tracked `.so` is still the `-2` build; `objdump` shows
  `mvn r0,#1` before the `dlsym` PLT calls).
- `UIFwkMasterProcess` imports neither `dlsym` nor `dlopen`;
  `libHMIUtils.so` imports neither; `libHMIMasterLib.so` has one `dlsym` whose
  handle comes from a NULL-checked `dlopen`.
- `hmi-start.sh` gives `libNacAfwInit.so` only to
  `/usr/bin/ovip/AppFwk/ApplicationFwkCore`; the master path uses
  `NAC_MASTER_PRELOAD`, which never names this shim.

Therefore the `34f49eac` line is an **ApplicationFwkCore/app** crash, not the
master. The stock no-master runs **skip real AFW** (`NAC_RT_AFW_SKIPPED`) and
contain **zero** `34f49eac` lines. The loader bug is a genuine guest-side defect
and should be fixed/rebuilt, but it is not the cause of the stock no-master
boots. The board's earlier "B8 root cause = loader fault" wording is too strong;
the audit note `notes/re/b8-rtld-next-audit-2026-12-06.md` already corrects it.

### 2.6 Residual class: early master death

A minority of probe runs show the master gone within 1–3 s after it maps
libc/Qt (2026-12-06 probe-a1 attempt 2). That class is **no-claim**:

- the run preloads `libNacMasterStallTiming.so` + `libNacMasterStallDump.so`
  into the master; the timing observer interposes every
  `QDBusMessage::createMethodCall`, so it is not a stock-lane rate;
- the early-dump observer used `signal()` and killed the master in attempt 1;
  the `sigaction` fix exists but the fixed observer has not been run;
- the crash reporter in that build has no pid/comm tag.

This residual is guest-side (master/AFW/observer), not a QEMU machine fault. It
needs a clean pid/comm-tagged stock-lane boot to attribute.

**Task 1 conclusion:** machine type, SMP and TCG configuration do not correlate
with the no-master outcome. The stock failures are a guest-side init-ordering /
ownership-wait symptom; the loader fault is a separate guest-side AFW defect.

---

## 3. Task 2 — `-M virt` vs `sabrelite`, SMP, accel, machine-dependent drivers/DT

### 3.1 `sabrelite` is the correct model; `virt` cannot run the shipped kernel

QEMU v11.1.3 source (`hw/arm/sabrelite.c`,
`include/hw/arm/fsl-imx6.h`):

- machine description: **“Freescale i.MX6 Quad SABRE Lite Board (Cortex-A9)”**;
- `FSL_IMX6_NUM_CPUS = 4`, `mc->max_cpus = FSL_IMX6_NUM_CPUS`;
- secondary cores are reset through the i.MX6 SRC (no PSCI).

The project DTB and kernel match it:

- `board-rt.dtb` sha256
  `805fa06aaa16293f2c8f64ac1d5e6b5f7466d44fcf69e0902ac0f400b1217c52`:
  compatible `fsl,imx6q`, `cpu@0..3`, no `psci`, no `enable-method`;
  `board-headless.dtb` is the same family with IPU/framebuffer/GPU/LVDS/watchdog
  nodes disabled;
- guest dmesg: `CPU identified as i.MX6Q`, `Brought up 4 CPUs` at SMP=4;
- `kernel.config` (Linux 3.10.53): `CONFIG_ARCH_MXC=y`, `CONFIG_SOC_IMX6Q=y`,
  `CONFIG_SERIAL_IMX=y`, `CONFIG_FB_MXS=y`, `CONFIG_DRM_VIVANTE=m`,
  `CONFIG_ARM_GIC=y`, `CONFIG_SMP=y`, `CONFIG_NR_CPUS=4`.

`virt` would give the guest a GICv2/v3, ARM arch timer, PSCI, PL011 and
virtio-mmio/PCI. The shipped kernel has **none** of the required support:

```
# CONFIG_HAVE_ARM_ARCH_TIMER is not set
# CONFIG_ARM_PSCI is not set
# CONFIG_VIRTIO_MMIO is not set
# CONFIG_SERIAL_AMBA_PL011 is not set
# CONFIG_PCI_HOST_GENERIC is not set
# CONFIG_DRM_VIRTIO_GPU is not set
```

and it has no i.MX UART/FEC/SDHCI at the `virt` addresses. A `-M virt` boot
would fail at early console/root, not produce a master; it is a different
OS/DT/kernel port, not an A/B for B8. KVM/HVF is not available for AArch32 on
Apple Silicon; `qemu-system-arm` has no HVF accelerator. TCG is the only
execution layer.

### 3.2 SMP is not the cause

| `NAC_RT_SMP` | no-master | owned |
|---|---|---|
| 1 | 12 dirs (9 summary-tagged) | 18 dirs |
| 2 | 3 dirs | no owned SMP=2 run in the scanned corpus |
| 4 | (boot-bench only) | 53 unique argv files; owned boots exist (e.g. `evidence/p0-stock-mac7`) |

SMP=1 both fails and succeeds. SMP=4 boots and owns in at least
`evidence/p0-stock-mac7` (53 unique SMP=4 argv files exist, but the argv corpus
is not outcome-labelled, so “SMP=4 never fails” is not claimed). More vCPUs increase
boot time and host contention, but they are not the differentiator. The fleet's
SMP=1 default is correct for capacity; it does **not** eliminate B8.

### 3.3 Machine-dependent drivers/DT are not the differentiator

The DT deliberately disables IPU/framebuffer/Vivante/LVDS and provides SDHC4 +
FEC; the UI is software-rendered over the stream bridge. The master is a
userspace UI/broker process and does not need the disabled display hardware.
The remaining model gaps are constant across pass/fail:

- `imx-mmdc: failed to enable automatic power saving` / `-16`;
- `mxs-dma: probe ... failed with error -110`;
- `stmp_reset_block(...): module reset timeout`;
- `caam_jr ... failed to flush job ring` / `-5`;
- `spi_imx ... -22` and DMA fallback to PIO;
- `imx_thermal ... failed to get sensor data` / `-22`;
- `mmc0: req failed (CMD5): -110` retries at card init (then success).

One **real** QEMU device-level failure exists but is not correlated with B8:
`statusline-fleet-layout23` and `instant-create-create-4` show
`mmc0: Timeout waiting for hardware interrupt`, `end_request: I/O error`,
`Aborting journal`, `Remounting filesystem read-only`. That is a QEMU SD/SDHCI
or block-layer robustness issue worth a separate ticket; it does not appear in
the no-master corpus.

### 3.4 Version caution

`notes/CLOUD-AI-HANDOVER-2026-11-27.md:182` and
`notes/STATUS-2026-11-27.md:66` record that **QEMU 11.2 changes `sabrelite`
defaults** (4 vCPU/1 GiB). Any QEMU upgrade must pin the exact argv; the current
evidence is 11.1.3/11.1.4. A version change is not a fix for B8 and would add a
new variable.

**Task 2 conclusion:** `sabrelite` is the right and only viable machine;
`virt` is not a fix; SMP and TCG are not correlated with the failure;
machine-dependent driver/DT gaps are constant across pass/fail.

---

## 4. Task 3 — instant-boot resumes 1–6 and a discriminating experiment

### 4.1 What the evidence proves

Branch `zeron/orch-instant-release` `a32295d`,
`evidence/instant-boot-2026-12-06/` (owner Mac, QEMU 11.1.4, TCG, SMP=1,
`NAC_RT_STREAM_PARK=1`):

| fact | evidence |
|---|---|
| savevm valid, VMState 402–443 MiB, 0.81–1.93 s | `instant-create-create-{3,4,5}.json`, `savevm.valid=true`, `vm_state_bytes` |
| guest healthy at save | `create-4` `cpu_before_savevm`: `r15=7365d4ae`, `psr=60000030` (Thumb user) |
| vCPU-stopped save also valid | `create-5`: `stopped_first=true`, `query_status=paused`, `cont` sent |
| every fresh resume 1–6 is `boot-stalled` | `instant-resume-resume-{1..6}.json`, `reason=boot-stalled` |
| no post-load frame, no console bytes, no guest control connection | `t_first_frame_after_load_s=null`, `control_channel.connections=0`, `console_bytes_at_probe=0` |
| vCPU after load is in the abort vector | resume-6 `r15=ffff000c psr=20000197`; resume-7/8/9 `r13=804874cc r14=ffff0010 r15=ffff000c psr=60000197` |
| first exception | resume-9 `-d int`: `Prefetch Abort ... IFSR 0x9 IFAR 0x8023c550`, then an unbroken loop `IFSR 0x1b IFAR 0xffff000c` |
| same-process control also fails to produce a usable guest | `evidence/instant-boot-2026-11-28/instant-smoke-smoke-{2,3}.json`: `loadvm` returns success 0.18 s, `query-status running`, but `t_first_frame_after_load_s=null`, `input_ready_at=null` |

The saved PC is a user Thumb address; immediately after `-loadvm` the CPU is in
`abt32` at the high-vector page and never executes guest code. The first fault
address `0x8023c550` is a kernel virtual address, while the subsequent vector
`0xffff000c` is unmapped. This is consistent with a **CPU/CP15 (MMU/TTBR) or RAM
restore mismatch** in QEMU's loadvm path, not with a guest-side code bug: the
guest never gets to run enough code to make a decision. QEMU does save CP15
state through `cpreg_vmstate_*` (`target/arm/machine.c`), so the defect is in
the restore path or the saved state, not in an obviously missing register
definition.

This is **separate from B8**: the cold-boot no-master runs have a live master
and a running kernel; the instant-boot resumes have no guest execution at all.

### 4.2 Discriminating experiment IB-A — inspect the vCPU before `cont`

One gated boot pair (create is already done; use the existing `nacready`
overlay) with `-loadvm <tag> -S`. Before `cont`, query QMP/HMP:

```
info registers -a
info tlb
info mem
info status
xp /16x 0x80000000          # kernel text / RAM
xp /16x 0x8023c000          # first-fault page
xp /16x 0xffff0000          # high vector page
pmemsave 0x80000000 0x1000 /tmp/ib-ram-80000000.bin
pmemsave 0x8023c000 0x1000 /tmp/ib-ram-8023c000.bin
```

Then `cont`, wait 0.5 s, sample again; run QEMU with
`-d int,mmu,guest_errors -D <log>`.

Decision table:

| observation | verdict |
|---|---|
| Before `cont`, `R15=ffff000c`, `PSR=...abt32` | loadvm itself wrote/left the abort state → QEMU CPU-state restore defect |
| Before `cont`, `R15` equals the saved user PC; after `cont` first fault is `IFAR=0x8023c550` | CPU regs restored, but MMU/TTBR or RAM mapping is wrong → QEMU CP15/RAM restore defect |
| `info tlb` says MMU disabled or TTBR=0 | CP15 not restored |
| RAM at `0x8023c000` differs from the pre-save `pmemsave` | RAM not restored (or wrong overlay/backing) |
| Same-process `--mode smoke` also aborts | QEMU loadvm path, not fresh-process startup |
| A QEMU version/config restores and runs | pin that version/config; file the failing one upstream |

### 4.3 Experiment IB-B — model/accel matrix (only after IB-A)

One create + one resume per cell, same overlay/base, same tag:

| variable | values | why |
|---|---|---|
| QEMU | 11.1.3, 11.1.4 (10.0.13 optional) | 11.1.4 has the abort-loop fresh resumes; 11.1.3 same-process smoke also fails to produce a post-load frame. The matrix decides whether any version is clean. |
| `-accel` | `tcg,thread=multi`, `tcg,thread=single` | a migration/MTTCG race would show here |
| `-smp` | 1, 2 | per-CPU state / GIC restore |
| devices | full lane vs minimal (no tablet, no NIC, no SD) | isolate SDHCI/FEC/UART vmstate |
| CPU | default vs explicit `-cpu cortex-a9` | confirm the model pin |

`-M virt` is excluded by §3.1. The current evidence does not show a clean
version regression: the 2026-12-06 fresh resumes are 11.1.4, while the 11.1.3
same-process smoke also fails to produce a post-load frame. A same-overlay
create/resume pair on 11.1.3 is still needed before claiming a version fix.

---

## 5. What would fix startup

### 5.1 Guest-side / harness (first, cheap, highest evidence)

1. **Move the NSM drive before the guarded master start.**
   `emulator-rt/guest/hmi-start.sh` currently calls `start_master_guarded` at
   line 989 and starts `nsm_drive &` at 1042–1044. In m24/m26 and the 2026-12-04
   /12-06 probes, `NAC_RT_NSM_DRIVE_STARTED` is printed **after**
   `NAC_MASTER_START_FAILED`; the drive therefore cannot help the guard's wait.
   Start the drive before the guard (or at the top of `hmi-start.sh`) and enable
   `NAC_RT_NSM_DRIVE=1` in every startup lane (`m22b`/`m19`/`mac-home-probe1`
   had it skipped). Whether this alone makes the master own is the B8-B
   hypothesis, not yet proven.
2. **Fix the guard.**
   - `comm` check: compare the 15-character `UIFwkMasterProc` (or use a prefix
     match) at `hmi-start.sh:498`; update `tests/test_master_guard.py:185`.
   - Raise `NAC_MASTER_OWN_WAIT_SECS` from 60 to 180–240 and consider
     `dbus-send --reply-timeout=5000` for `master_owned` (currently 1000 ms).
   - Do not kill attempt 1 while it is alive and progressing; re-check
     `NameHasOwner` after the wait and preserve the master tail.
3. **Make the ProfileManagement / sensor mocks reliable.** The 2026-12-04
   probes show `NAC_MASTER_MOCK_DEAD name=com.ovip.afw.ProfileManagement
   owned=1 pid=637 lived=0 wait=8s` and `NAC_MASTER_MOCK_RESTART_FAILED`. A
   master started into a missing peer can block on `registerMe`/NSM. Either
   fail closed with a clear marker or wait/restart until the peer is really
   alive; do not proceed silently.
4. **Rebuild the AFW shim with `RTLD_NEXT=-1`.** Source is fixed
   (`4f9544f`, current `nac_afw_init.c:76`), but the tracked
   `emulator-rt/guest/libNacAfwInit.so` is still the `-2` build
   (`535bdc57…`). Rebuild and record the new sha256 before any AFW-lane run.
   This removes a real AFW-killing defect and un-contaminates B8 evidence.
5. **Add pid/comm to the crash reporter** and keep the probe observers out of
   stock-lane rate measurements. Use the fixed `sigaction` observer only for
   attribution, not for rate.

### 5.2 QEMU-side

- **B8:** no QEMU machine/accel change is indicated. Keep `-M sabrelite`,
  `tcg,thread=multi`, pinned QEMU 11.1.x. Do not switch to `virt`.
- **Instant boot:** fix or pin around the loadvm CPU-state/RAM restore defect
  (§4). That is a QEMU issue, not a guest-code issue; a QEMU version/config
  matrix plus the `-S` state probe decides whether a pin is possible or an
  upstream report is needed.
- **SD/block robustness:** the `mmc0: Timeout waiting for hardware interrupt` /
  read-only remount in `statusline-fleet-layout23` and `instant-create-4` is a
  separate QEMU device-layer ticket; it is not correlated with B8 but should not
  be forgotten.

### 5.3 What would **not** fix it

- `-M virt` (cannot boot the shipped kernel);
- changing SMP (fails at 1 and 2, succeeds at 1 and 4);
- changing QEMU version alone (the B8 failure is observed on 11.1.3 and 11.1.4;
  §6.4 is the proper version matrix);
- a larger `tb-size` as a correctness fix (it is a speed knob; no no-master
  correlation in the corpus);
- re-running the same 60 s guard (the master is already alive; the wait/ordering
  is the bug).

---

## 6. Ready-to-run gated experiments

**No QEMU was run for this note. Do not start any of these until the lead grants
a slot.** All commands go through `tools/qemu_gate.sh`, leave no QEMU behind,
and use `snapshot=on` (or the documented instant-boot overlay exception).

### 6.1 B8-A — is the master merely late? (no code changes)

One stock-lane boot with a 300 s host-side preflight and no retries. This
directly discriminates “guard timeout” from “master blocked”.

```
SIX_TILES=apps \
SIX_EVIDENCE=$PWD/evidence/b8-qemu-eval-2026-12-06/preflight300 \
SIX_PREFLIGHT_WAIT=300 SIX_BOOT_RETRIES=0 \
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_NSM_DRIVE=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Markers to read:

- `SIX PREFLIGHT master_owned=yes after Ns` → the master was late; the guard's
  60 s budget/ordering is the problem, not QEMU.
- `SIX PREFLIGHT NO-MASTER after 300s` → the master is blocked; read
  `SIX_MASTER_TAIL` for the last D-Bus call and hand the block to the guest-code
  lane. The QEMU layer is still exonerated (live kernel, live master, no device
  error).
- `NAC_MASTER_WATCH died ...` / `MAPS_GONE` → residual early-death class; needs
  a pid/comm-tagged trace, not a QEMU machine change.

### 6.2 B8-B — NSM ordering + guard wait (small guest-side patch)

After B8-A, if the master is late/blocked on NSM, make the NSM drive start
**before** the guarded master start. The current `nsm_drive()` function is
defined at `emulator-rt/guest/hmi-start.sh:1008-1041` and invoked at 1042-1047,
i.e. after the guard call at 989; a call inserted at 989 would be a
“not found” because the function is defined later. The correct small move is:

1. Cut the whole `nsm_drive() { ... }` block (current 1008–1041) and the
   `if [ "${NAC_RT_NSM_DRIVE:-0}" = "1" ]; then nsm_drive & ... fi` block
   (1042–1047).
2. Paste both immediately **before** the master-start block (the
   `if [ "$master_early" = "1" ]; then ... elif [ "${NAC_MASTER_GUARD:-1}" ...`
   block around line 980), so the drive is running while the guard waits.
3. Fix the liveness comparison and, if desired, raise the wait:

```diff
--- a/emulator-rt/guest/hmi-start.sh
+++ b/emulator-rt/guest/hmi-start.sh
@@
-            [ "$comm" = UIFwkMasterProce ] && live=1
+            [ "$comm" = UIFwkMasterProc ] && live=1
@@
-        olimit=${NAC_MASTER_OWN_WAIT_SECS:-60}
+        olimit=${NAC_MASTER_OWN_WAIT_SECS:-240}
```

Update `tests/test_master_guard.py` in the same commit (`:76` asserts the old
60 s default, `:185` asserts the 16-character `comm`). Forward
`NAC_MASTER_OWN_WAIT_SECS` to the guest: add `'NAC_MASTER_'` to
`DIAG_ENV_PREFIXES` in `tools/qemu_rt3.py` so it rides the short export preamble
rather than the 1015-byte entry line (or add the single key to the verbatim
forward list if the entry line has room). It is not currently forwarded. Then:

```
SIX_TILES=apps \
SIX_EVIDENCE=$PWD/evidence/b8-qemu-eval-2026-12-06/nsm-order \
SIX_PREFLIGHT_WAIT=300 SIX_BOOT_RETRIES=0 \
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_NSM_DRIVE=1 \
NAC_MASTER_OWN_WAIT_SECS=240 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Expected pass markers: `NAC_RT_NSM_DRIVE_STARTED` **before**
`NAC_MASTER_START`, `NAC_MASTER_WAIT owned=1`, `SIX PREFLIGHT
master_owned=yes`. If it still fails with the master alive, the NSM call
sequence itself is wrong (guest-code lane); if the master dies, use the fixed
observer for pc/wchan. This is a hypothesis to test, not a proven fix: B8-A
first decides whether the master is late or blocked, and the guest-code lane owns
the NSM call semantics.

### 6.3 IB-A — loadvm state probe

Use the existing `nacready` overlay on `zeron/orch-instant-release`; during the
create run, before `savevm`, capture the same RAM pages with `pmemsave` that
will be read after the load. Then start QEMU with `-loadvm nacready -S` and the
pinned argv and run the QMP queries in §4.2 before `cont`. `NAC_QEMU_EXTRA=-S`
is accepted by the existing `qemu_extra_args()` grammar; if the loadvm path
does not honor `-S` (it may resume a snapshot saved in the running state), issue
a QMP `stop` immediately and record the race; the first sample is still
diagnostic because the abort happens at once. `info tlb`/`info mem` are generic
HMP commands; if this target rejects them, `info registers -a`, `xp`/`pmemsave`
and `-d int,mmu,guest_errors` remain sufficient. A minimal wrapper can reuse
`tools/qemu_rt3.qemu_argv` + `tools/qmp_client.QmpClient`; the run must be under
`tools/qemu_gate.sh` and must `quit` the QEMU and release the slot on every
outcome. Record `info registers -a`, `info tlb`, `xp`/`pmemsave` before and
after `cont`, and the `-d int,mmu,guest_errors` log.

### 6.4 IB-B — version/accel/SMP/device matrix

One create + one resume per cell, same overlay base and tag, same evidence
layout. Cells: QEMU 11.1.3/11.1.4; `thread=multi`/`single`; SMP 1/2; full vs
minimal devices; default vs explicit `-cpu cortex-a9`. Do not include `virt`.

---

## 7. No-claim / limitations

- No QEMU was run for this note; the B8-A/B and IB-A/B commands are designs,
  not results. The 300 s preflight and the NSM-order patch are unverified.
- `SIX_MASTER_TAIL` is a 150-line tail of the master log; it is not pid-tagged.
  The exact sender of the late `RequestName` and whether it acquired the name
  are no-claim.
- The 2026-12-04/06 probe runs preload observers into the master; their
  early-death class is contaminated and is not a stock-lane rate.
- The QEMU CP15/RAM restore hypothesis for IB is an inference from the post-load
  abort state and the source-level `cpreg_vmstate_*` save path; the `-S` probe
  is required to prove which register/page differs.
- The SD/block timeout in `statusline-fleet-layout23` / `instant-create-4` is a
  real QEMU device-layer observation, but it is not shown to cause B8.
- Historical run counts are corpus counts, not a controlled experiment; the
  m23/m24 pair is the strongest same-config control, but it is still one pair.

---

## 8. Evidence index

**B8 / master startup**

- `evidence/apps-2026-11-28/home-fleet-m23/console-full.log` — master-owned
  control; `owned=1 wait=33s` line 532, `NSM_DRIVE_STARTED` 533, `MASTER_READY`
  537.
- `evidence/apps-2026-11-28/home-fleet-m24/console-full.log` — fail;
  `START_FAILED` 574, `NSM_DRIVE_STARTED` 575, `NSM_DRIVE_TIMEOUT` 603,
  `SIX_MASTER_TAIL` 1054–1095, master `RequestName` 1080.
- `evidence/apps-2026-11-28/home-fleet-m26/console-full.log` — same structure;
  `START_FAILED` 597, `NSM_DRIVE_STARTED` 598, tail 1055–1096, `RequestName`
  1081.
- `evidence/apps-2026-11-28/home-fleet-m22b/console-full.log` — `START_FAILED`
  574, `NSM_DRIVE_SKIPPED` 575, tail 1052–1093, `RequestName` 1078.
- `evidence/apps-2026-11-28/apps-m19/console-no-master.log` — `START_FAILED`
  556, `NSM_DRIVE_SKIPPED` 558.
- `evidence/apps-2026-11-30/mac-home-probe1/console-no-master.log` —
  `START_FAILED` 825, `NSM_DRIVE_SKIPPED` 826; probe3/5 pass with `owned=1`
  at 14/39 s.
- `evidence/master-stall-2026-12-06/probe-a1/guest-console.log` (branch
  `zeron/orch-b8-stall`) — `START_FAILED` 551, `NSM_DRIVE_STARTED` 552,
  `NSM_DRIVE attempt=1` 600; `MAPS_GONE` 546.
- `evidence/master-stall-2026-12-04/probe-a2/guest-console.log` — same order
  at 509/510/521; `NAC_MASTER_MOCK_DEAD` / `RESTART_FAILED` in `probe.json`.
- `notes/re/b8-rtld-next-audit-2026-12-06.md` — loader attribution and the
  process-attribution no-claim.
- `notes/re/b8-loader-fault-2026-12-06.md` / `b8-loader-r4-2026-12-06.md`
  (branches `zeron/orch-re-b8-pc` / `-r4`) — loader static pins.

**Machine / DT / kernel**

- `tools/qemu_rt3.py` — the one argv (`-M sabrelite`, `-accel tcg`, `-smp`,
  `-device loader,addr=0x02098000,data=0x349`).
- QEMU v11.1.3 `hw/arm/sabrelite.c`, `include/hw/arm/fsl-imx6.h`,
  `target/arm/machine.c`.
- `board-rt.dtb` sha256
  `805fa06aaa16293f2c8f64ac1d5e6b5f7466d44fcf69e0902ac0f400b1217c52`;
  `zImage` `6b20aa706a3d155c95b538c8e9d58c6b178ff6819c8b7db995c706612648c852`;
  `rootfs-sd.img` `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`.
- `firmware/w4-44.07.33.32/emulator/images/kernel.config` lines for PSCI/arch
  timer/virtio/PL011/PCI (no) and i.MX6Q/GIC/SMP (yes).
- `notes/virtualization-2026-11-28.md` — Apple Silicon AArch32 gap, KVM `virt`
  blocker, TCG-only verdict.
- `notes/CLOUD-AI-HANDOVER-2026-11-27.md:182` and
  `notes/STATUS-2026-11-27.md:66` — QEMU 11.2 `sabrelite` default change;
  always pin the argv.

**Instant boot**

- `evidence/instant-boot-2026-12-06/NOTES.md` and
  `instant-{create,resume}-*.json` on `zeron/orch-instant-release` `a32295d`.
- `instant-resume-resume-9-qemu-debug-excerpt.log` — first Prefetch Abort
  `IFSR 0x9 IFAR 0x8023c550`, then `IFSR 0x1b IFAR 0xffff000c`.
- `evidence/instant-boot-2026-11-28/instant-smoke-smoke-{2,3}.json` —
  same-process loadvm success but no post-load frame/input.

**Harness**

- `emulator-rt/guest/hmi-start.sh:241` (`--reply-timeout=1000`),
  `:487` (`NAC_MASTER_OWN_WAIT_SECS:-60`), `:498` (`UIFwkMasterProce`),
  `:989` (guard call), `:1042-1044` (`nsm_drive &`).
- `tests/test_master_guard.py:76` (60 s default), `:185` (16-char assert).
- `emulator-rt/guest/nac-evidence.sh:71-73` (`SIX_MASTER_TAIL` =
  `tail -n 150 /tmp/nac-hmi-master.log`).
- `tools/six_tile_witness.py:460-524` — 120 s preflight, host-side
  `NameHasOwner` probes, `SIX_PREFLIGHT_WAIT`, `tag=no-master`.

---

**One-line answer:** *The intermittent master-startup failure is guest-side
startup ordering/harness timeout, not QEMU machine type or TCG correctness:
the master did not own `org.ovip.uifwk` by the guard verdict (or the witness's
120 s preflight), and the NSM drive that gates it starts after the guard. The
only proven QEMU-layer defect in the startup/instant-boot scope is the separate
instant-boot `loadvm` CPU/abort-loop failure (the SD/block timeout is a separate
device-robustness observation).*
