"""Manage private snapshot=on overlays and request a clean QMP save.

POSIX hosts share one implementation: the launcher exports the snapshot
directory and tools/patches/qemu-snapshot-seed.patch stages the overlay with
the host's fastest clone/copy primitive (falling back to read/write(2)) plus
link(2). The window differs (macOS Cocoa, Linux SDL2 or headless).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path
import shutil
import subprocess

from native_p0_witness import Qmp

MANIFEST_NAME = 'snapshot.json'
MANIFEST_SCHEMA = 'nac-native-snapshot/1'
# Device-topology fields that must match on --loadvm. QEMU migration fails
# cryptically when USB LUNs, usb-audio, RAM size, or the host binary change.
# Overlay flags (radio/connectivity mocks, GAL layer-alpha) change the packed
# guest RAM image even when QEMU devices stay the same, so they are recorded
# and compared the same way.
TOPOLOGY_KEYS = (
    'gal2d', 'audio_live', 'audio_device', 'nav_map', 'usb_mp3',
    'radio_mock', 'connectivity_mocks', 'gal_layer_alpha', 'mem', 'smp',
)
# Historical default when an older snapshot omitted an opt-in overlay flag.
# A missing key is treated as this value so --loadvm with the flag enabled
# fails closed instead of silently resuming a different guest overlay.
# Full-stack keys (--usb-mp3/--nav-map/--audio-live and the GAL2D/RAM
# defaults) use the same fail-closed rule on macOS and Linux.
TOPOLOGY_DEFAULTS = {
    'gal2d': '1',
    'audio_live': '0',
    'audio_device': 'none',
    'nav_map': '0',
    'usb_mp3': '0',
    'radio_mock': '0',
    'connectivity_mocks': '0',
    'gal_layer_alpha': '0',
    'mem': '2G',
    'smp': '4',
}
RESUME_HINT = (
    'Resume --loadvm with the same --usb-mp3/--nav-map/'
    '--audio-live/--radio-mock/--connectivity-mocks/'
    '--gal-layer-alpha/NAC_GAL2D/--mem devices that '
    '--savevm recorded, or take a new snapshot.'
)

class SnapshotError(ValueError):
    """Fail-closed snapshot directory, disk, or manifest problem."""


def default_qemu():
    return Path(os.environ.get('NAC_QEMU') or
                (Path.home() / 'nac-qemu-native' / 'qemu-system-arm'))


def host_os():
    try:
        return os.uname().sysname
    except AttributeError:
        return sys.platform


def host_arch():
    try:
        return os.uname().machine
    except AttributeError:
        return ''


def normalize_topology(topology):
    """Return a compact string-valued topology dict, or None when unset."""
    if not topology:
        return None
    out = {}
    for key in TOPOLOGY_KEYS:
        if key not in topology or topology[key] is None:
            continue
        value = topology[key]
        if isinstance(value, bool):
            out[key] = '1' if value else '0'
        else:
            out[key] = str(value)
    return out or None


# QEMU is ~95 MB and launcher/CLI flows validate the same binary repeatedly
# (inspect, validate, save). Cache the digest by resolved path+stat identity
# in-process and in a small per-user JSON cache so separate invocations skip
# re-reading the entire binary unless mtime or size changed.
_QEMU_SHA256_CACHE = {}
_QEMU_SHA256_CACHE_LIMIT = 32
_QEMU_SHA256_DISK_LIMIT = 64


def _qemu_sha256_cache_path():
    override = os.environ.get('NAC_QEMU_SHA256_CACHE')
    if override:
        return Path(override)
    cache_home = os.environ.get('XDG_CACHE_HOME')
    if not cache_home:
        try:
            cache_home = str(Path.home() / '.cache')
        except RuntimeError:
            return None
    return Path(cache_home) / 'nac-emulator' / 'qemu-sha256.json'


def _read_qemu_sha256_disk_cache():
    cache_path = _qemu_sha256_cache_path()
    if cache_path is None or not cache_path.is_file():
        return {}
    try:
        data = json.loads(cache_path.read_text())
    except (OSError, json.JSONDecodeError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _write_qemu_sha256_disk_cache(resolved, metadata, value):
    cache_path = _qemu_sha256_cache_path()
    if cache_path is None:
        return
    data = _read_qemu_sha256_disk_cache()
    key = str(resolved)
    data.pop(key, None)
    data[key] = {
        'mtime_ns': metadata.st_mtime_ns,
        'size': metadata.st_size,
        'sha256': value,
    }
    if len(data) > _QEMU_SHA256_DISK_LIMIT:
        for stale in list(data)[:-_QEMU_SHA256_DISK_LIMIT]:
            data.pop(stale, None)
    temp = cache_path.with_name(
        '%s.tmp.%d' % (cache_path.name, os.getpid()))
    try:
        cache_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        temp.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')
        os.replace(temp, cache_path)
    except OSError:
        try:
            temp.unlink()
        except OSError:
            pass


def _remember_qemu_sha256(key, value):
    _QEMU_SHA256_CACHE.pop(key, None)
    _QEMU_SHA256_CACHE[key] = value
    while len(_QEMU_SHA256_CACHE) > _QEMU_SHA256_CACHE_LIMIT:
        _QEMU_SHA256_CACHE.pop(next(iter(_QEMU_SHA256_CACHE)))


def qemu_sha256(qemu):
    path = Path(qemu) if qemu else default_qemu()
    try:
        resolved = path.resolve(strict=True)
        metadata = resolved.stat()
    except (OSError, RuntimeError):
        return None
    if not stat.S_ISREG(metadata.st_mode):
        return None
    key = (str(resolved), metadata.st_mtime_ns, metadata.st_size)
    cached = _QEMU_SHA256_CACHE.get(key)
    if cached is not None:
        return cached
    entry = _read_qemu_sha256_disk_cache().get(str(resolved))
    if (isinstance(entry, dict)
            and entry.get('mtime_ns') == metadata.st_mtime_ns
            and entry.get('size') == metadata.st_size
            and isinstance(entry.get('sha256'), str)
            and len(entry['sha256']) == 64):
        _remember_qemu_sha256(key, entry['sha256'])
        return entry['sha256']
    digest = hashlib.sha256()
    try:
        with resolved.open('rb') as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b''):
                digest.update(chunk)
    except OSError:
        return None
    value = digest.hexdigest()
    try:
        after = resolved.stat()
    except OSError:
        after = None
    if (after is not None
            and after.st_mtime_ns == metadata.st_mtime_ns
            and after.st_size == metadata.st_size):
        _remember_qemu_sha256(key, value)
        _write_qemu_sha256_disk_cache(resolved, metadata, value)
    return value


def manifest_path(directory):
    return Path(directory) / MANIFEST_NAME


def write_manifest(directory, **fields):
    directory = Path(directory)
    payload = {
        'schema': MANIFEST_SCHEMA,
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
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


def prepare(directory, root, vuc, qemu=None, topology=None):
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
    fields = dict(
        state='prepared',
        qemu=str(qemu),
        qemu_sha256=qemu_sha256(qemu),
        host_os=host_os(),
        host_arch=host_arch(),
        vuc=bool(vuc),
        root=str(Path(root).absolute()) if root else None,
        prepared_at=datetime.now(timezone.utc).isoformat(),
        saved_at=None,
    )
    recorded = normalize_topology(topology)
    if recorded:
        fields['topology'] = recorded
        fields.update(recorded)
    write_manifest(directory, **fields)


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


def _saved_topology(manifest):
    if not manifest:
        return None
    nested = manifest.get('topology')
    if isinstance(nested, dict) and nested:
        return normalize_topology(nested)
    extracted = {key: manifest[key] for key in TOPOLOGY_KEYS if key in manifest}
    return normalize_topology(extracted)


def topology_value(topology, key):
    """Saved/current value for one topology key, with fail-closed defaults."""
    if topology and key in topology and topology[key] is not None:
        return str(topology[key])
    return TOPOLOGY_DEFAULTS.get(key)


def topology_diffs(saved_topo, current_topo):
    """Actionable saved-vs-current diffs for every recorded topology key.

    Missing keys on either side take TOPOLOGY_DEFAULTS so an older snapshot
    that omitted --usb-mp3/--nav-map/--audio-live cannot silently resume a
    full-stack guest. Comparison is host-independent: macOS and Linux record
    the same string-valued keys.
    """
    diffs = []
    if not saved_topo or not current_topo:
        return diffs
    for key in TOPOLOGY_KEYS:
        saved_val = topology_value(saved_topo, key)
        current_val = topology_value(current_topo, key)
        if saved_val is None or current_val is None:
            if key not in saved_topo or key not in current_topo:
                continue
            saved_val = saved_topo.get(key)
            current_val = current_topo.get(key)
        if saved_val != current_val:
            diffs.append({
                'key': key,
                'saved': saved_val,
                'current': current_val,
                'detail': '%s saved=%s current=%s' % (key, saved_val, current_val),
            })
    return diffs


def format_topology_mismatch(diffs):
    return (
        'snapshot device topology mismatch: %s. %s'
        % ('; '.join(item['detail'] for item in diffs), RESUME_HINT)
    )


def topology_summary(topology):
    """Compact saved/current topology line for inspect and --loadvm."""
    if not topology:
        return 'unrecorded'
    parts = []
    for key in TOPOLOGY_KEYS:
        parts.append('%s=%s' % (key, topology_value(topology, key)))
    return ' '.join(parts)


def loadvm_resume_hint(directory, topology=None):
    recorded = topology or {}
    radio = topology_value(recorded, 'radio_mock') == '1'
    connectivity = topology_value(recorded, 'connectivity_mocks') == '1'
    flags = ['--full'] if radio and connectivity else ['--stock-ui']
    if not (radio and connectivity):
        if radio:
            flags.append('--radio-mock')
        if connectivity:
            flags.append('--connectivity-mocks')
    mapping = (
        ('usb_mp3', '--usb-mp3 PATH'),
        ('nav_map', '--nav-map IMG'),
        ('audio_live', '--audio-live'),
    )
    for key, flag in mapping:
        if topology_value(recorded, key) == '1':
            flags.append(flag)
    flags.extend(['--loadvm', str(directory)])
    return './run-native-qemu.sh ' + ' '.join(flags)


def validate(directory, vuc, qemu=None, topology=None):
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
            raise SnapshotError(
                'snapshot QEMU binary mismatch: saved sha256=%s current=%s. '
                'Resume with the same qemu-system-arm that wrote this snapshot '
                '(rebuild with sh tools/build_qemu_native.sh if needed).'
                % (saved_hash, current))
        elif saved_hash and not current:
            raise SnapshotError(
                'snapshot QEMU binary missing: saved sha256=%s current path=%s'
                % (saved_hash, qemu))
        saved_os = manifest.get('host_os')
        current_os = host_os()
        if saved_os and saved_os != current_os:
            raise SnapshotError(
                'snapshot host OS mismatch: saved host_os=%s current=%s. '
                'savevm/loadvm is not portable across macOS and Linux.'
                % (saved_os, current_os))
        saved_arch = manifest.get('host_arch')
        current_arch = host_arch()
        if saved_arch and current_arch and saved_arch != current_arch:
            raise SnapshotError(
                'snapshot host architecture mismatch: saved host_arch=%s '
                'current=%s' % (saved_arch, current_arch))
        saved_topo = _saved_topology(manifest)
        current_topo = normalize_topology(topology)
        if saved_topo and current_topo:
            diffs = topology_diffs(saved_topo, current_topo)
            if diffs:
                raise SnapshotError(format_topology_mismatch(diffs))
        elif saved_topo and not current_topo:
            warnings.append('snapshot_topology_unchecked')
        elif not saved_topo:
            warnings.append('snapshot_topology_unrecorded')
        if manifest.get('state') not in (None, 'saved', 'prepared'):
            warnings.append('snapshot_manifest_unknown_state')
        if manifest.get('state') == 'prepared':
            warnings.append('snapshot_manifest_still_prepared')
    for warning in warnings:
        print('native_snapshot: warning %s' % warning, file=sys.stderr)
    return {'ok': True, 'warnings': warnings, 'qemu_sha256': current}


def mark_saved(directory, qemu=None, topology=None):
    directory = Path(directory)
    qemu = Path(qemu) if qemu else default_qemu()
    fields = dict(
        state='saved',
        qemu=str(qemu),
        qemu_sha256=qemu_sha256(qemu),
        host_os=host_os(),
        host_arch=host_arch(),
        saved_at=datetime.now(timezone.utc).isoformat(),
    )
    recorded = normalize_topology(topology)
    if recorded:
        existing_topo = {}
        try:
            existing_manifest = read_manifest(directory)
        except SnapshotError:
            existing_manifest = None
        if existing_manifest and isinstance(existing_manifest.get('topology'), dict):
            existing_topo = normalize_topology(existing_manifest['topology']) or {}
        merged = dict(existing_topo)
        merged.update(recorded)
        fields['topology'] = merged
        fields.update(merged)
    write_manifest(directory, **fields)


def inspect(directory, qemu=None, topology=None):
    """Report snapshot.json compatibility vs the current host/QEMU/flags.

    Unlike validate(), inspect does not require qemu-img or a complete
    qcow2 pair: it is a metadata check an operator can run before --loadvm.
    Disk presence is recorded, never repaired. vehicle_tested=false.
    """
    directory = Path(directory)
    qemu = Path(qemu) if qemu else default_qemu()
    current_hash = qemu_sha256(qemu)
    current_os = host_os()
    current_arch = host_arch()
    current_topo = normalize_topology(topology)
    report = {
        'ok': False,
        'compatible': False,
        'directory': str(directory),
        'schema': None,
        'state': None,
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
        'saved': {},
        'current': {
            'host_os': current_os,
            'host_arch': current_arch,
            'qemu': str(qemu),
            'qemu_sha256': current_hash,
            'topology': current_topo,
        },
        'disks': {
            'root_saved': (directory / 'root.saved').is_file(),
            'vuc_saved': (directory / 'vuc.saved').is_file(),
            'root_qcow2': (directory / 'root.qcow2').is_file(),
            'mnt_wt_img': (directory / 'mnt-wt.img').is_file(),
        },
        'checks': [],
        'mismatches': [],
        'warnings': [],
        'hints': [],
        'topology_summary': {
            'saved': 'unrecorded',
            'current': topology_summary(current_topo),
        },
    }
    if not directory.is_dir():
        report['mismatches'].append('snapshot directory missing: %s' % directory)
        report['hints'].append('Pass the --savevm directory that holds snapshot.json.')
        return report
    try:
        manifest = read_manifest(directory)
    except SnapshotError as error:
        report['mismatches'].append(str(error))
        return report
    if manifest is None:
        report['mismatches'].append('snapshot.json missing in %s' % directory)
        report['hints'].append(
            'Take a new snapshot with --savevm so snapshot.json records host, '
            'QEMU and full-stack flags.')
        return report

    report['schema'] = manifest.get('schema')
    report['state'] = manifest.get('state')
    report['saved'] = {
        'host_os': manifest.get('host_os'),
        'host_arch': manifest.get('host_arch'),
        'qemu': manifest.get('qemu'),
        'qemu_sha256': manifest.get('qemu_sha256'),
        'topology': _saved_topology(manifest),
        'vuc': manifest.get('vuc'),
        'saved_at': manifest.get('saved_at'),
        'prepared_at': manifest.get('prepared_at'),
    }
    if manifest.get('schema') not in (None, MANIFEST_SCHEMA):
        report['warnings'].append(
            'snapshot_manifest_unknown_schema saved=%s current=%s'
            % (manifest.get('schema'), MANIFEST_SCHEMA))
    if manifest.get('state') == 'prepared':
        report['warnings'].append('snapshot_manifest_still_prepared')
        report['hints'].append(
            'This directory was prepared but never saved; run savevm before inspect/loadvm.')
    elif manifest.get('state') not in (None, 'saved', 'prepared'):
        report['warnings'].append('snapshot_manifest_unknown_state')

    def add_check(name, saved, current, match, hint=None):
        report['checks'].append({
            'name': name,
            'saved': saved,
            'current': current,
            'match': match,
        })
        if not match:
            report['mismatches'].append(
                '%s saved=%s current=%s' % (name, saved, current))
            if hint:
                report['hints'].append(hint)

    saved_os = manifest.get('host_os')
    if saved_os:
        add_check(
            'host_os', saved_os, current_os, saved_os == current_os,
            'savevm/loadvm is not portable across macOS and Linux; '
            'resume on the same host OS that wrote this snapshot.')
    else:
        report['warnings'].append('snapshot_host_os_unrecorded')

    saved_arch = manifest.get('host_arch')
    if saved_arch and current_arch:
        add_check(
            'host_arch', saved_arch, current_arch, saved_arch == current_arch,
            'Resume on the same host architecture that wrote this snapshot.')
    elif saved_arch and not current_arch:
        report['warnings'].append('snapshot_host_arch_unchecked')
    else:
        report['warnings'].append('snapshot_host_arch_unrecorded')

    saved_hash = manifest.get('qemu_sha256')
    if saved_hash and current_hash:
        add_check(
            'qemu_sha256', saved_hash, current_hash, saved_hash == current_hash,
            'Resume with the same qemu-system-arm that wrote this snapshot '
            '(rebuild with sh tools/build_qemu_native.sh if needed).')
    elif saved_hash and not current_hash:
        add_check(
            'qemu_sha256', saved_hash, None, False,
            'Install or rebuild the unified nine-patch QEMU at %s '
            '(sh tools/build_qemu_native.sh).' % qemu)
    else:
        report['warnings'].append('snapshot_qemu_sha256_unrecorded')

    saved_topo = _saved_topology(manifest)
    report['topology_summary'] = {
        'saved': topology_summary(saved_topo),
        'current': topology_summary(current_topo),
    }
    if saved_topo and current_topo:
        for key in TOPOLOGY_KEYS:
            saved_val = topology_value(saved_topo, key)
            current_val = topology_value(current_topo, key)
            match = saved_val == current_val
            add_check('topology.%s' % key, saved_val, current_val, match)
        diffs = topology_diffs(saved_topo, current_topo)
        if diffs:
            report['hints'].append(RESUME_HINT)
    elif saved_topo and not current_topo:
        report['warnings'].append('snapshot_topology_unchecked')
        report['hints'].append(
            'Re-run inspect with the same --usb-mp3/--nav-map/--audio-live/'
            '--radio-mock/--connectivity-mocks/--gal2d/--mem/--smp flags '
            'you intend to pass to --loadvm.')
        for key in TOPOLOGY_KEYS:
            saved_val = topology_value(saved_topo, key)
            report['checks'].append({
                'name': 'topology.%s' % key,
                'saved': saved_val,
                'current': None,
                'match': None,
            })
    elif not saved_topo:
        report['warnings'].append('snapshot_topology_unrecorded')
        report['hints'].append(
            'Older snapshot.json omitted device topology; take a new '
            '--savevm so --usb-mp3/--nav-map/--audio-live/--radio-mock/'
            'connectivity mocks are recorded.')

    if not report['disks']['root_saved']:
        report['warnings'].append('snapshot_root_saved_missing')
        report['hints'].append(
            'root.saved is missing; --loadvm needs the saved qcow2 pair.')

    report['compatible'] = not report['mismatches']
    report['ok'] = report['compatible']
    if report['compatible']:
        report['hints'].append(
            'Resume with matching flags: %s'
            % loadvm_resume_hint(directory, saved_topo or current_topo))
        report['hints'].append(
            'Headed Cocoa/SDL2 resume reprints NAC_VUC_HOME and the '
            'quick-button command.')
    return report


def format_inspect_report(report):
    """Human-readable inspect summary with saved-vs-current diffs."""
    lines = [
        'snapshot inspect: %s' % report.get('directory'),
        '  schema: %s' % (report.get('schema') or 'missing'),
        '  state: %s' % (report.get('state') or 'missing'),
        '  vehicle_tested=false installable=false installability_verified=false',
    ]
    disks = report.get('disks') or {}
    lines.append(
        '  disks: root.saved=%s vuc.saved=%s root.qcow2=%s mnt-wt.img=%s'
        % (int(bool(disks.get('root_saved'))),
           int(bool(disks.get('vuc_saved'))),
           int(bool(disks.get('root_qcow2'))),
           int(bool(disks.get('mnt_wt_img')))))
    summary = report.get('topology_summary') or {}
    lines.append('  topology saved: %s' % (summary.get('saved') or 'unrecorded'))
    lines.append('  topology current: %s' % (summary.get('current') or 'unchecked'))
    for check in report.get('checks') or []:
        if check.get('match') is True:
            verdict = 'OK'
        elif check.get('match') is False:
            verdict = 'MISMATCH'
        else:
            verdict = 'SAVED'
        lines.append(
            '  %s %s saved=%s current=%s'
            % (verdict, check['name'], check.get('saved'), check.get('current')))
    for warning in report.get('warnings') or []:
        lines.append('  warning %s' % warning)
    if report.get('mismatches'):
        lines.append('  mismatches:')
        for item in report['mismatches']:
            lines.append('    - %s' % item)
    for hint in report.get('hints') or []:
        lines.append('  hint: %s' % hint)
    lines.append('  compatible: %s' % ('true' if report.get('compatible') else 'false'))
    return '\n'.join(lines) + '\n'


def save(sock, client=None, qemu=None, topology=None):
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
        mark_saved(directory, qemu=qemu, topology=topology)


def _cli(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',
                        choices=['prepare', 'validate', 'save', 'inspect'])
    parser.add_argument('path', type=Path)
    parser.add_argument('--root', type=Path)
    parser.add_argument('--vuc', type=Path)
    parser.add_argument('--qemu', type=Path)
    parser.add_argument('--gal2d', choices=('0', '1'))
    parser.add_argument('--audio-live', choices=('0', '1'))
    parser.add_argument('--audio-device')
    parser.add_argument('--nav-map', dest='nav_map_flag', choices=('0', '1'))
    parser.add_argument('--usb-mp3', dest='usb_mp3_flag', choices=('0', '1'))
    parser.add_argument('--radio-mock', choices=('0', '1'))
    parser.add_argument('--connectivity-mocks', dest='connectivity_mocks',
                        choices=('0', '1'))
    parser.add_argument('--gal-layer-alpha', dest='gal_layer_alpha',
                        choices=('0', '1'))
    parser.add_argument('--mem')
    parser.add_argument('--smp')
    parser.add_argument('--json', action='store_true',
                        help='inspect: emit the compatibility report as JSON')
    parser.add_argument('--validate', action='store_true',
                        help='inspect: also run the full fail-closed validate')
    args = parser.parse_args(argv)
    topology = {
        'gal2d': args.gal2d,
        'audio_live': args.audio_live,
        'audio_device': args.audio_device,
        'nav_map': args.nav_map_flag,
        'usb_mp3': args.usb_mp3_flag,
        'radio_mock': args.radio_mock,
        'connectivity_mocks': args.connectivity_mocks,
        'gal_layer_alpha': args.gal_layer_alpha,
        'mem': args.mem,
        'smp': args.smp,
    }
    if not any(value is not None for value in topology.values()):
        topology = None
    try:
        if args.action == 'prepare':
            if not args.root:
                parser.error('prepare requires --root')
            prepare(args.path, args.root, args.vuc, qemu=args.qemu,
                    topology=topology)
        elif args.action == 'validate':
            validate(args.path, args.vuc, qemu=args.qemu, topology=topology)
        elif args.action == 'inspect':
            report = inspect(args.path, qemu=args.qemu, topology=topology)
            if args.json:
                print(json.dumps(report, indent=2, sort_keys=True))
            else:
                sys.stdout.write(format_inspect_report(report))
            if args.validate:
                validate(args.path, args.vuc, qemu=args.qemu,
                         topology=topology)
            return 0 if report.get('compatible') else 2
        else:
            save(args.path, qemu=args.qemu, topology=topology)
    except SnapshotError as error:
        print('native_snapshot: %s' % error, file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(_cli())
