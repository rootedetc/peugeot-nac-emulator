# Winston fbdev design — `libwlxs-viv-output.so` RE + two build options

- Date: 2026-12-12 · Lane: `zeron/dec12-w60-winston-fbdev` (w60)
- Method: **offline static RE only** (ELF parsing + `objdump -d` on the unpacked
  rootfs). No QEMU was run, nothing was flashed, no firmware bytes were edited.
- `vehicle_tested=false` · `installable=false` · `installability_verified=false`
- Companion material (not opened here, per lane rules): REPORT.md,
  notes/EXPLOIT-AND-PAYLOADS.md.

## 1. Artifacts & SHA-256 (verified with `shasum -a 256`)

Base: `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/` (NAND rootfs;
`firmware/` in the worktree is a symlink to `/Users/marko/Documents/peugeot/firmware`).

| File (relative to base) | Size | SHA-256 |
|---|---|---|
| `usr/bin/winston` | 123,384 | `8aa49a085fd17a0d8fddc2f704ddf45a15df0d24e930a932d0b47d75f682eb27` |
| `usr/bin/wayland-viv-compositor` | → symlink to `winston` (same sha) | `8aa49a08…f682eb27` |
| `usr/lib/libwlxs-viv-output.so` | 115,476 | `27bbda47d3488ced2ac08a1fdb2e81dd43a44f1aa7d050f3d015101df5f0b221` |
| `usr/lib/libwayland-viv.so.0` | — | `89863624c5e12568bc8d994f2d0d7054e630ff9150af588686e6976ffa7fed18` |
| `usr/lib/libGAL.so` | — | `3bc05cc3ab043eedc6047ac7a599a681eec9b580b13f5e99ee47a77504f4af71` |
| `usr/bin/DispMgrDaemon` | 193,856 | `6862c0bd39761c2aec6bfddba6e9c014ee65121641d265d7d1563a22a7f9c7b1` |
| `usr/bin/ovip/UIFramework/ZoneManagement/SurfaceManager` | 22,656 | `09f538689f670fad304f9e47188407bf365fb1a8ec37007ec3215e767d824539` |
| `etc/wayland/compositor.conf` | — | `aa5e6e8c6e1b15c97c0e9d973ef0cebebf27fa603a735d67a657a5425c1d0690` |
| `lib/systemd/system/wayland.service` | — | `7f535fd6b4fe0dc9e4668e5a91c3e28624b213ac59b78148431211dafd9426b1` |
| `lib/systemd/system/wayland.service.d/wayland-patch.conf` | — | `36aa165d8d9d0327e2da3d9f1e38d0616f265c104a46e762ee6fe0de142d46ae` |
| `usr/bin/poll-for-path` | — | `a24f681e08ce41c4ce1efeb735f28fd70bc47f35f4aa332488ba80867f112de5` |

Identical copies of `wayland.service` (+`.d/wayland-patch.conf`) also exist under
`usr/lib/systemd/system/` and `etc/systemd/system/` (not re-hashed; canonical one
hashed above). All binaries are `ELF 32-bit LSB, ARM EABI5, armhf
(/lib/ld-linux-armhf.so.3)`, stripped. The plugin has a `.gnu_debuglink` — a
separate debug file may exist in the vendor tree (lead for later RE).

## 2. Recorded facts (verified)

### 2.1 `wayland.service` + `wayland-patch.conf` — the galcore gate

`wayland.service` (Continental, 2014):

```ini
[Service]
Type=notify
EnvironmentFile=-/etc/default/wayland
EnvironmentFile=-/etc/default/tslib-egalax
ExecStart=/usr/bin/wayland-viv-compositor
SyslogIdentifier=WESTON
WatchdogSec=10
NotifyAccess=main
[Unit]
ConditionPathExists=!/run/prohibit_service_start
OnFailure=recovery@%p:6.service
WantedBy=oip-cpi-mandatory.target   (in [Install])
```

Drop-in `wayland.service.d/wayland-patch.conf`:

