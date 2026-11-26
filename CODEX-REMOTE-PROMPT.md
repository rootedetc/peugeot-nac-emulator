> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# CODEX REMOTE HANDOVER — Peugeot NAC Wave 4 automotive infotainment emulator

> **Paste the block in §0 into Codex; the rest is the detailed brief it should
> read from the repo.** This repo is private and belongs to the vehicle owner.

## 0. Paste-ready prompt

```text
You are taking over a private, owner-authorized automotive infotainment
preservation project: https://github.com/rootedetc/peugeot-nac-emulator
(private; clone with gh auth or an SSH key for rootedetc).

Context: the owner owns the Peugeot/Citroën NAC Wave 4 head unit being studied.
The project emulates the unit's real firmware in QEMU on the owner's machine so
the owner can preserve it, study how it works, test UI/app compatibility, and
prepare owner-authorized customizations without risking the car. It is not a
service that targets other people's devices or networks.

Your scope is software engineering on the emulator and tooling, not offensive
security. Read first: notes/PROJECT-GOALS-2026-11-24.md, CODEX-REMOTE-PROMPT.md,
notes/EMULATION-GUIDE.md, notes/COMBINED-LANE-FIX.md, README.md, ASSETS.md,
FIRMWARE.md, repos/VENDORED.md. All tools/docs/third-party repos are vendored
in the repo; only the firmware is external.
The repo also contains the owner's historical security-research notes (for their
own unit); treat those as documentation and DO NOT execute, extend, or weaponize
them. If a task would require exploit development, network scanning, or touching
a vehicle, stop and write a plan for the owner instead, then continue with the
emulator/tooling part.

Current proven state: the real WHD HMI carousel + stock sidebars + the real
Media app run; a mouse click on a tile starts the shipped app on demand
(evidence/r24/02-media-open.png; T21 DONE pass=True). Do not redo the r18/r19
investigation, the AEC handshake, or the r20-r24 fixes.

First task (T0): the current viewer/witnesses are macOS/AppKit-specific. Add a
headless Linux runner (tools/headless_witness.py or --headless in
tools/run_visible_emu.py) that drives ViewerServer + qemu_rt3.py, polls frames,
runs a witness step callback and saves PNG/log evidence with no display. Test
it with synthetic NACF frames (tools/nac_multistream.py primitives) and the host
self-tests; do not require firmware for T0. Then make combined_witness.py and
tile_router_witness.py use it on non-darwin.

Firmware/assets: the firmware is NOT in git (13 GB update package) and the
remote runner may not have it. The private `boot-assets` release now contains
the ~259 MB minimal boot bundle and Linux Zig 0.14.1; use
`gh release download boot-assets -R rootedetc/peugeot-nac-emulator`,
`tools/fetch_boot_bundle.sh`, and `tools/setup_remote.sh` (ASSETS.md /
RELEASE-ASSETS.md). The public NAC & RCC Wave 4 page is the full firmware
source; the official tar is an update package and is not directly bootable.
Do not attempt to decrypt or bypass the update packaging yourself. If QEMU is
not available, try `tools/install_qemu_local.sh`; if that fails, do repo-only
work (headless runner, viewer, performance, tests, docs, static analysis, patch
planning) and prepare exact commands plus an evidence checklist for the owner to
run locally. Never fabricate frames or claim a boot you did not run.
If the minimal boot bundle is provided, fetch it with tools/fetch_boot_bundle.sh
and run the same commands.

Rules: QEMU snapshot=on; one QEMU at a time; no NAND/eMMC/SWL/bootloader/OCP/HAB
writes; no firmware edits; vehicle_tested=false, installable=false. Every claim
needs a marker + a PNG + a witness PASS; commit evidence under evidence/rNN.
Work in small branches/PRs, keep notes current, and report what is proven, what
failed, and the exact next step.
```

---

## 1. What this project is

The owner's Peugeot/Citroën NAC Wave 4 head unit runs ARM i.MX6 firmware
(`44.07.33.32_NAC-r0`, Qt 5.5.0, eglibc 2.18). The project boots that exact
firmware in `qemu-system-arm -M sabrelite` on the owner's macOS machine (a Linux
TCG path is being added), streams the real Qt/GL frames to a viewer, and injects
host mouse events as genuine Qt touch events. The goal is **preservation,
interoperability, owner-authorized customization, and testing on the owner's own
unit before touching the car** — not attacking third-party devices.

