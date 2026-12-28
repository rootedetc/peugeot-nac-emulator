"""Offline cross-language checks. Rendering tests use host GLES2."""
import ctypes as ct
import os
from pathlib import Path
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.gles_bridge import host_dispatch as h
from tools.gles_bridge import render_backend as rb
from tools.gles_bridge.host_dispatch import Op
sys.path.pop(0)
MASK = h.CORE | h.HARNESS
RENDER_MASK = h.CORE | h.RENDER
VERTEX_SHADER, FRAGMENT_SHADER = 0x8B31, 0x8B30
ARRAY_BUFFER, STATIC_DRAW = 0x8892, 0x88E4
U = ct.c_uint32


def words(*args):
    return struct.pack(f"<{len(args)}I", *args)


def vertex(x, y, rgba, uv=(0.0, 0.0)):
    return struct.pack("<8f", x, y, *rgba, *uv)


def quad4(x0, y0, x1, y1, rgba, uv=((0.0, 0.0), (1.0, 1.0))):
    (u0, v0), (u1, v1) = uv
    return b"".join((
        vertex(x0, y0, rgba, (u0, v0)),
        vertex(x1, y0, rgba, (u1, v0)),
        vertex(x0, y1, rgba, (u0, v1)),
        vertex(x1, y1, rgba, (u1, v1)),
    ))


def rect(x0, y0, x1, y1, rgba, uv=((0.0, 0.0), (1.0, 1.0))):
    corners = quad4(x0, y0, x1, y1, rgba, uv)
    # Four vertices: BL, BR, TL, TR; two triangles cover the whole quad.
    size = 32
    bl, br, tl, tr = (corners[i:i + size] for i in range(0, len(corners), size))
    return bl + br + tl + br + tr + tl


class Client(ct.Structure):
    _fields_ = [('fd', ct.c_int), ('pid', ct.c_int), ('serial', U), ('caps', U)]


class Framing(unittest.TestCase):
    def parse(self, packet):
        a, b = socket.socketpair()
        with a, b:
            a.sendall(packet)
            a.shutdown(socket.SHUT_WR)
            return h.read_request(b, 1)

    def test_truncation(self):
        packet = words(h.MAGIC, 1, 1, 1, 4, MASK)
        self.assertIsNone(self.parse(b''))
        for i in range(1, len(packet)):
            with self.assertRaises(h.ProtocolError):
                self.parse(packet[:i])
        self.assertEqual(self.parse(packet), (1, words(MASK)))

    def test_invalid_headers(self):
        for i, bad in enumerate((0, 2, h.REPLY, 2, h.MAX_PAYLOAD + 1)):
            header = [h.MAGIC, 1, 1, 1, 0]
            header[i] = bad
            with self.assertRaisesRegex(h.ProtocolError, "header"):
                self.parse(words(*header))

    def test_state_and_limits(self):
        s = h.Session(uint_indices=True)
        def check(op, status, *args):
            self.assertEqual(s.dispatch(op, words(*args))[0], status)
        check(Op.SWAP, h.BAD_STATE, 1)
        check(Op.HELLO, h.UNSUPPORTED, MASK | 128)
        check(Op.HELLO, h.OK, MASK)
        check(Op.HELLO, h.BAD_STATE, MASK)
        check(99, h.UNSUPPORTED)
        check(Op.CREATE_CONTEXT, h.UNSUPPORTED, 3, 0)
        check(Op.CREATE_CONTEXT, h.OK, 2, 0)
        check(Op.CREATE_PROGRAM, h.BAD_STATE)
        check(Op.MAKE_CURRENT, h.BAD_STATE, 2, 1, 1)
        check(Op.MAKE_CURRENT, h.OK, 1, 4, 5)
        check(Op.SWAP, h.BAD_STATE, 5)
        check(Op.CREATE_SHADER, h.UNSUPPORTED, 0)
        check(Op.DRAW_ELEMENTS, h.UNSUPPORTED, 4, 1, 0x1405, 1)
        check(Op.DRAW_ELEMENTS, h.INVALID, 4, 0xffffffff, 0x1403)
        check(Op.DRAW_ARRAYS, h.INVALID, 4, 0xffffffff, 1)
        check(Op.TEX_IMAGE, h.INVALID, 1, 65536, 65536)
        check(Op.TEX_IMAGE, h.INVALID, 1, 1, 2, 0)
        check(Op.BUFFER_DATA, h.INVALID, 1, 0, 0)
        check(Op.CREATE_PROGRAM, h.INVALID, 0)
        check(Op.SWAP, h.INVALID)
        with patch.object(h, 'MAX_OBJECTS', 1):
            check(Op.CREATE_PROGRAM, h.LIMIT)
        check(Op.MAKE_CURRENT, h.OK, 0, 0, 0)
        check(Op.SWAP, h.BAD_STATE, 4)
        self.assertEqual((s.swaps, s.draws, s.uploaded), (0, 0, 0))


