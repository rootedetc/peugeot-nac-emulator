# RE-VIV-SHIM — can the STOCK winston/Vivante compositor run in QEMU with an LD_PRELOAD CPU shim?

Status: **READ-ONLY reverse-engineering / design task, 2026-11-23.** No firmware
file was written, no QEMU was launched, nothing was compiled. All writes are
confined to `notes/RE-VIV-SHIM.md` and `decomp/viv-shim/`. All analysis is on
the read-only rootfs
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root` (ARM i.MX6, eglibc
2.18, Qt 5.5.0, Wayland). Context: `notes/RE-APPSHOW.md §2` (prior feasibility
sketch — **verified, with corrections below**), `notes/REAL-COMPOSITOR.md`,
`notes/REALTIME-EMU.md` (NACF protocol).

Method: host Apple-LLVM `objdump -d` (REA MCP Ghidra/Hopper fails with
`cleanup_incomplete` on these ARM targets), plus the dependency-free ELF32
parsers in `decomp/viv-shim/viv_elf.py` / `viv_calls.py` / `viv_ioctl.py` /
`viv_prologue.py`. Fresh disassembly dumps are in `decomp/viv-shim/*.asm`.
Evidence tables: `decomp/viv-shim/gco_imports.txt`, `got_relocs.txt`,
`gco_symbol_table.txt`, `plugin_ioctls.txt`, `libGAL_ioctls.txt`,
`ctx_*.txt`. Prior dumps reused read-only: `decomp/appshow/dis/winston.asm`,
`decomp/appshow/dis/galcore.ko.asm`.

---

## 0. Headline numbers (verified, not assumed)

| Item | Count | Evidence |
|---|---|---|
| `gco*` undefined dynamic symbols (imports) of `libwlxs-viv-output.so` | **32** | `viv_elf.py imports "^gco"` |
| `R_ARM_JUMP_SLOT` relocations for those 32 (`.rel.plt` @ `0x1c0c`, 110 entries) | **32** | `got_relocs.txt` |
| `bl <gco*@plt>` call sites in the plugin | **56** | `gco_symbol_table.txt` |
| Plugin `ioctl@plt` call sites (all on `/dev/fb0`) | **8** | `plugin_ioctls.txt` |
| Distinct plugin fbdev ioctl commands | **6** (`0x4600,0x4601,0x4602,0x4606,0x4611,0x40044620`) | ditto |
| Plugin `open@plt` / `mmap@plt` / `munmap@plt` / `close@plt` / `access@plt` | **1 / 1 / 1 / 3 / 1** | asm grep |
| Plugin galcore ioctls issued **directly** | **0** | plugin has no `open` of galcore; it calls `gcoOS_DeviceControl` |
| `movw r1,#0x7530` command constants in `libGAL.so` | **54** | `decomp/viv-shim/galcore_cmd_consts.txt` |
| `0x7531` constants in `libGAL.so` OR the plugin | **0** | grep; kernel accepts it, no user-space producer here |
| `libGAL.so` ioctl call sites (its OWN fb/display fd) | **18** | `libGAL_ioctls.txt` |
| `libGAL.so` defined FUNC exports | **761** | `viv_elf.py` dynsym |
| `winston` defined `wlxs_*` exports (core API the plugin calls) | **129** `wlxs_*` (163 dynsyms total); ~24 relevant to the plugin | `winston` dynsym |

Correction to the prior sketch: it said "~25 gco symbols" and "galcore ioctls
0x7530/0x7531". Exact counts are **32** and **only 0x7530 is produced**; 0x7531
is accepted by `galcore.ko` but has no caller in these two binaries.

---

## 1. EXACT `gco*` symbol table (32 imports)

`usr/lib/libwlxs-viv-output.so` — ELF32 ARM, stripped, `DT_NEEDED`:
`libwayland-server.so.0`, `libwayland-viv.so.0`, **`libGAL.so`**,
`libdl.so.2`, `libm.so.6`, `libgcc_s.so.1`, `libpthread.so.0`, `libc.so.6`.

`.dynsym` @ `0x6ec` (133 entries), `.rel.plt` @ `0x1c0c` size `0x370`
(110 `Elf32_Rel`), `.got` @ `0x23b30`. Every `gco*` import has exactly one
`R_ARM_JUMP_SLOT` (`type 22`) relocation; the PLT stub address was computed
independently from the stub's `add ip,pc / add ip,ip,#IMM1 / ldr pc,[ip,#IMM2]!`
sequence and **matches the `.rel.plt` r_offset exactly** (e.g.
`gcoHAL_Get2DEngine@plt @0x1fc0` → `got=0x23b48` = `.rel.plt 0x23b48`). This
cross-check validates the whole table.

Family breakdown: `gco2D_*` = 11, `gcoSURF_*` = 17, `gcoHAL_*` = 2,
`gcoOS_*` = 2.

| # | symbol | dyn# | PLT stub | GOT JUMP_SLOT | #calls | call sites (plugin offsets) |
|---|---|---|---|---|---|---|
| 1 | `gcoHAL_Get2DEngine` | 6 | `0x1fc0` | `0x23b48` | 1 | `0x16160` |
| 2 | `gcoSURF_SetColorType` | 11 | `0x1ffc` | `0x23b5c` | 2 | `0xb0dc, 0xebcc` |
| 3 | `gcoSURF_GetAlignedSize` | 20 | `0x2068` | `0x23b80` | 2 | `0xb1c8, 0xeaa0` |
| 4 | `gcoSURF_CopyPixels` | 24 | `0x2098` | `0x23b90` | 1 | `0xd4d0` |
| 5 | `gco2D_SetSource` | 25 | `0x20a4` | `0x23b94` | 2 | `0x5804, 0x77fc` |
| 6 | `gco2D_DisableAlphaBlend` | 31 | `0x20d4` | `0x23ba4` | 2 | `0x7638, 0x123f0` |
| 7 | `gcoSURF_MapUserSurface` | 37 | `0x2110` | `0x23bb8` | 1 | `0xd2f8` |
| 8 | `gcoSURF_SetBuffer` | 43 | `0x2140` | `0x23bc8` | 1 | `0x10068` |
| 9 | `gco2D_SetSourceGlobalColorAdvanced` | 47 | `0x2170` | `0x23bd8` | 2 | `0x11ff4, 0x12a1c` |
| 10 | `gcoOS_DeviceControl` | 50 | `0x2188` | `0x23be0` | 1 | `0x3ed0` |
| 11 | `gcoSURF_SetWindow` | 52 | `0x21a0` | `0x23be8` | 1 | `0x10284` |
| 12 | `gco2D_SetPixelMultiplyModeAdvanced` | 57 | `0x21d0` | `0x23bf8` | 4 | `0x755c, 0x11f44, 0x12344, 0x12ad8` |
| 13 | `gco2D_SetTarget` | 64 | `0x220c` | `0x23c0c` | 1 | `0x50fc` |
| 14 | `gcoSURF_GetSize` | 66 | `0x2224` | `0x23c14` | 1 | `0xb14c` |
| 15 | `gcoSURF_Construct` | 68 | `0x223c` | `0x23c1c` | 2 | `0xd24c, 0xe8e8` |
| 16 | `gco2D_Flush` | 72 | `0x226c` | `0x23c2c` | 1 | `0x2760` |
| 17 | `gcoOS_InitLocalDisplayInfo` | 73 | `0x2278` | `0x23c30` | 1 | `0x160c4` |
| 18 | `gcoSURF_GetFormat` | 78 | `0x22a8` | `0x23c40` | 1 | `0xb534` |
| 19 | `gcoSURF_QueryFormat` | 81 | `0x22cc` | `0x23c4c` | 3 | `0x2cf4, 0x921c, 0x11ca8` |
| 20 | `gcoSURF_Destroy` | 84 | `0x22d8` | `0x23c50` | 5 | `0x38e8, 0xb300, 0xd3b0, 0xe9d8, 0x101c4` |
| 21 | `gcoSURF_Unlock` | 89 | `0x22fc` | `0x23c5c` | 3 | `0x32e0, 0x9300, 0xa4b4` |
| 22 | `gco2D_SetGenericSource` | 94 | `0x2338` | `0x23c70` | 1 | `0x121bc` |
| 23 | `gco2D_SetClipping` | 97 | `0x235c` | `0x23c7c` | 2 | `0x5718, 0x771c` |
| 24 | `gcoSURF_ReferenceSurface` | 99 | `0x2368` | `0x23c80` | 1 | `0xafc0` |
| 25 | `gco2D_FilterBlitEx2` | 102 | `0x2380` | `0x23c88` | 1 | `0x6a60` |
| 26 | `gcoSURF_GetColorType` | 103 | `0x238c` | `0x23c8c` | 1 | `0x12274` |
| 27 | `gcoSURF_GetTiling` | 106 | `0x23b0` | `0x23c98` | 2 | `0x68d0, 0x11d50` |
| 28 | `gcoHAL_Commit` | 110 | `0x23e0` | `0x23ca8` | 1 | `0x4b20` |
| 29 | `gco2D_EnableAlphaBlendAdvanced` | 116 | `0x241c` | `0x23cbc` | 2 | `0x120b8, 0x12964` |
| 30 | `gcoSURF_ConstructWrapper` | 119 | `0x2434` | `0x23cc4` | 1 | `0xff80` |
| 31 | `gcoSURF_Lock` | 124 | `0x2464` | `0x23cd4` | 4 | `0x4508, 0x9164, 0xa324, 0x104f8` |
| 32 | `gco2D_Blit` | 125 | `0x2470` | `0x23cd8` | 2 | `0x58fc, 0x78f0` |

### 1.1 Argument shapes (derived from BOTH the plugin call sites and libGAL's exported implementations)

The real implementations are in `usr/lib/libGAL.so` (761 FUNC exports). Their
prologues were disassembled to recover the ABI (`decomp/viv-shim/galabi_surf.txt`,
`galabi_2d.txt`). On ARM AAPCS r0..r3 hold args 1..4; the rest are on the stack.
`gceSTATUS` is a 32-bit `int`, `gcvSTATUS_OK = 0` — every shim function returns 0.

Key signatures from the stock call sites and callee bodies. Stack slots beyond the established ABI may contain scratch values.

| function | observed args | representative plugin call site |
|---|---|---|
| `gcoSURF_Construct(Hal,W,H,Depth,Type,Format,Pool,gcoSURF**)` | **8 args**, r0=0, r1/r2=W/H, r3=1, stack `{6, 211-or-212, 1-or-8, &surf}` | `0xd24c`: `(0, w, h, 1, 6, 211, 8, &surf)`; `0xe8e8`: `(0, w, h, 1, 6, 211/212, 1, &surf)`. libGAL prologue `@0x362665d4` reads r0..r3 + stack args 5/6/8 at `[sp,#0x40/0x44/0x4c]` (64-byte frame) → confirms 8 args. |
| `gcoSURF_ConstructWrapper(Hal, gcoSURF**)` | **2 args** | `0xff80`: `(0, &wrapper->surf@r4+0x18)`. libGAL `@0x36261e18` allocates a **920-byte** surface object. |
| `gcoSURF_SetBuffer(surf, type, format, stride, logical, physical)` | **6 args** | `0x10068`: `(surf, 6, r6=fmt, [r5+0x2c]=stride, [sp]=lr=[r5+0xe8]=**logical CPU ptr**, [sp+4]=r12=[r5+0x10]=**GPU physical**)`. libGAL `@0x36261f60` reads r0..r3 + 2 stack args. |
| `gcoSURF_MapUserSurface(surf, alignment, logical, physical)` | 4 | `0xd2f8`: temporary destination surface, caller memory in r2, physical=-1. Stock `0x3625c2a0` keeps r0–r3. |
| `gcoSURF_SetWindow(surf,x,y,w,h)` | 5 | `0x10284`: r3=[buf+0x4c], [sp]=[buf+0x50]. Stock `0x36262384–90` stores the dimensions. |
| `gcoSURF_Lock(surf, physical[], logical[])` | 3 | At `0x104f8` r3 is scratch. The stock entry `0x3625eb24` clears it before calling LockEx. |
| `gcoSURF_Unlock(surf, ?)` | 2 | `0x32e0`: `(surf, 0)`. |
| `gcoSURF_GetSize(surf, *w, *h, *depth)` | 4 | `0xb14c`: `(surf, r4+36, r4+40, ...)`. libGAL `@0x3625c7e8` reads r0..r3. |
| `gcoSURF_GetAlignedSize(surf,*w,*h,*stride)`, `GetTiling(surf,*tiling)`, `GetColorType(surf,*colorType)` | 4, 2, 2 | Stock `0x3625c86c / 0x3625cdc4 / 0x3626198c`. |
| `gcoSURF_GetFormat(surf,*type,*format)` | 3 | Stock `0x3625c9fc–0x3625ca10` writes type via r1 and format via r2. Plugin `0xb530` passes its format field in r2. |
| `gcoSURF_QueryFormat(format, **descriptor)` | 2 | Stock `0x36260034` calls the lookup helper at `0x362aa898`, which writes one descriptor pointer via r1. |
| `gcoSURF_CopyPixels(src,dst,sx,sy,dx,dy,w,h)` | 8 | Plugin `0xd4d0` puts its existing surface in r0 and the temporary mapped readback surface in r1. Stock `0x362647e4–0x36264804` builds the CPU descriptor with those origins. |
| `gco2D_SetSource(engine, &gcsRECT)` | 2 | `0x5804`: `(r5=engine, &sp+24)`. libGAL `@0x362545ec`: `ldm`-validates 4 coords vs 65536. |
| `gco2D_SetTarget(engine,address,stride,rotation,width)` | 5 | `0x50fc` passes [buf+0x1c] and [buf+0x2c] by value, rotation=width=0. Stock `0x36254914–24` forwards those five arguments to SetTargetEx with height=0. At lead `0ab26d11` the shim gates address resolution on stride=0. |
| `gco2D_SetClipping(engine, &gcsRECT)` | 2 | `0x5718`, `0x771c`. libGAL `@0x36254760`: `ldm r1,{r0-r3}`. |
| `gco2D_Blit(engine,count,rects,fgRop,bgRop,format)` | 6 | `0x58fc` and `0x78f0` use two stack arguments. Stock `0x362550ac` and `0x362550fc` read them. |
| `gco2D_SetGenericSource` | 10 | Plugin `0x121bc`: address array in r1, count in r2, stride array in r3. Stock `0x362570e0` loads the first address through the saved r1. |
| `gco2D_FilterBlitEx2` | 22 | `0x6a60`: source addresses in r1; destination addresses at [sp+0x1c], rectangles at [sp+0x18/0x40], destination subrect at [sp+0x44]. Stock `0x36255c90` uses an 0x50-byte total frame and reads the subrect at [sp+0x94]. |
| `gco2D_Flush(engine)` | 1 | `0x2760`. **Real libGAL `@0x36256720` is literally `mov r0,#0; bx lr`** — a no-op. |
| `gcoHAL_Commit(Hal, async)` | 2 | `0x4b20`: `(0, 1)`. |
| `gcoHAL_Get2DEngine(Hal, &engine)` | 2 | libGAL `@0x36251628` does `str r4,[r5]` (writes engine handle to arg2). |
| `gcoOS_DeviceControl(Os, cmd, inBuf, inSize, outBuf, outSize)` | **6** | `0x3ed0`: `(0, 0x7530, buf320, 320, buf320, 320)`, `buf[0]=38`. libGAL `@0x362f7fa4` saves arg2 in r6, builds a **32-byte wrapper**, and calls `ioctl(fd, r6, &wrapper)` at `@0x362f8064` with a 10000× EINTR retry (`movw r4,#0x2710`). |
| `gcoOS_InitLocalDisplayInfo(&display, &info)` | 2 | `0x160c4`: (sp+32, sp+28). Stock `0x362fc818` writes one Wayland-global pointer at sp+28. The stock plugin discards the cell after this call. |

Also relevant: the plugin imports `wl_shm_buffer_get{,_data,_width,_height,_stride}`
(libwayland-server), `wlxs_buffer_{load,read_pixels,width,height,free,init}`,
`wlxs_output_{create_buffer,repaint,post_frames,...}`, and libc
`open/ioctl/mmap/munmap/close/access`. **`wlxs_*` are exported by winston core**
(`usr/bin/winston` defines 163 dynsyms including `wlxs_buffer_load @0x149c8`,
`wlxs_buffer_read_pixels @0x14f30`, `wlxs_output_create_buffer @0x146e4`,
`wcalloc_real @0x1eb6c`) — they are NOT in libGAL.

---

## 2. EXACT ioctl table + argument structs

### 2.1 `/dev/fb0` — issued DIRECTLY by `libwlxs-viv-output.so`

Path comes from `/etc/wayland/compositor.conf`: `fb = /dev/fb0`. One `open(path,
O_RDWR=2, 0)` at `0x1863c` (static fbdev-init helper, prologue `0x1860c`,
frame 104 bytes); the fd is stored at `[output+0x120]`. One `mmap` at `0x186e0`.

| callsite | cmd | name | arg (r2) | what the plugin does |
|---|---|---|---|---|
| `0x1865c` | `0x4600` | FBIOGET_VSCREENINFO | `&var` = `output+0x80` | reads `xres/yres/yres_virtual`, sets `activate|=16`, checks **yres_virtual ≥ 2·yres** (`0x18668`..`0x18688`: `lsl r12,r0,#1; cmp r1,r12; blo`) → **must report 1440 for 720** |
| `0x18698` | `0x4611` | FBIOBLANK | `0` (unblank) | no-op in shim |
| `0x186b0` | `0x4602` | FBIOGET_FSCREENINFO | `&fix` = `output+0x3c` | reads `smem_len` (`fix+0x14` = `output+0x50`) for the mmap length |
| `0x18a04` | `0x4602` | FBIOGET_FSCREENINFO | `&fix` | second probe |
| `0x18b8c` | `0x4601` | FBIOPUT_VSCREENINFO | `&var` | accepts a modified var (double-buffer setup) |
| `0x18bac` | `0x4600` | FBIOGET_VSCREENINFO | `&var` | re-read |
| `0x176fc` | `0x4606` | FBIOPAN_DISPLAY | `&var` = `r11+0x80` | page flip; toggles `var.yoffset` between 0 and `yres` (`0x176c4`..`0x176f8`) |
| `0x2684` | `0x40044620` | (MXC)FBIO_WAITFORVSYNC / `MXCFB_WAIT_FOR_VSYNC` | `0` | in a retry loop (`b 0x2560`), driven by the `vsync_worker` pthread + barrier — **must return promptly** |

Structs (32-bit ARM, from Linux `fb.h` + verified stack offsets):
- `struct fb_var_screeninfo` = **160 bytes** (`0xa0`), at `output+0x80`.
  Fields the plugin touches: `xres@+0`, `yres@+4`, `xres_virtual@+8`,
  `yres_virtual@+0xc` (`output+0x8c`), `xoffset@+0x10`, `yoffset@+0x14`
  (`output+0x94`, front/back selector), `bits_per_pixel@+0x18`,
  `activate@+0x54` (`output+0xd4`, OR'ed with 16).
- `struct fb_fix_screeninfo` = **68 bytes** (`0x44`), at `output+0x3c`.
  Fields: `smem_start@+0x10`, `smem_len@+0x14` (`output+0x50`),
  `line_length@+0x30`, `ywrapstep@+0x2c` (`output+0x68`, passed to
  `wlxs_buffer_load` at `0x18db8`).
- `mmap(NULL, fix.smem_len, PROT_READ|PROT_WRITE(3), MAP_SHARED(1), fb_fd, 0)`
  at `0x186e0`; the returned pointer is stored at `[output+0x124]` and later
  passed to `wlxs_buffer_load` as `[sp+0x10]` (`0x18db4`).

### 2.2 `/dev/galcore` — plugin → `gcoOS_DeviceControl` → libGAL → ioctl

The plugin does **not** open `/dev/galcore` and does **not** call `ioctl` on it.
At init it only calls `access("/dev/galcore", R_OK|W_OK=6)` at `0x1609c`
(literal-pool word `0x160a0 + 0x4c50 = 0x1acf0` = the `/dev/galcore` string)
and logs `"failed to open /dev/galcore: %m"` on failure. The version query is:

```
0x3e90  check_version:
  memset(buf = sp+0x18, 0, 320)
  buf[0] = 38                        ; HAL version-info sub-command
  gcoOS_DeviceControl(0, 0x7530, buf, 320, buf, 320)      @0x3ed0
  ... reads buf+0x20..0x2c (4 version words), compares buf+0x20 == 5,
      logs "viv-output was build against %i.%i.%i.%u" / version mismatch
```

`libGAL.so`'s `gcoOS_DeviceControl @0x362f7fa4` builds a **32-byte wrapper**
`{inPtr,0,inSize,0,outPtr,0,outSize,0}` at `sp+0x10` and issues
`ioctl(galcore_fd, r6=cmd, &wrapper)` at `@0x362f8064`, retrying on EINTR up to
**10000** times (`movw r4,#0x2710`). Sub-opcodes **9 (map)** and **10 (unmap)**
are handled user-side by `mmap`/`munmap` on the galcore fd (`0x362f80a4`,
`0x362f8088`); all others go through the ioctl.

**Kernel ground truth** — `lib/modules/3.10.53.../kernel/drivers/mxc/gpu-viv/galcore.ko`
(`5.0.11.p8.41671`), `drv_ioctl @0x7a60` (verified in
`decomp/appshow/dis/galcore.ko.asm`):
```
0x7a8c  sub  r3, r1, #29952      ; 0x7500
0x7a90  sub  r3, r3, #48        ; 0x30   => r3 = cmd - 0x7530
0x7a94  cmp  r3, #1 ; bhi reject  => ONLY 0x7530 and 0x7531 accepted
0x7ac8  copy_from_user(&header, arg, 32)       ; 32-byte wrapper
0x7aec/0x7afc  require inSize == outSize == 328  ; gcsHAL_INTERFACE body
0x7ae4..  dispatches on body word[0x30] (HAL sub-command), table-indexed 0..7
0x7e64  mvn r0,#24                              ; -25 (ENOTTY) on reject
```
So the ioctl argument is a **32-byte wrapper** pointing to a **328-byte
`gcsHAL_INTERFACE`** body. **Version skew (real, verified):** the plugin/libGAL
pair uses a **320-byte** body here, while this `galcore.ko` requires 328. The
plugin's own version-check/"incompatible gc_hal_eglplatform.h" strings exist
precisely to tolerate this. A shim that intercepts at the `gco*` level (Option A)
never reaches the kernel, so the skew is moot for us — but the version-query
response must satisfy the plugin.

`0x7531` appears **nowhere** in `libGAL.so` or the plugin (grep count 0); it is
accepted by the kernel but has no producer in these two binaries.

### 2.3 ioctls issued INTERNALLY by `libGAL.so` (NOT by the plugin)

`libGAL.so` has **18** `ioctl@plt` call sites on its own framebuffer/display fd
(`decomp/viv-shim/libGAL_ioctls.txt`). These are the "odd" commands the prior
sketch mentioned — they belong to libGAL's display helpers, not the output
plugin:

| site | nearest export label | cmd |
|---|---|---|
| `0x362f8064` | `gcoOS_DeviceControl` | `None` (cmd comes from r6 = caller's arg, i.e. `0x7530`) |
| `0x362f8184` | `gcoOS_DeviceControl` | `0x1` |
| `0x362f9f88` | static helper (labeled `gcoMATH_Float14ToFloat`) | `0x4601` |
| `0x362fa080` | " | `0x4b45` |
| `0x362fa0a4` | " | `0x4b3a` |
| `0x362fa0c4` | " | `0x5606` |
| `0x362fa0d4` | " | `0x5607` |
| `0x362fa690` | `gcoOS_GetDisplayByIndex` | `0x4600` |
| `0x362fa740` | " | `0x4601` |
| `0x362fa758` | " | `0x4600` |
| `0x362fa770` | " | `0x4602` |
| `0x362fa8a0` | " | `0x4601` |
| `0x362fb1f8` | `gcoOS_SetDisplayVirtual` | `0x40044620` |
| `0x362fb250` | " | `0x4606` |
| `0x362fb480` | `gcoOS_SetDisplayVirtualEx` | `0x40044620` |
| `0x362fb784` | `gcoOS_DestroyDisplay` | `0x4601` |
| `0x362fbb78` | `gcoOS_CreateWindow` | `0x4601` |
| `0x362fbe4c` | `gcoOS_SetWindowFormat` | `0x4601` |

`0x4b3a/0x4b45/0x5606/0x5607` are i.MX6 MXCFB / display-specific commands in
libGAL's own helpers. libGAL also opens 20 fds and mmaps 2 (its strings include
`/dev/galcore`, `/dev/graphics/galcore`, `/dev/fb%d`, `/dev/graphics/fb%d`).
Because our shim intercepts **all 32** `gco*` imports, the plugin never calls
into libGAL, so these libGAL-internal ioctls are normally never reached from
winston's process. **Verified load-time safety:** libGAL's `DT_INIT`
(`@0x3624d2b4`) and single `.init_array` entry (`@0x36312000` → `@0x3624e9c4`)
are only `__gmon_start__`/`frame_dummy`/`__cxa_finalize` glue — **no `open`,
`ioctl`, or `gcoHAL_Construct` at load time**.

---

## 3. The CPU-readable pixel path (decisive for feasibility)

### 3.1 Compositor-side attachment (winston core)

`libwlxs-ivi.so` (NEEDED: only `libwayland-server`/libc/pthread — **no Vivante**)
implements the ivi-shell protocol: strings `wl_ivi_shell_interface`,
`register_surface`, `surface_registered`, `attached`, `surface_snapshot`,
`"surface of view %s has no buffer attached"`, `ivi_shell_surface_snapshot`,
`/tmp/wayland-shm-XXXXXX`, `"failed to create and map shm"`. It registers
ivi_surface views; the **buffer attach** is handled by winston core.

winston core (`usr/bin/winston`) contains `"failed to setup wl_shm"` and all
`wl_shm_buffer_get*` strings, and exports `wlxs_buffer_load @0x149c8`,
`wlxs_output_create_buffer @0x146e4`, `wlxs_buffer_read_pixels @0x14f30`,
`wlxs_output_read_pixels @0x15300`, `wlxs_buffer_get_pixel @0x14db0`,
`wlxs_buffer_has_alpha @0x14e70`.

`wlxs_output_create_buffer @0x146e4` (verified in `decomp/appshow/dis/winston.asm`):

```
0x147b4  wlxs_buffer_get(resource)          ; existing wlxs_buffer?
0x147c4  wl_shm_buffer_get(resource)        ; <-- BRANCH POINT
0x147c8  cmp r0,#0 ; beq 0x147dc
0x147d0  (existing shm buffer) return it
...
0x1480c  wl_shm_buffer_get(resource)        ; second path
0x14828  wl_shm_buffer_get_width  -> r9
0x14834  wl_shm_buffer_get_height -> r8
0x14840  wl_shm_buffer_get_format -> r3
0x14858  blx [output_plugin+0x14]          ; plugin create_buffer(w,h,fmt,1)
0x14874  wlxs_buffer_init(newbuf, resource, output)
0x14888  (wl_shm_buffer_get == NULL) -> blx [output_plugin+0x18]   ; wl_viv / GPU path
```

So there are **two** attach paths:
- **`wl_shm` path** → plugin `create_buffer` vtable (`[r3+0x14]`) → the plugin
  wraps the client buffer with `gcoSURF_ConstructWrapper` + `gcoSURF_SetBuffer`
  (`@0xff80`, `@0x10068`) passing **both a CPU logical pointer** (`[r5+0xe8]`)
  **and a GPU physical address** (`[r5+0x10]`). The shim keeps the logical one.
- **`wl_viv` / EGL path** → plugin vtable `[r3+0x18]` (no CPU pointer). This is
  the path for Vivante EGL buffers.

The plugin also has a **pure-CPU readback/copy path**: at `0xa480`..`0xa4ac`
there is a row-by-row `memcpy` loop writing into a `gcoSURF_Lock`'ed pointer
(`[sp+0x24]`), followed by `gcoSURF_Unlock @0xa4b4`. And exactly **one**
`wl_shm_buffer_get_data` call in the plugin (`@0x16de0`) feeds
`wlxs_buffer_read_pixels(...)` (`@0x16e04`) — i.e. the **screenshot/readback**
direction (framebuffer → client shm), not the blit source. winston core has two
more `wl_shm_buffer_get_data` calls (`@0x15244` in `wlxs_output_screenshot`,
`@0x19f54`) — also readback.

### 3.2 Client side: which buffer type do the STOCK apps attach?

- `usr/lib/libwayland-viv.so.0.0.0` exports `wl_viv_interface` with
  `create_buffer` → a Vivante-specific (GPU/dma-buf-like) wayland global.
  `libGAL.so` exports `gcoOS_WaylandCreateVivGlobal @0x362fc708` — so winston
  advertises it.
- `usr/lib/libQt5WaylandClient.so.5` contains **both**
  `QWaylandShmBackingStore` / `QWaylandShmBuffer` (wl_shm, CPU-readable) **and**
  `QWaylandHardwareIntegration` / `QWaylandClientBufferIntegrationFactory`
  (EGL/Vivante). Both platform plugins exist:
  `usr/lib/qt5/plugins/platforms/libqwayland-generic.so` (shm) and
  `libqwayland-egl.so` (EGL). All stock systemd units use `-platform wayland`
  (per `notes/RE-APPSHOW.md §1.3`), which maps to the **generic/shm** plugin —
  but QtQuick/QML on Qt 5.5 requires OpenGL ES2, so those apps most plausibly
  resolve to EGL/`wl_viv` buffers. **This is the single biggest unproven point.**

### 3.3 Where a CPU-readable RGB/A buffer exists — verdict

A CPU-readable buffer **does exist** for `wl_shm` clients: the compositor core
gets it from `wl_shm_buffer_get_data` and hands the pointer to the plugin's
`create_buffer`, which the shim sees as the `logical` argument of
`gcoSURF_SetBuffer` / `gcoSURF_MapUserSurface`. `gcoSURF_Lock` returns it, so a
CPU blit (or the plugin's own `memcpy` fallback) can read client pixels.

For `wl_viv`/EGL clients there is **no CPU-readable pixel path**: only a GPU
physical address/handle. No dma-buf/DRM import symbols appear in the plugin's
imports (no `drm*`, no `dma_buf*`, no `EGL*`), but the `wl_viv` global and the
`[r3+0x18]` vtable branch show GPU buffers are supported. Whether the
`logical` field is non-NULL for those buffers cannot be proven statically.

---

## 4. Shim design (concrete, in `decomp/viv-shim/`)

### 4.1 Loading and symbol interception

`LD_PRELOAD=/…/libVivShim.so /usr/bin/winston …`. Because the plugin's 32
`gco*` imports are `R_ARM_JUMP_SLOT` relocations resolved lazily by `ld.so`,
and the preload object is searched **before** `libGAL.so`, all 32 resolve to our
definitions. The plugin never enters real libGAL code. libGAL is still loaded
(DT_NEEDED) but its constructors are harmless glue (verified §2.3).

Build (`decomp/viv-shim/build.sh` — **prototype, never run**):
`zig cc -target arm-linux.3.10.0-gnueabihf.2.18 -shared -fPIC -nostdlib`
with **no `-z now`** (lld BIND_NOW segfaults eglibc 2.18's `ld.so`). Undefined
libc/libdl symbols (`open`, `ioctl`, `mmap`, `munmap`, `close`, `access`,
`dlsym`, `memcpy`, `calloc`, `free`, `fopen`, `fwrite`, `snprintf`, `strcmp`)
resolve from the process's already-loaded guest libc/libdl. All 32 `gco*`
symbols must remain dynamically exported (`nm -D` check in build.sh).

### 4.2 (a) `/dev/galcore` — fake fd, success, no hardware

- `open("/dev/galcore"|"/dev/graphics/galcore", …)` → return a **real fd** from
  `open("/dev/null", O_RDWR)` (so foreign `close`/`fstat` stay harmless), tracked
  as `g_galcore_fd`.
- `access("/dev/galcore", 6)` → `return 0` (the plugin's `0x1609c` check).
- `ioctl(g_galcore_fd, 0x7530|0x7531, &wrapper32)` → parse the 32-byte wrapper,
  write a plausible version guest script (`5,0,11,41671`) at `outPtr+0x20..0x2c`,
  `return 0`. **Never** dereference a GPU address, never forward.
- `mmap(g_galcore_fd, …)` → anonymous `mmap(MAP_PRIVATE|MAP_ANONYMOUS, -1, 0)`.
- `close` / `munmap` → release the backing fd / real `munmap`.
- `gcoOS_DeviceControl` (also one of the 32) answers the version query directly
  and **never calls ioctl**; libGAL's internal callers are covered by the ioctl
  interposition above (belt and suspenders).

### 4.3 (b) `/dev/fb0` — caller-allocated shadow framebuffer

- `open("/dev/fb0", …)` → fake fd (`/dev/null` backing), `g_fb0_fd`.
- `FBIOGET_VSCREENINFO (0x4600)` → fill `fb_var_screeninfo`: `xres=1920,
  yres=720, xres_virtual=1920, yres_virtual=1440` (**satisfies the
  yres_virtual ≥ 2·yres check**), `bits_per_pixel=32`,
  RGBA bitfields, `activate|=16`, `height=160,width=90` (from compositor.conf).
- `FBIOGET_FSCREENINFO (0x4602)` → `smem_len = 1920*720*4*2 = 11,059,200`,
  `line_length = 7680`, `visual=TRUECOLOR`.
- `FBIOPUT_VSCREENINFO (0x4601)` / `FBIOBLANK (0x4611)` → `return 0`.
- `mmap(NULL, smem_len, RW, MAP_SHARED, g_fb0_fd, 0)` → return a **real anonymous
  mmap** of `VIV_FB_SMEM_LEN` bytes (`g_shadow_fb`); the plugin's later
  `munmap` is therefore legal. This is the "returning real pointers from mmap"
  requirement.
- `FBIOPAN_DISPLAY (0x4606)` → stream the page at `var.yoffset*VIV_FB_STRIDE`
  (front/back polarity is a runtime unknown) via `nacf_send_frame()`.
- `MXCFB_WAIT_FOR_VSYNC (0x40044620)` → `return 0` immediately, so the
  `vsync_worker` pthread barrier never deadlocks.

### 4.4 (c) The 32 `gco*` symbols as CPU operations

- `viv_surf.c`: `struct shim_surf { magic, logical, physical, w,h,stride,
  format, aligned_*, tiling, colortype, is_fb, refcount, window }`.
  - `gcoSURF_Construct(8 args)` / `ConstructWrapper(2)` allocate a surface and
    write the handle to the OUT pointer (8th / 2nd arg).
  - `gcoSURF_SetBuffer(6)` records `logical` (CPU ptr from wl_shm) and
    `physical` (never dereferenced); `gcoSURF_MapUserSurface`, `SetWindow`
    record user pointer / rect.
  - `gcoSURF_Lock` writes `s->logical` into the caller's out-param (arg3) and
    physical address into arg2 when supplied. GetAlignedSize supplies stride.
  - `Unlock/GetSize/GetAlignedSize/GetFormat/QueryFormat/GetColorType/
    SetColorType/GetTiling/Destroy/ReferenceSurface/CopyPixels` → plausible
    values / no-ops / `memcpy`.
- `viv_2d.c`: a single `struct shim_2d g_2d` (source/target surfaces, src/dst
  rects, clip, alpha, global color, pixel-multiply, generic-source flags).
  All setters record state and `return 0`. `gco2D_Blit` / `gco2D_FilterBlitEx2`
  perform a **per-pixel CPU copy** from `g_2d.source->logical` into
  `g_2d.target->logical` (the fb shadow), with RGB565→XRGB8888 expansion and
  src-over alpha blend. `gco2D_Flush` = no-op (matches real libGAL exactly).
  `gcoHAL_Commit` pushes the frame. `gcoHAL_Get2DEngine` hands back `&g_2d`.
  `gcoOS_InitLocalDisplayInfo` keeps the `0x31415926` cookie and geometry.
- **Source binding problem (honest):** the real plugin binds the client surface
  to the 2D engine through libGAL-internal `gcoSURF_Set2DSource` /
  `gco2D_SetGenericSource` call chains that our shim cannot observe (they are
  not plugin imports). `viv_2d.c` solves this with `viv_shim_bind_source()`,
  called from `gcoSURF_SetBuffer` for any non-fb surface with a non-NULL
  `logical` pointer. This is an **inference**, not a verified code path; the
  first-frame experiment must confirm the blit actually sees client pixels.

### 4.5 (d) NACF streaming (described, not reimplemented)

`notes/REALTIME-EMU.md` documents two observed layouts:
- §6.3: `"NACF" u32 seq u32 w u32 h u32 fmt(0=RGBA,1=RGB565,2=RLE-RGBA)
  u32 raw_len u32 len + guest script`, guest script top-down.
- §9: `"NACF" u32 seq u32 w u32 h u32 len + RGB24 top-down`, guest→host over a
  TCP socket (`10.0.2.2:5555` via FEC/slirp), host→guest `"NACI"` input packets.

The compositor runs in the **winston process**, so the bridge's
`eglSwapBuffers` hook (`emulator-rt/guest-src/nac_stream_bridge.c`) is not in
our address space. `viv_nacf.c` therefore (1) `dlsym(RTLD_DEFAULT,
"nac_bridge_send_frame")` and forwards to an exported helper built into the
deployed bridge (preferred — reuses framing/socket/viewer verbatim), else
(2) falls back to a diagnostic PPM sink `/tmp/viv_shim_frame_*.ppm`. It never
opens its own socket. Conversion XRGB8888 (stride-aware) → RGB24 top-down is
shown in the fallback.

---

## 5. HONEST FEASIBILITY VERDICT

### Verdict: **PARTIALLY achievable.**

**What is achievable with high confidence — the compositor boots and runs.**
Every one of the 32 `gco*` imports is an `R_ARM_JUMP_SLOT` that `LD_PRELOAD`
can win; all 6 fbdev ioctls are answerable from a shadow framebuffer; the
galcore version query is a single `gcoOS_DeviceControl(…,0x7530,…)` with
`buf[0]=38`; `access("/dev/galcore",6)` is interposable; libGAL has no
load-time galcore open; `gco2D_Flush` is already a no-op in stock. `winston`
core needs no GPU (its ioctls are evdev input only per `RE-APPSHOW.md §2.2`).
Therefore winston should reach its event loop and emit (at least black) NACF
frames. This is a **real OS compositor**, not a mock.

**What is NOT established — real, non-black app pixels.**
A CPU blit is possible **only for `wl_shm` client buffers**, where a
CPU-readable RGB/A pointer (`wl_shm_buffer_get_data`) flows through
`wlxs_output_create_buffer` → plugin `create_buffer` → `gcoSURF_SetBuffer`'s
`logical` argument. The stock QtQuick/QML apps use `-platform wayland` with
Qt 5.5, which requires OpenGL ES2; they most plausibly attach Vivante
`wl_viv`/EGL buffers, whose only descriptor is a **GPU physical address** with
no CPU mapping. For those, `gcoSURF_Lock` has nothing readable and the blit
produces black/garbage. The ivi-shell path (`libwlxs-ivi.so` + winston core
`[r3+0x18]` vtable) exposes CPU pixels only in the shm branch.

### Single biggest reason

> **The CPU-blit shim needs a `wl_shm_buffer_get_data()` pointer, but the stock
> QtQuick clients most likely attach Vivante `wl_viv`/EGL GPU buffers (physical
> address only); the compositor core routes those through a separate vtable
> (`[r3+0x18]`) that never exposes CPU-readable pixels.** Forcing software
> rendering is a change to the *client launch environment*, not something the
> shim alone can deliver — and Qt 5.5 QtQuick has no proven software backend
> in this rootfs.

### Every unknown (must be resolved by experiment)

1. **Buffer type of real apps** (`wl_shm` vs `wl_viv`/EGL). Static evidence is
   ambiguous; `libQt5WaylandClient.so.5` has both backends. Decides everything.
2. Whether `gcoSURF_SetBuffer`'s `logical` arg (`[r5+0xe8]`) is non-NULL for the
   buffers the stock apps attach.
3. **Source→2D-engine binding** (§4.4) is inferred, not disassembled; the
   plugin's real path goes through libGAL internals the shim cannot see.
4. Front/back page polarity of `FBIOPAN_DISPLAY` (`yoffset` 0↔720) — which page
   holds the just-rendered frame.
5. Exact `gceSURF_FORMAT` enum values (211/212/210/300/313/0x12f/0x139) and
   the plugin's `NEED_CONVERSION` decisions — our blit assumes 32bpp XRGB or
   16bpp RGB565; a YUV/tiled format would produce garbage.
6. Whether `gcoSURF_QueryFormat`'s out-struct must be filled with specific
   values (we return a plausible 32bpp block) to avoid a plugin error path.
7. Exact fbdev `var.activate`/`vmode`/`yres_virtual` values the plugin expects
   beyond the verified `yres_virtual ≥ 2·yres` and `activate |= 16`.
8. Whether `gcoOS_InitLocalDisplayInfo` must populate more fields than the
   `0x31415926` cookie + W/H (its real body calls `gcoWL_GetDisplay`).
9. Whether the `vsync_worker` pthread barrier tolerates `WAITFORVSYNC`
   returning immediately (it should — the loop at `0x2684` re-arms).
10. Whether any **other** process in winston's address space (e.g. a loaded
    `libEGL`) opens `/dev/galcore` directly (winston's DT_NEEDED does not list
    libEGL/libGLESv2, so unlikely).
11. Whether the 320-byte (plugin) vs 328-byte (kernel) `gcsHAL_INTERFACE` skew
    matters — it does not if we intercept at `gco*` level, but could if a
    libGAL-internal `ioctl` path is reached.
12. NACF polarity: which of the two observed layouts the deployed viewer uses,
    and whether a second writer on the bridge socket is safe (option 1 in
    `viv_nacf.c` avoids it).

### Symbols that could NOT be fully implemented (honest)

All 32 are **declared and stubbed**; these are only *partially* faithful because
their semantics are libGAL-internal state we cannot observe:

- `gco2D_SetGenericSource`, `gco2D_EnableAlphaBlendAdvanced`,
  `gco2D_SetPixelMultiplyModeAdvanced`, `gco2D_SetSourceGlobalColorAdvanced`,
  `gco2D_SetTarget`, `gco2D_SetClipping` — recorded as flags; the real blend
  equations / generic-source register programming are not reproduced (we do a
  src-over approximation).
- `gco2D_FilterBlitEx2` — nearest-neighbour scale only; no Vivante filter kernel.
- `gcoSURF_QueryFormat`, `gcoSURF_CopyPixels` — plausible 32bpp / straight
  `memcpy`; no tiled/YUV/compressed format handling.
- `gcoSURF_SetWindow`, `gcoSURF_GetTiling`, `gcoSURF_GetColorType` — recorded /
  plausible values only.
- `gcoOS_DeviceControl` non-version sub-commands — generic success with zeroed
  status; we deliberately do **not** parse the 328-byte HAL command stream.
- `gcoOS_InitLocalDisplayInfo` — cookie + geometry only.
- The **source-binding helper** `viv_shim_bind_source()` is an inference (§4.4).

### Hard blockers (checked, NOT present)

- Plugin passes GPU physical addresses → **partially**: it passes BOTH physical
  and logical to `gcoSURF_SetBuffer`; the shim uses logical. Physical is never
  dereferenced.
- Contiguous-memory / dma-buf / DRM requirement → **no** `drm*`, `dma_buf*`,
  `EGL*` imports in the plugin; only `/dev/fb0` mmap + `wl_viv` global.
- ivi-shell never exposes CPU-readable pixels → **false for wl_shm clients**
  (verified `wlxs_output_create_buffer` branch), unknown for `wl_viv` clients.
- `0x7531` / complex HAL command stream → intercepted at `gco*` level, so never
  parsed.

### Minimum proof (milestones, in order)

1. **Console marker from winston** — `wlxs_viv_output_plugin_init` returns
   success and winston logs its normal startup (proves all 32 interpositions,
   `access`, fbdev ioctls, version query are accepted). Cheapest, highest value.
2. **A NACF frame with non-black pixels** — proves the shadow fb, the blit (or
   the plugin's `memcpy` fallback), the CPU-readable source, and the streaming
   all work. This is the decisive milestone.
3. **A real wayland app attaching** — launch a stock `-platform wayland` app
   against winston and observe an `ivi_surface`/`wl_buffer` attach in the shim
   plus the app's pixels in the frame. Proves the whole stock path.

### Effort estimate

| Phase | Work | Effort |
|---|---|---|
| Build the shim + link correctly (`-nostdlib`, no `-z now`) | ~1200–1800 lines C, ABI tuning | 2–4 days |
| Milestone 1 (winston boots) | iterate on ioctl/version responses, fbdev var fields | 3–5 days |
| Milestone 2 (non-black frame) | source binding, format conversion, page polarity, NACF wiring | 1–2 weeks |
| Milestone 3 (real app attaches) | force/investigate `wl_shm` for QtQuick, ivi attach, D-Bus/systemd services | 2–4 weeks, **high risk** |
| Total to a credible "real compositor" demo | — | **~4–8 weeks**, gated on unknown #1 |

---

## 6. Ordered experiment plan (all inside the disposable QEMU snapshot)

1. **Static pre-check (done here).** Confirm 32 JUMP_SLOTs, 6 fbdev ioctls,
   `access("/dev/galcore",6)`, no libGAL constructor opening galcore. ✔
2. **Build** `libVivShim.so` per `build.sh` on the host (`zig cc`), verify
   `file`/`nm -D`/no BIND_NOW. Do NOT run QEMU until step 3.
3. **Milestone 1 — boot winston.** Stage the shim + a `compositor.conf` in the
   guest overlay; start `LD_PRELOAD=libVivShim.so /usr/bin/winston`. Expect
   winston's startup log. If it aborts at `access`/version/fbdev, add
   `viv_shim` trace prints (to the serial console) at each interposed function
   and fix the response. This proves compositor startup.
4. **Dump the shadow fb.** Add a PPM sink (`viv_nacf.c` fallback) on every
   `FBIOPAN_DISPLAY` / `gcoHAL_Commit`. Confirm frames are emitted and are
   black (expected with no client) but non-empty. Confirms the fbdev path.
5. **Attach a known `wl_shm` client FIRST.** Before trying stock QML, run a tiny
   wayland client that attaches a `wl_shm` buffer with a test pattern (the
   diagnostic lane already has probe utilities). This isolates unknown #1: if
   the pattern appears in the NACF frame, the CPU-blit path is proven
   end-to-end; if not, debug source binding (unknown #3) and format (unknown #5).
6. **Milestone 2.** With the shm probe pattern visible, wire NACF to the real
   viewer (option 1 in `viv_nacf.c`) and confirm a non-black composed frame on
   the macOS viewer.
7. **Milestone 3 — stock app.** Launch one stock `-platform wayland` app
   (e.g. `HMIInternalApplication`) with the existing D-Bus/service scaffolding
   from the RT lane; observe whether its `ivi_surface` attaches a `wl_shm` or a
   `wl_viv` buffer (add a trace in the shim on `gcoSURF_SetBuffer`'s `logical`
   pointer being NULL). If `wl_viv`, the CPU shim cannot read its pixels —
   that is the hard blocker and the experiment must pivot to forcing software
   rendering (or accept "partially": real compositor, real window management,
   diagnostic content only).
8. **Document** which of the 12 unknowns were resolved; update this note.

---

## Appendix — evidence files (all in `decomp/viv-shim/`, read-only analysis artifacts)

| File | Contents |
|---|---|
| `wlxs-viv-output.asm`, `libGAL.asm` | fresh Apple-LLVM `objdump -d` with machine bytes |
| `viv_elf.py`, `viv_calls.py`, `viv_ioctl.py`, `viv_prologue.py` | ELF32/relocation/call-site/ioctl/prologue parsers |
| `gco_imports.txt`, `got_relocs.txt`, `gco_symbol_table.txt` | 32 imports, JUMP_SLOT table, full PLT/GOT/callsite table |
| `gco_callsites_brief.txt`, `gco_callsites_full.txt`, `ctx_*.txt` | all 56 call sites with argument-setup contexts |
| `plugin_ioctls.txt`, `libGAL_ioctls.txt`, `galcore_cmd_consts.txt` | ioctl call sites + resolved cmd constants |
| `galabi_surf.txt`, `galabi_2d.txt` | libGAL exported-function prologues (ABI derivation) |
| `viv_shim.h`, `viv_shim.c`, `viv_surf.c`, `viv_2d.c`, `viv_nacf.c` | prototype C shim (32 symbols + interposition) |
| `build.sh`, `README.md` | zig cc recipe and directory guide |

Read-only sources: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/bin/winston`,
`usr/lib/libwlxs-viv-output.so`, `usr/lib/libGAL.so`, `usr/lib/libwlxs-ivi.so`,
`usr/lib/libwayland-viv.so.0.0.0`, `usr/lib/libQt5WaylandClient.so.5`,
`usr/lib/qt5/plugins/platforms/libqwayland-{generic,egl}.so`,
`etc/wayland/compositor.conf`,
`lib/modules/3.10.53.../kernel/drivers/mxc/gpu-viv/galcore.ko`.
Prior notes: `RE-APPSHOW.md §2`, `REAL-COMPOSITOR.md`, `REALTIME-EMU.md`.
