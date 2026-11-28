# Alternative ARMv7/i.MX6 emulators, JITs and commercial tools — deeper survey (2026-11-28)

**Status:** research note. No code, firmware, QEMU or guest changes were made for
this note. Web sources were accessed **2026-11-28** unless a publication date is
given. This note follows `notes/virtualization-2026-11-28.md` (Apple
AArch32/HVF/KVM basics, KVM-on-Pi-4, real i.MX6 boards, cloud) and does not repeat
its proofs in full. It goes deeper on the specific tools in the brief.

**Question.** Is there an open-source emulator, JIT, SDK or commercial tool that
can run the **real** NAC firmware — 32-bit ARMv7 i.MX6Q/Cortex-A9, Linux 3.10,
Qt 5.5, software GL — at near-native speed on Apple Silicon macOS, better than
QEMU TCG, with real behaviour rather than a reimplementation?

**Evidence labels**

- **Fact** — stated by a cited source, or by a file in this repo.
- **Inference** — my reasoning from those facts, not directly measured.
- **Unproven** — no public evidence either way; would need an experiment.

---

## 0. Bottom line

1. **No public tool runs the shipped i.MX6Q OS with Qt at near-native speed on
   Apple Silicon.** Apple cores have no AArch32 at EL0/EL1; any ARMv7 execution
   on this Mac is translation, full stop. **Fact** (prior note §1; UTM's own site
   says ARM32 is “slower emulation” while ARM64 is near-native — §2.8 below).
2. **The fastest reusable A32 engine is a user-mode JIT, not a full system.**
   Dynarmic is a mature A32/A64 dynamic recompiler (0BSD, macOS arm64, v7A), but
   its README says “only user-mode is emulated, there is no emulation of any
   other privilege levels”. It has no EL1, MMU, GIC or board. **Fact**
   (Dynarmic README).
3. **No project combines a fast A32 JIT with an i.MX6 board model.** QEMU has
   the i.MX6 `sabrelite` board but only TCG; Dynarmic has the JIT but no system
   mode; SkyEye has an i.MX6Q CPU model but no OS/display evidence. **No public
   combination found** (search result; not a proof of absence).
4. **Renode is the closest open-source full-system ARMv7 alternative, but it is
   not an i.MX6 emulator and is slower, not faster.** It boots Linux on a
   Cortex-A9/Zynq Zedboard, has native macOS arm64 builds, but no i.MX6 platform,
   no IPU/GPU, and defaults to 100 MIPS. **Fact + Inference** (§2.1).
5. **SkyEye is the only commercial tool with an explicit i.MX6Q CPU model, and
   it is still not a path for this HMI.** Its vendor page lists an `IMX6Q`
   Cortex-A model and LLVM DBT at >2000 MIPS, but the Cortex-A OS column is “/”,
   only `imx6_uart` and `imx6q_analog` are listed as i.MX6 peripherals, and there
   is no display/IPU/GPU model. Linux/Windows hosts only. **Fact + Inference**
   (§2.2).
6. **Corellium is ARM64-native virtualization, not an ARMv7 full-system
   emulator.** CHARM runs ARM kernels natively on Arm servers; “Arm2Arm” is a
   32-bit *app* translator for Android, not an ARMv7 kernel/i.MX6 model. Cloud or
   appliance, not a local macOS hypervisor. **Fact + Inference** (§2.7).
7. **UTM, Apple Virtualization.framework, libkrun/muvm do not help.** They
   virtualize ARM64 Linux at near-native speed; ARM32 either falls back to QEMU
   TCG or is unsupported. **Fact** (§2.8–2.10).
8. **User-mode/hybrid cannot preserve the kernel/driver behaviour.** `qemu-arm`
   user-mode is Linux/BSD-guest only, not macOS-hosted, and still TCG on Apple
   Silicon; a host Linux kernel + ARM32 userland loses i.MX6 drivers, IPU/GPU,
   CAN/MOST and the DRA403 path. **Fact + Inference** (§3).
9. **Decision: QEMU TCG + savevm/resume remains the best real-behaviour lane.**
   A Dynarmic-in-QEMU research path is theoretically possible but is an estimated
   **12–24 person-months** for a research-grade result, would still be roughly
   **2–4× slower than native** (not near-native), and would still emulate every
   i.MX6 device while the IPU/GPU/DRA403 remain unmodelled. **Inference** (§6–7).

**One-line answer:** *There is no faster real-behaviour path on this Mac. The
only genuinely faster CPU engines are either user-mode (Dynarmic/Unicorn), tied
to a different board (Renode/Corellium/UTM), or a commercial i.MX6Q model with no
OS/display evidence (SkyEye). QEMU TCG + savevm remains the right choice; a
JIT-based full-system port is a multi-person-year research project, not a
drop-in speedup.*

---

## 1. CPU JIT libraries

### 1.1 Dynarmic (the serious A32/A64 JIT)

**What it is.** A dynamic recompiler for ARM, written in C++20, 0BSD-licensed.
Supported guest architectures: v3, v4, v4T, v5TE, v6K, v6T2, **v7A**, 32-bit v8,
64-bit v8. Supported hosts: **x86-64 and AArch64**, including native macOS.
**Fact** — README, <https://github.com/azahar-emu/dynarmic> (the actively used
fork; upstream is MerryMage/dynarmic).

**What it is not.** The same README states:

> “Only user-mode is emulated, there is no emulation of any other privilege
> levels.”

It also warns that FPSR state is approximate, misaligned loads/stores are not
always trapped, and the exclusive monitor may not match any real processor. It
is a CPU library with a “bring-your-own memory system” callback API, not a
machine. **Fact.**

**Who uses it.** Citra/Azahar (Nintendo 3DS, ARM11/A32) and yuzu/Suyu (Switch,
A64) are the best-known users; the Azahar fork is literally forked from
`CitraDynarmic`. Bridge32 (November 2026) uses Dynarmic to run 32-bit macOS/iOS
apps on arm64 macOS, translating A32 to A64 and bridging the 32-bit ABI to real
64-bit frameworks. That is strong evidence that Dynarmic’s A32 JIT works well on
Apple Silicon — **for user-mode apps**. **Fact** —
<https://forums.swift.org/t/bridge32-run-32-bit-macos-and-ios-apps-on-macos-27/90430>
(2026-11-03).

