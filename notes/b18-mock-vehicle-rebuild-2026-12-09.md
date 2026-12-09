# B18 — packed guest libs rebuilt from source (`libNacMockVehicle.so` first)

**Date:** 2026-12-09 · **Agent:** `zeron/w5-b18-fix` · **Branch:**
`zeron/w5-b18-fix` off `origin/main` `1ce97f10` · **Worktree:**
`/private/tmp/nac-w5/b18-fix`

**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No QEMU was started and no gate slot was
taken for this task: everything below is a host build + static checks.

## Finding

Climate L8 variant (c) was INERT (`notes/STATUS-2026-12-09.md`, climate-c
entry): the guest received `NAC_MOCK_VEHICLE_SENSOR_RENAME=1`
(`NAC_DIAG_EXPORT_OK_...=1`) but the packed
`emulator-rt/guest/libNacMockVehicle.so` (sha256 `81a6a32a…6616c`) contained
**zero** `SENSOR_RENAME` code while `nac_mock_vehicle.c:1794` implements it.
`prepare_rt.py` packs `emulator-rt/guest/` with a plain walk
(`pack_initrd()`), so any tracked prebuilt that has a source build script but
is not in `run_all()`'s build list is shipped as whatever bytes were last
committed. That is the B18 bug class.

## Audit — every guest lib `prepare_rt` packs

Scope: the 44 tracked `.so` files under `emulator-rt/guest/` (excluding
`stock-overlay/`, packed by `stock_full_boot.py`, and `aa-candidate/`, staged
by `stage_aa_candidate()`). `guest/mesa/*.so` are extracted from the pinned
debs on every run, so they cannot go stale.

### A. Already rebuilt by `prepare_rt` on every run (30)

| lib | rebuilt? | build script |
|---|---|---|
| libMinTest.so | yes | `build_min_test()` (inline zig) |
| libNacAfwInit.so | yes | `build_afw_init()` |
| libNacCarPlayProfile.so | yes | `build_carplay_profile.sh` |
| libNacCasSeed.so | yes | `build_cas_seed.sh` |
| libNacCrash.so | yes | `build_crash()` |
| libNacCrashFork.so | yes | `build_crash_fork()` |
| libNacDbusCall.so | yes | `build_dbus_call()` |
| libNacDbusWatch.so | yes | `build_dbus_watch.sh` |
| libNacHmiRegister.so | yes | `build_hmi_register()` |
| libNacHomeTrace.so | yes | `build_home_trace()` |
| libNacLucSeed.so | yes | `build_luc_seed.sh` |
| libNacMasterGateProbe.so | yes | `build_master_gate_probe.sh` |
| libNacMmsIndex.so | yes | `build_mms_index.sh` |
| libNacMmsMock.so | yes | `build_mms_mock()` |
| libNacNavHolderBind.so | yes | `build_nav_holder_bind.sh` |
| libNacNavOpenSpy.so | yes | `build_nav_open_spy.sh` |
| libNacNavcoreMock.so | yes | `build_navcore_mock()` |
| libNacPclSeed.so | yes | `build_pcl_seed.sh` |
| libNacPclSpy.so | yes | `build_pcl_spy.sh` |
| libNacPhoneMock.so | yes | `build_phone_mock.sh` |
| libNacProfileMock.so | yes | `build_profile_mock()` |
| libNacProfileProvider.so | yes | `build_profile_provider.sh` |
| libNacProfileProviderMulti.so | yes | `build_profile_provider_multi.sh` |
| libNacRegReply.so | yes | `build_regreply()` |
| libNacRunupHold.so | yes | `build_runup_hold()` |
| libNacStatSpy.so | yes | `build_stat_spy.sh` |
| libNacStreamBridge.so | yes | `build_bridge()` |
| libNacSystemdShim.so | yes | `build_systemd_shim.sh` |
| libNacWifiMock.so | yes | `build_wifi_mock.sh` |
| libNacX11Grab.so | yes | `build_x11_grab.sh` |

