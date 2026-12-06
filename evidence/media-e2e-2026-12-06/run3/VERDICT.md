# Media tile E2E — run3 (2026-12-06) — NO-CLAIM (filter named; SOURCES inert)

**Scope:** dedicated Media-tile acceptance on startup variant A, light guest
under contention. `vehicle_tested=false`, `installable=false`.

**Environment (gated, slot 1):** owner Mac (24 GiB / 10 cores), QEMU 11.1.4,
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`, `NAC_RT_STREAM_PARK=0`,
`NAC_RT_MEM=512M`, `NAC_RT_SMP=1`, `NAC_RT_AFW_NATIVE=1`,
`NAC_MASTER_OWN_WAIT_SECS=180`, `NAC_RT_STATUSLINE_FORCE=0`,
`NAC_RT_CRASH_PRELOAD=1`, `NAC_RT_AEC_DEBUG=0`, `NAC_RT_DBUS_TRACE=0`,
`NAC_TILE_MMS_MODE=mock NAC_MMS_MOCK_DEVICE=jukebox`,
`NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1`,
`NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1`,
`SIX_TILES=media SIX_HOME_TRACE=1 SIX_MEDIA_CAPTURE=1`,
`SIX_MEDIA_CAPTURE_SETTLE=20`, `SIX_MEDIA_SOURCES=1`,
`SIX_BOOT_RETRIES=0`.

Rebuilt runtime: `libNacAfwInit.so` sha256
`d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`,
`rt.cpio.gz` sha256
`e41931bde6fa094b6e43e18dfa61822668e29ff7d1f38a82f08d51de457f3875`.

## Proven

1. Variant A baseline: `master_owned=yes` probe 1, `boot_time_s=106.7`.
2. Real Media frame, `open=true`: `01-media-open.png` 1920x720, 10712 px,
   `NAC_RT_BRIDGE_LOADED`, `NAC_RT_GLDIAG`, stream connected. The narrow
   stat spy (`NAC_STAT_SPY_MEDIA`) no longer evicts the bridge marker.
3. Fixture staged at the real reader path:
   `NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7
   sha256=3d22fde61c7fb8296ff3852485300b3d2c1495f9d70a89a4a9313b3c4b3528f8`.

## Discriminator — SSW is the vetoing filter, and the frame bytes were wrong

The observation-only per-filter log (`NAC_HOME_FILTER_LOG`, no extra
dispatch) shows the chain stopping at the SSW filter for the vehicle frame
`{00,01,00,24,01}`:

```
NAC_HOME_VUC SHIM=1 frame=0001002401 method=commandReceived cm=0xb44a4c real=1
NAC_HOME_TRACE trigger_command self=0xb44a4c bytes=00010024 hks=1 real=1
NAC_HOME_FILTER name=faceplate ret=1 line=0000000f,00000000,00000024,00000005,00000000,...
NAC_HOME_FILTER name=ssw ret=0 line=0000000f,00000000,00000024,00000005,00000000,...
NAC_HOME_FILTER_STATE where=ssw_after self=0xb44a68 +4=1 +8=0 +c=36
NAC_HOME_TRACE filter_ret cmd=36 flag=1 ret=0
```

The shipped getters pin the line fields: `SInputLine::getHnetFlux` @
`libHmiCommon.so` `0x3758a8d8` reads `[line+8]` = `0x24`, and
`getPressType` @ `0x3758a920` reads `[line+0xc]` = `5`. The SSW filter
therefore needs `(type=1, hnetFlux=0x24, pressType=5)`, but
`triggerCommand` loads it from InputCommand bytes[1..3] (`0x37771430`), so
the run2/run3 frame `{00,01,00,24,01}` produced `(1,0,0x24)` — mismatched on
both compared fields. The B1–B2 verdict's faithful frame
`{0f,01,24,05,01}` supplies `(1,0x24,5)` and is the next test.

No counted show: `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1`
(`home_proof=host-focus-only (rejected)`, candidate 36 then 32). No HMI exit
139 and no `NAC_RT_CRASH` line.

## Discriminator — SOURCES click did not redraw the app

`SIX_MEDIA_SOURCES` queued the click at (1420,672) after the settled frame;
`01-media-sources.png` is byte-identical to the open frame
(`8190431b669e33884ace6bac7270de4922280f988e42931649767f6abd0cb034`, stream
sequence unchanged), and the stat spy still logged **no** `/var/lib/mms`
open and no `ListDevices` call (`provider_calls: []`). The CAS DB is still
not opened, and the app did not react to this click. This is a click
delivery/target question, not a fixture question (the fixture marker and
sha are present).

## Next single observations (not blind retries)

1. HOME: rebuild the shim with the corrected frame `{0f,01,24,05,01}` and
   expect `NAC_HOME_FILTER name=ssw ret=1`, then the audio/display-context/
   steering filters; accept only on a strictly larger counted carousel
   `requestShow`.
2. Media data: prove the app receives a click at all (its own input trace or
   a known-working app target), then select the source row; the CAS open and
   rows follow from the already-staged fixture.

`vehicle_tested=false`; `installable=false`.