class RenderProtocol(unittest.TestCase):
    def test_backend_mutual_exclusion(self):
        default = h.Session()
        self.assertEqual(default.supported, h.CORE | h.HARNESS)
        self.assertFalse(default.supported & h.RENDER)
        self.assertEqual(default.dispatch(Op.HELLO, words(h.CORE | h.RENDER))[0],
                         h.UNSUPPORTED)
        self.assertEqual(default.dispatch(Op.HELLO, words(h.CORE | h.HARNESS))[0],
                         h.OK)
        render = h.RenderSession(4, 4)
        self.addCleanup(render.close)
        self.assertEqual(render.supported, h.CORE | h.RENDER)
        self.assertFalse(render.supported & h.HARNESS)
        self.assertEqual(render.dispatch(Op.HELLO, words(h.CORE | h.HARNESS))[0],
                         h.UNSUPPORTED)
        self.assertEqual(render.dispatch(
            Op.HELLO, words(h.CORE | h.RENDER | h.HARNESS))[0], h.UNSUPPORTED)
        self.assertEqual(render.dispatch(Op.HELLO, words(h.CORE | h.RENDER))[0],
                         h.OK)
        opted = h.Session(render=True, width=4, height=4)
        self.addCleanup(opted.close)
        self.assertEqual(opted.supported, h.CORE | h.RENDER)

    def _render_session(self):
        if sys.platform == "darwin" and not os.getenv("NAC_GLES_LIBDIR"):
            self.skipTest("set NAC_GLES_LIBDIR to a trusted ANGLE directory")
        backend = rb.RenderBackend(4, 4, library_dir=os.getenv("NAC_GLES_LIBDIR"))
        session = h.Session(render=backend)
        self.addCleanup(session.close)
        self.assertEqual(session.dispatch(Op.HELLO, words(RENDER_MASK))[0], h.OK)
        self.assertEqual(session.dispatch(Op.CREATE_CONTEXT, words(2, 0))[0], h.OK)
        self.assertEqual(session.dispatch(Op.MAKE_CURRENT, words(1, 1, 2))[0], h.OK)
        return backend, session

    def test_missing_driver_clean_error(self):
        backend = rb.RenderBackend(4, 4, library_dir="/definitely/missing-gles")
        session = h.Session(render=backend)
        self.addCleanup(session.close)
        self.assertEqual(session.dispatch(Op.HELLO, words(RENDER_MASK))[0], h.OK)
        status, value = session.dispatch(Op.CREATE_CONTEXT, words(2, 0))
        self.assertEqual((status, value), (h.UNSUPPORTED, 0))
        self.assertIn("available", backend.last_error)
        self.assertEqual(session.objects, {})

    def test_compile_and_link_errors_are_reported(self):
        with patch.object(rb, "VERTEX_SHADER_SOURCE", b"void main() { broken"):
            backend, session = self._render_session()
            status, value = session.dispatch(Op.CREATE_SHADER, words(VERTEX_SHADER))
            self.assertEqual((status, value), (h.INVALID, 0))
            self.assertIn("compile", backend.last_error)
            self.assertEqual(backend.shaders, {})
            self.assertNotIn(2, session.objects)
        with patch.object(
                rb, "FRAGMENT_SHADER_SOURCE",
                b"precision mediump float; varying vec3 vBad;"
                b" void main(){gl_FragColor=vec4(vBad,1.0);}"):
            backend, session = self._render_session()
            self.assertEqual(
                session.dispatch(Op.CREATE_SHADER, words(VERTEX_SHADER))[0], h.OK)
            self.assertEqual(
                session.dispatch(Op.CREATE_SHADER, words(FRAGMENT_SHADER))[0], h.OK)
            status, value = session.dispatch(Op.CREATE_PROGRAM, words())
            self.assertEqual((status, value), (h.INVALID, 0))
            self.assertIn("link", backend.last_error)
            self.assertEqual(backend.programs, {})

    def test_bad_draw_and_program_state(self):
        backend, session = self._render_session()
        status, value = session.dispatch(Op.DRAW_ARRAYS, words(4, 0, 3))
        self.assertEqual((status, value), (h.BAD_STATE, 0))
        self.assertIn("program", backend.last_error)
        backend, session = self._render_session()
        status, value = session.dispatch(Op.CREATE_PROGRAM, words())
        self.assertEqual((status, value), (h.BAD_STATE, 0))
        self.assertIn("shaders", backend.last_error)


