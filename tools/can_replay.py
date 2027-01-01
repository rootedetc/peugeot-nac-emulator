#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Adapted from DrumSlayers' car/replay.py, GPL-3.0-or-later.
"""Convert recorded SensorFramework signals to paced CAN frames."""
import argparse
import gzip
import re
import socket
import struct
import time
from pathlib import Path

try:
    from .can_signal_recorder import parse_line
except ImportError:
    from can_signal_recorder import parse_line

TABLE = Path(__file__).resolve().parent.parent / 'tools/data/can-table.txt'
GAP = 0.020


def positions(path=TABLE):
    found, can_id = {}, None
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        header = re.match(r'## (TX|RX) 0x([0-9A-Fa-f]+)\s', line)
        if header:
            can_id = int(header[2], 16) if header[1] == 'RX' and int(header[2], 16) != 0xffff else None
        elif can_id is not None:
            match = re.match(r'\s+s(\d+) bit=(\d+)\.(\d) len=(\d+)', line)
            if match:
                number, byte, bit, length = map(int, match.groups())
                shift = 64 - ((byte - 1) * 8 + 7 - bit) - length
                if 0 <= shift and 0 < length <= 64 and shift + length <= 64:
                    found[number] = (can_id, shift, length)
    return found


class Pacer:
    """Schedule frames in input order with at least 20 ms between each ID."""
    def __init__(self, gap=GAP):
        if gap < 0:
            raise ValueError('gap must be nonnegative')
        self.gap = gap
        self.last = {}

    def schedule(self, can_id, at):
        at = max(at, self.last.get(can_id, float('-inf')) + self.gap)
        self.last[can_id] = at
        return at


def replay_events(lines, mapping, speed=1.0):
    """Return deterministic (offset, CAN ID, payload) events in time order."""
    if speed <= 0:
        raise ValueError('speed must be positive')
    values, pacer, events = {}, Pacer(), []
    first = previous = None
    day = 0
    for line_number, line in enumerate(lines, 1):
        try:
            stamp, signal, data = parse_line(line)
        except ValueError as exc:
            raise ValueError(f'line {line_number}: {exc}') from exc
        if previous is not None and stamp < previous:
            if previous - stamp > 12 * 3600 * 1000:
                day += 86400000
            else:
                raise ValueError(f'line {line_number}: timestamps out of order')
        previous = stamp
        absolute = day + stamp
        if first is None:
            first = absolute
        if signal not in mapping or not data:
            continue
        can_id, shift, length = mapping[signal]
        mask = ((1 << length) - 1) << shift
        values[can_id] = (values.get(can_id, 0) & ~mask) | ((int.from_bytes(data, 'big') << shift) & mask)
        at = pacer.schedule(can_id, (absolute - first) / 1000 / speed)
        events.append((at, can_id, values[can_id].to_bytes(8, 'big')))
    return sorted(events, key=lambda event: event[0])


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('log')
    p.add_argument('--table', type=Path, default=TABLE)
    p.add_argument('--speed', type=float, default=1.0)
    p.add_argument('--dry-run', action='store_true')
    p.add_argument('--interface', help='SocketCAN interface; required unless --dry-run')
    a = p.parse_args(argv)
    if not a.dry_run and not a.interface:
        p.error('--interface is required unless --dry-run')
    opener = gzip.open if a.log.endswith('.gz') else open
    with opener(a.log, 'rt', encoding='ascii') as f:
        events = replay_events(f, positions(a.table), a.speed)
    if a.dry_run:
        for at, can_id, data in events:
            print(f'{at:.3f}\t{can_id:03X}\t{data.hex()}')
        return
    with socket.socket(socket.PF_CAN, socket.SOCK_RAW, socket.CAN_RAW) as bus:
        bus.bind((a.interface,))
        start = time.monotonic()
        sent = {}
        for at, can_id, data in events:
            due = max(start + at, sent.get(can_id, float('-inf')) + GAP)
            while (delay := due - time.monotonic()) > 0:
                time.sleep(delay)
            wire_id = can_id | (socket.CAN_EFF_FLAG if can_id > 0x7ff else 0)
            bus.send(struct.pack('=IB3x8s', wire_id, len(data), data))
            sent[can_id] = time.monotonic()


if __name__ == '__main__':
    main()
