#!/usr/bin/env python3
"""Canonical CarPlay display-profile table + env resolver for the NAC Wave 4
1920x720 panel (T-CARPLAY-7).

This module is the host-side source of truth for the profiles. The guest
shim `emulator-rt/guest-src/nac_carplay_profile.c` embeds the same table and
the same resolution rules; `tests/test_carplay_profile.py` locks the two
together.

What a profile changes: the four numbers the shipped CarPlay AL declares to
the phone in `CCarPlayConfigurationManager::setClientProperties(w, h, physW,
physH)` -> `CE_CONF_DisplayProps` -> CEDC `/info` `displays[0]`
(`widthPixels`, `heightPixels`, `widthPhysical`, `heightPhysical`, mm).
Pixels are the canvas the phone encodes H.264 into; mm drive the UI
density/scale (see notes/carplay-toyota-fullscreen-2026-11-28.md §5).

Env contract (read by the guest shim inside CarPlayApplication):
  NAC_CARPLAY_PROFILE   full | compact | hd | dense | stock
  NAC_CARPLAY_W / NAC_CARPLAY_H              explicit pixel canvas (override)
  NAC_CARPLAY_PHYS_W / NAC_CARPLAY_PHYS_H    explicit physical mm (override)
A field that is not set by either the profile or an explicit var is passed
through unchanged (stock value). An invalid profile name or out-of-range
explicit value is logged and ignored (fail-safe to stock).

Honesty: vehicle_tested=false, installable=false. Nothing here edits shipped
firmware/QML/binary bytes; the shim is an opt-in LD_PRELOAD at runtime.
"""
from __future__ import annotations

import json
import os
import re
import sys

# The owner's NAC panel: 1920x720 px, 292x109 mm (12.3" class, BMW NBT Evo
# carplay.ini uses the same numbers).
PANEL = {"w": 1920, "h": 720, "phys_w": 292, "phys_h": 109}

# Stock declared values on a 1920-wide panel, INFERRED from static RE of
# libCarPlayAL.so.1.0.0: identifyDisplayType maps 1920 -> eEcranType 4 (or 5
# when the model string contains "DS"), and configureDipo then forces the
# pixel width to 0x4b0 = 1200 for types 4/5. Physical mm come from
# CCarPlayScreenType::setScreenType: type 4 -> 153x87 mm (0x99/0x57, also the
# configureDipo override), type 5 -> 183x109 mm (0xb7/0x6d).
STOCK_INFERRED = {"w": 1200, "h": 720, "phys_w": 153, "phys_h": 87,
                  "note": "eEcranType 4; type 5 (DS) would be 183x109 mm"}

# Selectable profiles. w/h = declared pixel canvas, phys_w/phys_h = declared
# physical size in mm.
PROFILES = {
    # True fullscreen: whole 1920x720 canvas at the panel's real 292x109 mm
    # (denser UI than today's window at the same physical size).
    "full":    {"w": 1920, "h": 720, "phys_w": 292, "phys_h": 109},
    # Today's small 1200x720 window, but declared at the panel's full 292x109
    # mm -> lower px/mm -> more rows / smaller UI, no canvas change.
    "compact": {"w": 1200, "h": 720, "phys_w": 292, "phys_h": 109},
    # Classic HD canvas, full physical width.
    "hd":      {"w": 1280, "h": 720, "phys_w": 292, "phys_h": 109},
    # Full canvas at a small physical size -> high px/mm -> forced dense
    # scale (same trick as the shipped 1200-px window on 153x87 mm).
    "dense":   {"w": 1920, "h": 720, "phys_w": 153, "phys_h": 87},
}

# "stock" is accepted as a profile name and means: pass everything through.
STOCK_PROFILE_NAME = "stock"

ENV_PROFILE = "NAC_CARPLAY_PROFILE"
ENV_FIELDS = {"w": "NAC_CARPLAY_W", "h": "NAC_CARPLAY_H",
              "phys_w": "NAC_CARPLAY_PHYS_W", "phys_h": "NAC_CARPLAY_PHYS_H"}
