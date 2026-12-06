# Nav holder-runtime run 1 — resolver loaded, maps read truncated (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; owner map image attached `readonly=on`. Branch
`zeron/orch-nav-holder-runtime`, worktree `b7cbce/orch-nav-holder-runtime`.

## Purpose

First gated observation of the TH-NH-1 runtime resolver: instead of assuming
the `libNavKit.NDS.so` link VAs, the preload reads `/proc/self/maps`, verifies
the live image and the shipped holder getter/setter opcodes, and binds a
labelled fixture through the live `IActiveUserProfileManager` holder (merged
REA verdict `notes/re/nds-rc139-profile-dependency-2026-12-06.md`).

## Command

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_NAV_HOLDER_BIND=1 \
SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/nav-holder-run1 \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
NAC_RT_OWNER_MAP=1 NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 \
NAC_RT_NAV_OPEN_SPY=1 NAC_RT_NAV_SPY_REGISTRY=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

## Observed — the switch and the process gate worked

```
NAC_TILE_NAV_HOLDER_BIND preload=/tmp/nac/libNacNavHolderBind.so mode=bind
NAC_NAV_HOLDER LOAD comm=NavKitApp mode=bind module=libNavKit.NDS.so
NAC_NAV_HOLDER FAIL step=map reason=libnavkit_mapping_missing a=0x3a b=0x0
NAC_NAV_HOLDER SKIP comm=GenKit reason=comm_not_listed list=NavKitApp
```

`a=0x3a` is 58 parsed map entries. The resolver was preloaded into NavKitApp
and correctly skipped GenKit, but it never found the `libNavKit.NDS.so`
mapping.

## Why — one 4 KiB procfs page, not the module's absence

`/proc/self/maps` is a seq_file; Linux 3.10 returns at most one 4 KiB page per
`read()`. The resolver used a single `read(fd, buf, 65535)` and therefore saw
only the first page (58 lines). The library mapping (prelinked at a high load
bias in this process) was beyond it. This is an instrumentation bug, not a
runtime verdict: the same process still crashed inside the library.

The crash is unchanged and the count over the whole `navkit.log` is 38:

```
CRASH DETECTED with signal 11
  bt#2..bt#39 libNavKit.NDS.so() [0x38f8b2cc]
SIX_NAV_CRASH_38F8B2CC=38
```

The nav tile app (`NavigationApp`) still died (`rc=139`, pixels 0), so this
run is **no-claim** for both the binding contract and any navigation screen.

## Fix carried into run 2

`load_maps()` now reads to EOF (131072-byte buffer) before parsing; a host
regression harness (`tests/nav_holder_maps_harness.c`) includes the real guest
source and proves a >4 KiB fixture with the library past the first page still
resolves the bias (`tests/test_nav_holder_bind.py`). Run 2 repeats the same
configuration with only this reader fix.

## Safety / integrity

| item | value |
|---|---|
| owner map READY | `target=/media/nav/map ro=1 manifest_sha256=e15a0849...` |
| QEMU rootfs | `snapshot=on` (`tools/qemu_rt3.py`) |
| owner map image | `0de6edd2...` (`readonly=on`) |
| runtime cpio sha256 | `a6085532b625ef549deb5a97763b89f7f4ed3230f86accb7af3e78f6a653e64d` |
| holder preload sha256 (run 1) | `3d0b9cc127dbf98dac177a4f14dd57e9ae24e9f51514aa6d9f192ca5e4e748ef` |
| QEMU left | none (gate slot released) |

Evidence: `console-final.log`, `console-final-end.log`, `summary.json`,
`00-carousel.png/ppm`, `01-nav-died.png/ppm`, `01-nav-home.png/ppm`.

## Verdict

**No-claim.** The resolver loaded but its maps read was truncated; it never
reached the address checks or the setter. Next observation: run 2 with the
EOF-read fix, same configuration.
