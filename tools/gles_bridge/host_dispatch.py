"""NGLS v1 validation backend. One Session per connected stream."""
import struct
from enum import IntEnum

HEADER = struct.Struct("<5I")
MAGIC, VERSION, REPLY = 0x534C474E, 1, 0x80000000
MAX_PAYLOAD, MAX_DIM, MAX_OBJECTS = 16 << 20, 4096, 65536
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


WORDS = (0, 1, 2, 3, 1, 1, 0, 3, 3, 3, 3)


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
    def __init__(self, *, uint_indices=False):
        self.supported = CORE | HARNESS | (UINT_INDICES if uint_indices else 0)
        self.caps = 0
        self.objects = {}
        self.current = (0, 0, 0)
        self.swaps = self.draws = 0
        self.uploaded = 0

    def serve(self, sock):
        """Own and close sock. Framing errors are fatal; never resynchronize."""
        with sock:
            serial = 1
            while True:
                request = read_request(sock, serial)
                if request is None:
                    return
                op, payload = request
                status, value = self.dispatch(op, payload)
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
        if len(payload) < words * 4 or (op < Op.DRAW_ELEMENTS and len(payload) != words * 4):
            return INVALID, 0
        args = struct.unpack_from(f"<{words}I", payload)
        data = memoryview(payload)[words * 4:]
        if op == Op.HELLO:
            mask, = args
            if mask & ~self.supported or mask & (CORE | HARNESS) != CORE | HARNESS:
                return UNSUPPORTED, 0
            self.caps = mask
            return OK, mask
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
