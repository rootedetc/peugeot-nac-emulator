# orch-app-nav run1 — dedicated nav acceptance: NO-CLAIM

**Date:** 2026-12-06 · **Branch:** `zeron/orch-app-nav` (base `fe78908`, run at
`e67869d`) · **Gate:** slot 3, ports 5755–5761, one boot, released.
**Guest:** `NAC_RT_MEM=512M NAC_RT_SMP=1`, startup variant A
(`NAC_RT_AFW_NATIVE=1`, rebuilt shim
`d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`).
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. Rootfs `sha256
6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
unchanged; QEMU `snapshot=on`; map image mounted read-only.

## Verdict

**NO-CLAIM for the nav tile end-to-end target** (`open=false`, `pixels=0`,
`home=false`, no counted stock HOME). The run proves the targeted persistence
change reaches the shipped stack, but it does **not** produce a nav frame,
realistic map data on screen, or a HOME return.

## What the one boot proved (observed)

| Fact | Evidence in `console-final.log` |
|---|---|
| Startup variant A owned the master on attempt 1 | `NAC_MASTER_WAIT owned=1 wait=9s attempt=1`; `NAC_AFW_INIT_END trigger=constructor libs=8` |
| Real carousel frame before the nav click | `00-carousel.png`, 466,755 non-black pixels, 1920×720 |
| Real persistence daemons started before the HMI | lines 472–474 `NAC_RT_PERSIST_START persadm/perscache`, `NAC_RT_PROFILE_STARTED`; line 480 RCT seed includes `genkit navkit navapp` |
| Owner map staged read-only | line 1611 `NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256=e15a0849…` |
| FDT fixture parsed (outcome C) | `SIX_NAV_FDT` = `0 0 0 1` + `COvipDeviceInformation` |
| NavKit + GenKit launched, navcore provider ready | lines 1671–1677; `NAC_NAVCORE_NAME_OWNED` for all six names; `NAC_NAVCORE_CALL Session.CreateSession` / `MapMatchedPosition.GetPosition` / `GetAddress` |
| **New:** GenKit's own PCL initialized | line 3085 `CPersistence::CPersistence(): persistence library initialized`; paths for `Fuel/…`, `EMI/…`, `Parking/…` created (previously `unable to initialize persistence library`, error −32) |
| Remaining GenKit persistence reads are missing-value errors, not init failure | `Error -37` / `Error -7` for undeclared/empty keys at lines 3091–3105; this is the first boot where init itself succeeded |

## What still blocks (observed)

1. **NavKitApp is unchanged at the same fault.** `SIX_NAV_NAVKIT_LIVE` shows
   `CRASH DETECTED with signal 11`, `bt#2…bt#39 libNavKit.NDS.so()
   [0x38f8b2cc]` (lines 3017+). The 40-frame backtrace is still corrupt.
2. **NavigationApp never reaches bus ownership.** `NAC_TILE_APP_LAUNCH tile=nav`
   (line 2068), then `NAC_TILE_APP_EXIT tile=nav rc=139 secs=121` (line 2282)
   and `NAC_TILE_APP_DIED` (line 2283). Its log shows the stock calls
   `Session.CreateSession` → `mapviewer.Session.CreateSession` →
   `safetylocation.GetSafetyLocationInfo` → `TrafficIncidents.AddFeedInformationListener` →
   `sensorserver.setSignals` → `mapdataaccess.GetMapData` →
   `MapMatchedPosition.GetPosition/GetAddress`, then `Segmentation fault`
   (lines ~2325–2338). It dies before `INavigation` is owned.
3. **No reflection endpoint and no provider request.** `NO_NAVKIT_SOCKET`;
   `/run/navkit` and `/tmp/navkit` do not exist (lines 2988–2991). The
   `42-nav-profile-provider.sh` hook only logs its start (113-byte log); it
   never binds or serves a request because the endpoint directory never exists.
4. **No NDS dataset open happened.** `SIX_NAV_SPY` contains only
   `NAV_SPY_LOAD pid=…` lines (144-byte log); there is no `NAV_SPY_OPEN` or
   `NAV_SPY_ROOT` for `/media/nav/map/ROOT.NDS`. The crash precedes the map
   open, consistent with the W47 profile-holder verdict.
5. **No app frame and no HOME attempt.** The nav stream carried the unchanged
   carousel frame; `connected_frame=false`, `frame=null`, `pixels=0`. The
   witness never reached its HOME stage, so `home_show_baseline`/`count` are
   null. `01-nav-died.png` and `01-nav-home.png` are the carousel frame, not a
   nav screen.

## Next discriminator (one targeted observation, not a retry)

The persistence change is not sufficient by itself. The decisive unresolved
fact is **which `IConfidentialValueStore` is bound inside NavKitApp and whether
`CActiveUserProfileManager` registers the holder before `CLocationStorage` is
constructed** (W47: holder `0x3ab47344+4`, constructor `0x38f8b22c`, fault
`0x38f8b2cc`).

Run one boot with a diagnostic that, inside **NavKitApp**:

1. logs `pclInitLibrary` rc and the `pclKeyWriteData`/`pclKeyGetSize` rc for the
   wrapper's key(s) (`DeviceSpecificAESKey`, and the
   `ERG_OIP_SECURITY_CRYPTOKEY` value used by
   `libpcl-keystore-plugin.so.2.0.2`), and
2. reads the holder word `[0x3ab47344+4]` immediately before/after the
   `CActiveUserProfileManager` construction.

If the holder is still null, the next change is the **labelled test-double**
`IConfidentialValueStore` through the same adaptation/reflection path (W47
§7.2), not another persistence-daemon retry. If the holder is non-null, the
next expected diagnostics are `ROOT.NDS`/NDS opens and then a real
NavigationApp frame; only after that can the counted stock HOME stage run.

## Files

`console-final.log`, `console-final-end.log`, `witness.log`, `summary.json`,
`00-carousel.png`, `01-nav-died.png`, `01-nav-home.png`, `zz-final.png`,
`run-env.json`, `checksums.sha256`. All four committed PNGs are the same
carousel frame (same SHA-256 in `checksums.sha256`); none is a nav frame. The
`.ppm` working frames are gitignored and not committed; `summary.json` names
their runtime paths, and the committed PNGs are the reviewable copies.
