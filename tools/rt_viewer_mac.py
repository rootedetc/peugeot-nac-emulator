"""AppKit frontend for the Python NAC TCP transport, using binary local pipes.

The AppKit window talks to this transport with two host-only record types:

* ``NACV`` (``rt_viewer.VIEW_INPUT_PACKET``): view-local pointer position plus
  the view and displayed-frame geometry.  The transport maps it to guest-frame
  coordinates with :func:`input_coords.map_pointer` (integer, letterbox-aware)
  before anything is queued for the guest.
* ``NACI`` (``rt_viewer.INPUT_PACKET``): legacy already-mapped coordinates,
  accepted for compatibility with an older viewer binary.

The guest still receives only the 13-byte NACI record documented in
``notes/VIEWER-MULTISTREAM.md`` -- the display mapping is host-only.
"""
import os
from pathlib import Path
import select
import subprocess

from input_coords import map_pointer
from rt_viewer import (FRAME_HEADER, INPUT_PACKET, VIEW_INPUT_PACKET,
                       save_ppm)


def build_native_viewer(run_dir):
    source = Path(__file__).with_suffix('.swift')
    binary = run_dir / 'NAC Viewer'
    subprocess.run(['/usr/bin/swiftc', '-O', '-module-cache-path', '/tmp/nac-viewer-swift-cache',
                    str(source), '-o', str(binary)], check=True)
    return binary


def parse_viewer_input(inbound):
    """Pop every complete host input record from ``inbound``.

    Mutates ``inbound``: complete records are removed, a trailing partial
    record is kept for the next read, and junk before a magic is dropped.
    Returns tuples in wire order:

    * ``("view", kind, x, y, view_w, view_h, frame_w, frame_h)`` for NACV
    * ``("legacy", kind, x, y)`` for an already-mapped NACI record

    Unknown magics and kinds above 2 are discarded. Geometry validity is the
    caller's job because only the caller knows the display contract.
    """
    records = []
    while True:
        view_at = inbound.find(b'NACV')
        legacy_at = inbound.find(b'NACI')
        if view_at < 0 and legacy_at < 0:
            # A magic may straddle two reads; keep at most 3 tail bytes.
            if len(inbound) > 3:
                del inbound[:-3]
            return records
        if legacy_at >= 0 and (view_at < 0 or legacy_at < view_at):
            at, size = legacy_at, INPUT_PACKET.size
        else:
            at, size = view_at, VIEW_INPUT_PACKET.size
        if at:
            del inbound[:at]
        if len(inbound) < size:
            return records
        raw = bytes(inbound[:size])
        del inbound[:size]
        if raw[:4] == b'NACV':
            _, kind, x, y, vw, vh, fw, fh = VIEW_INPUT_PACKET.unpack(raw)
            if kind <= 2:
                records.append(("view", kind, x, y, vw, vh, fw, fh))
        else:
            magic, kind, x, y = INPUT_PACKET.unpack(raw)
            if magic == b'NACI' and kind <= 2:
                records.append(("legacy", kind, x, y))


def run_native_viewer(server, binary, *, scale, snapshot_path, poll_child, on_tick=None,
                      watch=False):
    # watch: live window only. The AppKit frontend still forwards mouse events,
    # so the NACI packets it sends are dropped here -- a view-only session can
    # never click the guest (instant-boot --resume inspection).
    if watch:
        server.queue_input = lambda *a, **k: False
        server.queue_click_burst = lambda *a, **k: False
        server.queue_click_stream = lambda *a, **k: False
        server.queue_click_burst_stream = lambda *a, **k: False
    pressed = False
    generation = server.generation

    def forward(kind, x, y, inside):
        """Queue one pointer event after display->guest mapping.

        A press in a letterbox bar is never forwarded; a held drag keeps
        sending its clamped edge pixel, so releasing after leaving the content
        cannot jump the guest pointer to the origin.
        """
        nonlocal pressed
        if kind == 1:
            pressed = bool(inside and server.queue_input(1, x, y))
        elif kind == 2:
            if pressed:
                server.queue_input(2, x, y)
            pressed = False
        elif kind == 0 and (pressed or inside):
            server.queue_input(0, x, y)

    inbound = bytearray()

    def consume_input():
        for record in parse_viewer_input(inbound):
            if record[0] == "view":
                _, kind, x, y, vw, vh, fw, fh = record
                try:
                    gx, gy, inside = map_pointer(x, y, vw, vh, fw, fh)
                except (TypeError, ValueError):
                    # A corrupt geometry record must never take the viewer down.
                    continue
            else:
                # Legacy viewer: coordinates are already guest pixels.
                _, kind, x, y = record
                gx, gy, inside = x, y, True
            forward(kind, gx, gy, inside)

    front = subprocess.Popen([str(binary), str(scale)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             bufsize=0)
    try:
        sending = offered = None
        sections = []
        fd_in, fd_out = front.stdout.fileno(), front.stdin.fileno()
        os.set_blocking(fd_in, False)
        os.set_blocking(fd_out, False)
        while front.poll() is None:
            code = poll_child()
            if code is not None:
                # watch: the QEMU child may end while the operator still has
                # the window open; report the exit but keep the last frame.
                if not watch:
                    return code
            if on_tick is not None:
                on_tick()
            server.poll()
            if generation != server.generation:
                generation = server.generation
                pressed = False
            current = server.latest_frame
            if not sections and current is not None and current is not offered:
                sending = current
                sections = [memoryview(FRAME_HEADER.pack(b'NACF', current.sequence, current.width,
                                                        current.height, len(current.pixels))), memoryview(current.pixels)]
            reads, writes, _ = select.select([fd_in], [fd_out] if sections else [], [], .015)
            if reads:
                try:
                    data = os.read(fd_in, 4096)
                except BlockingIOError:
                    data = None
                if data == b'':
                    break
                if data:
                    inbound.extend(data)
                    consume_input()
            if writes:
                try:
                    written = os.write(fd_out, sections[0])
                except BlockingIOError:
                    continue
                except BrokenPipeError:
                    break
                if written == len(sections[0]):
                    sections.pop(0)
                else:
                    sections[0] = sections[0][written:]
                if not sections:
                    offered = sending
                    if snapshot_path is not None:
                        save_ppm(sending, snapshot_path)
        code = front.wait(timeout=3)
        if code:
            raise RuntimeError(f'AppKit viewer exited ({code})')
        return None
    finally:
        front.stdin.close()
        front.stdout.close()
        if front.poll() is None:
            front.terminate()
            try:
                front.wait(timeout=3)
            except subprocess.TimeoutExpired:
                front.kill()
                front.wait()
