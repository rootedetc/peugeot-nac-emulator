#!/usr/bin/env python3
"""Convert a binary PPM (P6) to PNG without third-party libraries.

The witnesses save raw PPMs; a PNG is needed to attach/share evidence (and for
the model to inspect it). Pure zlib + struct, so it runs under the system
/usr/bin/python3 that the witnesses use.
"""
import struct
import sys
import zlib


def read_ppm(path):
    data = open(path, 'rb').read()
    if not data.startswith(b'P6'):
        raise SystemExit(f'{path}: not a binary PPM (P6)')
    # Header: P6 <w> <h> <maxval>, arbitrary whitespace (no comments in ours).
    parts = data.split(None, 4)
    if len(parts) < 5:
        raise SystemExit(f'{path}: truncated PPM header')
    width, height = int(parts[1]), int(parts[2])
    pix = parts[4]
    want = width * height * 3
    if len(pix) < want:
        raise SystemExit(f'{path}: {len(pix)} pixel bytes, expected {want}')
    return width, height, pix[:want]


def png_chunk(kind, payload):
    chunk = kind + payload
    return struct.pack('>I', len(payload)) + chunk + struct.pack('>I', zlib.crc32(chunk) & 0xFFFFFFFF)


def write_png(path, width, height, rgb):
    rows = bytearray()
    stride = width * 3
    for y in range(height):
        rows.append(0)  # filter type none
        rows += rgb[y * stride:(y + 1) * stride]
    png = bytearray(b'\x89PNG\r\n\x1a\n')
    png += png_chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    png += png_chunk(b'IDAT', zlib.compress(bytes(rows), 6))
    png += png_chunk(b'IEND', b'')
    open(path, 'wb').write(png)


def main():
    if len(sys.argv) < 3:
        raise SystemExit('usage: ppm_to_png.py in.ppm out.png [in.ppm out.png ...]')
    args = sys.argv[1:]
    if len(args) % 2:
        raise SystemExit('usage: ppm_to_png.py in.ppm out.png [...]')
    for i in range(0, len(args), 2):
        w, h, rgb = read_ppm(args[i])
        write_png(args[i + 1], w, h, rgb)
        print(f'{args[i]} -> {args[i + 1]} ({w}x{h})')


if __name__ == '__main__':
    main()