**Can it be paired with a full-system MMU/device model?** Not as shipped. Dynarmic
expects the caller to implement memory reads/writes and to handle `SVC` and
`ExceptionRaised`; it does not model EL1/EL0, the CP15 MMU, page tables, TLB,
domains, GIC, timers, or SMP. A full-system user would have to write all of that
plus the board. **Fact (API) + Inference (effort).** No public project does this
for i.MX6.

**Speed.** Dynarmic is a direct A32→A64 JIT and is markedly faster than an
interpreter; it is good enough for 3DS/Switch emulation on mobile-class hosts.
There is **no public benchmark** of Dynarmic in ARMv7 *system* mode running Linux
3.10/Qt, because that mode does not exist. **Unproven for this workload.**

### 1.2 VIXL

VIXL is Arm’s runtime code-generation library: A32/A64 **assemblers**, matching
**disassemblers**, and an **A64 simulator** (it simulates only instructions the
A64 assembler can emit). It is not a dynamic binary translator and cannot run a
guest OS. It is useful if you are writing a JIT backend, not as an emulator.
**Fact** — <https://github.com/Linaro/vixl> (README; project moved to
<https://gitlab.arm.com/runtimes/vixl>).

### 1.3 Unicorn

Unicorn is a CPU emulator built from QEMU’s TCG core: it exposes mapped memory,
register access and hooks, but no board, no MMU-faithful OS environment and no
devices. It is the engine used in this repo’s `repos/peugeot-nac-android-auto-fullscreen`
for executing original ARM fragments with Qt/I-O stubbed. It is not an OS runner
and offers no speed advantage over QEMU TCG — it *is* QEMU’s translator with a
library wrapper. **Fact** — <https://www.unicorn-engine.org/docs/>; local
`prove_arm.py` uses Unicorn 2.1.4.

### 1.4 QEMU TCG forks / LLVM backends

- **Mainline QEMU TCG** is the baseline: IR-based DBT, multi-threaded, direct
  block chaining, no LLVM execution backend. **Fact.**
- **QEMU `helper-to-tcg`** (RFC v1, 43 patches, Anton Johansson, 2024-11-21) uses
  LLVM at **build time** to translate C helper functions into TCG ops. It is not
  a faster runtime JIT; it simplifies instruction implementation. **Fact** —
  <https://lists.nongnu.org/archive/html/qemu-devel/2024-11/msg04035.html>.
- **HQEMU** (2012–2014) paired QEMU’s fast translator with an LLVM optimiser on a
  second thread; the authors report **2.6×–4.1× over QEMU** on SPEC CPU2006. It
  is a research prototype on an old QEMU, with no ARMv7 system-mode i.MX6 board
  and no macOS/Apple Silicon support. **Fact + Inference** —
  <https://github.com/sailfish009/hqemu>;
  <https://ieeexplore.ieee.org/document/6471968/>.
- **“35× faster than QEMU TCG”** (arXiv 2501.03427, 2025-01-06) is **not** a
  usable ARMv7 system emulator. The paper’s proof-of-concept is a RISC-V 64-bit
  **user-mode interpreter** (`riscv-um`) benchmarked on a 2-million-instruction
  no-branch loop; the 35× is against `qemu-riscv64` user-mode on that loop. The
  author explicitly says such a magnitude is unlikely in real emulation and
  proposes direct translation as future work. It does not implement ARM, Linux,
  MMU or devices. **Fact** — <https://arxiv.org/abs/2501.03427>.

**Conclusion:** there is no production LLVM-backed ARMv7 system JIT, and the
published “huge speedup” claims are user-mode/research results, not full-system
replacements. **Fact/Inference.**

### 1.5 Dolphin-style JIT

Dolphin’s JIT is a direct PowerPC→x86-64/AArch64 translator for GameCube/Wii. It
demonstrates that a hand-written direct JIT can be very fast, but it is
architecture-specific (PowerPC guest), not reusable for ARMv7, and has no
kernel/MMU/board model for i.MX6. **Fact** — <https://dolphin-emu.org/>. It is a
design reference, not a solution.

### 1.6 Is there any project combining a fast A32 JIT with an i.MX6 board?

**No public one found.** The pieces exist separately:

| Piece | What it has | What it lacks |
|---|---|---|
| QEMU `sabrelite` | i.MX6Q board, most SoC devices, real Linux boot | TCG only; no IPU/GPU/VPU |
| Dynarmic | fast A32/A64 JIT, macOS arm64 | EL1/MMU/GIC/board |
| SkyEye | i.MX6Q CPU model, LLVM DBT | OS/display evidence, macOS |
| Renode | Cortex-A9 full-system, Linux boot | i.MX6 board, GPU, speed |

No combination of these is a shipping product. **Fact (each row) + Inference
(no combination).**

---

## 2. Full-system emulators and simulators

### 2.1 Renode

**Facts.**

- Open source, Antmicro, .NET-based; native **macOS arm64** package since May
  2025 (`renode-latest.osx-arm64-portable.dmg`). Antmicro measured 2–3× over the
  old Rosetta/x86-64 build on an M4 Mac mini, but that is a host-architecture
  win, not a win over QEMU. **Fact** —
  <https://antmicro.com/blog/2025/05/native-64-bit-arm-host-support-in-renode>
  (2025-05-07).
- Supported boards include generic **Cortex-A9** and `cortex-a9_smp`; the
  **Zedboard/Zynq-7000** demo boots Linux on a Cortex-A9. Renode 1.17.0 (2026-11)
  adds “Armv7 test booting Linux on Zedboard/Cortex-A9 using the arm-experimental
  tlib backend”. **Fact** —
  <https://renode.readthedocs.io/en/latest/introduction/supported-boards.html>,
  <https://github.com/renode/renode/releases/latest>.
- Renode’s CPU engine (`tlib`) is **translation-based**, with the same
  disassemble → IR → optimise → register allocation → host-code pipeline as
  QEMU TCG. It is not a direct translator. **Fact** — Antmicro’s native-arm64
  article describes the five-step pipeline; `antmicro/tlib` is the engine.
