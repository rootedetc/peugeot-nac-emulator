# SPDX-License-Identifier: GPL-3.0-or-later
# Derived from DrumSlayers' android-auto/bench.py, GPL-3.0-or-later.
"""Android Auto bench configuration helpers; no system paths are modified implicitly."""
from pathlib import Path

_PATCHES = (
    (b'<create>NmeCreateDeviceVIV</create>', b'<create>NmeCreateDeviceNullVideo</create>'),
    (b'<create>NmeCreateCodecVPU</create>', b'<create>NmeCreateCodecNvdecSW</create>'),
    (b'<create_dll>NmeVideoVPU</create_dll>', b'<create_dll>NmeVideoSW</create_dll>'),
)


def patch_cinemo_xml(xml: bytes) -> bytes:
    """Return a patched runtime copy, rejecting input missing any expected element."""
    missing = [old for old, _ in _PATCHES if old not in xml]
    if missing:
        raise ValueError(f'missing expected Cinemo elements: {missing!r}')
    for old, new in _PATCHES:
        xml = xml.replace(old, new)
    return xml


def create_dummy_usb_hub(directory: str | Path) -> Path:
    """Create the reference usb1 sysfs fixture beneath an existing directory."""
    hub = Path(directory) / 'usb1'
    hub.mkdir()
    device = bytes([18, 1, 0, 2, 9, 0, 0, 64, 0x6b, 0x1d, 2, 0, 0, 3, 3, 2, 1, 1])
    config = bytes([9, 2, 25, 0, 1, 1, 0, 0xe0, 0, 9, 4, 0, 0, 1, 9, 0, 0, 0, 7, 5, 0x81, 3, 4, 0, 12])
    (hub / 'descriptors').write_bytes(device + config)
    for name, value in (('busnum', 1), ('devnum', 1), ('bConfigurationValue', 1), ('speed', 480)):
        (hub / name).write_text(f'{value}\n', encoding='ascii')
    return hub


def focus_reply(kind: str, value: int, device: str) -> tuple[str, str, tuple[str, int, int]]:
    """Return D-Bus method, signature and arguments for a focus request."""
    if kind not in ('Video', 'Navigation', 'Audio'):
        raise ValueError(f'unknown focus kind: {kind}')
    mapped = 3 if kind != 'Video' and value == 4 else value
    return f'set{kind}Focus', 'sii', (device, mapped, 1)