ENV_KEYS = (ENV_PROFILE,) + tuple(ENV_FIELDS.values())

# Validation limits (fail-safe: anything outside is ignored + logged).
LIMITS = {"w": (1, 8192), "h": (1, 8192), "phys_w": (1, 2000), "phys_h": (1, 2000)}

_NUM = re.compile(r"[0-9]{1,5}$")


def parse_u32(text: str, field: str):
    """Return (value, error). Mirrors the C shim's parse_u32 exactly."""
    lo, hi = LIMITS[field]
    if text is None or not _NUM.match(text):
        return None, f"{ENV_FIELDS.get(field, field)}: not a 1-5 digit number: {text!r}"
    value = int(text)
    if not lo <= value <= hi:
        return None, f"{ENV_FIELDS.get(field, field)}: {value} outside {lo}..{hi}"
    return value, None


def resolve_profile(env) -> dict:
    """Resolve the effective profile from an env mapping.

    Returns a dict:
      name      profile name, "stock", or "" (no profile requested)
      active    True when at least one of the four values is rewritten
      w/h/phys_w/phys_h   effective value per field, or None = passthrough
      errors    list of fail-safe warnings (invalid input ignored)
      env       the NAC_CARPLAY_* vars to export (only the set ones)
    """
    get = env.get if hasattr(env, "get") else lambda k, d=None: d
    errors: list[str] = []
    name = (get(ENV_PROFILE) or "")
    base = None
    if name:
        if name == STOCK_PROFILE_NAME:
            name = STOCK_PROFILE_NAME
        elif name in PROFILES:
            base = PROFILES[name]
        else:
            errors.append(f"{ENV_PROFILE}: unknown profile {name!r} "
                          f"(expected {'|'.join(PROFILES)}|{STOCK_PROFILE_NAME}); passthrough")
            name = ""
    values = {}
    for field, env_key in ENV_FIELDS.items():
        raw = get(env_key)
        if raw:
            value, err = parse_u32(raw, field)
            if err:
                errors.append(err)
            else:
                values[field] = value
    result = {"name": name, "errors": errors, "env": {}}
    for field in ENV_FIELDS:
        if field in values:
            result[field] = values[field]
        elif base is not None:
            result[field] = base[field]
        else:
            result[field] = None
    result["active"] = any(result[f] is not None for f in ENV_FIELDS)
    for key in ENV_KEYS:
        if get(key):
            result["env"][key] = get(key)
    return result