- **No i.MX6 platform.** The “NXP I.MX” section lists only `colibri-vf61`,
  `imxrt1064`, `imxrt500`, `mimxrt1064_evk`, `mimxrt700_evk`, `mimxrt798s`,
  `nxp-frdm-imx8mplus`, `nxp-mimix8ml`, `vybrid`. There is no i.MX6Q/SABRE Lite
  board. **Fact** — supported-boards page.
- Default CPU performance is **100 MIPS**, configurable with
  `cpu PerformanceInMips`; it is a functional simulator, not cycle-accurate.
  **Fact** — <https://renode.readthedocs.io/en/latest/advanced/time_framework.html>.
- Renode’s KVM acceleration (September 2025) is for **x86/x86-64** guests on
  Linux x86-64 hosts; Arm KVM is listed as future work. It does not help on
  macOS. **Fact** — <https://antmicro.com/blog/2025/09/faster-renode-simulation-via-kvm>
  (2025-09-05).

**Assessment.** Renode could, in principle, be extended with i.MX6 UART, FEC,
SDHC, I2C, SPI, GPIO, GPT/EPIT and a simple framebuffer, and could boot the
kernel. But: (a) it has no i.MX6 board today; (b) its default 100 MIPS is below
QEMU TCG’s effective throughput on this host; (c) it has no IPU/Vivante GPU, so
Qt’s real display/GL path is absent; (d) it is functional, not cycle-accurate.
**Inference (strong):** it is not a faster path and would be a board-port project
for lower fidelity.

### 2.2 SkyEye (commercial “Tianmu”)

**Facts (vendor page, accessed 2026-11-28):**

- SkyEye is a hardware behaviour-level simulation platform; the commercial
  version uses **LLVM-based dynamic binary translation** and claims **>2000 MIPS**
  on a typical desktop. **Fact (vendor claim)** —
  <https://digiproto.com/product/31-en.html>.
- Supported processor table includes **CORTEX-A: AM335x, IMX6Q**, compiled with
  `arm-gcc`, with **Supported OS “/”** — unlike the ARM9/ARM11 rows, which list
  Linux. **Fact.**
- i.MX6-specific peripheral list: `imx6_uart` and `imx6q_analog` only. No IPU,
  framebuffer, Vivante GPU, VPU, SDHC, FEC or CAN model is listed. **Fact.**
- Hosts: Linux and Windows (Docker deployment is offered); no macOS arm64
  package or native Mac build is listed. **Fact.**
- Open-SkyEye (the community edition) is open source and continues at 1.3.6;
  the commercial i.MX6Q model is a separate product. **Fact** —
  <https://gitee.com/open-skyeye/>.

**Assessment.** This is the closest thing to a faster CPU model with i.MX6Q
support: 2000 MIPS is in the same order as a real 1 GHz Cortex-A9 and could be
several times QEMU TCG’s effective rate. But there is **no public evidence** that
the i.MX6Q model runs Linux 3.10, let alone Qt 5.5; the OS column is empty, and
there is no display/GPU model. Without an IPU/framebuffer, the Qt HMI cannot
render its real path. **Fact + Inference (strong).** Even if it booted Linux, it
would be a commercial, Linux/Windows-only, closed-model path with no savevm and
no macOS integration.

### 2.3 Wind River Simics

**Facts.**

- Simics supports **ARM Cortex-A9 (v7)** and Cortex-A7/A15 (v7A), and validates
  Linux on its targets. **Fact** —
  <https://www.windriver.com/products/simics/supported-targets>.
- Hosts: 64-bit Linux and 64-bit Windows 10/11; **no macOS**. **Fact** — same
  page / Intel Simics host requirements.
- The model library has no i.MX6 board; you would build a custom platform with
  Model Builder. **Fact (no i.MX6 in the listed targets) + Inference (custom
  board needed).**
- Commercial licence. **Fact.**

**Assessment.** Simics is a full-system functional simulator, not a near-native
CPU. A custom i.MX6 platform is possible but is a modelling project, has no
Vivante/IPU model, and does not run on macOS. **Inference.**

### 2.4 gem5

**Facts.**

- gem5 supports ARM full-system Linux boot (including ARMv7 kernels) and is
  widely used for architecture research. **Fact** —
  <https://www.gem5.org/documentation/general_docs/architecture_support/>.
- It is a microarchitectural simulator (cycle-level or timing models), not a
  fast functional emulator; expect it to be much slower than QEMU TCG. **Fact +
  Inference.**
- No i.MX6 board or Vivante/IPU models. **Fact (not in the model library) +
  Inference.**

**Assessment.** Useful for research on CPU behaviour, not for running Qt at
speed. Not a candidate.

### 2.5 OVP / Imperas

**Facts.**

- Imperas/OVP provides **Cortex-A9 MPCore fast processor models** with MMU, MPU,
  TCM, VFP and NEON. **Fact** — 2011 announcement:
  <https://ovpworld.org/arm-cortex-a9-mpcore-fast-processor-models-provided-by-imperas-and-ovp>.
- OVPsim is a full-system simulator using dynamic binary translation; Imperas
  claims **more than a billion simulated instructions per second** in some cases.
  **Fact (vendor claim)** — <https://en.wikipedia.org/wiki/OVPsim>;
  <https://www.ovpworld.org/>.
- Hosts: **x86 Windows and Linux only**. **Fact** — OVPsim/Imperas docs.
- Public OVP listings do not include an i.MX6 platform; a custom platform would
  be needed. **No evidence found + Inference.**
- Core simulator is proprietary; models are Apache-2.0; free for non-commercial
  use, commercial licence required. **Fact.**

**Assessment.** CPU-wise this could be competitive or faster than TCG, but there
is no i.MX6 board, no GPU/IPU, no macOS, and the platform work is on you. Not a
drop-in path.

### 2.6 Arm Fast Models / Fixed Virtual Platforms

**Facts.**

- Arm Fast Models include Cortex-A9 models, and there is a **VE Cortex-A9 FVP**
  (`FVP_VE_Cortex-A9`). **Fact** — Arm Fast Models/FVP reference guides,
  <https://developer.arm.com/documentation/100964/> and
  <http://infocenter.arm.com/help/topic/com.arm.doc.dui0575f/Chdbeibh.html>.
