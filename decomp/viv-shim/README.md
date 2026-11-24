# decomp/viv-shim/ — Vivante/GAL CPU shim for the stock winston compositor

> **READ-ONLY DESIGN / PROTOTYPE.** This directory was created by the
> `RE-VIV-SHIM` reverse-engineering task. Nothing here was compiled, linked,
> run in QEMU, or used to modify any firmware binary. The full report is
> [notes/RE-VIV-SHIM.md](../../notes/RE-VIV-SHIM.md).

## Goal

Make `usr/bin/winston` (the stock `wayland-viv-compositor`) start and composite
**inside QEMU sabrelite**, which has no Vivante GPU and therefore no
`/dev/galcore`. The only output backend in the rootfs is
`usr/lib/libwlxs-viv-output.so`, which needs `libGAL.so` + `/dev/galcore` +
`/dev/fb0`. Instead of replacing the plugin, we `LD_PRELOAD` a shim that:

1. interposes `open`/`open64`/`ioctl`/`mmap`/`munmap`/`close`/`access` for
   `/dev/galcore` (fake fd, success ioctls) and `/dev/fb0` (shadow framebuffer),
2. implements all **32** `gco*` symbols the plugin imports from `libGAL.so` as
   CPU operations, and
3. streams the shadow framebuffer to the host over the existing **NACF** protocol.

## Files

| File | Purpose |
|---|---|
| `viv_shim.h` | Common types, the verified ioctl numbers, frame geometry, `gcsRECT`, shim state |
| `viv_shim.c` | libc interposition + `gcoHAL_*`/`gcoOS_*` fake success + `/dev/fb0` shadow fb |
| `viv_surf.c` | 15 `gcoSURF_*` implementations (construct/lock/set-buffer/destroy/query) |
| `viv_2d.c` | 12 `gco2D_*` implementations + per-pixel CPU blit / alpha blend / scaled blit |
| `viv_nacf.c` | NACF streaming bridge — **described, not reimplemented**; dlsym's the deployed bridge or falls back to a PPM sink |
| `build.sh` | `zig cc -target arm-linux.3.10.0-gnueabihf.2.18` recipe (prototype, not run) |
| `viv_elf.py` | Dependency-free ELF32 parser used for the evidence (dynsym, REL/RELA, PLT→GOT) |
| `viv_calls.py` | `bl <sym@plt>` call-site finder with argument-setup context |
| `viv_ioctl.py` | ioctl/open/mmap call-site + r1 command-constant resolver |
| `viv_prologue.py` | libGAL function-prologue dumper (ABI signature derivation) |
| `*.asm`, `*.txt` | Fresh Apple-LLVM `objdump -d` dumps and the derived evidence tables |

## Verified facts (see notes/RE-VIV-SHIM.md for offsets)

- `libwlxs-viv-output.so`: **32** undefined `gco*` dynamic symbols, each with one
  `R_ARM_JUMP_SLOT` in `.rel.plt` (GOT slots `0x23b48`..`0x23cd8`), **56** `bl`
  call sites. Full table: `gco_symbol_table.txt`.
- Plugin issues **8 ioctl calls / 6 distinct fbdev commands** on `/dev/fb0`:
  `0x4600, 0x4601, 0x4602, 0x4606, 0x4611, 0x40044620`. It opens that fd once
  (`open@plt @0x1863c`) and `mmap`s it once (`@0x186e0`).
- The plugin issues **no galcore ioctl directly**. It calls
  `gcoOS_DeviceControl(NULL, 0x7530, buf320, 320, buf320, 320)` at `0x3ed0`
  with `buf[0]=38` (version query). `libGAL.so`'s `gcoOS_DeviceControl` does
  `ioctl(galcore_fd, r6=cmd, &wrapper32)` with a 10000× EINTR retry. **0x7531
  has no producer** in either binary; `galcore.ko`'s `drv_ioctl @0x7a60`
  accepts `0x7530/0x7531` only.
- `libGAL.so` additionally performs **18** fbdev/display ioctls on its own fb fd
  (`0x4601`×6, `0x4600`×2, `0x40044620`×2, `0x4602`, `0x4606`, `0x4b3a`,
  `0x4b45`, `0x5606`, `0x5607`, `0x1`) — these are libGAL-internal, not plugin.
- `gco2D_Flush` in this libGAL build is literally `mov r0,#0; bx lr`
  (`@0x36256720`) — the shim's no-op matches stock exactly.
- CPU-readable pixels exist for `wl_shm` clients: winston core
  `wlxs_output_create_buffer @0x146e4` branches on `wl_shm_buffer_get()` and
  routes shm buffers to the plugin's `create_buffer`, which wraps them with
  `gcoSURF_ConstructWrapper` + `gcoSURF_SetBuffer(..., logical, physical)`.
  The `wl_viv`/EGL path (`[r3+0x18]`) has no CPU pointer.

## Build constraints (critical)

`-nostdlib -shared -fPIC`, target `arm-linux.3.10.0-gnueabihf.2.18`,
**NEVER `-z now`** (lld BIND_NOW segfaults eglibc 2.18's `ld.so`). The shim's
undefined libc symbols resolve from the already-loaded guest libc/libdl.
`LD_PRELOAD` wins over `libGAL.so` for the plugin's `R_ARM_JUMP_SLOT`s, so the
plugin never enters real libGAL code. libGAL's `DT_INIT`/`.init_array` were
verified to be only `__gmon_start__`/`frame_dummy` glue — no load-time galcore
open.

## Honest verdict

**PARTIALLY achievable.** The compositor itself can be brought up (all 32
imports interposable, all 6 fbdev ioctls answerable, the galcore version query
answerable, `access()` interposable). Producing a frame with **real app pixels**
is gated on the clients attaching `wl_shm` buffers; the stock QtQuick/QML apps
most likely attach Vivante `wl_viv`/EGL GPU buffers whose pixels are not
CPU-readable. See `notes/RE-VIV-SHIM.md §feasibility` for every unknown, the
symbols that could not be fully implemented, the minimum proof, and effort.

## Sources (all read-only, rootfs `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root`)

`usr/bin/winston`, `usr/lib/libwlxs-viv-output.so`, `usr/lib/libGAL.so`,
`usr/lib/libwlxs-ivi.so`, `usr/lib/libwayland-viv.so.0.0.0`,
`usr/lib/libQt5WaylandClient.so.5`, `etc/wayland/compositor.conf`,
`lib/modules/3.10.53.../kernel/drivers/mxc/gpu-viv/galcore.ko`.
Prior context: `notes/RE-APPSHOW.md §2`, `notes/REAL-COMPOSITOR.md`,
`notes/REALTIME-EMU.md`.
