# Near-native execution of the real NAC Wave 4 firmware — options and limits (2026-11-28)

**Status:** research note. No code, firmware, QEMU or guest changes were made for
this note. All web sources were accessed **2026-11-28** unless a publication date
is given.

**Question.** The real firmware is 32-bit ARMv7 (Freescale i.MX6 Quad /
Cortex-A9, Linux 3.10.53, Qt 5.5). Can it run as a near-native hardware VM, or
through a fast translation layer, on Apple Silicon macOS — instead of QEMU TCG
(measured here at roughly 6–8× slower than native)? The owner explicitly does
**not** want to rewrite the OS; the real kernel, rootfs and shipped binaries must
run.

**Evidence labels used below**

- **Fact** — stated by a source (URL/date given) or by a file in this repo.
- **Inference** — my reasoning from those facts; not directly measured.
- **Unproven** — no public evidence either way; would need an experiment.

---

## 0. Bottom line (short version)

1. **Apple Silicon cannot run an ARMv7 EL1 guest at all.** Apple cores do not
   implement AArch32 at EL0 or EL1, and Hypervisor.framework/QEMU `hvf` only
   virtualise AArch64 guests. There is no hypervisor switch, entitlement or QEMU
   flag that changes this. **Fact** (§1).
2. **KVM on ARM64 can run 32-bit ARM guests, but only on CPUs that implement
   AArch32 at EL1.** Apple, Cortex-A76 (Raspberry Pi 5), Neoverse N1 (Graviton 2,
   Ampere Altra) and all current server cores do **not**. Cortex-A72 (Raspberry
   Pi 4, Graviton 1) does. **Fact** (§2).
3. **Even on a Pi 4, the shipped NAC image cannot boot under KVM unchanged.**
   QEMU's KVM-capable ARM machine is `virt`, and the NAC 3.10.53 kernel is
   built without PSCI, ARM arch timer, virtio, PL011 or PCI — all confirmed in
   its own `kernel.config`. Making it KVM-bootable means a new kernel build,
   device tree and drivers: exactly the OS rewrite the owner excluded.
   **Fact + Inference** (§2.4).
4. **There is no production full-system ARMv7→AArch64 translator faster than
   QEMU TCG.** Box64/FEX/Rosetta/DynamoRIO are userland and/or wrong ISA; HQEMU
   and LLVM DBT are research, stale, and have no i.MX6 machine model. **Fact**
   (§3).
5. **Real i.MX6 hardware runs the CPU natively but is not a drop-in NAC.** A
   SABRE Lite/Nitrogen6X/Wandboard has the same SoC family, but not the NAC's
   DRA403 display co-processor, panels/touch, MOST/CAN, tuner/audio or MFi
   coprocessor; it needs board-port work and is unlikely to be faster
   end-to-end than TCG on an M-series Mac. **Inference** (§4).
6. **Cloud ARM64 does not provide a KVM lane for this.** Modern ARM64 server
   CPUs are AArch32-EL0-only or 64-bit-only, and AWS's 2026 nested-virtualisation
   launch is Intel-only (Graviton not supported). **Fact** (§5).

**Recommendation:** keep **QEMU TCG + savevm/resume** as the execution and
fidelity lane; use resume for instant UX and spend the boot budget on TCG/guest
boot work. Do not fund a KVM or native-hardware lane expecting a large speedup;
the only configurations that run the *shipped* image are TCG and a real NAC (or a
close i.MX6 board with porting). Details in §8.

---

## 1. Apple Silicon and 32-bit ARM guests

### 1.1 Does Apple Silicon implement AArch32 at EL0/EL1?

**Fact — no.** The Apple M1 reports `ID_AA64PFR0_EL1 = 0x1101000010111111`; the
low byte is `0x11`, i.e. EL0 = `0b0001` (AArch64 only) and EL1 = `0b0001`
(AArch64 only). This is the register dump in LLVM's `apple-m1` target review
(D92619, Dec 2020):
<https://reviews.llvm.org/D92619>.

The AArch64 SoC features table maintained by Marcin Juszkiewicz (generated
**2026-11-24**, derived from `/proc/cpuinfo`) lists Apple M1, M1 Pro/Max, M2,
M2 Pro/Max as AArch32 support **`NO,NO`** — neither EL0 nor EL1:
<https://marcin.juszkiewicz.com.pl/download/tables/arm-socs.html>.
Apple's M-series cores descend from the A14/A11-era 64-bit-only cores; every
Apple core since the A11 has dropped AArch32. Community reports agree
(“Apple Silicon has no support for 32-bit at all”):
<https://www.gamingonlinux.com/2026/09/asahi-linux-now-officially-supports-macs-with-the-m3-series-soc/>
(comment, 2026-09-07) and marcan's 2021 statement:
<https://news.ycombinator.com/item?id=27277351> (2021-05-25).

