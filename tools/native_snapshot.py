"""Manage private snapshot=on overlays and request a clean QMP save.

POSIX hosts share one implementation: the launcher exports the snapshot
directory and tools/patches/qemu-snapshot-seed.patch stages the overlay with
read/write(2) + link(2). The window differs (macOS Cocoa, Linux SDL2 or
headless).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess

from native_p0_witness import Qmp

MANIFEST_NAME = 'snapshot.json'
MANIFEST_SCHEMA = 'nac-native-snapshot/1'

class SnapshotError(ValueError):
    """Fail-closed snapshot directory, disk, or manifest problem."""


def default_qemu():
    return Path(os.environ.get('NAC_QEMU') or
                (Path.home() / 'nac-qemu-native' / 'qemu-system-arm'))


def qemu_sha256(qemu):
    path = Path(qemu) if qemu else default_qemu()
    if not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b''):
            digest.update(chunk)
    return digest.hexdigest()


def manifest_path(directory):
    return Path(directory) / MANIFEST_NAME


def write_manifest(directory, **fields):
    directory = Path(directory)
    payload = {
        'schema': MANIFEST_SCHEMA,
        'vehicle_tested': False,
        'installable': False,
    }
    existing = {}
    path = manifest_path(directory)
    if path.is_file():
        try:
            existing = json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            existing = {}
    payload.update(existing)
    payload.update(fields)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + '\n')
    return payload


def read_manifest(directory):
    path = manifest_path(directory)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as error:
        raise SnapshotError(f'corrupt snapshot manifest {path}: {error}')
    if not isinstance(data, dict):
        raise SnapshotError(f'corrupt snapshot manifest {path}: not an object')
    return data


def prepare(directory, root, vuc, qemu=None):
    directory = Path(directory)
    qemu = Path(qemu) if qemu else default_qemu()
    if directory.exists():
        raise SnapshotError(f'snapshot directory already exists: {directory}')
    # parents=True: the witness default (/tmp/opencode/nac-snap-slot<N>) has
    # a parent that does not exist on a stock macOS host, so a leaf-only
    # mkdir failed the save lane before QEMU ever started.
    directory.mkdir(mode=0o700, parents=True)
    for name, base in [('root', root), ('vuc', vuc)]:
        if base:
            if name == 'vuc':
                shutil.copyfile(base, directory / 'mnt-wt.img')
                base = directory / 'mnt-wt.img'
            try:
                subprocess.run(['qemu-img', 'create', '-f', 'qcow2', '-b',
                                str(Path(base).absolute()), '-F', 'raw',
                                directory / (name + '.qcow2')], check=True)
            except FileNotFoundError as error:
                raise SnapshotError('qemu-img not found; cannot prepare '
                                    'snapshot overlays') from error
            except subprocess.CalledProcessError as error:
                raise SnapshotError(
                    f'qemu-img create failed for {name}: {error}') from error
    write_manifest(
        directory,
        state='prepared',
        qemu=str(qemu),
        qemu_sha256=qemu_sha256(qemu),
        vuc=bool(vuc),
        root=str(Path(root).absolute()) if root else None,
        prepared_at=datetime.now(timezone.utc).isoformat(),
        saved_at=None,
    )


def _qemu_img_info(disk):
    disk = Path(disk)
    if not disk.is_file():
        raise SnapshotError(f'missing snapshot disk {disk}')
    try:
        raw = subprocess.check_output(
            ['qemu-img', 'info', '--output=json', str(disk)],
            stderr=subprocess.PIPE)
    except FileNotFoundError as error:
        raise SnapshotError('qemu-img not found; cannot validate snapshot') from error
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or b'').decode('utf-8', 'replace').strip()
        raise SnapshotError(
            f'corrupt or unreadable snapshot disk {disk}'
            + (f': {detail}' if detail else '')) from error
    try:
        info = json.loads(raw)
    except json.JSONDecodeError as error:
        raise SnapshotError(
            f'qemu-img returned non-JSON for {disk}') from error
    return info


def validate(directory, vuc, qemu=None):
    directory = Path(directory)
    warnings = []
    if not directory.is_dir():
        raise SnapshotError(f'snapshot directory missing: {directory}')
    saved = [(directory / 'root.saved').is_file()]
    if vuc:
        saved.append((directory / 'vuc.saved').is_file())
    prepared = (directory / 'root.qcow2').is_file()
    if not all(saved):
        if prepared:
            raise SnapshotError(
                f'snapshot was prepared but never saved: {directory} '
                '(missing root.saved/vuc.saved with nac-ready)')
        raise SnapshotError(
            f'snapshot disks missing in {directory} '
            '(need root.saved carrying nac-ready)')
    if (directory / 'mnt-wt.img').exists() != bool(vuc):
        raise SnapshotError('VUC persistence must match the saved VM')
    for name in (['root', 'vuc'] if vuc else ['root']):
        disk = directory / (name + '.saved')
        info = _qemu_img_info(disk)
        if info.get('format') != 'qcow2':
            raise SnapshotError(
                f'corrupt snapshot disk {disk}: expected qcow2, got '
                f'{info.get("format")!r}')
        if not any(s.get('name') == 'nac-ready'
                   for s in info.get('snapshots', [])):
            raise SnapshotError(f'No nac-ready snapshot in {disk}')
    qemu = Path(qemu) if qemu else default_qemu()
    current = qemu_sha256(qemu)
    try:
        manifest = read_manifest(directory)
    except SnapshotError:
        raise
    if manifest is None:
        warnings.append('snapshot_manifest_missing')
    else:
        saved_hash = manifest.get('qemu_sha256')
        if saved_hash and current and saved_hash != current:
            warnings.append(
                'snapshot_qemu_hash_mismatch saved=%s current=%s'
                % (saved_hash, current))
        elif saved_hash and not current:
            warnings.append('snapshot_qemu_unhashed current binary missing')
        if manifest.get('state') not in (None, 'saved', 'prepared'):
            warnings.append('snapshot_manifest_unknown_state')
        if manifest.get('state') == 'prepared':
            warnings.append('snapshot_manifest_still_prepared')
    for warning in warnings:
        print('native_snapshot: warning %s' % warning, file=sys.stderr)
    return {'ok': True, 'warnings': warnings, 'qemu_sha256': current}


def mark_saved(directory, qemu=None):
    directory = Path(directory)
    qemu = Path(qemu) if qemu else default_qemu()
    write_manifest(
        directory,
        state='saved',
        qemu=str(qemu),
        qemu_sha256=qemu_sha256(qemu),
        saved_at=datetime.now(timezone.utc).isoformat(),
    )


def save(sock, client=None, qemu=None):
    """Request HMP `savevm nac-ready` and quit.

    A QEMU `-qmp unix:...,server=on` chardev accepts ONE client: an observer
    (a witness holding the socket for screendumps) already owns it, and a
    second connect() would block forever waiting for the greeting. Callers that
    hold a client pass it in; the standalone CLI keeps opening its own.
    """
    owned = client is None
    if owned:
        client = Qmp(sock, timeout=120)
    try:
        result = client.cmd({'execute': 'human-monitor-command',
                             'arguments': {'command-line': 'savevm nac-ready'}})
        if result.get('return') != '':
            raise RuntimeError(result)
        result = client.cmd({'execute': 'quit'})
        if 'error' in result:
            raise RuntimeError(result)
    finally:
        if owned:
            client.close()
    sock_path = Path(sock)
    directory = sock_path.parent if sock_path.name == 'qmp' else None
    if directory is not None and directory.is_dir():
        mark_saved(directory, qemu=qemu)


def _cli(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'validate', 'save'])
    parser.add_argument('path', type=Path)
    parser.add_argument('--root', type=Path)
    parser.add_argument('--vuc', type=Path)
    parser.add_argument('--qemu', type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == 'prepare':
            if not args.root:
                parser.error('prepare requires --root')
            prepare(args.path, args.root, args.vuc, qemu=args.qemu)
        elif args.action == 'validate':
            validate(args.path, args.vuc, qemu=args.qemu)
        else:
            save(args.path, qemu=args.qemu)
    except SnapshotError as error:
        print('native_snapshot: %s' % error, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(_cli())