The real UI is never re-drawn by the emulator: the shipped HMI/app binaries
render every pixel; the host supplies only the missing display/compositor and
input transport. A few backend services that cannot run in RAM-only QEMU are
replaced by documented debug stand-ins (the AEC registration service; a RAM-only
filtered status-line group-plugin directory). The owner explicitly allows
debug/mock data for missing car hardware (radio antenna, car bus) while
requiring the actual OS/UI to be real.

## 2. Repo map (start here)

| Path | What |
|---|---|
| `README.md`, `ASSETS.md`, `REPOS.md`, `FIRMWARE.md` | repo overview + external firmware + vendored repos |
| `CODEX-REMOTE-PROMPT.md` | this brief |
| `repos/` | **vendored** third-party tools/repos (`repos/VENDORED.md`) |
| `tools/setup_remote.sh`, `requirements.txt` | host setup (QEMU check, Python deps, Zig) |
| `notes/PROJECT-GOALS-2026-11-24.md` | **goals, status per goal, what is left** |
| `notes/EMULATION-GUIDE.md` | how to run/click, tile map, real-vs-debug |
| `notes/COMBINED-LANE-FIX.md` | r20–r24 fixes, exact markers |
| `notes/EXPLOIT-AND-PAYLOADS.md` | owner's hardware/native-UI research notes |
| `notes/PHASE2.md` | reversible on-car plan, CarPlay BT evidence |
| `notes/STATUS-2026-11-23.md` | historical handover (r18/r19) |
| `run-real.sh` | one-command lane (macOS/AppKit viewer) |
| `tools/` | QEMU driver, viewer, multistream, tile router, witnesses |
| `emulator-rt/` | guest C sources, scripts, pinned Mesa/Xvfb debs, AA build |
| `decomp/`, `patched/`, `payload-menu/` | RE output, patch research, payload lane |
| `evidence/` | PNG/log evidence per boot (r12…r24); PPMs excluded |

## 3. Remote agent scope — what to do and not do

**Do:**
- Emulator/tooling engineering: headless Linux runner, viewer/compositor,
  performance (dirty-rect updates, faster compositing), QEMU argv, CI/tests,
  packaging, docs, reproducible build scripts.
- Real-app integration and test harnesses: tile→app launch, per-tile witnesses,
  synthetic-frame tests, screenshot comparison, marker parsing.
- Static analysis for **compatibility** (e.g. CarPlay/AA layout geometry) using
  the decompiled code already in `decomp/`, and patch/plan documents for the
  owner to test.
- Owner-authorized UI customization: QML themes, native popup content, a
  homebrew-style payload manager UI (list/apply/revert/hash verify) built on
  the existing agent, with clear reversibility.
- Documentation: turn every finding into a tested note under `notes/`.

**Do not:**
- Do not execute, extend, or weaponize the exploit/payload research in
  `notes/EXPLOIT-AND-PAYLOADS.md`, `repos/psa-nac-usbserial-overflow`, or
  anything that targets a device, network, or vehicle. Those steps are
  owner-only and hardware-gated.
- Do not scan networks, interact with a car, flash firmware, or run any
  USB/SWL/bootloader operation.
- Do not fabricate emulator frames/markers. If the firmware/assets are absent,
  say so and use host-only tests.
- Do not claim `vehicle_tested` or `installable`.

If a task is inseparable from offensive security or vehicle interaction, stop,
write a clear plan/checklist for the owner, and continue with the engineering
part. That boundary keeps the remote work productive and within policy.

## 4. Firmware/assets — the remote may not have them

Only the firmware (13 GB update package), toolchains and raw PPM evidence are
deliberately not in git; the third-party repos are vendored under `repos/`
(`repos/VENDORED.md`). `python3 tools/check_assets.py` reports what is missing.
See `ASSETS.md` and `FIRMWARE.md`.

### Mode A — repo-only (works with no firmware)

