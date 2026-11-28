#!/usr/bin/env python3
"""Resolve the emulator's vehicle profile (ICE vs EV) from environment knobs.

The owner's NAC is an ICE car ("Eevee" is not an EV).  The emulator must be
able to say so explicitly so that EV/BEV/PHEV/HEV-only service hooks and
providers are never started, while an unset profile keeps today's behaviour
exactly (``auto``: nothing new is claimed and every hook runs).

Knobs
-----
``NAC_RT_VEHICLE``   auto | ice | bev | phev | hev   (aliases below)
``NAC_RT_NO_EV``     1/0 shorthand for ``ice``

Outputs (exported by ``run-real.sh`` and forwarded by ``tools/qemu_rt3.py``)
----------------------------------------------------------------------------
``NAC_RT_VEHICLE_KIND``        resolved kind (auto/ice/bev/phev/hev)
``NAC_RT_EV_ENABLED``          1 unless the kind is ``ice``
``NAC_MOCK_VEHICLE_POWERTRAIN`` value copied to the mock vehicle helper
``NAC_RT_VEHICLE_SOURCE``      env | no_ev | default

Service hooks declare their scope in their first 50 lines with a comment:

    # NAC_RT_HOOK_VEHICLE=ev     (only for an EV/PHEV/HEV profile)
    # NAC_RT_HOOK_VEHICLE=ice    (only for an ICE profile)
    # NAC_RT_HOOK_VEHICLE=any    (default)

``ev_enabled=0`` skips ``ev`` hooks; ``ev_enabled=1`` skips ``ice`` hooks.
No shipped QML or binary is touched: the shipped screen selectors read the
telecoding/PCL and CEA data planes, which this lane never populates with EV
values.  This module only guarantees the emulator does not *inject* an EV
profile or start EV-only emulator hooks.
"""
from __future__ import annotations

import argparse
import json
import os
from dataclasses import dataclass
import shlex
import sys
from pathlib import Path

KINDS = ("auto", "ice", "bev", "phev", "hev")
EV_KINDS = frozenset(("bev", "phev", "hev"))
ALIASES = {
    "bev": "bev",
    "ev": "bev",
    "electric": "bev",
    "phev": "phev",
    "plugin-hybrid": "phev",
    "pluginhybrid": "phev",
    "hev": "hev",
    "hybrid": "hev",
    "mhev": "hev",
    "ice": "ice",
    "thermal": "ice",
    "diesel": "ice",
    "petrol": "ice",
    "gasoline": "ice",
    "auto": "auto",
    "": "auto",
}
TRUE_VALUES = frozenset(("1", "true", "yes", "on"))
FALSE_VALUES = frozenset(("0", "false", "no", "off"))
HOOK_SCOPES = ("any", "ice", "ev")


class VehicleProfileError(ValueError):
    """A knob value that would silently change the vehicle profile."""


def _parse_no_ev(value: str | None) -> bool | None:
    if value is None:
        return None
    text = str(value).strip().lower()
    if text in TRUE_VALUES:
        return True
    if text in FALSE_VALUES:
        return False
    raise VehicleProfileError(
        f"NAC_RT_NO_EV must be 0 or 1 (got {value!r})")


def _parse_kind(value: str | None) -> str:
    text = str(value).strip().lower() if value is not None else ""
    kind = ALIASES.get(text)
    if kind is None:
        raise VehicleProfileError(
            "NAC_RT_VEHICLE must be auto, ice, bev, phev or hev "
            f"(got {value!r})")
    return kind


@dataclass(frozen=True)
class VehicleProfile:
    kind: str
    ev_enabled: bool
    source: str

    @property
    def scope(self) -> str:
        return "ev" if self.ev_enabled else "ice"

    def env(self) -> dict[str, str]:
        return {
            "NAC_RT_VEHICLE_KIND": self.kind,
            "NAC_RT_EV_ENABLED": "1" if self.ev_enabled else "0",
            "NAC_MOCK_VEHICLE_POWERTRAIN": self.kind,
            "NAC_RT_VEHICLE_SOURCE": self.source,
        }

    def marker(self) -> str:
        ev = "1" if self.ev_enabled else "0"
        return (f"NAC_RT_VEHICLE_PROFILE kind={self.kind} "
                f"ev={ev} source={self.source}")

    def as_dict(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "ev_enabled": self.ev_enabled,
            "scope": self.scope,
            "source": self.source,
            "marker": self.marker(),
            "env": self.env(),
        }