**Inference:** this is a hardware ISA/exception-level gap, not a macOS policy.
No guest OS, hypervisor or QEMU option can add AArch32 EL1.

### 1.2 Does Hypervisor.framework support 32-bit ARM guests?

**Fact — no AArch32 vCPU mode is exposed.** Apple's Hypervisor framework
documentation describes AArch64 vCPU and system-register APIs only
(`hv_vcpu_run`, `HV_SYS_REG_*`, GICv3/GICv2, EL2 nested virtualisation):
<https://developer.apple.com/documentation/hypervisor> and
<https://developer.apple.com/documentation/hypervisor/apple-silicon>.
There is no API to start a vCPU in AArch32 mode. Apple does not publish a
sentence saying “AArch32 is unsupported”; the evidence is the ID register value
above plus the framework's AArch64-only register interface. **Unproven in
Apple's own words, but not seriously in doubt.**

### 1.3 Does QEMU's `qemu-system-arm -accel hvf` exist?

**Fact — no.** QEMU's build system enables `CONFIG_HVF` only for
`aarch64-softmmu` and `x86_64-softmmu`; there is no HVF in `arm-softmmu`:
<https://github.com/qemu/qemu/blob/master/meson.build> (fetched 2026-11-28):

```meson
if cpu == 'aarch64'
  accelerator_targets += {
    'CONFIG_HVF': ['aarch64-softmmu'],
    ...
elif cpu == 'x86_64'
  accelerator_targets += {
    'CONFIG_HVF': ['x86_64-softmmu'],
```

So on macOS the only HVF-capable Arm binary is `qemu-system-aarch64`, and it
runs **AArch64 guests only**. QEMU made this explicit when Apple Silicon HVF
support was merged: the host probe rejects any CPU that advertises AArch32 at
EL0/EL1 (`target/arm/hvf/hvf.c`):

```c
/* Make sure we don't advertise AArch32 support for EL0/EL1 */
if ((GET_IDREG(&host_isar, ID_AA64PFR0) & 0xff) != 0x11) {
    return false;
}
```

Source: <https://github.com/qemu/qemu/blob/master/target/arm/hvf/hvf.c>
(fetched 2026-11-28). The original series (“hvf: Implement Apple Silicon
Support”, Alexander Graf, v11 posted **2021-09-15**) contains the same check and
the note “Verify that EL0 and EL1 do not allow AArch32 mode”:
<https://patchew.org/QEMU/20210915181049.27597-1-agraf@csgraf.de/>.

`qemu-system-aarch64 -M virt -cpu host,aarch64=off -accel hvf` is therefore not a
thing; `aarch64=off` is a KVM-only CPU property (QEMU's CPU-feature docs say the
`aarch64` feature “cannot be set to off under KVM unless running on a host CPU
type that supports running guests in AArch32”):
<https://qemu.readthedocs.io/en/master/system/arm/cpu-features.html>.

**Conclusion:** on this Mac, ARMv7 can only run under TCG. **Fact.**

---

## 2. Linux KVM and AArch32 guests on ARM64 hosts

### 2.1 Does KVM support 32-bit ARM guests?

**Fact — yes, conditionally.** KVM/arm64 exposes `KVM_CAP_ARM_EL1_32BIT`, and
userspace starts such a vCPU with the `KVM_ARM_VCPU_EL1_32BIT` feature. The
kernel documentation says:

> `KVM_ARM_VCPU_EL1_32BIT`: Starts the CPU in a 32bit mode. Depends on
> `KVM_CAP_ARM_EL1_32BIT` (arm64 only).

Source: Linux `Documentation/virt/kvm/api.rst`:
<https://github.com/torvalds/linux/blob/master/Documentation/virt/kvm/api.rst>.

The gate is a **CPU capability**, not a build option. `arch/arm64/kvm/arm.c`
advertises the capability only if `ARM64_HAS_32BIT_EL1` is present, and that
capability is derived from `ID_AA64PFR0_EL1.EL1 == AArch32`:

```c
/* arch/arm64/kernel/cpufeature.c */
{
    .desc = "32-bit EL1 Support",
    .capability = ARM64_HAS_32BIT_EL1,
    .matches = has_cpuid_feature,
    ARM64_CPUID_FIELDS(ID_AA64PFR0_EL1, EL1, AARCH32)
},
```

Sources:
<https://github.com/torvalds/linux/blob/master/arch/arm64/kernel/cpufeature.c>
and <https://github.com/torvalds/linux/blob/master/arch/arm64/kvm/arm.c>.

**Kernel config:** a normal arm64 host needs `CONFIG_VIRTUALIZATION=y` and
`CONFIG_KVM=y` (or `=m`). There is **no** separate “32-bit guest” Kconfig
symbol; support is runtime-probed. `CONFIG_COMPAT` is for 32-bit *host
userspace* at EL0, not for the guest. On a 32-bit ARM host the equivalent
support is `CONFIG_ARM_VIRT_EXT` + `CONFIG_KVM` in `arch/arm`, but that is not
the case here (host would be arm64).

