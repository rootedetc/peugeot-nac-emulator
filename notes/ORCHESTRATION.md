> **Historical — superseded 2026-11-27.** Current goals: `GOALS.md`. Current status: `notes/STATUS-2026-11-27.md`. Doc map: `notes/INDEX.md`. Kept for evidence/context; do not plan from this file.

# Orchestration — 2026-11-24 (owner macOS checkout)

Scope: goals 1–2; `vehicle_tested=false`, `installable=false`. The host-repair
track ran no QEMU; a separate runtime track booted the real lane after the host
repair. Both are recorded here so the evidence and the remaining blockers stay
in one place.

## Current environment (verified locally)

- Host: macOS 27.0.1 arm64, repo `/Users/marko/Documents/peugeot`, branch `main`.
- Firmware: the full `firmware/w4-44.07.33.32` tree is present (~12 GB).
  `python3 tools/check_assets.py --staged` reports **ASSETS OK** (17/17 staged
  inputs: `rootfs-sd.img`, `zImage`, `board-rt.dtb`, the stock initramfs, the
  RW/app-data tars, busybox/libc/libdl/libdbus, the staged Pixel assets and the
  Zig 0.14.1 toolchain).
- Prebuilt initrds: `emulator-rt/images/rt.cpio.gz` (47 MB) and
  `rt-stock.cpio.gz` (2.2 MB) are present; they were not modified.
- QEMU: `/opt/homebrew/bin/qemu-system-arm` (Homebrew qemu **11.1.3**; the
  earlier handover said 10.x, but this binary's `--version` reports 11.1.3).
  No QEMU process was started by this session.
- Release tooling is retained: `RELEASE-ASSETS.md`,
  `tools/fetch_prebuilt_initrd.sh` (executable), `tools/install_qemu_local.sh`
  (made executable here), plus `tools/fetch_boot_bundle.sh` and
  `tools/setup_remote.sh`.

## Task board

| Goal | Task | Status | Evidence |
|---|---|---|---|
| 1 | Merge remote `work` branch | Done | `origin/work` (`3dc37a1`) merged into `main` with merge commit `ee2ebe6`; no conflicts |
| 1 | Restore release files from `b43a289` | Done | `RELEASE-ASSETS.md`, `tools/fetch_prebuilt_initrd.sh`, `tools/install_qemu_local.sh`; both scripts `+x` |
| 1 | Linux headless runner and host checks | Host checks pass | `sh tools/check_host.sh`: 50 multistream + 42 tile-router assertions, 8 unit tests, `py_compile`, shell syntax, `ASSETS OK` |
| 1 | Headless code review | Done, one snapshot fix | Signal/cleanup, snapshot, `poll_child`, macOS `--headless` and the `accepted` gate reviewed; two snapshot regression tests added |
| 1 | Release-asset tooling | Retained | Restored/verified from `b43a289`; not deleted by the merge |
| 1 | Reproduce r24 / Media tile | **PASS (fresh boot)** | `evidence/r25-media-smoke/01-media-open.png`, 10,712 app pixels, `NAC_TILE_HOME via=sidebar`; see `RUNTIME-2026-11-24.md` |
| 1 | Six-tile witness + corrected paths | Runtime harness + verified paths | `tools/six_tile_witness.py`; launcher now uses `/ODriveHMIService`, `/OPhoneHMIService`, the real Internet/nav buses and Wave2/HLS envs |
| 1 | Phone tile | **PASS (fresh boot)** | `evidence/r32/01-phone-open.png`, 11,904 app pixels, real “Bluetooth search / No phone connected”, HOME |
| 1 | Settings / drive | Blocked before bus | Both apps start and create an EGL surface/pbuffer but never own their bus or swap (`evidence/r31`, `r33`); app-side service stack, not the show path |
| 1 | Apps / nav | No domain show; master path unproven | Internet owns its bus but produced no frame after a direct HMI re-click (`evidence/r34`); nav additionally needs NavKit/GenKit/map |
| 2 | FOM popup native injection | **PASS (executed in guest)** | `evidence/r27`/`r28`: `requestShow FORGE_0007SkinLogic.qml`, popup visible over the real carousel; no QML/binary patch |
| 1 | Vehicle test | Not done | `vehicle_tested=false` |

## Host test result

`python3 -m unittest discover -s tests -p 'test_*.py' -v` → **8 tests, OK**
(5 headless-witness + 3 router-delivery).

`sh tools/check_host.sh` → **HOST CHECKS PASS**, including
`python3 tools/nac_multistream.py` (50 assertions),
`python3 tools/nac_tile_router.py` (42 assertions), Python compilation and the
guest shell syntax check. The staged asset checker reports `ASSETS OK`.

## Headless review notes

- **Signal handling / cleanup**: `tools/run_visible_emu.py` maps `SIGTERM` to
  `KeyboardInterrupt`; the headless loop's `finally` writes the snapshot and
  `run_visible_emu` terminates the guest launcher. No defect found.
- **Snapshot saving**: fixed. The loop now drains once on exit and keeps the
  last frame seen when a stream/focus change clears `latest_frame`, matching the
  native/Tk "last displayed frame" behavior. Two tests cover the child-exit
  race and the cleared-stream case.
- **`poll_child` semantics**: returning a non-`None` status ends the loop, the
  same as `run_native_viewer`; `None` continues. No defect found.
- **`--headless` on macOS**: skips the AppKit build and runs the display-free
  loop; verified with a fake guest launcher (no QEMU). No defect found.
- **`accepted` gate** (`tools/nac_tile_router.py`): rejected NACI events clear
  the pending press; a release launches only after an accepted press. Existing
  router tests cover rejected press/release and stale gestures. No defect found.

No guest boot, real witness phase, or screenshot-based PASS is claimed here.
`vehicle_tested=false`, `installable=false`.
