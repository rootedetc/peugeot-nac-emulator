"""Run with /usr/bin/python3 -m unittest discover -s tools -p test_rt_viewer.py.

Set NAC_VIEWER_TEST_TK=1 to also exercise the GUI on a running desktop.
No emulator is used.
"""

import os
from pathlib import Path
import socket
import tempfile
import time
import unittest

from rt_viewer import FRAME_HEADER, INPUT_PACKET, Frame, FrameParser, InputQueue, ViewerServer, map_input, run_viewer


def packet(seq, w, h, pixels):
    return FRAME_HEADER.pack(b"NACF", seq, w, h, len(pixels)) + pixels


def connect(server):
    return socket.create_connection(("127.0.0.1", server.port), timeout=2)


def wait_for(server, predicate):
    deadline = time.monotonic() + 2
    while time.monotonic() < deadline:
        server.poll()
        if predicate():
            return
        time.sleep(0.005)
    raise AssertionError(f"timed out: {server.status()}")


class ViewerTests(unittest.TestCase):
    def test_parser_resynchronizes_and_preserves_fragmented_magic(self):
        parser = FrameParser()
        broken = FRAME_HEADER.pack(b"NACF", 7, 1, 1, 0xFFFFFFFF)
        first = packet(8, 1, 1, b"\0" * 3)
        second = packet(9, 1, 1, b"\0\n\xff")
        self.assertEqual(parser.feed(b"garbage" + broken + first[:2]), (0, None))
        self.assertEqual(parser.feed(first[2:-1]), (0, None))
        self.assertEqual(parser.feed(first[-1:] + second), (2, Frame(9, 1, 1, b"\0\n\xff")))
        self.assertFalse(parser.buffer)

    def test_input_queue_resumes_partial_send_and_preserves_buttons(self):
        class ShortSocket:
            def __init__(self):
                self.data = bytearray()
                self.calls = 0

            def send(self, data):
                self.calls += 1
                if self.calls == 2:
                    raise BlockingIOError
                self.data.extend(data[:3])
                return min(3, len(data))

        queue = InputQueue()
        sock = ShortSocket()
        queue.push(0, 1, 2)
        queue.flush(sock)
        queue.push(0, 3, 4)
        queue.push(0, 5, 6)
        queue.push(1, 5, 6)
        queue.push(2, 5, 6)
        queue.flush(sock)
        self.assertFalse(queue.pending)
        self.assertEqual(list(INPUT_PACKET.iter_unpack(sock.data)), [
            (b"NACI", 0, 1, 2), (b"NACI", 0, 5, 6),
            (b"NACI", 1, 5, 6), (b"NACI", 2, 5, 6),
        ])

    def test_port_eof_reconnect_and_wire_input(self):
        with ViewerServer(0) as server:
            self.assertGreater(server.port, 0)
            self.assertIn(f"127.0.0.1:{server.port}", server.status())
            self.assertIn("No frame received", server.status())
            with self.assertRaises(OSError):
                ViewerServer(server.port)
            with connect(server) as peer:
                peer.sendall(packet(1, 3, 2, b"\0" * 18) + packet(2, 1, 1, b"xyz")[:-1])
                peer.shutdown(socket.SHUT_WR)
                wait_for(server, lambda: server.frames == 1 and not server.connected)
                self.assertIn("Black frame received", server.status())
                self.assertEqual(server.latest_frame.sequence, 1)
                self.assertFalse(server.queue_input(1, 0, 0))
            with connect(server) as peer:
                wait_for(server, lambda: server.connected)
                self.assertIn("No frame from this connection yet", server.status())
                self.assertFalse(server.queue_input(1, 0, 0))
                peer.sendall(packet(1, 5, 3, b"\x80" * 45))
                wait_for(server, lambda: server.frames == 2)
                self.assertNotIn("Black frame", server.status())
                self.assertEqual(map_input(1, 1, 5, 3, 2), (2, 2))
                self.assertTrue(server.queue_input(1, 2, 1, scale=2))
                self.assertTrue(server.queue_input(2, 99, -5, scale=2))
                server.poll()
                response = b""
                while len(response) < 2 * INPUT_PACKET.size:
                    chunk = peer.recv(2 * INPUT_PACKET.size - len(response))
                    self.assertTrue(chunk)
                    response += chunk
                self.assertEqual(response, INPUT_PACKET.pack(b"NACI", 1, 4, 2)
                                 + INPUT_PACKET.pack(b"NACI", 2, 4, 0))

    @unittest.skipUnless(os.getenv("NAC_VIEWER_TEST_TK") == "1", "requires desktop Tk")
    def test_desktop_tk_renders_binary_ppm_and_sends_click(self):
        import tkinter as tk

        pixels = bytes(range(45))
        with tempfile.TemporaryDirectory() as temp, ViewerServer(0) as server, connect(server) as peer:
            ppm_path = Path(temp) / "snapshot.ppm"
            peer.sendall(packet(42, 5, 3, pixels))
            peer.setblocking(False)
            seen = []
            received = bytearray()
            deadline = time.monotonic() + 3

            def poll_child():
                if not seen and ppm_path.exists():
                    root = tk._default_root
                    canvas = next(widget for widget in root.winfo_children() if isinstance(widget, tk.Canvas))
                    if canvas.winfo_ismapped():
                        seen.append((int(canvas.cget("width")), int(canvas.cget("height"))))
                        canvas.event_generate("<ButtonPress-1>", x=2, y=1)
                        canvas.event_generate("<ButtonRelease-1>", x=2, y=1)
                try:
                    received.extend(peer.recv(4096))
                except BlockingIOError:
                    pass
                if len(received) >= 2 * INPUT_PACKET.size or time.monotonic() >= deadline:
                    return 7
                return None

            closed = []
            self.assertEqual(run_viewer(server, scale=2, poll_child=poll_child, snapshot_path=ppm_path,
                                        on_close=lambda: closed.append(True)), 7)
            self.assertEqual(closed, [True])
            self.assertEqual(seen, [(3, 2)])
            self.assertEqual(ppm_path.read_bytes(), b"P6\n5 3\n255\n" + pixels)
            self.assertEqual(list(INPUT_PACKET.iter_unpack(received)), [(b"NACI", 1, 4, 2), (b"NACI", 2, 4, 2)])


if __name__ == "__main__":
    unittest.main()
