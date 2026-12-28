"""NGLS v1 validation and optional pbuffer backends. One Session per connected stream."""
import struct
from contextlib import closing
from enum import IntEnum

HEADER = struct.Struct("<5I")
MAGIC, VERSION, REPLY = 0x534C474E, 1, 0x80000000
MAX_PAYLOAD, MAX_DIM, MAX_OBJECTS = 16 << 20, 4096, 65536
FRAME_PREFIX = struct.Struct("<5I")
CORE, UINT_INDICES, HARNESS, RENDER = 1, 2, 4, 8
OK, UNSUPPORTED, INVALID, BAD_STATE, LIMIT = range(5)


class Op(IntEnum):
    HELLO = 1
    CREATE_CONTEXT = 2
    MAKE_CURRENT = 3
    SWAP = 4
    CREATE_SHADER = 5
    CREATE_PROGRAM = 6
    DRAW_ARRAYS = 7
    DRAW_ELEMENTS = 8
    TEX_IMAGE = 9
    BUFFER_DATA = 10
    CLEAR_RGBA8 = 11
    COMPILE_SHADER = 12
    LINK_PROGRAM = 13
    USE_PROGRAM = 14
    POSITION2F = 15


WORDS = (0, 1, 2, 3, 1, 1, 0, 3, 3, 3, 3, 4, 1, 2, 1, 0)


class ProtocolError(ValueError):
    pass


def read_exact(sock, size, allow_eof=False):
    data = bytearray(size)
    view = memoryview(data)
    while view:
        count = sock.recv_into(view)
        if not count:
            if allow_eof and len(view) == size:
                return None
            raise ProtocolError("truncated stream")
        view = view[count:]
    return data


def read_request(sock, expected):
    header = read_exact(sock, HEADER.size, True)
    if header is None:
        return None
    magic, version, op, serial, size = HEADER.unpack(header)
    if (magic != MAGIC or version != VERSION or op & REPLY or
            serial != expected or size > MAX_PAYLOAD):
        raise ProtocolError("invalid header")
    return op, read_exact(sock, size)