```ini
ExecStartPre=/bin/sh -c "/usr/bin/poll-for-path 50 /dev/galcore ; ls -l /dev/galcore ;
  /bin/chown root:video /dev/galcore /dev/fb0 ; /bin/chmod g+r+w /dev/galcore /dev/fb0 ;
  ls -l /dev/galcore"
ExecStartPost=/bin/sh -c ' echo $(pidof wayland-viv-compositor) > /sys/fs/cgroup/cpu/luc/cgroup.procs ; /bin/ls -l /dev/galcore;'
```

**The `/dev/galcore` check is `poll-for-path 50 /dev/galcore` in ExecStartPre**
(it waits in a `nanosleep` loop — its only interesting string — then `chown`/
`chmod`s both `/dev/galcore` and `/dev/fb0` for `root:video`). Inference: if the
path never appears, ExecStartPre fails the unit and `recovery@wayland:6.service`
fires. **Consequence: any option must make `/dev/galcore` exist as an openable
path, even if nothing else needs it** — this applies to option A too. Exact
`poll-for-path` exit-code semantics unverified (tiny binary, not disassembled
this pass).

`Type=notify` + `WatchdogSec=10`: the compositor must `sd_notify(READY=1)`
within 10 s and keep pinging — a software-blit design must be fast enough (fine
at WVGA in QEMU, but note it).

### 2.2 `compositor.conf` — what the compositor loads

Key lines (XS Embedded config):

```ini
fb = /dev/fb0
plugin = ivi, viv-output, xkb, screenshooter, notify
output-0-geometry = 160, 90
opaque-surface-pattern = WelcomeSurface:NavigationAppHMILibMap-1:...:NaviMiddleware
```

Plugin-name → file mapping (evidence: `libwlxs-ivi.so`, `libwlxs-viv-output.so`,
`libwlxs-xkb.so`, `libwlxs-screenshooter.so`, `libwlxs-notify.so` all exist in
`/usr/lib`; the conf names match the file names exactly): the compositor
`dlopen`s `libwlxs-<conf-name>.so` for each name (inference from the 1:1
correspondence; the literal dlsym-name construction in winston not yet
disassembled — see unknowns).

### 2.3 `winston` = the compositor core

`/usr/bin/wayland-viv-compositor` is a **symlink to `winston`** (same SHA-256).
So "winston" is the Continental/XS Wayland compositor; the service name in the
watchdog context is the wayland-viv-compositor persona. winston's DT_NEEDED:
`libwayland-server.so.0, libpng15.so.15, libmtdev.so.1, libdl.so.2, libm.so.6,
librt.so.1, libgcc_s.so.1, libc.so.6` — **no libGAL, no galcore symbols** in its
imports; it holds a `libGAL.so` / `%s/libGAL.so` / `/usr/lib/libGAL.so` string
set, i.e. it `dlopen`s libGAL at runtime (3D path) rather than linking it.

The plugin's `wlxs_*` imports (regions, buffers, config, log, views — see 2.4)
are **not** exported by `libwayland-viv.so.0` (verified: zero `xs_*`/`wlxs_*`
defined dynsyms there). Inference: they resolve from winston's own dynamic
symbol table when it `dlopen`s the plugin (winston must be linked
`--export-dynamic`; exact flag unverified but it is the only remaining provider).
The plugin-ABI owner is therefore winston itself.

### 2.4 `libwlxs-viv-output.so` — the fbdev output plugin

Built from `wlxs-fb-output.c` (fini symbol keeps the old name:
`wlxs_fb_output_plugin_fini` while init/info were renamed for `viv-output`).

DT_NEEDED: `libwayland-server.so.0, libwayland-viv.so.0, libGAL.so, libdl,
libm, libgcc_s, libpthread, libc`.

Exports (dynsym, value/size verified):

| Symbol | Kind | Value | Size |
|---|---|---|---|
| `wlxs_viv_output_plugin_init` | FUNC | 0x016054 | 3080 |
| `wlxs_fb_output_plugin_fini` | FUNC | 0x0184c8 | 324 |
| `wlxs_viv_output_plugin_info` | OBJECT | 0x023d6c | 12 |
| `xs_output_interface` | OBJECT | 0x0239bc | 24 |
| `xs_output_control_interface` | OBJECT | 0x0239ec | 24 |

