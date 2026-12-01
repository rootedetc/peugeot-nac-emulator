# Peugeot NAC Wave 4 — real-firmware emulator

Private project. This repo runs the genuine Peugeot/Citroën NAC Wave 4
infotainment firmware (`44.07.33.32_NAC-r0`, ARM i.MX6, Qt 5.5, eglibc 2.18)
in QEMU on macOS/Linux: real kernel, real rootfs, real HMI, real app binaries,
mouse-as-touch. No pre-rendered screens and no host-drawn UI.

> `vehicle_tested=false` · `installable=false` · `installability_verified=false`
> Nothing here has been run on a car or is flashable. QEMU always uses
> `snapshot=on`; the firmware and SD image are read-only inputs.

**Current board:** [`notes/STATUS-2026-11-29.md`](notes/STATUS-2026-11-29.md)
**Goals and rules:** [`GOALS.md`](GOALS.md) · **Doc index:** [`notes/INDEX.md`](notes/INDEX.md)

## At a glance

| Area | State | Notes |
|---|---|---|
| Real firmware boots to the WHD carousel | **Works** | **60.5 s** to carousel at SMP=2 (2026-12-01 bench: net 22.7 s, master 46.4 s, HMI 59.0 s), 0 failed units, no host-drawn UI |
| HMI lane variant (drop-in, bridge) | **Works (fixed)** | B7: cpio now emits parent dirs so `zz-nac-qemu.conf` loads |
| Carousel, both sidebars, mouse-as-touch | **Works** | real shipped HMI, shared-layout sidebars attach/reparent |
| Apps tile open | **Works on a healthy boot** | `open=true`, 4316 px, real swap/stream; ~50 % of boots still fail at master init (B8) |
| HOME (0x20) | **Filter stage solved, emit pending** | HK enable proven; `NAC_HOME_SSW_AUTO=1` makes `triggerFilters` return **1**; the stock emit (`emit_input_cmd`) still does not fire (B1) |
| Status line clock/temperature | **One value away** | SetTime fixed; the sensor **push channel is proven** (id 736 echo -> `DisplayTypeUpdate format 9` -> TimeGroup); gap is `DateTimeStatus value=3` not `1` (B3) |
| Media tile | **Opens; provider owned but unused** | `com.contiautomotive.Multimedia` owned+READY; the shipped app makes **zero** calls to it; track rows are in-process CAS |
| Settings | **Opens, placeholder profile** | profile names are three PCL keys; fixture ready, needs `pers_admin_svc` |
| Climate (AC) | **App runs, never owns service** | telecoding cannot switch controls on; signal plane is the only path (B4) |
| Navigation | **Fixture gate cleared** | `emulator-fdt.txt` parses (`COvipDeviceInformation` constructed); NavKit now dies later on a missing `navigationcore.MapMatchedPosition` service (B5) |
| CarPlay fullscreen | **Stop point named** | `isCarPlayAvailable()` false -> `emitStopApplication()` before any UI; gate is `DIAG_DIPO_ON_OFF` (ships `00`) (B6) |
| Instant usable boot (<30 s) | **Mechanics proven, release in-band** | savevm 0.37–0.46 s, loadvm 0.18 s; park/release now observable on the stream socket (`NACP`/`NACR`) instead of the dead UART (B7) |
| Screen inventory | **Complete (offline)** | 505 rows / 485 SkinLogic mapped; runtime coverage 0/485 by design |
| Physical quick-switch bar | **Implemented** | eight buttons, fact-derived states, `--buttons` witness mode |
| Three-QEMU parallel gate | **Works** | `NAC_QEMU_SLOTS=3` + `NAC_QEMU_SLOT_PREF`, one port map in `tools/qemu_slots.py` |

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

The practical speed path is therefore **TCG plus QEMU savevm/loadvm**: keep the
real OS and real device models, and restore a fully booted carousel instead of
cold-booting it. Details and sources: `notes/virtualization-2026-11-28.md`.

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

- Boot the real OS and click the carousel; both sidebars render and HOME works.
- Open the shipped Media, Phone, Settings, Drive and Apps binaries and see
  their real first frames. Apps is the first tile with a full open + guest HOME
  proof; the other tiles are being re-proven under the stricter HOME rule.
- Open the stock FOM popup over the carousel.
- Drive the emulated USB device model against the shipped kernel probe path.
- Inspect every boot/run step through the guest console, HMI log, app logs,
  D-Bus watch and evidence PNG/PPM files.

The apps currently look sparse because their data services are missing, not
because the screen is pre-rendered. Every captured pixel is a `glReadPixels`
of the shipped process's own GL surface; the host only places, crops and scales
the stream.

## What is being worked on