- Hosts: **Linux (AArch64/x86) and Windows (x86) only**; on macOS Arm provides a
  Docker-based workaround (`FVPs-on-Mac`), i.e. a Linux arm64 container, not a
  native Mac framework. **Fact** —
  <https://learn.arm.com/install-guides/fm_fvp/fm>,
  <https://github.com/Arm-Examples/FVPs-on-Mac>.
- No i.MX6 board; FVPs are Arm’s VE/MPS reference platforms. **Fact +
  Inference.**
- Commercial licence. **Fact.**

**Assessment.** A Cortex-A9 FVP can boot Linux, but it is not an i.MX6, has no
Vivante/IPU, runs in a Linux container on macOS, and is a functional model rather
than a near-native engine. Not a path.

### 2.7 Corellium

**Facts.**

- Corellium’s **CHARM** is a custom type-1 hypervisor for Arm, running on Arm
  servers (cloud on AWS Graviton, or on-prem appliances), virtualizing devices on
  their native architecture. **Fact** —
  <https://support.corellium.com/getting-started>,
  <https://www.corellium.com/platform>.
- **Arm2Arm** provides “transparent 32-bit translation for Android” so 32-bit
  apps/libraries run on 64-bit server hardware. This is **app/user-mode**
  translation, not an ARMv7 kernel. **Fact** — same getting-started page.
- Corellium’s models are iOS/Android and an IoT/Auto library (via Arm Virtual
  Hardware); no public i.MX6Q model or ARMv7 Linux kernel model. **Fact (model
  list) + Inference (no i.MX6).**
- Access is browser/CLI/API; deployments are cloud, private AWS, or on-prem
  appliances. It is not a local macOS hypervisor you can point at a NAC image.
  **Fact** — platform page.
- Commercial. **Fact.**

**Assessment.** Corellium is the most mature commercial Arm-on-Arm virtualization
on Apple Silicon-era hardware, but its value is native ARM64 kernel
virtualization. An ARMv7 i.MX6 kernel cannot be virtualized natively on Apple
Silicon (no AArch32 EL1) or on Graviton (Neoverse N1/V1: no AArch32 EL1). It
would have to emulate, and it has no i.MX6 model. **Inference (strong).** The
“32-bit translation” headline is about Android apps, not this OS.

### 2.8 UTM

**Facts.**

- UTM is a macOS frontend for QEMU (and Apple Virtualization). Its site says it
  uses Apple’s Hypervisor framework to run **ARM64** operating systems at near
  native speed, while “slower emulation” covers Intel x86/x64 **and ARM32**,
  MIPS, PPC and RISC-V. **Fact** — <https://getutm.app/>.
- Therefore an ARMv7 guest in UTM is QEMU TCG, with the same `sabrelite`-class
  device limits. UTM adds UI, snapshots and Apple Virtualization integration; it
  does not add a faster ARMv7 engine. **Fact + Inference.**

**Assessment.** Convenient, not faster. UTM’s snapshot support is a UX analogue
of savevm, but the CPU speed is the same TCG.

### 2.9 Apple Virtualization.framework

**Fact.** Apple’s Virtualization framework creates Linux VMs on Apple silicon
using **ARM64** images; it does not expose an AArch32 vCPU or 32-bit ARM guest
mode. **Fact** — <https://developer.apple.com/documentation/virtualization>;
Apple’s “Creating and running a Linux virtual machine” guide says to use ARM64
images on Apple silicon. It also provides a fixed virtio device set, not i.MX6
devices. **Fact.**

**Assessment.** Irrelevant for this guest. **Inference.**

### 2.10 libkrun / muvm

**Facts.**

- `libkrun` is a dynamic library for KVM (Linux), HVF (macOS/ARM64) and WHP
  (Windows, upcoming) microVMs; it provides a minimal virtio device set and is
  used by `crun`, `krunkit` and `muvm`. **Fact** —
  <https://github.com/libkrun/libkrun>.
- `muvm` runs programs in a libkrun microVM; on aarch64 it uses **FEX-Emu** (or
  Box64) for x86/x86-64 binaries via `binfmt_misc`, and GPU acceleration via DRM
  native context. **Fact** — <https://github.com/AsahiLinux/muvm>.
- Neither provides ARMv7 guest support, an i.MX6 board, or a macOS-native ARMv7
  hypervisor. **Fact + Inference.**

**Assessment.** Useful for ARM64 Linux microVMs and x86-on-ARM64 app translation;
wrong architecture and wrong device model for this guest.

---

## 3. User-mode vs full-system, and the “hybrid” idea

### 3.1 `qemu-arm` user-mode

**Facts.**

- QEMU user-mode supports **Linux and BSD guest userlands**; the host must
  provide the corresponding syscall ABI. macOS is **not** a supported
  user-mode host in current QEMU docs. **Fact** —
  <https://www.qemu.org/docs/master/user/main.html>.
- It runs a process, not a kernel: no drivers, no `/dev`, no MMU faults at EL1,
  no interrupts, no board. **Fact.**
- On Apple Silicon, user-mode always uses TCG (QEMU user-mode has no KVM/HVF
  accelerator), and Apple has no AArch32 EL0, so ARM32 code is translated. There
  is no hardware fast path. **Fact + Inference.**

**Assessment.** It cannot run the NAC kernel or its i.MX6 drivers, and on this Mac
it would not be faster than full-system TCG for CPU-bound Qt code. **Inference.**

### 3.2 Box64 / FEX / Rosetta

All three are **x86/x86-64 → ARM64** translators, not ARM32:

| Tool | Guest ISA | Host | Why it does not help |
|---|---|---|---|
| **Box64** | x86-64 Linux userland | ARM64 Linux | Wrong guest ISA; userland only |
| **Box86** | x86 32-bit Linux userland | ARM32/ARM64 | Wrong guest ISA; userland only |
| **FEX-Emu** | x86/x86-64 Linux userland | AArch64 | Wrong guest ISA; userland only |
| **Rosetta 2** | x86-64 macOS apps | Apple silicon | Wrong guest ISA; no ARM32, no kernel |
| **DynamoRIO** | user-mode process instrumentation | multiple | User mode; no OS/board |

**Fact** — Box64 README <https://github.com/ptitSeb/box64>, FEX
<https://fex-emu.com/>, Apple Rosetta docs, DynamoRIO
<https://dynamorio.org/overview.html>. None runs an ARMv7 kernel or i.MX6
drivers.