**Interface struct layout (from size + `.rel.dyn` relocations inside each
object):** both interface objects are 24 bytes = 6 × u32 with **exactly two
R_ARM_RELATIVE function-pointer slots at word indexes 0 and 3**; words 1, 2, 4,
5 are non-relocated scalars. So, verbatim:

```
struct xs_output_interface        { fn @+0x00; u32 @+0x04; u32 @+0x08; fn @+0x0c; u32 @+0x10; u32 @+0x14; }
struct xs_output_control_interface{ fn @+0x00; u32 @+0x04; u32 @+0x08; fn @+0x0c; u32 @+0x10; u32 @+0x14; }
struct wlxs_viv_output_plugin_info{ 3 relocated pointer words (12 B) — likely 3 char* descriptors }
```

The *member semantics* (what the two function pointers receive/return, what the
scalars mean) are **unknown** — only the layout is verified. `plugin_init`
(3,080 B) is the big one; its PLT-call sequence (in order, deduped, from
disassembly):

```
wcalloc_real → access → gcoOS_InitLocalDisplayInfo → wlxs_log → free
→ gcoHAL_Get2DEngine → wlxs_log → free
```

i.e. alloc state → check the fb device path → initialise the GAL display layer
(this is where libGAL touches galcore) → acquire the 2D engine. The per-output
fb setup lives in the functions reached via the interface table
(`wlxs_output_init`, `wlxs_output_repaint`, `wlxs_output_post_frames`,
`wlxs_output_create_buffer` — all referenced by name in rodata/assert strings).
`_fini`/plugin_fini: free buffers → wait barrier → join vsync thread → remove
event source → `close` → free → `wl_global_destroy`.

**fbdev call flow** (assert/log strings + direct imports, ordering inferred):

1. `open` the configured fb device (`fb = /dev/fb0`) + `ioctl`s:
   `FBIOGET_VSCREENINFO`, `FBIOPUT_VSCREENINFO`, `FBIOGET_FSCREENINFO`,
   `FBIOBLANK`; `mmap` the fb (`fb->mem`, `fb->fsi.line_length`,
   `fb->fsi.smem_start`, `fb->vsi.xres_virtual/yres_virtual`).
