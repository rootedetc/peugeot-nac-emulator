# Peugeot NAC full-OS emulator

The native launcher runs the shipped ARM Linux kernel and systemd on a patched QEMU 11.1.4 i.MX6 model. The SD root filesystem stays unmodified. QEMU uses disposable writes with `snapshot=on`. The stock UI uses software graphics and RAM-only overlays. Some peripheral services still use stand-ins.

Current verified state and open limits: [notes/STATUS-2026-12-20.md](notes/STATUS-2026-12-20.md).

## Build and run

Use an owner Mac with the pinned firmware bundle under `firmware/w4-44.07.33.32`, the staged Mesa and UI assets under `emulator-rt/guest`, Zig under `tools/zig`, dtc, cpio and the QEMU build dependencies. The builder expects a dedicated Git checkout of QEMU at tag `v11.1.4` and applies nine patches there (ECSPI1 VUC sync, clean I2C NACK, ARM secure CP15 migration, POSIX snapshot seed, 3 MHz GPT, LCDIF + VSYNC, high-speed USB audio, and `nac-gal2d`). Linux x86_64 is supported for both headed SDL2 and headless lanes: `tools/build_qemu_native.sh` enables SDL when `pkg-config sdl2` succeeds (otherwise it builds headless and the launcher keeps `display=none`). An isolated worktree can point `NAC_ASSETS` at the populated checkout that holds the firmware, images, Zig and boot initramfs. On macOS, `brew install e2fsprogs` is enough: the launcher and nav-map preflight search the keg-only Homebrew sbin directories for `mkfs.ext4` and `debugfs`.

```sh
export QEMU_SRC=/tmp/nac-native-11.1.4
sh tools/build_qemu_native.sh
python3 tools/stock_full_boot.py --with-display
sh tools/check_host.sh
```

The guest helpers `run-native-qemu.sh` cross-compiles on every boot (`libGAL.so`,
`libNacWaylandEgl.so`, `nac-mt-touch-bridge`, `libNacStatuslineShm.so`,
`nac-mp3-decode`, `nac-jukebox-count`, `libNacMockVehicle.so`, and opt-in
`libNacPhoneMock.so` / `libNacWifiMock.so`) plus the fallback display-payload
overlay (`tools/build_mesa_display_overlay.py`, keyed with `--key-tree`) go
through `tools/host_build_cache.py`, a content-addressed host cache keyed on
the sources, headers, Zig binary/version and guest sysroot libs. Entries live
in `${NAC_BUILD_CACHE_DIR:-${XDG_CACHE_HOME:-~/.cache}/nac-emulator/guest-bins}`
and are published atomically, so parallel gate slots share them safely.
`NAC_BUILD_CACHE=0` forces a fresh compile (the pre-cache behaviour).

### Quick-start commands (macOS)