### 3.3 Could a hybrid (host Linux kernel + ARM32 userland) preserve enough behaviour?

**What it could preserve:** the Qt 5.5 libraries and application binaries, their
own logic, QML, and app-level IPC, if you provide a compatible ARM32 sysroot and
a framebuffer/offscreen Qt platform plugin.

**What it cannot preserve:**

- the shipped Linux 3.10 kernel and its i.MX6 drivers (`mxc_ipu`, `mxc_v4l2`,
  `galcore`/Vivante, `fec`, `sdhci-esdhc-imx`, `flexcan`, `imx-*`);
- `/dev/fb0` / IPU display timing, the DRA403 display co-processor and panels;
- Vivante GPU/EGL behaviour (the NAC uses software GL, but the display path still
  goes through i.MX6 IPU/framebuffer code);
- CAN/MOST/vehicle-network timing, tuner/audio, MFi;
- kernel-level behaviour that the HMI depends on (ioctls, sysfs, procfs,
  interrupts, clocks).

A shim layer for all of that is a **reimplementation of the drivers**, which is
exactly what “real behaviour” excludes. **Inference (strong).**

**And it is not faster on this Mac:** a host ARM64 Linux VM runs natively under
HVF, but ARM32 userland still needs TCG (no AArch32 EL0). On a Raspberry Pi 4
with a 64-bit kernel and `CONFIG_COMPAT`, ARM32 userland runs natively at EL0,
but you still do not have the i.MX6 kernel/drivers. **Fact + Inference.**

**Verdict:** the hybrid is an app-compatibility lab, not a NAC emulator.
**Inference.**

---

## 4. Known projects running NAC / i.MX6 Linux / Qt 5.5 under a faster emulator

**No public project found.** Searches covered GitHub, the Peugeot/NAC forums and
the general web on 2026-11-28. What exists is:

- **This repo’s QEMU TCG lane** (`sabrelite` + real kernel/rootfs + shims), plus
  Unicorn 2.1.4 fragment tests in
  `repos/peugeot-nac-android-auto-fullscreen/` (Qt/I-O stubbed; no OS boot).
  **Fact (local files).**
- **Firmware update/download tools** (`zeld/psa-update`, `sbz/peugeot-tools`,
  `ludwig-v/arduino-psa-nac_rcc_cirocco`) — not emulators. **Fact.**
- **SkyEye** advertises an i.MX6Q CPU model, but no public Linux/Qt demo.
  **Fact + Unproven.**
- **Renode** has Cortex-A9 Linux on Zedboard, but not i.MX6. **Fact.**
- **Corellium** translates 32-bit Android apps, not i.MX6 kernels. **Fact.**

No evidence of a private/NDA NAC emulator either; that is **unproven** and
unknowable from public sources.

---

## 5. Decision matrix

Speed is relative to the current QEMU TCG baseline on the owner’s M-series Mac
(6–8× slower than native; 54.7–66.6 s cold boot to carousel-ready; prior note
and `notes/STATUS-2026-11-28.md`). “Fidelity” = how much of the **shipped**
kernel, rootfs and device behaviour survives. Estimates are marked **est.**

