# Linux x86_64 · unified QEMU rebuild, host-tool preflight and Linux audio sink · 2026-12-18 (slot 1)

Ubuntu 24.04, kernel 7.0.0-44, 12 cores. Worktree
`t3-e2f8f1b5-d0c1cff8899d9f52` at `3bf5a86c` (`origin/dev`). This is a
bring-up/portability pass, not a capability acceptance: no carousel, tile,
touch or HOME claim is made here, and nothing was run on a car
(`vehicle_tested=false`, `installable=false`, `installability_verified=false`).

## 1. The installed QEMU binary was stale — it was rebuilt

`$HOME/nac-qemu-native/qemu-system-arm` was from **2026-12-16 22:33** and did
**not** carry the patches merged on 2026-12-18: the string
`NAC_NATIVE_VUC_SYNC` (the ECSPI1 VUC peer's only runtime switch) was absent,
so it predated `qemu-vuc-sync.patch`, `qemu-arm-secure-cp15-migrate.patch`
(Secure CP15 migration + the VUC SPI vmstate landing in the same commit) and
the savevm/loadvm work.

Rebuilt on this host with the repo's own builder — no Linux fix was needed,
its `Linux)` branch already configures `--disable-cocoa --disable-gtk
--disable-sdl --disable-vnc`:

```sh
QEMU_SRC=/tmp/opencode/nac-qemu-v11.1.4 QEMU_JOBS=8 sh tools/build_qemu_native.sh
```

Result (all six patches `git apply --reverse --check` cleanly in the compiled
tree, source exactly `v11.1.4` = `d82d183…`, and the installed binary is
byte-identical to `build-arm/qemu-system-arm`):

| artefact | SHA-256 |
| --- | --- |
| installed `$HOME/nac-qemu-native/qemu-system-arm` (new) | `4f2d02a5…75889` |
| `build-arm/qemu-system-arm` | `4f2d02a5…75889` |
| previous binary (kept in `/tmp` only, VUC marker absent) | `d7acc887…a61e` |

Runtime markers present in the new binary: `imx6ul-lcdif`,
`NAC_NATIVE_VUC_SYNC`, `NAC_VUC_HOME_TRIGGER_PATH`, `vuc_sync`, `vuc_clock`;
source proof of `migration_cpreg_id()` (helper.c:162/180/225),
`VMSTATE_TIMER_PTR(vuc_clock)…` (imx_spi.c:85) and GPT clock source 2 =
`CLK_HIGH_DIV` (imx_gpt.c:100).

- [`verify-unified-binary.log`](verify-unified-binary.log) — the transcript
  (host, source tag, per-patch reverse check, hashes, markers).
- [`build-qemu.log`](build-qemu.log) — full builder output, 2150/2150 objects.
- [`checksums.txt`](checksums.txt) — binaries, source commit, pinned rootfs.

## 2. `--print-config` and `--prepare-only` on Linux

`./run-native-qemu.sh --stock-ui --print-config` resolves without the gate, an
asset scan or a boot, and keeps the headless platform default
(`display=none`). It now also reports the resolved host audio sink:

```
NAC_NATIVE_CONFIG mode=stock gal_shim=1 galcore_stub=1 lvds=1 input=1 mt_touch=1 \
  display=none scale=1 smp=4 mem=1G vuc_persist=0 aec_watch=0 audio_null=0 \
  vcar=0 audio_live=0 usb_mp3=0 audio_streamer=tools/linux_pcm_stream.py
```

`--stock-ui --prepare-only` assembled the real DTB, the 49 MB boot initramfs
and the stock-UI overlays end to end on this host (dtc 1.8.1, cpio, Zig
0.14.1 from the populated asset checkout, GAL shim + input/multitouch
members): [`prepare-only.log`](prepare-only.log), exit 0.

## 3. One stock-lane boot of the rebuilt binary

Headless `--stock-ui --headless` through the gate
(`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`), rootfs `snapshot=on` only; the run
was stopped by the operator `timeout 240` after the guest's own report, so
there was no clean guest poweroff. The rootfs SHA-256 was
`6c83c8b1…56387d` **before and after** (pinned value, unchanged).

Guest facts from [`boot-console.log`](boot-console.log):

- `NAC_FULLOS_HOSTNAME name=imx6x-std`, `NAC_FULLOS_MULTIUSER active=active`
- shipped HMI app framework up: `NAC_FULLOS_HMIAFKW_PIDS master=2410 hmi=3010`
  with 18 `libHmiCommon`/`libHmiAfwkService`/`libQt5ServiceFramework` mappings
- `NAC_FULLOS_BROKER_DONE t=0s`, report at `uptime=219.62`
- `NAC_FULLOS_FAILED unit=bluetooth.service … active=failed`,
  `NAC_FULLOS_FAILED_COUNT n=1`, `NAC_FULLOS_SYSTEM state=unknown`

That is a boot/report smoke only: no frame, tap, carousel or HOME evidence was
captured in this headless run, and the single `bluetooth.service` failure and
the `state=unknown` system report are unchanged open items, not accepted
here. No QEMU process of this run was left behind (`ps` checked after the
gate exited; an unrelated slot-3 witness of another worktree was left alone).

## 4. Launcher/host portability fixes in this pass

- `--audio-live` had a macOS-only body (`tools/macos_coreaudio_stream.py`).
  The PCM plumbing moved to a host-neutral `tools/host_pcm.py`; the new
  `tools/linux_pcm_stream.py` pipes the same 44.1 kHz s16le stream to
  `paplay` → `pw-cat` → `aplay` (first installed wins, `NAC_AUDIO_PLAYER`
  pins one, `--check-player` reports it). The launcher resolves the sink by
  `uname -s`, preflights the Linux player **before** the boot, and a dead
  player only drains and drops PCM (`NAC_PCM_PLAYER state=gone`) so the guest
  chardev can never block.
- `--savevm`/`--loadvm` stay macOS-only for a real reason — the staging is the
  `__APPLE__` block (`block.c` copyfile/link) of
  `tools/patches/qemu-arm-secure-cp15-migrate.patch` — and now say so instead
  of exiting 2 silently.
- A missing `dtc`/`cpio`/`gzip` is named before the asset work with the
  install hint (this host has no `dtc`; a locally built 1.8.1 was used for the
  runs above and is not committed).
- `tools/check_assets.py` now honours `NAC_ASSETS` for the out-of-band assets
  (firmware, images, Zig), matching `tools/check_rootfs_image.py` and
  `run-native-qemu.sh`; a worktree's own copy still wins, so a partially
  staged worktree still fails on the file it is really missing.

## 5. `sh tools/check_host.sh` on this host

Run as `NAC_ASSETS=<populated checkout> PATH=<dtc>:$PATH sh tools/check_host.sh`:
pinned rootfs OK, `py_compile` OK, synthetic full-OS witness PASS (18 checks),
**tools suite 213 tests OK (11 skipped)**, tests suite 540 tests with 10
failures + 5 errors that are **identical on pristine `3bf5a86c`** with the
same environment (`git archive` baseline: 10 failures + 5 errors, same test
ids) — `lameenc` missing, `/run/nac-input` needs root, and four modules that
fail the same way on the unmodified tree. `HOST CHECKS PASS` therefore does
not print on this box; see
[`check-host-summary.txt`](check-host-summary.txt) for the exact list and the
baseline comparison.

Offline tests added in this pass: `tests/test_linux_pcm_stream.py` (21 tests —
player resolution order, pinned-player failure, argv per sink, exact byte
streaming to a fake player, dead-player drain, stdin/unix-socket lanes,
`--check-player`, launcher sink resolution, the missing-`dtc` hint) and one
launcher-reason test in `tests/test_native_snapshot.py`. The macOS
CoreAudio streamer keeps its five tests (one macOS-only skip).
