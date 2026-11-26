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
  payload presets telnet/splash) and a **QEMU `vexpress-a9` lab** that rebuilds
  the car kernel with `gadgetfs/dummy_hcd/pl2303` + an initramfs from the car's
  busybox/eglibc.
- **Action for us:** this is the P1 reference. Port the QEMU-lab technique or
  write a QEMU `usb-serial`-family device model presenting those descriptors;
  acceptance = exploit reproduces against the *shipped* kernel in our
  emulator. Descriptor blobs already vendored under
  `repos/psa-nac-usbserial-overflow/`.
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
2. **Reuse the public exploit lab** (`jcmfernandes`) for P1 instead of inventing
   the malicious-USB device from scratch; port its QEMU technique to our
   `sabrelite` lane.
3. **Reuse the public verifier analysis** (`Steprant` issue #2) for P2; verify
   addresses independently with REA.
4. **Diff `mxtpasontop`'s emulator** for boot/persistence shortcuts before
   spending time on our own; it confirms the same blockers.
5. **Keep QEMU pinned** and explicit: `-smp`, `-m`, `-M sabrelite`, one QEMU via
   `tools/qemu_gate.sh`.

Re-check cadence: monthly, plus before starting P1 (exploit), P2 (verifier) and
any public release.
