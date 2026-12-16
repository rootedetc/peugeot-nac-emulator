# UPSTREAM WATCH — 16-project NAC ecosystem review (2026-12-16)

> **Read-only upstream ecosystem context — NOT emulator evidence or on-car proof.**
> `vehicle_tested=false`, `installable=false`, `installability_verified=false`.
> Inspected via read-only GitHub REST API (`gh api`) on 2026-12-16. No upstream
> code or binaries were downloaded, executed, or vendored; no QEMU was run; no
> shipped firmware/QML/binary bytes were edited. Star counts, licenses and commit
> states are a point-in-time snapshot at 2026-12-16 ~15:00–16:00 UTC.
> Security/access projects are summarized at high level (purpose and defensive
> relevance only) — no exploit steps or access methods are reproduced here.

---

## 0. Summary table

| # | Repository | License (source) | Latest commit at check | Snapshot | Emulator relevance | Change vs prior notes |
|---|---|---|---|---|---|---|
| 1 | [`MightyNoa/NAC-Wave4-mods-44.06`](https://github.com/MightyNoa/NAC-Wave4-mods-44.06) | GPL-2.0 (`LICENSE`) | `6d2a164da9` (2026-12-15) | created 2026-12-15; 1★; `v1.0` tag | 44.06.44.22 ports of CarPlay fullscreen, sidebar touch, AA autostart, 60fps speedtouch, debloat | **New** (not in prior watches) |
| 2 | [`jcmfernandes/psa-nac-usbserial-overflow`](https://github.com/jcmfernandes/psa-nac-usbserial-overflow) | GPL-3.0 (`LICENSE`) | `122112f439` (2026-10-19) | 17★; 0 open | Security research repo (high-level: USB-serial boundary on NAC); defensive relevance only | Unchanged since prior check (`122112f`) |
| 3 | [`zeld/psa-update`](https://github.com/zeld/psa-update) | Unlicense (`LICENCE.md`) | `503a08e72b` (2026-11-03) | 243★; 3 open issues | Rust CLI for PSA/Stellantis update packages (firmware/map delivery) | Code unchanged since pin; issues #27–#29 still open |
| 4 | [`ludwig-v/psa-nac-firmware-reverse-engineering`](https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering) | GPL-3.0 (`LICENSE`) | `0dbb18a57e` (2026-12-09) | 1 open PR (#11) | Firmware keys + SWL/UBIFS analysis scripts | Unchanged since 2026-12-12 check (`0dbb18a5`); PR #11 still open |
| 5 | [`kevinbioj/psa-nac-wave2-system-tweaks`](https://github.com/kevinbioj/psa-nac-wave2-system-tweaks) | **No license file found upstream** (`/license` 404) | `0ce464347a` (2026-12-15) | created 2026-12-13; 4★; 0 open | NAC Wave 2 21.08.90.52 userspace mods: UI 60fps, CarPlay iPhone boost, FR radio logos | **New** |
| 6 | [`Shawket4/psa-nac-livi`](https://github.com/Shawket4/psa-nac-livi) | **No license file found upstream** (`/license` 404) | `e3193b065b` (2026-12-14) | created 2026-12-14; 3★; 0 open | Prebuilt LIVI deployment bundle for NAC Wave 4 i.MX6 | **New** (README-only tree; asset download 404) |
| 7 | [`MightyNoa/NAC-CarPlay-Fullscreen-44.06`](https://github.com/MightyNoa/NAC-CarPlay-Fullscreen-44.06) | GPL-2.0 (`LICENSE`) | `52b935c0d8` (2026-12-14) | created 2026-12-14; 11★; 0 open | CarPlay fullscreen patch for 44.06.44.22 (offsets, SHA-256, backup/restore) | **New** |
| 8 | [`morcibacsi/psa-nac-toolbox`](https://github.com/morcibacsi/psa-nac-toolbox) | GPL-3.0 (`LICENSE`) | `147a17a3fa` (2026-12-15) | created 2026-12-13; 9★; 0 open | Windows manager + NAC-side apps, live browser view, CAN/VUC research docs, firmware backup | **New** |
| 9 | [`morcibacsi/nac-shell-bridge`](https://github.com/morcibacsi/nac-shell-bridge) | GPL-3.0 (`LICENSE`); license-compliance issue #1 open | `6013591033` (2026-12-13) | created 2026-12-13; 2★; 1 open issue | Access/security repo (ESP32-S3 bridge; high-level purpose/defensive relevance only) | **New** |
| 10 | [`smeukinou/AugmentedNacWave4`](https://github.com/smeukinou/AugmentedNacWave4) | **No license file found upstream** (`/license` 404) | `25ebeb857c` (2026-12-16) | created 2026-12-14; 15★; 0 open | 44.07.33.32 modules: `better_camera` GL ES hook, `extended_carplay`, `enable-tmc`, `fix_carplay_sound`, radio icons | **New**; active 2026-12-16 (`better_camera` deinterlace) |
| 11 | [`afu1986/NAC-Carplay-AndroidAuto-fullscreen`](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen) | GPL-2.0 (`LICENSE`) | `8e673b440e` (2026-12-16) | 31★; 4 open issues; prereleases v0.3.9–v0.3.11 | Head-unit CarPlay + Android Auto fullscreen profiles across 4 firmwares; runtime sidebar/touch helpers | **Renamed** from `NAC-CarPlay-Fullscreen` (301); major delta since 2026-12-13 |
| 12 | [`ludwig-v/open-my-nac`](https://github.com/ludwig-v/open-my-nac) | GPL-2.0-only (`LICENSE` + SPDX commit `0a65a1d369`) | `0a65a1d369` (2026-12-15) | 83★; release 1.6.0; 1 open issue (#6) | Access/security repo (ESP32-S3 gadget; high-level purpose/defensive relevance only) | License explicitly added 2026-12-15; +33★ vs 2026-12-12; release 1.6.0; issue #6 open |
| 13 | [`Steprant/peugeot-nac-android-auto-fullscreen`](https://github.com/Steprant/peugeot-nac-android-auto-fullscreen) | MIT (`LICENSE`) | `76454eb6d2` main (2026-11-24); `1ac239ee42` on `dev/whd-projection` (2026-12-12) | 17★; 6 open (4 PRs, 2 issues) | Offline Android Auto fullscreen research: DHU profiles, patch-lab generator, signature/kernel audits | Main unchanged; new branch commits 2026-12-12; issue #1 comments through 2026-12-10 |
| 14 | [`mxtpasontop/psa_NAC-emulator`](https://github.com/mxtpasontop/psa_NAC-emulator) | MIT (`LICENSE`) | `6a25345dc9` (2026-12-10) | 9★; 0 open | Independent QEMU i.MX6 guest: LCDIF patch, fbcompd/touchd/unitd stand-ins | No commits since 2026-12-12 check; README lags commits |
| 15 | [`morcibacsi/psa-nac-browser-experiment`](https://github.com/morcibacsi/psa-nac-browser-experiment) | **No license file found upstream** (`/license` 404) | `b5401de0b2` (2026-11-19) | 4★; 0 open | NAC browser-lane experiment (URL_PSA diagnostic page, WebBrowser ES5/CSS2, WebSocket JS bridge) | Unchanged since 2026-12-12 check |
| 16 | [`catplay-labs/catplay`](https://github.com/catplay-labs/catplay) | **No license file found upstream** (`/license` 404) | `f348f3d1ef` (v0.39.0, 2026-12-12) | 226★; 14 open | Rust CarPlay protocol implementation; reference for protocol/iAP2/RTSP only | Tip/release unchanged since 2026-12-13 check; newer issue activity |

---

## 1. `MightyNoa/NAC-Wave4-mods-44.06` — NEW

- **URL:** <https://github.com/MightyNoa/NAC-Wave4-mods-44.06>
- **License:** GPL-2.0 (`LICENSE`, via GitHub license API and file).
- **Snapshot:** created 2026-12-15; pushed 2026-12-15T10:19:16Z; 1★; 2 commits (`13c955eb7e` initial, `6d2a164da9` "Add desktop app, packaging and CI build"); tag `v1.0` points to `6d2a164da9`, no GitHub release objects.
- **Functionality:** NAC Wave 4 firmware **44.06.44.22** mods applied over SSH, plus a Windows desktop app / packaging / CI build. README points at `carplay`, `androidauto`, `sidebar`, `speedtouch`, `autostart`, `debloat` sub-modules; references afu1986, smeukinou, Omelnyk55 and nac_unchained. README claims verification on one real car (Peugeot 508, 44.06.44.22). Sub-READMEs fetched: `carplay/` = CarPlay fullscreen 1200×720→1920×720, aspect correction, status overlay/touch fix on 44.06 (existing 44.07 tools do not apply because libraries differ); other mods cover AA fullscreen/autostart, sidebar hide/touch, 60 fps speedtouch, diagnostic/telemetry debloat.
- **Potential contribution:** 44.06.44.22 binary-offset and QML layer data complementary to `NAC-CarPlay-Fullscreen-44.06` and afu1986; desktop packaging pattern is not directly relevant.
- **Changes:** new since prior watches (no prior baseline).

## 2. `jcmfernandes/psa-nac-usbserial-overflow` — security (high-level only)

- **URL:** <https://github.com/jcmfernandes/psa-nac-usbserial-overflow>
- **License:** GPL-3.0 (`LICENSE`).
- **Snapshot:** pushed 2026-10-19T22:32:57Z; 17★; 0 open issues; latest `122112f439`.
- **Purpose/defensive relevance (high level):** public research artifact on a USB-serial overflow class in the NAC; prior watches noted it references a QEMU `vexpress-a9` lab harness. Treated as security/access material — no mechanics reproduced here; useful only as a defensive checklist for input-boundary hardening and as a reminder that USB gadget paths need bounds validation.
- **Changes:** unchanged since prior check/pin (`122112f`).

## 3. `zeld/psa-update`

- **URL:** <https://github.com/zeld/psa-update>
- **License:** Unlicense (`LICENCE.md`).
- **Snapshot:** pushed 2026-11-03T17:19:59Z; 243★; 3 open issues; latest `503a08e72b` (unchanged vs pinned/prior check).
- **Functionality:** Rust CLI for PSA/Stellantis update applications (NAC/RCC firmware and map packages); has a `--bypass-cloudfront` option. Open issues: #29 Homebrew support for macOS (updated 2026-12-11), #28 Citroën C3 NAC Wave 2 expired signing certificates on Majestic/CloudFront (updated 2026-11-28), #27 C5 Aircross update not working (updated 2026-11-06). No new code.
- **Potential contribution:** package/update metadata format and download-path reference for RE work; not runnable in or needed by the emulator. Note issue #28 is an upstream PKI expiry observation, not emulator evidence.
- **Changes:** none in code; issue #29 still open as of prior notes.

## 4. `ludwig-v/psa-nac-firmware-reverse-engineering`

- **URL:** <https://github.com/ludwig-v/psa-nac-firmware-reverse-engineering>
- **License:** GPL-3.0 (`LICENSE`).
- **Snapshot:** pushed 2026-12-09T22:18:55Z; latest `0dbb18a57e` "AIO Wave 1 Keys thanks to @HorusCurcino" (ahead of vendored pin `4ce14d0` in `REPOS.md`); 1 open PR (#11 "Update nac.json", open since 2025-04-25, updated 2026-12-10).
- **Functionality:** collected firmware keys (`Firmware_Keys/`) and scripts (`Scripts/`: `decrypt_SWL`, `mount_ubifs`, etc.) for analyzing PSA/NAC firmware images. Read-only RE catalog; never run/imported here.
- **Potential contribution:** documentation/reference for authenticated firmware extraction; our project's firmware workflow must stay read-only and must not write NAND/SWL.
- **Changes:** already noted in 2026-12-12 watch — AIO Wave 1 keys at `0dbb18a5`; still the tip on 2026-12-16; open PR #11 remains unmerged.

## 5. `kevinbioj/psa-nac-wave2-system-tweaks` — NEW

- **URL:** <https://github.com/kevinbioj/psa-nac-wave2-system-tweaks>
- **License:** **No license file found upstream** (GitHub `/license` 404). Reference only; no code reuse.
- **Snapshot:** created 2026-12-13; pushed 2026-12-15T21:10:12Z; 4★; 0 open; commits `c98b3e62c4` initial, `0ce464347a` "archive useless mods and revamp scripts and explanations"; main `0ce464347a`.
- **Functionality:** NAC Wave 2 firmware **21.08.90.52** userspace mods with `apply.sh`/`revert.sh`:
  - `ui-60fps/`: runs HMI at 60 fps instead of 30 fps by changing the Wayland compositor framerate script (`ovip-sys-framerate-reduction.sh` / `xs-output-control`); README says tested on a car.
  - `carplay-iphone-boost/`: CarPlay/iPhone-side tuning scripts.
  - `radio-logos/`: large French FM/DAB+ station-logo pack (~415 logos) plus a stock-refresh subset (88), `PI_Code_List.csv`, push/apply/revert scripts.
  - `old/`: archived earlier experiments (`carplay-boot-priority`, `carplay-fast-start`, `logging-reduction`, `service-trim`) moved aside in the revamp commit.
  - Shared `tools/nac`, `tools/collect-metrics`, `tools/nac-metrics.sh`; README warns a full power cycle is mandatory after changes.
- **Potential contribution:** Wave 2 display/compositor and boot-service tweak references; mostly a different hardware/firmware generation (Wave 2) than the primary Wave 4 target. Radio-logo dataset is generic HMI asset material.
- **Changes:** new since prior watches.

## 6. `Shawket4/psa-nac-livi` — NEW

- **URL:** <https://github.com/Shawket4/psa-nac-livi>
- **License:** **No license file found upstream** (GitHub `/license` 404). Reference only; no code reuse.
- **Snapshot:** created 2026-12-14; pushed 2026-12-14T21:14:50Z; 3★; 0 open; single commit `e3193b065b` "Add PSA NAC LIVI deployment bundle"; repo tree contains only `README.md` (1,218 bytes). GitHub releases list is empty; the README's `releases/latest/download/livi-nac-armhf.tar.gz` URL returned HTTP 404 at check time.
- **Functionality (as described in README only, not independently verified):** prebuilt **LIVI** bundle for NAC Wave 4 (i.MX6 armv7l, glibc 2.18) bundling GStreamer 1.24.12 / OpenSSL 3 with a glibc compatibility shim, one-line install into `/Data/mnt-wt/livi`, and a reference to `wire_connected_apps.sh`. Related to phone-projection/infotainment app enablement.
- **Potential contribution:** uncertain — no source, no license, and no reachable release asset at check time. Track only; do not integrate.
- **Changes:** new since prior watches.

## 7. `MightyNoa/NAC-CarPlay-Fullscreen-44.06` — NEW

- **URL:** <https://github.com/MightyNoa/NAC-CarPlay-Fullscreen-44.06>
- **License:** GPL-2.0 (`LICENSE`; source headers carry GPL-2.0 notice).
- **Snapshot:** created 2026-12-14; pushed 2026-12-14T19:49:37Z; 11★; 0 open; single commit `52b935c0d8`; no releases.
- **Functionality:** Python patcher (`patch.py --check/--install/--restore/--reboot`) for NAC Wave 4 firmware **44.06.44.22 (NAC-r0)**. Expands CarPlay from inset 1200×720 to full 1920×720, corrects aspect ratio, removes the native status overlay that intercepts touch near edges. Patches `libCarPlayHMILib.so`, `libCarPlayAL.so`, `libHMIInternalApplication.so` after UID-0 access; verifies firmware/offsets and SHA-256 before writes, backs up originals for restore. Author notes the functions are byte-identical to 44.07.33.32 (despite the "version not compatible with hardware" updater block) so the 44.07 fix is ported to 44.06 binaries; claims verification on a real car.
- **Potential contribution:** confirmed 44.06 binary offsets + SHA-256 baseline for CarPlay surface sizing/HMI status overlay; complements afu1986 profiles and smeukinou `extended_carplay`. Direct byte patching violates our no-shipped-byte-edit rule; runtime/touch concepts only.
- **Changes:** new; sibling of #1 (`NAC-Wave4-mods-44.06`) by same author.

## 8. `morcibacsi/psa-nac-toolbox` — NEW

- **URL:** <https://github.com/morcibacsi/psa-nac-toolbox>
- **License:** GPL-3.0 (`LICENSE` GPLv3 text).
- **Snapshot:** created 2026-12-13; pushed 2026-12-15T23:41:31Z; 9★; 0 open; latest `147a17a3fa` "Show the NAC Toolbox page in the README"; recent commits cover UI redesign for SD/HD/WHD, AA directions logging, NAC app rebuilds and USB log copy.
- **Functionality:** Windows (Python 3.11) manager plus NAC-side apps (Wireless AA research/app, AA fullscreen, AA turns, Swipe volume, App service, USB updater) with a live browser view, remote touch, screenshots, SHA-256 firmware backup, monitor, CAN/ELM327 support and file/firewall/service/browser tools. Notable research docs fetched: `docs/research/AA_WIRELESS.md` (NAC AA stack is USB-only — Cinemo `libNmeAndroidAuto.so` v1.5 has no TCP/Wi-Fi transport), `AA_FULLSCREEN.md`, `ANDROID_AUTO.md`, `CAN.md`, `HMI_SLOTS.md`, `NAC_BROWSER.md`, `NAV_MAPS.md` (TomTom NavKit NDS 2.4.3, signed `files.sha256sum.p7s`), `SELF_TELECODING.md`, `VUC_SIM.md` (`/dev/vuc_sim` char 244:0 in `ntw.ko`, injects VUC messages into NAC only; verified on bench NAC 42.01.72.32), `SENSOR_INJECT_44.md`, `BLUETOOTH_SPP.md`, `BROWSER_SECURITY_RESEARCH.md`; `can_table/aee2010.json` and `can_table/bridge` (AEE2010 CAN frames). Bench units run 42.01.72.32 / 44.07.05.22; README warns about blank-password SSH/root and USB update risk.
- **Potential contribution:** highest-value read-only RE reference of the new repos for our emulator: `/dev/vuc_sim` semantics and `ntw.ko` VUC device model match our `notes/re/vuc-sim-emmc-storage-2026-12-12.md`; CAN frame references, HMI slots, Android Auto transport limits, nav map/signature layout, and browser/NAC tooling map to G2/G5/G6/G8 gaps. Nothing here is an emulator result; verify independently against our own firmware/evidence.
- **Changes:** new since prior watches; very active 2026-12-14..15.

## 9. `morcibacsi/nac-shell-bridge` — NEW, security/access (high-level only)

- **URL:** <https://github.com/morcibacsi/nac-shell-bridge>
- **License:** GPL-3.0 at repo root (`LICENSE`); **open issue #1** (2026-12-15) from the `open-my-nac` author alleging GPL-2.0-only-derived files (`src/nac_builder.c`, `src/nac_builder.h`, `src/tusb_config.h`, `tools/patch_tusb.py`) were reused and relicensed to GPL-3.0 without authorization, with missing attribution and internal GPL-2.0-only headers. Unresolved at check time.
- **Snapshot:** created 2026-12-13; pushed 2026-12-13T20:54:22Z; 2★; 1 open issue; latest `6013591033`.
- **Purpose/defensive relevance (high level):** ESP32-S3 firmware (PlatformIO; Waveshare ESP32-S3-Zero tested; Wave 4 only) that exposes a NAC shell over a Wi-Fi AP through USB gadget descriptors and WebSocket/HTTP. Prior notes classify this alongside access repos; mechanics are not reproduced here. Relevant defensively only as another example of USB-gadget trust-boundary exposure on the AUX/USB path; also a licensing-hygiene caution — do not vendor code with unresolved license provenance.
- **Changes:** new; issue #1 opened 2026-12-15.

## 10. `smeukinou/AugmentedNacWave4` — NEW

- **URL:** <https://github.com/smeukinou/AugmentedNacWave4>
- **License:** **No license file found upstream** (GitHub `/license` 404). Reference only; no code reuse.
- **Snapshot:** created 2026-12-14; pushed 2026-12-16T15:51:06Z; 15★; 0 open; latest `25ebeb857c` "Update better_camera" (2026-12-16T15:50:46Z), previous `e35c409045` "Update extended_carplay", `ef6d8f1f55` "Add IPU deinterlacing mode control (deinterlace=) to better_camera". Branches `main` and `feat/better-camera-deinterlace` both at `25ebeb857c`. Modules state verification exclusively on 44.07.33.32_NAC-r0; French docs.
- **Functionality:** modules with preflight/backup/apply/rollback scripts under `/Data/mnt-wt/`:
  - `better_camera/`: LD_PRELOAD OpenGL ES 2.0 interposer for VisioPark 1/2 (Continental NAC W4). Raises intermediate FBO resolutions (e.g. 512×390→819×624 main, 208×390→333×624 360°), replaces `s4_lut` and `fade_factor` shaders with sharper variants, adds IPU deinterlacing mode control (`deinterlace=`), and a `keep_360=1` state-machine tweak. `ARCHITECTURE.md` documents the full camera pipeline (`libVP1.so`, `libvpcore_*`, `libvpsm_*`, `/dev/mxc_ipu`, `glTexDirectVIVMap`).
  - `enable-tmc/`: 4-byte ARM patch to `/usr/bin/NavKitApp` (`CRDSTMCServiceLinux::DoOnAcquire` / `TMCServerLinux`) to stop forcibly disabling Pay-TMC on `mctx.dat`; `ARCHITECTURE.md` covers the `TX01` format and offsets.
  - `extended_carplay/`: hides the two 320-px climate sidebars and adjusts screen dims for 1920×720 CarPlay; includes `ICOCKPIT_CLUSTER_VIDEO.md`.
  - `fix_carplay_sound/`: 3-byte patch to `/usr/lib/libprodControllerCfg.so.1.0.0` (`PhoneVolumeMapper`) boosting Siri/nav volume.
  - `new_radio_icons/`: 581 French logo pairs PNG/TGA + scripts (94 stock + 487 additional DAB+/FM).
- **Potential contribution:** high-value read-only RE reference for camera GL pipeline (relevant to display/Option-B software GL boundary and camera apps), TMC/NavKit behavior, CarPlay layout/sizing, and audio routing config. Shipped patches violate our no-shipped-byte-edit rule; the GL hook is an example of the runtime-interposition technique we use in QEMU.
- **Changes:** new; still active 2026-12-16 (deinterlace update landed same day as this check).

## 11. `afu1986/NAC-Carplay-AndroidAuto-fullscreen` — RENAMED & EXPANDED

- **URL:** <https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen>
- **Old URL:** `https://github.com/afu1986/NAC-CarPlay-Fullscreen` now returns **HTTP 301** to the new name (confirmed 2026-12-16); prior 2026-12-13 watch used the old name/scope.
- **License:** GPL-2.0 (`LICENSE`).
- **Snapshot:** created 2026-12-12; pushed 2026-12-16T14:39:08Z; 31★; 4 open issues (#1, #4, #6, #7); latest `8e673b440e` "Keep Android Auto sidebars hidden during volume adjustments" (tagged prerelease `v0.3.11-windows-preview`, 2026-12-16T14:40Z); earlier same-day prereleases `v0.3.10-windows-preview` (`771aac7cf8`) and `v0.3.9-windows-preview` (`926e91e914` "Support WHD projection on NAC Wave 4 44.07.05.22"). `CHANGELOG.md` runs v0.3.11 down to v0.1.0. GitHub `releases/latest` returns 404 because all recent releases are prereleases; release tags/objects exist.
- **Functionality:** installer over root SSH with hash-verified profiles for **four** firmwares: `42.03.31.32`, `44.06.44.22`, `44.07.05.22` and `44.07.33.32` (WHD 1920×720); `components/projection/profile.py` lists `FIRMWARES`, `RIGHT_MARGIN_FIRMWARES` and projection edits. Covers CarPlay fullscreen (centered or 8 px right-margin option) and Android Auto fullscreen (WHD projection, sidebars hidden, wired-AA auto-entry via `nac-aa-auto-open.service`), plus `wl_ivi_shell` alpha-picking touch routing (`sidebar-picking.c`) and DLT foreground markers (`HMIAdaptor::sltMainScreenVisible`, `CCarouselHandler::getCurrentApp()` `INTERNET_0008`). 40 patch targets, `ScreenAreas.ini` guard, restore/backups, helper scripts, tests and Windows x64 preview builds. Open issues: #7 compatibility question (2026-12-16), #6 backup restoration error (2026-12-15), #4 CarPlay content horizontally stretched on 44.07.33.32 (2026-12-14), #1 CarPlay. Users report gaps on real hardware — treat as upstream bug reports, not verified claims.
- **Potential contribution:** same boundary as prior note — direct binary/QML patching violates our no-shipped-byte-edit rule; its firmware profiles, DLT foreground markers and runtime `wl_ivi_shell` touch/alpha-picking helper are reference mechanisms for CarPlay/AA fullscreen and sidebar/touch handling in QEMU. New multi-firmware profile data (including 42.03.31.32 and 44.07.05.22) is useful for comparing against the vendored tree.
- **Changes:** major since 2026-12-13 — renamed, added Android Auto support, three more firmware profiles, right-margin option, prerelease Windows builds and active issue reports.

## 12. `ludwig-v/open-my-nac` — security/access (high-level only)

- **URL:** <https://github.com/ludwig-v/open-my-nac>
- **License:** GPL-2.0-only (`LICENSE`, plus explicit SPDX-header commit `0a65a1d369` "License: GPL-2.0-only SPDX header on the C sources").
- **Snapshot:** created 2026-12-09; pushed 2026-12-15T10:44:42Z; 83★; release `1.6.0` (`open-my-nac-v1.6.0.zip`, 2026-12-12); 1 open issue (#6, 2026-12-16: user with a Chinese-market Wave 4 lacking Wi-Fi client support asks whether the workflow can run without the unit joining the ESP32 AP); latest `0a65a1d369`, earlier README updates `726a8809e3`, `ee5cbd565a`.
- **Purpose/defensive relevance (high level):** ESP32-S3 (16 MB) USB-gadget project enabling a root/SSH/browser terminal path on several NAC families (prebuilt binaries and presets, including `aio2`/Wave 1 presets added since prior watch). Prior notes cover the two USB descriptor geometries (Waves 3/4 vs Waves 2/AIO 1). Treated here as access/security material — no steps reproduced. Defensive relevance: reinforces that unauthenticated/weak USB gadget paths are a recurring trust-boundary risk; the author warns about root SSH blank password, eCall and NAND wear. Also note the licensing conflict reported against `nac-shell-bridge` (issue #1 there); `open-my-nac` is GPL-2.0-only.
- **Changes:** since 2026-12-12 watch: stars 50→83, license explicitly declared via SPDX commit (2026-12-15), README updated, release 1.6.0 (2026-12-12), new issue #6 (2026-12-16).

## 13. `Steprant/peugeot-nac-android-auto-fullscreen`

- **URL:** <https://github.com/Steprant/peugeot-nac-android-auto-fullscreen>
- **License:** MIT (`LICENSE`), with third-party notices in repo.
- **Snapshot:** created 2026-10-30; `pushed_at` 2026-12-12T22:27:33Z; 17★; 6 open items (4 PRs, 2 issues); default branch `main` at `76454eb6d2` (2026-11-24, unchanged since 2026-11-27 check / prior watch). Non-default branches active: `dev/whd-projection` at `1ac239ee42` (2026-12-12) "Document Wave 4 fullscreen video evidence and limits of vehicle identification", `dcb89ff096` (2026-12-12) "Check official NAC application deployment and screen controls against IVI"; `build/fullscreen-pc-lab` at `c0899fdd67`; `research/android-auto-dhu-geometry` at `691494acf5`. Open PRs: #6 "Fix/whd rev8 regressions" (2026-12-01), #5 PC lab bundle, #4 DHU profiles, #3 CMS content-path analysis; open issues #2 (MediaVersion detached signature review) and #1 (help wanted, last comments 2026-12-10). No releases/tags.
- **Functionality:** offline research prototype for Android Auto widescreen on NAC Wave 4, with DHU profiles (`central-720p.ini`, `whd-1080p.ini`, `wide-720p.ini`), a patch candidate generator (`patch_fullscreen_lab.py`), ARM/QML/native guards, `installazione_v4/` signature/kernel audits, and a public test suite. README explicitly says offline research only, no verified installer/fullscreen, login blocker, `installable=false`, `vehicle_tested=false`.
- **Potential contribution:** documentation of Android Auto DHU geometry profiles, MediaVersion signature analysis, and kernel/initramfs audit notes are useful read-only RE references for G6/G7 and for verifying the emulator's AA display path; no emulator runtime evidence in the repo. Branch work suggests findings not yet on `main`, so treat `main` README as stale relative to `dev/whd-projection`.
- **Changes:** main unchanged; `dev/whd-projection` advanced 2026-12-12 (documentation/audit commits, not merged); issue #1 comment from 2026-12-10 points to `ludwig-v/open-my-nac`. `pushed_at` update is explained by branch activity, not main.

## 14. `mxtpasontop/psa_NAC-emulator`

- **URL:** <https://github.com/mxtpasontop/psa_NAC-emulator>
- **License:** MIT (`LICENSE`).
- **Snapshot:** created 2026-11-15; pushed 2026-12-10T17:23:20Z; 9★; 0 open; latest `6a25345dc9` "Vehicle and Applications screens work; Nav autostart; tuner stand-in" — same as 2026-12-12 check. No new commits/releases.
- **Functionality:** independent QEMU-based NAC guest emulator. Tree includes `guest-src/` (`fbcompd.c`, `egl_bridge.c`, `touchd.c`, `sensord.c`, `unitd.c`, `radiod.c`, `master_timing.c`, etc.), tools (`dtb.py`, `qemu_path.py`, `run.py`, `screen_window.py`, vendored `render-packages.json`), `patches/qemu-11.1.0-imx6-lcdif.patch`, tests and `docs/VALIDATION.md`. Prior watch recorded GPT 3 MHz clock fix, LCDIF patch, QEMU-visible display and guest stand-ins/tile apps; README fetched this time still reads like an older Windows-headless/Qt-offscreen 800×480 snapshot and says complete HMI is not implemented — i.e. **README lags commits** (same discrepancy noted 2026-12-12). Own `REPOS.md` pin `472cb17` is behind `6a25345dc9`.
- **Potential contribution:** independent convergence on LCDIF display modeling and guest display/touch/unit stand-ins; compare with our native-stock-OS gaps and Option-B software GL plans, but do not assume its README claims match its tip. Useful reference for QEMU i.MX6 LCDIF patch and guest-side service decomposition.
- **Changes:** none since 2026-12-12 check (`6a25345d` still tip; README stale).

## 15. `morcibacsi/psa-nac-browser-experiment`

- **URL:** <https://github.com/morcibacsi/psa-nac-browser-experiment>
- **License:** **No license file found upstream** (GitHub `/license` 404). Reference only; no code reuse.
- **Snapshot:** created 2026-11-19; pushed 2026-11-19T13:05:45Z; 4★; 0 open; default branch pin `b5401de0b2` unchanged.
- **Functionality:** browser experiment on NAC firmware **42.01.72.32** (hardware `0x550314`): diagnostic `URL_PSA` zone 0110 opens a local page in the NAC's Safari-6-era WebBrowser (ES5/CSS2), driven by a local WebSocket command server and a JS bridge via `System.Settings`, persisting `/tmp/WebBrowser.ini`. Docs `docs/FLOW.md` and `docs/REFERENCE.md`; scripts/tests. It is explicitly not a shell/native-execution route.
- **Potential contribution:** Internet-app/browser lane reference (G6) and URL_PSA telecoding behavior; useful for emulator browser surface expectations (ES5/CSS2, local sockets, ini persistence), no runtime evidence.
- **Changes:** unchanged since 2026-12-12 check.

## 16. `catplay-labs/catplay`

- **URL:** <https://github.com/catplay-labs/catplay>
- **License:** **No license file found upstream** (GitHub `/license` 404; prior notes also found no license file). Reference only; no code reuse.
- **Snapshot:** created 2026-07-03; pushed 2026-12-12T18:51:38Z; 226★; 14 open issues/PRs; latest `f348f3d1ef` "c2a: repeat the cached overlay keyframe every 500 ms" (release `v0.39.0`, 2026-12-12T18:51:40Z), `b459087cb3` "iap2: reject accessory-initiated CarPlay session setup", `3c49541e43` "iap2: ignore stale packets while the host waits for SYN" — same tip as 2026-12-13 check.
- **Functionality:** Rust implementation of the CarPlay protocol stack (dual-role transmitter/receiver; AirPlay/HomeKit/MFi/iAP2), targeting wireless CarPlay dongle firmware ports (Ingenic X1600 stable; Allwinner V821B/V851S/V553 beta; Anyka beta; i.MX6ULL/Axera queued). README compatibility table lists Peugeot 208 II (2023) Continental NAC W4 "Yes*" and NAC W3 "Yes*" with the asterisk limiting to the Ingenic port — **README-only claim, not independently verified by us**; MFi chip required; iOS 26+ tested; CarPlay Ultra unsupported. Open issue list shows active work on V553 NAND/OTA, V821B support, i.MX6ULL/BCM4335 sharing, iAP2/MHI2 audio, VAG MIB3/MST2 role-switch failures, and an open licensing-clarification issue (#59: public non-commercial Android use; no license file). Prior note covered `ludwig-v/catplay` `0.34-mod` fork (dongle-side PSA cluster/guidance/artwork relay; "will not work on stock NAC").
- **Potential contribution:** protocol reference for iAP2/CarPlay/Wi-Fi negotiation fixed in recent commits (defensive parsing: rejecting accessory-initiated session setup, ignoring stale pre-SYN packets), and for understanding what a dongle-side relay can/cannot do for stock NAC cluster/artwork. Cannot run against real iPhone in QEMU and no license means reference only.
- **Changes:** tip/release unchanged since 2026-12-13 check; recent issue activity (2026-12-15/16) on hardware support and licensing.

---

## 17. Cross-cutting notes & uncertainty

- **New repos since 2026-12-13:** #1, #5, #6, #7, #8, #9, #10 (7 repos) plus the renamed/expanded #11. This is a burst of CarPlay/Android Auto fullscreen, sidebar/touch, camera/TMC and NAC-side app work on 44.06/44.07 firmware; all remain community modifications, not verified by this project.
- **Licensing watch:** `kevinbioj/psa-nac-wave2-system-tweaks`, `Shawket4/psa-nac-livi`, `smeukinou/AugmentedNacWave4`, `morcibacsi/psa-nac-browser-experiment` and `catplay-labs/catplay` had **no license file found upstream** at check time. `morcibacsi/nac-shell-bridge` has an unresolved GPL-2.0-only → GPL-3.0 compliance issue (#1). None of these repos were vendored; any future reuse requires license clarity.
- **Uncertainty:** stars/issue counts are volatile; README claims (e.g. "verified on a real car", compatibility table entries) were not independently tested. `Shawket4/psa-nac-livi` has no reachable asset in the repo/releases as of this check. `mxtpasontop/psa_NAC-emulator` README appears stale vs its commit tip. All findings are read-only API observations — **not emulator evidence, not installable, not vehicle-tested**.
