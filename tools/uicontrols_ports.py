#!/usr/bin/env python3
"""Per-slot port discipline for the multi-slot QEMU gate (owner directive).

The fleet may run up to three QEMUs at once. `tools/qemu_gate.sh` exports
`NAC_QEMU_SLOT=1..3`; every 55xx port a lane sets must then move by
`100 * (slot - 1)` (slot 1 keeps 5555/5560, slot 2 uses 5655/5660, slot 3
uses 5755/5760), and a multi-slot window runs `NAC_RT_SMP=1` so three TCG
guests do not starve the host.

Two port families exist in this lane and they are shifted together:

  * the viewer's stream listeners (`--ports 5555-5561`,
    `NAC_RT_HMI_PORT`/`NAC_RT_APP_PORT_BASE` for the combined lane);
  * the shipped app streams inside the guest: `nac-tile-apps.sh` hardcodes
    `PORTS="media 5556 … drive 5561"` and connects each app to that port.

`nac-tile-apps.sh` now reads `NAC_TILE_PORT_BASE` (default 5555) and adds it
to those offsets, so a lane only has to pass the shifted base through the
guest env (`rt-start.sh` launches all its apps with the same `env -i`
block, so it exports the variable for every tile launch).

Pure functions, no QEMU: covered by `tests/test_uicontrols_ports.py`.
"""
from __future__ import annotations

import os

BASE = 5555          # HMI stream in slot 1
STRIDE = 100         # per-slot shift (owner directive)
LAST_OFFSET = 6      # 5555..5561 = hmi + six tile streams
SLOTS = 3
TILE_PORTS = (("media", 5556), ("nav", 5557), ("settings", 5558),
              ("phone", 5559), ("apps", 5560), ("drive", 5561))
TILE_ENV = "NAC_TILE_PORT_BASE"
CLIMATE_OFFSET = 7   # climate stays outside the viewer listener range


def slot_from_env(env=None):
    """The slot the gate handed us (1 when unset or malformed)."""
    source = os.environ if env is None else env
    try:
        slot = int(str(source.get("NAC_QEMU_SLOT", "1")).strip())
    except (TypeError, ValueError):
        return 1
    return slot if 1 <= slot <= SLOTS else 1


def port_base(slot):
    """First stream port of a slot (5555, 5655, 5755)."""
    if not 1 <= int(slot) <= SLOTS:
        raise ValueError("slot must be 1..%d, got %r" % (SLOTS, slot))
    return BASE + STRIDE * (int(slot) - 1)


def port_range(slot):
    """`--ports` value: `5555-5561`, `5655-5661`, `5755-5761`."""
    start = port_base(slot)
    return "%d-%d" % (start, start + LAST_OFFSET)


def stream_ports(slot):
    """{name: port} for hmi + the six tile streams."""
    base = port_base(slot)
    ports = {"hmi": base}
    for name, offset in TILE_PORTS:
        ports[name] = base + offset - BASE
    return ports


def stream_names(slot):
    """The `--stream-names` value (port=name pairs, in slot order)."""
    return ",".join("%d=%s" % (port, name)
                    for name, port in stream_ports(slot).items())


def guest_stream(slot, stream="media"):
    """The guest-side `NAC_RT_STREAM=10.0.2.2:<port>` an app connects to."""
    return "10.0.2.2:%d" % stream_ports(slot)[stream]


def tile_base_env(slot):
    """`NAC_TILE_PORT_BASE` for `nac-tile-apps.sh` (its offsets are 1..6)."""
    return {"%s" % TILE_ENV: str(port_base(slot))}


def lane_env(slot, *, smp=None):
    """Guest env for a window where up to three QEMUs share the host.

    `NAC_RT_SMP` defaults to 1 in a multi-slot window (owner directive); slot 1
    on its own may keep the lane default by passing `smp` explicitly.
    """
    env = {"NAC_RT_PORT": str(port_base(slot)),
           "NAC_RT_HMI_PORT": str(port_base(slot)),
           "NAC_RT_APP_PORT_BASE": str(port_base(slot) + 1)}
    env.update(tile_base_env(slot))
    if smp is not None:
        env["NAC_RT_SMP"] = str(smp)
    return env


def export_lines(env, limit=900):
    """`export K=V …` lines for the guest diag preamble (short lines)."""
    lines, current = [], "export"
    for key, value in env.items():
        item = " %s=%s" % (key, value)
        if len(current) + len(item) + 1 > limit and current != "export":
            lines.append(current)
            current = "export"
        current += item
    if current != "export":
        lines.append(current)
    return lines