def shell_exports(resolved: dict) -> str:
    """The exact host env words that select this profile."""
    return " ".join(f"{k}={v}" for k, v in resolved["env"].items())


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    cmd = argv[0] if argv else "table"
    if cmd == "table":
        print(json.dumps({"panel": PANEL, "stock_inferred": STOCK_INFERRED,
                          "profiles": PROFILES}, indent=2))
        return 0
    if cmd == "resolve":
        resolved = resolve_profile(os.environ)
        print(json.dumps(resolved, indent=2))
        if resolved["errors"]:
            for err in resolved["errors"]:
                print(f"carplay_profiles: {err}", file=sys.stderr)
        return 0 if resolved["name"] or resolved["active"] else 1
    if cmd == "validate":
        # validate [profile] : exit 0 iff the profile (or current env) is valid
        env = dict(os.environ)
        if len(argv) > 1:
            env[ENV_PROFILE] = argv[1]
        resolved = resolve_profile(env)
        for err in resolved["errors"]:
            print(f"carplay_profiles: {err}", file=sys.stderr)
        if resolved["errors"]:
            return 2
        print(f"ok profile={resolved['name'] or '(explicit only)'} "
              f"w={resolved['w']} h={resolved['h']} "
              f"physW={resolved['phys_w']} physH={resolved['phys_h']} "
              f"active={resolved['active']}")
        return 0
    if cmd == "exports":
        # print shell-ready exports for the current env (used by carplay_profile.sh)
        resolved = resolve_profile(os.environ)
        print(shell_exports(resolved))
        return 0
    if cmd == "revert":
        # No profile argument: revert is always "back to shipped behaviour".
        print("# revert: kill the manual run, hand the display back to the shipped unit.")
        print("# Nothing on disk was changed (opt-in LD_PRELOAD only), so there is")
        print("# nothing else to undo.")
        print("pkill -f /usr/share/ovip/CarPlayApplication/CarPlayApplication; sleep 1")
        print("systemctl start ovip-sys-conn-carplayapplication.service")
        print("systemctl is-active ovip-sys-conn-carplayapplication.service")
        print("grep -c NAC_CARPLAY_PROFILE /tmp/carplay-profile.log || true   # 0 = stock")
        print("# profile=stock (no NAC_CARPLAY_* env, no LD_PRELOAD)")
        return 0
    if cmd in ("env", "guest-command", "real-unit-command", "validate-cmd"):
        # explicit request: carplay_profiles.py <cmd> <profile|stock> [W H PW PH]
        profile = argv[1] if len(argv) > 1 else ""
        if not profile:
            print(f"usage: {sys.argv[0]} {cmd} <full|compact|hd|dense|stock> [W H PHYS_W PHYS_H]",
                  file=sys.stderr)
            return 2
        env = {ENV_PROFILE: profile}
        fields = argv[2:6]
        for field, raw in zip(("w", "h", "phys_w", "phys_h"), fields):
            if raw:
                env[ENV_FIELDS[field]] = raw
        resolved = resolve_profile(env)
        for err in resolved["errors"]:
            print(f"carplay_profiles: {err}", file=sys.stderr)
        if resolved["errors"]:
            return 2
        env_words = " ".join(f"{k}={v}" for k, v in resolved["env"].items())
        tag = (f"profile={resolved['name'] or '(explicit-only)'} w={resolved['w']} "
               f"h={resolved['h']} physW={resolved['phys_w']} physH={resolved['phys_h']}")
        if cmd == "env":
            for k, v in resolved["env"].items():
                print(f"export {k}={v}")
            print(f"# {tag}")
            return 0
        if cmd == "validate-cmd":
            print(f"ok {tag}")
            return 0
        if cmd == "guest-command":
            print("# stock guest (diagnostic lane), same direct-run path as "
                  "emulator-rt/guest/stock-overlay/report.sh:")
            if resolved['active']:
                print(f"LD_PRELOAD=/tmp/nac/libNacCarPlayProfile.so {env_words} \\")
                print("DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \\")
                print("DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \\")
                print("QT_QPA_PLATFORM=offscreen HOME=/home/root XDG_RUNTIME_DIR=/tmp \\")
                print("  /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform offscreen \\")
                print("  2>&1 | tee /tmp/nac-carplay-profile.log")
                print("# then: grep NAC_CARPLAY_PROFILE_APPLIED /tmp/nac-carplay-profile.log")
            else:
                print("DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \\")
                print("DBUS_SESSION_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket \\")
                print("QT_QPA_PLATFORM=offscreen HOME=/home/root XDG_RUNTIME_DIR=/tmp \\")
                print("  /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform offscreen")
            print(f"# {tag}")
            return 0
        if cmd == "revert":
            # handled above (no profile argument)
            return 2
        # real-unit-command
        print("# real/bench unit (rooted; shim staged at /tmp/libNacCarPlayProfile.so).")
        print("# Try THIS first for fullscreen; vehicle_tested=false, installable=false.")
        print("systemctl stop ovip-sys-conn-carplayapplication.service")
        if resolved['active']:
            print(f"LD_PRELOAD=/tmp/libNacCarPlayProfile.so {env_words} \\")
            print("  /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland \\")
            print("  2>&1 | tee /tmp/carplay-profile.log &")
            print("# over ssh, wrap the launch in: setsid sh -c '...' </dev/null")
            print("# plug the phone, then: grep NAC_CARPLAY_PROFILE_APPLIED /tmp/carplay-profile.log")
        else:
            print("/usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland &")
        print("systemctl start ovip-sys-conn-carplayapplication.service   # stock again")
        print(f"# {tag}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
