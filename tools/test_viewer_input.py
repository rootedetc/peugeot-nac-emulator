#!/usr/bin/env python3
"""Runtime acceptance: AppKit mouse events -> mapping -> guest NACI packets.

No QEMU is needed. The real native viewer is built, fed one synthetic NACF
frame, resized to aspect ratios that force side or top/bottom letterbox bars,
and driven with real NSWindow mouseDown/mouseUp events at known view points.
The guest side of ``ViewerServer`` must receive the exact mapped NACI records;
presses in a bar must produce nothing.

    /usr/bin/python3 tools/test_viewer_input.py

It opens a viewer window for a few seconds (macOS only).
"""
import os
import socket
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from input_coords import map_pointer  # noqa: E402
from rt_viewer import FRAME_HEADER, INPUT_PACKET, ViewerServer  # noqa: E402
from rt_viewer_mac import build_native_viewer, run_native_viewer  # noqa: E402

FRAME_W, FRAME_H = 400, 240
READY_TIMEOUT = 8.0


def expected_for(clicks, view_w, view_h):
    expected = []
    for x, y in clicks:
        gx, gy, inside = map_pointer(x, y, view_w, view_h, FRAME_W, FRAME_H)
        if inside:
            expected.append((b'NACI', 1, gx, gy))
            expected.append((b'NACI', 2, gx, gy))
    return expected


def run_case(binary, name, window_w, window_h, clicks):
    view_h = window_h - 25
    expected = expected_for(clicks, window_w, view_h)
    os.environ['NAC_VIEWER_TEST_INPUT'] = '1'
    os.environ['NAC_VIEWER_TEST_RESIZE'] = f'{window_w}x{window_h}'
    os.environ['NAC_VIEWER_TEST_CLICKS'] = ';'.join(f'{x},{y}' for x, y in clicks)

    with ViewerServer(0) as server:
        guest = socket.create_connection(('127.0.0.1', server.port), timeout=2)
        guest.setblocking(False)
        guest.sendall(FRAME_HEADER.pack(b'NACF', 1, FRAME_W, FRAME_H, FRAME_W * FRAME_H * 3)
                      + bytes([0x30, 0x50, 0x80]) * (FRAME_W * FRAME_H))
        received = bytearray()
        start = time.monotonic()
        last = [start]

        def poll_child():
            try:
                data = guest.recv(65536)
                if data:
                    received.extend(data)
                    last[0] = time.monotonic()
            except (BlockingIOError, OSError):
                pass
            complete = len(received) >= len(expected) * INPUT_PACKET.size
            quiet = time.monotonic() - last[0] > 0.6 and time.monotonic() - start > 2.5
            if complete or quiet or time.monotonic() > start + READY_TIMEOUT:
                return 0
            return None

        try:
            run_native_viewer(server, binary, scale=1, snapshot_path=None,
                              poll_child=poll_child)
        finally:
            guest.close()

    packets = []
    while len(received) >= INPUT_PACKET.size:
        packets.append(INPUT_PACKET.unpack_from(received))
        del received[:INPUT_PACKET.size]

    print(f'{name}: window={window_w}x{window_h} view={window_w}x{view_h} '
          f'clicks={clicks}', flush=True)
    print(f'{name}: received={packets}', flush=True)
    if packets != expected:
        print(f'{name}: FAIL expected={expected}', file=sys.stderr, flush=True)
        return 1
    print(f'{name}: PASS {len(expected)} mapped NACI record(s), '
          f'{len(clicks) - len(expected) // 2} bar click(s) rejected', flush=True)
    return 0


def main():
    for key in ('NAC_VIEWER_TEST_INPUT', 'NAC_VIEWER_TEST_RESIZE',
                'NAC_VIEWER_TEST_CLICKS'):
        os.environ.pop(key, None)
    if sys.platform != 'darwin':
        print('SKIP: the AppKit viewer only builds on macOS', flush=True)
        return 0
    run_dir = Path('/tmp/nac-viewer-input-regression')
    run_dir.mkdir(exist_ok=True)
    binary = build_native_viewer(run_dir)

    failures = 0
    # Identity: keep clear of the window's resize border, which the window
    # manager owns; exact frame-edge mapping is covered by unit tests.
    failures += run_case(binary, 'identity', 400, 265,
                         [(10, 10), (199, 119), (390, 230)])
    # Pillarbox: 400x240 in a wide view leaves left/right bars.
    failures += run_case(binary, 'pillarbox', 900, 500,
                         [(54, 0), (449, 237), (844, 474), (10, 200), (855, 200)])
    # Letterbox: 400x240 in a tall view leaves top/bottom bars; keep x away
    # from the window's left/right resize borders.
    failures += run_case(binary, 'letterbox', 900, 800,
                         [(450, 117), (450, 386), (450, 656), (450, 50), (450, 657)])
    if failures:
        print(f'FAIL: {failures} case(s)', file=sys.stderr, flush=True)
        return 1
    print('PASS: viewer mouse events map deterministically through resized/'
          'letterboxed views', flush=True)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
