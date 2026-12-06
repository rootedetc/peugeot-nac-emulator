# Media tile E2E — run4 (2026-12-06) — NO-CLAIM (stock HOME path fully reaches the HMI; HMI exits 139)

**Scope:** dedicated Media-tile acceptance on startup variant A, light guest
under contention, with the corrected faithful vehicle HOME frame.
`vehicle_tested=false`, `installable=false`.

**Environment (gated, slot 1):** owner Mac (24 GiB / 10 cores), QEMU 11.1.4,
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1`, `NAC_RT_STREAM_PARK=0`,
`NAC_RT_MEM=512M`, `NAC_RT_SMP=1`, `NAC_RT_AFW_NATIVE=1`,
`NAC_MASTER_OWN_WAIT_SECS=180`, `NAC_RT_STATUSLINE_FORCE=0`,
`NAC_RT_CRASH_PRELOAD=1` (intended; see below), `NAC_RT_AEC_DEBUG=0`,
`NAC_RT_DBUS_TRACE=0`, `NAC_TILE_MMS_MODE=mock
NAC_MMS_MOCK_DEVICE=jukebox`, `NAC_TILE_MEDIA_CAS=1 NAC_TILE_STAT_SPY=1`,
`NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_VUC=1 NAC_HOME_FILTER_LOG=1`,
`SIX_TILES=media SIX_HOME_TRACE=1 SIX_MEDIA_CAPTURE=1
SIX_MEDIA_CAPTURE_SETTLE=20 SIX_MEDIA_SOURCES=1`, `SIX_BOOT_RETRIES=0`.

Rebuilt runtime: `libNacAfwInit.so` sha256
`d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`,
`rt.cpio.gz` sha256
`2e3a23d6d54e411e848459a815150bede2d55a989a79fec0687676d3268fd00b`.

## Proven

1. Variant A baseline: `master_owned=yes` probe 1, `boot_time_s=104.1`.
2. Media OPEN PASS again: `01-media-open.png` 1920x720, 10712 px,
   `NAC_RT_BRIDGE_LOADED`, `NAC_RT_GLDIAG`, stream connected.
3. CAS fixture staged at the real reader path:
   `NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7
   sha256=3d22fde61c7fb8296ff3852485300b3d2c1495f9d70a89a4a9313b3c4b3528f8`.

## HOME — the whole shipped filter chain now passes, then the HMI dies

The corrected vehicle frame `{0f,01,24,05,01}` (byte2 = line hnetFlux 0x24,
byte3 = line pressType 5, per `getHnetFlux` `libHmiCommon.so` `0x3758a8d8` /
`getPressType` `0x3758a920`) was delivered through the stock
`CommandManager::commandReceived`:

```
NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived cm=0x597a94 real=1
NAC_HOME_TRACE trigger_command self=0x597a94 bytes=0f012405 hks=1 real=1
NAC_HOME_TRACE event_guard self=0x597a94 value=1 real=1
NAC_HOME_TRACE trigger_filters self=0x597a94 cmd=5 flag=1 real=1
NAC_HOME_FILTER name=faceplate ret=1 line=0000000f,...,00000024,00000005,00000000
NAC_HOME_FILTER name=ssw ret=1 line=...
NAC_HOME_FILTER_STATE where=ssw_after self=0x597ab0 +4=1 +8=36 +c=5
NAC_HOME_FILTER name=audio ret=1 line=...
NAC_HOME_FILTER name=displayctx ret=1 line=...
NAC_HOME_FILTER name=steering ret=1 line=...
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
```

All five shipped filters accept the carousel line, and the stock emit reaches
the bus:

```
NAC_DBUS_SIGNAL iface=org.ovip.uifwk.clientbroker member=sgnInputCmdReceived path=/Public/Broker ...
```

(observed twice; a second `force_input cmd=36` follows the first dispatch).

The counted carousel show does **not** advance: `SIX_HMI_BASE_COUNT=1` →
`SIX_HMI_HOME_COUNT=1`, `NAC_HOME_TRACE carousel_cmd` never appears, and the
combined HMI exits `NAC_RT_COMBINED_EXIT=139` with only the stock backtracer
frames (`libHMIUtils.so.1[0x37552ecc]`, `[0x375530cc]`). The home frame is the
host-focus HMI frame and is rejected (`home_proof=host-focus-only
(rejected)`). This is the same post-emit HMI 139 seen in W1 run2; the new
facts are that the full filter chain passes and the stock signal is emitted,
so the remaining fault is HMI-side (QtDBus delivery/demarshal, client slot,
or the carousel slot before `requestShow`).

**Crash PC not captured:** `NAC_RT_CRASH_PRELOAD=1` was set in the host
command, but `CRASH_PRELOAD` was absent from `tools/qemu_rt3.py`'s forwarding
list, so the guest never loaded `libNacCrash.so` and the stock backtracer
owned the signal handler. The forwarding entry is fixed offline in this
branch (not re-run).

## Media data — fixture delivered, open trigger still not reached

The narrow stat spy (`NAC_STAT_SPY_MEDIA`) logged **no** `/var/lib/mms` open
and the provider recorded zero calls; the SOURCES click at (1420,672) did not
change the app frame (sequence and RGB sha unchanged from the open frame:
`6f0a638a4ed5c17ede6e4129e968713d7b97d8480ab6d6441943b1c4a2c516f7`). The CAS
DB is still not opened, and the click did not reach a redraw. This is a click
delivery/target question, not a fixture question (marker + sha present).

## Next observations (recorded, not guessed)

1. Re-run with the now-forwarded `NAC_RT_CRASH_PRELOAD=1` and capture
   `NAC_RT_CRASH sig=11 pc/lr/sp/fp/tid` for the HMI, naming the fault site
   (GUI vs D-Bus thread). Then decide between a delivery fix and a slot hook.
2. Explain the second `force_input cmd=36` / second `trigger_command` and
   the two `sgnInputCmdReceived` signals for one press; a duplicate delivery
   is a known crash candidate (W1 run2).
3. Media data: prove a click reaches the shipped MediaApp (its own input
   trace or a known-working target), then select the source; the CAS open and
   the already-staged rows follow.

`vehicle_tested=false`; `installable=false`.
