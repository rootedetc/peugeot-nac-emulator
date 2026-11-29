#!/usr/bin/env python3
"""Print the combined-lane port set six_tile_witness would bind (no QEMU).

Pure argparse surface over `six_tile_witness.combined_ports()` so the per-slot
port discipline is testable and reviewable without importing the witness'
guest runner:

    NAC_QEMU_SLOT=2 python3 tools/combined_ports.py
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from six_tile_witness import BASE_HMI_PORT, combined_ports  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--slot', default=os.environ.get('NAC_QEMU_SLOT', ''))
    args = parser.parse_args()
    try:
        ports, names = combined_ports(args.slot)
    except ValueError as exc:
        parser.error(str(exc))
    print(f'hmi_port={BASE_HMI_PORT} ports={ports} stream_names={names}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
