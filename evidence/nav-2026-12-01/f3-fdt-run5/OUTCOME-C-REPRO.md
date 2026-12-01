# B5 nav FDT — run 5 (outcome C reproduced on a second boot) — 2026-12-01

`vehicle_tested=false`, `installable=false`.

Run on `main af36db5` (witness default 3 boot retries) after merging it. Preflight:
`python3 tools/check_rootfs_image.py` → `ROOTFS_IMAGE_OK
sha256=6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`.

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 \
SIX_TILES=nav SIX_EVIDENCE=$PWD/evidence/nav-2026-12-01/f3-fdt-run5 \
NAC_RT_NAV_FDT=1 NAC_RT_NAV_CANARY=1 NAC_RT_PROFILE_PROVIDER=1 \
NAC_RT_SMP=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

`SIX_BOOT_RETRIES` was left at the new default (3); **no retry was needed** — the
master was owned on the first attempt.

## Outcome C — reproduced, same mechanism as run 4

| check | run 4 | run 5 |
|---|---|---|
| `NAC_FDT_FIXTURE_STAGED` | bytes=1418 sha256=938369b8… | bytes=1418 sha256=938369b8… |
| A `does not exist` markers | 0 | **0** |
| B `No device code! Gonna crash now!` | 0 | **0** |
| `COvipDeviceInformation::COvipDeviceInformation()` | reached | **reached** |
| master owned | 9 s | 9 s |
| `NAC_TILE_APP_LAUNCH` | yes | yes |
| `NAC_TILE_APP_EXIT` | rc=134 | **rc=134 (87 s)** |
| next failure | `MapMatchedPosition` ServiceUnknown | **identical, verbatim** |
| `/run/navkit` | absent | **absent (`NO_NAVKIT_SOCKET`)** |
| provider | hook_started=true, ready=false | **identical** |

Verbatim (`console-final.log`):

```
NAC_FDT_FIXTURE_STAGED path=/media/datastore_rw/nav/navengine/emulator-fdt.txt bytes=1418 sha256=938369b8148da895053c78deb4656a2daa7a1d86cff4b7a499366240a291de70
[N] OVIP_DEVICE_INFORMATION COvipDeviceInformation::COvipDeviceInformation()
terminate called after throwing an instance of 'std::runtime_error'
  what():  4 - org.freedesktop.DBus.Error.ServiceUnknown - The name
           org.genivi.navigationcore.MapMatchedPosition was not provided by any .service files
NAC_TILE_APP_EXIT tile=nav rc=134 secs=87
```

So the result is **deterministic across two healthy boots**, not a lucky attempt:
the placeholder factory-data-tree fixture clears NavKit's device-code gate, and
the app then dies on a missing `navigationcore.MapMatchedPosition` provider.

## Still open (unchanged from run 4, now confirmed twice)

1. `/run/navkit` never appears, so `libNacProfileProvider.so` has nothing to bind.
2. The provider helper dies at startup (`NAC_CANARY_HELPER_RC 139`), so
   `provider_ready=false, provider_requests=0` — a separate helper defect.
3. A later witness relaunch in the same boot reports `CRASH DETECTED with signal 11`
   with a corrupt 40-frame backtrace (`bt#2..bt#39` all at
   `libNavKit.NDS.so()+0x38f8b2cc`); its relation to the runtime_error is
   **unresolved** and recorded as such.

Next: provide `org.genivi.navigationcore.MapMatchedPosition` (plus `Session` and
`genivi.mapviewer.Session`) so the app can proceed past its own exception, and fix
the provider helper's rc=139.

## Housekeeping

Gate slot 1 released (rc=1 is the witness's PASS threshold: no frame, expected
while the app crashes). No QEMU left by this lane.
