# SPDX-License-Identifier: GPL-3.0-or-later
# Derived from DrumSlayers' cluster-media/lvds.py and nac.py, GPL-3.0-or-later.
"""Export client FIFO encoding and observed LVDS media decoding."""
import os
import re
import struct

SOURCE_USB = 0x06
SOURCE_ANDROID_AUTO = 0x14
COVER, TITLE, ALBUM, ARTIST, APP = 0x04, 0x09, 0x10, 0x11, 0x12
_HEADER = struct.Struct('<HBIBB')
_ENTRY = re.compile(rb'([\x04\x09\x10\x11\x12])\x00\x00\x08..\x00(...)..', re.S)
_MAGIC = b'\xa8\x52\x77\x8d'


def encode_export_frame(source: int, objects, pid: int | None = None) -> bytes:
    """Encode (tag, bytes) objects as a libExportClient FIFO message."""
    objects = list(objects)
    body = b''.join(b'\x77\x8d' + struct.pack('<BH', tag, len(data)) + data for tag, data in objects)
    return _MAGIC + _HEADER.pack(7 + len(body), 0, os.getpid() if pid is None else pid, source, len(objects)) + body


def rewrite_export_source(frame: bytes, source: int = SOURCE_USB) -> bytes:
    """Change the FIFO message source, preserving every other byte.

    This acts on the client FIFO message, not an LVDS frame whose checksum would
    need to be updated separately.
    """
    if len(frame) < 13 or frame[:4] != _MAGIC:
        raise ValueError('invalid export FIFO header')
    length, reserved, _, _, count = _HEADER.unpack_from(frame, 4)
    if reserved != 0 or length != len(frame) - 6:
        raise ValueError('invalid export FIFO length or reserved field')
    offset = 13
    for _ in range(count):
        if offset + 5 > len(frame) or frame[offset:offset + 2] != b'\x77\x8d':
            raise ValueError('invalid export object header')
        size = struct.unpack_from('<H', frame, offset + 3)[0]
        offset += 5 + size
        if offset > len(frame):
            raise ValueError('truncated export object')
    if offset != len(frame):
        raise ValueError('unexpected trailing export data')
    if not 0 <= source <= 255:
        raise ValueError('source must fit in one byte')
    return frame[:11] + bytes([source]) + frame[12:]


def strip_bgrx_padding(frame: bytes) -> bytes:
    data = bytearray(frame)
    del data[3::4]
    return bytes(data)


def parse_media_objects(frame: bytes) -> dict[int, bytes]:
    """Find observed LVDS media objects; reject truncated object payloads."""
    data = strip_bgrx_padding(frame)
    result = {}
    offset = 0
    while match := _ENTRY.search(data, offset):
        size = int.from_bytes(match[2], 'big')
        end = match.end() + size
        if end > len(data):
            raise ValueError('truncated LVDS media object')
        result[match[1][0]] = data[match.end():end]
        offset = end
    return result


def build_session_ack(session: int) -> bytes:
    """CAN ID 0x31F payload acknowledging an LVDS session."""
    return bytes((0x40, session, 0, 0))
