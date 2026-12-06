# Media tile E2E — run2 (2026-12-06) — NO-CLAIM (two measured discriminators)

**Scope:** dedicated Media-tile acceptance on startup variant A, light guest
under contention, after the run1 forwarding gap was fixed.
`vehicle_tested=false`, `installable=false`.

**Environment (gated, slot 1):** owner Mac (24 GiB / 10 cores), QEMU 11.1.4,
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`, `NAC_RT_STREAM_PARK=0`,
`NAC_RT_MEM=512M`, `NAC_RT_SMP=1`, `NAC_RT_AFW_NATIVE=1`,
`NAC_MASTER_OWN_WAIT_SECS=180`, `NAC_RT_STATUSLINE_FORCE=0`,
`NAC_RT_CRASH_PRELOAD=1`, `NAC_RT_AEC_DEBUG=0`, `NAC_RT_DBUS_TRACE=0`,
`NAC_TILE_MMS_MODE=mock NAC_MMS_MOCK_DEVICE=jukebox`,
`NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1`,
`NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_VUC=1`,
`SIX_TILES=media SIX_HOME_TRACE=1 SIX_MEDIA_CAPTURE=1`,
`SIX_MEDIA_CAPTURE_SETTLE=20`, `SIX_BOOT_RETRIES=0`.

Rebuilt runtime: `libNacAfwInit.so` sha256
`d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`
(variant A pin), `rt.cpio.gz` sha256
`3fe5c38323ddeadf7edd7b4d248d85dfaac47264f82d1bc26a3eb98a84bf4e36`.

## What was proven

1. **Variant A baseline again:** `master_owned=yes`, preflight probe 1,
   `boot_time_s=101.4`, carousel captured.
2. **CAS fixture reached the guest at the real path.** Host knobs verified in
   the guest (`NAC_DIAG_EXPORT_OK_NAC_TILE_MEDIA_CAS=1`,
   `..._NAC_TILE_STAT_SPY=1`, `..._NAC_MMS_MOCK_DEVICE=jukebox`), then:
   `NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7
   sha256=3d22fde61c7fb8296ff3852485300b3d2c1495f9d70a89a4a9313b3c4b3528f8`
   and `NAC_TILE_STAT_SPY_PRELOAD`.
3. **Real Media frame again:** `01-media-open.png`, 1920x720, stream=media,
   10712 non-black pixels, `NAC_RT_GLDIAG swap#`, stream connected.

## Discriminator 1 — the CAS DB is not opened at launch

The stat spy (preloaded into the shipped MediaApp) logged **only** PCS/RCT
resource-table stats, never the CAS file:

```
NAC_STAT_SPY __xstat path=/Data/mnt-wt/ovip-sys-media-app/resource-table-cfg.itz
NAC_STAT_SPY __xstat path=/Data/mnt-rd/ovip-sys-media-app/resource-table-cfg.itz
...
```

No `NAC_STAT_SPY open path=/var/lib/mms/...`, and the D-Bus provider recorded
zero calls (`provider_calls: []`, `list_devices: false`) despite
`NAC_MMS_PROVIDER_READY`. The post-settle frame is byte-identical to the open
frame (`8d5eea8a...` both), so no rows rendered. Consistent with the static
no-claim: `MMSCasController::openDb` has no in-image caller; the open trigger
is likely the SOURCES/source-selection path, not launch.

The witness reported `open=false` in this run for a **different** reason: the
stat spy's RCT polling flooded the app log, and the bounded `tail -12` of the
SIX_LOG block evicted `NAC_RT_BRIDGE_LOADED` (it is not in the captured tail;
`NAC_RT_GLDIAG`/stream connected are). This is an evidence-collection bug, not
a lost frame; the media frame is real. Fixed for the next run with a narrow
spy mode (`NAC_STAT_SPY_MEDIA`: log only `/var/lib/mms`).

## Discriminator 2 — the vehicle frame reaches the filtered path but one filter vetoes

`NAC_HOME_VUC=1` delivered the stock vehicle frame through the same
`CommandManager::commandReceived` entry the shipped `CommandReader` calls:

```
NAC_HOME_VUC SHIM=1 frame=0001002401 method=commandReceived cm=0xedb9f4 real=1
NAC_HOME_TRACE trigger_command self=0xedb9f4 bytes=00010024 hks=1 real=1
NAC_HOME_TRACE filter_ret cmd=36 flag=1 ret=0
```

The SSW filter is now loaded by the shipped `triggerCommand` from bytes[1..3]
`(1,0,0x24)`, i.e. the registered carousel line's flux/press values, and the
dispatch has `flag=1`. `triggerFilters` still returns 0, so at least one of
the other four shipped filters (faceplate / audio / display-context /
steering-wheel-type) vetoes this press. No `NAC_HOME_TRACE carousel_cmd`
followed, no counted `requestShow` delta (`SIX_HMI_BASE_COUNT=1` →
`SIX_HMI_HOME_COUNT=1`), and the home frame is the host-focus HMI frame
(`home_proof=host-focus-only (rejected)`). No HMI exit 139 and no
`NAC_RT_CRASH` line occurred.

## Next discriminating run (not a blind retry)

1. **HOME:** add observation-only per-filter logging
   (`NAC_HOME_FILTER_LOG=1`) to the five `acceptInput` wrappers, so one press
   prints each filter's return and line words without the probe's extra
   dispatches. The first `ret=0` names the vetoing filter and its expected
   state.
2. **Media data:** keep the staged fixture and narrow stat spy, then click the
   shipped **SOURCES** control and capture the resulting frame. That answers
   whether the app calls `Manager.ListDevices` and whether it opens
   `/var/lib/mms/jukebox.db`. A source-row selection is the next step after
   the source list is observed.
3. Accept only if: the fixture READY + a shipped-reader open of
   `/var/lib/mms/jukebox.db`, rows visible in a reviewed shipped-UI frame, and
   a strictly larger counted carousel `requestShow` total after the press.

`vehicle_tested=false`; `installable=false`.
