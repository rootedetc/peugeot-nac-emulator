"""Offline cross-language checks. No QEMU, GPU, guest assets or display."""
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
from unittest.mock import patch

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
        backend = rb.RenderBackend(4, 4)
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
        session = h.RenderSession(width, height, **kwargs)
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


if __name__ == '__main__':
    unittest.main()
