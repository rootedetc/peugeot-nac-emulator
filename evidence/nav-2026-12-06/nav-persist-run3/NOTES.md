# Nav test-double observation run 3 — store loaded but not bound (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; owner map image attached `readonly=on`. Branch
`zeron/orch-spec-nav-persist`.

## Purpose

Exercise the labelled test-double `IConfidentialValueStore`
(`libNacNavConfStore.so`) after the persistence-only run (run 2) left
`0x38f8b2cc` in place. The double answers 16 bytes for
`DeviceSpecificAESKey` and binds through the shipped holder setter.

## Command

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_TILE_NAV_PERSIST_WAIT_SECS=60 NAC_RT_NAV_CONF_STORE=1 \
SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/nav-persist-run3 \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
NAC_RT_OWNER_MAP=1 NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 \
NAC_RT_NAV_OPEN_SPY=1 NAC_RT_NAV_SPY_REGISTRY=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

## Observed — the double did not bind

```
NAC_TILE_NAV_PERSIST ready=1 wait=0s pas_pid=642 cache_pid=646 name=org.genivi.persistence.admin order=before-navkit
NAC_TILE_NAV_CONF_STORE preload=/tmp/nac/libNacNavConfStore.so test_double=1
NAC_TILE_NAV_STACK launch=NavKitApp
NAC_TILE_NAV_STACK launch=GenKit
NAC_TILE_NAV_STACK ready=MapMatchedPosition
NAC_NAV_CONF_STORE LOAD test_double=1 fixture=DeviceSpecificAESKey key_bytes=16
NAC_NAV_CONF_STORE WAIT base=0 reason=no_libnavkit_mapping
NAC_NAV_CONF_STORE LOAD test_double=1 fixture=DeviceSpecificAESKey key_bytes=16
NAC_NAV_CONF_STORE WAIT base=0 reason=no_libnavkit_mapping
```

No `READY`, `HOLDER`, `GET` or `SET` marker appeared, so the holder setter
was never called. The `/proc/self/maps` base lookup failed in both nav
engines (the same lookup also produced no `NAV_SPY_REG` line). This run is
therefore **no-claim for the test-double contract**: it does not show that
the store fails or succeeds.

The bin-clobber fix is proven in this run: the router launched the real
binary, not the cache service:

```
NAC_TILE_APP_LAUNCH tile=nav pid=4328 port=5757 bin=/usr/bin/ovip/Nav/NavigationApp
```

NavKitApp still died at `0x38f8b2cc` (`CRASH DETECTED with signal 11`,
`bt#2..bt#39 libNavKit.NDS.so [0x38f8b2cc]`); NavigationApp connected to the
nav stream (`NAC_RT_STREAM_CONNECTED=10.0.2.2:5757`) but died before owning
its bus name, pixels 0. No open/HOME claim.

## Safety / integrity

| item | value |
|---|---|
| owner map READY | `target=/media/nav/map ro=1 manifest_sha256=e15a0849...` |
| SD rootfs sha256 | `6c83c8b1...` (snapshot=on; unchanged) |
| owner image sha256 | `0de6edd2...` (readonly=on) |
| QEMU left | none (slot 3 released) |

## Next

Run 4 uses a `dladdr()` fallback for the base lookup (no `/proc` parsing) and
the same labelled fixture. It is the decisive test-double attempt; run 3 is
preserved as the labelled inactive attempt.