1. **Instant boot.** Save the real post-carousel VM state and restore it with
   QEMU `savevm`/`loadvm`; reconnect the guest stream and prove a tile click
   plus HOME after resume. Target: usable carousel in under 30 s, ideally <5 s.
2. **Apps determinism.** The LUC show is one-shot; a second confirmation run
   raced it. The fix re-arms `sltLUCEnable` + `sltMainScreenActive` after the
   app's own registration/alive, then requires two consecutive PASS runs.
3. **Real content.** Media library/playback through PCL/RCT, Settings profile
   and vehicle data, Climate thermal/airq providers, Internet connectivity —
   all data-only through the interfaces the shipped QML already reads.
4. **ICE-car mode.** `NAC_RT_VEHICLE=ice` skips EV/BEV/PHEV/HEV-only services
   and screens, driven by the real vehicle-config value rather than QML edits.
5. **Live logs.** A dedicated Tk window tails console, HMI, app and D-Bus logs;
   `NAC_RT_VERBOSE=1` turns on the verbose sources for a run.
6. **RE when needed.** GLM 5.3 on `opencode`/`mistral-vibe-2` with the REA skill
   and Ghidra, targeting the NDS map contract, status-line GroupLoader and
   screen data bindings.
7. **AC/climate content.** Real thermal/airq providers so the shipped climate
   screen opens with setpoints, fan, mode and temperatures — no host-drawn UI.
8. **Physical quick-switch bar.** A separate window with HOME/AC/NAV/PHONE/
   MEDIA/SETTINGS/DRIVE/APPS buttons that drive the stock input/show paths.
9. **CarPlay.** Online research and GLM/REA static RE of the shipped CarPlay
   receiver: transport, MFi/iAP2, Bluetooth/wireless, dongle and newer-CarPlay
   patch feasibility.
10. **CarPlay display profiles.** Fullscreen/windowed and logical-scale
    experiments through the shipped display-config APIs (`setIsHDScreen`,
    `setMirroring*`, `CE_CONF_Display*`), aiming at a larger CarPlay surface and
    a denser UI instead of the small side-barred box.

## Blockers that need data or a decision

- **Nav map.** `libNavKit.NDS.so` needs the real NAC cartography. The current crash involves a null profile-manager dependency; map data is
  still needed for content. The official update tar contains none; `/media/nav/map/PSA.NKS` is a 16 KB placeholder.
  Export the installed `/media/nav/map` tree from a matching W4 backup to
  `~/nac-owner-nav/map` and provide the absolute parent path. The helper and
  read-only bind spec are in `notes/re/nds-map-2026-11-28.md`.
- **Cold boot under TCG.** The unit's native 8.5–10 s boot becomes 60–80 s in
  software emulation. Hardware acceleration does not cover this ARMv7 guest on
  Apple Silicon, so the usable-boot target is being pursued through suspend/resume, with cold
  boot optimized separately.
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
./run-real.sh

# live log window (console/HMI/tiles/D-Bus) + verbose guest sources
./run-real.sh --logs

# physical quick-switch bar window (HOME/AC/NAV/PHONE/MEDIA/SETTINGS/DRIVE/APPS)
./run-real.sh --home-bar

# owner's car profile: ICE, skip EV/BEV/PHEV-only hooks and screens
NAC_RT_VEHICLE=ice ./run-real.sh

# simpler single-app lane
./run-real.sh --app
```

If the assets are missing, use the owner's private boot bundle
(`tools/fetch_boot_bundle.sh`) or the public firmware source and layout in
`FIRMWARE.md`. QEMU runs through `tools/qemu_gate.sh`; only one QEMU at a time.

Host-only checks (no QEMU):

```sh
python3 -m unittest discover -s tests
python3 tools/full_os_witness.py --self-test
python3 tools/nac_multistream.py
python3 tools/nac_tile_router.py
```

Boot benchmark (one real boot, all seven markers; SMP=2 is the fastest
measured carousel config, while `run-real.sh` stays at SMP=1 until tile
launch is proven at SMP=2):

```sh
python3 tools/bench_boot.py --label my-run --deadline 600 \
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
2. [`notes/STATUS-2026-11-29.md`](notes/STATUS-2026-11-29.md) — **current verified state**: proven capabilities, blockers B1–B9 with the next observation each.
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

QEMU always uses `snapshot=on`; the SD image is a read-only input. Guest writes
stay in the initramfs overlay/tmpfs and bind mounts. No NAND/eMMC writes, no
SWL/USB flashing, no bootloader/OCOTP/HAB changes, no firmware edits. Research
material that must not ship with the emulator lives in the private
`nac-exploit-lab` repo. On-car work, if any, is bench-first and stationary, with
a backup/restore path, never while driving.

`vehicle_tested=false`, `installable=false`.
