# Peugeot NAC Wave 4 — real-firmware emulator

Private project. This repo runs the genuine Peugeot/Citroën NAC Wave 4
infotainment firmware (`44.07.33.32_NAC-r0`, ARM i.MX6, Qt 5.5, eglibc 2.18)
in QEMU on macOS/Linux: real kernel, real rootfs, real HMI, real app binaries,
mouse-as-touch. No pre-rendered screens and no host-drawn UI.

> `vehicle_tested=false` · `installable=false` · `installability_verified=false`
> Nothing here has been run on a car or is flashable. Normal QEMU runs use
> `snapshot=on`. The documented instant-boot exception uses a disposable qcow2
> overlay backed by the read-only firmware image; see the historical design
> reference
> [`notes/instant-boot-2026-11-28.md`](notes/instant-boot-2026-11-28.md).

**Current board (updated 2026-12-17):** [`notes/STATUS-2026-12-14.md`](notes/STATUS-2026-12-14.md)
**Goals and rules:** [`GOALS.md`](GOALS.md) · **Doc index:** [`notes/INDEX.md`](notes/INDEX.md)

## Linux x86_64 bring-up — 2026-12-16 (updated 2026-12-17)

Patched QEMU 11.1.4 runs the shipped ARMv7 kernel and HMI on Ubuntu 24.04
using TCG. The two display paths have different results:

- **Combined lane:** the shipped six-tile carousel renders. The first
  Navigation tap reached Qt and launched the app, but the witness saw no
  Navigation frame and did not dispatch HOME.
- **Native stock Wayland:** the four-vCPU repeat passed the P0 witness with
  genuine composition, causal touch and zero failed units. The report finished
  at 303.9 s and the shipped panel reached **Empty list**. The native six-tile
  carousel, Navigation ordinary show/first frame, VUC/persistence, and the boot
  budget are still open.
- **Climate (2026-12-17):** verified a genuine 1920×720 distinct raw app stream
  (accepted frame, 15,737 non-black pixels) and `com.ovip.hmi.ClimateService`
  ownership (`pid=3115`) with matching base rootfs SHA-256. Interactive
  controls remain unproven.
- **Media:** the shipped app opened and the stock service listed the
  jukebox. Populated rows, source selection and playback remain unverified.
- **Applications:** launched and connected on Linux, but the frame fell below
  the witness threshold and `InternetDataService` did not register.
- **Settings:** a separate Linux run opened the shipped primary screen with
  34,912 content pixels. The Options subview and counted HOME return remain
  unverified.

![Linux combined lane: shipped six-tile carousel with Navigation highlighted](evidence/linux-x86-bringup-2026-12-16/combined-carousel-navigation.png)

[Native touch: before](evidence/linux-x86-bringup-2026-12-16/native-stock-pass-before.png) ·
[after](evidence/linux-x86-bringup-2026-12-16/native-stock-pass-after.png) ·
[Climate capture](evidence/linux-x86-bringup-2026-12-16/combined-climate.png) ·
[Media capture](evidence/linux-x86-bringup-2026-12-16/combined-media.png) ·
[Settings capture](evidence/linux-x86-bringup-2026-12-16/combined-settings.png) ·
[Run notes](evidence/linux-x86-bringup-2026-12-16/README.md)

## How far along are we? (~65% overall)

Across the recorded runs, **five tiles have passed the counted stock HOME
return**: Media, Drive, Apps, Settings and Phone. Those passes predate the
Linux bring-up. Navigation, richer app data, a complete native stock boot
and the ≤45 s cold-boot target are still open.

