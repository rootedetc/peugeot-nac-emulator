"""Exercise the actual RTLD_NEXT chain in an isolated host process."""
import ctypes as c
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.gles_bridge.host_dispatch import Session
from tools.gles_bridge.offscreen import Offscreen
sys.path.pop(0)
BUILD = ROOT / 'emulator-rt/guest-src/nac_gles_bridge_client.build.sh'


def exercise(lib, fixture, case):
    if case == 'gpu':
        # Load ANGLE before the fixture and initialize the platform on main.
        with Offscreen(1, 1, os.getenv('NAC_GLES_LIBDIR')):
            pass
    gl = c.CDLL(lib, mode=c.RTLD_GLOBAL)
    real = c.CDLL(fixture, mode=c.RTLD_LOCAL)
    gl.eglCreateContext.restype = c.c_void_p
    gl.glClearColor.argtypes = [c.c_float] * 4
    proxy = case.startswith('proxy') or case in ('off', 'unset')
    if proxy:
        real.make_window.restype = c.c_void_p
        c.c_void_p.in_dll(real, 'marshal').value = c.cast(
            gl.wl_proxy_marshal_array_constructor, c.c_void_p).value
        c.c_int.in_dll(real, 'invalidate').value = {
            'proxy_resize': 1, 'proxy_pool': 2, 'proxy_buffer': 3}.get(case, 0)
    backend = Mock()
    backend.compile_shader.side_effect = [101, 102]
    backend.link_program.return_value = 103
    backend.width = 3 if case == 'dimension' else 2
    backend.height = 2
    backend.read_bgra.return_value = b'short' if case == 'failed' else bytes(range(16))
    if case.startswith('batch_skip'):
        backend.width, backend.height = 1920, 720
        backend.read_bgra.return_value = bytes.fromhex('113377ff')*(1920*720)
    if case == 'batch_skip_pixels':
        backend.read_bgra.return_value = bytes(range(8)) * (1920*720//2)
    if case == 'batch_skip_bands':
        backend.read_bgra.return_value = (bytes.fromhex('113377ff')*(1920*240)
                                          + bytes.fromhex('00ffffff')*(1920*480))
    if case in ('batch', 'off'):
        for fn, args in [(gl.eglGetConfigs, [None]), (gl.eglChooseConfig, [None, None])]:
            count, cfg = c.c_int(), c.c_void_p()
            assert fn(*args, None, 0, c.byref(count))
            assert count.value == (2 if case == 'off' else 1)
            assert fn(*args, c.byref(cfg), 1, c.byref(count))
            assert cfg.value == (1 if case == 'off' else 2)
    settings = {'stride': {'stride': 4}, 'format': {'format': 2},
                'xrgb': {'format': 1}, 'offset': {'offset': 4244},
                'overrun': {'offset': 4220}, 'destroy': {'drop_pool': 1},
                'released_proxy': {'drop_buffer': 1}, 'short': {'short_file': 1},
                'readonly': {'read_only': 1},
                'resize': {'window_width': 3}, 'capacity': {'stride': 4096},
                'gpu': {'width': 32, 'window_width': 32, 'height': 32, 'stride': 132}}
    for key, value in settings.get(case, {}).items():
        c.c_int.in_dll(real, key).value = value
    def factory():
        if case == 'gpu':
            return Offscreen(32, 32, os.getenv('NAC_GLES_LIBDIR'))
        return backend
    session = Session(offscreen_factory=factory)
    batches = []
    if case.startswith('batch'):
        from tools.gles_bridge.host_dispatch import Op
        original = session.dispatch
        def dispatch(op, payload):
            if op == Op.BATCH:
                batches.append(payload)
                return (int(case == 'batch_fail'), 0)
            return original(op, payload)
        session.dispatch = dispatch
    sock, peer = socket.socketpair()
    if case == 'partial':
        class Truncated(socket.socket):
            def sendall(self, data):
                if data == bytes(range(16)):
                    super().sendall(data[:9])
                    self.shutdown(socket.SHUT_WR)
                else:
                    super().sendall(data)
        peer = Truncated(fileno=peer.detach())
    if case == 'absent':
        peer.close()
    worker = threading.Thread(target=session.serve, args=(peer,), daemon=True)
    if case != 'absent':
        worker.start()
    with sock:
        assert gl.ng_attach(sock.fileno()) == (case not in ('off', 'unset', 'absent'))
        attrs = (c.c_int * 3)(0x3098, 2, 0x3038)
        assert gl.eglCreateContext(None, None, None, attrs) == 42
        if proxy:
            assert gl.eglCreateWindowSurface(None, None, c.c_void_p(real.make_window()), None) == 9
        assert gl.eglMakeCurrent(None, 9, 9, 42)
        gl.glClearColor(1, .5, 0, 1)
        gl.glClear(0x4000)
        for kind, name in [(0x8b31, 71), (0x8b30, 72)]:
            assert gl.glCreateShader(kind) == name
            gl.glCompileShader(name)
            gl.glAttachShader(81, name)
        gl.glLinkProgram(81)
        gl.glUseProgram(81)
        c.c_uint.in_dll(real, 'buffer').value = int(case == 'vbo')
        if case.startswith('batch_skip'):
            gl.glBindBuffer(0x8892, 91)
        if case == 'disconnect':
            peer.shutdown(socket.SHUT_RDWR)
        gl.glDrawArrays(1 if case == 'lines' else 4, 0, 3)
        if case == 'batch_skip_gap':
            gl.glHint(0x8192, 0x1100)
        assert gl.eglSwapBuffers(None, 9)
        assert gl.eglMakeCurrent(None, None, None, None)
        if proxy:
            assert gl.eglDestroySurface(None, 9)
        gl.ng_attach(-1)
    if case != 'absent':
        worker.join(2)
        assert not worker.is_alive()
    if proxy:
        count = 7 + int(case.startswith('proxy_'))
        assert c.c_int.in_dll(real, 'forwards').value == count
        assert c.c_int.in_dll(real, 'lookups').value == (0 if case in ('unset', 'off') else count - 1)
    else:
        assert c.c_int.in_dll(real, 'tracked').value == (case not in ('short', 'readonly'))
    shown = case in ('batch', 'on', 'gpu', 'xrgb', 'proxy', 'proxy_pool')
    assert c.c_int.in_dll(real, 'presented').value == shown
    expected = bytearray([0xab]) * 4224
    if shown:
        size = 32 if case == 'gpu' else 2
        row = size * 4
        for y in range(size):
            start = y * (row + 4)
            expected[start:start+row] = session.last_bgra[y*row:(y+1)*row]
    assert bytes((c.c_ubyte * 4224).in_dll(real, 'target')) == expected
    if case.startswith('batch_skip'):
        replaced = case in ('batch_skip', 'batch_skip_bands')
        assert c.c_uint.in_dll(real, 'draws').value == int(not replaced)
        assert c.c_uint.in_dll(real, 'clears').value == 1 + replaced + (case == "batch_skip_bands")
        assert session.swaps == len(batches) == int(case != 'batch_skip_gap')
        return
    for name in ('draws', 'swaps', 'clears'):
        assert c.c_uint.in_dll(real, name).value == 1
    if case.startswith('batch'):
        from tools.gles_bridge.schema import SIGNATURES
        import struct
        assert len(batches) == 1
        data = batches[0]
        names = []
        while data:
            index, size = struct.unpack_from('<II', data)
            name = list(SIGNATURES)[index-1]
            names.append(name)
            data = data[8+4*len(SIGNATURES[name])+size:]
        assert names == ['ClearColor', 'Clear'] + [
            'CreateShader', 'CompileShader', 'AttachShader']*2 + [
            'LinkProgram', 'UseProgram', 'DrawArrays']
        assert session.swaps == int(case == 'batch')
    elif case == 'gpu':
        assert session.draws == session.swaps == 1
        offset = (11 * 32 + 20) * 4
        assert session.last_bgra[offset:offset+4] == bytes((0, 255, 0, 255))
        assert session.last_bgra[:4] == bytes((0, 128, 255, 255))
    elif case in ('off', 'unset', 'absent'):
        assert not backend.mock_calls
    else:
        backend.clear_rgba8.assert_called_once_with(255, 128, 0, 255)
        backend.link_program.assert_called_once_with(101, 102)
        backend.use_program.assert_called_once_with(103)
        if case == 'on':
            backend.draw_triangles.assert_called_once_with(0, 3)
            assert session.last_bgra == bytes(range(16))
        elif case in ('lines', 'vbo', 'disconnect'):
            backend.position2f.assert_not_called()
            backend.read_bgra.assert_not_called()


class Dispatch(unittest.TestCase):
    def test_arm_build(self):
        assets = Path(os.environ.get('NAC_ASSETS', Path.home() / 'Documents/peugeot'))
        zig = Path(os.environ.get('NAC_GAL_ZIG', assets / 'tools/zig/zig'))
        root = Path(os.environ.get('NAC_GAL_ROOTFS', assets /
                    'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root'))
        if not zig.is_file() or not (root / 'lib/libc.so.6').is_file():
            self.skipTest('Wave 4 sysroot and Zig required')
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / 'dispatch.so'
            subprocess.run([BUILD, lib], check=True,
                           env=dict(os.environ, NAC_GLES_HOST='0', NAC_GLES_DISPATCH='1'))
            shim = Path(tmp) / 'wayland.so'
            subprocess.run(['sh', BUILD.parent / 'build_wayland_egl.sh'], check=True,
                           env=dict(os.environ, NAC_WAYLAND_EGL_HOST='0',
                                    NAC_WAYLAND_EGL_OUT=str(shim)))
            for artifact in (lib, shim):
                self.check_arm_header(artifact)

    def check_arm_header(self, lib):
        header = lib.read_bytes()[:52]
        self.assertEqual(header[:6], b'\x7fELF\x01\x01')
        self.assertEqual(header[16:20], b'\x03\0\x28\0')
        self.assertEqual(header[39], 5)

    def test_next(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib, fixture = [str(Path(tmp) / s) for s in ('dispatch.so', 'next.so')]
            env = dict(os.environ, NAC_GLES_HOST='1', NAC_GLES_DISPATCH='1')
            subprocess.run([env.get('CC', 'cc'), '-shared', '-fPIC',
                            ROOT / 'tests/gles_next.c', BUILD.parent / 'nac_wayland_egl.c',
                            '-ldl', '-o', fixture], check=True)
            guest = BUILD.parent
            with open(Path(tmp) / 'ng_commands.h', 'w') as header:
                subprocess.run([sys.executable, ROOT / 'tools/gles_bridge/schema.py'],
                               stdout=header, check=True)
            link = [] if sys.platform == 'darwin' else ['-Wl,--no-as-needed']
            subprocess.run([env.get('CC', 'cc'), '-shared', '-fPIC', '-Wall', '-Wextra',
                            '-Werror', '-I', tmp, guest / 'nac_gles_bridge_client.c',
                            guest / 'nac_gles_bridge_dispatch.c', *link, fixture,
                            '-ldl', '-o', lib], check=True)
            cases = ['batch', 'batch_fail', 'batch_skip', 'batch_skip_bands',
                     'batch_skip_pixels', 'batch_skip_gap', 'proxy', 'proxy_resize', 'proxy_pool', 'proxy_buffer',
                     'unset', 'off', 'absent', 'on', 'lines', 'vbo', 'disconnect',
                     'stride', 'dimension', 'failed', 'partial', 'format', 'resize', 'capacity',
                     'xrgb', 'offset', 'overrun', 'destroy', 'released_proxy', 'short', 'readonly']
            if env.get('NAC_TEST_GLES') == '1':
                cases.append('gpu')
            for case in cases:
                with self.subTest(case=case):
                    env['NAC_GLES_SKIP_SOFTPIPE'] = '1' if case.startswith('batch_skip') else '0'
                    env['NAC_GLES_BATCH'] = '1' if case.startswith('batch') else '0'
                    env.pop('NAC_GLES_BRIDGE', None)
                    if case != 'unset':
                        env['NAC_GLES_BRIDGE'] = '0' if case == 'off' else '1'
                    subprocess.run([sys.executable, __file__, lib, fixture, case],
                                   env=env, check=True, timeout=30 if case == 'gpu' else 10)


if __name__ == '__main__':
    exercise(*sys.argv[1:])