| Tool / path | Type | ARMv7 guest? | i.MX6 device support | macOS arm64? | Expected speed vs QEMU TCG | Fidelity | Open source / cost | Main blocker |
|---|---|---|---|---|---|---|---|---|
| **QEMU TCG + savevm (baseline)** | Full-system DBT | **Yes** (v7A, Cortex-A9) | **Yes**: `sabrelite` (UART, FEC, SDHC, I2C, SPI, GPIO, GPT/EPIT, WDT, CCM/SRC, USB, FlexCAN, flash); **no IPU/GPU/VPU** | **Yes** (TCG) | **1×** (6–8× slower than native) | **High** for CPU/kernel/rootfs; medium for display (shim) | GPLv2, free | CPU speed; no AArch32 acceleration; IPU/GPU unmodelled |
| QEMU TCG tuned (MTTCG, `tb-size`, fewer devices) | Full-system DBT | Yes | Same | Yes | ~1.1–1.25× (est.) | High | GPLv2, free | Diminishing returns; guest boot work is bigger |
| **Dynarmic** (library) | User-mode JIT | **Yes** (v7A A32) | **No** | **Yes** (x86-64/AArch64; macOS) | CPU-only; no system mode to compare; likely 2–4× faster than TCG for pure A32 (**est.**) | **Low** (user-mode only; no EL1/MMU/board) | 0BSD, free | No system mode, MMU, GIC, devices |
| Dynarmic + QEMU `sabrelite` (hypothetical) | Hybrid JIT + QEMU devices | Yes, if system layer written | Reuse QEMU devices; IPU/GPU still absent | Yes (Dynarmic arm64 + QEMU) | 1.5–3× vs TCG end-to-end (**est.**); still 2–4× slower than native | Medium–high if done correctly; unproven | 0BSD + GPLv2; 12–24 person-months (**est.**) | Must write EL1/MMU/exceptions/GIC/timers/SMP + accelerator + savevm; no public project |
| **Unicorn** | CPU emulator (QEMU TCG core) | Yes (A32) | No | Yes | ~1× TCG per instruction; hooks add overhead | Low (no board/OS) | GPLv2, free | Not a system emulator; no devices |
| **VIXL** | Assembler/disassembler/A64 simulator | A32 assembler; A64 simulator | No | Yes (64-bit host) | n/a (not a DBT) | n/a | BSD-style, free | Not a translator; no system model |
| **HQEMU / LLVM DBT research** | Research DBT | ARM possible in principle | No | No | 2.6–4.1× over old QEMU on SPEC (**claimed**) | Medium if ported; unproven | Research code | Stale 2012 codebase; no ARMv7 system/i.MX6; correctness risk |
| **Renode** | Full-system functional simulator | **Yes** (Cortex-A9, ARMv7A) | **No i.MX6 board**; i.MX RT/i.MX8/Vybrid only; no IPU/GPU | **Yes** (native arm64 .dmg) | ~0.1–0.5× (default 100 MIPS; QEMU likely higher) | Medium (real kernel possible on Zynq; functional, not cycle-accurate) | MIT, free | No i.MX6 board; no GPU/IPU; slower; board-port effort |
| **SkyEye (commercial)** | Full-system LLVM DBT | **Yes** (Cortex-A, IMX6Q model) | **CPU + `imx6_uart` + `imx6q_analog` only**; no IPU/GPU/framebuffer | **No** (Linux/Windows) | CPU up to ~2–5× (vendor >2000 MIPS); end-to-end unproven | Low–medium (OS column “/”; no Linux/Qt evidence) | Commercial; Open-SkyEye 1.3.6 open source (no i.MX6Q evidence) | No OS/display evidence; no macOS; closed model; no savevm |
| **Wind River Simics** | Full-system functional simulator | Yes (Cortex-A9 v7) | No i.MX6 board; custom model needed; no Vivante/IPU | **No** (Linux/Windows x86-64) | ~0.3–1× (est.; functional, not near-native) | Medium if board built | Commercial | Board modelling; host; licence; no GPU |
| **gem5** | Microarchitectural simulator | Yes (ARMv7 full-system Linux) | No i.MX6; no GPU/IPU | Builds on macOS but Linux-centric (unproven) | **≪0.1×** (cycle/timing models) | High for CPU research; low for HMI | BSD, free | Far too slow; no board |
| **OVP / Imperas** | Full-system fast ISS | Yes (Cortex-A9 fast model, MMU/VFP/NEON) | No public i.MX6 platform; custom needed; no GPU | **No** (x86 Linux/Windows) | CPU maybe 1–3× (vendor >1 billion instr/s); end-to-end unproven | Medium if platform built | Proprietary; free non-commercial, commercial licence | Platform modelling; host; no GPU |
| **Arm Fast Models / FVP** | Full-system functional model | Yes (VE Cortex-A9 FVP) | No i.MX6 board; custom needed; no Vivante/IPU | Via Linux arm64 Docker only | ~0.3–1× (est.; functional) | Medium if board built | Commercial | Board modelling; host; licence; no GPU |
| **Corellium** | ARM64 native hypervisor + app translation | **No ARMv7 kernel**; 32-bit Android apps only | No i.MX6 model | No local app; browser/cloud/appliance | n/a for ARMv7 kernel; app translation fast | Low for this guest | Commercial | ARM64-only kernel virtualization; no i.MX6; not local macOS |
| **UTM** | QEMU frontend | **Yes**, via QEMU TCG | Same as QEMU `sabrelite`; no extra devices | **Yes** | ~1× (same TCG) | High (same QEMU) | Apache-2.0, free | No faster ARMv7 engine; convenience only |
| **Apple Virtualization.framework** | OS virtualization | **No** (ARM64 only) | No | Yes | n/a | n/a | Free with macOS | No AArch32, no custom i.MX6 devices |
| **libkrun / muvm** | MicroVM VMM (KVM/HVF) | **No** (Linux ARM64 guests) | No | libkrun HVF on macOS/ARM64, but ARM64 guests | n/a | n/a | Apache-2.0, free | No ARMv7/i.MX6; virtio-only |
| **`qemu-arm` user-mode / hybrid** | User-mode emulation | A32 userland only | No kernel/drivers | **No** (Linux/BSD guest; macOS host unsupported) | ~1× TCG on this Mac; n/a on macOS | **Low** (apps only; drivers shimmed) | GPLv2, free | No kernel/drivers; no macOS host; no speedup |
| **Box64 / FEX / Rosetta** | x86-64 → ARM64 user-mode | **No** (wrong ISA) | No | Yes (for x86-64 apps) | n/a | n/a | Open source / Apple | Wrong guest ISA; userland only |

**Reading the matrix:** the only rows with both “ARMv7 full-system” and “i.MX6
device support” are QEMU TCG and (partially) SkyEye. QEMU is the only one that
runs the shipped kernel/rootfs with a known-good `sabrelite` model on macOS.
SkyEye has the CPU model but no OS/display evidence and no macOS. Everything else
fails at least one hard requirement.

---

## 6. If a JIT-based path is theoretically possible: effort and what remains emulated

### 6.1 The only plausible design: Dynarmic as a QEMU accelerator

A research-grade design would add a QEMU accelerator (`-accel dynarmic`) or a
forked `sabrelite` machine whose vCPU runs Dynarmic, while QEMU keeps the device
models, memory API, monitor and savevm. This is more realistic than writing a
new emulator because QEMU already has the i.MX6 devices and the Linux boot path.

**What must be written that Dynarmic does not provide:**

| Layer | Work |
|---|---|
| **CPU system mode** | EL0/EL1, CP15, short-descriptor MMU, TLB, domains, permissions, aborts, exceptions, banked registers, CPSR/SPSR, undefined/SVC/IRQ/FIQ |
| **Interrupts/timers** | GIC CPU interface + distributor, i.MX6 GPT/EPIT, arch timer equivalent, WDT |
| **SMP** | per-core Dynarmic instances, exclusive monitors, IPIs, boot pen, coherency assumptions |
| **VFP/NEON** | Dynarmic covers A32 VFP/NEON to the extent needed by its emulators; the kernel’s exact VFP/NEON usage and state save/restore must be audited and wired |
| **Memory/MMIO** | QEMU MemoryRegion callbacks from Dynarmic’s memory interface; device MMIO, DMA, cache/TLB invalidation |
| **Accelerator integration** | QEMU vCPU thread model, `cpu_exec`, exit reasons, interrupt injection, VMState/savevm, gdbstub |
| **Board completeness** | QEMU `sabrelite` already has UART/FEC/SDHC/I2C/SPI/GPIO/GPT/EPIT/WDT/CCM/SRC/USB/FlexCAN/flash; IPU/GPU/VPU are still missing |
| **Display/GL** | keep the existing software-GL/offscreen shim; no Vivante GPU; Qt software rasterizer runs on the guest CPU |

**Effort estimate (Inference, unproven):**

- **Prototype that boots Linux to a shell:** 6–12 person-months for an
  experienced emulator/QEMU developer. The MMU/exception/SMP correctness is the
  hard part; Dynarmic’s user-mode-only API means a new system layer, not a flag.
- **Stable enough for Qt 5.5 + HMI + savevm:** 12–24 person-months total (1–2
  engineers, 12–24 months). This includes debugging kernel 3.10 assumptions,
  i.MX6 device quirks, and snapshot state.
