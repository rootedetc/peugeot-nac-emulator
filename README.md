# Peugeot NAC full-OS emulator

The native launcher runs the shipped ARM Linux kernel and systemd on a patched QEMU 11.1.4 i.MX6 model. The SD root filesystem stays unmodified. QEMU uses disposable writes with `snapshot=on`. The stock UI uses software graphics and RAM-only overlays. Some peripheral services still use stand-ins.

Current verified state and open limits: [notes/STATUS-2026-12-20.md](notes/STATUS-2026-12-20.md).

## Build and run

Use an owner Mac with the pinned firmware bundle under `firmware/w4-44.07.33.32`, the staged Mesa and UI assets under `emulator-rt/guest`, Zig under `tools/zig`, dtc, cpio and the QEMU build dependencies. The builder expects a dedicated Git checkout of QEMU at tag `v11.1.4` and applies nine patches there (ECSPI1 VUC sync, clean I2C NACK, ARM secure CP15 migration, POSIX snapshot seed, 3 MHz GPT, LCDIF + VSYNC, high-speed USB audio, and `nac-gal2d`). Linux x86_64 is supported for both headed SDL2 and headless lanes: `tools/build_qemu_native.sh` enables SDL when `pkg-config sdl2` succeeds (otherwise it builds headless). An isolated worktree must point `NAC_ASSETS` at the populated checkout that holds the firmware, images, Zig and boot initramfs. On macOS, `brew install e2fsprogs` is required for persist and nav-map inspection: the tools are keg-only, and the launcher searches the Homebrew sbin directories for `mkfs.ext4` and `debugfs`. On Linux, install `e2fsprogs`, `libsdl2-dev` for the SDL2 window, and `libpulse-dev` plus a running PulseAudio or PipeWire-pulse session for `--audio-live`.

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

### Quick-start commands (macOS Cocoa and Linux SDL2)

