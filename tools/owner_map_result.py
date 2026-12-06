"""Fail-closed parsing for the owner-map staging command's console result."""
import re


def owner_map_result(console: str) -> tuple[bool, bool]:
    """Return (complete, ready); echoed shell source is not a result."""
    completed = re.search(r"(?m)^SIX_OWNER_MAP_RC=(-?\d+)\s*$", console)
    if not completed:
        return False, False
    ready = bool(re.search(
        r"NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256=[0-9a-f]{64}",
        console,
    ))
    refused = "NAC_OWNER_MAP_REFUSED reason=" in console
    return True, completed.group(1) == "0" and ready and not refused
