# W72 — P0 witness dispmgr-trace default + W71 Slot 5 `/Data/mnt-wt` audit (2026-12-13)

Offline/read-only check. No QEMU run, no shipped firmware/QML/binary bytes
edited. Safety flags unchanged everywhere:
`vehicle_tested=false`, `installable=false`,
`installability_verified=false`; the audited Slot 5 run itself was
`snapshot=on` (observed in its `result.json` qemu argv) with rootfs
`sha_match=true`.

Sources (read-only):

- `tools/native_p0_witness.py`, `tools/build_gal_shim_overlay.py`
  (line 369: the dispmgr observer is packed only when
  `NAC_STOCK_DISPMGR_TRACE == '1'`), `tools/stock_persist_vuc.py`,
  `emulator-rt/guest/stock-overlay/vuc-persist/nac-vuc-persist.sh`,
  `notes/re/vuc-sim-emmc-storage-2026-12-12.md` §3 (shipped mount-unit facts).
- `/tmp/w71-p0-slot5-vuc/console.log` (+ `result.json`), compared against
  `/tmp/w71-p0-slot{3,4}-*/console.log` and the `/tmp/w70-p0-slot*/` shape.

## 1. Witness fix: `NAC_STOCK_DISPMGR_TRACE` now defaults on

`classify_rendering()` requires `NAC_DISPMGR` sample rows for sustained
DispMgr readiness (`dispmgr-not-sustained`), but the markers are only
packed into the GAL-shim overlay when `NAC_STOCK_DISPMGR_TRACE=1`. A
witness run whose caller omitted it therefore false-failed with zero
samples. Verified in the audited runs: all three W71 consoles contain
**0** `NAC_DISPMGR_SAMPLE` lines and all three `result.json` files record
`verdict=dispmgr-not-sustained`, `dispmgr_samples=0` — whereas each W70
console (trace set) contains 5 samples.

Fix in `tools/native_p0_witness.py`: new pure helper
`build_spawn_env(environ, qmp_path)` builds the `run-native-qemu.sh
--stock-os` child env. `NAC_STOCK_DISPMGR_TRACE` is set to `'1'` unless
the caller explicitly set `'0'` (preserved as opt-out); `main()` now
spawns via `build_spawn_env(os.environ, qmp_path)` and records
`spawn_dispmgr_trace` in `result.json`. `NAC_NATIVE_DISPLAY=none` /
`NAC_NATIVE_QMP` behaviour is unchanged.

Tests (`tools/test_native_p0_witness.py`, class
`SpawnEnvDispmgrTrace`, +6): default `'1'` when unset, explicit `'0'`
preserved, explicit `'1'` preserved without mutating the input dict,
non-`'0'` values normalised to `'1'`, display/QMP still set, and
`main()` wiring. Full suite: **133 tests run, OK**
(`python3 -m unittest tools/test_native_p0_witness.py`).

## 2. Slot 5 (`/tmp/w71-p0-slot5-vuc/console.log`) — exact `/Data/mnt-wt` lines

Host staging (lines 9–12):

- `NAC_VUC_PERSIST_IMAGE=/tmp/nac-native.AXT5WNz1/vuc-persist/mnt-wt.img`
- `NAC_VUC_PERSIST_CPIO=/tmp/nac-native.AXT5WNz1/vuc-persist/vuc-persist.cpio.gz`
- `NAC_VUC_PERSIST_DEVICE=sda`
- `NAC_STOCK_VUC_PERSIST hook=tools/native_vuc_persist_hook.sh … args=-drive file=…/mnt-wt.img,if=none,id=nacvucpersist,format=raw,snapshot=on -device usb-storage,drive=nacvucpersist,bus=usb-bus.0`

Automount / mount job:

- L361 `Data-mnt\x2dwt.automount: Directory /Data/mnt-wt to mount over is not empty, mounting anyway.`
- L362 `[ OK ] Set up automount Data-mnt\x2dwt.automount.`
- L375 `Starting /Data/mnt-wt (write-through) (sync)...`
- L383 `NAC_FULLOS_PREPARE_TMPFS path=/Data state=mounted`
- L389–390 start-job spinner `(1 of 3) A start job is running for /Data/mnt-wt (wr...through) (sync)` (then the job leaves the spinner; no completion line follows — see §3)

Guest persist hook / device:

