# Media tile E2E — run1 (2026-12-06) — NO-CLAIM

**Scope:** dedicated Media-tile acceptance on startup variant A, light guest
under contention. `vehicle_tested=false`, `installable=false`.

**Environment (gated, slot 1):** owner Mac (24 GiB / 10 cores), QEMU 11.1.4,
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`, `NAC_RT_STREAM_PARK=0`,
`NAC_RT_MEM=512M`, `NAC_RT_SMP=1`, `NAC_RT_AFW_NATIVE=1`,
`NAC_MASTER_OWN_WAIT_SECS=180`, `NAC_RT_STATUSLINE_FORCE=0`,
`NAC_RT_CRASH_PRELOAD=1`, `NAC_RT_AEC_DEBUG=0`, `NAC_RT_DBUS_TRACE=0`,
`NAC_TILE_MMS_MODE=mock`, `NAC_TILE_MEDIA_CAS=1` (intended),
`NAC_TILE_STAT_SPY=1` (intended), `NAC_HOME_TRACE=1`,
`NAC_HOME_SSW=1,0x24,5`, `SIX_TILES=media`, `SIX_HOME_TRACE=1`,
`SIX_MEDIA_CAPTURE=1`, `SIX_BOOT_RETRIES=0`.

Rebuilt runtime: `libNacAfwInit.so` sha256
`d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`
(exact startup variant A pin), `rt.cpio.gz` sha256
`c3ec6eb7234743973e509e4a64c645ff0bd28d1e9053485717a089cfff230111`.

## What was proven

1. **Startup variant A baseline reproduced under 512M/SMP1.** One boot,
   `master_owned=yes` on preflight probe 1, `NAC_TILE_HK_ENABLE reply=ok`,
   carousel frame captured. `SIX RUN SUMMARY boot_time_s=93.5`.
2. **Real Media open frame.** `01-media-open.png` (1920x720, stream=media,
   10712 non-black pixels, `NAC_RT_BRIDGE_LOADED`, `NAC_RT_GLDIAG swap#`,
   `NAC_RT_STREAM_CONNECTED`), frame RGB sha256
   `05c1873bb814d43beb70f4b544ad3d722d27f7403722fdfafa1d20db2f86a0bf`.
   The shipped MediaApp screen is the empty library/player shell
   (`Sort: Artist`, `List`, `SOURCES`) — no track rows.

## Why the data target is a no-claim

The host switches never reached the guest: `NAC_TILE_MEDIA_CAS` and
`NAC_TILE_STAT_SPY` are absent from `tools/qemu_rt3.py`'s forwarding lists
(only `NAC_TILE_MMS_MODE` was added previously). The guest console shows:

```
NAC_MEDIA_CAS_FIXTURE_OFF switch=unset
NAC_MMS_PROVIDER_ENV mode=mock alias=unset diagenv=present
NAC_MMS_PROVIDER_READY name=com.contiautomotive.Multimedia secs=0
```

`NAC_MMS_MOCK_DEVICE` was not forwarded either (the mock advertised its
default), and no `NAC_MEDIA_CAS_FIXTURE_READY`, `NAC_TILE_STAT_SPY_PRELOAD`,
`NAC_STAT_SPY open path=/var/lib/mms/...`, or `NAC_MMS_MOCK_CALL` line exists.
The fixture itself was built and packed correctly
(`NAC_MEDIA_CAS_FIXTURE_PACKED rows=7 sha256=32e97350cf3594f44cd472f383177b4dbedaf69cffb237cd889b7b8fd056f92d`),
so this is a forwarding gap, not a fixture failure. The post-open frame is
byte-identical to the first frame (same RGB sha256), so no rows rendered.

## Why the counted HOME target is a no-claim

The stock broker command was acknowledged (`NAC_TILE_HOME_CMD sent=1
command=36 reply=ok`, then candidate 32), but `triggerFilters` rejected it.
The trace pins the mechanism:

```
NAC_HOME_TRACE trigger_command self=0x3c9b8c bytes=00000024 hks=1 real=1
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_TRACE filter_ret cmd=36 flag=0 ret=0
```

`CommandManager::triggerCommand` reloads the shipped `SSWFilter` from
InputCommand bytes[1..3] before filtering (`setSSWInput(cm+0x1c, b1, b2, b3)`
at `0x37771420`). The broker path builds `{00,00,0x24,00}`, so bytes[1..2] are
0 and the pre-set filter is overwritten; the registered carousel line
(`0f,00,24,05,00`) cannot match. The counted carousel total stayed at its
baseline (`SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1`), the captured home
frame is the host-focus HMI frame, and the witness correctly rejected it
(`home_proof=host-focus-only (rejected)`). No HMI exit 139 and no
`NAC_RT_CRASH` line occurred in this run.

Shipped-code pin (read-only): `CommandManager::commandReceived` @
`libHMIMasterLib.so` `0x37771d60` tail-calls `triggerCommand`; the SSW reload
is inside `triggerCommand` @ `0x37771178` (call sites `0x37771430` and
`0x3777170c`). `InputEvents::SSWFilter::acceptInput` @ `0x3776e1d0` accepts
when the filter triple equals the line's hnetFlux/pressType. The faithful
vehicle frame is `{00,01,00,24,01}` (steering type 1, hnetFlux 0,
pressType/command 0x24, pressed 1) — the shape `CommandReader` builds from
`/dev/vuc_key`.

## Next discriminating run (not a blind retry)

1. Forward the guest switches in `tools/qemu_rt3.py`
   (`NAC_TILE_MEDIA_CAS`, `NAC_TILE_MEDIA_CAS_SRC`,
   `NAC_TILE_MEDIA_CAS_DIR`, `NAC_TILE_STAT_SPY`, `NAC_MMS_MOCK_DEVICE`,
   `NAC_MMS_MOCK_TRACKS/ALBUM/ARTIST`).
2. Deliver the vehicle HOME press through the stock
   `CommandManager::commandReceived` with `{00,01,00,24,01}` under a labelled
   `NAC_HOME_VUC=1` driver (every shipped filter still runs; the HMI must
   still produce its own counted requestShow).
3. Accept only if: the fixture READY + stat-spy open of
   `/var/lib/mms/jukebox.db`, rows visible in a reviewed shipped-UI frame, and
   a strictly larger counted carousel `requestShow` total after the press.

`vehicle_tested=false`; `installable=false`.
