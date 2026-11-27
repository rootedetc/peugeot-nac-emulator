# Peugeot NAC Wave 4 — real-OS emulator

**Private project.** Repo: <https://github.com/rootedetc/peugeot-nac-emulator>.
Emulates the genuine Peugeot/Citroën NAC Wave 4
infotainment firmware (`44.07.33.32_NAC-r0`, ARM i.MX6, Qt 5.5.0, eglibc 2.18)
in QEMU on macOS/Linux, with the real WHD 1920×720 HMI, real sidebars, real app
binaries, and mouse-as-touch. Research material for the owner's own vehicle was
split into the private companion repo `nac-exploit-lab`; it is not needed for
emulator work.

> `vehicle_tested=false` · `installable=false` — nothing here has been run on a
> car or is flashable. See `notes/PROJECT-GOALS-2026-11-24.md` for the honest
> status of each goal.

## What works now

**Current status snapshot: [`notes/STATUS-2026-11-27.md`](notes/STATUS-2026-11-27.md); goals and rules: [`GOALS.md`](GOALS.md).**

* Real firmware boots in QEMU (`snapshot=on`); real **WHD carousel + stock
  sidebars** render, mouse click = touch through the stock Qt path.
* A carousel tile click starts the **shipped** app binary on demand and its real
  QML takes the WHD centre; a sidebar click returns HOME. Media/Phone/Settings/
  Drive are proven end-to-end on fresh boots (`evidence/r25`, `r32`, six-tile
  runs); the stock lane passes with 0 failed units
  (`evidence/w6-stock-stable3`).
* **Applications/Internet now opens the real app frame** (`SIX apps open
  pixels=4316`, `evidence/w6-app-lucshow-6/01-apps-open.png`) through the real
  master/LUC path after recovering the persistence RCT data format
  (`tools/make_rct_fixture.py`). Scripted PASS still needs the HOME return.
* Navigation still aborts (missing `org.genivi.navigationcore.*` providers;
  GenKit persistence uninitialised; NavKitApp NDS crash) — see
  `evidence/w6-nav-diag-1`.
* Status line: data path is live (temperature group loaded) but clock/temp
  pixels are not yet visible (known QQuickWindow attach issue).
* Device-model fault injection and update-verifier observation are **not
  implemented yet** — that is the next phase (P1/P2 in `GOALS.md`).
* One command: `./run-real.sh` (after the firmware assets are provided — they
  are **not** in git; see `ASSETS.md`).
* Guest-script lane: 9-row emulator script page, real AA-fullscreen candidate
  with apply/revert, and the stock popup executed in the guest (`evidence/r28`).

**Proof frames:** `evidence/r24/02-media-open.png` (real sidebars + real Media
QML after a tile click), `evidence/r32/01-phone-open.png` (real Phone screen),
`evidence/r28/02-popup.png` (stock popup shown over the carousel).

## Quick start

```sh
# 0. host setup + firmware/assets (see FIRMWARE.md / ASSETS.md)
python3 tools/setup_remote.sh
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
| `run-*.sh` | earlier witnesses (carousel, WHD, nav, guest script, shell) |
| `tools/` | host Python/Swift tools: QEMU driver, viewer, multistream, tile router, witnesses, asset checker, boot-bundle scripts |
| `ASSETS.md` | what is out-of-band, sizes, and the remote bundle/no-mount options |
| `RELEASE-ASSETS.md` | the private `boot-assets` release: bundle + Zig assets, hashes, commands |
| `FIRMWARE.md` | public NAC Wave 4 firmware source + exact layout the emulator reads |
| `emulator-rt/` | guest lane: `guest-src/` (C/Zig ARM bridge + helpers), `guest/` (scripts/assets), `debs/` (pinned Mesa/Xvfb debs), `build/` |
| `firmware/` | **not in git** — the real firmware/images (see `FIRMWARE.md`) |
| `repos/` | **vendored** third-party tools/repos (`repos/VENDORED.md`; upstream licenses kept) |
| `notes/` | the authoritative engineering notes/index (`notes/README.md`) |
| `evidence/` | PNG/log evidence per boot (`r12`…`r24`); PPMs excluded |
| `decomp/` | Ghidra/objdump output and RE parsers |
| `patched/` | patch research assets |

## Start here

1. `notes/END-TO-END-GOAL-2026-11-24.md` — plan of record for the entire OS,
   mock vehicle/radio/nav data, milestones and workstream ownership.
2. `notes/END-TO-END-STATUS.md` — honest post-orchestration matrix: what now
   works, what is still blocked, and the exact next steps.
3. `notes/PROJECT-GOALS-2026-11-24.md` — goals, status per goal, what is left.
4. `notes/RUNTIME-2026-11-24.md` — fresh hosted boot evidence: Media PASS,
   FOM popup visual PASS, six-tile path corrections and honest blockers.
4. `notes/EMULATION-GUIDE.md` — how to run/click, real-vs-debug ledger.
5. `notes/COMBINED-LANE-FIX.md` — the r20–r24 fixes and exact markers.
6. `FIRMWARE.md` / `ASSETS.md` / `RELEASE-ASSETS.md` — public firmware source, out-of-band layout, private boot bundle.
7. Research material (moved): nac-exploit-lab repo (private).
8. `notes/PHASE2.md` — reversible on-car mods, CarPlay BT evidence.
9. `notes/README.md` — full index.

## Safety

QEMU always `snapshot=on`; the SD image is a read-only input. Guest writes stay
in the initramfs overlay/tmpfs and bind mounts. No NAND/eMMC writes, no SWL/USB
flashing, no bootloader/OCOTP/HAB changes, no firmware edits. On-car work is
bench-first, stationary, 12 V, backup/restore telecoding, never while driving.
`vehicle_tested=false`, `installable=false`.
