#!/usr/bin/env python3
"""Per-slot stream ports for concurrent QEMU lanes (owner directive 2026-11-29).

Three QEMUs may run at once. Each lane owns a 100-port window so that HMI,
app and tile streams never collide:

    slot 1: 5555 hmi, 5556 media, 5557 nav, 5558 settings, 5559 phone,
            5560 apps, 5561 drive, 5562 climate
    slot 2: 5655 ... 5662   (same order, +100)
    slot 3: 5755 ... 5762   (same order, +200)

The guest already shifts itself from `NAC_RT_HMI_PORT` / `NAC_RT_APP_PORT_BASE`
(`emulator-rt/guest/rt-start.sh:540-541`), but two things were still hardcoded
to slot 1 and would collide in a slot-2/3 run:

* `tools/six_tile_witness.py` always passed `--ports 5555-5561`,
* `emulator-rt/guest/nac-tile-apps.sh` always dialled 5556..5561.

This module is the single source of truth for both, and is pure Python so the
mapping can be unit-tested without a guest. Slot 0 / unset means "legacy
single-slot lane" and keeps the historic ports byte-for-byte.

Usage inside a lane::

    from qemu_slots import slot_ports, ports_range, stream_names
    ports = slot_ports()          # [5555, 5556, ...] for the current slot
    ports_range()                 # '5555-5561' or '5655-5661'
    stream_names()                # '5555=hmi,5556=media,...'
"""
from __future__ import annotations

import os

BASE_HMI = 5555
SHIFT = 100
MAX_SLOT = 3
# Order is the historic allocation and must not change: the tile launcher,
# the router and the viewer all agree on it.
STREAMS = ('hmi', 'media', 'nav', 'settings', 'phone', 'apps', 'drive', 'climate')
# What each lane actually binds. `six_tile_witness.py` keeps 5555-5561 (HMI +
# the six tile apps); climate's 5562 is only used when it is launched.
LANE_STREAMS = STREAMS[:7]


def slot_from_env(env=None):
    """Read NAC_QEMU_SLOT: 1..3 -> itself, anything else -> 0 (legacy)."""
    source = dict(os.environ if env is None else env)
    # Strict on purpose: the gate writes a bare digit. Anything padded or
    # otherwise odd is treated as "no slot" and stays on the legacy ports.
    raw = source.get('NAC_QEMU_SLOT')
    raw = raw if isinstance(raw, str) else ''
    if not (raw.isascii() and raw.isdigit()):
        return 0
    slot = int(raw)
    return slot if 1 <= slot <= MAX_SLOT else 0


def offset(slot):
    return SHIFT * (max(slot, 1) - 1) if slot else 0


def port_for(stream, slot=0):
    """Port for one stream name in the given slot (0 = legacy slot 1)."""
    if stream not in STREAMS:
        raise ValueError(f'unknown stream {stream!r}')
    return BASE_HMI + STREAMS.index(stream) + offset(slot)


def slot_ports(slot=0, streams=LANE_STREAMS):
    return [port_for(name, slot) for name in streams]


def ports_range(slot=0, streams=LANE_STREAMS):
    """`--ports` value: `5555-5561` (legacy) or `5655-5661` (slot 2)."""
    ports = slot_ports(slot, streams)
    if len(ports) == 1:
        return str(ports[0])
    return f'{ports[0]}-{ports[-1]}'


def stream_names(slot=0, streams=LANE_STREAMS):
    """`--stream-names` value mapping each port to its stream."""
    return ','.join(f'{port_for(name, slot)}={name}' for name in streams)


def env_for_slot(slot):
    """Env additions a lane must export before its guest starts."""
    if not slot:
        return {}
    hmi = port_for('hmi', slot)
    return {'NAC_RT_HMI_PORT': str(hmi), 'NAC_RT_APP_PORT_BASE': str(hmi + 1),
            # The tile launcher defaults to slot-1 ports; shift it explicitly.
            'NAC_TILE_PORT_BASE': str(hmi + 1),
            'NAC_TILE_CLIMATE_PORT': str(port_for('climate', slot)),
            'NAC_RT_STREAM': f'10.0.2.2:{hmi}'}