| Area | Progress | Plain-English status |
|---|---:|---|
| **Boot & Home Screen (G1)** | **75%** | Real Linux kernel, rootfs, carousel and sidebars boot and respond to mouse-as-touch at a real-time 1.0x clock: **64.9 s** with `NAC_RT_FAST_BOOT=1` (was 204.1 s, 3.1x faster; now the `run-real.sh` default). Occasional startup stalls and the ≤45 s target are still open. |
| **Opening Apps & HOME (G2/D3)** | **85%** | **5 of 6 tiles pass counted stock HOME**: Media, Drive, Apps, Settings and Phone. The Linux Navigation run reached Qt and started NavigationApp, but no qualifying frame or counted HOME return followed. |
| **Clock & Temperature Bar (G3)** | **90%** | Real clock and temperature text render in the shipped UI ([accepted capture](evidence/statusline-2026-12-06/window-b-run1/VERDICT.md)). The misplaced right-sidebar gear fix is verified at runtime (`NAC_RT_STATUSBAR_RW_POS observed=1600`, `left_gear_zone=0`, `right_gear_zone=743`: the double gear is gone). |
| **Climate / AC (G4)** | **60%** | Real Climate screen renders, owns its D-Bus service, consumes mock sensor signals, and reads `ST_CLIM_TYPE_CFG=1`, `ST_CLIM_TYPING_CFG=1`, and `ST_CLIM_AC_MAX_CFG=1` live through the real PCL + diagnosis path. Interactive controls next. |
| **Media / Radio (G5)** | **55%** | Media app opens, stock writer creates a valid track DB, and shipped `/usr/bin/mms` owns `com.contiautomotive.Multimedia`; the real jukebox device answers `ListDevices` (`jukebox` / `plug:default` / `int32 513`) and `MediaApplication` opens on it. Browsing/playback next. |
| **Apps / Internet (G6)** | **30%** | App opens and D-Bus tracing works, but mock internet connectivity/content isn't driving rendered pages yet. |
| **Settings & ICE Mode (G7)** | **50%** | Settings opens, receives clicks, and passes the full counted stock-HOME journey; the Drive ICE OBC panel (`Drive3515PanelID`, `purpose=1`, 8,305 px different from the hybrid frame) is verified. Sub-screen navigation and profile names are still open. |
| **Zero Fake UI & Safety (G8)** | **100%** | Every pixel comes from the shipped binaries/QML (`snapshot=on`, never writes firmware). |
| **Apple CarPlay (P5)** | **45%** | Feasibility, Mac USB probe, full S1 ownership sweep, and S3: the shipped `ovip-sys-conn-carplayapplication.service` is **active** (`pid=1490`) with a counted boot witness, the DIPO availability gate is seeded live through the real PCL (`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000=01`), and the AEC `ManagementService` launch probe answers `onLaunchApplication(app_id=5)` with `rc=0` (`ce7d7b08`, `evidence/carplay-s3-w59-aec-2026-12-12-slot5/`). `CARPLAY_CFG mapped=1` is read back. Interface ownership (`owner=0`) and a phone session remain unproven. |

## At a glance (technical summary)