**QEMU invocation:** `qemu-system-aarch64 -M virt -cpu host,aarch64=off -accel
kvm` (QEMU's Arm maintainer Peter Maydell, 2022-05-10):
<https://lists.libreplanet.org/archive/html/qemu-arm/2022-05/msg00271.html>.

### 2.2 Which SoCs expose AArch32 at EL1?

From the AArch64 SoC table (2026-11-24) and Arm TRMs:

| SoC / CPU | AArch32 support | 32-bit KVM guest? |
|---|---|---|
| Apple M1/M2 (Firestorm/Icestorm, Blizzard/Avalanche) | none (`NO,NO`) | **No** |
| Arm Cortex-A72 (BCM2711 / Raspberry Pi 4; Graviton 1) | EL0–EL3 | **Yes** |
| Arm Cortex-A76 (BCM2712 / Raspberry Pi 5) | **EL0 only** | **No** |
| Arm Neoverse N1 (Graviton 2, Ampere Altra) | **EL0 only** | **No** |
| Arm Neoverse V1/V2 (Graviton 3/4) | EL0 / none | **No** |
| Arm Cortex-A53/A57/A72/A73/A75 (older v8) | typically EL0–EL3 | Yes (per core) |
| Arm Cortex-A710/A720, Cortex-X2/X3/X4, Neoverse N2 | EL0 only or none | **No** |
| Ampere Ampere1/1a (AC03/AC04) | v8.6; check per SKU | Unproven here |

Key sources:

- Cortex-A76 TRM: “AArch32 execution state at Exception level EL0 only.
  AArch64 execution state at all Exception levels (EL0–EL3).”
  <https://developer.arm.com/documentation/100798/0401/>
- QEMU's `cortex-a76` model comment: “the A76 only supports AA32 at EL0, so the
  AA32-only EL1 id registers do not exist” (2019):
  <https://lists.gnu.org/archive/html/qemu-devel/2019-02/msg06421.html>
- Marcin Juszkiewicz's table (BCM2711 `EL0-EL3`, BCM2712 `EL0`, Neoverse-N1
  `EL0`, Apple `NO,NO`; generated 2026-11-24):
  <https://marcin.juszkiewicz.com.pl/download/tables/arm-socs.html>
- Kernel doc “Asymmetric 32-bit SoCs” (2021-05-17) explains the EL0-only and
  mixed-core cases:
  <https://docs.kernel.org/arch/arm64/asymmetric-32bit.html>

**Fact:** Raspberry Pi 4 (BCM2711, Cortex-A72) is the cheapest widely available
board that satisfies the EL1 requirement. Raspberry Pi 5 (BCM2712, Cortex-A76)
does **not**, despite being newer and faster.

### 2.3 Is this actually used on a Pi 4?

**Fact — yes.** The Raspberry Pi 4 64-bit kernel has had KVM enabled since the
5.10 series (`CONFIG_VIRTUALIZATION=y`, `CONFIG_KVM=y` in
`arch/arm64/configs/bcm2711_defconfig`, commit `a4aef63`):
<https://github.com/raspberrypi/linux/commit/a4aef6343e0a7b59545e158e4698af63ad3c132d>.
A QEMU user on 2021-01-08 describes running a **32-bit ARM OS guest under KVM on
a Raspberry Pi 4 host** with `qemu-system-aarch64 -cpu host,aarch64=off`:
<https://lists.nongnu.org/archive/html/qemu-discuss/2021-01/msg00003.html>.
Jan Kiszka's 2019 “KVM works on RPi4” thread confirms the hardware/kernel side:
<https://lore-kernel.gnuweeb.org/kvmarm/20190826083806.GA12352@e113682-lin.lund.arm.com/t/>.

So a Pi 4 can run *a* 32-bit guest at near-native CPU speed. The question is
whether it can run **this** guest.

### 2.4 The blocker: the shipped NAC kernel is not a KVM guest kernel

QEMU's KVM-capable Arm machine is `virt`; `sbsa-ref` explicitly refuses KVM
(`“sbsa-ref: KVM is not supported for this machine”`), and the `sabrelite`
board is a fixed i.MX6/Cortex-A9 model with no KVM machine type (KVM also
requires `-cpu host`). Source:
<https://github.com/qemu/qemu/blob/master/hw/arm/virt.c>,
<https://github.com/qemu/qemu/blob/master/hw/arm/sbsa-ref.c>,
<https://github.com/qemu/qemu/blob/master/hw/arm/sabrelite.c> (fetched
2026-11-28).

The NAC kernel's own config (`firmware/w4-44.07.33.32/emulator/images/kernel.config`,
Linux/arm 3.10.53) contains:

