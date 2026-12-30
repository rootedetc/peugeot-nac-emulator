# NGLS GLES2 mirror

Use the stock UI launcher with `--net --gles-bridge` through the usual QEMU
gate. The switch leaves Mesa in control of guest handles, errors and Wayland
buffers. Without the switch the launcher does not build or preload this library.

On macOS set `NAC_GLES_LIBDIR` to a trusted directory containing ANGLE's
libEGL.dylib and libGLESv2.dylib. The optional sibling libmozglue.dylib is
loaded for browser builds that require it. No dylibs ship here.
`NAC_GLES_NATIVE=1` compiles a temporary C executor for consecutive scalar
commands and a fused vertical flip / red-blue swizzle. Python retains socket
framing, object maps and uploads. Failure to load the executor leaves the
Python path active. Both paths require Metal on macOS.

The launcher uses opcode 16 with the append-only command order in schema.py.
Legacy socket fixtures use the original opcodes unless `NAC_GLES_BATCH=1`.
Records hold a command number, inline byte count, fixed argument words and
exactly that many bytes without padding. A pointer word is always zero for
inline data. Only buffer-backed offsets cross as numeric offsets. Uploads
are copied before returning to the caller. Swap, flush, finish, readback,
context changes and the 16 MiB batch limit drain the queue. The original
SWAP reply carries top-down packed BGRA8, staged before touching Wayland shm.

The bridge supports one unshared ES2 context and one active window per
thread. Client vertex arrays, unencoded state changes and rejected batches
retire the mirror. Telemetry counts intercepted calls, draws, uploads and
fallback events per thread and logs at powers of two. A fallback count is
not an exhaustive inventory of extensions called after retirement.

`NAC_GLES_SKIP_SOFTPIPE=1` is read at guest build time or from the guest
environment. The conservative optimization defers the final buffer-backed
draw only with default framebuffer, full color mask and no scissor, depth or
stencil tests. A uniform 1920x720 host frame can replace that draw with a
Mesa clear, preserving a valid software buffer even if Wayland rejects the
attach. Other frames replay the draw. This does not bypass all software
rasterization. No acceleration or presentation is implied by a successful
EGL swap alone. Look for an active session and the guest present counter.

Run `python3 -m unittest discover -s tests -p 'test_gles*.py'` offline.
Set `NAC_TEST_GLES=1` and the trusted library directory for GPU tests.
