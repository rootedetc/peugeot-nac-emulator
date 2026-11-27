"""Regression test for host input recovery after a NACI send fault.

Context (2026-11-27 audit, B2): a transient send error used to null
``st.input`` while leaving the connection open. Nothing ever rebuilt the
queue, so every later click was rejected (``queued=False``) and the apps-tile
HOME press could never reach the guest. The fix drops the interrupted packet
and forces a clean reconnect, which the guest answers by re-sending its cached
frame and rebuilding the input queue.

The test is white-box on purpose: the fault is forced through the recovery
helper, because a real EAGAIN/EPIPE is not deterministic on loopback.
"""
import socket
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from rt_viewer import FRAME_HEADER, INPUT_PACKET, ViewerServer


def _send_frame(sock, width=4, height=4):
    """Send one well-formed NACF frame (RGB24 payload must match w*h*3)."""
    pixels = bytes((width * height * 3))
    sock.sendall(FRAME_HEADER.pack(b'NACF', 1, width, height, len(pixels)) + pixels)


def _pump(server, predicate, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        server.poll()
        if predicate():
            return True
        time.sleep(0.01)
    return False


class InputFaultRecoveryTest(unittest.TestCase):
    def test_fault_disconnects_so_a_reconnect_restores_input(self):
        with tempfile.TemporaryDirectory() as _tmp, ViewerServer(port=0) as server:
            # 1) a guest connects and shows a frame, then stays connected
            ready = threading.Event()
            done = threading.Event()

            def first_guest():
                with socket.create_connection(('127.0.0.1', server.port)) as sock:
                    _send_frame(sock)
                    ready.set()
                    done.wait(8)

            t = threading.Thread(target=first_guest, daemon=True)
            t.start()
            self.assertTrue(_pump(server, lambda: server.latest_frame is not None),
                            'server never accepted the first frame')
            self.assertTrue(ready.is_set())
            self.assertTrue(server.can_queue(10, 10))

            # 2) force the send-fault recovery path
            stream = server._order[0]
            self.assertIsNotNone(stream.input)
            server._input_fault(stream, 'test fault')

            # The stream must not be left half-dead: input gone *and* the
            # connection still open cannot recover (the old bug).
            self.assertIsNone(stream.input)
            self.assertIsNone(stream.conn,
                              'fault must disconnect so the guest can reconnect')
            self.assertFalse(server.can_queue(10, 10),
                             'a faulted stream must not report queueable')
            done.set()  # let the first guest exit

            # 3) the guest reconnects, re-sends its cached frame -> input works
            received = []
            second_ready = threading.Event()

            def second_guest():
                with socket.create_connection(('127.0.0.1', server.port)) as sock:
                    sock.settimeout(5)
                    _send_frame(sock)
                    second_ready.set()
                    data = b''
                    while len(data) < INPUT_PACKET.size:
                        chunk = sock.recv(INPUT_PACKET.size - len(data))
                        if not chunk:
                            break
                        data += chunk
                    if len(data) == INPUT_PACKET.size:
                        received.append(INPUT_PACKET.unpack(data))

            t2 = threading.Thread(target=second_guest, daemon=True)
            t2.start()
            self.assertTrue(second_ready.wait(5), 'second guest never connected')
            self.assertTrue(_pump(server, lambda: server.can_queue(10, 10)),
                            'input did not recover after reconnect')
            self.assertTrue(server.queue_input(1, 10, 10),
                            'a click after recovery must be accepted')
            self.assertTrue(_pump(server, lambda: bool(received)),
                            'the recovered stream never delivered the click')
            tag, kind, _x, _y = received[0]
            self.assertEqual(tag, b'NACI')
            self.assertEqual(kind, 1)
            t2.join(5)


if __name__ == '__main__':
    unittest.main()
