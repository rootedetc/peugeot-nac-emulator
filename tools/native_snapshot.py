"""Manage private snapshot=on overlays and request a clean QMP save.

POSIX hosts share one implementation: the launcher exports the snapshot
directory and tools/patches/qemu-snapshot-seed.patch stages the overlay with
read/write(2) + link(2). Only the window differs (macOS cocoa, Linux headless).
"""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

from native_p0_witness import Qmp


def prepare(directory, root, vuc):
    directory.mkdir(mode=0o700)
    for name, base in [('root', root), ('vuc', vuc)]:
        if base:
            if name == 'vuc':
                shutil.copyfile(base, directory / 'mnt-wt.img')
                base = directory / 'mnt-wt.img'
            subprocess.run(['qemu-img', 'create', '-f', 'qcow2', '-b',
                            str(base.absolute()), '-F', 'raw',
                            directory / (name + '.qcow2')], check=True)


def validate(directory, vuc):
    if (directory / 'mnt-wt.img').exists() != bool(vuc):
        raise ValueError('VUC persistence must match the saved VM')
    for name in (['root', 'vuc'] if vuc else ['root']):
        disk = directory / (name + '.saved')
        info = json.loads(subprocess.check_output(
            ['qemu-img', 'info', '--output=json', disk]))
        if info['format'] != 'qcow2' or not any(
                s['name'] == 'nac-ready' for s in info.get('snapshots', [])):
            raise ValueError(f'No nac-ready snapshot in {disk}')


def save(sock, client=None):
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'validate', 'save'])
    parser.add_argument('path', type=Path)
    parser.add_argument('--root', type=Path)
    parser.add_argument('--vuc', type=Path)
    args = parser.parse_args()
    if args.action == 'prepare':
        if not args.root:
            parser.error('prepare requires --root')
        prepare(args.path, args.root, args.vuc)
    elif args.action == 'validate':
        validate(args.path, args.vuc)
    else:
        save(args.path)
