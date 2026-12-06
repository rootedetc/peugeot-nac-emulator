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
# The instant-boot park/release probe sits INSIDE the slot block, never at
# +100: +100 would land exactly on the next slot's stream base (slot 1 probe
# 5655 == slot 2 hmi 5655). Same value as qemu_rt3.PARK_PROBE_OFFSET; a test
# keeps the two from drifting.
PARK_PROBE_OFFSET = 50
# Order is the historic allocation and must not change: the tile launcher,
# the router and the viewer all agree on it.
STREAMS = ('hmi', 'media', 'nav', 'settings', 'phone', 'apps', 'drive', 'climate')
# What each lane actually binds. `six_tile_witness.py` keeps 5555-5561 (HMI +
# the six tile apps); climate's 5562 is only used when it is launched.
LANE_STREAMS = STREAMS[:7]


def _parse_slot(value):
    """1..3 -> itself, anything else -> 0 (legacy).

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


# Reverse control channel (instant boot, 2026-12-06): a host listener the
# GUEST dials (10.0.2.2:<control_port>) while its capture is parked. Host ->
# guest delivery through the slirp hostfwd is not usable on this lane, but
# guest -> host (10.0.2.2) is how every frame stream already works. base+51
# stays inside the slot's own 100-port block (streams use +0..+7, the probe
# listener +50).
CONTROL_OFFSET = 51


def control_port(slot=None):
    return port_for('hmi', slot) + CONTROL_OFFSET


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
            # The tile launcher defaults to slot-1 ports; shift it explicitly.
            'NAC_TILE_PORT_BASE': str(hmi + 1),
            'NAC_TILE_CLIMATE_PORT': str(port_for('climate', slot)),
            'NAC_RT_STREAM': f'10.0.2.2:{hmi}'}


def probe_port(slot=0):
    """The instant-boot park/release probe port for a slot.

    Inside the slot block (``hmi + 50``): slot 1 -> 5605, slot 2 -> 5705,
    slot 3 -> 5805. The bridge's own unexported default is ``stream + 100``,
    which overlaps the next slot's HMI, so a multi-slot lane must export
    ``NAC_RT_STREAM_PARK_PORT`` to this value (run-real.sh and instant_boot do).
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