class Render(unittest.TestCase):
    def test_unavailable(self):
        factory = Mock(side_effect=OSError("missing EGL"))
        s = h.Session(offscreen_factory=factory)
        mask = h.CORE | h.RENDER
        self.assertEqual(s.dispatch(Op.HELLO, words(mask | h.HARNESS))[0], h.UNSUPPORTED)
        self.assertEqual(s.dispatch(Op.HELLO, words(mask)), (h.OK, mask))
        self.assertEqual(s.dispatch(Op.CREATE_CONTEXT, words(2, 0)), (h.UNSUPPORTED, 0))
        self.assertIsNone(s.backend)

    def test_triangle_validation(self):
        backend = Mock()
        s = h.Session(offscreen_factory=lambda: backend)
        self.addCleanup(s.close)
        def call(op, *args, data=b""):
            return s.dispatch(op, words(*args) + data)
        call(Op.HELLO, h.CORE | h.RENDER)
        call(Op.CREATE_CONTEXT, 2, 0)
        call(Op.MAKE_CURRENT, 1, 7, 7)
        self.assertEqual(call(Op.COMPILE_SHADER, 0x8B31, data=b"x\0"), (h.INVALID, 0))
        backend.compile_shader.assert_not_called()
        vs = call(Op.COMPILE_SHADER, 0x8B31, data=b"vs")[1]
        fs = call(Op.COMPILE_SHADER, 0x8B30, data=b"fs")[1]
        self.assertEqual(call(Op.LINK_PROGRAM, fs, vs), (h.BAD_STATE, 0))
        self.assertEqual(call(Op.USE_PROGRAM, vs), (h.BAD_STATE, 0))
        program = call(Op.LINK_PROGRAM, vs, fs)[1]
        self.assertEqual(call(Op.USE_PROGRAM, program), (h.OK, 0))
        self.assertEqual(call(Op.POSITION2F, data=bytes(7)), (h.INVALID, 0))
        self.assertEqual(call(Op.POSITION2F, data=bytes(24)), (h.OK, 0))
        self.assertEqual(call(Op.DRAW_ARRAYS, 4, 1, 3), (h.INVALID, 0))
        self.assertEqual(call(Op.DRAW_ARRAYS, 5, 0, 3), (h.UNSUPPORTED, 0))
        backend.draw_triangles.assert_not_called()
        harness = h.Session()
        harness.dispatch(Op.HELLO, words(MASK))
        self.assertEqual(harness.dispatch(Op.POSITION2F, bytes(24)), (h.UNSUPPORTED, 0))

    def test_fail_closed(self):
        backend = Mock()
        s = h.Session(offscreen_factory=lambda: backend)
        def status(op, *args):
            return s.dispatch(op, words(*args))[0]
        self.assertEqual(status(Op.HELLO, h.CORE | h.RENDER), h.OK)
        self.assertEqual(status(Op.CREATE_CONTEXT, 2, 0), h.OK)
        self.assertEqual(status(Op.MAKE_CURRENT, 1, 7, 8), h.BAD_STATE)
        self.assertEqual(status(Op.MAKE_CURRENT, 1, 7, 7), h.OK)
        self.assertEqual(status(Op.CLEAR_RGBA8, 256, 1, 2, 3), h.INVALID)
        self.assertEqual(status(Op.CLEAR_RGBA8, 1, 2, 3), h.INVALID)
        backend.clear_rgba8.assert_not_called()
        self.assertEqual(status(Op.DRAW_ARRAYS, 4, 0, 3), h.UNSUPPORTED)
        backend.read_bgra.side_effect = RuntimeError("read failed")
        self.assertEqual(status(Op.SWAP, 7), h.UNSUPPORTED)
        self.assertEqual((s.last_bgra, s.swaps, s.draws), (None, 0, 0))
        backend.close.assert_called_once_with()

    @unittest.skipUnless(os.environ.get("NAC_TEST_GLES") == "1", "requires host GLES")
    def test_real_pbuffer(self):
        from tools.gles_bridge.offscreen import Offscreen
        s = h.Session(offscreen_factory=lambda: Offscreen(3, 2, os.getenv("NAC_GLES_LIBDIR")))
        self.addCleanup(s.close)
        mask = h.CORE | h.RENDER
        self.assertEqual(s.dispatch(Op.HELLO, words(mask)), (h.OK, mask))
        self.assertEqual(s.dispatch(Op.CREATE_CONTEXT, words(2, 0)), (h.OK, 1))
        self.assertEqual(s.dispatch(Op.MAKE_CURRENT, words(1, 7, 7)), (h.OK, 0))
        self.assertEqual(s.dispatch(Op.CLEAR_RGBA8, words(255, 0, 0, 255)), (h.OK, 0))
        self.assertEqual(s.dispatch(Op.SWAP, words(7)), (h.OK, 0))
        self.assertEqual(s.last_bgra, bytes.fromhex("0000ffff" * 6))


