"""Offline regression for the raw HMI frame subscription."""
import socket
import time
import unittest

from rt_viewer import FRAME_HEADER, ViewerServer
from sidebar_frame_witness import frame_stats, hmi_frame


class SidebarFrameTest(unittest.TestCase):
    def test_fragmented_hmi_frame_with_other_stream(self):
        row = b'\xff\0\0' * 320 + b'\0' * (1280 * 3) + b'\0\xff\0' * 320
        pixels = row * 720
        with ViewerServer(ports=[0, 0], names=['hmi', 'app']) as server:
            with socket.create_connection(('127.0.0.1', server.stream_ports['app'])) as app:
                app.sendall(FRAME_HEADER.pack(b'NACF', 42, 1, 1, 3) + b'\xff' * 3)
                server.poll()
                self.assertIsNone(hmi_frame(server))
            with socket.create_connection(('127.0.0.1', server.stream_ports['hmi'])) as guest:
                guest.sendall(FRAME_HEADER.pack(b'NACF', 7, 1920, 720, len(pixels)))
                server.poll()
                self.assertIsNone(hmi_frame(server))
                guest.setblocking(False)
                remaining = memoryview(pixels)
                deadline = time.monotonic() + 5
                while remaining and time.monotonic() < deadline:
                    try:
                        remaining = remaining[guest.send(remaining):]
                    except BlockingIOError:
                        pass
                    server.poll()
                while hmi_frame(server) is None and time.monotonic() < deadline:
                    server.poll()
                stats = frame_stats(hmi_frame(server))
                self.assertEqual(stats['sequence'], 7)
                self.assertEqual(stats['left'], 320 * 720)
                self.assertEqual(stats['right'], 320 * 720)


if __name__ == "__main__":
    unittest.main()
