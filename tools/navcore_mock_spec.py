"""Contract table for the org.genivi.navigationcore.* data-only mock.

Single source of truth shared by the guest provider
(emulator-rt/guest-src/nac_navcore_mock.c), the runtime hook
(emulator-rt/guest/services.d/41-navcore-mock.sh) and the unit test
(tests/test_navcore_mock_spec.py).

Everything here is derived from the shipped rootfs and pinned by SHA-256 in
PINNED_ARTIFACTS.  The mock supplies data/services only; it never draws.

Run directly for a human-readable dump:

    python3 tools/navcore_mock_spec.py
"""
from __future__ import annotations

import hashlib
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "tools"))
import firmware_assets  # noqa: E402

# The firmware tree is gitignored; resolve it through NAC_ASSETS first (see
# tools/firmware_assets.py) so the pins verify in secondary worktrees too.
ROOTFS = str(firmware_assets.require(
    "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
))

PINNED_ARTIFACTS = {
    # GenKit owns all of these names on the car (genkit.service).
    "usr/bin/GenKit":
        "3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790",
    # Adaptor side that references MapMatchedPosition as a plain string.
    "usr/lib/ovip/AppFwk/Domains/libNavigationCorePlugin.so.1.0.0":
        "6aa96c72b59298a043937c92ed1a105124c93e3467386d5189a6fc3600d9036d",
}

# (bus name == interface name, object path, members the mock implements)
# Members are the GENIVI Navigation API v3 subset needed for a live session;
# anything else is answered with an empty reply and logged
# (NAC_NAVCORE_CALL) because the shipped binaries are stripped.
INTERFACES = [
    ("org.genivi.navigationcore.Session",
     "/org/genivi/navigationcore/Session",
     [("createSession", "", "u"),
      ("destroySession", "u", "")]),
    ("org.genivi.navigationcore.MapMatchedPosition",
     "/org/genivi/navigationcore/MapMatchedPosition",
     [("getPosition", "u", "iuddddd"),
      ("getMapMatchedPosition", "u", "iuddddd")]),
    ("org.genivi.navigationcore.Guidance",
     "/org/genivi/navigationcore/Guidance", []),
    ("org.genivi.navigationcore.Configuration",
     "/org/genivi/navigationcore/Configuration", []),
    ("org.genivi.navigationcore.Routing",
     "/org/genivi/navigationcore/Routing", []),
    ("org.genivi.navigationcore.LocationInput",
     "/org/genivi/navigationcore/LocationInput", []),
]

# Map-update service (notes/re/nav-mapstatus-crash-2026-12-12.md): owned by
# the same guest provider so NAC_RT_NAVCORE_MOCK=1 also makes the shipped QtSF
# client's IMapUpdateMapUpdate interface load instead of staying null (the
# null is what detonates at CMapUpdateController::requestMapVisibilityStatus
# +0xc8).  RequestMapVisibilityStatus replies with a single bool fed to
# CMapUpdateController::sltMapVisibilityStatus(bool); its value is the
# map-visibility fixture, overridable with NAC_MAPUPDATE_VISIBLE (default 1).
# The sibling members below are answered empty and logged (NAC_MAPUPDATE_CALL)
# so the table can be extended from what NavigationApp actually sends.
MAPUPDATE = {
    "name": "com.tomtom.mapupdate.MapUpdate",
    "path": "/com/tomtom/mapupdate",
    "qsf_interface": "com.genivi.afw.MapUpdate.MapUpdate",
    "members": [
        ("RequestMapVisibilityStatus", "", "b"),
        ("RequestUpdatesList", "", ""),
        ("GetAvailableUpdates", "", ""),
        ("RequestRegionSelectionStatus", "", ""),
        ("RequestRegionSelectionDetails", "", ""),
        ("Install", "", ""),
    ],
    "visibility_env": "NAC_MAPUPDATE_VISIBLE",
    "markers": ("NAC_MAPUPDATE_NAME_OWNED", "NAC_MAPUPDATE_MOCK_READY",
                "NAC_MAPUPDATE_CALL", "NAC_MAPUPDATE_VISIBILITY"),
}