class Session:
    def __init__(self, *, uint_indices=False, offscreen_factory=None):
        """Pass e.g. lambda: Offscreen(w, h, libdir) to enable RENDER.
        Direct dispatch callers must close on the same thread.
        """
        self.offscreen_factory = offscreen_factory
        self.backend = self.last_bgra = self.surface = None
        self.supported = CORE | HARNESS | (UINT_INDICES if uint_indices else 0)
        if offscreen_factory is not None:
            self.supported |= RENDER
        self.caps = 0
        self.objects = {}
        self.current = (0, 0, 0)
        self.swaps = self.draws = 0
        self.uploaded = 0
        self.vertices = 0
        self.program = None

    def close(self):
        if self.backend is not None:
            self.backend.close()
            self.backend = self.surface = self.program = None
            self.objects.clear()
            self.vertices = 0
            self.current = (0, 0, 0)

    def serve(self, sock):
        """Own and close sock. Framing errors are fatal; never resynchronize."""
        with sock, closing(self):
            serial = 1
            while True:
                request = read_request(sock, serial)
                if request is None:
                    return
                op, payload = request
                status, value = self.dispatch(op, payload)
                if status == OK and op == Op.SWAP and len(payload) == 16:
                    size = FRAME_PREFIX.size + len(self.last_bgra)
                    sock.sendall(HEADER.pack(MAGIC, VERSION, op | REPLY, serial, size)
                                 + struct.pack("<II", status, value) + payload[4:])
                    sock.sendall(self.last_bgra)
                else:
                    sock.sendall(HEADER.pack(MAGIC, VERSION, op | REPLY, serial, 8)
                                 + struct.pack("<II", status, value))
                if status != OK:
                    return
                serial += 1

    def dispatch(self, op, payload):
        if len(payload) > MAX_PAYLOAD:
            return LIMIT, 0
        try:
            op = Op(op)
        except ValueError:
            return UNSUPPORTED, 0
        if (op == Op.HELLO) != (self.caps == 0):
            return BAD_STATE, 0
        words = WORDS[op]
        if op == Op.SWAP and self.caps & RENDER and len(payload) == 16:
            words = 4
        variable = op in (Op.DRAW_ELEMENTS, Op.TEX_IMAGE, Op.BUFFER_DATA,
                          Op.COMPILE_SHADER, Op.POSITION2F)
        if len(payload) < words * 4 or (not variable and len(payload) != words * 4):
            return INVALID, 0
        args = struct.unpack_from(f"<{words}I", payload)
        data = memoryview(payload)[words * 4:]
        if op == Op.HELLO:
            mask, = args
            valid = (CORE | HARNESS, CORE | HARNESS | UINT_INDICES, CORE | RENDER)
            if mask & ~self.supported or mask not in valid:
                return UNSUPPORTED, 0
            self.caps = mask
            return OK, mask
        if self.caps & RENDER:
            try:
                return self._render(op, args, data)
            except (OSError, RuntimeError, ValueError, AttributeError):
                self.close()
                return UNSUPPORTED, 0
        if op >= Op.CLEAR_RGBA8:
            return UNSUPPORTED, 0
        ctx, draw, _ = self.current
        if op == Op.CREATE_CONTEXT:
            if args != (2, 0):
                return UNSUPPORTED, 0
        elif op == Op.MAKE_CURRENT:
            context, surface, read = args
            if any(args) and (self.objects.get(context) != (Op.CREATE_CONTEXT, 0)
                              or not surface or not read):
                return BAD_STATE, 0
            self.current = args
        elif not ctx:
            return BAD_STATE, 0
        elif op == Op.SWAP:
            if args != (draw,):
                return BAD_STATE, 0
            self.swaps += 1
        elif op == Op.CREATE_SHADER:
            if args[0] not in (0x8B30, 0x8B31):
                return UNSUPPORTED, 0
        elif op in (Op.DRAW_ARRAYS, Op.DRAW_ELEMENTS):
            if args[0] > 6:
                return INVALID, 0
            if op == Op.DRAW_ELEMENTS:
                _, count, kind = args
                width = {0x1401: 1, 0x1403: 2, 0x1405: 4}.get(kind)
                if not width or (width == 4 and not self.caps & UINT_INDICES):
                    return UNSUPPORTED, 0
                if count * width != len(data):
                    return INVALID, 0
            elif args[1] + args[2] > 0x7FFFFFFF:
                return INVALID, 0
            self.draws += 1
        elif op == Op.TEX_IMAGE:
            texture, w, h = args
            if not texture or not (0 < w <= MAX_DIM and 0 < h <= MAX_DIM) or len(data) != w*h*4:
                return INVALID, 0
            self.uploaded += len(data)
        elif op == Op.BUFFER_DATA:
            buf, target, usage = args
            if not buf or target not in (0x8892, 0x8893) or usage not in (0x88E0, 0x88E4, 0x88E8):
                return INVALID, 0
            self.uploaded += len(data)
        if op in (Op.CREATE_CONTEXT, Op.CREATE_SHADER, Op.CREATE_PROGRAM):
            if len(self.objects) >= MAX_OBJECTS:
                return LIMIT, 0
            handle = len(self.objects) + 1
            self.objects[handle] = (op, 0 if op == Op.CREATE_CONTEXT else ctx)
            return OK, handle
        return OK, 0

    def _render(self, op, args, data):
        # One fixed-size pbuffer per stream. Never acknowledge validation-only draws.
        if op == Op.CREATE_CONTEXT:
            if args != (2, 0):
                return UNSUPPORTED, 0
            if self.backend is not None:
                return LIMIT, 0
            self.backend = self.offscreen_factory()
            self.backend.make_current(False)
            return OK, 1
        if op == Op.MAKE_CURRENT:
            ctx, draw, read = args
            if any(args):
                if ctx != 1 or not self.backend or not draw or draw != read:
                    return BAD_STATE, 0
                if self.surface is not None and draw != self.surface:
                    return UNSUPPORTED, 0
                self.surface = draw
            if self.backend is not None:
                self.backend.make_current(bool(ctx))
            self.current = args
            return OK, 0
        if not self.current[0]:
            return BAD_STATE, 0
        if op in (Op.COMPILE_SHADER, Op.LINK_PROGRAM):
            if len(self.objects) >= MAX_OBJECTS:
                return LIMIT, 0
            handle = len(self.objects) + 2  # 1 is the context
            if op == Op.COMPILE_SHADER:
                kind, = args
                if kind not in (0x8B31, 0x8B30):
                    return UNSUPPORTED, 0
                if not data or 0 in data:
                    return INVALID, 0
                name = self.backend.compile_shader(kind, bytes(data))
            else:
                vertex, fragment = (self.objects.get(i) for i in args)
                if not vertex or vertex[0] != 0x8B31 or not fragment or fragment[0] != 0x8B30:
                    return BAD_STATE, 0
                kind = Op.LINK_PROGRAM
                name = self.backend.link_program(vertex[1], fragment[1])
            if not name:
                return INVALID, 0
            self.objects[handle] = (kind, name)
            return OK, handle
        if op == Op.USE_PROGRAM:
            program = self.objects.get(args[0])
            if not program or program[0] != Op.LINK_PROGRAM:
                return BAD_STATE, 0
            self.backend.use_program(program[1])
            self.program = args[0]
        elif op == Op.POSITION2F:
            if not data or len(data) % 8:
                return INVALID, 0
            self.backend.position2f(bytes(data))
            self.vertices = len(data) // 8
            self.uploaded += len(data)
        elif op == Op.DRAW_ARRAYS:
            mode, first, count = args
            if mode != 4 or not self.program:
                return UNSUPPORTED, 0
            if first + count > self.vertices:
                return INVALID, 0
            self.backend.draw_triangles(first, count)
            self.draws += 1
        elif op == Op.CLEAR_RGBA8:
            if max(args) > 255:
                return INVALID, 0
            self.backend.clear_rgba8(*args)
        elif op == Op.SWAP:
            if args[0] != self.surface:
                return BAD_STATE, 0
            self.last_bgra = None
            if len(args) == 4:
                w, h, stride = args[1:]
                if not (0 < w <= MAX_DIM and 0 < h <= MAX_DIM and stride == 4*w):
                    return INVALID, 0
                if stride*h > MAX_PAYLOAD - FRAME_PREFIX.size:
                    return LIMIT, 0
                if (w, h) != (self.backend.width, self.backend.height):
                    return INVALID, 0
            pixels = self.backend.read_bgra()
            if len(args) == 4 and (not isinstance(pixels, bytes) or len(pixels) != stride*h):
                return INVALID, 0
            self.last_bgra = pixels
            self.swaps += 1
        else:
            return UNSUPPORTED, 0
        return OK, 0
