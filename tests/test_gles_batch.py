"""One NGLS batch containing actual indexed, shader-driven GLES2 geometry."""
import os
import struct
import sys
import unittest

from tools.gles_bridge import host_dispatch as host
from tools.gles_bridge.schema import SIGNATURES
from tools.gles_bridge.offscreen import Offscreen
from tools.gles_bridge.native import build


def command(name, *args, data=b''):
    sig = SIGNATURES[name]
    fmt = ''.join(t if t in 'fi' else 'I' for t in sig)
    return struct.pack('<II'+fmt, list(SIGNATURES).index(name)+1, len(data), *args)+data


class Batch(unittest.TestCase):
    def test_bad_record(self):
        from tools.gles_bridge.batch import Replay
        from unittest.mock import Mock
        replay = Replay(Mock(native=None))
        for payload in (command('DrawElements', 4, 3, 0x1403, 0),
                        command('BufferSubData', 0x8892, 0, 9, 0, data=b'abc'),
                        command('TexImage2D', 0xde1, 0, 0x1908, 2, 2, 0,
                                0x1908, 0x1401, 0, data=b'x')):
            with self.assertRaises(ValueError):
                replay.run(memoryview(payload))

    @unittest.skipUnless(os.getenv('NAC_TEST_GLES') == '1', 'requires GLES')
    def test_indexed(self):
        root = os.getenv('NAC_GLES_LIBDIR')
        for native in ([False, True] if sys.platform == 'darwin' else [False]):
            with self.subTest(native=native), Offscreen(8, 8, root) as backend:
                if native:
                    backend.native = build(root)
                    self.assertIsNotNone(backend.native)
                session = host.Session(offscreen_factory=lambda: backend)
                for op, args in [(1, [9]), (2, [2, 0]), (3, [1, 1, 1])]:
                    self.assertEqual(session.dispatch(op, struct.pack('<'+'I'*len(args), *args))[0], 0)
                c = command
                commands = [
                    c('GenTextures', 1, 0, data=struct.pack('<I', 111)),
                    c('ActiveTexture', 0x84c0), c('BindTexture', 0xde1, 111),
                    c('TexParameteri', 0xde1, 0x2801, 0x2600),
                    c('PixelStorei', 0xcf5, 1),
                    c('TexImage2D', 0xde1, 0, 0x1908, 8, 8, 0, 0x1908, 0x1401, 0,
                      data=bytes(256)),
                    c('TexSubImage2D', 0xde1, 0, 0, 0, 1, 1, 0x1908, 0x1401, 0,
                      data=bytes(4)),
                    c('GenFramebuffers', 1, 0, data=struct.pack('<I', 222)),
                    c('BindFramebuffer', 0x8d40, 222),
                    c('FramebufferTexture2D', 0x8d40, 0x8ce0, 0xde1, 111, 0),
                    c('GenRenderbuffers', 1, 0, data=struct.pack('<I', 333)),
                    c('BindRenderbuffer', 0x8d41, 333),
                    c('RenderbufferStorage', 0x8d41, 0x81a5, 8, 8),
                    c('FramebufferRenderbuffer', 0x8d40, 0x8d00, 0x8d41, 333),
                    c('Clear', 0x4100), c('BindFramebuffer', 0x8d40, 0),
                    c('Enable', 0xbe2), c('BlendFunc', 1, 0),
                    c('ColorMask', 1, 1, 1, 1), c('Disable', 0xc11),
                    c('Viewport', 0, 0, 8, 8), c('ClearColor', 0., 0., 1., 1.), c('Clear', 0x4000),
                    c('CreateShader', 10, 0x8b31),
                    c('CompileShader', 10, 0, data=b'attribute vec2 p; void main(){gl_Position=vec4(p,0.,1.);}'),
                    c('CreateShader', 11, 0x8b30),
                    c('CompileShader', 11, 0, data=b'precision mediump float; uniform vec4 col; void main(){gl_FragColor=col;}'),
                    c('AttachShader', 12, 10), c('AttachShader', 12, 11),
                    c('BindAttribLocation', 12, 0, 0, data=b'p\0'),
                    c('LinkProgram', 12), c('UseProgram', 12),
                    c('GetUniformLocation', 12, 42, 0, data=b'col\0'),
                    c('Uniform4f', 42, 1., 0., 0., 1.),
                    c('GenBuffers', 2, 0, data=struct.pack('<II', 91, 92)),
                    c('BindBuffer', 0x8892, 91),
                    c('BufferData', 0x8892, 24, 0, 0x88e4,
                      data=struct.pack('<6f', -1., -1., 3., -1., -1., 3.)),
                    c('EnableVertexAttribArray', 0), c('VertexAttribPointer', 0, 2, 0x1406, 0, 8, 0),
                    c('BindBuffer', 0x8893, 92), c('BufferData', 0x8893, 6, 0, 0x88e4),
                    c('BufferSubData', 0x8893, 0, 6, 0, data=struct.pack('<3H', 0, 1, 2)),
                    c('DrawElements', 4, 3, 0x1403, 0),
                    c('BindBuffer', 0x8893, 0),
                    c('InlineElements', 4, 3, 0x1401, 0, data=bytes((0, 1, 2)))]
                self.assertEqual(session.dispatch(host.Op.BATCH, b''.join(commands)), (0, 0))
                self.assertEqual(backend.read_bgra(), bytes.fromhex('0000ffff')*64)
