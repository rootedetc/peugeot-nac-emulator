# Wave 4 GLES bridge foundation

The default path stays Mesa 13 softpipe → Wayland wl_shm → Winston → fb0.
The default boot loads no bridge. `NG_HARNESS` validates commands and
allocates synthetic handles; a successful harness swap only increments a
counter. `NG_RENDER` is an opt-in host-backed GLES2 renderer that executes the
validated stream in an offscreen EGL/GLES2 context and reads frames back on
`SWAP`. Live guest Qt5 presentation and frame rate remain unverified.

## Experimental stock boot

On Linux with EGL/GLES2 installed, run

```sh
./run-native-qemu.sh --stock-ui --net --gles-bridge
```

On macOS set `NAC_GLES_LIBDIR` to a trusted ANGLE Metal directory first
(see below). `NAC_GLES_BRIDGE=1` is equivalent to the flag. Use a cold boot
with the GAL shim and libslirp. Snapshot modes are rejected. The launcher
starts a loopback-only listener on TCP 49562 and stops it on exit. Use a
trusted host and guest since local clients can submit shaders. The listener
allows eight sessions with a 30-second socket timeout.

Only opted-in Mesa service drop-ins preload the RAM-built dispatch library.
An eligible unshared ES2 context connects to 10.0.2.2:49562 via slirp.
The shader mirror targets 1920×720. The Wayland interposer requests BGRA8
before attach for tracked buffers. Size mismatches and failed readbacks
leave Mesa bytes intact. An incomplete mirror can still produce incorrect
pixels. This is diagnostic and makes no speedup claim.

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

The RenderBackend profile uses a fixed GLES2 pipeline.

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

For the guest shader mirror, select
`Session(offscreen_factory=lambda: Offscreen(w, h, libdir))`. This profile
accepts a harness handshake or a RENDER handshake with one ES2 context,
clear, shader source, linking, program selection, packed position pairs and
triangle draws. It does not support indexed draws or general uploads.
Both renderers accept extended SWAP for top-down BGRA8 readback. The packed
frame plus its 20-byte prefix must fit within 16 MiB. Select the profile
before connecting since HELLO does not distinguish their command sets.

One guest-facing socket still has one `Session().serve(sock)` on one
thread; close the renderer on that thread via session teardown.

## Contract

Use one dedicated connected stream socket per session, one calling thread,
and one host `Session().serve(sock)` per connection. The host owns its socket.
The caller owns the guest fd and must close it on retirement. Set
`NAC_GLES_BRIDGE=1` and call `ng_start(&client, fd, NG_CORE | NG_HARNESS)`
for validation only, or `NG_CORE | NG_RENDER` when the host has enabled
either renderer. A connection negotiates exactly one backend bit.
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

## Optional guest dispatch mirror

Build with `NAC_GLES_DISPATCH=1` using the same build script. Load before
globally visible EGL/GLES libraries, set `NAC_GLES_BRIDGE=1` and call
`ng_attach(connected_fd)` before creating a context on that thread. The caller
owns the socket. Call `ng_attach(-1)` before closing it. The stock opt-in manages its own sockets. A failed handshake leaves only the real next calls active.

Mesa receives each call once and owns guest handles, glReadPixels and presentation.
The mirror queries Mesa's compiled shader sources and live attribute zero at
draw time. It accepts a single unshared ES2 context with the version-only
attribute list, one surface, one shader pair and packed client float pairs.
Unsupported wrapped draws or transport errors retire the mirror. Unwrapped
symbols and proc-address calls go directly to Mesa, so other state changes
can make host captures incomplete. A cooperating presenter registers pools and buffers with
`nac_wlegl_track_pool` and `nac_wlegl_track_buffer` on the swap thread.
The shim keeps up to eight writable shared mappings of at most 16 MiB each
and 32 buffer records per thread. Keep backing files stable during swaps.
Drop buffers on destruction and drop pools before resize, unmap, destruction
or thread exit. Pool removal invalidates all associated buffers.

Call `nac_wlegl_before_attach` after filling a released ARGB8888 or XRGB8888
buffer, immediately before attaching it to the window's Wayland surface.
The bridge stages packed BGRA8 and copies complete rows only after success,
preserving padding. Always continue with the ordinary attach. A zero result
leaves softpipe bytes intact. The dispatch preload intercepts Wayland 1.3 marshal-array constructors
to call these hooks. Missed attaches use host-only SWAP.
Do not enable this for arbitrary GLES workloads.
Run `python3 -m unittest discover -s tests -p 'test_gles*.py'` for offline
checks including the next-library fixture and ARM build when assets exist.
With `NAC_TEST_GLES=1` and `NAC_GLES_LIBDIR` pointing to ANGLE, the fixture
also sends a triangle through the mirror and verifies interior and background
pixels from the host's 32×32 BGRA capture.

## Integration sequence

1. Verify the slirp handshake, buffer lifecycle and actual visible output
   on a cold guest boot. Measure transaction timeouts and frame rate.
2. Extend dispatch to eglGetProcAddress and full context lifetime.
   Preserve the Mesa ARM32 40-byte wl_egl_window layout and Vivante guard in
   nac_wayland_egl.c. Track surface IDs in a side table with resize and destroy
   events. Extend the protocol for surface sizes, shader source, compile/link,
   uniforms, bindings, vertex data, GL errors and deletion before enabling
   rendering. Batch commands after measuring synchronous round trips.
3. Correlate NAC_WLEGL and NAC_EGL_SWAP with compositor submissions and visible
   frames. Preserve application EGL errors and test disconnect recovery.

vehicle_tested=false, installable=false, installability_verified=false
