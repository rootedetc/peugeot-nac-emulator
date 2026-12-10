#!/usr/bin/env python3
"""ICE-mode PCL data fixture (opt-in, data only, no UI).

The shipped Drive/Car tile renders its hybrid skin in the emulator because the
telecoding plane the shipped selector reads is absent:

  * `ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000` - read by the shipped
    `usr/lib/ovip/Vehicle/libPpsApplicationLogic.so.1.0.0` next to the
    `Hybrid present: ` log, and by
    `libVehicleDataProvider.so.1.0.0` (static strings of the pinned shipped
    tree, notes/UX-LOGS-VEHICLE-2026-11-28.md section A.3). At runtime the
    shipped code's PCL read fails with
    "resource not in PRCT - not allowed to create shared resource"
    (evidence/apps-2026-11-28/apps-m5/console-final.log:1020). The committed
    Drive frames show the hybrid tab set (Flow / Statistics / Advice /
    Charge) with the key absent, even under NAC_RT_VEHICLE_PROFILE kind=ice
    (evidence/drive-obc-observer-2026-12-10-slot2/01-drive-open.png).
  * `ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000` - single-byte telecoding key read by
    connsvc::androidauto::al::CAAPVehicleInfo::readAAPVehicleInfo via
    CAAPDiagnosis::readSingleByteKeyFromPCL
    (decomp/libAndroidAutoAppLogic.c, function @ 0x37ee2ee4, read logged at
    ../src/Features/VehicleManager/src/CAAPVehicleInfo.cpp); the shipped code
    only logs the byte. NavKit's CPersistenceSetting also registers/reads it
    at start (Error -32, evidence/wave5-nav-run5wd-2026-12-09/console.log:1395)
    and the committed genkit RCT fixture declares it (max 16 B, no payload).

What this tool deliberately does NOT do: invent the byte values. No committed
document carries the encoding of either key (the shipped registry CSV and
configurableDefaultData documents live uncommitted on the owner Mac and carry
no non-default energy coding for this build either, per
tools/pcl_fixture_spec.py). The payload bytes are therefore operator-supplied
`NAC_RT_PCL_ICE_*` inputs, written through the real PCL client
(libNacPclSeed.so) exactly like the ext-temp and privacy-byte fixtures, and
logged as fixtures by the seeder.

Offline only. Run:
    python3 tools/ice_pcl_fixture.py --rct-out <path>
    python3 tools/ice_pcl_fixture.py --seed-out <path> \
        --hy-present-byte 0 --type-energie-byte 0
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import make_rct_fixture as rct  # noqa: E402
import vehicle_profile as vp  # noqa: E402

HY_PRESENT_KEY = 'ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000'
TYPE_ENERGIE_KEY = 'ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000'

# Declaration-only RCT rows for the Drive unit. Both are single-byte
# telecoding resources on the shipped registry plane; the payloads are written
# at runtime through the real PCL API, never stored in the RCT.
ICE_KEYS = (HY_PRESENT_KEY, TYPE_ENERGIE_KEY)

DRIVE_UNIT = 'ovip-sys-veh-drive-app'

SEED_HEADER = """\
# app: {app}
# EMULATOR FIXTURE, not car data. Opt-in ICE-mode telecoding fixture
# (tools/ice_pcl_fixture.py). The key identities are proven from committed
# decomp/notes/evidence (see the tool docstring); the byte encoding of each
# key is NOT: no shipped document in the committed tree carries a value.
# Every value below was supplied explicitly by the operator via
# NAC_RT_PCL_ICE_HY_PRESENT_BYTE / NAC_RT_PCL_ICE_TYPE_ENERGIE_BYTE and is
# written through the real PCL client (libNacPclSeed.so), which logs it as
# a fixture read (NAC_PCL_SEED_READ).
"""


def parse_byte(value: str | None, name: str) -> int | None:
    """Parse an operator-supplied 0..255 decimal byte, or None when unset."""
    if value is None or value.strip() == '':
        return None
    try:
        byte = int(value, 10)
    except ValueError:
        raise SystemExit(f'{name}: decimal 0..255 expected, got {value!r}')
    if not 0 <= byte <= 255:
        raise SystemExit(f'{name}: decimal 0..255 expected, got {value!r}')
    return byte


def seed_text(app: str, hy_present_byte: int | None,
              type_energie_byte: int | None) -> str:
    """Compose the libNacPclSeed input file.

    Only operator-supplied bytes produce value lines; with no bytes the file
    is header-only (declaring a key alone changes no value). Callers that
    want the no-value form should not invoke the seeder at all.
    """
    lines = [SEED_HEADER.format(app=app)]
    if hy_present_byte is not None:
        lines.append(f'{HY_PRESENT_KEY}\t{hy_present_byte:02x}\n')
    if type_energie_byte is not None:
        lines.append(f'{TYPE_ENERGIE_KEY}\t{type_energie_byte:02x}\n')
    return ''.join(lines)


def build_rct(path: str | Path, app: str = DRIVE_UNIT) -> None:
    """Declare the two energy keys for the Drive unit (no payload)."""
    rct.build(str(path), app, extra_rows=list(ICE_KEYS))


def guard_profile() -> None:
    """Refuse to emit the fixture when the resolved profile says EV."""
    profile = vp.profile_from_env()
    if profile.kind in vp.EV_KINDS:
        raise SystemExit(
            f'refusing to write an ICE telecoding fixture: '
            f'{profile.marker()} declares an EV profile')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.
                                 RawDescriptionHelpFormatter)
    ap.add_argument('--rct-out', help='write the declaration-only drive RCT')
    ap.add_argument('--seed-out', help='write the libNacPclSeed input file')
    ap.add_argument('--app', default=DRIVE_UNIT)
    ap.add_argument('--hy-present-byte', default=None,
                    help=f'decimal 0..255 payload for {HY_PRESENT_KEY} '
                         '(operator-supplied; encoding unverified)')
    ap.add_argument('--type-energie-byte', default=None,
                    help=f'decimal 0..255 payload for {TYPE_ENERGIE_KEY} '
                         '(operator-supplied; encoding unverified)')
    ap.add_argument('--check-seed', metavar='PATH',
                    help='validate an existing seed file (key lines parse, '
                         'only the two ICE keys present)')
    args = ap.parse_args(argv)
    if args.check_seed:
        path = Path(args.check_seed)
        seen = {}
        for raw in path.read_text().splitlines():
            if not raw or raw.startswith('#'):
                continue
            key, sep, hexdata = raw.partition('\t')
            if not sep:
                key, sep, hexdata = raw.partition('=')
            if not sep:
                raise SystemExit(f'{path}: line without TAB/= separator')
            if key not in ICE_KEYS:
                raise SystemExit(f'{path}: unexpected key {key!r}')
            if key in seen:
                raise SystemExit(f'{path}: duplicate key {key!r}')
            try:
                payload = bytes.fromhex(hexdata)
            except ValueError:
                raise SystemExit(f'{path}: {key}: bad hex {hexdata!r}')
            if not 1 <= len(payload) <= 16:
                raise SystemExit(f'{path}: {key}: payload size {len(payload)}')
            seen[key] = payload
        print(f'ice-pcl-fixture: {path} OK keys={sorted(seen)}')
        return 0
    guard_profile()
    if args.rct_out:
        build_rct(args.rct_out, args.app)
        print(f'ice-pcl-fixture: RCT {args.rct_out} app={args.app} '
              f'keys={len(ICE_KEYS)} (declaration only, no payload)')
    if args.seed_out:
        hy = parse_byte(args.hy_present_byte, '--hy-present-byte')
        erg = parse_byte(args.type_energie_byte, '--type-energie-byte')
        if hy is None and erg is None:
            raise SystemExit('refusing to write a seed file with no values: '
                             'pass --hy-present-byte / --type-energie-byte')
        Path(args.seed_out).write_text(
            seed_text(args.app, hy, erg), encoding='utf-8')
        print(f'ice-pcl-fixture: seed {args.seed_out} app={args.app} '
              f'hy_present={hy} type_energie={erg} '
              '(EMULATOR FIXTURE, encoding unverified)')
    if not args.rct_out and not args.seed_out:
        ap.error('nothing to do: pass --rct-out and/or --seed-out')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
