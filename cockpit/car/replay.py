# SPDX-License-Identifier: GPL-3.0-or-later
"""Replay signal-recorder TSV or cockpit CAN logs, optionally gzipped.

Timing follows DrumSlayers/psa-nac-emulator car/replay.py at 8ba66579.
Signal recordings use two seconds of initial state unless a start is given.
CAN logs start immediately. Both hold the last values at 1 Hz.
"""
import gzip
import math

if __package__:
    from .vehicle import GAP, load_table, put
else:
    from vehicle import GAP, load_table, put


def seconds(text):
    if ":" not in text:
        return float(text)
    h, m, s = text.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


class Replay:
    def __init__(self, path, start=None, speed=1.0):
        if speed <= 0 or not math.isfinite(speed):
            raise ValueError("speed must be finite and positive")
        table, _ = load_table()
        self.initial, self.changes = {}, []
        begin = seconds(start) if start else None
        last = begin
        elapsed = 0.0
        state = {}
        opener = gzip.open if str(path).endswith(".gz") else open
        with opener(path, "rt") as source:
            for line in source:
                fields = line.partition("#")[0].split()
                if not fields or fields[0].lower() == "time":
                    continue
                signal = len(fields) == 3 and fields[1].isdigit()
                if signal:
                    spec = table.get(int(fields[1]))
                    if not spec:
                        continue
                    ident, byte, bit, width, _ = spec
                    buf = bytearray(state.get(ident, bytes(8)))
                    put(buf, byte, bit, width, int(fields[2], 16))
                    data = bytes(buf)
                elif len(fields) >= 3 and fields[1] == "rx":
                    ident, data = int(fields[2], 16), bytes.fromhex("".join(fields[3:]))
                    if not 0 <= ident <= 0x7ff or len(data) > 8:
                        raise ValueError("invalid CAN frame")
                else:
                    continue
                at = seconds(fields[0])
                if not math.isfinite(at):
                    raise ValueError("invalid timestamp")
                state[ident] = data
                if begin is None:
                    last = begin = at + (2 if signal else 0)
                if at < begin:
                    self.initial[ident] = data
                    continue
                delta = at - last
                elapsed += 1 if delta > 5 else max(0, delta)
                last = at
                self.changes.append((elapsed / speed, ident, data))
        self.length = elapsed / speed
        self.start(0)

    def start(self, now):
        self.origin, self.index = now, 0
        self.values = self.initial.copy()
        self.deadlines = {k: now + i * .005 for i, k in enumerate(sorted(self.values))}
        self.sent = {}

    @property
    def finished(self):
        return self.index == len(self.changes)

    def due(self):
        change = math.inf if self.finished else self.origin + self.changes[self.index][0]
        return min(change, min(self.deadlines.values(), default=math.inf))

    def frames(self, now):
        while not self.finished:
            offset, ident, data = self.changes[self.index]
            if self.origin + offset > now:
                break
            self.index += 1
            self.values[ident] = data
            self.deadlines[ident] = max(now, self.sent.get(ident, -math.inf) + GAP)
        for ident, deadline in self.deadlines.items():
            if deadline <= now:
                self.sent[ident] = now
                self.deadlines[ident] = now + 1
                yield ident, self.values[ident]
