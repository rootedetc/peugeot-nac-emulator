#!/usr/bin/env python3
"""Regression: AppKit viewer mouse events -> Python transport -> guest socket.

No QEMU needed. Builds the native NAC Viewer, feeds one synthetic NACF frame,
and lets the viewer post a synthetic mouseDown/mouseUp pair (env
NAC_VIEWER_TEST_INPUT=1). Asserts the exact NACI press/release packets reach
the guest side of ViewerServer.

    /usr/bin/python3 tools/test_viewer_input.py
"""
import os
import socket
import struct
import sys
import time
from pathlib import Path

os.environ.setdefault('NAC_VIEWER_TEST_INPUT', '1')
sys.path.insert(0, str(Path(__file__).resolve().parent))
from rt_viewer import FRAME_HEADER, INPUT_PACKET, ViewerServer  # noqa: E402
from rt_viewer_mac import build_native_viewer, run_native_viewer  # noqa: E402

W, H = 400, 240


def main():
    run_dir = Path('/tmp/nac-viewer-input-regression')
    run_dir.mkdir(exist_ok=True)
    binary = build_native_viewer(run_dir)
    with ViewerServer(0) as server:
        guest = socket.create_connection(('127.0.0.1', server.port), timeout=2)
        guest.setblocking(False)
        guest.sendall(FRAME_HEADER.pack(b'NACF', 1, W, H, W * H * 3)
                      + bytes([0x30, 0x50, 0x80]) * (W * H))
        received = bytearray()
        start = time.monotonic()

        def poll_child():
            try:
                data = guest.recv(4096)
                if data:
                    received.extend(data)
            except (BlockingIOError, OSError):
                pass
            return 0 if time.monotonic() > start + 5 else None

        try:
            run_native_viewer(server, binary, scale=1, snapshot_path=None,
                              poll_child=poll_child)
        except RuntimeError as exc:
            print(f'viewer ended: {exc}', file=sys.stderr)
        packets = []
        while len(received) >= INPUT_PACKET.size:
            packets.append(INPUT_PACKET.unpack_from(received))
            del received[:INPUT_PACKET.size]
        print('NACI packets:', packets, flush=True)
        kinds = [p[1] for p in packets]
        if 1 not in kinds or 2 not in kinds:
            print('FAIL: expected a press (1) and a release (2)', file=sys.stderr)
            guest.close()
            return 1
        print('PASS: viewer mouseDown/mouseUp reached the guest as NACI touches')
        guest.close()
        return 0


if __name__ == '__main__':
    raise SystemExit(main())
