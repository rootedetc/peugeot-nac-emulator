# Peugeot NAC Wave 4 — real-OS emulator + payload research

**Private project.** Repo: <https://github.com/rootedetc/peugeot-nac-emulator>.
Emulates the genuine Peugeot/Citroën NAC Wave 4
infotainment firmware (`44.07.33.32_NAC-r0`, ARM i.MX6, Qt 5.5.0, eglibc 2.18)
in QEMU on macOS/Linux, with the real WHD 1920×720 HMI, real sidebars, real app
binaries, and mouse-as-touch. It also contains payload/exploit research for the
owner's own vehicle.

> `vehicle_tested=false` · `installable=false` — nothing here has been run on a
> car or is flashable. See `notes/PROJECT-GOALS-2026-11-24.md` for the honest
> status of each goal.

## What works now

* Real firmware boots; real **WHD carousel + stock sidebars** render.
* Mouse click = touch through the stock Qt path (`BaseScreen`/`BaseButton` →
  QML `onClicked` → `CCarouselHandler::applicationChanged`).
* A carousel tile click starts the **shipped** app binary on demand and its real
  QML takes the WHD centre; a sidebar click returns HOME.
* One command: `./run-real.sh` (after the firmware assets are provided — they
  are **not** in git; see `ASSETS.md`).
* Payload lane: 9-row emulator payload menu, real AA-fullscreen candidate with
  apply/revert, native FOM-popup path (static, testable in the guest).

**Proof frame:** `evidence/r24/02-media-open.png` — real sidebars + real Media
QML after a real tile click (`T21 DONE pass=True`). Earlier: `evidence/r22/03-app-open.png`,
`evidence/r18/app-live.png` (first real app frame).

## Quick start

```sh
# 0. provide the firmware/assets out-of-band (see ASSETS.md) and Zig 0.14.1
python3 tools/check_assets.py

# 1. build the diagnostic initrd (Zig cross-compiles the ARM .so's, packs it)
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py

# 2. real WHD OS + real apps, clickable
./run-real.sh
./run-real.sh --app        # simpler single-MediaApp lane
```

Host-only tests (no QEMU):

```sh
python3 tools/nac_multistream.py      # 50 assertions
python3 tools/nac_tile_router.py      # 42 assertions
python3 -m py_compile tools/*.py
sh -n emulator-rt/guest/rt-start.sh emulator-rt/guest/hmi-start.sh
```

## Layout

| Path | What |
|---|---|
| `run-real.sh` | one-command real-OS lane (combined HMI + on-demand apps) |
| `run-*.sh` | earlier witnesses (carousel, WHD, nav, payload, shell) |
| `tools/` | host Python/Swift tools: QEMU driver, viewer, multistream, tile router, witnesses, asset checker, boot-bundle scripts |
| `ASSETS.md` | what is out-of-band, sizes, and the remote bundle/no-mount options |
| `emulator-rt/` | guest lane: `guest-src/` (C/Zig ARM bridge + helpers), `guest/` (scripts/assets), `debs/` (pinned Mesa/Xvfb debs), `build/` |
| `firmware/` | **not in git** — the real firmware/images (see `ASSETS.md`) |
| `repos/` | **not in git** — third-party clones (see `REPOS.md`) |
| `notes/` | the authoritative engineering notes/index (`notes/README.md`) |
| `evidence/` | PNG/log evidence per boot (`r12`…`r24`); PPMs excluded |
| `decomp/` | Ghidra/objdump output and RE parsers |
| `patched/`, `payload-menu/` | payload research assets |

## Start here

1. `notes/PROJECT-GOALS-2026-11-24.md` — goals, status per goal, what is left.
2. `notes/EMULATION-GUIDE.md` — how to run/click, real-vs-debug ledger.
3. `notes/COMBINED-LANE-FIX.md` — the r20–r24 fixes and exact markers.
4. `notes/EXPLOIT-AND-PAYLOADS.md` — hardware entry point/native payload plan.
5. `notes/PHASE2.md` — reversible on-car mods, CarPlay BT evidence.
6. `notes/README.md` — full index.

## Safety

QEMU always `snapshot=on`; the SD image is a read-only input. Guest writes stay
in the initramfs overlay/tmpfs and bind mounts. No NAND/eMMC writes, no SWL/USB
flashing, no bootloader/OCOTP/HAB changes, no firmware edits. On-car work is
bench-first, stationary, 12 V, backup/restore telecoding, never while driving.
`vehicle_tested=false`, `installable=false`.
