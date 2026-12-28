# Wave 4 GLES bridge foundation

The default path stays Mesa 13 softpipe → Wayland wl_shm → Winston → fb0.
Nothing loads this client automatically. `NG_HARNESS` validates commands and
allocates synthetic handles; a successful harness swap only increments a
counter. `NG_RENDER` is an opt-in host-backed GLES2 renderer that executes the
validated stream in an offscreen EGL/GLES2 context and reads frames back on
`SWAP`. Guest Qt integration, presentation and live QEMU wiring are still not
enabled; no speedup or full GPU compatibility is claimed.

## Offline use

From the repository root, run

```sh
python3 -m unittest discover -s tests -p test_gles_bridge.py -v
emulator-rt/guest-src/nac_gles_bridge_client.build.sh /tmp/libNacGlesBridge.so
```

Tests build a native library with CC and use local socket pairs. The separate
ARM build uses Zig and Wave 4 eglibc from NAC_ASSETS (default
`$HOME/Documents/peugeot`) or NAC_GAL_ZIG and NAC_GAL_ROOTFS overrides.

## Host GLES readback

`tools/gles_bridge/offscreen.py` creates a bounded RGBA8 GLES2 pbuffer on a
dedicated thread and reads it back as top-down RGBA8 or BGRA8. On macOS supply
a trusted ANGLE distribution with Metal support. Run the optional pixel test
with `NAC_TEST_GLES=1 NAC_GLES_LIBDIR=/path/to/angle python3 -m unittest discover -s tests -p test_gles_offscreen.py`.
If the libraries use @rpath, provide the same directory in DYLD_LIBRARY_PATH
for this process. Linux defaults to system EGL and GLES with a surfaceless
display (falling back to `eglGetDisplay` if the platform extension is absent);
the pixel test runs automatically there when EGL/GLES initializes and skips
otherwise. The test checks row direction and channel order using a scissored
clear. It does not exercise Qt, the guest transport or the HMI.

## NG_RENDER host backend

`tools/gles_bridge/render_backend.py` implements the opt-in `NG_RENDER`
dispatcher. Select it explicitly with
`host_dispatch.Session(render=True, width=..., height=...)`,
`host_dispatch.Session(render=RenderBackend(w, h))` or
`host_dispatch.RenderSession(w, h)`. The default `Session()` still advertises
only `NG_HARNESS`; `NG_HARNESS` and `NG_RENDER` are mutually exclusive backend
bits. The offscreen context is created lazily on `NG_CREATE_CONTEXT`; a
missing EGL/GLES driver produces a clean error status (and session retirement)
rather than a host crash.

NGLS v1 has no shader-source or attribute-layout opcodes, so `NG_RENDER`
defines a fixed GLES2 pipeline over the existing commands:

- `NG_CREATE_SHADER(type)` compiles a standard GLES2 vertex or fragment shader.
- `NG_CREATE_PROGRAM` attaches the latest vertex and fragment shaders, binds
  attribute locations `aPos=0`, `aColor=1`, `aUV=2`, and links. Compile/link
  failures return `NG_INVALID` with details in `backend.last_error`.
- `NG_BUFFER_DATA` uploads VBO/EBO bytes; the latest `ARRAY_BUFFER` is used by
  draws. Vertices are 8 little-endian float32 values: position.xy,
  color.rgba, texcoord.uv.
- `NG_TEX_IMAGE` uploads RGBA8 level-0 data; the latest texture is bound to
  unit 0, with a 1x1 white fallback when no texture has been uploaded.
- `NG_DRAW_ARRAYS` and `NG_DRAW_ELEMENTS` rasterize into the pbuffer;
  element indices may be supplied inline.
- `NG_SWAP` reads back a bounded top-down RGBA8 frame (`backend.last_rgba`,
  `backend.last_bgra`, `backend.last_frame`). The bound is 16 MiB per frame and
  surfaces remain limited to 4096x4096 with at most 4194304 pixels.

One attacker/guest-facing socket still has one `Session().serve(sock)` on one
thread; close the renderer on that thread via session teardown.

## Contract

Use one dedicated connected stream socket per session, one calling thread,
and one host `Session().serve(sock)` per connection. The host owns its socket.
The caller owns the guest fd and must close it on retirement. Set
`NAC_GLES_BRIDGE=1` and call `ng_start(&client, fd, NG_CORE | NG_HARNESS)`
for validation only, or `NG_CORE | NG_RENDER` when the host has opted into
`RenderBackend`/`RenderSession`. Each host session advertises only its selected
backend and rejects the other; a harness session never advertises NG_RENDER.
Add NG_UINT_INDICES if required and enable `Session(uint_indices=True)` or
`RenderSession(..., uint_indices=True)`. Unknown extensions require softpipe.

See `tools/gles_bridge/protocol.h` for header, opcode and payload layouts.
Pass native argument words and a separate byte span to ng_call. Supply index
bytes in little-endian order. Buffer size follows from payload length. Texture
and buffer IDs are guest names scoped to the current context. Surface IDs are
opaque nonzero tokens assigned by the guest. The host tracks one current
context and draw/read pair. Session teardown releases all handles.

A zero C return disables the session on denial, invalid input, fork, I/O
failure or the one-second transaction deadline. Discard outputs and retire
the stream. Select Mesa before creating resources or recreate the entire
context and repaint from application state after loss. Never retry a swap
with uncertain completion or pass bridge handles to Mesa. The library signals
fallback to its caller. It does not interpose on EGL or migrate GL state.

## Integration sequence

1. Check guest kernel support and machine wiring for virtio-vsock. Otherwise
   connect a dedicated virtio-serial port to a private QEMU socket chardev
   and relay through a guest socket pair. The C transport uses send/recv,
   so a raw serial fd needs an adapter. Bound host idle time and session
   resources, and invalidate sessions across snapshot restore.
2. Add EGL/GLES dispatch including eglGetProcAddress and context lifetime.
   Preserve the Mesa ARM32 40-byte wl_egl_window layout and Vivante guard in
   nac_wayland_egl.c. Track surface IDs in a side table with resize and destroy
   events. Extend the protocol for surface sizes, shader source, compile/link,
   uniforms, bindings, vertex data, GL errors and deletion before enabling
   rendering. Batch commands after measuring synchronous round trips.
3. Map validated handles to offscreen GLES2 contexts on a host render thread.
   Select ANGLE Metal on macOS and EGL surfaceless/pbuffer on Linux with
   native GLES or ANGLE Vulkan. Probe actual extensions and advertise NG_RENDER
   only after a working presentation path exists.
4. Add a bounded frame return path with dimensions, stride, format and fences.
   First read back into released guest wl_shm buffers, handling orientation
   and channel conversion. Attach, damage and commit to the original surface.
   Keep Winston composition, GAL2D MMIO blits and LCDIF scanout separate.
   Correlate NAC_WLEGL and NAC_EGL_SWAP with compositor submissions and visible
   frames. Preserve application EGL errors and test disconnect recovery.

vehicle_tested=false, installable=false, installability_verified=false
