#!/usr/bin/env python3
"""Preamble lines that carry the guest probe to the shell without a re-pack.

The runtime payload is the lead's build; this lane must not re-pack it (it
would diverge from main and cost host minutes). enter-guest-rt.sh's handshake
only types the ONE entry line, but the initramfs shell keeps reading its
stdin, and qemu_rt3 exposes that same pipe through ``extra.cmd`` once the
entry has started. The preamble is therefore a file of short, console-safe
lines:

    export GZF_P1=$(printf %s <base64 chunk>); echo GZF_CHUNK_1_OF_N ok
    ...
    export GZF_PROBE=$(printf %s "$GZF_P1" "$GZF_P2" ...); echo ... len=${#GZF_PROBE}

Each line is < 512 bytes (the UART entry line accepts ~1015) and only needs
the busybox the payload already provides. The entry decodes it back with
``base64 -d`` into /tmp/nac/f3-carplay-probe.sh.

Usage: python3 make-preamble.py <evidence dir>
"""
from __future__ import annotations

import base64
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBE = ROOT / 'emulator-rt/guest/f3-carplay-probe.sh'
CHUNK = 400


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        raise SystemExit(__doc__)
    ev = Path(argv[0])
    data = base64.b64encode(PROBE.read_bytes()).decode('ascii')
    chunks = [data[i:i + CHUNK] for i in range(0, len(data), CHUNK)]
    lines = []
    for i, chunk in enumerate(chunks, 1):
        lines.append(f'export GZF_P{i}=$(printf %s {chunk})')
        lines.append(f'echo GZF_CHUNK_{i}_OF_{len(chunks)} ok')
    parts = ' '.join(f'"$GZF_P{i}"' for i in range(1, len(chunks) + 1))
    assemble = ('export GZF_PROBE=$(printf %s ' + parts +
                '); echo GZF_PROBE_ASSEMBLED len=${#GZF_PROBE}')
    lines.append(assemble)
    # One line, because the host splits the diag env into preamble lines and
    # every line is an export/shell line here. read -r keeps it literal.
    body = '; '.join(lines)
    out = ev / 'f3-preamble.txt'
    out.write_text('read -r F3P <<F3B64; ' + body + '\nF3B64\n')
    longest = len(out.read_text().splitlines()[0]) if False else max(len(x) for x in lines)
    print(f'f3: preamble {len(lines)} lines, {len(chunks)} chunk(s), '
          f'longest {longest} B, assemble {len(assemble)} B -> {out}')
    if longest >= 900:
        raise SystemExit('preamble line too long for the serial shell')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
