# UPSTREAM WATCH — public ecosystem + dependency scan (2026-11-27)

Read-only scan done 2026-11-26 (GitHub connector + web fetches). Purpose: know
what already exists publicly before we build it, and what external changes could
break the emulator. Re-check monthly and at the start of each new phase.

---

## 1. Closest public projects (both match our exact build)

### `jcmfernandes/psa-nac-usbserial-overflow` — last commit 2026-10-19 ⭐
- Target identical: NAC_EUR_WAVE4, Continental OVIP i.MX6 ARM32,
  `44.07.33.32_NAC-r0`, kernel 3.10.53 NXP.
- Bug: NXP tree lacks upstream fix `d979e9f9ecab`; `usb_serial_probe()` writes
  one pointer per bulk-IN endpoint into a stack array → a fake PL2303
  (067b:2303) with 26 bulk-IN descriptors overwrites saved `r4`/`lr`; returns
  into a 252-byte blob that runs `call_usermodehelper("/bin/sh")`.
- Delivery: Raspberry Pi `raw-gadget` host (`nac_pwn.py`, `gen_blob.py`,
  guest script presets telnet/splash) and a **QEMU `vexpress-a9` lab** that rebuilds
  the car kernel with `gadgetfs/dummy_hcd/pl2303` + an initramfs from the car's
  busybox/eglibc.
- **Action for us:** this is the P1 reference. Port the QEMU-lab technique or
  write a QEMU `usb-serial`-family device model presenting those descriptors;
  acceptance = device model reproduces against the *shipped* kernel in our
  emulator. Descriptor blobs already vendored under
  `../nac-exploit-lab/repos/psa-nac-usbserial-overflow/`.
  <https://github.com/jcmfernandes/psa-nac-usbserial-overflow>

### `mxtpasontop/psa_NAC-emulator` — last commit 2026-11-21, validation 2026-11-15 ⭐
- The direct public counterpart of our emulator: Windows/QEMU TCG, `sabrelite`
  i.MX6, boots the original 44.07.33.32 kernel + early userspace, decrypts with
  the ludwig-v WAVE4 key, mounts the eMMC rootfs.
- Status: diagnostic shell + rootfs OK; Qt 5.5 offscreen platform initialises;
  `UIFwkMasterProcess` runs; longer probe brings up DLT daemon, Node State
  Manager, `ApplicationFwkCore`, `org.ovip.uifwk` on D-Bus; Mesa softpipe paint
  probe; EGL surface capture. **Not** a rendered touchscreen.
- Documented blockers are ours too: `galcore`/Vivante + `libwlxs-viv-output.so`
  (Winston Wayland compositor) and missing persistence keys/zone shared memory.
- **Action:** diff its QEMU args/boot config and persistence approach against
  ours; do not duplicate RE it already published. Maybe reuse its DLT/NSM probe
  if better than ours.
  <https://github.com/mxtpasontop/psa_NAC-emulator>

### `Steprant/peugeot-nac-android-auto-fullscreen` issue #2 — updated 2026-11-18 ⭐
- Detailed RE of the **NAC update verifier**: `MediaVersion.ini` is a detached
  CMS/S-MIME signature; `micalg=sha1` mismatch (SignerInfo SHA-256); signer
  messageDigest; embedded MIME content ruled out as signed preimage;
  `HashList.ini` chain verified; `CMS_verify` called with flags `0x2040`
  (`CMS_NOCRL|CMS_DETACHED`) in `swl-manager`/`libsecuUtils.so` (verify worker
  `0x3776f468`, `CMS_verify` `0x3776f874`); hypothesis: unit reconstructs the
  content buffer instead of hashing MIME part.