| Area | State | Notes |
|---|---|---|
| Real firmware boot | **Partial** | Real carousel and sidebars render on healthy boots; intermittent master startup failures remain. A stock-lane zero-failed-unit run is documented, not guaranteed every boot. |
| Boot budget | **≤45 s unmet** | On the owner Mac, the GPT 3 MHz clock and `NAC_RT_FAST_BOOT=1` cut carousel time from 204.1 s to **64.9 s** (3.1x; `evidence/boot-bench/gpt3mhz-astra-fast-1.json`). The Linux native report time is a separate measurement. |
| Native QEMU LCDIF | **Linux P0 witness pass** | `run-native-qemu.sh` uses patched QEMU 11.1.4 with Cocoa on macOS and a headless capture path on Linux. The four-vCPU Linux repeat completed the guest report with genuine UI and a sustained touch response. Native carousel acceptance remains open. |
| CarPlay S3 | **Service active, DIPO seeded** | S3 variants + DIPO are seeded (`CARPLAY_CFG main=2002 mapped=1`). Interface ownership is still unproven. |
| Upstream watch | **Read-only scan** | [`notes/UPSTREAM-WATCH-2026-12-12.md`](notes/UPSTREAM-WATCH-2026-12-12.md): `open-my-nac` (ESP32-S3 USB jailbreak, new geometries) and `psa_NAC-emulator` (also uses a GPT 3 MHz clock). Not evidence that anything works here. |
| Shipped apps and HOME | **5 of 6 tiles pass counted stock HOME** | Media, Drive, Apps, Settings and Phone each pass the counted stock-HOME proof (`open=true`, `home=true`, `show_delta=1`, `verdict=pass`, `ROOTFS_SHA_MATCH=YES`). Navigation is the only uncounted tile. |
| Clock and temperature | **Visible in shipped UI** | [An accepted shared-window capture](evidence/statusline-2026-12-06/window-b-run1/VERDICT.md) shows both. The mock outside-temperature sensor path remains unproven. |
| Navigation | **Launched; no app frame** | On Linux, NavigationApp called MapUpdate and created an EGL surface; the broker watch did not observe `sgnShowMainScreen("navapp.service")`. The first app frame and real map remain unverified. |
| Climate, Media, Settings, Phone, Internet | **Incomplete data journeys** | Opening an app or owning a provider does not prove realistic content, playback, climate or connectivity. See the [goal table](GOALS.md#0-g-list--the-11-bar-canonical). |
| Instant boot | **Experimental; usable resume unproven** | VM snapshots can be created, but the measured resume attempts stalled; no fresh post-restore interaction or five-second claim (§7.17). |
| Screen inventory and input bar | **Tools available** | The offline screen inventory and input-bar tooling do not themselves prove complete runtime journeys. |
| Full acceptance | **Not passing** | The latest report (`evidence/acceptance-report-2026-12-12-wave46/`) records 82/82 aggregate tests with all five counted stock-HOME G2 passes recognized; D9 stays red until Navigation's tile and the remaining criteria produce witness evidence. |

Numbered historical references point to the
[investigation archive](notes/STATUS-2026-11-29.md). The
[current board](notes/STATUS-2026-12-14.md) owns capability status and next steps.

## Performance model (why TCG, not a hypervisor VM)

The guest is the real 32-bit ARMv7 i.MX6 firmware. Apple Silicon does not
expose AArch32 at EL1, and Hypervisor.framework only provides AArch64 vCPUs,
so `qemu-system-arm -accel hvf` cannot run this kernel on this Mac. Linux KVM
*can* run 32-bit guests on AArch32-capable CPUs (for example Cortex-A72 /
Raspberry Pi 4), but the shipped NAC kernel is not a KVM guest: its config has
no PSCI, no ARM arch timer and no virtio-mmio, and QEMU's only KVM-capable ARM
machine is `virt`; `sabrelite` is a fixed Cortex-A9 model. Booting the real
image under KVM would require a new kernel, device tree and drivers — a port,
not a faster VM. No full-system ARMv7 translator with near-native performance
was found.

The practical execution path is **TCG**. The Linux x86_64 host translates
ARMv7 instructions to x86_64; KVM cannot accelerate this cross-architecture
guest. The i.MX6 machine and firmware stay the same. QEMU savevm/loadvm is being
investigated as an additional speed path, but a usable restored session is not
yet proven. Details: `notes/virtualization-2026-11-28.md`.

A survey of alternative emulators/JITs (`notes/alt-emulators-2026-11-28.md`)
found no usable faster full-system path: Dynarmic is a fast A32 JIT but
user-mode only (no EL1/MMU/board); Renode has a Cortex-A9 model but no i.MX6
board or display/IPU/GPU and defaults to ~100 MIPS; SkyEye has an IMX6Q CPU
model but Linux/Windows-only, no display/IPU/GPU; Simics/gem5/OVP/Imperas/Arm
Fast Models lack the i.MX6 board and native macOS; Corellium is ARM64/Android
app translation, not an ARMv7 kernel/i.MX6 model. A custom Dynarmic+QEMU port
is estimated at 12–24 person-months for 1.5–3× TCG, still without the Vivante
GPU/IPU, and still 2–4× slower than native.

## What you can do today

- Boot the real OS and interact with the carousel on a healthy run; both
  sidebar surfaces can render.
- Boot the unmodified stock `/sbin/init` with `run-native-qemu.sh --stock-os`.
  Use Cocoa on macOS or headless LCDIF captures on Linux.
- Open the shipped Media, Phone, Settings, Drive and Apps binaries and see
  their real first frames, and complete the full open-use-return journey: the
  stock HOME path counts a new carousel `requestShow` on all five (5/6 tiles;
  Navigation still pending).
- See readable clock and temperature text in the accepted shared-window run.
- Open the stock FOM popup over the carousel.
- Drive the emulated USB device model against the shipped kernel probe path.
- Inspect every boot/run step through the guest console, HMI log, app logs,
  D-Bus watch and evidence PNG/PPM files.

The apps currently look sparse because their data services are incomplete.
The combined lane captures the shipped processes' GL surfaces and composes
them on the host. The native stock lane captures the emulated LCDIF scanout.

## Full-system virtualization

The goal is the shipped OS using emulated hardware and ordinary service
interfaces. The app journeys exercise that system; opening a few apps does
not establish full virtualization.

- **Boot, display and input:** repeatable headless stock boot, real LCDIF
  scanout and touch, six-tile native HOME, measured cold-boot budget and
  usable snapshot resume. Linux has one native P0 compositing/touch pass.
- **Storage and vehicle I/O:** snapshot-safe emulated storage and `/dev/persist`,
  VUC/CAN, and the I2C/SPI and other side channels used by stock services.
- **Audio, connectivity and USB:** stock audio/radio, simulated Bluetooth and
  telephony, Ethernet, and USB OTG device roles. The Linux stock guest binds
  the USB tablet in host mode, but its i.MX6 controllers report no gadget
  support. Host passthrough would enumerate an iPhone in the opposite USB
  role; it doesn't supply the guest gadget needed for wired CarPlay.
  CarPlay service ownership and an authenticated phone session remain separate.
- **End-to-end acceptance:** six counted stock HOME returns, realistic app
  data through stock interfaces, a shipped navigation map frame, and a
  machine-checkable run that preserves evidence and verifies snapshot safety.

See the [hardware boundary roadmap](notes/re/native-stock-os-gaps-2026-12-12.md),
the [Definition of Done](GOALS.md#2-definition-of-done-from-end-to-end-goal-2026-11-24md),
and the [current board](notes/STATUS-2026-12-14.md) for acceptance evidence.

## Blockers that need data or a decision

- **Nav map.** The owner map archive was staged read-only on an earlier host;
  it is not staged on Linux. The `ROOT.NDS` layout is unverified. See
  [`ASSETS.md`](ASSETS.md); map bytes stay outside git.
- **Boot and resume.** The ≤45 s cold-boot target and usable instant resume
  remain unmet. Faster entry pacing has only branch-level experimental evidence.
- **Firmware/assets are not in git.** The kernel, rootfs, app data and Zig
  toolchain are supplied out of band; see `FIRMWARE.md` and `ASSETS.md`.

## Quick start

Requirements: macOS or Linux, Python 3, QEMU `qemu-system-arm`, Zig 0.14.1
at `tools/zig/zig`, and the firmware assets. The reference Linux native build
uses patched QEMU 11.1.4 and `dtc`; the combined lane also needs libslirp.
See [Linux setup and assets](ASSETS.md#linux-x86_64-build-and-boot).

On macOS, after staging the assets:

```sh
python3 tools/check_assets.py --staged

# 1. build the guest runtime (builds the ARM bridge/helpers, packs the initrd)
NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py

# 2. run the real OS with the carousel + on-demand apps
sh tools/qemu_gate.sh ./run-real.sh

# live log window (console/HMI/tiles/D-Bus) + verbose guest sources
sh tools/qemu_gate.sh ./run-real.sh --logs

# physical quick-switch bar window (HOME/AC/NAV/PHONE/MEDIA/SETTINGS/DRIVE/APPS)
sh tools/qemu_gate.sh ./run-real.sh --home-bar

# owner's car profile: ICE, skip EV/BEV/PHEV-only hooks and screens
NAC_RT_VEHICLE=ice sh tools/qemu_gate.sh ./run-real.sh

# simpler single-app lane
sh tools/qemu_gate.sh ./run-real.sh --app
```

If the assets are missing, use the owner's private boot bundle or the unpacked
asset layout in [`ASSETS.md`](ASSETS.md). QEMU runs only through
`tools/qemu_gate.sh`. The owner Mac supports ten numbered slots (two during
runtime builds), with a separate worktree and port range for each guest.
Use one guest for Linux timing comparisons; Linux capacity has not been
qualified for ten slots.

Host-only checks (no QEMU):

```sh
python3 -m unittest discover -s tests
python3 tools/full_os_witness.py --self-test
python3 tools/nac_multistream.py
python3 tools/nac_tile_router.py
```

Boot benchmark (one real boot, all seven markers and a settled frame; this
example uses SMP=2):

```sh
NAC_RT_STREAM_PARK=0 sh tools/qemu_gate.sh python3 tools/bench_boot.py \
  --label my-run --deadline 600 --frame --frame-settle 8 \
  --env NAC_RT_SMP=2 --env NAC_RT_NO_TABLET=1 --env NAC_RT_DBUS_TRACE=0
```

Six-tile / screen witness:

```sh
sh tools/qemu_gate.sh env SIX_TILES=media,nav,phone,settings,drive,apps \
  SIX_EVIDENCE=evidence/my-six-tile python3 -u tools/six_tile_witness.py
```

## Layout

| Path | What |
|---|---|
| `run-real.sh` | main real-OS lane (combined HMI + on-demand apps) |
| `run-*.sh` | focused witnesses (carousel, WHD, nav, guest script, shell) |
| `tools/` | QEMU driver, viewer, stream compositor, tile router, witnesses, boot bench, asset checks |
| `emulator-rt/` | guest runtime: `guest-src/` C/Zig ARM bridge and helpers, `guest/` scripts/assets, `debs/`, `build/`, images |
| `firmware/` | **not in git** — real kernel/rootfs/app data (see `FIRMWARE.md`) |
| `evidence/` | PNG/log/JSON evidence per run; PPMs excluded from git |
| `decomp/` | Ghidra/objdump output and RE parsers |
| `notes/` | engineering notes, status boards and RE specs (`notes/INDEX.md`) |

## Docs

1. [`GOALS.md`](GOALS.md) — canonical goals, the 1:1 G-list, Definition of Done, operating rules.
2. [`notes/STATUS-2026-12-14.md`](notes/STATUS-2026-12-14.md) — **current verified state** and open discriminators; earlier boards are historical.
2b. [`notes/FLEET-BRIEF-2026-11-29.md`](notes/FLEET-BRIEF-2026-11-29.md) — parallel-agent rules: gate slots, ports, capacity.
3. [`notes/INDEX.md`](notes/INDEX.md) — which note is current vs historical.
4. [`FIRMWARE.md`](FIRMWARE.md) / [`ASSETS.md`](ASSETS.md) — firmware source, layout, out-of-band assets.
5. [`notes/EMULATION.md`](notes/EMULATION.md) — how the emulator is put together.
6. [`notes/fidelity-2026-11-28.md`](notes/fidelity-2026-11-28.md) — pixel provenance audit and screen matrix.
7. [`notes/re-2026-11-28.md`](notes/re-2026-11-28.md) — HmiAfwk/navcore/service maps.
8. [`notes/boot-2026-11-28.md`](notes/boot-2026-11-28.md) — boot phase split and measured matrix.
9. [`notes/virtualization-2026-11-28.md`](notes/virtualization-2026-11-28.md) — why AArch32 EL1/KVM is not available on this Mac, and what alternatives exist.
10. [`notes/alt-emulators-2026-11-28.md`](notes/alt-emulators-2026-11-28.md) — Dynarmic/Renode/SkyEye/Simics/gem5/Corellium survey and decision matrix.
11. [`notes/UX-LOGS-VEHICLE-2026-11-28.md`](notes/UX-LOGS-VEHICLE-2026-11-28.md) — ICE profile, EV-skip inventory, live log window.
12. [`notes/home-bar-2026-11-28.md`](notes/home-bar-2026-11-28.md) — physical quick-switch bar: button mapping, input paths, AC dependency.
12. [`notes/carplay-research-2026-11-28.md`](notes/carplay-research-2026-11-28.md) — wired/wireless/newer CarPlay options, dongles and MFi constraints.
13. [`notes/carplay-wireless-2026-11-28.md`](notes/carplay-wireless-2026-11-28.md) — shipped NME AirPlay/Bonjour/Wi-Fi stack, CSR SDIO radio, config keys and the real-unit test.
14. [`notes/carplay-toyota-fullscreen-2026-11-28.md`](notes/carplay-toyota-fullscreen-2026-11-28.md) — Toyota-style window/fullscreen: native CarPlay R15+ view areas vs the NAC AL, and the resolution/scale profile matrix.
15. [`notes/carplay-wireless-enablement-2026-11-28.md`](notes/carplay-wireless-enablement-2026-11-28.md) — DIPO/Wi-Fi startup chain, telecoding key matrix, missing-ATP finding.
16. [`notes/carplay-wireless-runbook.md`](notes/carplay-wireless-runbook.md) — read-only real-unit recon, Bonjour test, gated reversible enablement.

## Safety

Normal QEMU lanes use `snapshot=on`; the documented instant-boot overlay
exception keeps the backing firmware image read-only. Guest writes
stay in the initramfs overlay/tmpfs and bind mounts. No NAND/eMMC writes, no
SWL/USB flashing, no bootloader/OCOTP/HAB changes, no firmware edits. Research
material that must not ship with the emulator lives in the private
`nac-exploit-lab` repo. On-car work, if any, is bench-first and stationary, with
a backup/restore path, never while driving.

`vehicle_tested=false`, `installable=false`.
