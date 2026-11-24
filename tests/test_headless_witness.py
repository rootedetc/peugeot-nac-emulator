import socket
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from rt_viewer import FRAME_HEADER, INPUT_PACKET, ViewerServer
from headless_witness import run_headless_viewer


class HeadlessWitnessTest(unittest.TestCase):
    def test_frame_input_and_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp, ViewerServer(port=0) as server:
            received = []
            def guest():
                with socket.create_connection(('127.0.0.1', server.port)) as sock:
                    sock.settimeout(3)
                    pixels = b'\x01\x02\x03' * 4
                    packet = FRAME_HEADER.pack(b'NACF', 1, 2, 2, len(pixels)) + pixels
                    sock.sendall(packet[:7]); sock.sendall(packet[7:])
                    data = b''
                    while len(data) < INPUT_PACKET.size:
                        data += sock.recv(INPUT_PACKET.size - len(data))
                    received.append(INPUT_PACKET.unpack(data))
            thread = threading.Thread(target=guest)
            thread.start()
            phase = []
            def step():
                if server.latest_frame is not None and not phase:
                    phase.append('frame')
                    server.queue_input(1, 1, 1)
                if received:
                    phase.append('input')
                    return 0
                return None
            snapshot = Path(tmp) / 'frame.png'
            result = run_headless_viewer(server, None, scale=1, snapshot_path=snapshot,
                                         poll_child=step, timeout=3)
            thread.join(timeout=3)
            self.assertEqual(result, 0)
            self.assertEqual(phase, ['frame', 'input'])
            self.assertEqual(received, [(b'NACI', 1, 1, 1)])
            self.assertTrue(snapshot.read_bytes().startswith(b'\x89PNG\r\n\x1a\n'))

    def test_timeout_fails(self):
        with ViewerServer(port=0) as server:
            self.assertEqual(run_headless_viewer(server, None, timeout=0.03), 1)

    def test_exit_drain_saves_a_frame_that_arrived_before_exit(self):
        class Frame:
            width, height, pixels = 1, 1, b'\x01\x02\x03'

        class Server:
            latest_frame = None
            polls = 0

            def poll(self):
                self.polls += 1
                if self.polls == 2:  # arrives after the child-exit check
                    self.latest_frame = Frame()

        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / 'last.ppm'
            result = run_headless_viewer(Server(), None, scale=1,
                                         snapshot_path=snapshot, poll_child=lambda: 0)
            self.assertEqual(result, 0)
            self.assertTrue(snapshot.read_bytes().startswith(b'P6\n1 1\n255\n'))

    def test_snapshot_keeps_the_last_frame_if_the_stream_clears(self):
        class Frame:
            width, height, pixels = 1, 1, b'\x04\x05\x06'

        class Server:
            latest_frame = None
            polls = 0

            def poll(self):
                self.polls += 1
                self.latest_frame = Frame() if self.polls == 1 else None

        calls = []

        def step():
            calls.append(1)
            return None if len(calls) == 1 else 0

        with tempfile.TemporaryDirectory() as tmp:
            snapshot = Path(tmp) / 'last.ppm'
            result = run_headless_viewer(Server(), None, scale=1,
                                         snapshot_path=snapshot, poll_child=step,
                                         timeout=1)
            self.assertEqual(result, 0)
            self.assertTrue(snapshot.read_bytes().startswith(b'P6\n1 1\n255\n'))

class WitnessSelectionTest(unittest.TestCase):
    def test_witnesses_select_headless_runner_on_linux(self):
        import importlib
        from unittest.mock import patch
        import run_visible_emu
        for name in ('combined_witness', 'tile_router_witness'):
            with self.subTest(witness=name), patch.object(sys, 'platform', 'linux'):
                module = importlib.import_module(name)
                with patch.object(run_visible_emu, 'main', return_value=17) as main, \
                     patch.object(run_visible_emu, 'run_headless_viewer'), \
                     patch.object(run_visible_emu, 'run_native_viewer'), \
                     patch.object(run_visible_emu.subprocess, 'Popen'), \
                     patch.object(sys, 'argv', ['test']):
                    native = run_visible_emu.run_native_viewer
                    self.assertEqual(module.main(), 17)
                    self.assertIs(run_visible_emu.run_headless_viewer, module.witness)
                    self.assertIs(run_visible_emu.run_native_viewer, native)
                    self.assertIn('--headless', sys.argv)
                    main.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