Always launch through `tools/qemu_gate.sh` and choose a free slot (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<1..10>`):

```sh
# Cold boot interactive Cocoa GUI: the bare command is the complete native NAC
# (GAL shim, LVDS, touch, /dev/persist, virtual car, HMI apps, emulated NIC)
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh

# In the interactive window the carousel opens on HOME, not at boot. The
# launcher prints "NAC_VUC_HOME path=..." (and "NAC_VUC_INJECT path=..." when
# queue polling is enabled). From another terminal press HOME or any of the 10
# verified FMUX channel-5 keys (home, media, climate, navigation, driving,
# phone, applications, settings, vol_up, vol_down):
python3 tools/native_vuc_rtp.py --home-counter <path> home
# The stock popup closes itself after 7 s; touching it restarts the timer.
# Or drive the quick buttons from the separate Tk window:
# macOS: /usr/bin/python3 has Tk; Linux: install python3-tk
python3 tools/nac_quick_buttons.py --home-counter <path> --queue <inject-path>

# Minimal lane instead (shipped systemd, no UI/virtual-car defaults)
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --stock-os

# Save a ready VM snapshot, then resume it (private directory, never committed)
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --stock-ui --savevm /tmp/nac-snap
# Once ready, in another terminal: python3 tools/native_snapshot.py save /tmp/nac-snap/qmp
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --stock-ui --loadvm /tmp/nac-snap
# Linux runs the same two lanes headed (SDL2) or with --headless:
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --stock-ui --loadvm /tmp/nac-snap
# Runtime witness (gated, save + resume + frames + touch, writes result.json):
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 sh tools/qemu_gate.sh \
  python3 tools/native_snapshot_witness.py --out /tmp/nac-snap-witness

# Attach a local MP3 file (or directory) as a virtual USB stick + live host audio
# (macOS CoreAudio; on Linux paplay/pw-cat/aplay are auto-detected, pin one with
# NAC_AUDIO_PLAYER=aplay). Shipped /usr/bin/mms indexes the USB stick into
# /var/lib/mms/jukebox.db; omit --audio-live to keep the null PulseAudio sink.
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --stock-ui --usb-mp3 song.mp3 --audio-live

# Opt-in Phone/BT (PhonePlugin_BT) + Wi-Fi (WIFI.MgrService) mock providers:
NAC_STOCK_CONNECTIVITY_MOCKS=1 NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 \
  sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-ui --headless
```

The default binary is `$HOME/nac-qemu-native/qemu-system-arm`. The packer rebuilds `emulator-rt/images/rt-stock-full.cpio.gz` from the firmware initramfs and stock overlay. Rebuild after changing guest assets; if a cached base `rt-stock-full.cpio.gz` lacks the `--with-display` payload (`nac/mesa`, `nac/assets`, `/nac` helpers), `run-native-qemu.sh` automatically packs and caches a RAM fallback overlay via `tools/build_mesa_display_overlay.py`, and `tools/native_vuc_whd.py` falls back to the committed genuine Pixel/Pixel HD artwork when `ui-pixel-hd.tar.gz` is absent. Add `--headless` for serial output, `--scale 2` to fit the window, or `--mem 2G` to adjust guest RAM. Use `./run-native-qemu.sh --print-config` to inspect settings without launching QEMU.

The bare command takes no flag and no env var: it boots the complete native NAC, and `--stock-os` selects the minimal bare-systemd lane. `--headless`, `--no-vcar` and `--no-net` opt out of the window, the virtual car and the emulated NIC; an interactive lane arms the NIC by itself when the pinned QEMU has libslirp, and degrades to `-nic none` with one marker line when it does not.

The virtual-car overlay (`--vcar`, on by default with `--stock-ui`) always carries a helper freshly built from this checkout: `emulator-rt/guest-src/build_mock_vehicle.sh` builds `libNacMockVehicle.so` (with stateful Climate feedback in `nac_climate_state.h` and live vehicle telemetry + Driving-functions push-LED feedback in `nac_drive_state.h`) and packs it as `nac-full/helpers/libNacMockVehicle.so` after the base archive. It also seeds real PCL/RCT telecodes for **Drive → Vehicle settings** (Parking, Headlights, Comfort, Safety), **Drive → Driving functions**, and **Applications → Connectivity** (CarPlay, Android Auto, MirrorLink, Connected Apps).

Every stock boot (`--stock-os`, `--stock-ui`, `--vcar`) without `--usb-mp3` also attaches a disposable 8 MiB ext4 medium that the guest exposes as `/dev/persist`, so the shipped `Data-mnt-wt.mount` mounts `/Data/mnt-wt` read-write out of the box (no `VCAR_CALIBRATION_SKIPPED_no_snapshot_mount`). Staging `ntw.ko` automatically falls back to read-only `debugfs` extraction from `rootfs-sd.img` or the guest rootfs module when an unpacked firmware tree is absent. The image is created per run under the launcher's temp dir and served with `snapshot=on`; the shipped `rootfs-sd.img` stays `snapshot=on` and is never written. On `--usb-mp3` boots, auto-persist automatically degrades to the RAM tmpfs `/Data/mnt-wt` (`NAC_STOCK_VUC_PERSIST=0`) to avoid QEMU 11.1.4's `vmstate_register_with_alias_id` dual-`usb-storage` port collision on non-PCI i.MX controllers. `NAC_STOCK_VUC_PERSIST=0` also opts out explicitly; a host without `mkfs.ext4` degrades to the tmpfs `/Data` with a warning.

### Interactive boot splash

A headed lane (`display=sdl` / `display=cocoa`) additionally packs a pre-Wayland
verbose boot console: `emulator-rt/guest-src/nac_boot_splash.c`, built static ARM
musl through `tools/host_build_cache.py` and started by `nac-boot-splash.service`
(no `After=nac-prepare.service`, `Before=wayland.service`). It owns `/dev/fb0`
only while nothing else does: a black terminal that scrolls real boot records
(milestone files plus `/dev/kmsg`) as a classic Linux verbose log — green
`[  OK  ]` for a completed step, red `[FAILED]` for a failed one, indented text
for work in progress, raw kernel lines at the left margin — with a slim progress
bar along the bottom. The page is cleared once; after that each new record costs
exactly one line (the text block `memmove`s up one line height when it fills)
and the bar is only extended when the percentage changes, so an idle tick writes
zero framebuffer bytes. The moment the first real HMI frame is ready (staying active across Wayland
startup so the window does not sit on a blank screen), it stops writing,
unmaps and exits 0, letting `winston` own `/dev/fb0` cleanly. It never draws
or replaces an HMI screen (G8).

**`--headless` / `display=none` always keeps `boot_splash=0`, even with
`NAC_BOOT_SPLASH=1`**, so the P0 and snapshot witnesses that measure
lit-vs-black `/dev/fb0` frames can never mistake the splash for a lit HMI frame.
`NAC_BOOT_SPLASH=0|1` overrides the headed default only; `NAC_NATIVE_CONFIG`
reports `boot_splash=0|1` and `boot_splash_source=default|env|headless`.

### Snapshot lane notes

`--savevm`/`--loadvm` are POSIX: the patched QEMU stages the disposable overlay
(`tools/patches/qemu-snapshot-seed.patch`) and the launcher keeps QEMU's temp
child inside the private snapshot directory. Linux accepts `--headless` or
`--display sdl`. A snapshot directory is host-local scratch: never commit it,
and recreate it after changing the QEMU patch set (the vmstate layout is
version-pinned).

### Current limitations

- Emulated software graphics (CPU-bound Mesa/GAL shim) and RAM-only overlays; no real vehicle CAN/VUC hardware or persistent NAND/eMMC writes.
- Audio streams from guest PulseAudio over a secondary QEMU serial socket to the host sound server: macOS `AudioToolbox` CoreAudio (`tools/macos_coreaudio_stream.py`) or Linux `paplay`/`pw-cat`/`aplay` (`tools/linux_pcm_stream.py`), both zero third-party dependencies and sharing `tools/host_pcm.py`. `--audio-live` preflights the Linux player before the boot.
- The stock rootfs has no MP3 decoder, so the launcher cross-builds `nac-mp3-decode` (vendored CC0 minimp3, `emulator-rt/guest-src/build_mp3_decode.sh`, pinned Zig) into the native-audio overlay; `--usb-mp3` needs no host-side decoder or prebuilt staging path. `NAC_MP3_DECODER=/path/to/arm-binary` overrides the build.
- `--savevm`/`--loadvm` are POSIX (macOS Cocoa or Linux headless): `tools/patches/qemu-snapshot-seed.patch` stages the disposable overlay with `read/write(2)` + `link(2)` in `block.c`, and both lanes expose the QMP socket for the save/resume witness. The patched binary is still required; an unpatched build fails closed.
- Host checks verify the pinned SD image, native prerequisites, syntax, synthetic witness and unit suites. Offline tests alone cannot establish boot, touch, HOME or vehicle behavior.

`vehicle_tested=false` · `installable=false` · `installability_verified=false`
