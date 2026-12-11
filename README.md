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

**Current board (2026-12-11):** [`notes/STATUS-2026-12-11.md`](notes/STATUS-2026-12-11.md)
**Goals and rules:** [`GOALS.md`](GOALS.md) · **Doc index:** [`notes/INDEX.md`](notes/INDEX.md)

## How far along are we? (~58% overall)

In plain English: **the real car OS boots on a Mac, shows the real home screen, and opens 5 of the 6 main car apps**, with zero fake/redrawn screens. What is still missing is wiring up the car's background data services (so apps show rich content instead of empty states), fixing Navigation's crash, making the physical HOME button reliably return to the home screen, and getting cold boot under 45 seconds.

| Area | Progress | Plain-English status |
|---|---:|---|
| **Boot & Home Screen (G1)** | **75%** | Real Linux kernel, rootfs, carousel and sidebars boot and respond to mouse-as-touch (~63 s default, ~46 s experimental). Occasional startup stalls and the ≤45 s target are still open. |
| **Opening Apps & HOME (G2)** | **55%** | 5 of 6 shipped apps (Media, Phone, Settings, Drive, Apps) open and render real frames. Navigation still crashes (`rc=139`) and counted stock HOME return is not yet passing. |
| **Clock & Temperature Bar (G3)** | **90%** | Real clock and temperature text render in the shipped UI ([accepted capture](evidence/statusline-2026-12-06/window-b-run1/VERDICT.md)). A compositor fix for the misplaced right-sidebar gear icon is merged (pending 1 gated visual check). |
| **Climate / AC (G4)** | **60%** | Real Climate screen renders, owns its D-Bus service, consumes mock sensor signals, and now reads `ST_CLIM_TYPE_CFG=1`, `ST_CLIM_TYPING_CFG=1`, and `ST_CLIM_AC_MAX_CFG=1` through the real PCL + diagnosis path. |
| **Media / Radio (G5)** | **50%** | Media app opens, stock writer creates a valid track DB, and shipped `/usr/bin/mms` now starts and owns `com.contiautomotive.Multimedia` in 4 s (`NAC_RT_MMS_SERVICE=1`); browsing/playback next. |
| **Apps / Internet (G6)** | **30%** | App opens and D-Bus tracing works, but mock internet connectivity/content isn't driving rendered pages yet. |
| **Settings & ICE Mode (G7)** | **50%** | Settings opens and receives clicks; an opt-in hit probe and an ICE-mode (non-EV) PCL fixture are merged, but sub-screen navigation and profile names are still open. |
| **Zero Fake UI & Safety (G8)** | **100%** | Every pixel comes from the shipped binaries/QML (`snapshot=on`, never writes firmware). |
| **Apple CarPlay (P5)** | **25%** | Feasibility, Mac USB probe, and complete live W-CARPLAY-S1 ownership sweep (`CPS1_DONE`) done; real iPhone USB passthrough is ruled out, staged virtualized harness S1–S3 is next. |

## At a glance (technical summary)

| Area | State | Notes |
|---|---|---|
| Real firmware boot | **Partial** | Real carousel and sidebars render on healthy boots; intermittent master startup failures remain. A stock-lane zero-failed-unit run is documented, not guaranteed every boot. |
| Boot budget | **≤45 s unmet** | A branch-only settled A/B measured 63.5/63.0 s baseline and 45.8/47.4 s with faster entry pacing; this is experimental, not a released default or accepted target (§7.18). |
| Shipped apps and HOME | **Five apps rendered; HOME unproven** | The latest six-tile wave reported open frames for Media, Phone, Settings, Drive and Apps. No tile passed the counted stock HOME proof. Navigation did not open. |
| Clock and temperature | **Visible in shipped UI** | [An accepted shared-window capture](evidence/statusline-2026-12-06/window-b-run1/VERDICT.md) shows both. The mock outside-temperature sensor path remains unproven. |
| Navigation | **No map screen** | Factory-data and navcore-provider legs are proven. Owner map data was staged read-only, but NavKit still exits 139; the exact missing dependency is unresolved (§7.11b). |
| Climate, Media, Settings, Phone, Internet | **Incomplete data journeys** | Opening an app or owning a provider does not prove realistic content, playback, climate or connectivity. See the [goal table](GOALS.md#0-g-list--the-11-bar-canonical). |
| Instant boot | **Experimental; usable resume unproven** | VM snapshots can be created, but the measured resume attempts stalled; no fresh post-restore interaction or five-second claim (§7.17). |
| Screen inventory and input bar | **Tools available** | The offline screen inventory and input-bar tooling do not themselves prove complete runtime journeys. |
| Full acceptance | **Not passing** | The [latest report](evidence/acceptance-report-2026-12-08-wave3/acceptance-report.txt) records G3 PASS, G1/G2 FAIL, and G4–G7 NOT-RUN. |

Numbered historical references point to the
[investigation archive](notes/STATUS-2026-11-29.md). The
[current board](notes/STATUS-2026-12-08.md) owns capability status and next steps.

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

The practical execution path is **TCG**. QEMU savevm/loadvm is being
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
- Open the shipped Media, Phone, Settings, Drive and Apps binaries and see
  their real first frames. A first frame is not proof of a complete open,
  stock-HOME return and relaunch journey.
- See readable clock and temperature text in the accepted shared-window run.
- Open the stock FOM popup over the carousel.
- Drive the emulated USB device model against the shipped kernel probe path.
- Inspect every boot/run step through the guest console, HMI log, app logs,
  D-Bus watch and evidence PNG/PPM files.

The apps currently look sparse because their data services are missing, not
because the screen is pre-rendered. Every captured pixel is a `glReadPixels`
of the shipped process's own GL surface; the host only places, crops and scales
the stream.

## What is being worked on

The primary goal is a functional one-to-one VM: reliable startup, stock HOME
and app switching, a real navigation map and realistic app data through stock
interfaces. Boot speed is a parallel goal. The
[current board](notes/STATUS-2026-12-08.md) owns the live queue and evidence.

## Blockers that need data or a decision

- **Nav map.** The owner-supplied map archive is available and was staged
  read-only for a diagnostic run, but NavKit still crashed. The extracted
  `ROOT.NDS` layout is a hypothesis, not proof of a working map; see the board
  and [`ASSETS.md`](ASSETS.md). Map bytes stay outside git.
- **Boot and resume.** The ≤45 s cold-boot target and usable instant resume
  remain unmet. Faster entry pacing has only branch-level experimental evidence.
- **Firmware/assets are not in git.** The kernel, rootfs, app data and Zig
  toolchain are supplied out of band; see `FIRMWARE.md` and `ASSETS.md`.

## Quick start

Requirements: macOS or Linux, Python 3, QEMU `qemu-system-arm` (7.2+; 11.x
tested), Zig 0.14.1 at `tools/zig/zig`, and the firmware assets.

```sh
# 0. host setup and assets (firmware is not in git)
sh tools/setup_remote.sh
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

If the assets are missing, use the owner's private boot bundle
(`tools/fetch_boot_bundle.sh`) or the public firmware source and layout in
`FIRMWARE.md`. QEMU runs only through `tools/qemu_gate.sh`. Use one guest for
isolated validation. The owner Mac supports ten numbered slots, but current
validation waves should use at most three guests to avoid contention (two
during builds), with a separate worktree and port range for each guest.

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
2. [`notes/STATUS-2026-12-07.md`](notes/STATUS-2026-12-07.md) — **current verified state** and open discriminators; earlier boards are historical.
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
