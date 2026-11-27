#!/usr/bin/env python3 -I
"""Generate a QEMU device-model blob for the NAC usb-serial overflow lane.

Wraps the research repo's lab/gen_blob.py (moved 2026-11-28 to the private
nac-exploit-lab repo; located via NAC_LAB_DIR or the sibling checkout) and emits the gadgetfs-format blob file consumed by the QEMU device model
emulator-rt/qemu-usb-overflow/dev-nac-usb-overflow.c:

    [4-byte zero prefix][config descriptor][device descriptor]

Emulator presets pin the shipped-kernel call_usermodehelper address
(0x8003e7c0, verified in the car vmlinux of the same firmware build; see
notes/USB-OVERFLOW-EMU-RUNBOOK.md) — the vendored 'lab*' presets pin
addresses of the lab-instrumented kernel and must NOT be used here.

Offline tool only: it crafts descriptor bytes; nothing is run on a vehicle,
and QEMU runs stay snapshot=on.
"""
import argparse
import importlib.util
import os
import struct
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def find_gen_blob():
    """Locate the research repo's lab/gen_blob.py (moved out of this tree).

    Resolution order: $NAC_LAB_DIR, the sibling nac-exploit-lab checkout,
    then the historical in-tree path. Returns None when absent — callers
    fail with setup instructions instead of searching the tree.
    """
    rel = Path('repos') / 'psa-nac-usbserial-overflow' / 'lab' / 'gen_blob.py'
    bases = []
    env_dir = os.environ.get('NAC_LAB_DIR')
    if env_dir:
        bases.append(Path(env_dir))
    bases.append(REPO.parent / 'nac-exploit-lab')
    bases.append(REPO)
    for base in bases:
        p = base / rel
        if p.is_file():
            return p
    return None

HELPER_CAR = 0x8003e7c0

EMU_PRESETS = {
    # name: (n_eps, hijack_idx, helper_addr, cmd)
    'marker': (26, 25, HELPER_CAR,
               'echo NAC_USB_OVERFLOW_RAN>/dev/console'),
    'umh-probe': (26, 25, HELPER_CAR,
                  'echo NAC_USB_OVERFLOW_RAN>/dev/console;'
                  'touch /tmp/NAC_USB_OVERFLOW_RAN'),
    'reboot': (26, 25, HELPER_CAR, 'sleep 5 ; reboot -f'),
}


def load_gen_blob():
    gen_path = find_gen_blob()
    if gen_path is None:
        raise FileNotFoundError(
            'lab/gen_blob.py not found: the research repo moved to the '
            'private nac-exploit-lab repo — set NAC_LAB_DIR to that checkout '
            '(it is not part of this tree)')
    spec = importlib.util.spec_from_file_location('nac_gen_blob', gen_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('preset', choices=sorted(EMU_PRESETS),
                    help="emulator preset (shipped-kernel UMH address)")
    ap.add_argument('out', type=Path, help='output blob file')
    ap.add_argument('--cmd', help='override the preset command')
    args = ap.parse_args()

    gb = load_gen_blob()
    preset = list(EMU_PRESETS[args.preset])
    if args.cmd:
        preset[3] = args.cmd
    cmd = preset[3].encode()
    assert b'\x00' not in cmd, 'CMD must not contain NUL'
    assert b'\x04' not in cmd and b'\x05' not in cmd, 'CMD must avoid 04/05 bytes'

    blob_file, total, ldr_off = gb.build(tuple(preset))
    cfg = blob_file[4:4 + total]
    landings = gb.walk_check(cfg, preset[0])
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_bytes(blob_file)
    print(f'preset={args.preset} file={args.out} bytes={len(blob_file)} '
          f'cfg_total={total} n_desc_landings={len(landings)} '
          f'ldr_pc_off={ldr_off:#x} helper={preset[2]:#x}')
    print(f'cmd={preset[3]!r}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
