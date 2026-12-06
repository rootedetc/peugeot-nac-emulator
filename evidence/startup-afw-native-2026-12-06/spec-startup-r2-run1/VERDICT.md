# Startup variant A repeat #2 — AFW-native contract: PASS for one boot

**Verdict:** **PASS for this single gated boot.** The AFW native default-list
contract loaded all 8 extensions with zero loader faults, and
`UIFwkMasterProcess` owned `org.ovip.uifwk` on attempt 1
(`NAC_MASTER_WAIT owned=1 wait=32s attempt=1`). This is repeat **2 of 3** in
the startup portfolio; combined AFW-native ownership is now **2/2**. That is a
small-sample repeat count, **not** a statistical reliability claim, and this
boot proves nothing about HOME, navigation or any UI journey.

`vehicle_tested=false`; `installable=false`; `installability_verified=false`.
No firmware, NAND, eMMC, SWL, QML or shipped-binary bytes were written.

## Environment and provenance

- 2026-12-06, owner Mac (24 GiB / 10 cores, macOS 27.0.1 arm64), QEMU 11.1.4.
- Branch `zeron/orch-spec-startup-r2`, HEAD `73964a3` (contains the merged AFW
  init contract `f3665a8`; variant A ran from `4716761`).
- Gated slot **2**, stream port **5655**; gate assigned the pinned slot and
  released it. No QEMU and no slot lock remain.
- Build: `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (`build.log`).
- Rebuilt shim `libNacAfwInit.so` sha256
  `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` —
  **identical to variant A**. Signature check: old `-2` (`mvn r0,#1`) = 0,
  fixed `-1` (`mvn r0,#0`) = 7.
- Initrd `rt.cpio.gz` sha256
  `ddb293996eff2a74c0e91e823dd07ecf893db8dfe712e0b838bb7be0e2df55e4`.
  This differs from variant A's `db05ab86…` because the r2 base contains later
  mainline guest changes (tile-diag helper, stock-lane startup-order work); the
  AFW-native branch of `hmi-start.sh` is unchanged. The entry
  `nac/libNacAfwInit.so` was extracted from this initrd and its sha256 is
  exactly `d0245bdd…`, so the boot actually carried the fixed shim.
- Exact commands: `COMMAND.txt`.

## Captured markers (exact lines; full extract in `markers.txt`)

```
NAC_RT_AFW_NATIVE_ENABLED (8-extension ctor registration)
NAC_RT_AFW_INIT_ENV=1
NAC_RT_AFW_INIT_PRELOADED
NAC_AFW_INIT_BEGIN trigger=constructor mode=default
NAC_AFW_INIT_LIB i=1/8 ... libPersistenceAccessManagement.so
NAC_AFW_INIT_LIB i=2/8 ... libDatabaseAccessManagement.so
NAC_AFW_INIT_LIB i=3/8 ... libAEC.so
NAC_AFW_INIT_LIB i=4/8 ... libContentBrokerManager.so
NAC_AFW_INIT_LIB i=5/8 ... libAppExecControlBackendPlugin.so
NAC_AFW_INIT_LIB i=6/8 ... libProfileManager.so
NAC_AFW_INIT_LIB i=7/8 ... libResetManager.so
NAC_AFW_INIT_LIB i=8/8 ... libSEMAppFwExtention.so
NAC_AFW_INIT_END trigger=constructor libs=8
NAC_MASTER_WAIT owned=1 wait=32s attempt=1 pid=825 lived=0 comm=UIFwkMasterProc
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=825
NAC_MASTER_WATCH alive at=0s name=ApplicationFwkCore pid=628
```

`NAC_AFW_INIT_CTOR_BEGIN`/`NAC_AFW_INIT_CTOR_END` bracket both complete
sequences in the console (the framework log is tailed, so the first lines are
replayed once). Every `NAC_AFW_INIT_LIB i=1..8/8` has a matching
`NAC_AFW_INIT_DLOPEN_OK` and `NAC_AFW_INIT_LIB_DONE CallerReference=-1`.

## Negative checks

- `34f49eac` in `guest-console.log`: **0 occurrences** (old parser/loader fault
  absent).
- `NAC_RT_CRASH` in `guest-console.log`: **0 occurrences**.
- `probe.json`: `master_owned_attempt1 = true`, `stall_point = null`,
  `qemu_broken_pipe = false`, `harness_confirmed = true`.

## Decision table applied

| Observation | Label |
|---|---|
| AFW default mode, all 8 libs, no `34f49eac`, `owned=1` attempt 1 | **PASS for this boot** |
| AFW contract observed but `owned=0` / no master | NO-CLAIM |
| `34f49eac` present | NO-CLAIM (stale shim or wrong initrd) |
| Constructor blocks before `libs=8` | NO-CLAIM |

This run met the PASS row. It does **not** establish a no-master rate; repeat 3
and the AFW-native-off contrast are still needed for that.

## Evidence files

- `guest-console.log` — full guest console of record (`owned=` at line 594).
- `probe.json` — probe verdict, slot/port, master wait, honesty flags.
- `lane-stdout.log` — gated `qemu_rt3` lane startup and guest-entry proof.
- `markers.txt` — exact AFW/`owned=` marker extract.
- `build.log` — minimal runtime build that produced the shim/initrd hashes.
- `COMMAND.txt` — exact build and boot commands.

Slot 2 was released by the gate; no QEMU process remains.
