#!/usr/bin/env python3
"""Display-free viewer loop for automated NAC witnesses.

The caller owns the ViewerServer and guest process; poll_child is called after
I/O on each iteration and returns an exit status, or None to continue. The
same callback can advance a witness state machine before checking the child.
"""
import sys
import time

from rt_viewer import save_png, save_ppm


def run_headless_viewer(server, binary=None, *, scale=1, snapshot_path=None,
                        poll_child=None, timeout=None, interval=0.015,
                        on_tick=None):
    del binary, scale  # Signature matches the native viewer for witness reuse.
    last_frame = None
    start = time.monotonic()
    try:
        while True:
            if on_tick is not None:
                on_tick()
            server.poll()
            frame = server.latest_frame
            if frame is not None:
                last_frame = frame
            if poll_child is not None:
                result = poll_child()
                if result is not None:
                    return result
            if timeout is not None and time.monotonic() - start >= timeout:
                return 1
            time.sleep(interval)
    finally:
        if snapshot_path is not None:
            # The child can exit between the last poll and poll_child(), and a
            # focus/stream change can clear latest_frame; the snapshot still
            # means "last frame seen" (as with the native/Tk viewers).
            try:
                server.poll()
            except Exception as exc:  # noqa: BLE001 - never mask the exit status
                print(f'headless snapshot poll failed: {exc}', file=sys.stderr,
                      flush=True)
            frame = server.latest_frame or last_frame
            if frame is not None:
                if str(snapshot_path).lower().endswith('.png'):
                    save_png(frame, snapshot_path)
                else:
                    save_ppm(frame, snapshot_path)
