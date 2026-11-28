# Peugeot NAC Wave 4 — real-firmware emulator

Private project. This repo runs the genuine Peugeot/Citroën NAC Wave 4
infotainment firmware (`44.07.33.32_NAC-r0`, ARM i.MX6, Qt 5.5, eglibc 2.18)
in QEMU on macOS/Linux: real kernel, real rootfs, real HMI, real app binaries,
mouse-as-touch. No pre-rendered screens and no host-drawn UI.

> `vehicle_tested=false` · `installable=false` · `installability_verified=false`
> Nothing here has been run on a car or is flashable. QEMU always uses
> `snapshot=on`; the firmware and SD image are read-only inputs.

**Current board:** [`notes/STATUS-2026-11-28.md`](notes/STATUS-2026-11-28.md)
**Goals and rules:** [`GOALS.md`](GOALS.md) · **Doc index:** [`notes/INDEX.md`](notes/INDEX.md)

## At a glance

| Area | State | Notes |
|---|---|---|
| Real firmware boots to the WHD carousel | **Works** | 63–80 s cold under TCG; all 7 boot markers, no manual guest commands |
| Carousel, both sidebars, mouse-as-touch | **Works** | Real shipped HMI; sidebar HOME works |
| Media / Phone / Settings / Drive tiles | **Works, HOME re-proof pending** | Real shipped app frames; strict guest-home proof still being re-captured |
| Applications/Internet tile | **Full PASS, flaky** | `open=true`, `home=true`, `guest-hmi-carousel-show`; a second run timed out — LUC timing fix in progress |
| Navigation | **Blocked on map data** | D-Bus/navcore/show path proven; `libNavKit.NDS.so` crashes without the car's map dataset |
| Status line clock/temperature | **Partial** | Clock provider live; group loaders still `item=(nil)`; shared-layout patch staged |
| App content (media library, settings, climate, connectivity) | **In progress** | The apps are real but data-starved; providers are being wired through the real PCL/D-Bus interfaces |
| Instant usable boot (<30 s) | **In progress** | QEMU savevm/loadvm of the real carousel + stream reconnect |
| EV/BEV/PHEV-specific UI | **In progress** | ICE-car gate (`NAC_RT_VEHICLE=ice`) so EV-only screens/services are skipped |
| Live log window / verbose boot | **In progress** | `run-real.sh --logs`, live console/HMI/app/D-Bus tails |
| Stock popup injection | **Works** | Real `sltRequestShowFOMPopup` over the carousel (`evidence/r28`) |
| USB device-model fault injection | **Works** | Shipped kernel reached the designated probe path (`evidence/usb-overflow-emu/`) |
| Update-package verifier | **Not implemented** | Offline recon only (`notes/re/swl-verifier-recon.md`) |
| CarPlay (wired/wireless/newer) | **Feasibility only** | Fixed 7SD/7HD screen types, MFi iAP2; stack update not achievable (`notes/CARPLAY-FEASIBILITY-2026-11-27.md`) |

Static screen denominator: **485 shipped `*SkinLogic*.qml` screens** across
1156 QML files. The screen-tour harness exists; runtime coverage is still
early, so “all screens” is a tracked goal, not a claim.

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

## Blockers that need data or a decision

- **Nav map.** `libNavKit.NDS.so` needs the real NAC cartography. The official
  update tar contains none; `/media/nav/map/PSA.NKS` is a 16 KB placeholder.
  Export the installed `/media/nav/map` tree from a matching W4 backup to
  `~/nac-owner-nav/map` and provide the absolute parent path. The helper and
  read-only bind spec are in `notes/re/nds-map-2026-11-28.md`.
- **Cold boot under TCG.** The unit's native 8.5–10 s boot becomes 60–80 s in
  software emulation. Hardware acceleration does not cover this ARMv7 guest on
  Apple Silicon, so the usable-boot target is met by suspend/resume, with cold
  boot optimized separately.
- **Firmware/assets are not in git.** The kernel, rootfs, app data and Zig
  toolchain are supplied out of band; see `FIRMWARE.md` and `ASSETS.md`.

## Quick start

Requirements: macOS or Linux, Python 3, QEMU `qemu-system-arm` (7.2+; 11.x
tested), Zig 0.14.1 at `tools/zig/zig`, and the firmware assets.

```sh
# 0. host setup and assets (firmware is not in git)
python3 tools/setup_remote.sh
python3 tools/check_assets.py --staged

# 1. build the guest runtime (builds the ARM bridge/helpers, packs the initrd)
NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py

# 2. run the real OS with the carousel + on-demand apps
./run-real.sh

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

Boot benchmark (one real boot, all seven markers; SMP=2 is the measured
fastest config on the owner Mac, and `run-real.sh` now defaults to it):

```sh
python3 tools/bench_boot.py --label my-run --deadline 600 \
  --env NAC_RT_SMP=2 --env NAC_RT_NO_TABLET=1 --env NAC_RT_DBUS_TRACE=0
```

Six-tile / screen witness:

```sh
sh tools/qemu_gate.sh env SIX_TILES=media,phone,settings,drive,apps \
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
2. [`notes/STATUS-2026-11-28.md`](notes/STATUS-2026-11-28.md) — current verified state, lanes and blockers.
3. [`notes/INDEX.md`](notes/INDEX.md) — which note is current vs historical.
4. [`FIRMWARE.md`](FIRMWARE.md) / [`ASSETS.md`](ASSETS.md) — firmware source, layout, out-of-band assets.
5. [`notes/EMULATION.md`](notes/EMULATION.md) — how the emulator is put together.
6. [`notes/fidelity-2026-11-28.md`](notes/fidelity-2026-11-28.md) — pixel provenance audit and screen matrix.
7. [`notes/re-2026-11-28.md`](notes/re-2026-11-28.md) — HmiAfwk/navcore/service maps.
8. [`notes/boot-2026-11-28.md`](notes/boot-2026-11-28.md) — boot phase split and measured matrix.

## Safety

QEMU always uses `snapshot=on`; the SD image is a read-only input. Guest writes
stay in the initramfs overlay/tmpfs and bind mounts. No NAND/eMMC writes, no
SWL/USB flashing, no bootloader/OCOTP/HAB changes, no firmware edits. Research
material that must not ship with the emulator lives in the private
`nac-exploit-lab` repo. On-car work, if any, is bench-first and stationary, with
a backup/restore path, never while driving.

`vehicle_tested=false`, `installable=false`.