class Transport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        lib = Path(tmp.name) / "client.so"
        subprocess.run([ROOT / 'emulator-rt/guest-src/nac_gles_bridge_client.build.sh', lib],
                       check=True, env=dict(os.environ, NAC_GLES_HOST="1"))
        cls.lib = ct.CDLL(str(lib))
        cls.lib.ng_start.argtypes = [ct.POINTER(Client), ct.c_int, U]
        cls.lib.ng_call.argtypes = [ct.POINTER(Client), U, ct.POINTER(U), U,
                                    ct.c_void_p, U, ct.POINTER(U)]

        client = ct.POINTER(Client)
        cls.lib.ng_compile_shader.argtypes = [client, U, ct.c_char_p, U, ct.POINTER(U)]
        cls.lib.ng_link_program.argtypes = [client, U, U, ct.POINTER(U)]
        cls.lib.ng_use_program.argtypes = [client, U]
        cls.lib.ng_position2f.argtypes = [client, ct.POINTER(ct.c_float), U]
        cls.lib.ng_swap_bgra.argtypes = [client, U, U, U, U, ct.c_void_p, U]
        cls.lib.ng_draw_triangles.argtypes = [client, U, U]

    def setUp(self):
        self.c = Client()
        self.sock, self.peer = socket.socketpair()
        self.addCleanup(self.peer.close)
        self.addCleanup(self.sock.close)
        self.env = patch.dict(os.environ, NAC_GLES_BRIDGE='1')
        self.env.start()
        self.addCleanup(self.env.stop)

    def start(self, mask=MASK):
        return self.lib.ng_start(self.c, self.sock.fileno(), mask)

    def call(self, op, *args, data=b''):
        value = U()
        ok = self.lib.ng_call(self.c, op, (U * len(args))(*args), len(args),
                              data, len(data), ct.byref(value))
        return value.value if ok else None

    def serve(self, session):
        errors = []
        def run():
            try:
                session.serve(self.peer)
            except Exception as exc:
                errors.append(exc)
        worker = threading.Thread(target=run, daemon=True)
        worker.start()
        def finish():
            self.sock.close()
            worker.join(2)
            self.assertFalse(worker.is_alive())
            self.assertEqual(errors, [])
        self.addCleanup(finish)

    def render_session(self, width, height, **kwargs):
        if sys.platform == "darwin" and not os.getenv("NAC_GLES_LIBDIR"):
            self.skipTest("set NAC_GLES_LIBDIR to a trusted ANGLE directory")
        session = h.RenderSession(width, height, library_dir=os.getenv("NAC_GLES_LIBDIR"), **kwargs)
        self.serve(session)
        return session

    def render_setup(self, session, mask=RENDER_MASK):
        self.assertTrue(self.start(mask))
        self.assertEqual(self.call(Op.CREATE_CONTEXT, 2, 0), 1)
        self.assertEqual(self.call(Op.MAKE_CURRENT, 1, 11, 12), 0)
        self.assertEqual(self.call(Op.CREATE_SHADER, VERTEX_SHADER), 2)
        self.assertEqual(self.call(Op.CREATE_SHADER, FRAGMENT_SHADER), 3)
        self.assertEqual(self.call(Op.CREATE_PROGRAM), 4)

    def test_render_arrays_pixels_and_multiple_frames(self):
        s = self.render_session(8, 8)
        self.render_setup(s)
        red = rect(-1, -1, 1, 1, (1.0, 0.0, 0.0, 1.0))
        self.assertEqual(
            self.call(Op.BUFFER_DATA, 1, ARRAY_BUFFER, STATIC_DRAW, data=red), 0)
        self.assertEqual(self.call(Op.DRAW_ARRAYS, 4, 0, 6), 0)
        self.assertEqual(self.call(Op.SWAP, 11), 0)
        self.assertEqual(s.last_frame["rgba"], bytes.fromhex("ff0000ff") * 64)
        self.assertEqual(s.last_frame["bgra"], bytes.fromhex("0000ffff") * 64)
        self.assertEqual(s.last_frame["format"], "RGBA8")
        green = rect(-1, -1, 1, 1, (0.0, 1.0, 0.0, 1.0))
        self.assertEqual(
            self.call(Op.BUFFER_DATA, 1, ARRAY_BUFFER, STATIC_DRAW, data=green), 0)
        self.assertEqual(self.call(Op.DRAW_ARRAYS, 4, 0, 6), 0)
        self.assertEqual(self.call(Op.SWAP, 11), 0)
        self.assertEqual(s.last_frame["rgba"], bytes.fromhex("00ff00ff") * 64)
        self.assertEqual(s.last_frame["bgra"], bytes.fromhex("00ff00ff") * 64)
        self.assertEqual((s.swaps, s.draws, s.uploaded), (2, 2, 2 * len(red)))
        self.assertEqual(s.render.frames, 2)
        pixels = ct.create_string_buffer(256)
        self.assertTrue(self.lib.ng_swap_bgra(self.c, 11, 8, 8, 32, pixels, 256))
        self.assertEqual(pixels.raw, bytes.fromhex("00ff00ff") * 64)

    def test_render_top_down_orientation(self):
        s = self.render_session(8, 8)
        self.render_setup(s)
        verts = (rect(-1, 0, 1, 1, (0.0, 1.0, 0.0, 1.0)) +
                 rect(-1, -1, 1, 0, (0.0, 0.0, 1.0, 1.0)))
        self.assertEqual(
            self.call(Op.BUFFER_DATA, 1, ARRAY_BUFFER, STATIC_DRAW, data=verts), 0)
        self.assertEqual(self.call(Op.DRAW_ARRAYS, 4, 0, 12), 0)
        self.assertEqual(self.call(Op.SWAP, 11), 0)
        rgba = s.last_frame["rgba"]
        stride = 8 * 4
        green, blue = bytes.fromhex("00ff00ff"), bytes.fromhex("0000ffff")
        for y in range(4):
            self.assertEqual(rgba[y * stride:(y + 1) * stride], green * 8)
        for y in range(4, 8):
            self.assertEqual(rgba[y * stride:(y + 1) * stride], blue * 8)

    def test_render_elements_texture_readback(self):
        s = self.render_session(8, 8)
        self.render_setup(s)
        texel = bytes.fromhex("123456ff")
        self.assertEqual(
            self.call(Op.TEX_IMAGE, 1, 2, 2, data=texel * 4), 0)
        corners = quad4(-1, -1, 1, 1, (1.0, 1.0, 1.0, 1.0))
        self.assertEqual(
            self.call(Op.BUFFER_DATA, 1, ARRAY_BUFFER, STATIC_DRAW,
                      data=corners), 0)
        indices = struct.pack("<6H", 0, 1, 2, 1, 3, 2)
        self.assertEqual(self.call(Op.DRAW_ELEMENTS, 4, 6, 0x1403,
                                   data=indices), 0)
        self.assertEqual(self.call(Op.SWAP, 11), 0)
        self.assertEqual(s.last_frame["rgba"], texel * 64)
        self.assertEqual(s.last_frame["bgra"], bytes.fromhex("563412ff") * 64)
        self.assertEqual(s.uploaded, 4 * 4 + len(corners))

    def test_render_uint_indices(self):
        s = self.render_session(8, 8, uint_indices=True)
        self.render_setup(s, RENDER_MASK | h.UINT_INDICES)
        corners = quad4(-1, -1, 1, 1, (1.0, 0.0, 1.0, 1.0))
        self.assertEqual(
            self.call(Op.BUFFER_DATA, 1, ARRAY_BUFFER, STATIC_DRAW,
                      data=corners), 0)
        indices = struct.pack("<6I", 0, 1, 2, 1, 3, 2)
        self.assertEqual(self.call(Op.DRAW_ELEMENTS, 4, 6, 0x1405,
                                   data=indices), 0)
        self.assertEqual(self.call(Op.SWAP, 11), 0)
        self.assertEqual(s.last_frame["rgba"], bytes.fromhex("ff00ffff") * 64)

    def test_render_bounds(self):
        mask = h.CORE | h.RENDER
        for invalid in (
            lambda: self.call(Op.COMPILE_SHADER, 0x8B31, data=b"a\0b"),
            lambda: self.call(Op.COMPILE_SHADER, 0x8B31),
            lambda: self.call(Op.COMPILE_SHADER, 0, data=b"x"),
            lambda: self.call(Op.POSITION2F, data=b"1234"),
        ):
            self.peer.sendall(words(h.MAGIC, 1, h.REPLY | 1, 1, 8, 0, mask))
            self.assertTrue(self.start(mask))
            h.read_request(self.peer, 1)
            self.assertIsNone(invalid())
            self.assertEqual((self.c.fd, self.c.serial), (-1, 1))
        self.c.caps = mask
        self.assertFalse(self.lib.ng_position2f(self.c, (ct.c_float * 2)(), 0x20000001))
        self.assertEqual((self.c.caps, self.c.serial), (0, 1))

    @unittest.skipUnless(os.getenv("NAC_TEST_GLES") == "1", "requires host GLES")
    def test_triangle_transport(self):
        from tools.gles_bridge.offscreen import Offscreen
        s = h.Session(offscreen_factory=lambda: Offscreen(32, 32, os.getenv("NAC_GLES_LIBDIR")))
        self.serve(s)
        self.assertTrue(self.start(h.CORE | h.RENDER))
        self.assertEqual(self.call(Op.CREATE_CONTEXT, 2, 0), 1)
        self.assertEqual(self.call(Op.MAKE_CURRENT, 1, 7, 7), 0)
        vs, fs, program = U(), U(), U()
        for kind, source, handle in ((0x8B31, TriangleTests.vertex, vs),
                                     (0x8B30, TriangleTests.fragment, fs)):
            self.assertTrue(self.lib.ng_compile_shader(self.c, kind, source, len(source), handle))
        self.assertTrue(self.lib.ng_link_program(self.c, vs, fs, program))
        self.assertTrue(self.lib.ng_use_program(self.c, program))
        self.assertEqual(self.call(Op.CLEAR_RGBA8, 0, 0, 255, 255), 0)
        xy = (ct.c_float * 6)(-.75, -.75, .75, -.75, 0, .75)
        self.assertTrue(self.lib.ng_position2f(self.c, xy, 3))
        self.assertTrue(self.lib.ng_draw_triangles(self.c, 0, 3))
        pixels = ct.create_string_buffer(4096)
        if sys.platform == "darwin":
            self.assertIn("Metal", str(s.backend.renderer))
        self.assertTrue(self.lib.ng_swap_bgra(self.c, 7, 32, 32, 128, pixels, 4096))
        self.assertEqual(pixels.raw, s.last_bgra)
        self.assertEqual((s.draws, s.uploaded, s.swaps), (1, 24, 1))
        self.assertEqual(len(s.last_bgra), 32 * 32 * 4)
        for x, y, color in [(16, 16, "0000ffff"), (1, 1, "ff0000ff")]:
            offset = (32*y + x)*4
            self.assertEqual(pixels.raw[offset:offset+4], bytes.fromhex(color))

    def test_frame_then_ordinary_swap(self):
        backend = Mock(width=512, height=512)
        data = bytes(range(256)) * 4096
        backend.read_bgra.return_value = data
        self.serve(h.Session(offscreen_factory=lambda: backend))
        self.assertTrue(self.start(h.CORE | h.RENDER))
        self.assertEqual(self.call(Op.CREATE_CONTEXT, 2, 0), 1)
        self.assertEqual(self.call(Op.MAKE_CURRENT, 1, 7, 7), 0)
        buf = ct.create_string_buffer(len(data))
        self.assertTrue(self.lib.ng_swap_bgra(self.c, 7, 512, 512, 2048, buf, len(data)))
        self.assertEqual(buf.raw, data)
        self.assertEqual(self.call(Op.SWAP, 7), 0)

    def test_frame_host_limits(self):
        backend = Mock(width=2, height=1)
        s = h.Session(offscreen_factory=lambda: backend)
        self.addCleanup(s.close)
        for op, args in [(Op.HELLO, (h.CORE | h.RENDER,)), (Op.CREATE_CONTEXT, (2, 0)),
                         (Op.MAKE_CURRENT, (1, 7, 7))]:
            self.assertEqual(s.dispatch(op, words(*args))[0], h.OK)
        for dims in [(0, 1, 0), (4097, 1, 16388), (1, 4097, 4), (2, 1, 7),
                     (1, 2, 4), (2048, 2048, 8192)]:
            self.assertNotEqual(s.dispatch(Op.SWAP, words(7, *dims))[0], h.OK)
        backend.read_bgra.assert_not_called()
        for data in [bytes(7), bytes(9), None]:
            backend.read_bgra.return_value = data
            self.assertEqual(s.dispatch(Op.SWAP, words(7, 2, 1, 8))[0], h.INVALID)
        self.assertEqual(s.swaps, 0)

    def test_frame_client_limits(self):
        buf = ct.create_string_buffer(8)
        for args in [(0, 1, 0, 8), (4097, 1, 16388, 16388), (1, 4097, 4, 16388),
                     (2, 1, 9, 9), (2, 1, 8, 7), (2048, 2048, 8192, 1 << 24)]:
            self.c = Client(self.sock.fileno(), os.getpid(), 1, h.CORE | h.RENDER)
            w, height, stride, capacity = args
            self.assertFalse(self.lib.ng_swap_bgra(self.c, 7, w, height, stride, buf, capacity))
            self.assertEqual((self.c.fd, self.c.serial), (-1, 1))

    def test_bad_frame_replies(self):
        header = (h.MAGIC, 1, h.REPLY | Op.SWAP, 2)
        good = words(*header, 28, 0, 0, 2, 1, 8) + bytes(8)
        packets = [good[:i] for i in range(len(good))]
        packets += [words(*header, size, 0, 0, w, height, stride) + bytes(8)
                    for size, w, height, stride in [(28, 0xffffffff, 1, 8), (28, 2, 0, 8),
                        (28, 2, 1, 12), (29, 2, 1, 8), (0xffffffff, 2, 1, 8)]]
        packets.append(words(*header, 8, h.LIMIT, 0))
        for packet in packets:
            a, b = socket.socketpair()
            with a, b:
                b.sendall(packet)
                b.shutdown(socket.SHUT_WR)
                client = Client(a.fileno(), os.getpid(), 1, h.CORE | h.RENDER)
                buf = ct.create_string_buffer(b"!" * 10, 10)
                self.assertFalse(self.lib.ng_swap_bgra(client, 7, 2, 1, 8, ct.byref(buf, 1), 8))
                self.assertEqual((client.fd, client.caps), (-1, 0))
                self.assertEqual(buf[0] + buf[9], b"!!")

    def test_render_transport(self):
        backend = Mock()
        backend.read_bgra.return_value = b"pixels"
        s = h.Session(offscreen_factory=lambda: backend)
        self.serve(s)
        self.assertTrue(self.start(h.CORE | h.RENDER))
        self.assertEqual(self.call(Op.CREATE_CONTEXT, 2, 0), 1)
        self.assertEqual(self.call(Op.MAKE_CURRENT, 1, 7, 7), 0)
        self.assertEqual(self.call(Op.CLEAR_RGBA8, 255, 0, 0, 255), 0)
        backend.clear_rgba8.assert_called_once_with(255, 0, 0, 255)
        self.assertEqual(self.call(Op.SWAP, 7), 0)
        self.assertEqual(s.last_bgra, b"pixels")
        self.assertEqual(self.call(Op.MAKE_CURRENT, 0, 0, 0), 0)
        backend.make_current.assert_called_with(False)
        self.assertIsNone(self.call(Op.SWAP, 7))
        self.assertEqual(s.swaps, 1)

    def test_round_trip(self):
        s = h.Session(uint_indices=True)
        self.serve(s)
        blob = bytes(range(256)) * 4096
        with patch.object(s, 'dispatch', wraps=s.dispatch) as spy:
            self.assertTrue(self.start(MASK | h.UINT_INDICES))
            self.assertEqual(self.call(Op.CREATE_CONTEXT, 2, 0), 1)
            self.assertEqual(self.call(Op.MAKE_CURRENT, 1, 11, 12), 0)
            self.assertEqual(self.call(Op.CREATE_SHADER, 0x8B31), 2)
            self.assertEqual(self.call(Op.CREATE_PROGRAM), 3)
            self.assertEqual(self.call(Op.TEX_IMAGE, 9, 512, 512, data=blob), 0)
            spy.assert_called_with(9, words(9, 512, 512) + blob)
            self.assertEqual(self.call(Op.BUFFER_DATA, 7, 0x8892, 0x88E4, data=blob), 0)
            spy.assert_called_with(10, words(7, 0x8892, 0x88E4) + blob)
            self.assertEqual(self.call(Op.DRAW_ARRAYS, 4, 0, 3), 0)
            for i, size in enumerate((1, 2, 4)):
                self.assertEqual(self.call(Op.DRAW_ELEMENTS, 4, 3, 0x1401+2*i,
                                           data=blob[:3*size]), 0)
            self.assertEqual(self.call(Op.SWAP, 11), 0)
            self.assertEqual((s.swaps, s.draws, s.uploaded), (1, 4, 2*len(blob)))
            self.assertIsNone(self.call(Op.SWAP, 12))
            self.assertEqual(self.c.caps, 0)
            self.assertIsNone(self.call(Op.SWAP, 11))

    def test_opt_in_and_unknown_extension(self):
        for setting in ('', '0', 'true', '10'):
            os.environ['NAC_GLES_BRIDGE'] = setting
            self.assertFalse(self.start())
        os.environ['NAC_GLES_BRIDGE'] = '1'
        self.assertFalse(self.start(MASK | 128))
        self.peer.setblocking(False)
        with self.assertRaises(BlockingIOError):
            self.peer.recv(1)

    def test_no_fake_rendering(self):
        self.serve(h.Session())
        self.assertFalse(self.start(h.CORE | h.RENDER))

    def test_missing_extension(self):
        self.serve(h.Session())
        self.assertFalse(self.start(MASK | h.UINT_INDICES))

    def test_disconnect_after_negotiation(self):
        self.peer.sendall(words(h.MAGIC, 1, h.REPLY | 1, 1, 8, 0, MASK))
        self.assertTrue(self.start())
        self.assertEqual(h.read_request(self.peer, 1), (1, words(MASK)))
        self.peer.close()
        self.assertIsNone(self.call(Op.CREATE_CONTEXT, 2, 0))
        self.assertEqual(self.c.caps, 0)

    def test_disconnect(self):
        self.peer.close()
        self.assertFalse(self.start())
        self.assertEqual(self.c.fd, -1)

    def test_truncated_reply(self):
        self.peer.sendall(b'NGLS')
        self.peer.shutdown(socket.SHUT_WR)
        self.assertFalse(self.start())

    def test_bad_reply(self):
        for i, bad in enumerate((0, 2, 1, 2, 9, 1, h.CORE)):
            fields = [h.MAGIC, 1, h.REPLY | 1, 1, 8, 0, MASK]
            fields[i] = bad
            self.peer.sendall(words(*fields))
            self.assertFalse(self.start())
            self.assertEqual(self.c.caps, 0)
            h.read_request(self.peer, 1)

    def test_local_bounds(self):
        for op, args, data, n in [
            (9, [1, 65536, 65536], None, 0), (8, [4, 1<<31, 0x1403], None, 0),
            (8, [4, 1, 0x1405], b'abcd', 4), (10, [1, 2, 3], None, 4),
            (10, [1, 2, 3], b'x', 0xffffffff), (6, [], b'x', 1),
            (99, [], None, 0), (4, [], None, 0)
        ]:
            self.peer.sendall(words(h.MAGIC, 1, h.REPLY | 1, 1, 8, 0, MASK))
            self.assertTrue(self.start())
            h.read_request(self.peer, 1)
            self.assertFalse(self.lib.ng_call(self.c, op, (U*len(args))(*args),
                                              len(args), data, n, None))
            self.assertEqual(self.c.fd, -1)
            self.assertEqual(self.c.serial, 1)

    def test_stalled_peer(self):
        self.assertFalse(self.start())
        self.assertEqual(self.c.caps, 0)


