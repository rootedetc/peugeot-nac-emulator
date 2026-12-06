# Nav persistence observation run 2 — persistence up, `0x38f8b2cc` persists (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; the owner map transport image is attached `readonly=on`.
Branch `zeron/orch-spec-nav-persist`, worktree
`b7cbce/orch-spec-nav-persist`.

## Purpose and startup correction

The first observation (run 1) produced two `no-master` B8 stalls and no nav
click. This repeat uses the verified startup Variant A correction
(`NAC_RT_AEC_DEBUG=0`, `NAC_RT_AFW_NATIVE=1`, `NAC_MASTER_OWN_WAIT_SECS=180`)
so the nav fix itself can be observed. Master ownership succeeded on
attempt 1 (`SIX PREFLIGHT master_owned=yes after 9s`).

## Command

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_TILE_NAV_PERSIST_WAIT_SECS=60 \
SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/nav-persist-run2 \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
NAC_RT_OWNER_MAP=1 NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 \
NAC_RT_NAV_OPEN_SPY=1 NAC_RT_NAV_SPY_REGISTRY=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

## Observed — the ordering contract held

```
NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256=e15a08496603ad93e70f3839fbb9978bb5a5f7a855710a790684024d137fca8c
NAC_TILE_NAV_PERSIST already=persadm
NAC_TILE_NAV_PERSIST already=perscache
NAC_TILE_NAV_PERSIST ready=1 wait=0s pas_pid=640 cache_pid=644 name=org.genivi.persistence.admin order=before-navkit
NAC_TILE_NAV_PCL_SPY preload=/tmp/nac/libNacPclSpy.so
NAC_TILE_NAV_STACK launch=NavKitApp
NAC_TILE_NAV_STACK launch=GenKit
NAC_TILE_NAV_STACK ready=MapMatchedPosition
```

PCL also reported the real path:

```
NAC_PCL_SPY persIpcRegisterToPAS app=navkit rc=0 (0x0)
NAC_PCL_SPY pclInitLibrary app=navkit shutdown=3 rc=0 (0x0)
NAC_PCL_SPY persIpcRegisterToPAS app=genkit rc=0 (0x0)
NAC_PCL_SPY pclInitLibrary app=genkit shutdown=0 rc=0 (0x0)
CPersistence::CPersistence(): persistence library initialized
NAC_RCT_SEED units=... genkit navkit navapp
```

## Result — the crash is unchanged

`NavKitApp` still dies at the same instruction:

```
CRASH DETECTED with signal 11
  bt#0 NavKitApp() [0x6cfe0]
  bt#1 libc.so.6(__default_sa_restorer_v2+0) [0x34f9fdb0]
  bt#2 libNavKit.NDS.so() [0x38f8b2cc]
  ... bt#3..bt#39 all [0x38f8b2cc]
SIX_NAV_FDT 0 0 0 1   (outcome C)
NO_NAVKIT_SOCKET
```

So starting the stock persistence daemons + PAS/PCL, with the nav RCTs
seeded and the owner map staged read-only, **did not clear the
`0x38f8b2cc` null `IActiveUserProfileManager` handler**. The crash did not
move forward. This is a negative result for the "start the persistence
stack" branch of the REA verdict; it does not establish that the store
contract is satisfied by PCL.

## Harness defect found in this run (labelled, fixed after)

The run exposed a launcher regression in this branch: `nav_pers_start()` used
the global shell variable `bin`, clobbering the tile binary that `start_one()`
had resolved. The router therefore launched
`/usr/bin/ssw_pers_cache_svc` as the supposed nav app:

```
NAC_TILE_APP_LAUNCH tile=nav pid=4301 port=5757 bin=/usr/bin/ssw_pers_cache_svc
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
```

The `0x38f8b2cc` crash above is from **NavKitApp**, which was launched by
`start_nav_stack` before the tile app launch, so it is a valid observation of
the engine. The NavigationApp/open-frame leg is **no-claim**. The clobber is
fixed in the same branch (`nav_pers_start` now uses `nps_name`/`nps_bin`) and
pinned by `tests/test_nav_persistence.py::test_persistence_helper_does_not_clobber_the_callers_bin`.

## Safety / integrity

| item | value |
|---|---|
| SD rootfs sha256 | `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` (unchanged) |
| owner map image sha256 | `0de6edd2c3ed95b17b5d8c15d0d75d834abf70690b17fbfc8c8b9ef9a88460ca` (unchanged) |
| owner wrapper | `-drive file=...nac-owner-map-w4.ext4,...,readonly=on` |
| QEMU rootfs | `snapshot=on` (`tools/qemu_rt3.py`) |
| runtime cpio sha256 | `0a5b2d6a1cc8e2a49314006ed9994bb4426611f7c230ea9ab0108c9b90aac56f` |
| AFW init shim sha256 | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| QEMU left | none (gate slot 3 released) |

Evidence: `console-final.log`, `console-final-end.log`, `summary.json`,
`00-carousel.png/ppm`, `01-nav-died.png/ppm`, `01-nav-home.png/ppm`.

## Verdict

**No-claim** for the persistence-only path. The next verdict branch is the
labelled test-double `IConfidentialValueStore` (run 3), which binds a fixture
store through the shipped holder setter and tests whether the crash moves
forward. That is a diagnostic fixture, not the real workspace and not a
shipped-byte change.