- **Expected speed:** Dynarmic’s A32 JIT might be 2–4× faster than TCG for pure
  CPU code, but MMU/MMIO/interrupt overhead and Qt’s device waits dilute it.
  **1.5–3× end-to-end vs TCG** is a reasonable estimate; that is still **2–4×
  slower than native**, not near-native. **Unproven.**
- **Fidelity risk:** Dynarmic explicitly does not match the architecture in
  FPSR, misaligned accesses and exclusive monitors. Linux 3.10 and Qt may not
  hit those often, but a kernel/OS is a much harsher correctness test than a
  game. **Fact (limitations) + Inference (risk).**
- **Savevm:** QEMU’s device state can be reused, but the Dynarmic code cache and
  its CPU state need a new VMState implementation; TCG snapshots would not be
  compatible. This is a significant, often underestimated piece. **Inference.**

### 6.2 Alternative: port SkyEye’s i.MX6Q model

SkyEye already has an i.MX6Q CPU model and LLVM DBT at >2000 MIPS. To use it you
would need: a macOS arm64 port (not offered), a Linux 3.10 + Qt 5.5 BSP on the
model, and IPU/framebuffer/GPU/display models (not listed). The commercial model
is closed; the open-source Open-SkyEye 1.3.6 has no public i.MX6Q evidence. This
is **6–12 person-months + a commercial licence** at best, with no guarantee of
Qt. **Inference.**

### 6.3 Alternative: real hardware

A used NAC Wave 4 is the only perfect-fidelity, native-speed option; an i.MX6
SABRE Lite/Nitrogen6X is native but lacks the DRA403/panels/CAN/tuner/MFi and
needs a board port. The prior note covers this in detail. **Fact + Inference.**

### 6.4 What would still be emulated even on a successful JIT path

- Every i.MX6 peripheral (UART, FEC, SDHC, I2C, SPI, GPIO, GPT/EPIT, WDT, CCM,
  SRC, USB, FlexCAN, flash).
- The IPU display controller, Vivante GPU, VPU — **not modelled** in QEMU’s
  `sabrelite`; the project’s display path is already a shim.
- The DRA403 display co-processor, panels/touch, MOST/CAN vehicle network,
  tuner/audio, MFi coprocessor — not on any emulator.
- Timing: no cycle accuracy; Qt animations/frame pacing still depend on
  emulated time, not the real SoC.
- Snapshot/resume: a new accelerator needs its own state serialization.

So a JIT would make the **CPU** faster; it would not make the **board** more
real. **Inference.**

---

## 7. Recommendation

1. **Keep QEMU TCG + savevm/resume as the execution and fidelity lane.** It is
   the only option on this Mac that runs the shipped kernel, rootfs and
   `sabrelite` devices. The 6–8× CPU cost is real, but every alternative either
   cannot run ARMv7 at all, cannot run the shipped image, or is slower.
   **Fact + Inference.**
2. **Do not fund a Dynarmic full-system port expecting near-native speed.** It is
   a 12–24 person-month research project for an estimated 1.5–3× improvement,
   with correctness and savevm risk, and it still lacks IPU/GPU/DRA403.
   **Inference.**
3. **Do not buy a Pi 4/5 or an i.MX6 board for a drop-in speedup.** Pi 5 cannot
   run a 32-bit KVM guest (A76: AArch32 EL0 only); Pi 4 can, but only with a
   rebuilt `virt` kernel/DT, not the shipped image. An i.MX6 board is native but
   misses the NAC peripherals. **Fact + Inference** (prior note).
4. **If CPU speed is the goal, the practical lever is still QEMU/guest boot
   work** (MTTCG, `tb-size`, fewer devices, initramfs/systemd ordering) plus
   savevm for instant UX. The next 10–30% lives there, not in a new engine.
   **Inference.**
5. **Revisit only if the facts change:** a public Dynarmic system-mode project
   with MMU/GIC; a QEMU ARMv7 JIT accelerator; an Apple SoC with AArch32 EL1
   (none announced); SkyEye publishing Linux + Qt on i.MX6Q for macOS arm64; or
   Corellium adding ARMv7 kernel/custom i.MX6 models. **None exists today.**
   **Fact/Unproven.**

**One-line answer:** *QEMU TCG + savevm is still the best real-behaviour path.
The only faster CPU engines are user-mode JITs (Dynarmic/Unicorn) or
different-board simulators (Renode/Corellium/UTM); the one commercial i.MX6Q
model (SkyEye) has no OS/display evidence and no macOS. A JIT-based full-system
port is multi-person-year research, not a drop-in speedup.*

---

## Sources (accessed 2026-11-28 unless dated)

### Prior note / local evidence

- `notes/virtualization-2026-11-28.md` — Apple AArch32/HVF/KVM, KVM-on-Pi-4,
  real i.MX6 boards, cloud, QEMU TCG baseline.
- `notes/STATUS-2026-11-28.md` — cold-boot baseline (SMP=2 54.7/58.9 s; earlier
  SMP=4 63.0/66.6 s), owner boot budget, savevm direction.
- `firmware/w4-44.07.33.32/emulator/images/kernel.config` — Linux/arm 3.10.53;
  no PSCI, arch timer, virtio, PL011, PCI host, virtio-gpu.
- `repos/peugeot-nac-android-auto-fullscreen/prove_arm.py` — Unicorn 2.1.4
  fragment tests (Qt/I-O stubbed; no OS boot).

### Dynarmic / JIT libraries

- Dynarmic README — <https://github.com/azahar-emu/dynarmic>; upstream
  <https://github.com/MerryMage/dynarmic>. A32 v7A, x86-64/AArch64 hosts,
  macOS, 0BSD, “only user-mode is emulated”.
- Bridge32, Swift Forums (2026-11-03) —
  <https://forums.swift.org/t/bridge32-run-32-bit-macos-and-ios-apps-on-macos-27/90430>;
  uses Dynarmic to translate A32→A64 on Apple Silicon.
