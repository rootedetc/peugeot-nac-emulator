#!/usr/bin/env python3
"""Display-free viewer loop for automated NAC witnesses.

The caller owns the ViewerServer and guest process; poll_child is called after
I/O on each iteration and returns an exit status, or None to continue. The
same callback can advance a witness state machine before checking the child.
"""
import time


def run_headless_viewer(server, binary=None, *, scale=1, snapshot_path=None,
                        poll_child=None, timeout=None, interval=0.015):
    del binary, scale  # Signature matches the native viewer for witness reuse.
    start = time.monotonic()
    try:
        while True:
            server.poll()
            if poll_child is not None:
                result = poll_child()
                if result is not None:
                    return result
            if timeout is not None and time.monotonic() - start >= timeout:
                return 1
            time.sleep(interval)
    finally:
        if snapshot_path is not None and server.latest_frame is not None:
            if str(snapshot_path).lower().endswith('.png'):
                server.save_png(snapshot_path)
            else:
                server.save_ppm(snapshot_path)
