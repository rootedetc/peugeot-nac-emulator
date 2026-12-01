# B5 nav FDT — run 4 (restored SD image) — **outcome C** — 2026-12-01

`vehicle_tested=false`, `installable=false`.

Preconditions checked first, per the lead's host-state fix (`main 2430c1e`):
`python3 tools/check_rootfs_image.py` → `ROOTFS_IMAGE_OK
sha256=6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`.
Healthy boot, one attempt, no retry needed.

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 \
SIX_TILES=nav SIX_EVIDENCE=$PWD/evidence/nav-2026-12-01/f3-fdt-run4 \
NAC_RT_NAV_FDT=1 NAC_RT_NAV_CANARY=1 NAC_RT_PROFILE_PROVIDER=1 \
SIX_BOOT_RETRIES=2 NAC_RT_SMP=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

Boot was real this time (`console-final.log`):

```
NAC_RT_SERVICE_HOOK 44-nav-fdt-fixture.sh
NAC_FDT_FIXTURE_STAGED path=/media/datastore_rw/nav/navengine/emulator-fdt.txt bytes=1418 sha256=938369b8148da895053c78deb4656a2daa7a1d86cff4b7a499366240a291de70
SIX PREFLIGHT master_owned=yes after 9s (probes=1)
NAC_TILE_APP_LAUNCH tile=nav pid=3331 port=5557 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_TILE_APP_EXIT tile=nav rc=134 secs=83
NAC_TILE_APP_DIED tile=nav bus=com.ovip.NavigationApplicationService.INavigation
SIX RUN SUMMARY tile=nav boot_time_s=73.5 master_owned=True tile_click_queued=True
                 slt_msa_replies=20 app_launch=True stream_connected=True pixels=0
```

## Outcome: **C — the factory data tree parsed**

The discriminator is the app's own first lines. Counted over the whole console:

| marker | count |
|---|---|
| `CTextFactoryDataTree::Open : file … does not exist` (A) | **0** |
| `No device code! Gonna crash now!` (B) | **0** |
| `CTextFactoryDataTree` (any) | 0 |

NavKitApp got past device-info construction and stayed up long enough to reach the
D-Bus stage (block `SIX_NAV_NAVKIT_LIVE`):

```
NavKitApp version 0.0.290 Starting...
[N] RDSTMCService CRDSTMCService::CRDSTMCService
[N] RDSTMCServiceLinux CRDSTMCServiceLinux
[N] OVIP_DEVICE_INFORMATION COvipDeviceInformation::COvipDeviceInformation()
```

`COvipDeviceInformation` is the class owning the `CFDTDeviceInformation`
label→path pairs the fixture keys were recovered from. So the tree was found,
opened and parsed: **the placeholder fixture satisfies NavKit's device-code gate.**
That is a result for the *key paths and file shape only* — the values remain
labelled placeholders and are not vehicle data.

## Next diagnostic (what C leaves behind)

The device-code gate is cleared and the app now dies **later, on a missing
navigationcore service**. First launch, verbatim:

```
NAC_QT_NATIVE_INTERFACE_FALLBACK
terminate called after throwing an instance of 'std::runtime_error'
  what():  4 - org.freedesktop.DBus.Error.ServiceUnknown - The name
           org.genivi.navigationcore.MapMatchedPosition was not provided by any .service files
Aborted
```

- This is an **uncaught C++ exception at the D-Bus call
  `org.genivi.navigationcore.MapMatchedPosition` (methods `GetPosition`,
  `GetAddress`)** — not the old profile-dependency
  `std::__throw_bad_function_call`, and not a segfault in this launch.
- A **second** launch in the same boot (witness retry) instead reports
  `CRASH DETECTED with signal 11`, `bt#2..bt#39` all at
  `libNavKit.NDS.so()+0x38f8b2cc` with `Backtrace corrupt`. That backtrace is
  unusable (truncated at the 40-frame cap, middle frames pinned to one address),
  so the SIGSEGV site is **unresolved** and its relation to the first failure is
  unproven — recorded, not explained.

Two harness observations that matter for the next step:

1. **`/run/navkit` still does not exist** — `NO_NAVKIT_SOCKET`, and
   `ls /run/navkit` / `ls /tmp/navkit` → `No such file or directory`. The engine
   never creates its base folder.
2. **The provider hook never connects**: `hook_started=true` but
   `provider_ready=false, provider_requests=0`. The helper exists
   (`/tmp/nac/libNacProfileProvider.so`, 7920 bytes, 0755) yet the canary shows
   `NAC_CANARY_HELPER_RC 139` / `NAC_CANARY_EXEC_RC 139` with 0 output bytes and
   no `/tmp/nac-canary.sock` — the helper dies at startup. That is a separate
   helper defect, independent of NavKit. (It is also why the earlier
   `NAC_MOCK_PROFILE_PROVIDER_HOOK start=…` line proves only that the hook ran.)

Next observation: bring up a **`org.genivi.navigationcore.MapMatchedPosition`
provider** (and the rest of the navigationcore session set the app calls:
`Session`, `MapMatchedPosition`, `genivi.mapviewer.Session`) so the app's own
exception handling can proceed to the next call, and fix
`libNacProfileProvider.so`'s rc=139 so the `/run/navkit` question can be answered
at all.

## Housekeeping

Gate slot 1 released. No QEMU left by this lane.
