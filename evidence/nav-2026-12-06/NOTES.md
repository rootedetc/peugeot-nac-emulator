# B5 nav FDT — 2026-12-06 run 1 (slot 1) — **outcome C**, data-only provider engaged

`vehicle_tested=false`, `installable=false`. No shipped byte modified; QEMU
`snapshot=on`; one gate slot, released.

```
host_class=owner-mac qemu=11.1.4
slot=1  (NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1, ports 5555–5561)
worktree=/Users/marko/.local/share/opencode/worktree/b7cbce/orch-nav-fdt
branch=zeron/orch-nav-fdt
```

Exact command:

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
SIX_TILES=nav SIX_BOOT_RETRIES=2 SIX_DIAG=1 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/orch-nav-fdt-run1 \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Preconditions: `sh tools/check_host.sh` → `HOST CHECKS PASS` (747 tests OK,
`ROOTFS_IMAGE_OK sha256=6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`);
guest runtime rebuilt (`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, payload
49,678,785 B); entry line 283 B (cap 1015).

## Attempt 1 — no-claim (B8 master stall), not a nav result

`evidence/nav-2026-12-06/orch-nav-fdt-run1/` (`summary.json`: `tag=no-master`):

```
SIX PREFLIGHT DEADLINE after 120s (probes=10, no OWNED); no click, no-claim
SIX RUN SUMMARY tile=nav boot_time_s=166.6 master_owned=False ... app_launch=False
```

The FDT hook still staged the fixture in this boot
(`NAC_FDT_FIXTURE_STAGED ... bytes=1418 sha256=938369b8…`), but no tile was
started, so nothing about NavKit is observable here. Labelled retry (attempt 2,
same gated run) per the witness's documented B8 retry:

```
SIX_BOOT_RETRY reason=no_master attempt=2 first=…/orch-nav-fdt-run1
```

## Attempt 2 — usable boot: **outcome C**

`evidence/nav-2026-12-06/orch-nav-fdt-run1-attempt2/`,
`console-final.log` / `console-final-end.log`.

Boot: master owned in 8 s (`SIX PREFLIGHT master_owned=yes after 8s
(probes=1)`), carousel frame 466,755 non-black px, `bridge_loaded=true`.

Fixture staging (verbatim):

```
NAC_FDT_FIXTURE_STAGED path=/media/datastore_rw/nav/navengine/emulator-fdt.txt bytes=1418 sha256=938369b8148da895053c78deb4656a2daa7a1d86cff4b7a499366240a291de70
```

Classification counts over the **whole** `navkit.log` (`SIX_NAV_FDT`, added in
`5647ac2`; order = `CTextFactoryDataTree`, `does not exist`, `No device code`,
`OVIP_DEVICE_INFORMATION`):

```
SIX_NAV_FDT
0
0
0
1
[N] OVIP_DEVICE_INFORMATION COvipDeviceInformation::COvipDeviceInformation()
SIX_NAV_FDT_END
```

| outcome | marker | count |
|---|---|---|
| A (staging/path wrong) | `CTextFactoryDataTree` / `does not exist` | **0 / 0** |
| B (found, key did not bind) | `No device code` | **0** |
| C (tree parsed) | `COvipDeviceInformation::COvipDeviceInformation()` | **1** |

So **C** again — third independent healthy-boot reproduction (2026-12-01 runs
4/5 were the first two, `evidence/nav-2026-12-01/`). The placeholder fixture
satisfies NavKit's device-code gate; values remain labelled placeholders.

## Provider leg — MapMatchedPosition supplied **data-only** at the real interface

`NAC_RT_NAVCORE_MOCK=1` started the in-tree guest provider
(`emulator-rt/guest-src/nac_navcore_mock.c`, hook
`emulator-rt/guest/services.d/41-navcore-mock.sh`; no pixels, no map tiles).
It owned all six names and answered the app's calls:

```
NAC_NAVCORE_NAME_OWNED name=org.genivi.navigationcore.Session rc=1
NAC_NAVCORE_NAME_OWNED name=org.genivi.navigationcore.MapMatchedPosition rc=1
NAC_NAVCORE_NAME_OWNED name=org.genivi.navigationcore.Guidance rc=1
NAC_NAVCORE_NAME_OWNED name=org.genivi.navigationcore.Configuration rc=1
NAC_NAVCORE_NAME_OWNED name=org.genivi.navigationcore.Routing rc=1
NAC_NAVCORE_NAME_OWNED name=org.genivi.navigationcore.LocationInput rc=1
NAC_NAVCORE_MOCK_READY paths=6 trace=1
NAC_NAVCORE_CALL iface=org.genivi.navigationcore.Session member=CreateSession sender=:1.213
NAC_NAVCORE_SESSION handle=1
NAC_NAVCORE_CALL iface=org.genivi.navigationcore.MapMatchedPosition member=GetPosition sender=:1.213
NAC_NAVCORE_CALL iface=org.genivi.navigationcore.MapMatchedPosition member=GetAddress sender=:1.213
```

Effect on the failure stage (the point of this leg):

| boot | MapMatchedPosition | first failure |
|---|---|---|
| 2026-12-01 run4/5 (no mock) | `ServiceUnknown`, rc=134 | uncaught C++ `runtime_error`: `The name org.genivi.navigationcore.MapMatchedPosition was not provided by any .service files` |
| this run (mock on) | owned, calls answered | **no** `ServiceUnknown` / `terminate called` / `was not provided` anywhere in the console (0/0/0); rc=**139** in shipped NDS |

Verbatim (app log dump, `SIX_NAV_NAVKIT_LIVE`):

```
[N] OVIP_DEVICE_INFORMATION COvipDeviceInformation::COvipDeviceInformation()
==============================| NavKitApp Press Ctrl-C or 'Q' to quit
CRASH DETECTED with signal 11
Backtrace corrupt (40 frames reported). Truncating to 40 frames
  bt#0 NavKitApp() [0x6cfe0]
  bt#1 libc.so.6(__default_sa_restorer_v2+0) [0x34f9fdb0]
  bt#2 libNavKit.NDS.so() [0x38f8b2cc]
  ...  (bt#2–bt#39 all printed at one address: unusable)
```

App lifecycle / real-interface facts:

```
NAC_TILE_NAV_STACK ready=MapMatchedPosition
NAC_TILE_APP_LAUNCH tile=nav pid=3605 port=5557 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_RT_BRIDGE_LOADED
NAC_RT_STREAM_CONNECTED=10.0.2.2:5557
NAC_RT_PBUFFER_CREATED=1920x720 screen=0
NAC_TILE_APP_EXIT tile=nav rc=139 secs=111
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
NO_NAVKIT_SOCKET / ls: /run/navkit: No such file or directory
```

**Verdict:** the missing `org.genivi.navigationcore.MapMatchedPosition` provider
*can* be supplied data-only at the real D-Bus interface, and the already-merged
minimal provider does it — the app now gets past the name/service gate and
creates its EGL surface. No new provider code was needed. The next failure is
inside the shipped `libNavKit.NDS.so`, not in provider land.

## What remains unowned (next dependency, from the same boot)

The app calls these names; the `ListNames` dump in the same boot contains none
of them (dump not truncated: 15 matched names, `head -30`):

```
NAC_DBUS_CALL svc=org.genivi.mapviewer.Session ... method=CreateSession
NAC_DBUS_CALL svc=com.tomtom.mapdataaccess.MapDataAccessControl ... method=GetMapData
NAC_DBUS_CALL svc=com.tomtom.mapdataaccess.MapDataAccessControl ... method=GetMapAttributes
NAC_DBUS_CALL svc=com.tomtom.safetylocationinfo.SafetyLocationInfoControl ... method=GetSafetyLocationInfo
```

`com.tomtom.mapdataaccess.MapDataAccessControl` is the map-dataset proxy
(GenKit-owned on the car, backed by the NDS map dataset). The lane's `PSA.NKS`
is a 16 KB placeholder and the official update tar ships no NDS dataset
(`GOALS.md` D7), so this is a **dataset** gap, not another provider signature to
invent: answering `GetMapData` with manufactured tiles would be fake map data.

## No-claim legs (explicit)

- **Crash attribution is NO-CLAIM.** The backtrace is corrupt (40 frames, 38 at
  one address), so this run does not prove the SIGSEGV is caused by the unowned
  `MapDataAccessControl`/`mapviewer.Session` rather than by the data-only
  `GetAddress` empty-map reply or by NDS init. The *stage* moved (service gate →
  shipped NDS), which is proven; the exact faulting statement is not.
- **`/run/navkit` still never appears**, so the separate profile-provider
  question (rc=139 helper, `SIX_NAV_ACCEPTANCE` block; that helper was **not**
  enabled in this run) is untouched and remains open.
- **No nav frame**: `pixels=0`; the app died before owning
  `com.ovip.NavigationApplicationService.INavigation`, so no `open=true`.

## Next discriminating observation

1. **Offline (no slot):** RE the `GetMapData`/`GetMapAttributes` call sites in
   the shipped client (sha256 + addresses, as the RE rule requires) to decide
   whether a `ServiceUnknown` reply can null-deref the NDS init path. If yes,
   substitute a labelled failure answer — not map data — and see whether the
   app survives the call (still a dataset gap, but a named one).
2. **Runtime (needs a slot):** gate the nav launch on name ownership of the
   full observed set, not just `navigationcore.MapMatchedPosition`. Authored
   offline as opt-in `NAC_RT_NAV_STACK_ALL=1` (`81b3e95`): before starting
   NavigationApp it waits for `org.genivi.mapviewer.Session` and
   `com.tomtom.mapdataaccess.MapDataAccessControl` with
   `NAC_RT_NAV_WAIT_SECS`, and prints `NAC_TILE_NAV_EXTRA ready=<name>` /
   `timeout=<name>` so a name GenKit never owns is visible. Default off, so no
   other lane's launch timing changes; **not yet booted**. If the app still
   SIGSEGVs with those names owned, the crash is dataset/NDS-internal; if it
   proceeds, the mapdata service was the gate. Either outcome names the D7
   remainder without inventing map data.

   Exact next-run command (needs one slot; rebuild is required first because
   `nac-tile-apps.sh` changed — `tools/check_host.sh` fails closed on a stale
   payload):

   ```
   NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
   NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
   SIX_TILES=nav SIX_BOOT_RETRIES=2 SIX_DIAG=1 \
   SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/orch-nav-fdt-run2 \
   NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
   NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 \
   sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
   ```

## Harness notes

- `SIX_NAV_ACCEPTANCE` in `summary.json` is the **profile-provider** acceptance
  (`NAC_PROFILE_PROVIDER_READY` / `NAC_MOCK_PROFILE_PROVIDER_HOOK`); it reports
  `hook_started=false` because that helper was deliberately not enabled. It does
  not describe the navcore mock, which did start (markers above).
- The witness error list repeats `Segmentation fault` ~120× for one crash: it
  re-scans a growing console window each poll. Cosmetic in the summary; the
  console has 3 occurrences / one `NAC_TILE_APP_LAUNCH`.

## Teardown

No QEMU from this lane and no `/tmp/nac-qemu-gate.lock.slot1` on exit (checked
after the run). Two QEMUs from other lanes were observed during/after the
window: `orch-climate` (pid 75281, started 12:05:42) and `orch-carplay-init`
(pid 87713, started 12:13:11); they are not this lane's, my run never exceeded
two concurrent guests including them, and slot 1 is released.
