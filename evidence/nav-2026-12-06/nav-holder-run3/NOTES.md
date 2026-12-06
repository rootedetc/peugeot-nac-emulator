# Nav holder-runtime run 3 — bias resolved, wrong address arithmetic (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; owner map image attached `readonly=on`. Branch
`zeron/orch-nav-holder-runtime`, worktree `b7cbce/orch-nav-holder-runtime`.

## Purpose

Repeat with the offset-0 bias rule. The resolver should now derive the live
load bias, validate the shipped holder getter/setter opcodes, and bind through
the live holder.

## Observed

```
NAC_TILE_NAV_HOLDER_BIND preload=/tmp/nac/libNacNavHolderBind.so mode=bind
NAC_NAV_HOLDER LOAD comm=NavKitApp mode=bind module=libNavKit.NDS.so
NAC_NAV_HOLDER MAP start=0x37970000 end=0x3a401000 off=0x0 perms=r-xp
NAC_NAV_HOLDER MAP start=0x3a401000 end=0x3a408000 off=0x2a91000 perms=---p
NAC_NAV_HOLDER MAP start=0x3a408000 end=0x3ab48000 off=0x2a90000 perms=rw-p
NAC_NAV_HOLDER FAIL step=setter reason=opcode_mismatch a=0x0 b=0x304a50
NAC_NAV_HOLDER SKIP comm=GenKit reason=comm_not_listed list=NavKitApp
```

The live layout is now fully visible and matches the REA note:

| mapping | meaning |
|---|---|
| `0x37970000-0x3a401000 r-xp off=0x0` | PT_LOAD #0; **load bias = 0** |
| `0x3a401000-0x3a408000 ---p off=0x2a91000` | reserved gap |
| `0x3a408000-0x3ab48000 rw-p off=0x2a90000` | RW segment + .bss |

The setter check then failed at `0x304a50`, not `0x37c74a50`: the resolver's
constants were offsets from the image base (`0x37c74a50 - 0x37970000`) but the
code added them to the *load bias* directly instead of adding the image base
as well. With bias 0 the computed runtime address was `0x304a50`, outside the
module. The safety check refused before calling anything, so no foreign
pointer was touched. This is the third instrumentation bug in this lane and,
like the first two, is deterministic in the harness.

## Fix carried into run 4

All shipped addresses are now absolute link VAs (`NAVKIT_*_VA`) and are added
to the load bias; a host harness assertion pins `bias + VA` for every site
(`image=0x47970000`, `get=0x47c74a48`, `set=0x47c74a50`,
`holder=0x4ab47344`, `vtable=0x4a428cd0` for bias `0x10000000`). The full
shipped-file check was also replayed statically:

```
magic 0x464c457f · get 0xe5900004/0xe12fff1e · set 0xe5801004/0xe12fff1e
holder getter 0xe92d4038 (returns 0x3ab47344) · vtable slots 0x37c74a48/0x37c74a50
```

The crash count is unchanged at 38 (`SIX_NAV_CRASH_38F8B2CC=38`), and
NavigationApp died (`rc=139`, pixels 0). **No-claim** for the binding.

## Safety / integrity

| item | value |
|---|---|
| owner map READY | `target=/media/nav/map ro=1 manifest_sha256=e15a0849...` |
| QEMU rootfs | `snapshot=on` (`tools/qemu_rt3.py`) |
| owner map image | `0de6edd2...` (`readonly=on`) |
| runtime cpio sha256 | `9eec7a4e06a33982204259e29b08c4840f09dee59504fa338b3d9af33c0f8e81` |
| holder preload sha256 (run 3) | `da2818db8fa6111f2492a1fd5f34b0c6e529656b03038864ebe7ffb63c91486a` |
| QEMU left | none (gate slot released) |

Evidence: `console-final.log`, `console-final-end.log`, `summary.json`,
`00-carousel.png/ppm`, `01-nav-died.png/ppm`, `01-nav-home.png/ppm`.

## Verdict

**No-claim.** Base/holder resolution is proven at runtime (bias 0, correct
three-mapping layout), but the address arithmetic was wrong. Next observation:
run 4 with the corrected absolute-VA math.