`libNacProfileMock.so` IS rebuilt (this is the precedent the task asked to
verify: `b8-det-2026-12-08.md` §4.4 says the rebuilt `.so` was not yet in an
image because `prepare_rt` must rebuild it; `build_profile_mock()` is in
`run_all()`, and the b8-det diff note confirms byte equality is not claimed
because today's zig compiles the same source differently).

### B. Packed as-is but HAS a build script (5) — now covered by `GUEST_LIB_BUILDS`

| lib | rebuilt before | build script | marker check |
|---|---|---|---|
| **libNacMockVehicle.so** | **no (STALE `81a6a32a…`)** | `build_mock_vehicle.sh` | `NAC_MOCK_VEHICLE_SENSOR_RENAME` — **was missing**; now rebuilt on every run |
| libNacRadioMock.so | no | `build_nac_radio_mock.sh` | `NAC_MOCK_RADIO_TRACE` — present; rebuild-if-stale |
| libNacStatuslineForce.so | no | `build_statusline_force.sh` | `NAC_STATUSLINE_FORCE_SECS` — present; rebuild-if-stale |
| libNacStrlenGuard.so | no | `build_strlen_guard.sh` | `strlen` (the source has no string literal; the interposer symbol is the marker) — present; rebuild-if-stale |
| services.d/libNacShmShow.so | no | `build_nac_shm_show.sh` | `NAC_SHMSHOW_NAME` — present; rebuild-if-stale |

### C. Packed as-is, no build script (9) — nothing invented

| lib | note |
|---|---|
| libEmpty.so | `empty.c` exists but no build script |
| libMin2.so | `min2.c` exists but no build script |
| libNacEglBridge.so | no script |
| libNacEglBridgeRepo.so | `egl_bridge_repo.c` exists but no build script |
| libVA.so / libVB.so / libVC.so / libVD.so | no source or script |
| services.d/libNacWifiMock.so | no script for this nested path (`build_wifi_mock.sh` targets `guest/libNacWifiMock.so`, which IS rebuilt) |

## Fix

`tools/prepare_rt.py`:

* New table `GUEST_LIB_BUILDS` (packed lib, build script, source, marker,
  always) with the 5 libs of section B.
* `guest_lib_problems()` / `check_guest_libs()`: read-only audit; also fails
  when the source no longer implements a marker (so a rename cannot make the
  check vacuous).
* `build_guest_libs()` called from `run_all()` right after
  `build_dbus_call()`: `libNacMockVehicle.so` is rebuilt on every run
  (`always=True`, the `libNacProfileMock.so` pattern); the other four only
  when their marker is missing, so a fresh tree keeps its exact bytes.
  Every rebuild is re-verified for its marker and aborts the payload on
  failure.
* New CLI `python3 tools/prepare_rt.py --check`: exits 1 when any packed lib
  lacks a source-implemented marker, 0 when fresh; no build, no pack, no
  firmware needed.

`emulator-rt/guest-src/build_mock_vehicle.sh`:

* `--check` mode: builds to `/tmp/nac-mock-vehicle-check` (never the tracked
  lib), runs the marker contract guard, prints rebuilt/tracked SHA-256 and
  exits 3 when they differ (prepare_rt must rebuild), 0 when identical,
  1 on a build/marker failure.
* Marker guard in the normal path too (`SENSOR_RENAME`,
  `SENSOR_RENAME_ARMED`, `PEER_RELISTEN`, `DONE`).
* Worktree fallback for `tools/zig` / `firmware` (same rule as
  `build_profile_mock.sh`), also added to the four other wired scripts
  (`build_nac_radio_mock.sh`, `build_statusline_force.sh`,
  `build_strlen_guard.sh`, `build_nac_shm_show.sh`) so rebuild-if-stale can
  run from a worktree.

## SHA-256 before/after

| artifact | before | after |
|---|---|---|
| emulator-rt/guest/libNacMockVehicle.so | `81a6a32ad33f3898bb5f0ec12a5323832414496f73d577289fb088effc76616c` | `b6f781b528d0a23c5428629609bbeeec3d11ec40bc0bb87f3f02f033259986b4` |
| stock-overlay/helpers/libNacMockVehicle.so | `81a6a32a…6616c` (same file) | `b6f781b5…986b4` (synced by `sync_stock_helpers()`) |
| emulator-rt/images/rt.cpio.gz (this worktree, `NAC_RT_MINIMAL=1`) | climate-c image `d1c0279b…eac477` | `5b72745fbdee36a19649b1333274c9844688e51a695576a72e1a5ebc88128c0a` |
| emulator-rt/images/rt-stock.cpio.gz | `ba5526fe…8cce` | `ba5526febfbb64a31b8730382a426a170e0f30cc4f86d31915ad2647defa8cce` (unchanged) |

**Binary delta, honestly:** the old `.so` predated several source revisions,
not only SENSOR_RENAME. Strings present only in the new build include
`NAC_MOCK_VEHICLE_SENSOR_RENAME*`, `NAC_MOCK_VEHICLE_PEER_RELISTEN*`,
`NAC_MOCK_EXT_TEMP_RAW`, `NAC_MOCK_VEHICLE_EXT_TEMP`, master-owner tracking
(`g_master_owned`, `NAC_MOCK_VEHICLE_MASTER_OWNER`) and the
`/tmp/nac-mock-vehicle.pid` path. Every experiment knob defaults off (source
inspection: exact-match `"1"` grammar); the remaining changes are diagnostics
and the ext-temp source path the board has been testing against. This is the
source-of-truth behaviour, not a new change introduced here.

## Verification (all host-only)

1. Pre-fix staleness:
   * `python3 tools/prepare_rt.py --check` →
     `GUEST_LIB_STALE libNacMockVehicle.so: packed lib lacks marker (marker NAC_MOCK_VEHICLE_SENSOR_RENAME)`, exit **1**.
   * `sh emulator-rt/guest-src/build_mock_vehicle.sh --check` →
     `rebuilt=b6f781b5…` vs `tracked=81a6a32a…`, `DIFFERS`, exit **3**.
2. Rebuild: `sh emulator-rt/guest-src/build_mock_vehicle.sh` →
   `libNacMockVehicle built: … (46436 bytes)`;
   `strings … | grep SENSOR_RENAME` → `NAC_MOCK_VEHICLE_SENSOR_RENAME`,
   `…_SENSOR_RENAME_ARMED name=com.contiautomotive.sensor after_master=%s once=1`,
   `…_SENSOR_RENAME_INVALID value=%s default=0`.
3. Post-fix: `build_mock_vehicle.sh --check` → `IDENTICAL`, exit 0;
   `prepare_rt.py --check` → `guest libs: 5 checked, all fresh`, exit 0.
4. Full payload: `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` → exit 0,
   log `guest lib rebuilt (always): libNacMockVehicle.so`,
   `stock helper synced: libNacMockVehicle.so 46436 bytes`,
   `packed …/rt.cpio.gz: 49,788,865 bytes`.
   Extracted `nac/libNacMockVehicle.so` from the image →
   sha256 `b6f781b5…986b4` (identical to guest/helper) and the three
   `SENSOR_RENAME` strings above. **The image now carries the rebuilt lib.**

## Tests

* New `tests/test_b18_guest_lib_rebuild.py` → **14 tests OK**: pins the lib
  table (5 entries, mock vehicle `always=True`), the source-implemented
  markers and script existence, `--check` on a fresh tree (0) and with a
  hidden marker / missing lib (1), rebuild-if-stale decisions with a fake
  runner (always-only on fresh; stale rebuilt; missing marker after rebuild
  and a failing script both abort), the CLI dispatch order, and
  `build_mock_vehicle.sh --check` never writing the tracked lib.
* `tests/test_b8_det_forwarding.py tests/test_profile_mock_det.py` →
  **28 tests OK**.
* `tests/test_exttemp_run7.py tests/test_mock_vehicle_echo.py` →
  **35 tests OK** (2 pre-existing expected failures in that file).
* Known pre-existing failures on clean main, reproduced unchanged:
  `tests/test_nav_strace_prep.py` (1 of 40) and
  `tests/test_climate_entry_budget.py` (1 of 5,
  `test_r3_switch_rides_the_inline_line`). Neither touches prepare_rt or the
  mock vehicle build.

## Rerun line for climate variant (c)

Rebuild the payload in a worktree carrying this fix, then:

```sh
cd <b18-worktree> && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 \
  NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0 NAC_RT_MEM=1G NAC_RT_AFW_NATIVE=1 \
  NAC_PROFILE_DET=1 NAC_MOCK_VEHICLE_SENSOR_RENAME=1 NAC_MOCK_VEHICLE_VERBOSE=1 \
  sh tools/qemu_gate.sh python3 -u tools/climate_witness.py \
    --out /tmp/w5/climate-c-9 --secs 900 --luc-unit ovip-sys-veh-climate \
    --probe-mode none
```

Discriminator: `NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED name=com.contiautomotive.sensor
after_master=org.ovip.uifwk once=1` appears once the master owns `org.ovip.uifwk`
(previously count 0). The separate B17 `rc=127` wrapper/preload failure still
blocks the climate app itself, so the run can stay no-claim for climate
content even when (c) is live.

## Not claimed

* Nothing about the guest: no QEMU was started, no boot was made.
* No climate UI, ownership or frame claim; variant (c) live-ness is for the
  rerun to measure.
* `vehicle_tested=false`, `installable=false`.