- L438 `sh[1596]: NAC_VUC_PERSIST_BEGIN device=/dev/sda snapshot=on…`
- L596–597 `usb-storage 1-1:1.0: USB Mass Storage device detected` / `scsi0 : usb-storage 1-1:1.0`
- L633 `scsi 0:0:0:0: Direct-Access QEMU QEMU HARDDISK 2.5+ PQ: 0 ANSI: 5`
- L634 `[sda] 16384 512-byte logical blocks: (8.38 MB/8.00 MiB)`, L635 `Write Protect is off`, L636 write cache enabled, L638 `sd 0:0:0:0: [sda] Attached SCSI disk`
- L644 `sh[1596]: NAC_VUC_PERSIST_DEVICE path=/dev/persist target=/dev/sda fs=ext4`
- L645 `NAC_VUC_PERSIST_READY`
- L646 `NAC_VUC_PERSIST_NTW loaded=1 module=ntw.ko`
- L647 `NAC_VUC_PERSIST_VUC key=/dev/vuc_key can=/dev/vuc_can state=ready`

`result.json` agrees: `vuc_persist.present=true` (9 lines), `ready=true`,
`failed=false`; `sha_match=true`; rendering `dispmgr-not-sustained`
(samples 0 — §1, the false-failure mode this fix removes).

## 3. Actual mount outcome (verified vs inferred)

**Verified from the console:** the automount was set up (L362) and the
`/Data/mnt-wt (write-through) (sync)` mount job started (L375, spinner
L389–390), and `/dev/persist` was ready pointing at `/dev/sda` by L645.
**No** `Mounted /Data/mnt-wt` OK line, **no** `EXT4-fs (sda)` kernel
mount line, and **no** `data_mnt_wt_mounted` marker appear anywhere in
the Slot 5 console (the only EXT4 mount is the `mmcblk3` rootfs). So an
actual ext4 mount of `/dev/persist` onto `/Data/mnt-wt` is **not
verified** by this console — automount-up + `/dev/persist` READY is
where the evidence stops. No mount failure/timeout line for this unit
appears either.

*Inference (labelled, from the shipped-unit facts in
`vuc-sim-emmc-storage-2026-12-12.md` §3):* the shipped
`Data-mnt\x2dwt.mount` is `What=/dev/persist`,
`ConditionPathExists=/dev/persist`. The job started at ~L375 (kernel
~22–36 s spinner) **before** `/dev/persist` existed (device attach
L596–638, READY L645), so the condition-gated job could complete/skip
silently without mounting; the prepare tmpfs over `/Data` (L383) also
lands on the automount point's parent before any access-triggered
automount is logged. Either mechanism explains “started, never
observably mounted”; the console alone does not distinguish them.

## 4. Comparison with Slots 3 and 4 (why the automount behaved differently)

Verified in both W71 Slot 3 and Slot 4 consoles (identical shape):

- L347 `[FAILED] Failed to set up automount Data-mnt\x2dwt.automount.` (+ L348 `See 'systemctl status …'`) — **no** `Set up automount … OK`, **no** `Starting /Data/mnt-wt` job at all.
- No `NAC_VUC_PERSIST_*` / `NAC_STOCK_VUC_PERSIST` staging lines, no `sda`, no persist hook lines; `result.json` `vuc_persist.present=false`.

Code-verified cause of the difference: `tools/stock_persist_vuc.py`
`build_stock_overlay()` removes `Data-mnt\x2dwt.mount` and
`Data-mnt-wt.service` from the effective mask list
(`removed = {'Data-mnt\\x2dwt.mount', 'Data-mnt-wt.service'}`) — i.e.
only the Slot 5 (VUC-persist opt-in) overlay unmasks the shipped mount
unit, which is what lets the automount set up and the mount job start.
Slots 3/4 ran the base mask, so the automount target could not be set
up. (The W70 consoles show the same automount split: FAILED in Slots
3/4, OK in Slot 5, and no `Mounted /Data/mnt-wt` line in any of the six
consoles — the “started but never observably mounted” outcome is not
new in W71; what changed in W71 Slot 5 is `NAC_VUC_PERSIST_READY`.)

Both W71 Slots 3/4 also show `NAC_FULLOS_PREPARE_TMPFS path=/Data
state=mounted`, same as Slot 5 — the tmpfs prepare is common to all
three and is not the differentiator for the automount setup failure.

## 5. Bottom line

- Slots 3/4 (no VUC persist): automount **FAILED** to set up; no device,
  no `/dev/persist`, no mount job.
- Slot 5 (VUC persist, `snapshot=on`): automount **set up OK**, mount job
  **started**, guest hook made **`/dev/persist → /dev/sda` READY**
  (NTW + VUC ready), but the shipped ext4 mount onto `/Data/mnt-wt` is
  **not evidenced** in the console (no `Mounted` line, no `EXT4-fs (sda)`).
- All three W71 runs false-failed rendering as `dispmgr-not-sustained`
  with 0 samples; §1 makes the witness default the trace on (explicit
  `=0` still opts out), covered by the new unit tests.