@unittest.skipUnless(os.getenv("NAC_TEST_GLES") == "1", "requires host GLES")
class TriangleTests(unittest.TestCase):
    vertex = b"attribute vec2 position; void main(){gl_Position=vec4(position,0.,1.);}"
    fragment = b"precision mediump float; void main(){gl_FragColor=vec4(1.,0.,0.,1.);}"

    def setUp(self):
        from tools.gles_bridge.offscreen import Offscreen
        self.s = h.Session(offscreen_factory=lambda: Offscreen(32, 32, os.getenv("NAC_GLES_LIBDIR")))
        self.addCleanup(self.s.close)
        self.call(Op.HELLO, h.CORE | h.RENDER)
        self.call(Op.CREATE_CONTEXT, 2, 0)
        self.call(Op.MAKE_CURRENT, 1, 7, 7)

    def call(self, op, *args, data=b"", expected=h.OK):
        status, value = self.s.dispatch(op, words(*args) + data)
        self.assertEqual(status, expected, op)
        return value

    def test_triangle(self):
        vs = self.call(Op.COMPILE_SHADER, 0x8B31, data=self.vertex)
        fs = self.call(Op.COMPILE_SHADER, 0x8B30, data=self.fragment)
        program = self.call(Op.LINK_PROGRAM, vs, fs)
        self.call(Op.USE_PROGRAM, program)
        self.call(Op.CLEAR_RGBA8, 0, 0, 255, 255)
        vertices = struct.pack("<6f", -.75, -.75, .75, -.75, 0, .75)
        self.call(Op.POSITION2F, data=vertices)
        self.call(Op.DRAW_ARRAYS, 4, 0, 3)
        self.call(Op.SWAP, 7)
        self.assertEqual((self.s.draws, self.s.uploaded), (1, 24))
        for x, y, bgra in [(16, 16, "0000ffff"), (1, 1, "ff0000ff"),
                           (9, 24, "0000ffff"), (9, 7, "ff0000ff")]:
            offset = (32*y + x)*4
            self.assertEqual(self.s.last_bgra[offset:offset+4], bytes.fromhex(bgra))

    def test_compile_error(self):
        self.call(Op.COMPILE_SHADER, 0x8B31, data=b"invalid GLSL", expected=h.INVALID)
        self.assertFalse(self.s.objects)

    def test_link_error(self):
        vs = self.call(Op.COMPILE_SHADER, 0x8B31, data=self.vertex)
        fs = self.call(Op.COMPILE_SHADER, 0x8B30,
                       data=b"varying mediump vec4 missing; void main(){gl_FragColor=missing;}")
        self.call(Op.LINK_PROGRAM, vs, fs, expected=h.INVALID)
        self.assertEqual(len(self.s.objects), 2)


if __name__ == '__main__':
    unittest.main()
