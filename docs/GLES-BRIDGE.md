# Wave 4 GLES bridge foundation

The default path stays Mesa 13 softpipe → Wayland wl_shm → Winston → fb0.
Nothing loads this client automatically. The Python backend validates commands
and allocates synthetic handles. A successful harness swap only increments a
counter. No pixels, speedup, live QEMU run or GPU compatibility are claimed.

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
dedicated thread and reads it back as top-down BGRA8. On macOS supply a trusted
ANGLE distribution with Metal support. Run the optional pixel test with
`NAC_TEST_GLES=1 NAC_GLES_LIBDIR=/path/to/angle python3 -m unittest discover -s tests -p test_gles_offscreen.py`.
If the libraries use @rpath, provide the same directory in DYLD_LIBRARY_PATH
for this process. Linux defaults to system EGL and GLES with a surfaceless
display. The test checks row direction and channel order using a scissored
clear. It does not exercise Qt, the guest transport or the HMI. The host
context is deliberately isolated from the validation protocol until real
guest GL dispatch and presentation are available.

## Contract

Use one dedicated connected stream socket per session, one calling thread,
and one host `Session().serve(sock)` per connection. The host owns its socket.
The caller owns the guest fd and must close it on retirement. Set
`NAC_GLES_BRIDGE=1` and call `ng_start(&client, fd, NG_CORE | NG_HARNESS)`
for validation only. Production must request NG_RENDER instead of NG_HARNESS.
The harness rejects that request. Add NG_UINT_INDICES if required and enable
`Session(uint_indices=True)` in tests. Unknown extensions require softpipe.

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
owns the socket. Call `ng_attach(-1)` before closing it. No launcher enables
this. A failed handshake leaves only the real next calls active.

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
leaves softpipe bytes intact. Only the offline fixture calls these hooks.
Stock Mesa still uses host-only SWAP when the mirror is active.
Do not enable this for arbitrary GLES workloads.
Run `python3 -m unittest discover -s tests -p 'test_gles*.py'` for offline
checks including the next-library fixture and ARM build when assets exist.
With `NAC_TEST_GLES=1` and `NAC_GLES_LIBDIR` pointing to ANGLE, the fixture
also sends a triangle through the mirror and verifies interior and background
pixels from the host's 32×32 BGRA capture.

## Integration sequence

1. Check guest kernel support and machine wiring for virtio-vsock. Otherwise
   connect a dedicated virtio-serial port to a private QEMU socket chardev
   and relay through a guest socket pair. The C transport uses send/recv,
   so a raw serial fd needs an adapter. Bound host idle time and session
   resources, and invalidate sessions across snapshot restore.
2. Extend dispatch to eglGetProcAddress and full context lifetime.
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