- Citra/Azahar Dynarmic fork — <https://github.com/azahar-emu/dynarmic> (forked
  from `CitraDynarmic`); yuzu/Suyu use Dynarmic for A64
  (<https://github.com/yuzu-emu/yuzu>).
- VIXL — <https://github.com/Linaro/vixl> (A32/A64 assemblers, A64 simulator;
  project moved to <https://gitlab.arm.com/runtimes/vixl>).
- Unicorn — <https://www.unicorn-engine.org/docs/>; “Beyond QEMU” —
  <https://www.unicorn-engine.org/docs/beyond_qemu.html>.
- QEMU `helper-to-tcg` RFC (2024-11-21) —
  <https://lists.nongnu.org/archive/html/qemu-devel/2024-11/msg04035.html>.
- HQEMU — <https://github.com/sailfish009/hqemu>;
  <https://ieeexplore.ieee.org/document/6471968/>.
- arXiv 2501.03427, “Boosting Cross-Architectural Emulation Performance by
  Foregoing the Intermediate Representation Model” (2025-01-06) —
  <https://arxiv.org/abs/2501.03427>.
- Dolphin — <https://dolphin-emu.org/> (PowerPC JIT; architecture-specific).

### Full-system emulators / simulators

- Renode supported boards —
  <https://renode.readthedocs.io/en/latest/introduction/supported-boards.html>
  (no i.MX6; Cortex-A9, Zedboard, i.MX RT/i.MX8/Vybrid).
- Renode 1.17.0/1.17.1 release —
  <https://github.com/renode/renode/releases/latest> (2026-11-23; Armv7 Linux
  on Zedboard/Cortex-A9, arm-experimental tlib backend).
- Renode native macOS arm64 —
  <https://antmicro.com/blog/2025/05/native-64-bit-arm-host-support-in-renode>
  (2025-05-07).
- Renode time framework (default 100 MIPS) —
  <https://renode.readthedocs.io/en/latest/advanced/time_framework.html>.
- Renode KVM acceleration (x86 only; Arm future work) —
  <https://antmicro.com/blog/2025/09/faster-renode-simulation-via-kvm>
  (2025-09-05).
- SkyEye commercial page (LLVM DBT >2000 MIPS; CORTEX-A IMX6Q; i.MX6 UART/
  analog; OS “/”; Linux/Windows) — <https://digiproto.com/product/31-en.html>.
- Open-SkyEye — <https://gitee.com/open-skyeye/> (community 1.3.6; commercial
  version separate).
- Wind River Simics supported targets (Cortex-A9 v7; Linux validated) —
  <https://www.windriver.com/products/simics/supported-targets>; host OS
  Linux/Windows —
  <https://www.intel.com/content/www/us/en/developer/articles/tool/simics-simulator.html>.
- gem5 architecture support (ARM full-system Linux) —
  <https://www.gem5.org/documentation/general_docs/architecture_support/>.
- Imperas/OVP Cortex-A9 fast models (MMU/VFP/NEON) —
  <https://ovpworld.org/arm-cortex-a9-mpcore-fast-processor-models-provided-by-imperas-and-ovp>
  (2011-10-26); OVPsim (>1 billion instr/s claim; Windows/Linux x86) —
  <https://en.wikipedia.org/wiki/OVPsim>; <https://www.ovpworld.org/>.
- Arm Fast Models install guide (Linux AArch64/x86, Windows x86) —
  <https://learn.arm.com/install-guides/fm_fvp/fm>; FVPs on macOS via Docker —
  <https://github.com/Arm-Examples/FVPs-on-Mac>; VE Cortex-A9 FVP reference —
  <http://infocenter.arm.com/help/topic/com.arm.doc.dui0575f/Chdbeibh.html>.
- Corellium platform (CHARM, Arm-native, cloud/appliance) —
  <https://www.corellium.com/platform>; getting started (Arm2Arm 32-bit Android
  translation) — <https://support.corellium.com/getting-started>.
- UTM (ARM64 near-native; ARM32 slower emulation) — <https://getutm.app/>.
- Apple Virtualization framework — <https://developer.apple.com/documentation/virtualization>;
  Linux VM guide (ARM64 images on Apple silicon) —
  <https://developer.apple.com/documentation/virtualization/creating-and-running-a-linux-virtual-machine>.
- libkrun (KVM/HVF/WHP microVMs) — <https://github.com/libkrun/libkrun>;
  muvm (libkrun + FEX/Box64 for x86 on aarch64) —
  <https://github.com/AsahiLinux/muvm>.

### User-mode / translation

- QEMU user-mode docs (Linux/BSD guests; macOS host not listed) —
  <https://www.qemu.org/docs/master/user/main.html>.
- Box64 — <https://github.com/ptitSeb/box64>; FEX — <https://fex-emu.com/>;
  Rosetta 2 —
  <https://developer.apple.com/documentation/apple-silicon/about-the-rosetta-translation-environment>;
  DynamoRIO — <https://dynamorio.org/overview.html>.

### QEMU board

- QEMU `sabrelite` docs (device list; no IPU/GPU/VPU) —
  <https://www.qemu.org/docs/master/system/arm/sabrelite.html>.
- QEMU `sabrelite` source —
  <https://github.com/qemu/qemu/blob/master/hw/arm/sabrelite.c>.

---

## What is still unproven

1. **Dynarmic system-mode performance on Linux 3.10 + Qt 5.5.** No such port
   exists publicly; the 1.5–3× end-to-end estimate is inference, not measurement.
2. **SkyEye i.MX6Q Linux/Qt support.** The vendor lists the CPU model but no OS;
   no public demo of Linux 3.10 or Qt 5.5 on it was found.
3. **Renode with an added i.MX6 board.** Whether it could boot the shipped kernel
   and run Qt at acceptable speed is untested; default 100 MIPS and no GPU make
   it unlikely to beat QEMU.
4. **Simics/OVP/Fast Models i.MX6 board effort.** All can model a Cortex-A9; none
   ships an i.MX6Q board or Vivante/IPU model. Effort is a modelling project.
5. **Corellium custom ARMv7 kernel/i.MX6 model.** CHARM is Arm64-native; no
   public ARMv7 kernel model or i.MX6 support was found.
6. **Any private/NDA NAC emulator.** Not knowable from public sources.
7. **Exact engineering effort for a Dynarmic+QEMU accelerator.** The 12–24
   person-month range is an estimate; a prototype could be cheaper, a stable
   savevm-capable port could be more expensive.
