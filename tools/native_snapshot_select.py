"""Identity for automatic native resume. Explicit loads retain legacy validation."""
import gzip
import hashlib
import json
import os
from pathlib import Path
import sys
import zlib

import native_snapshot as snapshots


def digest(path):
    result = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            result.update(chunk)
    return result.hexdigest()


def initrd_digest(base, boot, base_digest):
    # The stock archive is copied verbatim. Repacked newc layers have fresh
    # gzip headers, host inode numbers, device IDs and modification times.
    with Path(boot).open('rb') as stream:
        prefix = stream.read(Path(base).stat().st_size)
        if hashlib.sha256(prefix).hexdigest() != base_digest:
            return digest(boot)
        layers = bytearray(gzip.decompress(stream.read()))
    links = {}
    pos = 0
    while pos < len(layers):
        if layers[pos] == 0:
            pos += 1
            continue
        if layers[pos:pos+6] != b'070701' or pos + 110 > len(layers):
            raise ValueError('unexpected overlay archive')
        size = int(layers[pos+54:pos+62], 16)
        name = int(layers[pos+94:pos+102], 16)
        layers[pos+46:pos+54] = b'00000000'
        # Staging can hard-link a cached file. Its host link count varies
        # with concurrent runs. Encode only links within this archive.
        key = bytes(layers[pos+6:pos+14] + layers[pos+62:pos+78])
        mode = int(layers[pos+14:pos+22], 16)
        inode = 0
        if mode & 0o170000 == 0o100000 and int(layers[pos+38:pos+46], 16) > 1:
            inode = links.setdefault(key, pos + 1)
        if layers[pos+110:pos+110+name] == b'TRAILER!!!\0':
            links.clear()
        layers[pos+6:pos+14] = f'{inode:08x}'.encode()
        layers[pos+38:pos+46] = b'00000000'
        layers[pos+62:pos+78] = b'0' * 16
        pos = ((pos + 110 + name + 3) & ~3) + ((size + 3) & ~3)
        if not name or pos > len(layers):
            raise ValueError('truncated overlay archive')
    result = hashlib.sha256(prefix)
    result.update(layers)
    return result.hexdigest()


def fingerprint(qemu, kernel, dtb, base, boot, root, *topology):
    root = Path(root).resolve()
    stat = root.stat()
    base_digest = digest(base)
    fields = [1, digest(qemu), digest(kernel), digest(dtb), base_digest,
              initrd_digest(base, boot, base_digest), str(root), stat.st_size, stat.st_mtime_ns,
              topology]
    return hashlib.sha256(json.dumps(fields).encode()).hexdigest()


def select(directory, inputs):
    manifest = snapshots.read_manifest(directory)
    if not manifest or manifest.get('state') != 'saved':
        raise ValueError('no saved snapshot')
    if manifest.get('schema') != snapshots.MANIFEST_SCHEMA or not manifest.get('identity'):
        raise ValueError('missing or unsupported snapshot identity')
    if manifest.get('vuc') and not (Path(directory) / 'mnt-wt.img').is_file():
        raise ValueError('missing VUC backing file')
    if not os.access(directory, os.W_OK | os.X_OK):
        raise ValueError('snapshot directory is not writable')
    if manifest['identity'] != fingerprint(*inputs):
        raise ValueError('snapshot identity mismatch')


if __name__ == '__main__':
    action, directory, *inputs = sys.argv[1:]
    try:
        if action == 'record':
            snapshots.write_manifest(directory, identity=fingerprint(*inputs))
        elif action == 'select':
            select(directory, inputs)
        else:
            raise ValueError('invalid snapshot action')
    except (OSError, ValueError, EOFError, zlib.error, snapshots.SnapshotError) as error:
        sys.exit(f'native snapshot: {error}')
