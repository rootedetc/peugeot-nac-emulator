# UPSTREAM WATCH — CarPlay/NAC projects assessment (2026-12-13)

> **Read-only upstream ecosystem context — NOT emulator evidence or on-car proof.**
> `vehicle_tested=false`, `installable=false`, `installability_verified=false`.
> Inspected via read-only GitHub REST API (`gh api`) on 2026-12-13. No upstream
> code or binaries were downloaded, executed, or vendored; no QEMU was run; no
> shipped firmware/QML/binary bytes were edited.

---

## 0. Executive summary

| Upstream project | Side / mechanism | Relevance to NAC W4 P4/P5 goals (`GOALS.md` goals 4, 5, 7) | Actionable in QEMU emulator? |
|---|---|---|---|
| [`ludwig-v/catplay`](https://github.com/ludwig-v/catplay) ([`0.34-mod`](https://github.com/ludwig-v/catplay/releases/tag/0.34-mod)) | **Dongle-side** Rust CarPlay2Air firmware (Ingenic X1600 / Anyka AK3918AV130 + AIC8800D80) sitting *in front of* the NAC over wired USB | **Goals 5 & 7b (wireless + newer CarPlay via dongle):** adds PSA NAC cluster/route-guidance/album-artwork relay, `viewArea` forwarding, and iAP2/RTSP hardening. Explicitly notes the PSA NAC cluster mod *"will not work on stock NAC"*. Does **not** solve NAC's 1200×720 display clamp or sidebars. | **Protocol reference only.** Cannot bridge a real iPhone in QEMU (no UDC gadget model, no MFi coprocessor). Its Rust iAP2/RTSP/`viewArea`/guidance crates are useful reference for our future S4 phone-side harness. |
| [`afu1986/NAC-CarPlay-Fullscreen`](https://github.com/afu1986/NAC-CarPlay-Fullscreen) | **Head-unit-side** SSH installer targeting exact NAC Wave 4 EUR `44.07.33.32` WHD (1920×720) — patches `libCarPlayAL.so`, `libCarPlayHMILib.so`, 5 QML files, and installs a `wl_ivi_shell` Wayland touch-routing daemon | **Goal 4 (full widescreen CarPlay):** independently confirms our `libCarPlayAL.so` `0x37d514a0` (`1200→1920`) + `setClientProperties` RE (`notes/carplay-display-profiles-2026-11-28.md`), and reveals the two remaining head-unit layers needed for true fullscreen: `libCarPlayHMILib` surface sizing and `wl_ivi_shell` alpha-picking touch passthrough (property `11`). | **Partial (mechanisms, NOT patches).** Its direct binary/QML patches violate our no-shipped-byte-edit rule. Its **DLT foreground markers** and **runtime `wl_ivi_shell` alpha-picking client** (no byte edits) are directly testable in QEMU once CarPlay S3 / native `winston` are live. |

---

## 1. `ludwig-v/catplay` (`0.34-mod`, pushed 2026-12-01)

- **Repo:** <https://github.com/ludwig-v/catplay> (fork of `catplay-labs/catplay`)
- **Release:** [`0.34-mod`](https://github.com/ludwig-v/catplay/releases/tag/0.34-mod) — *"CatPlay v0.34.0 - PSA NAC Edition for X1600 and Anyka"* (published 2026-12-01 10:33 UTC)
- **Delta vs upstream `catplay-labs/catplay@v0.34.0`:** 23 commits ahead (`32f0b8292e` at tip; upstream `catplay-labs/catplay` has since advanced to `v0.37.0`).
- **Prebuilt assets (not downloaded):** `x1600-aic8800d80.7z` (Ingenic X1600) and `ak3918av130-aic8800d80.7z` (Anyka AK3918AV130), both targeting AIC8800D80 Wi-Fi/BT dongles.

### 1.1 Exact mechanisms in `0.34-mod`

All changes are **dongle-side** (the dongle acts as a CarPlay receiver/proxy toward the iPhone over Wi-Fi/BT and presents itself as a wired CarPlay phone/accessory toward the head unit over USB):

1. **PSA NAC integration mod (cluster, route guidance, album artwork):**
   - `f4d96c6a0f` (*carplay: negotiate and relay the instrument cluster display*): forwards alternate-screen display info, setup features, cluster UI commands, video config, and timestamped frames (`alt_screen_manager.rs`, `car_manager.rs`, `screen_frame_ext.rs`, `msg/info.rs`, `msg/setup.rs`), tying alternate stream teardown to the phone session.
   - `aa26af280a` (*iap2: relay native route guidance to subscribed displays*): advertises head-unit display capabilities, replays subscriptions, and translates component IDs while preserving maneuver, lane, and distance fields (`iap2_bridge/guidance.rs`, `catplay_carplay_rx_gadget/src/route_guidance.rs`).
   - `39196c24e0` & `615f8eb813`: forwards subscribed iAP2 Now Playing metadata and relays album artwork over iAP2 File Transfer.
   - **Important upstream caveat:** the release notes explicitly warn *"PSA NAC integration mod (will not work on stock NAC)"* — stock NAC W4 does not accept these cluster/guidance/artwork relays without head-unit-side enablement/modding.
2. **View-area transitions (`790419f572`):**
   - Forwards CarPlay `viewArea` transition commands from the head unit to the iPhone (`carplay_carplay/src/msg/commands/command.rs`, `car_manager.rs`).
3. **UX & pairing fixes:**
   - `1ad19cd9cb`: boots as `Carplay_Wireless`, remembers the vehicle model name + short ID for BT/Wi-Fi, and restarts with that name.
   - `da973ce518` & `32f0b8292e` (upstream [PR #42](https://github.com/catplay-labs/catplay/pull/42)): clips out-of-bounds pixels and shrinks long pairing prompts for narrow screens.
4. **Protocol & embedded-CPU hardening:**
   - Pure-Rust SRP-3072 backend (`956ae915ca`, `fe7ab95823`, `82f6141220`) preferred on MIPS, RISC-V 32, and ARM without NEON.
   - iAP2/RTSP resilience: preserve local receive limits during LSP negotiation (`318bc03ca0`), handle overlapping RTSP CSeq (`07d4724313`), keep audio/video running after iAP2 session errors (`4e83185e65`), handle late USB ACKs (`54ed3e911a`), retain wireless clock timing through missed replies (`f80bf62f7d`).

### 1.2 Comparison with our NAC W4 findings & emulator actionability

- **Matches `notes/CARPLAY-FEASIBILITY-2026-11-27.md` §2 (Goal 7b):** confirms that a CarPlay dongle *in front of* the NAC is the practical owner-facing path for wireless CarPlay and newer iAP2/cluster features without touching Apple's licensed stack on the head unit.
- **Does not replace our Goal 4 (widescreen) or native Goal 5 (wireless) tracks:** because `catplay` runs on an external dongle, it still renders inside whatever window/resolution the NAC declares (`1200×720` stock on WHD) unless the NAC side is also changed.
- **What is actionable in our emulator (QEMU):**
  - **Not runnable as a real-iPhone bridge in QEMU:** per `notes/re/carplay-emulator-plan-2026-12-10.md`, QEMU lacks a USB device-controller (UDC) model for NAC's `g_ffs`/NCM gadget path and has no MFi coprocessor.
  - **Protocol reference for S4 (`orangecar` / phone-side harness):** the Rust iAP2 LSP negotiation, File Transfer, Route Guidance, `viewArea` command framing, and RTSP CSeq handling in `ludwig-v/catplay` (and upstream `catplay-labs/catplay`) are clean, readable protocol references if we ever extend our S4 phone-side harness beyond basic session bring-up.
- **Requires real hardware:** evaluating `0.34-mod` on an X1600/AK3918 dongle in front of a real NAC W4 (and verifying what NAC-side mod its cluster/guidance relay requires).

---

## 2. `afu1986/NAC-CarPlay-Fullscreen` (pushed 2026-12-13)

- **Repo:** <https://github.com/afu1986/NAC-CarPlay-Fullscreen>
- **Target:** NAC Wave 4 EUR `44.07.33.32` with WHD `1920×720` panel (exact same firmware build we emulate).
- **Delivery:** Python CLI / Windows EXE that connects over **root SSH** to a live NAC, checks 12 file hashes (including `ScreenAreas.ini` as a guard), backs up targets, patches binaries/QML on system storage, installs a systemd service, and reboots.

### 2.1 Exact mechanisms (4 coordinated head-unit layers)

From `components/carplay_fullscreen/44.07.33.32.json` and `components/carplay_fullscreen/helpers/`:

1. **`usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` (2 hex edits)** — stock SHA-256 `d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377` (**identical** to our pinned artifact in `notes/CARPLAY-FEASIBILITY-2026-11-27.md` and `notes/carplay-display-profiles-2026-11-28.md`):
   - Offset `332960` (`0x514a0` → byte `0x78`): patches the exact `mov r0, #0x4b0` (1200 px) clamp we statically located in `CCarPlayManagerModel::configureDipo()` at vaddr `0x37d514a0` to `#0x780` (1920 px).
   - Offset `386312` (`0x5e508` → `23b100e3`): inside `CCarPlayConfigurationManager::setClientProperties()` (vaddr `0x37d5e4fc`), adjusting the display-properties setup forwarded to CEDC/DIPO.
2. **`usr/share/ovip/CarPlayHMILib/libCarPlayHMILib.so.1.0.0` (4 hex edits)** — stock SHA-256 `6841e16cdba3536285cbc9f2ebaaed29dffe1567aa2b7b9b72217464b6288245`:
   - Edits at offsets `146208`, `146224`, and `398520..398556` to expand the HMI-side CarPlay window/surface geometry beyond the stock centre strip.
3. **QML sidebar hiding + background clear (5 QML files):**
   - `LWHDScreenUILogicZ5.qml`, `LWHDScreenUILogicZ5_DS.qml`, `RWHDScreenUILogicZ5.qml`, `RWHDScreenUILogicZ5_DS.qml`: adds `import MonModule 1.0` and a 1-second `Timer` polling:
     `carouselHandler.isCarPlayConnected && carouselHandler.getCurrentApp() === 6` (`INTERNET_0008`),
     setting `opacity: carPlayInForeground ? 0 : 1` and `enabled: !carPlayInForeground`.
   - `INTERNET_0008SkinLogic.qml`: clears `backgroundImage : ""`.
4. **Wayland IVI alpha-picking touch routing (`sidebar-picking.c`, `foreground.sh`, `foreground-stream.sh`, `nac-carplay-sidebar-picking.service`):**
   - Hiding the QML sidebars visually (`opacity: 0`) is **not** sufficient for touch: the Wayland compositor (`winston` / `wl_ivi_shell`) still routes touches on the two `320×720` sidebar surfaces (`[1..9].<HMI_PID>.surfaces.zones.uifwk.ovip`) to `HMIInternalApplication`.
   - `foreground-stream.sh` tails `/tmp/dltoffline/*.dlt` via `dlt-convert -w -a`, watching two shipped DLT log lines:
     - `CarP HMI-.*HMIAdaptor::sltMainScreenVisible(bool)` (`visible = TRUE` / `FALSE`)
     - `UIAP FWKT.*CCarouselHandler::getCurrentApp()` (`"INTERNET_0008"` vs OEM app)
   - `sidebar-picking` is a minimal freestanding ARM EABI Wayland client connecting directly to `/tmp/wayland-0`, binding `wl_ivi_shell`, finding the two `320×720` sidebar surfaces plus `CARPLAY_MAIN_ZONE`, and toggling **IVI property `11` (alpha-picking threshold)** between `1` (CarPlay foreground → transparent sidebar pixels pass touches through to `CARPLAY_MAIN_ZONE`) and `0` (OEM foreground → normal sidebar touch).
   - Upstream's own *Known limits* honestly note: tested on one EUR `44.07.33.32` vehicle only; sidebars may disappear when opening the factory menu or shifting directly into reverse from CarPlay; DS icon may linger after cold start; physical right edge can be slightly cropped.

### 2.2 Comparison with our NAC W4 findings & emulator actionability

- **Independent confirmation of our RE:** validates our exact `libCarPlayAL.so.1.0.0` `configureDipo` (`0x37d514a0`) and `setClientProperties` (`0x37d5e4fc`) findings in `notes/carplay-display-profiles-2026-11-28.md`.
- **Fills two architectural gaps in our Goal 4 plan:**
  1. Our `T-CARPLAY-7` `LD_PRELOAD` shim (`libNacCarPlayProfile.so`) only interposes `libCarPlayAL::setClientProperties` (what the NAC *declares* to the iPhone). `NAC-CarPlay-Fullscreen` shows that true 1920×720 on WHD also requires **`libCarPlayHMILib` surface sizing** and **sidebar hiding + `wl_ivi_shell` alpha-picking touch passthrough**.
  2. The `wl_ivi_shell` **property 11 (alpha-picking threshold)** mechanism on `/tmp/wayland-0` is a clean, compositor-native way to pass touches through transparent sidebar surfaces without modifying `winston` or `ScreenAreas.ini`.
- **Strict rule boundary (non-negotiable):**
  - `afu1986/NAC-CarPlay-Fullscreen` writes patched binary and QML bytes onto NAC system storage. Our repo **forbids** editing shipped firmware/QML/binary bytes and forbids writing to NAND/eMMC. We must **not** vendor or apply its binary/QML patches.
- **What IS actionable in our QEMU emulator (compliant, zero shipped-byte edits):**
  1. **CarPlay S3 / P5 DLT witness markers (usable now):** use `CarP HMI-.*HMIAdaptor::sltMainScreenVisible(bool)` and `UIAP FWKT.*CCarouselHandler::getCurrentApp()` (`"INTERNET_0008"`) as concrete shipped DLT discriminators when debugging CarPlay S3 interface ownership and foreground transitions.
  2. **Pure-runtime `LD_PRELOAD` parity check (future P5b):** inspect `libCarPlayHMILib.so.1.0.0` around offsets `146208`/`146224`/`398520` (read-only REA) to see whether its geometry clamp is also interposable via `LD_PRELOAD` (like `libNacCarPlayProfile.so`) with zero shipped-byte edits.
  3. **Runtime `wl_ivi_shell` property-11 test (once Wave 60/61 native `--stock-os` `winston` renders on `/dev/fb0`):** test a clean-room runtime Wayland client toggling IVI property `11` on `/tmp/wayland-0` in QEMU to verify sidebar touch passthrough without touching any shipped file.
- **Requires real hardware (cannot be proven in QEMU):**
  - Real iPhone 1920×720 H.264 stream rendering, physical bezel/right-edge cropping, reverse-camera transition behaviour, and on-vehicle touch ergonomics.

---

## 3. Summary of recommended follow-ups (context only; not scheduled here)

1. **CarPlay S3 (current P5 blocker):** keep `HMIAdaptor::sltMainScreenVisible` and `CCarouselHandler::getCurrentApp()` (`INTERNET_0008`) in mind when capturing DLT (`CARP`/`AFWK`) during `onLaunchApplication(5)`.
2. **P5b widescreen (after S3 + native `winston` are live):** read-only REA of `libCarPlayHMILib.so.1.0.0` geometry path + clean-room `wl_ivi_shell` property-11 touch-passthrough test in QEMU (no shipped-byte edits).
3. **P5c / Goal 7b (owner hardware bench, outside QEMU):** `ludwig-v/catplay 0.34-mod` (or newer upstream `catplay-labs/catplay`) remains an owner-bench dongle option for wireless CarPlay; note its PSA NAC cluster mod requires non-stock NAC-side support.
