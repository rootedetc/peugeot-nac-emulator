#!/usr/bin/env python3
"""Per-slot stream ports for concurrent QEMU lanes (owner directive 2026-11-29).

Up to ten QEMUs may run at once (owner host class, 2026-12-06). Each lane
owns a 100-port window so that HMI, app and tile streams never collide:

    slot 1: 5555 hmi, 5556 media, 5557 nav, 5558 settings, 5559 phone,
            5560 apps, 5561 drive, 5562 climate
    slot 2: 5655 ... 5662   (same order, +100)
    ...
    slot 9: 6355 ... 6362   (same order, +800)
    slot 10: 6455 ... 6462  (same order, +900)

The owner Mac host class (2026-12-06) grants ten slots; the old three-slot
limit was the 4 GiB cloud sandbox. Each slot keeps its own 100-port window.

This module defines the slot map, and is pure Python so the
mapping can be unit-tested without a guest. Slot 0 / unset means "legacy
single-slot lane" and keeps the historic ports byte-for-byte.

Usage inside a lane::

    from qemu_slots import slot_ports, ports_range, stream_names
    ports = slot_ports()          # [5555, 5556, ...] for the current slot
    ports_range()                 # '5555-5561' or '5655-5661'
    stream_names()                # '5555=hmi,5556=media,...'
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

BASE_HMI = 5555
SHIFT = 100
MAX_SLOT = 10
PARK_PROBE_OFFSET = 50
# Order is the historic allocation and must not change: the tile launcher,
# the router and the viewer all agree on it.
STREAMS = ('hmi', 'media', 'nav', 'settings', 'phone', 'apps', 'drive', 'climate')
# What each lane actually binds. `six_tile_witness.py` keeps 5555-5561 (HMI +
# the six tile apps); climate's 5562 is only used when it is launched.
LANE_STREAMS = STREAMS[:7]


def _parse_slot(value):
    """1..10 -> itself, anything else -> 0 (legacy).

    Strict on purpose: the gate writes a bare digit. Anything padded or
    otherwise odd is treated as "no slot" and stays on the legacy ports, so a
    typo can never silently move a lane onto another lane's window.
    """
    if not isinstance(value, str) or not (value.isascii() and value.isdigit()):
        return 0
    slot = int(value)
    return slot if 1 <= slot <= MAX_SLOT else 0


def slot_from_env(env=None):
    """Read NAC_QEMU_SLOT (the slot the gate actually assigned)."""
    source = dict(os.environ if env is None else env)
    return _parse_slot(source.get('NAC_QEMU_SLOT'))


def pref_from_env(env=None):
    """Read NAC_QEMU_SLOT_PREF (the slot a lane asks the gate to pin)."""
    source = dict(os.environ if env is None else env)
    return _parse_slot(source.get('NAC_QEMU_SLOT_PREF'))


def resolve_slot(env=None, explicit=None):
    """The slot a lane must use, in the fleet-wide precedence order.

    1. an explicit value (a real CLI argument or a lane's own knob),
    2. ``NAC_QEMU_SLOT`` -- what the gate assigned to this command,
    3. ``NAC_QEMU_SLOT_PREF`` -- the window a lane pinned,
    4. ``0`` -- legacy single-lane ports (historic 5555 base).

    Every tool that binds or dials a 55xx port goes through this, so there is
    exactly one definition of "which window am I in".
    """
    if explicit is not None:
        slot = _parse_slot(str(explicit))
        if slot:
            return slot
    slot = slot_from_env(env)
    if slot:
        return slot
    return pref_from_env(env)


def explicit_port(value):
    """Parse an explicit port/`--ports` argument, or None when it is not one.

    Explicit arguments win over the slot: a caller that passes a concrete port
    has already taken responsibility for collisions.
    """
    if value is None:
        return None
    text = str(value).strip()
    if not text.isascii() or not text.isdigit():
        return None
    port = int(text)
    return port if 1 <= port <= 65535 else None


def offset(slot):
    return SHIFT * (max(slot, 1) - 1) if slot else 0


def _slot_or_env(slot):
    """None means "the slot I am running in": resolve from the environment.

    Without this, the documented usage ``slot_ports()`` silently returned the
    legacy slot-1 window inside a slot-2/3 run, which is exactly the collision
    this module exists to prevent. An explicit 0 still means legacy.
    """
    return resolve_slot() if slot is None else slot


def port_for(stream, slot=None):
    """Port for one stream name in the given slot (0 = legacy slot 1)."""
    if stream not in STREAMS:
        raise ValueError(f'unknown stream {stream!r}')
    return BASE_HMI + STREAMS.index(stream) + offset(_slot_or_env(slot))


def slot_ports(slot=None, streams=LANE_STREAMS):
    return [port_for(name, slot) for name in streams]


def ports_range(slot=None, streams=LANE_STREAMS):
    """`--ports` value: `5555-5561` (legacy) or `5655-5661` (slot 2)."""
    ports = slot_ports(slot, streams)
    if len(ports) == 1:
        return str(ports[0])
    return f'{ports[0]}-{ports[-1]}'


def stream_names(slot=None, streams=LANE_STREAMS):
    """`--stream-names` value mapping each port to its stream."""
    resolved = _slot_or_env(slot)
    return ','.join(f'{port_for(name, resolved)}={name}' for name in streams)


def env_for_slot(slot):
    """Env additions a lane must export before its guest starts."""
    if not slot:
        return {}
    hmi = port_for('hmi', slot)
    return {'NAC_RT_HMI_PORT': str(hmi), 'NAC_RT_APP_PORT_BASE': str(hmi + 1),
            'NAC_TILE_PORT_BASE': str(hmi),
            'NAC_TILE_CLIMATE_PORT': str(port_for('climate', slot)),
            'NAC_RT_STREAM': f'10.0.2.2:{hmi}'}


def probe_port(slot=0):
    """The instant-boot park/release probe port for a slot.

    Inside the slot block (``hmi + 50``): slot 1 -> 5605, slot 2 -> 5705,
    """
    return port_for('hmi', slot) + PARK_PROBE_OFFSET


def lane_args(slot=0, streams=LANE_STREAMS, explicit_ports=None,
              explicit_names=None):
    """``--ports`` / ``--stream-names`` for a lane, with explicit overrides.

    An explicit value (a real CLI argument or the lane's own env knob) wins
    verbatim; otherwise the slot window decides. Returned as the two argv
    fragments every lane builds, so no tool needs its own copy of the mapping.
    """
    if explicit_ports not in (None, ''):
        args = ['--ports', str(explicit_ports)]
        if explicit_names not in (None, ''):
            args += ['--stream-names', str(explicit_names)]
        return args
    return ['--ports', ports_range(slot, streams),
            '--stream-names', explicit_names or stream_names(slot, streams)]


DEFAULT_GATE_LOCK = '/tmp/nac-qemu-gate.lock'
DEFAULT_SLOT_COUNT = 10


def gate_lock_path(env=None):
    source = dict(os.environ if env is None else env)
    return Path(source.get('NAC_QEMU_GATE') or DEFAULT_GATE_LOCK)


def _positive_int(raw, default):
    if not isinstance(raw, str) or not (raw.isascii() and raw.isdigit()):
        return default
    count = int(raw)
    return count if count >= 1 else default


def slot_count(env=None):
    """How many numbered slots --status reports. Matches qemu_gate.sh."""
    source = dict(os.environ if env is None else env)
    if 'NAC_QEMU_SLOTS' in source:
        count = _positive_int(source.get('NAC_QEMU_SLOTS'), 1)
    else:
        count = DEFAULT_SLOT_COUNT
    ceiling_raw = source.get('NAC_QEMU_MAX_HOST_SLOTS')
    if ceiling_raw:
        ceiling = _positive_int(ceiling_raw, count)
        if ceiling < count:
            count = ceiling
    return count


def pid_alive(pid):
    """True when kill(pid, 0) succeeds. Never signals the process."""
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return False
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def read_lock_pid(lock_dir):
    path = Path(lock_dir) / 'pid'
    try:
        text = path.read_text().strip()
    except OSError:
        return None
    if not text or not text.isdigit():
        return None
    return int(text)


def lock_state(lock_dir):
    """Read-only lock snapshot. Never creates, repairs, or deletes a lock."""
    path = Path(lock_dir)
    if not path.is_dir():
        return {'held': False, 'state': 'free', 'pid': None, 'alive': False,
                'path': str(path)}
    pid = read_lock_pid(path)
    if pid is None:
        return {'held': True, 'state': 'incomplete', 'pid': None, 'alive': False,
                'path': str(path)}
    alive = pid_alive(pid)
    return {
        'held': True,
        'state': 'held' if alive else 'stale',
        'pid': pid,
        'alive': alive,
        'path': str(path),
    }


def slot_status_report(env=None):
    """Live slot locks and port ranges. Read-only: never deletes locks."""
    source = dict(os.environ if env is None else env)
    lock = gate_lock_path(source)
    count = slot_count(source)
    slots = []
    live = 0
    stale = 0
    for slot in range(1, count + 1):
        info = lock_state('%s.slot%d' % (lock, slot))
        ports = ports_range(slot) if slot <= MAX_SLOT else None
        probe = probe_port(slot) if slot <= MAX_SLOT else None
        row = {
            'slot': slot,
            'lock': info,
            'ports': ports,
            'probe_port': probe,
            'hmi_port': port_for('hmi', slot) if slot <= MAX_SLOT else None,
        }
        slots.append(row)
        if info['state'] == 'held':
            live += 1
        elif info['state'] in ('stale', 'incomplete'):
            stale += 1
    legacy = lock_state(lock)
    return {
        'lock_prefix': str(lock),
        'slot_count': count,
        'legacy': legacy,
        'slots': slots,
        'live_slots': live,
        'stale_locks': stale + (1 if legacy['state'] in ('stale', 'incomplete') else 0),
        'read_only': True,
        'vehicle_tested': False,
        'installable': False,
        'installability_verified': False,
    }


def format_slot_status(report):
    lines = [
        'qemu slots status (read-only)',
        '  lock_prefix: %s' % report['lock_prefix'],
        '  slot_count: %s' % report['slot_count'],
        '  live_slots: %s' % report['live_slots'],
        '  stale_locks: %s' % report['stale_locks'],
    ]
    legacy = report['legacy']
    lines.append(
        '  legacy: state=%s pid=%s path=%s ports=%s'
        % (legacy['state'], legacy.get('pid'), legacy['path'], ports_range(0)))
    for row in report['slots']:
        lock = row['lock']
        extra = ''
        if lock['state'] == 'held':
            extra = ' quick-buttons=--slot %d' % row['slot']
        elif lock['state'] == 'free':
            extra = ' launch=NAC_QEMU_SLOT_PREF=%d' % row['slot']
        lines.append(
            '  slot %d: state=%s pid=%s ports=%s probe=%s path=%s%s'
            % (row['slot'], lock['state'], lock.get('pid'),
               row.get('ports'), row.get('probe_port'), lock['path'], extra))
    lines.append('  never deletes locks')
    lines.append('  live quick buttons: python3 tools/nac_quick_buttons.py --slot N')
    lines.append('  vehicle_tested=false installable=false installability_verified=false')
    return '\n'.join(lines) + '\n'


def _cli(argv=None):
    parser = argparse.ArgumentParser(
        description='Per-slot stream ports and a read-only gate lock summary.')
    parser.add_argument('--status', action='store_true',
                        help='print live slot locks and port ranges; never deletes locks')
    parser.add_argument('--json', action='store_true',
                        help='with --status, emit JSON')
    args = parser.parse_args(argv)
    if not args.status:
        parser.print_help()
        return 2
    report = slot_status_report()
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        sys.stdout.write(format_slot_status(report))
    return 0


if __name__ == '__main__':
    sys.exit(_cli())
