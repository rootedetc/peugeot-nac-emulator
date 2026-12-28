# Changelog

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