2. It **also opens `/dev/galcore` itself** — strings `/dev/galcore` and
   `"failed to open /dev/galcore: %m"` @0x01acf0/0x01ad00 (presence check /
   early abort; the fd's further use is an open question).
3. GAL 2D pipeline: `gcoSURF_SetBuffer(surf, gcvSURF_BITMAP, format,
   fb->fsi.line_length, fb->mem, fb->fsi.smem_start...)` wraps the fb mmap as a
   GAL surface; `gcoSURF_SetWindow(surf, 0, 0, xres_virtual, yres_virtual)`;
   per-frame `gco2D_SetTarget/SetClipping/SetSource/SetGenericSource/
   SetPixelMultiplyModeAdvanced/EnableAlphaBlendAdvanced(gcvSURF_PIXEL_ALPHA_STRAIGHT…)
   /FilterBlitEx2/Blit/Flush`, plus `gcoSURF_CopyPixels(buffer->surf, dest, x,
   y, 0, 0, w, h)` and `gcoSURF_MapUserSurface` for shm buffers;
   `gcoHAL_Get2DEngine`/`gcoHAL_Commit` bracket the stream.
4. Display + vsync: `FBIOPAN_DISPLAY`, then i.MX `MXCFB_WAIT_FOR_VSYNC` from a
   dedicated `vsync_worker` thread (pipe + `pthread_barrier_init/wait`, strings
   `vsync-worker: output-%d …`, `trigger_vsync`), gated by a config key whose
   literal is `output-x-vsync` (pattern `output-%d-vsync`, inference).

**Exact libGAL import list (32 symbols, all of them, verified from .dynsym):**

```
gco2D_Blit, gco2D_DisableAlphaBlend, gco2D_EnableAlphaBlendAdvanced,
gco2D_FilterBlitEx2, gco2D_Flush, gco2D_SetClipping, gco2D_SetGenericSource,
gco2D_SetPixelMultiplyModeAdvanced, gco2D_SetSource,
gco2D_SetSourceGlobalColorAdvanced, gco2D_SetTarget, gcoHAL_Commit,
gcoHAL_Get2DEngine, gcoOS_DeviceControl, gcoOS_InitLocalDisplayInfo,
gcoSURF_Construct, gcoSURF_ConstructWrapper, gcoSURF_CopyPixels,
gcoSURF_Destroy, gcoSURF_GetAlignedSize, gcoSURF_GetColorType,
gcoSURF_GetFormat, gcoSURF_GetSize, gcoSURF_GetTiling, gcoSURF_Lock,
gcoSURF_MapUserSurface, gcoSURF_QueryFormat, gcoSURF_ReferenceSurface,
gcoSURF_SetBuffer, gcoSURF_SetColorType, gcoSURF_SetWindow, gcoSURF_Unlock
```

Wayland-side imports (20): `wl_buffer_interface, wl_client_post_no_memory,
wl_display_get_event_loop, wl_event_loop_add_fd, wl_event_loop_add_idle,
wl_event_source_remove, wl_global_create, wl_global_destroy, wl_output_interface,
wl_resource_create, wl_resource_destroy, wl_resource_get_user_data,
wl_resource_post_event, wl_resource_post_no_memory, wl_resource_set_implementation,
wl_shm_buffer_get, wl_shm_buffer_get_data, wl_shm_buffer_get_height,
wl_shm_buffer_get_stride, wl_shm_buffer_get_width` (from libwayland-server) plus
the winston-provided `wlxs_*` helpers (`wlxs_log, wlxs_config_get_int,
wlxs_config_get_string, wlxs_config_has_any, wlxs_region_*, wlxs_buffer_*,
wlxs_output_*, wlxs_view_*, wlxs_compositor_frame_update, wlxs_load_image, …`).
Direct libc imports relevant to the flow: `open, close, ioctl, mmap, munmap,
memcpy, memset, access, pipe, pthread_*, read, write, perror, strerror`.

### 2.5 `libGAL.so`, `libwayland-viv.so.0`, `DispMgrDaemon`, `SurfaceManager`

- `libGAL.so` imports `gcoWL_GetDisplay, gcoWL_CreateGhostBuffer,
  gcoWL_ReleaseDisplay` (Vivante↔Wayland glue, provided by libwayland-viv) and
  carries strings `/dev/galcore` and `/dev/graphics/galcore` — libGAL is the
  component that actually opens the galcore kernel driver.
- **`DispMgrDaemon` and `SurfaceManager` have zero GAL/galcore/fb imports and
  zero galcore//dev/fb*/FBIO strings** (verified by dynsym + string scan).
  They need nothing from libGAL or galcore directly; they ride on the platform
  (glib/D-Bus/persistence/DLT for DispMgrDaemon; Qt5/ZoneManagement for
  SurfaceManager). Any galcore requirement they have is indirect, via the
  compositor being up.

## 3. Option A — new open `libwlxs-fbdev-output.so` plugin (no libGAL)

Idea: write our own output plugin implementing the vendor plugin ABI, with
software blits straight into `/dev/fb0`. Conf line becomes e.g.
`plugin = ivi, fbdev-output, xkb, screenshooter, notify`.

Build steps (concrete):

1. Cross-toolchain: `arm-linux-gnueabihf-gcc` (glibc 2.18-era sysroot from the
   rootfs in `firmware/w4-44.07.33.32/unpacked/...`), `-marm -mfpu=neon
   -mfloat-abi=hard -shared -fPIC -Wl,-soname,libwlxs-fbdev-output.so`.
2. Implement exports (names derived from the conf name `fbdev-output` →
   `wlxs_fbdev_output_plugin_init/_plugin_info`; also export a
   `..._plugin_fini`): `plugin_info` = 12-byte, 3-pointer object; both
   interface objects = 24-byte, 6-word tables with function pointers at +0x00
   and +0x0c (verified layout) — the two fn slots in
   `xs_output_interface` are the output-creation/teardown hooks winston calls
   (semantics to be confirmed by disassembling the call sites in winston first —
   do not guess).
3. Software renderer: read client `wl_shm` buffers via the imported
   `wl_shm_buffer_*` API, `memcpy`/NEON-blend into the mmap'd fb0, honouring
   `opaque-surface-pattern`; `FBIOPAN_DISPLAY` per frame; emulate vsync with a
   timer source (`wl_event_loop_add_fd` on a pipe, mirroring the stock
   vsync_worker shape).
4. Deploy via the existing guest-runtime overlay mechanism
   (`emulator-rt/guest/stock-overlay/` — `prepare.sh`, `mask.list`; already the
   place where galcore is referenced by prior lanes) — drop the .so in, patch
   the `plugin =` line, and keep the galcore stub from §4-B anyway, because
   `wayland-patch.conf`'s ExecStartPre polls for `/dev/galcore` regardless.

Pros: no GAL/GLES surface at all; smallest runtime deps; fully deterministic.
Cons: **highest ABI risk** — the semantics of the two 6-word interface vtables,
the `plugin_info` contract and the fini lookup are unverified; needs a
`compositor.conf` edit (shipped config) in the overlay; and it still needs
`/dev/galcore` to exist for ExecStartPre, so "no galcore" only holds for the
driver, not the path.

## 4. Option B — software `libGAL` 2D shim + `/dev/galcore` stub device

Idea: keep **every shipped binary byte-identical** (winston, the stock
`libwlxs-viv-output.so`, DispMgrDaemon, SurfaceManager, both service files,
compositor.conf) and swap the ground truth under the plugin: a drop-in
`libGAL.so` that implements the 32 imported symbols in software, plus an
openable `/dev/galcore` node so ExecStartPre and the plugin's own
`open("/dev/galcore")` succeed.

Key ABI insight (why this is safer than it sounds): the plugin treats every
gcoSURF/gcoHAL handle **opaquely** (it only passes them back into gco* calls,
with scalar/enum arguments visible in the assert strings). A shim may therefore
define its own internal surface structs; the only cross-binary values that must
match the vendor build are the **enum constants** (`gcvSURF_*` formats,
`gcv2D_*` modes, `gcvSTATUS` codes) — enumerable from the plugin's disassembly
and error strings in a follow-up pass.

Build steps (concrete):

1. `gal_shim.c` implementing exactly the 32 symbols of §2.4:
   - `gcoHAL_Get2DEngine` → return a singleton context; `gcoHAL_Commit` → run
     the queued 2D ops synchronously, return `gcvSTATUS_OK`.
   - `gcoOS_InitLocalDisplayInfo` / `gcoOS_DeviceControl` → no-op success
     (fb geometry comes from the plugin's own fbdev ioctls, not from GAL).
   - `gcoSURF_Construct/ConstructWrapper/SetBuffer/SetWindow/Lock/Unlock/
     MapUserSurface/CopyPixels/…` → plain struct + CPU pointers (the fb
     "surface" is already a CPU mapping the plugin hands to us via SetBuffer).
   - `gco2D_*` → software ops on CPU pointers: `Blit`/`FilterBlitEx2` as NEON
     copy / box-filtered stretch with the selected blend modes
     (STRAIGHT alpha blend, pixel-multiply disable); setters store state.
   - Match the `gcvSTATUS_OK`/error enum values and the `gctSURF_FORMAT`
     values the plugin compares (extract exact values from plugin disasm —
     small bounded set: A8R8G8B8/X8R8G8B8/RGB565-class).
2. Compile: `arm-linux-gnueabihf-gcc -shared -fPIC -Wl,-soname,libGAL.so
   -mfpu=neon -mfloat-abi=hard gal_shim.c -o libGAL.so`; stage it into the
   guest overlay so it shadows `/usr/lib/libGAL.so` for the compositor
   (overlay mechanism as in §3.4 — no image bytes touched; the shipped
   `libGAL.so` remains on disk and on the real filesystem untouched).
3. `/dev/galcore` stub: make the path exist and be openable before
   `wayland.service` runs — e.g. create a char device in the guest init
   (`mknod /dev/galcore c 1 3` — the null-device clone: `open/close` succeed,
   ioctls return ENOTTY, which is fine as long as no component issues galcore
   ioctls — true for our shim by construction, and for DispMgrDaemon/
   SurfaceManager per §2.5). If the plugin's own galcore `open` turns out to be
   followed by real ioctls (open question below), escalate to a tiny stub char
   driver for the emulator kernel — **never on the real target**
   (`vehicle_tested=false`); the null-clone is a QEMU-lane-only measure.
4. Boot: `wayland.service`, `wayland-patch.conf`, `compositor.conf`, `winston`,
   the stock plugin, DispMgrDaemon, SurfaceManager all run unmodified; the
   plugin opens `/dev/fb0` + `/dev/galcore`, GAL calls land in the shim, blits
   land in the fb mapping, `FBIOPAN_DISPLAY` shows the frame; `sd_notify`
   watchdog satisfied as long as the software blit keeps up (WVGA OK; measure
   with the boot bench once a QEMU lane is allowed to run).

Pros: zero shipped-file edits (strongest reading of "unmodified stack"); no
unknown plugin-ABI risk (we keep the vendor plugin); the 32-symbol surface is
fully enumerated today; DispMgrDaemon/SurfaceManager need nothing.
Cons: must honour GAL enum values exactly; software blit performance is on us;
if the plugin's galcore fd turns out to be used for real ioctls, a stub driver
is needed (still userspace-trivial on QEMU).

## 5. Recommendation

**Go with Option B (libGAL shim + galcore stub device), Option A as fallback.**

- The goal statement — unmodified `wayland.service` + `winston` +
  `DispMgrDaemon` + `SurfaceManager` on `/dev/fb0` — is met literally by B and
  not by A (A needs a compositor.conf edit and *still* a galcore path for
  ExecStartPre).
- B's unknown surface is bounded and enumerable (32 symbols, opaque handles);
  A's unknown surface is the vendor plugin ABI whose member semantics are
  still unknown (two 6-word vtables, only slot positions verified).
- Prior overlay lanes already touch galcore handling
  (`emulator-rt/guest/stock-overlay/mask.list`, `prepare.sh`, `xvfb.sh`,
  `guest/stock-initrd/init`, `guest/systemd-catchup.sh`,
  `guest/stock-sidecar.conf`, `tools`-side `nac_stream_bridge.c`) — integrate
  the galcore stub there rather than inventing a new mechanism.

## 6. Unknowns / next steps (do not assume; verify in a QEMU lane)

1. Semantics of the two function pointers (and 4 scalars) in
   `xs_output_interface` / `xs_output_control_interface`, and the 3-pointer
   `wlxs_viv_output_plugin_info` — needs winston call-site disassembly (or the
   `.gnu_debuglink` debug file, if it ships anywhere).
2. Exact dlopen/dlsym naming in winston (`libwlxs-<conf-name>.so`,
   `wlxs_<name>_plugin_init/_info/_fini?`) — inferred from the 1:1 conf/file
   mapping and exported names; `wlxs_fb_output_plugin_fini` vs conf name
   `viv-output` suggests fini lookup is optional or by another key.
3. Whether the plugin's own `/dev/galcore` fd is used beyond open (ioctls?) —
   decides if the null-clone stub suffices or a stub driver is needed.
4. Exact `gcvSURF_*`/`gcv2D_*`/`gcvSTATUS` enum values the plugin bakes in —
   bounded extract from plugin disasm before writing the shim.
5. `poll-for-path` exit semantics on timeout (presumed fail → recovery@ unit).
6. vsync path on the emulator's fb0 (MXCFB_WAIT_FOR_VSYNC unsupported on
   non-i.MX fbdev) — likely covered by the `output-%d-vsync` config key;
   verify behaviour in QEMU.
