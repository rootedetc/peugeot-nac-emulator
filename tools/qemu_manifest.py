"""Fingerprint the native build inputs without executing an unknown QEMU."""
import hashlib
from pathlib import Path
import re
import sys

STAMP = ".nac-patches-sha256"


def manifest(tools: Path, binary: Path | None = None) -> str:
    patches = sorted((tools / "patches").glob("*.patch"))
    script = (tools / "build_qemu_native.sh").read_text()
    applied = re.findall(r'"\$here/patches/([^"]+\.patch)"', script)
    if not patches or sorted(applied) != [p.name for p in patches]:
        raise ValueError("the bundled patches and native build list disagree")
    entries = [(p, p.name) for p in patches]
    if binary is not None:
        entries.append((binary, "qemu-system-arm"))
    return "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {name}\n"
                   for p, name in entries)


def warning(tools: Path, binary: Path) -> str:
    try:
        actual = binary.with_name(STAMP).read_text()
        if actual == manifest(tools, binary):
            return ""
        return "The installed executable or its NAC patches differ from this app."
    except (OSError, ValueError):
        return "The installed QEMU patch set could not be verified."


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    if len(sys.argv) == 1:
        print(hashlib.sha256(manifest(root).encode()).hexdigest())
    else:
        print(manifest(root, Path(sys.argv[1])), end="")
