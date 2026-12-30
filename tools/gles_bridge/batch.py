"""Decode NGLS batches without passing guest pointers or object IDs to ANGLE."""
import ctypes as c
import struct

from .schema import SIGNATURES

COMMANDS = tuple(SIGNATURES.items())
TYPES = dict(u=c.c_uint, i=c.c_int, f=c.c_float, b=c.c_ubyte,
             p=c.c_void_p, o=c.c_void_p, z=c.c_ssize_t)
KINDS = ('Buffer', 'Texture', 'Framebuffer', 'Renderbuffer')


class Replay:
    def __init__(self, backend):
        self.backend = backend
        self.gl = backend.gl
        self.ids = {}
        self.locations = {}
        self.program = 0
        self.bound = {}
        self.unpack = 4

    def call(self, name, sig, args, result=None):
        fn = self.gl['gl' + name]
        fn.argtypes = [TYPES[t] for t in sig]
        fn.restype = result
        return fn(*args)

    def obj(self, kind, key):
        if not key:
            return 0
        if kind == 'Program' and (kind, key) not in self.ids:
            self.ids[kind, key] = self.call('CreateProgram', '', [], c.c_uint)
        return self.ids[kind, key]

    def run(self, payload):
        if not payload:
            raise ValueError('empty batch')
        native = getattr(self.backend, 'native', None)
        # read_exact returns writable bytearrays. Only immutable direct test
        # inputs need a copy for ctypes.from_buffer.
        if native and payload.readonly:
            payload = memoryview(bytearray(payload))
        while payload:
            if native:
                consumed = native.replay(c.byref(c.c_char.from_buffer(payload)), len(payload))
                if consumed < 0:
                    raise ValueError('native GLES failure')
                if consumed:
                    payload = payload[consumed:]
                    continue
            index, size = struct.unpack_from('<II', payload)
            if not 1 <= index <= len(COMMANDS):
                raise ValueError('unknown command')
            name, sig = COMMANDS[index-1]
            end = 8 + 4*len(sig)
            if end + size > len(payload) or (size and 'p' not in sig):
                raise ValueError('invalid record')
            args = list(struct.unpack_from('<' + ''.join(
                t if t in 'fi' else 'I' for t in sig), payload, 8))
            self.execute(name, sig, args, bytes(payload[end:end+size]))
            self.backend._check()
            payload = payload[end+size:]

    def execute(self, name, sig, a, data):
        if len(self.ids) > 65536 or len(self.locations) > 65536:
            raise ValueError('object limit')
        if sig == 'ip':
            kind = name[3:-1] if name.startswith('Gen') else name[6:-1]
            if not 0 <= a[0] <= 65536 or len(data) != 4*a[0]:
                raise ValueError('object count')
            keys = struct.unpack(f'<{a[0]}I', data)
            objects = (c.c_uint * a[0])()
            if name.startswith('Gen'):
                self.call(name, sig, [a[0], objects])
                self.ids.update(((kind, k), v) for k, v in zip(keys, objects))
            else:
                for i, key in enumerate(keys):
                    objects[i] = self.ids.pop((kind, key), 0)
                    if kind == 'Buffer':
                        for target in self.bound:
                            if self.bound[target] == key:
                                self.bound[target] = 0
                self.call(name, sig, [a[0], objects])
            return
        if name == 'CreateShader':
            self.ids['Shader', a[0]] = self.call(name, 'u', a[1:], c.c_uint)
            return
        if name == 'CompileShader':
            if not data or b'\0' in data:
                raise ValueError('shader source')
            shader = self.obj('Shader', a[0])
            self.call('ShaderSource', 'uipp', [shader, 1, c.byref(c.c_char_p(data)), None])
            a, sig = [shader], 'u'
        elif name == 'DeleteShader':
            a[0] = self.ids.pop(('Shader', a[0]))
        elif name in ('AttachShader', 'DetachShader'):
            a = [self.obj('Program', a[0]), self.obj('Shader', a[1])]
        elif name in ('BindAttribLocation', 'GetUniformLocation', 'GetAttribLocation'):
            if not data or data[-1]:
                raise ValueError('unterminated name')
            program = self.obj('Program', a[0])
            if name == 'GetAttribLocation':
                if self.call(name, 'up', [program, data], c.c_int) != a[1]:
                    raise ValueError('attribute location mismatch')
                return
            if name == 'GetUniformLocation':
                self.locations[a[0], a[1]] = self.call(name, 'up', [program, data], c.c_int)
                return
            a = [program, a[1], data]
        elif name in ('LinkProgram', 'UseProgram', 'DeleteProgram'):
            if name == 'UseProgram':
                self.program = a[0]
            key = a[0]
            a[0] = self.obj('Program', key)
            if name == 'DeleteProgram':
                self.ids.pop(('Program', key), None)
        elif name.startswith('Uniform'):
            if a[0] == -1:
                return
            a[0] = self.locations[self.program, a[0]]
            if sig.endswith('p'):
                n = int(next(ch for ch in name if ch.isdigit()))
                if len(data) != 4*a[1]*n*(n if 'Matrix' in name else 1):
                    raise ValueError('uniform size')
                a[-1] = data
        elif name.startswith('Bind') and name[4:] in KINDS:
            if name == 'BindBuffer':
                if a[0] not in (0x8892, 0x8893):
                    raise ValueError('buffer target')
                self.bound[a[0]] = a[1]
            a[1] = self.obj(name[4:], a[1])
        elif name.startswith('Framebuffer'):
            a[3] = self.obj('Texture' if name.endswith('2D') else 'Renderbuffer', a[3])
        elif name in ('BufferData', 'BufferSubData'):
            size = a[1] if name == 'BufferData' else a[2]
            if size > 16 << 20 or (len(data) != size and (data or name == 'BufferSubData')):
                raise ValueError('buffer size')
            a[sig.index('p')] = data or None
        elif name == 'PixelStorei':
            if a[0] not in (0xcf5, 0xd05) or a[1] not in (1, 2, 4, 8):
                raise ValueError('pixel store')
            if a[0] == 0xcf5:
                self.unpack = a[1]
        elif name in ('TexImage2D', 'TexSubImage2D'):
            w, h = a[3:5] if name == 'TexImage2D' else a[4:6]
            fmt, typ = a[6:8]
            n = {0x1908:4, 0x80e1:4, 0x1907:3, 0x190a:2, 0x1906:1, 0x1909:1}[fmt]
            if typ != 0x1401:
                n = {0x8363:2, 0x8033:2, 0x8034:2}[typ]
            row = (w*n+self.unpack-1) & -self.unpack
            required = (h-1)*row+w*n if h else 0
            if not (0 <= w <= 4096 and 0 <= h <= 4096) or (
                    len(data) != required and (data or name == 'TexSubImage2D')):
                raise ValueError('texture size')
            a[-1] = data or None
        elif name == 'InlineElements':
            size = {0x1401: 1, 0x1403: 2}[a[2]]
            if self.bound.get(0x8893) or len(data) != a[1]*size:
                raise ValueError('inline indices')
            name, a[-1] = 'DrawElements', data
        elif 'o' in sig:
            if not self.bound.get(0x8892 if name == 'VertexAttribPointer' else 0x8893):
                raise ValueError('client pointer')
        elif 'p' in sig:
            raise ValueError('unhandled pointer')
        self.call(name, sig, a)
        if name in ('CompileShader', 'LinkProgram'):
            status = c.c_int()
            shader = name == 'CompileShader'
            self.call('GetShaderiv' if shader else 'GetProgramiv', 'uup',
                      [a[0], 0x8b81 if shader else 0x8b82, c.byref(status)])
            if not status.value:
                raise ValueError(name)
