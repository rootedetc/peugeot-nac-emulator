#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Standalone Android Auto protocol helpers; all writes are explicit."""
import argparse
import json
import os
from pathlib import Path

try:
    from .protocols import aa_cinemo, aa_sensors_pipe, cluster_export
except ImportError:
    from protocols import aa_cinemo, aa_sensors_pipe, cluster_export


def write_frame(path, frame):
    """Deliver a whole frame in one write, rejecting partial writes."""
    fd = os.open(path, os.O_WRONLY | os.O_NONBLOCK)
    try:
        if os.write(fd, frame) != len(frame):
            raise OSError('partial frame write')
    finally:
        os.close(fd)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    actions = p.add_mutually_exclusive_group(required=True)
    actions.add_argument('--patch-cinemo', nargs=2, metavar=('INPUT', 'OUTPUT'))
    actions.add_argument('--stage-usb-hub', metavar='DIR')
    actions.add_argument('--send-fuel', action='store_true')
    actions.add_argument('--send-env', action='store_true')
    actions.add_argument('--focus-reply', nargs=3, metavar=('KIND', 'VALUE', 'DEVICE'))
    actions.add_argument('--rewrite-cluster-source', nargs=2, metavar=('INPUT', 'OUTPUT'))
    p.add_argument('--pipe', default='/tmp/AndroidAutoPipe')
    p.add_argument('--sequence', type=int, default=0)
    p.add_argument('--level', type=int)
    p.add_argument('--range-km', type=int)
    p.add_argument('--low', choices=('true', 'false'))
    p.add_argument('--celsius', type=float)
    p.add_argument('--pressure-kpa', type=float)
    p.add_argument('--source', type=lambda x: int(x, 0), default=cluster_export.SOURCE_USB)
    a = p.parse_args(argv)
    if a.patch_cinemo:
        src, dst = map(Path, a.patch_cinemo)
        if src.resolve() == dst.resolve():
            p.error('Cinemo output must be a separate copy')
        dst.write_bytes(aa_cinemo.patch_cinemo_xml(src.read_bytes()))
    elif a.stage_usb_hub:
        print(aa_cinemo.create_dummy_usb_hub(a.stage_usb_hub))
    elif a.send_fuel:
        write_frame(a.pipe, aa_sensors_pipe.build_fuel_frame(a.sequence, a.level, a.range_km,
                    None if a.low is None else a.low == 'true'))
    elif a.send_env:
        write_frame(a.pipe, aa_sensors_pipe.build_environment_frame(a.sequence, a.celsius, a.pressure_kpa))
    elif a.focus_reply:
        kind, value, device = a.focus_reply
        print(json.dumps(aa_cinemo.focus_reply(kind, int(value), device)))
    else:
        src, dst = map(Path, a.rewrite_cluster_source)
        dst.write_bytes(cluster_export.rewrite_export_source(src.read_bytes(), a.source))


if __name__ == '__main__':
    main()
