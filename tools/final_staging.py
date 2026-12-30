"""Cache finalized staging bytes, independently of temporary staging paths."""
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys
import time

if __package__:
    from . import overlay_cache
else:
    import overlay_cache


def cached(name, material, destination, build, markers=None):
    import json
    start = time.monotonic()
    key, _ = overlay_cache.build_digest(name, material)
    root = overlay_cache.cache_root() / 'final-v1'
    blob = root / key
    manifest = blob.with_suffix('.json')
    enabled = overlay_cache.cache_enabled()
    data = None
    if enabled:
        try:
            candidate = blob.read_bytes()
            meta = json.loads(manifest.read_bytes())
            if (isinstance(meta, dict) and meta.get('key') == key and
                    hashlib.sha256(candidate).hexdigest() == meta.get('sha256') and
                    isinstance(meta.get('markers'), list) and
                    all(isinstance(line, str) for line in meta['markers'])):
                if markers is not None:
                    markers.extend(meta['markers'])
                data = candidate
        except (OSError, ValueError):
            pass
    result = 'hit' if data is not None else 'miss' if enabled else 'bypass'
    if data is None:
        data = build()
        if enabled:
            root.mkdir(parents=True, exist_ok=True)
            overlay_cache.atomic_write_bytes(blob, data, 0o600)
            meta = dict(key=key, sha256=hashlib.sha256(data).hexdigest(), markers=markers or [])
            overlay_cache.atomic_write_bytes(manifest, json.dumps(meta).encode(), 0o600)
    overlay_cache.atomic_write_bytes(destination, data)
    print(f'NAC_STAGING name={name} result={result} elapsed_s={time.monotonic()-start:.4f}', file=sys.stderr)
    return result


def pack(root, destination):
    import gzip
    import json
    paths = sorted(root.rglob('*'))
    material = [overlay_cache.sha256_file(Path(__file__))]
    names = []
    for path in paths:
        name = str(path.relative_to(root))
        mode = path.lstat().st_mode
        content = (os.readlink(path) if stat.S_ISLNK(mode) else
                   overlay_cache.sha256_file(path) if stat.S_ISREG(mode) else '')
        material.append(json.dumps([name, mode, content]))
        names.append(os.fsencode(name) + b'\0')

    def build():
        raw = subprocess.run(['cpio', '-0', '-o', '-H', 'newc'], cwd=root,
                             input=b''.join(names), stdout=subprocess.PIPE, check=True)
        return gzip.compress(raw.stdout, mtime=0)

    return cached('tree', material, destination, build)


if __name__ == '__main__':
    pack(Path(sys.argv[1]), Path(sys.argv[2]))