# Errors the shipped client/service pair defines (strings in GenKit).
ERRORS = [
    "org.genivi.navigationcore.Session.Error.NoMoreSessionHandles",
    "org.genivi.navigationcore.Session.Error.SessionNotAvailable",
    "org.genivi.navigationcore.LocationInput.Error.LocationInputNotAvailable",
    "org.genivi.navigationcore.LocationInput.Error.NoMoreLocationInputHandles",
]

SOURCE = os.path.join(REPO, "emulator-rt", "guest-src", "nac_navcore_mock.c")
HOOK = os.path.join(REPO, "emulator-rt", "guest", "services.d",
                    "41-navcore-mock.sh")

# Symbols that would mean the provider is drawing pixels (G8).
FORBIDDEN_SOURCE_TOKENS = ("rgb", "pixel", "eglSwapBuffers", "QImage",
                           "draw_line", "fill_rect")


def path_for(name: str) -> str:
    """QSF convention: '/' + interface name with '.' -> '/'."""
    return "/" + name.replace(".", "/")


def source_text() -> str:
    with open(SOURCE, "r", encoding="utf-8") as fh:
        return fh.read()


def source_code() -> str:
    """Source with C comments removed, so prose about not drawing cannot trip
    the data-only token check."""
    text = source_text()
    out = []
    i = 0
    n = len(text)
    while i < n:
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = n if end < 0 else end + 2
        elif text.startswith("//", i):
            end = text.find("\n", i + 2)
            i = n if end < 0 else end
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_source() -> list[str]:
    """Structural contract check. Returns a list of problems (empty = pass)."""
    problems: list[str] = []
    text = source_text()
    code = source_code()
    for name, path, members in INTERFACES:
        if name not in text:
            problems.append(f"missing bus name literal: {name}")
        if path not in text:
            problems.append(f"missing object path literal: {path}")
        for member, _sig_in, _sig_out in members:
            if member not in text:
                problems.append(f"missing member literal: {name}.{member}")
    if MAPUPDATE["name"] not in text:
        problems.append("missing map-update bus name literal")
    if MAPUPDATE["path"] not in text:
        problems.append("missing map-update object path literal")
    if MAPUPDATE["qsf_interface"] not in text:
        problems.append("missing map-update QtSF interface literal")
    for member, _sig_in, _sig_out in MAPUPDATE["members"]:
        if member not in text:
            problems.append(f"missing map-update member literal: {member}")
    for token in FORBIDDEN_SOURCE_TOKENS:
        if token in code:
            problems.append(f"drawing token in data-only provider: {token}")
    if "NAC_NAVCORE_MOCK" not in text:
        problems.append("provider is not gated on NAC_NAVCORE_MOCK")
    return problems


def check_hook() -> list[str]:
    problems: list[str] = []
    with open(HOOK, "r", encoding="utf-8") as fh:
        text = fh.read()
    if "NAC_RT_NAVCORE_MOCK" not in text:
        problems.append("hook is not gated on NAC_RT_NAVCORE_MOCK")
    if "libNacNavcoreMock.so" not in text:
        problems.append("hook does not reference libNacNavcoreMock.so")
    return problems


def check_artifacts() -> list[str]:
    problems: list[str] = []
    for rel, want in PINNED_ARTIFACTS.items():
        path = os.path.join(ROOTFS, rel)
        if not os.path.exists(path):
            problems.append(f"artifact missing (cannot verify pin): {rel}")
            continue
        got = sha256(path)
        if got != want:
            problems.append(f"sha256 mismatch {rel}: {got} != {want}")
    return problems


def main() -> int:
    print("org.genivi.navigationcore.* mock contract")
    for name, path, members in INTERFACES:
        print(f"  {name}\n    path {path}")
        for member, sig_in, sig_out in members:
            print(f"    {member}({sig_in}) -> ({sig_out})")
    print("  map-update service (same provider, NAC_NAVCORE_MOCK=1):")
    print(f"    {MAPUPDATE['name']}\n    path {MAPUPDATE['path']}"
          f"\n    qsf interface {MAPUPDATE['qsf_interface']}")
    for member, sig_in, sig_out in MAPUPDATE["members"]:
        print(f"    {member}({sig_in}) -> ({sig_out})")
    print("  errors:")
    for err in ERRORS:
        print(f"    {err}")
    problems = check_source() + check_hook() + check_artifacts()
    for problem in problems:
        print("PROBLEM:", problem)
    print("PASS" if not problems else "FAIL")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
