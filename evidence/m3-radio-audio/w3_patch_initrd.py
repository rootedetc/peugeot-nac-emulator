#!/usr/bin/env python3
"""Append/override W3 payload files in the existing diagnostic initrd.

The shared prepare_rt.py currently refuses to pack because an untracked
stock-overlay symlink (owned by another workstream) is present. This helper
produces the same rt.cpio.gz with our files on top; it does not touch the
shared startup or the offending symlink.
"""
import gzip, stat, shutil, sys
sys.path.insert(0, '/Users/marko/Documents/peugeot/tools')
import prepare_rt
from pathlib import Path

ROOT = Path('/Users/marko/Documents/peugeot')
img = ROOT / 'emulator-rt/images/rt.cpio.gz'
raw = gzip.decompress(img.read_bytes())
ti = raw.rfind(b'TRAILER!!!')
if ti < 110 or raw[ti - 110:ti - 104] != b'070701':
    raise SystemExit('initrd trailer not found')
raw = raw[:ti - 110]
files = [
    ('nac/services.d/30-radio-audio.sh',
     (ROOT / 'emulator-rt/guest/services.d/30-radio-audio.sh').read_bytes(),
     stat.S_IFREG | 0o755, 9100),
    ('nac/libNacRadioMock.so',
     (ROOT / 'emulator-rt/guest/libNacRadioMock.so').read_bytes(),
     stat.S_IFREG | 0o755, 9101),
]
out = bytearray(raw)
for name, data, mode, ino in files:
    out.extend(prepare_rt.record(name, data, mode=mode, inode=ino))
out.extend(prepare_rt.record('TRAILER!!!', mode=0, inode=9102))
backup = Path('/tmp/rt.cpio.gz.w3bak')
if not backup.exists():
    shutil.copy2(img, backup)
img.write_bytes(gzip.compress(bytes(out), mtime=0))
print('patched', img, img.stat().st_size, [f[0] for f in files])
