# Changelog

## v0.8.4

- **Fixed BSI/VUC ECSPI1 flood regression (`launcher-rune/src/state.rs`, `launcher-rune/src/bsi.rs`):** Disabled auto-starting `bsi::Server` on Native launch (it was flooding `nac-vuc-inject.hex` with 26–71 periodic frames before guest RTP sync, overflowing the 64-word RX FIFO and hitting QEMU's 1,024 B `read()`/`ftruncate()` limit). Also paced `VucBridge::flush()` to at most `4` frames per batch with a `50 ms` inter-batch interval when manually enabled.
- **Fixed clearing Workspace Logs drawer (`launcher-rune/src/runner.rs`, `launcher-rune/src/ui_logic.rs`, `launcher-rune/src/views/workspace.rs`):** Shared `LOG_SPAM_PATTERNS` / `is_workspace_log_spam()` in `ui_logic.rs` and filtered spam *before* capping `ProcessSnapshot.logs` at 500 lines (while still running `st.vuc.observe()` on every raw line and writing 100% raw output to `last-run.log`).
- **Verification:** `cargo test --locked --manifest-path launcher-rune/Cargo.toml` (**154 + 24 passed, 0 failed**). Live gated Native `--full` boot on Mac: `HOME_READY` **152.50 s**, `SERVICES_READY` **261.48 s** (down from 355.49 s), `DIAG_COMPLETE` **280.59 s** (down from 434.95 s), `NAC_FULLOS_READY verdict=ok failed_units=0`, **0** `RX FIFO has overflowed`, **0** `dropped=[1-9]`.

## v0.8.3

- **Re-enabled auto-update (`launcher-rune/src/state.rs`):** Flipped `SELF_UPDATE_ENABLED` from `false` to `true` now that Rune release artifacts (`PSA-NAC-Emulator-macos-arm64.dmg`, `PSA-NAC-Emulator-linux-{x86_64,aarch64}.AppImage`, and `SHA256SUMS.txt`) ship on GitHub Releases. Users currently on `v0.8.0`–`v0.8.2` need one manual install of `v0.8.3`, after which in-app update checks and installs work automatically.

## v0.8.2

- **Brand & powertrain presets integrated end-to-end (`launcher-rune`, `tools/native_virtual_car_probe.py`, `run-native-qemu.sh`):** Added persisted `car_brand` and `car_powertrain` settings (`config.rs` with backward-compatible `skip_serializing_if` defaults), Brand & Powertrain selectors in **Settings → Vehicle preset & VuC**, live Preset display in the Workspace **BSI Telemetry** card, `NAC_CAR_PRESET` env propagation (`runner.rs`, `--print-config`), and vcar overlay seeding into both `ovip-sys-veh-drive-app` and `ovip-core-ssw-diag-telecoding` (with `vcar-calibration.service.d/zz-diag-telecoding.conf` ordering `Before=ovip-core-ssw-diag-telecoding.service`).
- **Engineering menu drop-in & toggle (`launcher-rune`, `tools/native_virtual_car_probe.py`, `emulator-rt/guest/stock-overlay/stage.sh`):** Added persisted `engineering_mode` toggle (`NAC_ENGINEERING_MODE=1`) that seeds `ERG_OVIP_DTR_BTEL_ENGINEERING_MODE_000=01`, packs `ovip-core-ssw-semdaemon.service.d/90-nac-engmenu.conf` and `ovip-sys-spy-semapplication.service.d/90-nac-engmenu.conf`, and strips `After=unfocussed.target` from the RAM copy of `ovip-sys-spy-semapplication.service` in `stage.sh`.
- **Live strict / permissive VuC CAN filter toggle (`launcher-rune/src/bsi.rs`, `views/workspace.rs`, `views/settings.rs`, `tools/native_vuc_rtp.py`):** Added the 28-ID `TX_FRAME_IDS` allowlist (exact parity with `tools/vuc_can_rules.py`), `BsiEngine::handle_guest_tx()` filtering in both `VucBridge::poll_tx()` and `Session::feed()`, persisted `vuc_strict` toggle in Settings and live **VuC: Strict / Open** pill in Workspace (reporting `"blocked"` vs `"flagged"` accurately and synced on `Reset defaults`), and `NAC_VUC_STRICT=1|0` handling in Python `VucBridge`.
- **Overlay cache fix:** Threaded `env` through `build_overlay_file()` → `overlay()` / `calibration()` / `climate_zones()` / `engineering_mode()` / `car_preset_rows()` so non-`os.environ` callers can never poison the cache with `os.environ` bytes.
- **Verification:** `cargo test --locked --manifest-path launcher-rune/Cargo.toml` (`launcher-rune`: **152 passed, 0 failed**; `psa-nac-prepare-assets`: **24 passed, 0 failed**); Python preset/overlay/VuC/quick-button suites pass.

## v0.8.1

- **VuC `/dev/vuc_can` wire header alignment & strict filtering (`tools/native_vuc_rtp.py`, `tools/vuc_can_rules.py`):** Verified against shipped `libCanPlugIn.so` (`44.07.33.32`) that NAC→VuC uses `0x42` while real VuC→NAC uses `0x02` (with `CCanPlugIn` ignoring byte 0 and ignoring `0x81`/`0x83` timeout defaults for `0x0E6`, `0x1D0`, `0x2AD`, `0x350`, and `0x3D0`). Updated `VucBridge.send_can()` to default to `0x02`, added `direction="tx"|"rx"|"any"` validation to `parse_can_packet()`, and added standalone `tools/vuc_can_rules.py` implementing the VuC TX allowlists (28 single-frame IDs, 3 ISO-TP long IDs, `0x0DB` 42.01.72.32 rule, 4 VuC-owned IDs), RX on-change/timed/always rules, and 5.1 s watchdog defaults with `check-tx` / `dump-tables` CLI.
- **Very long key presses & engineering-menu triggers (`tools/native_vuc_rtp.py`, `tools/nac_quick_buttons.py`):** Extended `key_event_values()` with `very_long` (`VLP 0x07` + `RELEASE 0x09`) and `very_very_long` (`VVLP 0x08` + `RELEASE 0x09`), wired staged hold/release timers into `nac_quick_buttons.py`, and documented `ERG_OVIP_DTR_BTEL_ENGINEERING_MODE_000=01` triggers (`media` / `drive`).
- **Brand & powertrain PCL presets (`tools/vehicle_presets.py`):** Added pure-stdlib preset resolver covering brands `0..7` (Peugeot, Citroën, DS, Toyota, Opel, Vauxhall, Holden, Fiat) and powertrains (`petrol`, `lpg`, `cng`, `diesel`, `phev`, `phev-4wd`, `flex`, `diesel-hybrid`, `electric`, `hydrogen`) with `--engineering-mode` and `list`/`coding` CLI. All 9 emitted PCL keys verified present (1 byte) in `OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`.
- **Verification:** `test_vuc_can_rules.py` (10), `test_vehicle_presets.py` (5), `test_nactwin_reference.py` (11), `test_native_vuc_rtp.py` (46), `test_nac_quick_buttons.py` (22) all pass; `tools/` **589/591** (11 skipped) and `tests/` **1,697/1,698** (48 skipped) — the only failures are pre-existing (`test_installed_host_artifacts_match_pins` local dev QEMU pin mismatch and two `README.md` checks from the v0.8.0 rewrite).

## v0.8.0

- **New Rune desktop launcher (`launcher-rune`) & unified embedded VM workspace:** Replaced the GPUI launcher as the default (`launcher-rs` kept as fallback). Launches Native and Fast sessions into a single `1280×780` workspace with the live `1920×720` RFB/VNC display (with Retina pointer mapping and `DesktopSize` resize), auto-started BSI telemetry, quick controls, and a collapsible, selectable/copyable Logs drawer with spam filtering.
- **Polished setup & auto-sizing window UX:** Integrated macOS transparent titlebar with standard traffic-light margins, center-anchored auto-sizing across views (zero cutoffs, zero dead space), auto-setup first workflow, step-aware live download progress (`% | GB | MB/s | ETA`), bounded 5-line log tail, "NAC assets" copy, boot-mode explanations, underlined/hover footer links, and refreshed README screenshots & collapsible Credits.
- **Fresh-PC online setup fixes:** Writable default pipeline base (`~/Library/Application Support/psa-nac-emulator/pipeline` on macOS, XDG on Linux), Python 3.9 `tarfile.extractall` compatibility + preflight check, Zig `0.14.1` auto-provisioning with full `lib/` tree copy/repair, `rt-stock-full.cpio.gz` fallback, post-prepare ordering fix, auto-passing QEMU `-L` keymaps when VNC is enabled, and `BUILD-NOTE-NO-QEMU.txt` packager marker when built with `ALLOW_MISSING_QEMU=1`.
- **Merged Tux + verbose boot progress splash (`nac-boot-splash`):** Classic Linux Tux logo paired with the scrolling `[  OK  ]` / `[FAILED]` boot console and bottom progress bar on `1920×720` `/dev/fb0`, built for both Native mode (ARM32 static musl, active automatically on `boot_splash=1` including embedded VNC) and Fast mode (AArch64 static musl, staged for `initrd`), cleanly handing off on the first non-black HMI frame.
- **Fast mode (`fast-usermode`) milestone — genuine `1920×720` welcome frame:** Wired into `View::Workspace`, mounts the matching read-only UI share (with preflight check when split assets lack it), restores `CommandManager` / `DateTime` / `InternetHMIGroupPlugin` with stock Winston, and verifies the real Peugeot welcome screen (`44,742` non-black pixels, 7 Wayland attach/commit pairs) in gated slot 9/10 runs.
- **CarPlay & Android Auto integration:** Added Settings → CarPlay & Android Auto with optional `f-io/LIVI` desktop session launch/stop supervision, user-supplied local MFi `.p7b` certificate / `.pk8` identity key pickers with DER header validation (`NAC_CARPLAY_MFI_CERT` / `NAC_CARPLAY_MFI_KEY`, zero keys bundled or logged), and opt-in Linux `--usb-host VID:PID` passthrough for native cold boots.
- **Verification:** `launcher-rune` **149 passed, 2 ignored** (plus genuine LIVI 11.1.0 smoke test); `test_prepare_from_update.py` + `test_fast_usermode.py` **46 passed**; `test_nac_boot_splash.py` + `test_boot_splash_fix.py` **51 passed**. `vehicle_tested=false`, `installable=false`.

**What's still in progress**
- **Fast mode interactivity:** Welcome frame renders cleanly; interactive HOME/touch and packaged Fast-mode startup remain experimental / WIP. Native mode remains the default working mode.
- **CarPlay & Android Auto:** `f-io/LIVI` runs in a separate host window and requires user installation; macOS wireless requires LIVI Link (no direct USB role-switch); real iPhone auth, video, and audio remain unverified.
- **Host QEMU pin:** `tools/test_native_home_trace.py` reports a SHA-256 mismatch on the local developer QEMU build (CI builds fresh pinned artifacts).

## v0.7.0

- **Redesigned native launcher UI ("Bezel"):** The Rust/GPUI desktop launcher has a new dashboard layout — a readiness rail that tracks Assets → Patched QEMU → Launch, a single prioritized banner for errors and update prompts, a display well, redesigned Logs, a guided setup flow, and refreshed Settings and Controls screens.
- **Built-in guided asset preparation:** The launcher can now prepare a launch-ready asset root from your own authorized Wave 4 files. Choose an already-extracted tree or an already-prepared folder, pick a separate output folder, and the new `psa-nac-prepare-assets` helper builds the boot images (zImage, board DTBs, early-audio initramfs, rootfs-sd.img) and stages runtime/UI assets, validating the layout before Launch is offered. Preparation never modifies your source files, and missing proprietary payloads are reported rather than fabricated. The same helper is available as a CLI.
- **New online firmware pipeline (GUI and CLI):** `tools/prepare_from_update.py` can download the official public Wave 4 `44.07.33.32` update tar (~6.3 GB) from the Stellantis CDN, verify its SHA-256, extract it, decrypt the SWL files with the public community WAVE4 key (fetched at runtime, never bundled), unpack the UBIFS rootfs on macOS using pure-Python `ubi_reader`, and prepare everything automatically. Requires `python3`, `openssl`, `curl`, and `ubi_reader` (`pip3 install ubi_reader`); allow 30–60 minutes and ~8 GB of free disk.
- **Complete setup guide & quick start:** `docs/DUMP.md` is now a start-to-finish setup guide (online pipeline, preparing from an existing tree, CLI usage, prerequisites, troubleshooting), and the README has a new Quick start section.
- **Packaging bundles the asset-preparation helper:** macOS `.dmg` and Linux `.AppImage` packages now include `psa-nac-prepare-assets`, so guided setup works from an installed app.

**What's still in progress**
- **Online pipeline prerequisites:** The guided download/decrypt path needs `python3`, `openssl`, `curl`, and `ubi_reader` installed, plus a large download; the offline "prepare from an existing tree" path remains available.
- **Proprietary runtime payloads:** Preparation reports missing proprietary files instead of fabricating them — some payloads may still need to be supplied from your own authorized dump.
- **Real iPhone CarPlay & all-in-one app launch:** Still works in progress, as in previous releases.

## v0.6.0

- **Near-instant ~2-second restarts:** If you already have a compatible saved state, the emulator now resumes straight to the home screen in about 2 seconds instead of waiting minutes to boot from scratch — and safely falls back to a normal boot if anything changes. You can also force a fresh start anytime with `--cold-boot`.
- **Faster normal cold starts:** Repeat launches prepare files over 70% faster (under 1 second instead of nearly 3 seconds). An optional `--fast-cold` mode also skips non-essential apps so a fresh boot reaches the home screen about 20% faster (around 2 minutes 18 seconds instead of nearly 3 minutes).
- **Working internet inside the emulator:** Fixed networking so the emulated dashboard can reach the internet through your computer. Name lookups, connections, and web requests now work out of the box when networking is enabled.
- **First live Mac GPU-accelerated graphics (optional `--gles-bridge`):** The optional graphics bridge now draws real Peugeot menu frames on Apple Silicon's GPU instead of stalling before connecting, with automatic fallback if anything unsupported comes up. The standard software renderer remains the default.
- **More realistic 1-zone and 2-zone A/C controls:** Updated climate emulation so both single-zone (matching cars with one shared temperature) and dual-zone setups behave properly. Air conditioning now starts on by default, with cleaner sync between the dashboard and control panel.
- **New Architecture switcher in the desktop launcher:** Added a simple picker so you can choose between **Native (Full Fidelity)** and an upcoming **Fast (Hybrid HVF/KVM)** mode. *Note: Fast mode is a preview that still requires building extra local components before it can boot.*
- **CarPlay & cockpit control groundwork:** Added cleaner cockpit controls — including a CarPlay panel, volume and mute control forwarding, recorded trip replay, and clearer diagnostic logs — along with new reference tools for future Apple CarPlay and connected-services work.
- **Clean test results:** All **2,326 automated offline tests** (**2,266 Python + 60 Rust**) pass with zero failures.

**What's still in progress**
- **Real iPhone CarPlay:** Still needs Apple authentication before an actual phone can connect.
- **Fast hybrid mode:** Still needs extra local setup before it can boot.
- **Optional GPU bridge:** Remains opt-in and early while broader visual and speed checks continue.
- **All-in-one app launch:** Reliably opening all built-in apps in a single boot is still being worked on.

## v0.5.0

- **Better audio compatibility:** The emulator's virtual audio now uses the exact sound-output name the Peugeot infotainment software expects, helping the built-in Radio and Media apps run without audio errors.
- **Early Apple CarPlay foundation (optional preview):** Added an optional virtual USB device mode so the emulated system can switch from USB host to USB device mode and load its built-in CarPlay network driver. Also added new diagnostic tools to check CarPlay readiness, wireless discovery, and connection milestones. *Note: connecting a real iPhone does not work yet.*
- **Optional GPU acceleration bridge (`--gles-bridge`):** Added an opt-in launch flag to send graphics work to your computer's own GPU renderer. The normal, stable software renderer remains the default and is unchanged. *Note: still experimental — live in-app frame rates have not been verified yet.*
- **Clearer screen & touch troubleshooting:** Added better tools to help figure out why an app screen shows black or misses a tap, and improved app-switching checks so brief blank loading frames aren't treated as failures.
- **Automatic cockpit map framing:** The cockpit map view now automatically matches your installed crop settings and falls back safely to defaults when none are set.
- **Snappier startup checks & cleaner tests:** Reduced unnecessary background overhead while waiting for dashboard apps to launch, and fixed a host network test that could previously get stuck. All **2,240 automated offline tests** (2,183 Python + 57 Rust) pass with zero failures.

**What's still in progress**
- **Real iPhone CarPlay:** Still needs the full USB handshake and Apple authentication before an actual phone can connect.
- **Optional GPU bridge:** Live speed and visual checks inside running apps are still pending.
- **All-in-one app launch:** Reliably opening all 6 built-in apps in a single boot is still being worked on.

## v0.4.1

- Combine the v0.4.0 GAL2D, snapshot, BSI/CAN and launcher changes with the v0.3.2 guest GLES mirror and Wayland buffer hooks.
- Support bounded top-down BGRA8 SWAP replies from both the fixed GLES2 renderer and the shader mirror. Guest apps still default to Mesa softpipe. Live guest presentation remains unverified.
- Cache packed initramfs overlays by input content to avoid repeat packing on unchanged launches. Set `NAC_BUILD_CACHE=0` to bypass the cache.

## v0.4.0

### Highlights
- **GAL2D SIMD & ABI v3 hardware offload:** bit-exact SSE2/NEON straight-alpha blend (~5.1× faster at 1920×720) and fill (~1.5×), reusable device-owned GVA scratch buffer, plus host-offloaded global-opacity fades, premultiplied blends, and nearest-neighbor scaled blits (with v1/v2 backwards compatibility).
- **Instant snapshot seeding & launch latency:** Linux `FICLONE` / sparse `SEEK_DATA` / `copy_file_range` and macOS `clonefile` fast seeding in `qemu-snapshot-seed.patch` (<50 ms QEMU restore on a 624 MB snapshot), `qemu_sha256` caching, 15 ms VUC host polling, and cached `--audio-live` probe verdict.
- **Bidirectional BSI/CAN ↔ VUC ECSPI1 bridge:** opt-in `NAC_VUC_TX_CAPTURE_PATH` guest→host TX capture (verified live with 9 checksum-valid guest RTP frames), byte-compatible Rust RTP/queue/TX bridge in `launcher-rs`, and Python/cockpit TCP ↔ VUC bridging.
- **Opt-in host GLES2 renderer (`NG_RENDER`):** wired real Linux EGL/GLES2 (and macOS ANGLE/Metal) offscreen execution into `tools/gles_bridge/host_dispatch.py` (~63.7 fps at 1920×720 on Linux Mesa Intel Iris Xe; standalone/opt-in foundation).
- **Linux launcher, AppImage & Wave 4 guest-hook fixes:** fixed Wave 4 BusyBox v1.21.1 `command -v` / `timeout -t` guest-hook hang (verified live `NAC_USER_HOOKS_DONE n=1 fail=0`), added `PR_SET_PDEATHSIG`/signal teardown & AppImage manifest/Exec fixes, and brought `tools/check_host.sh` to 0 failures across 2,132 tests.

### Known limits
- `NG_RENDER` is not yet wired into guest Qt5 apps.
- `--full --loadvm` still repacks overlays before QEMU exec.
- Single-boot 6/6 HMI apps and live audio sink routing are still in progress.

## v0.3.2

### Highlights
- **Host-backed GLES/EGL bridge pipeline (Tasks 1–8):**
  - Routed opt-in NGLS clear, shader compile, program link, vertex attribute upload, `glDrawArrays(GL_TRIANGLES)`, and bounded top-down BGRA8 `SWAP` readback through the isolated GLES2/ANGLE Metal pbuffer (`tools/gles_bridge/`).
  - Connected the native C client (`nac_gles_bridge_client.*`) and opt-in dispatch library (`NAC_GLES_BRIDGE=1`) end-to-end over real socket transport while keeping Mesa softpipe as the default fallback.
  - Added bounded `wl_shm` pool/buffer mapping tracking and opt-in Wayland proxy lifecycle hooks (`wl_proxy_marshal_array_constructor`) for pre-attach BGRA presentation.
  - Verified ARM EABI5 cross-builds across the dispatch and Wayland shims.

### Known limits
- Guest Qt5 applications still default to Mesa softpipe until live guest presentation is enabled and validated in QEMU.

## v0.3.1

### Highlights
- **Verified QEMU binary + patch manifest preflight:** launcher now checks both the selected `qemu-system-arm` executable hash and all bundled `tools/patches/*.patch` hashes (`tools/qemu_manifest.py`), respects `NAC_REPO_ROOT`, uses a separate source cache per patch set, and offers a clean **Rebuild QEMU** action.
- **Packaged helper library auto-build:** missing ARM compatibility helper `.so` files are now compiled on demand into the host build cache for packaged apps (verified 3 builds / 3 cache hits).
- **Boot & splash fixes:** preserve guest pixels on framebuffer pan, bind VLow from the movable RAM filesystem instead of initramfs, and use Wave 4's `systemctl is-active` before guest hooks.
- **Standalone Metal/ANGLE GLES2 readback:** added isolated GLES2 pbuffer verifying Apple Silicon Metal readback orientation and channels (standalone foundation only — guest GL offload is not wired yet).
- **Verified slot 8 headless run:** `REPORT_DONE`, `failed=0`, `GAL2D hit=256 sw=0` on freshly rebuilt native Cocoa QEMU `0033a0a8…`.

### Known limits
- VLow RAM bind and older-`systemctl` guest hook fixes landed after the slot 8 boot (verified by offline tests; gyro service remains masked).
- Host-backed GLES/EGL is verified standalone only; guest Qt apps still render with Mesa softpipe until the bridge is connected.

## v0.3.0

### Highlights
- **Stale/unpatched QEMU warning & Rebuild button:** the launcher verifies required `nac-gal2d` / `NAC_NATIVE_VUC_SYNC` markers and the new `.nac-patches-sha256` patch manifest, warning users with a one-click **Rebuild QEMU** banner when their binary predates current patches.
- **GAL2D command batching enabled by default:** `tools/build_gal_shim_overlay.py` now forwards `NAC_GAL2D_BATCH=1` into `wayland.service` (opt out with `NAC_GAL2D_BATCH=0`).
- **Faster boot & responsiveness:** batched Wave 4 RAM unit staging, QMP-driven USB probe completion, trimmed broker waits, immediate touch wakeup with complete MT reports, and optimized GAL2D layer fades & scaled blits.
- **Persistent boot splash fix:** keeps verbose boot progress visible through black Wayland wipes until a real HMI frame appears.
- **Removed fake cluster screen:** reverted the host-drawn Peugeot 208 cluster mockup so the app never ships fabricated dashboard UI.
- **QEMU 11.1.4 retained:** verified against upstream `v11.2.0` (no verified Cortex-A9 speedup, one Kconfig conflict in `nac-gal2d`).

## v0.2.0

### Highlights
- **Native Rust CAN/BSI feedback engine** (`launcher-rs/src/bsi.rs`) with 71-frame baseline, 20 ms per-ID pacing, framed localhost TCP transport, live frame history, and manual hex injection.
- **Persistent verbose boot splash fix:** serial diagnostics routing in `nac-boot-splash.service`, 5-poll HMI handoff confirmation, partial-wipe glyph recovery, bounded `kmsg` draining, and 3 s quiet-phase ticker.
- **GAL2D shared-RAM command batching** (`NAC_GAL2D_BATCH=1`, 16-descriptor ring with single MMIO doorbell) and **host-backed GLES/EGL bridge foundation** (`tools/gles_bridge/`, `docs/GLES-BRIDGE.md`).
- **Launcher polish:** clipped `> Logs` bar, `600×640` window height so nothing clips in Settings, and clean footer layout.

## v0.1.0

Initial public release.

### Highlights
- **Native GPUI + Rust launcher** for macOS (Apple Silicon) and Linux (`x86_64` / `aarch64`) — zero Python required.
- **Built-in Controls view** with 18 front-panel & steering-wheel keys, rotary knobs, and BSI/climate controls.
- **Styled desktop installers:** drag-to-Applications macOS `.dmg` (flat 2D icon, light neutral-gray background) and Linux `.AppImage`.
- **In-app auto-updater** with SHA-256 verification and atomic swap/relaunch.
- **Expandable, copyable Logs panel** with per-run log replacement (`last-run.log`).
- **Patched QEMU 11.1.4 i.MX6** with 100% `nac-gal2d` hardware 2D offload, `savevm`/`loadvm` instant resume (~4 s), and USB/Audio/Radio/Connectivity/Nav stack.
- **Performance optimizations:** vectorized GAL2D blending & single-pass GVA translation, batched broker polling, deferred bulk report dumps, deadline-based LCDIF VSYNC scheduling, lower-overhead VUC polling, and auto-activated `vlow_stub` / `gyro_sleep` / `erg_defaults` compatibility shims.
- **Firmware guide:** concise setup & layout reference in `docs/DUMP.md`.
