#!/usr/bin/env python3
"""B9 (G7): add ERG_OVIP_PROFILE_NAME_1..3 rows to a staged Settings RCT.

Runs on the HOST, before the guest boots. The shipped guest rootfs has no
`python3` (checked: no python under `usr/bin` in 44.07.33.32), so the RCT copy
`hmi-start.sh` stages is rewritten from here instead:

  1. copy `emulator-rt/guest/assets/rct-factory-settings.itz`
     to `emulator-rt/guest/assets/rct-factory-settings-b9.itz`;
  2. declare the three profile-name rows (responsible = the Settings unit,
     max_size = the exact payload length; see tools/settings_b9_contract.py);
  3. verify them by reading the file back.

The generated file is packed like the other fixtures and only *used* when
`NAC_RT_PCL_PROFILE_NAMES=1` (`hmi-start.sh` picks
`rct-factory-settings-b9.itz` for the Settings unit under that knob). Nothing
here touches shipped bytes; without the knob the staged RCT is byte-identical
to today's.

Offline only:  python3 tools/settings_b9_rct_fixture.py
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import settings_b9_contract as contract  # noqa: E402

BASE = REPO / 'emulator-rt' / 'guest' / 'assets' / 'rct-factory-settings.itz'
OUT = REPO / 'emulator-rt' / 'guest' / 'assets' / 'rct-factory-settings-b9.itz'


def build(out=OUT, base=BASE):
    """Write the B9 settings RCT and return (out, problems)."""
    out = Path(out)
    base = Path(base)
    if not base.is_file():
        return out, [f'missing base RCT {base}']
    out.write_bytes(base.read_bytes())
    added = contract.declare_in_rct(out)
    if tuple(added) != tuple(contract.PROFILE_NAME_KEYS):
        return out, [f'declared {added}, expected the three name keys']
    ok, problems, _marks = contract.verify_staged_rct(out)
    if not ok:
        return out, problems
    return out, []


def main(argv=None):
    out, problems = build()
    for problem in problems:
        print(f'NAC_PCL_FIXTURE_RCT_BAD {problem}')
    if problems:
        return 1
    print(f'NAC_PCL_FIXTURE_RCT_FIXTURE file={out.relative_to(REPO)} '
          f'unit={contract.SETTINGS_UNIT} rows={len(contract.PROFILE_NAME_KEYS)}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
