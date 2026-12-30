# NGLS GLES2 mirror

Use the stock UI launcher with `--net --gles-bridge` through the usual QEMU
gate. The bridge explicitly enables both slirp address families so the
guest can resolve the IPv4 host alias 10.0.2.2. Connection setup makes up
to three attempts, with 100 and 200 ms backoff. On failure the console
reports socket readiness, pending socket error and guest network state.
A poll value of -2 or SO_ERROR of -1 means the operation was not run.
The switch leaves Mesa in control of guest handles, errors and Wayland
buffers. Config enumeration filters out RGBA components above eight
bits before applying the caller’s result limit. Without the switch the launcher does not build or preload this library.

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
deferred draw replays per thread and logs at powers of two. Set
`NAC_GLES_TRACE_CALLS=1` at build time to log every counted call. This
can be slow on the guest console. Unsupported commands retire the mirror
for the context because later frames may depend on the missing state.

`NAC_GLES_SKIP_SOFTPIPE=1` is read at guest build time or from the guest
environment. The conservative optimization defers the final buffer-backed
draw only with default framebuffer, full color mask and no scissor, depth or
stencil tests. A 1920x720 host frame with up to 32 solid horizontal bands
can replace that draw with scissored Mesa clears after full validation.
Other frames replay the draw so Mesa keeps a valid software buffer even
if Wayland rejects the attach. Frame transfers and uploads of at least
64 KiB have a 15 second deadline. A successful swap alone does not prove
presentation. Look for the guest post-copy `present nonuniform=1` event.
The tracker retains live buffer mappings across wl_shm_pool destruction
and releases them on the last buffer destruction.

Run `python3 -m unittest discover -s tests -p 'test_gles*.py'` offline.
Set `NAC_TEST_GLES=1` and the trusted library directory for GPU tests.