def resolve(vehicle: str | None = None, no_ev: str | bool | None = None) -> VehicleProfile:
    """Resolve the profile. Raises VehicleProfileError on a contradictory knob."""
    kind = _parse_kind(vehicle)
    shorthand = no_ev if isinstance(no_ev, bool) else _parse_no_ev(no_ev)
    if kind == "auto" and shorthand:
        kind, source = "ice", "no_ev"
    elif kind == "auto":
        source = "default"
    elif shorthand and kind in EV_KINDS:
        raise VehicleProfileError(
            f"NAC_RT_NO_EV=1 contradicts NAC_RT_VEHICLE={vehicle!r}; "
            "refusing to guess whether the car is an EV")
    elif shorthand:
        source = "no_ev"
    else:
        source = "env"
    return VehicleProfile(kind=kind, ev_enabled=kind not in ("ice",),
                          source=source)


def profile_from_env(env=None) -> VehicleProfile:
    env = os.environ if env is None else env
    return resolve(env.get("NAC_RT_VEHICLE"), env.get("NAC_RT_NO_EV"))


def hook_scope(source: str) -> str:
    """Return the NAC_RT_HOOK_VEHICLE scope declared by a hook's first lines."""
    for line in source.splitlines()[:50]:
        marker = "NAC_RT_HOOK_VEHICLE="
        pos = line.find(marker)
        if pos < 0:
            continue
        value = line[pos + len(marker):].strip().split()[0].strip("\"'")
        value = value.lower()
        if value in HOOK_SCOPES:
            return value
    return "any"


def should_skip_hook(source: str, ev_enabled: bool) -> bool:
    scope = hook_scope(source)
    if scope == "ev":
        return not ev_enabled
    if scope == "ice":
        return ev_enabled
    return False


def hook_decision(path: str | Path, ev_enabled: bool) -> tuple[str, bool]:
    text = Path(path).read_text(errors="replace")
    return hook_scope(text), should_skip_hook(text, ev_enabled)


def _print_shell(profile: VehicleProfile) -> None:
    for key, value in profile.env().items():
        print(f"export {key}={shlex.quote(value)}")
    print(f"printf '%s\\n' {shlex.quote(profile.marker())} >&2")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--vehicle", default=os.environ.get("NAC_RT_VEHICLE"),
                    help="auto|ice|bev|phev|hev (default: $NAC_RT_VEHICLE)")
    ap.add_argument("--no-ev", default=os.environ.get("NAC_RT_NO_EV"),
                    help="1/0 shorthand for an ICE profile")
    ap.add_argument("--sh", action="store_true",
                    help="print sh-compatible exports for eval (run-real.sh)")
    ap.add_argument("--json", action="store_true", help="print the resolved profile as JSON")
    ap.add_argument("--marker", action="store_true", help="print only the guest marker line")
    ap.add_argument("--check-hook", metavar="PATH",
                    help="print 'scope=... skip=0|1' for a service hook file")
    ap.add_argument("--ev-enabled", choices=("0", "1"),
                    help="EV availability for --check-hook (default: resolved)")
    args = ap.parse_args(argv)
    try:
        profile = resolve(args.vehicle, args.no_ev)
    except VehicleProfileError as exc:
        print(f"vehicle_profile: {exc}", file=sys.stderr)
        return 2
    if args.check_hook:
        if args.ev_enabled is not None:
            enabled = args.ev_enabled == "1"
        else:
            enabled = profile.ev_enabled
        try:
            scope, skip = hook_decision(args.check_hook, enabled)
        except OSError as exc:
            print(f"vehicle_profile: {exc}", file=sys.stderr)
            return 2
        print(f"scope={scope} skip={1 if skip else 0}")
        return 0
    if args.json:
        print(json.dumps(profile.as_dict(), sort_keys=True))
        return 0
    if args.marker:
        print(profile.marker())
        return 0
    if args.sh:
        _print_shell(profile)
        return 0
    print(profile.marker())
    for key, value in profile.env().items():
        print(f"{key}={value}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