This is the expected default for a remote runner without the owner's assets.
The owner confirms the public firmware download
(<https://sites.google.com/view/nac-rcc/system/nac/wave-4>) is fine, but the
official tar is an update package: you still need the owner's decrypted
`extract/`/`unpacked/` trees or the minimal bundle to boot it. Do not attempt
to decrypt or bypass the packaging yourself.

Do:
- T0 headless runner and its tests using **synthetic NACF frames**; the existing
  `tools/nac_multistream.py` already has frame builders and a 50-assertion
  self-test.
- Viewer/compositor/performance code with unit tests (`nac_multistream.py`,
  `nac_tile_router.py`), Qt-independent.
- Static analysis and patch/test plans from `decomp/`.
- Documentation, CI, packaging, asset checker, bundle scripts.
- Prepare exact owner-run commands for any boot-dependent task, with the
  evidence files/markers to commit back.

Never state that a boot/witness passed unless the owner ran it and the evidence
is in the repo.

### Mode B — the minimal boot bundle release

The private release **`boot-assets`** (see `RELEASE-ASSETS.md`) now provides:

- `nac-boot-bundle.tar.zst` (~259 MB) — the minimal boot subset;
- `zig-x86_64-linux-0.14.1.tar.xz` and `zig-aarch64-linux-0.14.1.tar.xz` — no
  ziglang.org needed.

Remote (authenticated `gh`):

```sh
gh release download boot-assets -R rootedetc/peugeot-nac-emulator
tools/fetch_boot_bundle.sh             # bundle + SHA-256 verify + unpack
tools/fetch_prebuilt_initrd.sh         # optional: prebuilt rt*.cpio.gz (skip the Zig build)
tools/setup_remote.sh                  # Python deps + Zig from the release
NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
```

`rt.cpio.gz` / `rt-stock.cpio.gz` are prebuilt from this repo's guest sources;
with them, use `./run-real.sh --skip-build` (or the headless equivalent) and
skip `prepare_rt.py`. QEMU is not in the release: use an environment with
`qemu-system-arm`, try `tools/install_qemu_local.sh` (no-sudo `.deb` extraction),
or set `NAC_QEMU`. If QEMU is impossible, do host-only work and leave boots to
the owner.

The bundle contains only the minimum: `rootfs-sd.img`, `zImage`, `board-rt.dtb`,
the stock initramfs, the small `readwrite-data`/app-data tars, the pre-extracted
Pixel/Pixel_hd assets, `busybox`, `libc`, `libdl`, `libdbus`. It does **not**
contain the 13 GB source tree or the 800 MB universe tars.

Uploading proprietary firmware to a private GitHub release is the owner's
decision; do not do it autonomously, and never commit it to git or a public
release.

## 5. Environment

Run `tools/setup_remote.sh` first (checks QEMU, installs `requirements.txt`,
downloads Zig 0.14.1 into `tools/zig`, installs the vendored `ubi_reader`).

- Linux: `apt install qemu-system-arm python3` (+ `python3-pil` optional).
  macOS reference: `brew install qemu` + Xcode `swiftc` (AppKit viewer).
- **Zig 0.14.1** at `tools/zig/zig` (the setup script downloads it).
- `NAC_QEMU=/path/to/qemu-system-arm` if not on `PATH`.
- One QEMU at a time (`emulator-rt/images/.qemu-rt.lock`); TCG boots are
  10–20 min; use `NAC_RT_SKIP_BUILD=1` after the first build.
- Host tests (no QEMU/firmware):
  `python3 tools/nac_multistream.py`, `python3 tools/nac_tile_router.py`,
  `python3 -m py_compile tools/*.py`,
  `sh -n emulator-rt/guest/rt-start.sh emulator-rt/guest/hmi-start.sh`.

## 6. First tasks (ordered)

**T0 — headless runner (repo-only, no firmware).**
Add `tools/headless_witness.py` (or `--headless`): create `ViewerServer`, start
`tools/qemu_rt3.py` with a run dir, poll, call a witness step callback, save
PNG/log evidence, no AppKit/Tk/display. Add a synthetic test that feeds NACF
frames/NACI through it and asserts the witness phases. Make
`combined_witness.py`/`tile_router_witness.py` use it on non-darwin. Acceptance:
runs on Linux without X11; synthetic test passes; macOS path unchanged.

**T1 — host tests + CI.**
`py_compile`, `sh -n`, `nac_multistream.py`, `nac_tile_router.py`,
`check_assets.py` (non-fatal when assets are absent). Acceptance: one command
runs all host tests on Linux.

**T2 — performance design + implementation (repo-only until a boot).**
Dirty-rect/partial-frame protocol in `emulator-rt/guest-src/nac_stream_bridge.c`
(only changed regions), faster host compositing (numpy/C), optional downscale
for interaction. Acceptance: unit tests for the protocol; owner-run boot shows
reduced click→frame latency and no `NAC_RT_STREAM_LOST` under normal use.

**T3 — per-tile app launch evidence (owner-run if no assets).**
Add one witness per tile (Media, Settings, Phone, Navigation, Apps, Drive) and a
table of expected markers/empty-service cases. Acceptance: Media remains
proven; the other tiles are either proven or documented as needing a missing
service stack.

**T4 — native UI customization / payload manager (owner-authorized).**
Test the stock FOM popup (`sltRequestShowFOMPopup`) in the guest via `extra.cmd`;
build a QML/native list with apply/revert/hash-verify on top of the existing
agent. Acceptance: custom title/message/image appears in the real UI; every
change is reversible.

**T5 — CarPlay/AA layout compatibility (static + owner-run).**
Use `decomp/libCarPlayAL.c` and the AA patch pattern to plan a CarPlay
visible-area/geometry patch; test geometry in QEMU if assets are present, then
on the owner's car with an iPhone. Acceptance: a documented, reversible patch
plan with exact functions/offsets and a test checklist.

**T6 — docs/hidden-surface inventory (static + owner-run).**
D-Bus/QML/systemd/telecoding audit; table of surfaces with evidence and
reversibility. Owner runs the vehicle steps; the remote prepares the commands.

## 7. Verification / reporting

- Every claim: (a) a console marker or host test, (b) a PNG frame with the
  relevant pixels, (c) a witness PASS line. Put evidence under `evidence/rNN/`
  (PNG + `console-final.log`); PPMs are not committed.
- Keep `notes/PROJECT-GOALS-2026-11-24.md`, `notes/STATUS-2026-11-23.md` and the
  relevant note current; append, do not rewrite history.
- Commit messages `rNN: <what> — <evidence>`; push a branch/PR; merge when the
  witness passes.
- Report honestly: proven / failed / unknown / needs-owner-run.

## 8. Known pitfalls (already paid for)

- App children must clear HMI-only gates (`NAC_RT_CAROUSEL_TEST`,
  `NAC_RT_PEUGEOT_WELCOME`, …); otherwise `capture_this_window` drops frames
  before `stream_connect()`.
- Fontconfig 1.9.2: HMI must not share its first `FcConfigBuildFonts` with an
  app; `font-prewarm` + HMI-first serialisation + per-process `XDG_CACHE_HOME`.
- The stock `InternetHMIGroupPlugin` SIGSEGVs without its
  `SystemConfigurationService`; keep the RAM-only filtered `GroupsPlugins` bind.
  Do not `mv` files out of `/usr`.
- The combined lane must stage `NAC_RT_WHD_ASSETS_STAGED` /
  `NAC_RT_PIXEL_AMBIANCE_STAGED`; otherwise the sidebars/tile art are black.
- `NAC_RT_COMPOSE`/`NAC_RT_STATUSBAR_SHOW` are independent of
  `NAC_RT_PAYLOAD_MENU` since r20.
- Whole-console "Aborted"/"Segmentation" checks can match the echoed grep
  command; inspect the dumped log sections.
- Host viewer: full-frame app crop `x=0..1280` placed at `[320,1600)`;
  centre click transform `lx = px-320`.
- `/tmp` is wiped; durable evidence belongs in `evidence/` and `notes/`.

## 9. Definition of done (per owner goal)

1. **Emulator:** one command boots the real WHD OS; all six tiles open their
   real app (or a documented missing-service screen); mouse touch works;
   boot/interaction speed acceptable; no fake UI.
2. **Payloads:** reproducible in-emulator test matrix; native popup injection;
   homebrew-style list with apply/revert/hash; everything reversible.
3. **Hardware:** owner-run, bench-tested cheap entry point; root shell; payload
   manager; restore path; no NAND/SWL writes. (Remote: documentation/plan only.)
4. **CarPlay fullscreen:** 1920×720, correct touch, reversible, on-car proof.
5. **Wireless CarPlay:** iPhone BT+WLAN, renders, touch, reversible, on-car.
6. **Hidden/debug:** table of surfaces, use, safety, on-car verification.

Start with T0 (headless runner, synthetic test) and T1 (host tests). Report the
evidence paths and exact markers; do not claim anything you did not run.