Always launch through `tools/qemu_gate.sh` and choose a free slot (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<1..10>`). The same `--full` command opens Cocoa on macOS and SDL2 on a Linux desktop:

```sh
# One command: stock UI, virtual car, HMI apps, Phone/BT, Wi-Fi and radio mocks
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full

# Fit the 1920x720 panel: Cocoa zoom-to-fit, SDL2 fullscreen
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full --scale 2

# Host audio, local MP3s and an owner-supplied read-only Navigation map.
# TomTom owner maps need PSA.NKS to decrypt map tiles.
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full --audio-live --usb-mp3 ./music --nav-map ./owner-map.img

# Snapshot a ready --full session (private directory, never committed)
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full --savevm /tmp/nac-snap
# Once HOME is ready: python3 tools/native_snapshot.py save /tmp/nac-snap/qmp
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --full --loadvm /tmp/nac-snap

# In the interactive window the carousel opens on HOME, not at boot. The
# launcher prints "NAC_VUC_HOME path=..." and "NAC_VUC_INJECT path=...".
# From another terminal press HOME or any of the 10 verified FMUX keys:
python3 tools/native_vuc_rtp.py --home-counter <path> home
# The stock popup closes itself after 7 s; touching it restarts the timer.
# Quick-button Tk window (same labels on macOS and Linux):
#   macOS: /usr/bin/python3 has Tk (Homebrew python3 often does not)
#   Linux: install python3-tk and run from a graphical session
/usr/bin/python3 tools/nac_quick_buttons.py --home-counter <path> --queue <inject-path>   # macOS
python3 tools/nac_quick_buttons.py --home-counter <path> --queue <inject-path>            # Linux

# Bare interactive stock UI (no Phone/Wi-Fi/radio mocks)
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh

# Minimal lane instead (shipped systemd, no UI/virtual-car defaults)
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=2 sh tools/qemu_gate.sh \
  ./run-native-qemu.sh --stock-os
```

Use `--radio-mock` or `--connectivity-mocks` individually with the stock UI.
Add `--display sdl` to select the SDL2 window explicitly on Linux. Resume a
snapshot with `--loadvm /tmp/nac-snap` and the same options and media paths.
Linux `--savevm`/`--loadvm` need `--headless` or `--display sdl`. The combined
configuration is covered offline. See the [status board](notes/STATUS-2026-12-20.md)
for runtime evidence on MP3 indexing, connectivity and Navigation.

The default binary is `$HOME/nac-qemu-native/qemu-system-arm`. If that file is
missing, build it with `sh tools/build_qemu_native.sh`. If firmware or images
are missing, set `NAC_ASSETS` to the populated checkout. The packer rebuilds `emulator-rt/images/rt-stock-full.cpio.gz` from the firmware initramfs and stock overlay. Rebuild after changing guest assets; if a cached base `rt-stock-full.cpio.gz` lacks the `--with-display` payload (`nac/mesa`, `nac/assets`, `/nac` helpers), `run-native-qemu.sh` automatically packs and caches a RAM fallback overlay via `tools/build_mesa_display_overlay.py`, and `tools/native_vuc_whd.py` falls back to the committed genuine Pixel/Pixel HD artwork when `ui-pixel-hd.tar.gz` is absent. Add `--headless` for serial output, `--scale 2` to fit the window, or `--mem 2G` to adjust guest RAM. Use `./run-native-qemu.sh --print-config` to inspect settings without launching QEMU.

The bare command takes no flag and no env var: it boots the complete native NAC, and `--stock-os` selects the minimal bare-systemd lane. `--headless`, `--no-vcar` and `--no-net` opt out of the window, the virtual car and the emulated NIC; an interactive lane arms the NIC by itself when the pinned QEMU has libslirp, and degrades to `-nic none` with one marker line when it does not.

The virtual-car overlay (`--vcar`, on by default with `--stock-ui`) always carries a helper freshly built from this checkout: `emulator-rt/guest-src/build_mock_vehicle.sh` builds `libNacMockVehicle.so` (with stateful Climate feedback in `nac_climate_state.h` and live vehicle telemetry + Driving-functions push-LED feedback in `nac_drive_state.h`) and packs it as `nac-full/helpers/libNacMockVehicle.so` after the base archive. It also seeds real PCL/RCT telecodes for **Drive → Vehicle settings** (Parking, Headlights, Comfort, Safety), **Drive → Driving functions**, and **Applications → Connectivity** (CarPlay, Android Auto, MirrorLink, Connected Apps).

Stock boots attach a disposable 8 MiB ext4 medium as `/dev/persist` for the
shipped `Data-mnt-wt.mount`. The launcher creates the image per run and uses
`snapshot=on` for both it and `rootfs-sd.img`. With `--usb-mp3` or
`--nav-map`, all attached storage media share one USB controller as
separate LUNs. `NAC_STOCK_VUC_PERSIST=0` opts out. A host without
`mkfs.ext4` uses tmpfs `/Data` and reports the fallback. Staging `ntw.ko`
uses the guest rootfs module or read-only `debugfs` extraction when an
unpacked firmware tree is unavailable.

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
- TomTom owner maps need `PSA.NKS` to decrypt map tiles. `--nav-map` can attach a read-only dataset, but Navigation cannot decrypt tiles without that owner key file. The in-tree `PSA.NKS` is a firmware placeholder, not a map.
- `--audio-live` uses emulated USB audio when supported. `--audio-serial` selects the fallback explicitly. The serial path streams PulseAudio PCM to CoreAudio on macOS or `paplay`, `pw-cat` or `aplay` on Linux. Linux USB audio needs a QEMU built with PulseAudio (`libpulse-dev`) and a running host sound server.
- The stock rootfs has no MP3 decoder, so the launcher cross-builds `nac-mp3-decode` (vendored CC0 minimp3, `emulator-rt/guest-src/build_mp3_decode.sh`, pinned Zig) into the native-audio overlay; `--usb-mp3` needs no host-side decoder or prebuilt staging path. `NAC_MP3_DECODER=/path/to/arm-binary` overrides the build.
- Host checks verify the pinned SD image, native prerequisites, syntax, synthetic witness and unit suites. Offline tests alone cannot establish boot, touch, HOME or vehicle behavior.

`vehicle_tested=false` · `installable=false` · `installability_verified=false`
