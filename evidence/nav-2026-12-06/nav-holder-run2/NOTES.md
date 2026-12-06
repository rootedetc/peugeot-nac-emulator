# Nav holder-runtime run 2 — full maps read, wrong bias rule (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; owner map image attached `readonly=on`. Branch
`zeron/orch-nav-holder-runtime`, worktree `b7cbce/orch-nav-holder-runtime`.

## Purpose

Repeat of run 1 with the `/proc/self/maps` EOF-read fix only. Same command,
same switches; the reader now sees 119–139 mappings (8.4–9.4 KiB) instead of
one 4 KiB page.

## Observed

```
NAC_TILE_NAV_HOLDER_BIND preload=/tmp/nac/libNacNavHolderBind.so mode=bind
NAC_NAV_HOLDER LOAD comm=NavKitApp mode=bind module=libNavKit.NDS.so
NAC_NAV_HOLDER FAIL step=bias reason=inconsistent_mappings a=0x0 b=0x8000
NAC_NAV_HOLDER FAIL step=map reason=libnavkit_mapping_missing a=0x77 b=0x20ed
NAC_NAV_HOLDER SKIP comm=GenKit reason=comm_not_listed list=NavKitApp
```

The full maps read worked, and it found **two** `libNavKit.NDS.so` mappings.
The resolver then rejected them because its bias rule assumed every mapping
obeys `vaddr = 0x37970000 + file_offset`. That is true for PT_LOAD #0
(`p_vaddr 0x37970000`, `p_offset 0`, mapping at `0x37970000`), but the RW
segment has `p_vaddr 0x3a408df0`, `p_offset 0x2a90df0`: its
`p_vaddr − p_offset` is `0x37978000`, i.e. `0x8000` above the image base. The
two computed candidates were therefore `0x0` and `0x8000`.

The crash count over the whole `navkit.log` is again 38, so no binding
happened:

```
CRASH DETECTED with signal 11
  bt#2..bt#39 libNavKit.NDS.so() [0x38f8b2cc]
SIX_NAV_CRASH_38F8B2CC=38
```

NavigationApp still died (`rc=139`, pixels 0). This run is **no-claim** for the
binding contract.

## Fix carried into run 3

`navkit_bias()` now derives the base only from the file-offset-0 mapping of
PT_LOAD #0 (`start - 0x37970000`) and ignores non-zero-offset segments for the
base; it also emits one `NAC_NAV_HOLDER MAP` line per library mapping and a
single `NAC_NAV_HOLDER MISS` line if no offset-0 mapping exists. The host
regression fixture now contains both real segment mappings (offset 0 at
`0x37970000` and offset `0x2a90000` at `0x3a408000`) and asserts the base is
`0x0`, so the false `0x8000` disagreement is pinned.

## Safety / integrity

| item | value |
|---|---|
| owner map READY | `target=/media/nav/map ro=1 manifest_sha256=e15a0849...` |
| QEMU rootfs | `snapshot=on` (`tools/qemu_rt3.py`) |
| owner map image | `0de6edd2...` (`readonly=on`) |
| runtime cpio sha256 | `35af8a031d81c1a963617dd62fe61f19232b2a70e37b423956c7774306bd6942` |
| holder preload sha256 (run 2) | `62149d50e4bcb72b99b467605cc0062b7f6fbda14a2133eb23e642c9a1d4114c` |
| QEMU left | none (gate slot released) |

Evidence: `console-final.log`, `console-final-end.log`, `summary.json`,
`00-carousel.png/ppm`, `01-nav-died.png/ppm`, `01-nav-home.png/ppm`.

## Verdict

**No-claim.** The live maps were read but the bias derivation was wrong for
the RW segment. Next observation: run 3 with the offset-0 bias rule.
