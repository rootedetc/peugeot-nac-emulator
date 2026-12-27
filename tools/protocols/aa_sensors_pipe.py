# SPDX-License-Identifier: GPL-3.0-or-later
# Derived from DrumSlayers' sensors/frame.py, GPL-3.0-or-later.
"""AndroidAutoPipe frame and sensor payload encoding."""
import struct

SYNC = b'\xaa\xaa'
MAX_CONTENT = 0x284c
ENVIRONMENT = 8
FUEL = 9
HEADER = struct.Struct('<8s8sII50s2xI')


def fletcher8(data: bytes) -> int:
    a = b = 0
    for byte in data:
        a = (a + byte) % 255
        b = (b + a) % 255
    return b


def encode_frame(function: int, content: bytes, sequence: int, sender: bytes = b'nac508-bridge') -> bytes:
    if len(content) > MAX_CONTENT:
        raise ValueError('content too long')
    if len(sender) > 50:
        raise ValueError('sender too long')
    body = HEADER.pack(b'aap', b'1.0', function, len(content), sender, sequence) + content
    return SYNC + body + bytes((fletcher8(body),))


def build_fuel_frame(sequence: int, level_percent: int | None = None, range_km: int | None = None,
                     low: bool | None = None, sender: bytes = b'nac508-bridge') -> bytes:
    payload = struct.pack('<64x?3xi?3xi??2x', level_percent is not None, level_percent or 0,
                          range_km is not None, range_km or 0, low is not None, bool(low))
    return encode_frame(FUEL, payload, sequence, sender)


def build_environment_frame(sequence: int, celsius: float | None = None, pressure_kpa: float | None = None,
                            sender: bytes = b'nac508-bridge') -> bytes:
    def e3(value):
        return 0 if value is None else round(value * 1000)
    payload = struct.pack('<64x?3xi?3xi', celsius is not None, e3(celsius),
                          pressure_kpa is not None, e3(pressure_kpa))
    return encode_frame(ENVIRONMENT, payload, sequence, sender)