```
# CONFIG_HAVE_ARM_ARCH_TIMER is not set
# CONFIG_ARM_PSCI is not set
# CONFIG_VIRTIO_MMIO is not set
```

and has **no** `CONFIG_VIRTIO_PCI`, `CONFIG_SERIAL_AMBA_PL011`,
`CONFIG_PCI_HOST_GENERIC` or `CONFIG_DRM_VIRTIO_GPU`; it does have
`CONFIG_ARM_GIC=y`, `CONFIG_FB_MXS=y`, `CONFIG_DRM_VIVANTE=m`,
`CONFIG_SOC_IMX6Q=y`, `CONFIG_SERIAL_IMX=y`.

`virt` under KVM gives the guest a GICv2/v3, an ARM arch timer, PSCI, PL011 and
virtio-mmio/PCI devices. **Inference (strong):** the shipped kernel cannot boot
there:

- no PSCI → no standard secondary-CPU bring-up under KVM;
- no arch timer → no KVM virtual timer clocksource;
- no virtio → no root disk, no console, no GPU;
- no PL011/PCI → no early console or PCI.

The `sabrelite` machine cannot be used with KVM, and no KVM-capable i.MX6
machine exists in QEMU. Making this work would require **a new kernel build, a
new device tree and new drivers** (or a new QEMU KVM machine that reproduces
i.MX6 devices and the kernel's non-PSCI SMP path). That is the “rewrite the OS”
option the owner excluded. **This is the decisive finding.**

A further, smaller point: KVM exposes the host's MIDR (e.g. Cortex-A72), not a
Cortex-A9; i.MX6-specific SMP/errata paths in a 3.10 kernel would need auditing.
**Inference.**

---

## 3. Translation/JIT approaches

### 3.1 QEMU TCG (the current lane)

**Fact.** TCG is QEMU's portable JIT: guest basic blocks are translated to host
code and cached, with direct chaining between translation blocks. It is
multi-threaded (MTTCG) and supports `-accel tcg,thread=multi,tb-size=N`. The
cache is a flat translation-block buffer, not a persistent “region cache”;
there is no LLVM backend in mainline QEMU. **Fact:** QEMU's TCG plugin API
(`docs/devel/tcg-plugins.rst`) is for **passive instrumentation** — plugins
“are unable to change the system state, only monitor it passively” — so plugins
do not accelerate execution:
<https://www.qemu.org/docs/master/devel/tcg-plugins.html>.

**Measured here:** the project baseline is 54.7–66.6 s cold boot to
`NAC_RT_COMBINED_CAROUSEL_READY` on an M-series Mac with QEMU 11.1.3
(SMP=2: 54.7/58.9 s, `evidence/tboot4/smp2-r{2,3}.json`; earlier SMP=4:
63.0/66.6 s, `evidence/boot-bench/falcon-base-smp4*.json`;
`notes/STATUS-2026-11-28.md`).
The owner's working figure for TCG vs native is **6–8× slower**; literature and
vendor guidance commonly quote 5–10× for CPU-bound work (e.g.
<https://escholarship.org/content/qt9kz3947h/qt9kz3947h.pdf>: “QEMU … 5-10X
slowdown over bare-metal”). Treat 6–8× as the project's empirical figure, not a
universal constant.

**Tuning that is real but modest:** MTTCG (`thread=multi`, already the default
for SMP guests), a larger `tb-size`, `-cpu max` instead of a minimal CPU model,
fewer devices, and guest-side boot reductions. Expect single-digit to ~25%
end-to-end, not 2×. **Inference.**

### 3.2 LLVM/HQEMU-style DBT

**Fact.** HQEMU (2012–2014) pairs QEMU's fast translator with an LLVM optimiser
on a separate thread. The authors report **2.6×–4.1× over QEMU** on SPEC
CPU2006 (IEEE TPDS 2014; project page:
<https://github.com/sailfish009/hqemu>). It is a research prototype on an old
QEMU, with no ARMv7 system-mode + i.MX6 device model and no macOS/Apple Silicon
support. Porting it to modern QEMU and this machine would be a multi-month
project with unproven correctness. **Fact + Inference.**

Other LLVM DBT work (e.g. “Efficient LLVM-Based Dynamic Binary Translation”,
VEE 2021, <https://home.cit.tum.de/~engelke/pubs/2104-vee.pdf>) reports low
overhead in research settings, but is not a shipping full-system ARMv7
emulator. **Unproven for this use case.**

### 3.3 Userland translators — all wrong ISA or wrong scope

| Tool | What it does | Why it does not help |
|---|---|---|
| **Box64** | x86-64 **Linux userland** binaries on ARM64 (`README`: “Linux Userspace x86-64 Emulator”) <https://github.com/ptitSeb/box64> | Wrong guest ISA; no kernel, no devices |
| **FEX-Emu** | x86/x86-64 **userland** on AArch64 <https://fex-emu.com/> | Wrong guest ISA; userland only |
| **Rosetta 2** | x86-64 macOS apps on Apple silicon; Rosetta for Linux is x86-64 userland in a VM <https://developer.apple.com/documentation/apple-silicon/about-the-rosetta-translation-environment> | x86-64 only; no ARM32, no full system |
| **DynamoRIO** | user-mode process virtual machine / instrumentation <https://dynamorio.org/overview.html> | User mode only; no OS boot, no devices |
| **QEMU TCG plugins** | instrumentation hooks | Passive; no speedup |
| **Unicorn** | QEMU-derived CPU emulator library | No board/devices; not an OS runner |

### 3.4 Full-system commercial models

Wind River Simics, Arm Fast Models and Imperas OVP can model ARMv7 SoCs and boot
Linux, but they are licensed, target developer boards (not the NAC), and their
speed varies from slow functional models to faster JIT models. No evidence of a
NAC/i.MX6 Wave 4 model, and none runs on macOS as a drop-in. **Unproven / not
recommended.**

### 3.5 Is there any other full-system ARMv7→AArch64 translator?

**No public production one.** The realistic set is QEMU TCG (mature, full
system, i.MX6 `sabrelite` model) and QEMU KVM (fast, but only `virt` and only
with a virtualizable guest kernel). Everything else is userland, research or
commercial board modelling. **Fact/Inference.**

---

## 4. Real hardware

### 4.1 i.MX6 boards

| Board | SoC / RAM | Approx. price (2026) | Notes |
|---|---|---|---|
| **SABRE Lite / BD-SL-i.MX6** | i.MX6Q quad 1 GHz, 1 GB DDR3 | **$189.95** list (Boundary Devices) | Closest to the `sabrelite` QEMU model; Ethernet, USB, SATA, LVDS/HDMI, CAN |
| **Nitrogen6X** | i.MX6Q, 1–2 GB | ~$250 (varies) | More peripherals; same SoC family |
| **Wandboard Quad** | i.MX6Q, 1–2 GB | used ~$50–100; discontinued | Cheap second-hand option |
| **Used NAC Wave 4 unit** | the real thing | used market, price/availability unproven | 100% fidelity, but no debug/script hooks |

Price source (SABRE Lite $189.95):
<https://pdf.datasheet.support/29c12553/boundarydevices.com/NIT6X_ENC.html>;
board page: <https://boundarydevices.com/product/bd-sl-i-mx6>.

### 4.2 What a native i.MX6 board would and would not give

**Would give:** native Cortex-A9 CPU (no translation), the i.MX6 IPU display
controller, Vivante GPU, GIC, GPT, FEC, USDHC, CAN controllers — i.e. the
hardware the shipped kernel was built for (`CONFIG_FB_MXS=y`,
`CONFIG_DRM_VIVANTE=m`, `CONFIG_SOC_IMX6Q=y`).

**Would still be missing / need work:**

- **TI Jacinto DRA403 display co-processor and the NAC's HD panels/touch.**
  The NAC board has a separate Jacinto display SoC (`notes/FINDINGS.md`); a
  SABRE Lite has no DRA403. The HMI's real display path therefore still needs
  emulation, a shim, or a panel/board port.
- **MOST/CAN vehicle network, tuner, audio codec, MFi coprocessor** — none of
  the NAC's car-specific peripherals are on a dev board.
- **Device tree / bootloader port.** The NAC kernel/DT is built for the NAC
  board; a SABRE Lite needs DT changes and a U-Boot/blank-flash boot flow.
- **Speed.** A 1 GHz Cortex-A9 is slow by 2026 standards; for the Qt/QML HMI it
  is unlikely to beat an M-series Mac running TCG by much, and it loses the
  snapshot/debug convenience. **Inference.**

**Verdict:** good for hardware-level validation (IPU, CAN, real timing), not a
fast daily driver for the owner's goal.

### 4.3 Raspberry Pi 4/5

- **Pi 4 (BCM2711, A72):** AArch32 EL1 present, KVM works. But you get QEMU's
  `virt` board, not `sabrelite`; the guest must be a virtio/PSCI guest. The
  shipped NAC kernel is not (see §2.4). Cost: 4 GB model ~$120 in 2026
  (<https://www.adafruit.com/product/4296>), plus PSU/SD/case.
- **Pi 5 (BCM2712, A76):** **cannot** run a 32-bit KVM guest (AArch32 EL0 only).
  It can run a 32-bit *userland* on a 64-bit kernel, which is not enough for an
  ARMv7 kernel.

---

## 5. Remote / cloud

### 5.1 ARM64 cloud hosts with AArch32 EL1 + KVM

**Fact — effectively none.**

- AWS Graviton 2/3/4 use Neoverse N1/V1/V2: AArch32 at EL0 only or none.
- Ampere Altra (Oracle A1, Hetzner CAX, Equinix) is Neoverse N1: EL0 only.
- AWS's nested-virtualisation launch (Feb 2026) supports **Intel C8i/M8i/R8i
  only**; “Graviton instances are not currently supported”, so even a
  hypothetical AArch32-capable Graviton could not expose `/dev/kvm`:
  <https://aws.amazon.com/about-aws/whats-new/2026/02/amazon-ec2-nested-virtualization-on-virtual/>,
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/amazon-ec2-nested-virtualization.html>,
  <https://infoq.com/news/2026/03/aws-ec2-nested-virtualization>.
- AWS Graviton 1 (A1, Cortex-A72) would satisfy the CPU requirement, but A1 is
  old/limited and still does not expose nested KVM. **Fact + Inference.**

### 5.2 On-prem / colocated board + streaming

The only realistic remote near-native CPU option is a **Raspberry Pi 4 (or
RK3399-class A72 board) on your LAN**, running QEMU/KVM with a 32-bit guest, and
streaming the guest display to the Mac:

- QEMU's built-in **VNC** server (`-vnc`) over LAN/Tailscale: simplest, fine for
  UI, ~20–60 ms interactive latency on wired LAN. **Inference.**
- **SPICE** (if built) or a VNC client with audio; no special hardware.
- HDMI capture card + PiKVM-style streamer: lowest-level, but more hardware.
- For CAN/vehicle timing, streaming is not representative; use the board
  locally.

But this still runs the **virt** board, not the NAC board, and still needs a
kernel/DT port. **So remote does not solve the fidelity problem.**

---

## 6. Decision matrix

Speed is relative to the current QEMU TCG baseline on the owner's M-series Mac
(54.7–66.6 s cold boot; SMP=2 is the current default). “Fidelity” means how much of the **shipped** kernel, rootfs
and device behaviour is preserved.

| Option | Expected CPU speed | Fidelity | Hardware / cost | Works on this Mac? | Main blocker |
|---|---|---|---|---|---|
| **QEMU TCG + savevm/resume (baseline)** | 6–8× slower than native; 55–67 s cold boot, seconds to resume (target ≤5 s) | **High**: real kernel + rootfs + `sabrelite` devices; IPU/GPU still unmodelled | $0 | **Yes** | Execution speed; no AArch32 acceleration |
| QEMU TCG tuned (MTTCG, `tb-size`, fewer devices) | ~5–7× slower (est. +10–25%) | High (same as baseline) | $0 | Yes | Diminishing returns; guest boot work is the bigger lever |
| QEMU TCG + HQEMU/LLVM fork | 2–4× faster than TCG in research (≈2–3× slower than native) | High *if* ported; unproven on ARMv7 system mode | Months of engineering; no product | Unproven | Stale 2012 codebase; no i.MX6 machine; correctness risk |
| QEMU `hvf` (AArch64) for ARMv7 guest | n/a | n/a | $0 | **No** | Apple has no AArch32 EL0/EL1; HVF is AArch64-only |
| QEMU KVM on Apple silicon (macOS or Asahi Linux) | n/a | n/a | $0 | **No** | Same ISA gap; Asahi runs on the same Apple cores |
| QEMU KVM on Raspberry Pi 4 (`virt`, 32-bit guest) | Near-native A72 1.5 GHz; maybe 1.5–3× TCG end-to-end (est.) | **Low for unchanged image** (different board, no PSCI/arch timer/virtio in NAC kernel); medium if userland-only | ~$120–150 + PSU/SD | No (remote) | Needs a new kernel + DT + drivers; not the shipped OS |
| QEMU KVM on Pi 5 / Graviton 2 / Altra | n/a | n/a | — | No | AArch32 EL0 only (A76/N1) or none |
| Cloud ARM64 KVM | n/a | n/a | — | No | No AArch32 EL1 on modern server CPUs; no nested KVM on Graviton |
| Native i.MX6 SABRE Lite / Nitrogen6X | Native 1 GHz A9; likely ≈ TCG for HMI (est.) | **Medium**: same SoC, but missing DRA403/panels/touch/MOST/CAN/tuner/MFi; DT port | $190+ (SABRE Lite), ~$250 (Nitrogen6X), used Wandboard $50–100 | No (local board) | Board port; missing NAC peripherals; slower than expected |
| Real used NAC Wave 4 unit | Native (reference) | **Perfect** | Used market; price/availability unproven | No (local unit) | No debug/script injection; cost/availability |
| Rewrite/port the OS to AArch64 | Native | Low (not the shipped binaries) | Months | Yes | Explicitly excluded by owner |

---

## 7. What is still unproven

These are the claims that need measurement, not more web research:

1. **Exact end-to-end speedup of Pi 4 KVM vs M1 TCG for this workload.** No
   public report exists because the NAC kernel cannot boot under `virt`
   unchanged. Estimate only.
2. **Whether a minimal KVM port could boot the *userspace* rootfs** on `virt`
   with a rebuilt 32-bit kernel (PSCI + arch timer + virtio + PL011 +
   virtio-gpu). This is a kernel/DT project, not a QEMU flag; it would prove or
   kill the “Pi 4 KVM” lane.
3. **Whether the HMI can render on a SABRE Lite's IPU/panel path** without the
   DRA403 display co-processor. The QEMU lane currently works around the
   missing IPU/GPU with an offscreen/software path; real hardware behaviour is
   untested.
4. **Apple's explicit statement on AArch32.** Apple does not publish one; the
   ID-register dump and HVF behaviour are the evidence.
5. **Any full-system ARMv7 JIT with i.MX6 device models faster than TCG.**
   None found in public sources.

Cheap experiments that would settle the useful parts:

- On a Pi 4: `qemu-system-aarch64 -M virt -cpu host,aarch64=off -accel kvm`
  with a stock 32-bit Debian/Ubuntu ARM kernel → confirms the KVM lane works.
  (~30 min.)
- Try the NAC `zImage` + `board-headless.dtb` on that same command → expected
  immediate failure (no PSCI/arch timer/virtio); this is the decisive
  “unchanged image” test. (~1 h.)
- If that fails, rebuild the NAC kernel with `CONFIG_ARM_PSCI`,
  `CONFIG_ARM_ARCH_TIMER`, `CONFIG_VIRTIO_*`, `CONFIG_SERIAL_AMBA_PL011`,
  `CONFIG_PCI_HOST_GENERIC` and a `virt` DT → a multi-day port; only worth it
  if the owner accepts a non-shipped kernel.

---

## 8. Recommendation for the owner's goal

**Goal:** fast, real behaviour, mostly on macOS, without rewriting the OS.

1. **Stay on QEMU TCG for execution and fidelity.** It is the only option on
   this Mac that runs the shipped kernel, rootfs and `sabrelite` device model.
   The 6–8× CPU cost is real, but the alternatives either cannot run ARMv7 at
   all (HVF/KVM on Apple silicon) or cannot run the shipped image (KVM on
   `virt`).
2. **Make “fast” mean “instant resume”, not “faster CPU”.** The savevm/snapshot
   lane is the intended path to a restore measured in seconds (owner target:
   ≤5 s, stretch ≤3 s, `notes/STATUS-2026-11-28.md` T-BOOT-5); that is the
   practical answer to the 55–67 s cold boot. Keep cold boot for acceptance,
   use resume for daily work.
3. **Spend the remaining boot budget on TCG/guest boot work** (MTTCG, `tb-size`,
   fewer devices, initramfs/systemd ordering). This is where the next 10–30%
   lives; a hardware lane is not.
4. **Do not buy a Pi 4/5 or an i.MX6 board expecting a drop-in speedup.**
   - Pi 5: impossible (A76 has no AArch32 EL1).
   - Pi 4: possible only with a rebuilt kernel/DT and the `virt` board; it
     stops being the real firmware.
   - i.MX6 SABRE Lite: native CPU but missing the NAC's DRA403/panels/CAN/
     tuner/MFi; board-port work and likely no faster for the HMI.
5. **If a hardware reference is still wanted,** buy a **used NAC Wave 4 unit**
   (perfect fidelity, native speed) or a **cheap used Wandboard/SABRE Lite**
   for driver/peripheral validation — not as the daily emulator.
6. **Revisit only if the facts change:** an Apple SoC with AArch32 EL1 (none
   announced), a QEMU KVM-capable i.MX6 machine plus a PSCI/arch-timer kernel
   port, or a production full-system ARMv7 JIT with i.MX6 devices (none today).

**One-line answer:** *Near-native ARMv7 on this Mac is impossible; the fastest
path that still runs the real binaries is QEMU TCG, made to feel instant with
savevm/resume. KVM and native boards require a different kernel/board and do not
preserve the shipped firmware.*

---

## Sources (accessed 2026-11-28 unless dated)

**Apple / ISA**

- Apple Hypervisor framework docs — <https://developer.apple.com/documentation/hypervisor>
- Apple Hypervisor, Apple Silicon — <https://developer.apple.com/documentation/hypervisor/apple-silicon>
- Apple, About the Rosetta translation environment —
  <https://developer.apple.com/documentation/apple-silicon/about-the-rosetta-translation-environment>
- LLVM D92619, Apple M1 `ID_AA64PFR0_EL1` dump (Dec 2020) —
  <https://reviews.llvm.org/D92619>
- Marcin Juszkiewicz, AArch64 SoC features table (generated 2026-11-24) —
  <https://marcin.juszkiewicz.com.pl/download/tables/arm-socs.html>
- HN/Asahi statements on no AArch32 (2021-05-25, 2026-09-07) —
  <https://news.ycombinator.com/item?id=27277351>,
  <https://www.gamingonlinux.com/2026/09/asahi-linux-now-officially-supports-macs-with-the-m3-series-soc/>

**QEMU**

- QEMU build system, `CONFIG_HVF` targets —
  <https://github.com/qemu/qemu/blob/master/meson.build>
- QEMU Arm HVF host probe (AArch32 rejection) —
  <https://github.com/qemu/qemu/blob/master/target/arm/hvf/hvf.c>
- QEMU “hvf: Implement Apple Silicon Support” v11 (2021-09-15) —
  <https://patchew.org/QEMU/20210915181049.27597-1-agraf@csgraf.de/>
- QEMU Arm CPU features (`aarch64=off`, KVM-only) —
  <https://qemu.readthedocs.io/en/master/system/arm/cpu-features.html>
- QEMU `virt` board docs (KVM, GIC, virtio-gpu) —
  <https://www.qemu.org/docs/master/system/arm/virt.html>
- QEMU `sabrelite` board source —
  <https://github.com/qemu/qemu/blob/master/hw/arm/sabrelite.c>
- QEMU TCG plugins docs — <https://www.qemu.org/docs/master/devel/tcg-plugins.html>

**Linux/KVM**

- `Documentation/virt/kvm/api.rst` (`KVM_ARM_VCPU_EL1_32BIT`) —
  <https://github.com/torvalds/linux/blob/master/Documentation/virt/kvm/api.rst>
- `arch/arm64/kernel/cpufeature.c` (`ARM64_HAS_32BIT_EL1`) —
  <https://github.com/torvalds/linux/blob/master/arch/arm64/kernel/cpufeature.c>
- `arch/arm64/kvm/arm.c` (capability gate) —
  <https://github.com/torvalds/linux/blob/master/arch/arm64/kvm/arm.c>
- Kernel doc, Asymmetric 32-bit SoCs (2021-05-17) —
  <https://docs.kernel.org/arch/arm64/asymmetric-32bit.html>
- Peter Maydell on AArch32 EL1 requirement (2022-05-10) —
  <https://lists.libreplanet.org/archive/html/qemu-arm/2022-05/msg00271.html>
- 32-bit ARM guest under KVM on Raspberry Pi 4 (2021-01-08) —
  <https://lists.nongnu.org/archive/html/qemu-discuss/2021-01/msg00003.html>
- Jan Kiszka, “KVM works on RPi4” (2019-06-29) —
  <https://lore-kernel.gnuweeb.org/kvmarm/20190826083806.GA12352@e113682-lin.lund.arm.com/t/>
- Raspberry Pi kernel `bcm2711_defconfig` KVM commit —
  <https://github.com/raspberrypi/linux/commit/a4aef6343e0a7b59545e158e4698af63ad3c132d>
- Arm Cortex-A76 TRM (AArch32 at EL0 only) —
  <https://developer.arm.com/documentation/100798/0401/>
- QEMU `cortex-a76` model comment (2019) —
  <https://lists.gnu.org/archive/html/qemu-devel/2019-02/msg06421.html>

**Translation / tools**

- HQEMU project — <https://github.com/sailfish009/hqemu>;
  IEEE TPDS 2014, “Efficient and Retargetable Dynamic Binary Translation on
  Multicores” — <https://ieeexplore.ieee.org/document/6471968/>
- LLVM DBT paper (VEE 2021) — <https://home.cit.tum.de/~engelke/pubs/2104-vee.pdf>
- Box64 README — <https://github.com/ptitSeb/box64>
- FEX-Emu — <https://fex-emu.com/>
- DynamoRIO overview — <https://dynamorio.org/overview.html>

**Hardware / cloud**

- SABRE Lite price ($189.95) —
  <https://pdf.datasheet.support/29c12553/boundarydevices.com/NIT6X_ENC.html>
- SABRE Lite / BD-SL-i.MX6 product page —
  <https://boundarydevices.com/product/bd-sl-i-mx6>
- Raspberry Pi 4 4 GB price ($120) — <https://www.adafruit.com/product/4296>
- AWS nested virtualisation (Feb 2026; Graviton not supported) —
  <https://aws.amazon.com/about-aws/whats-new/2026/02/amazon-ec2-nested-virtualization-on-virtual/>,
  <https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/amazon-ec2-nested-virtualization.html>,
  <https://infoq.com/news/2026/03/aws-ec2-nested-virtualization>

**Local evidence**

- `firmware/w4-44.07.33.32/emulator/images/kernel.config` — Linux/arm 3.10.53;
  no PSCI, arch timer, virtio, PL011, PCI host, virtio-gpu.
- `notes/FINDINGS.md` — NAC hardware (i.MX6Q, DRA403 display co-proc, NAND/eMMC,
  HAB).
- `notes/STATUS-2026-11-28.md` — cold-boot baseline (SMP=2 54.7/58.9 s;
  earlier SMP=4 63.0/66.6 s), owner boot budget, savevm direction.