- **Action:** this is our P2 map. Verify the addresses in our own binaries via
  REA, then drive the verifier with a real official package (valid) and the
  currently broken official CloudFront package (invalid cert → "Version not
  compatible with hardware") as a benign oracle.
  <https://github.com/Steprant/peugeot-nac-android-auto-fullscreen/issues/2>

---

## 2. Other ecosystem findings (use/avoid)

- **Firmware + keys:** public per-version decryption keys
  (`ludwig-v/psa-nac-firmware-reverse-engineering`, WAVE4 includes
  `44.07.33-32-r0.key`); official SWL tarball known
  (`PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar`,
  6,312,212,480 B). Keys decrypt S/MIME; they do **not** sign.
- **USB stick layout / updater tooling** (oracle for what the unit expects):
  `hjertmann/nac-infotainment-updater` (created 2026-03-30),
  `arjankapteijn/nac-infotainment-updater` (2026-10-29, documents the broken
  official package + weekly tracker), `zeld/psa-update` (2026-11).
- **Update re-seal precedent (different platform):**
  `KRoperUK/smeg-plus-patches` (2026-11-19) — rebuilds a PSA unit's
  checksum/signature seal and has it accepted on hardware; methodology
  transfers, platform does not.
- **USB gadget precedent against PSA units:** `Mwyann/psakey` (2026-10-22,
  Pi pretending to be the connected key) — useful for descriptor/bench tricks.
- **NAC persistency/RCT/factory data:** **no public dump or format spec**
  exists. We reconstructed it from the public Tizen persistence source
  (`tizenorg/profile.ivi.persistence-common-object`) and the shipped binaries;
  cross-vendor analogues (Hyundai/Kia `hkg_SCOURGE`, `ioniq-5-Reverse-Engineering`)
  confirm the same `resource-table-cfg.itz` pattern.
- **No public NAC QML/HMI renderer** and no public replacement-HMI project;
  the closest rehosting work is Hyundai/Kia (Weston/ivi_controller, QMP
  screenshots) — useful patterns, not code.

---

## 3. Upstream dependencies

- **QEMU:** we run Homebrew 11.1.3 (current 11.1 stable). 11.2 (imminent)
  changes `sabrelite` defaults to 4 vCPU / 1 GiB and SDHCI error semantics —
  keep passing `-smp`/`-m` explicitly and re-test SD/`-110` parsing on upgrade.
  Upstream added a sabrelite boot test, uSDHC quirks, imx_serial migration and
  macOS TCG fixes in 11.1; **no i.MX6Q GPU/display model** exists (and the new
  LCDIF is i.MX6UL, different SoC). sabrelite is not a security-boundary
  machine, so sabrelite-only bugs do not get CVEs.
- **Linux 3.10 / i.MX6 MMC:** `mmc0: req failed (CMD5): -110` is a known
  kernel mmc-core probe artefact, reproducible on real i.MX6 hardware (2014
  lore thread); it is not by itself a QEMU bug. Only investigate if the loop
  never terminates.
- **Persistence (PCO) upstream is frozen:** Tizen mirror last commit 2014-09;
  GENIVI `persistence-common-object` archived 2019 (format unchanged since
  2014). No newer schema, no RCT/installation-tarball docs.
- **NSM/NSC/Lifecycle upstream archived:** `GENIVI/node-state-manager` last
  push 2020-09, `GENIVI/node-startup-controller` 2020-01. GENIVI wiki offline;
  **no public LUC protocol spec**. The shipped binaries/DLT remain the only
  authority.
- **No public "winston"/Continental display-manager code**; HMI rendering stays
  a guest-side software-render problem.

---

## 4. Implications for our plan

1. **Do not wait for upstream** — everything on our critical path (persistence
   semantics, NSM/NSC/LUC, display compositor, HMI behaviour) is frozen or
   vendor-internal; the shipped binaries are the spec.
2. **Reuse the public device model lab** (`jcmfernandes`) for P1 instead of inventing
   the malicious-USB device from scratch; port its QEMU technique to our
   `sabrelite` lane.
3. **Reuse the public verifier analysis** (`Steprant` issue #2) for P2; verify
   addresses independently with REA.
4. **Diff `mxtpasontop`'s emulator** for boot/persistence shortcuts before
   spending time on our own; it confirms the same blockers.
5. **Keep QEMU pinned** and explicit: `-smp`, `-m`, `-M sabrelite`, one QEMU via
   `tools/qemu_gate.sh`.

Re-check cadence: monthly, plus before starting P1 (device model), P2 (verifier) and
any public release.

---

## 5. CarPlay ecosystem scan (2026-11-27, owner goal 7)

Goal 7 = "update/enable newer CarPlay, maybe faster/more efficient". Bottom line
first: **the head-unit/accessory side of CarPlay is now re-implementable in open
source, but every real-iPhone session needs an Apple MFi authentication
coprocessor + licensed Communication plug-in.** Replacing/updating NAC's
CarPlay stack from public artifacts is therefore not realistic. The realistic
levers are: a dongle *in front of* the NAC, a modelled phone-side harness in the
emulator, widescreen/wireless enablement only if the NAC firmware exposes it,
and efficiency work that lives in our emulator/host layer.

### 5.1 Apple constraints (what is closed)

- CarPlay = iPhone does rendering/session; head unit provides display/audio/
  input/vehicle data. Wired: USB + iAP2 auth + USB role switch + CDC-NCM +
  AirPlay. Wireless: BT bootstrap + Wi-Fi + iAP2 tunnelled via AirPlay/HomeKit.
- MFi licenses CarPlay, iAP2, AirPlay audio and the **authentication
  coprocessor**; the iPhone validates an Apple-signed accessory identity.
  LIVI/carplay-rs READMEs state plainly that a coprocessor cannot be emulated.
- The OEM-facing piece is Apple's **"Communication plug-in"** (WWDC24-10111);
  it is not publicly available. "Updating CarPlay on NAC" would be a
  Continental/PSA/Apple delivery.
- **CarPlay Ultra** (2025) is wireless-only, automaker-integration, HEVC,
  vehicle-compositor based; no public project demonstrates a working Ultra
  session with a real iPhone. Out of scope for NAC (i.MX6/Qt 5.5, one fixed
  screen) — treat as not plausible.

### 5.2 Relevant public projects

| Project | Date / licence | Relevance |
|---|---|---|
| [f-io/LIVI](https://github.com/f-io/LIVI) | 2026-11-26, GPL-3.0, ~1.2k★ | Rust/Slint CarPlay+AA head unit for Linux; wired+wireless, main+cluster, H.264/HEVC. Best reference for what a modern accessory side looks like; needs MFi chip. |
| [catplay-labs/catplay](https://github.com/catplay-labs/catplay) | 2026-11-26, no licence file (!) | From-scratch Rust CarPlay incl. AirPlay/HomeKit/MFi/iAP2; firmware for wireless-CarPlay dongles (Carlinkit 3/4/5); README lists **Peugeot 208 II (2023) / Continental NAC W4 as detected/working via dongle**. Strongest evidence NAC W4 can coexist with modern CarPlay — as a dongle, not a stack update. |
| [shilapi/xcertplay](https://github.com/shilapi/xcertplay) | 2026-11-21, GPL-3.0, ~1.6k★ | Android/AAOS CarPlay receiver; wired+wireless; MFi via I2C/CH341, local certs, Remote-MFi/BAA; dynamic resize; separate main/cluster displays. Reference for display-capability negotiation / remote-MFi pattern. |
| [shihabal3amri/DiPlay](https://github.com/shihabal3amri/DiPlay) | 2026-11-24, GPL-3.0, huge star count | BYD head-unit CarPlay receiver bundling an accessory identity recovered from public Carlinkit firmware. **Legal/ethical caution — do not reuse identity material.** Proof CarPlay can be added to a closed head unit post-hoc. |
| [sbuysse/orangecar](https://github.com/sbuysse/orangecar) | 2026-10-10, GPL-3.0 | **Phone side** of wired CarPlay with **no MFi chip** (pretends to be an iPhone); byte-level protocol docs; bench includes a simulated head unit; USB role switch, iAP2, NCM, mDNS, RTSP/H.264, HID. **Best harness candidate for QEMU testing.** |
| [vieiraricardo/carplay-rs](https://github.com/vieiraricardo/carplay-rs) | 2026-11-08, Apache-2.0, 0★ | Pure Rust stack with `--simulate-iphone` self-test; embedded-Linux backend; useful details (USB VID `0x05AC`, role-switch request `0x52`, NTH16/NDP16, usbmux 62078, `com.apple.carkit.service`). Unproven, verify critically. |
| [boa-z/rt-carplay](https://github.com/boa-z/rt-carplay) | 2026-11-25, GPL-3.0, 0★ | Portable C CarPlay receiver SDK (RT-Thread/embedded Linux) based on LIVI; Linux bench dumps H.264; the most honest public inventory of what "Ultra" adds at protocol level (type 110/111 video, type 130 data, vehicle state/ui sync) — with NOT_RUN disclaimers. |
| [luka-dev/mib2q-carplay-rgi](https://github.com/luka-dev/mib2q-carplay-rgi) + [yuedizhibo/MHI2Q-CarPlay-AltScreen](https://github.com/yuedizhibo/MHI2Q-CarPlay-AltScreen) | 2026-11-24 / 2026-10-21, GPL/mixed | Audi MHI2Q CarPlay enhancement: cluster/HUD via private **type-111 alt-screen**, spatial audio, iAP2 RGI; the alt-screen project moved NV12→RGBA to GPU cutting whole-unit CPU ~80%→~20%. **Template for "more efficient CarPlay on old hardware" — but firmware-specific hooking of a vendor stack.** |
| [ludwig-v/wireless-carplay-dongle-reverse-engineering](https://github.com/ludwig-v/wireless-carplay-dongle-reverse-engineering) | 2026-07-23, GPL-3.0 | Carlinkit/CPlay2Air dongle RE (i.MX6UL hardware, firmware unpack/repack, root, custom firmware). Path to a modern wireless CarPlay ingress in front of NAC. |
| [rhysmorgan134/node-CarPlay](https://github.com/rhysmorgan134/node-CarPlay), [electric-monk/pycarplay](https://github.com/electric-monk/pycarplay) | stale | Commercial dongle USB protocols (CPC200 etc.) — quick UI/protocol experiments only. |
| [antimof/UxPlay](https://github.com/antimof/UxPlay) | 2026-04-04, GPL-3.0 | AirPlay2 mirroring receiver: a building block, not CarPlay (no iAP2/MFi/NCM). |
| [wiomoc/iap2](https://github.com/wiomoc/iap2) + [wiomoc write-up](https://wiomoc.de/misc/posts/mfi_iap.html) | 2022 | Wireshark dissector + the best public iAP2/MFi explanation. |

Do **not** confuse with CarPlay: [f1xpl/openauto](https://github.com/f1xpl/openauto)
(Qt/C++ Android Auto emulator, not CarPlay), aasdk, react-native-carplay etc.

### 5.3 What to actually do for goal 7

1. **Emulator harness (feasible now, no Apple keys):** wire
   `sbuysse/orangecar` or `vieiraricardo/carplay-rs --simulate-iphone` as a
   deterministic phone-side counterpart to test the emulated NAC's USB/iAP2/
   NCM/AirPlay receive path and measure latency/throughput. Note QEMU does not
   natively model the USB **device** side — plan USB passthrough/USB-IP or a
   modelled accessory link first.
2. **Wireless in front of the unit:** evaluate a catplay-supported dongle (or
   stock Carlinkit) as the owner-facing path; catplay's compatibility list
   names NAC W4, but treat as a README claim until reproduced.
3. **NAC stack update / widescreen / Ultra:** only after firmware RE shows a
   separable, replaceable CarPlay renderer; otherwise stop. Do not attempt to
   replace Apple's stack or reuse dumped identities.
4. **Efficiency:** in the emulator, fully in our control (zero-copy, decode,
   audio latency). On-unit, only via hooking the vendor renderer (MHI2Q
   precedent is the template, high risk, firmware-specific).
