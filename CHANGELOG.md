# Changelog

## v0.2.0

### Highlights
- **Pure Rust/GPUI Peugeot 208 instrument cluster** (`Controls → Cluster`) with digital speedometer, gear, RPM/fuel/range, temps, indicators, media/nav readout, CAN decoding, and local demo controls — zero Python required.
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
