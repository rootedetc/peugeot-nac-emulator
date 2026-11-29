"""AppKit frontend for the Python NAC TCP transport, using binary local pipes."""
import os
from pathlib import Path
import select
import subprocess

from rt_viewer import FRAME_HEADER, INPUT_PACKET, save_ppm


def build_native_viewer(run_dir):
    source = Path(__file__).with_suffix('.swift')
    binary = run_dir / 'NAC Viewer'
    subprocess.run(['/usr/bin/swiftc', '-O', '-module-cache-path', '/tmp/nac-viewer-swift-cache',
                    str(source), '-o', str(binary)], check=True)
    return binary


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
    front = subprocess.Popen([str(binary), str(scale)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             bufsize=0)
    try:
        inbound = bytearray()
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
                    while len(inbound) >= INPUT_PACKET.size:
                        magic, kind, x, y = INPUT_PACKET.unpack_from(inbound)
                        del inbound[:INPUT_PACKET.size]
                        if magic == b'NACI' and kind <= 2:
                            server.queue_input(kind, x, y)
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
