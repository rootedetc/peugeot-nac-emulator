# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline port checks. No QEMU, phone, DLT daemon or external network."""
import gzip
import importlib.util
import os
from pathlib import Path
import select
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from bsi_feedback import BsiFeedback  # noqa: E402
from car.bsi import Bsi  # noqa: E402
from car.replay import Replay  # noqa: E402
from car.vehicle import Vehicle  # noqa: E402
from carplay_panel import CarPlaySession  # noqa: E402
from nac_emu_backend import Backend, native_vuc_rtp as rtp  # noqa: E402

HAS_PYSIDE6 = importlib.util.find_spec("PySide6") is not None


class NativePortsTest(unittest.TestCase):
    def test_dlt_library(self):
        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "dlt.so"
            subprocess.run(
                [ROOT / "emulator-rt/guest-src/nac_dlt_stderr.build.sh", str(lib)],
                env={**os.environ, "NAC_DLT_HOST": "1"},
                check=True,
            )
            code = """
import ctypes as c, sys
lib = c.CDLL(sys.argv[1])
ctx = c.create_string_buffer(4)
lib.dlt_register_context(ctx, b'CP01', None)
assert lib.dlt_user_log_write_start(ctx, None, 4) == 1
lib.dlt_user_log_write_string(None, b'status')
lib.dlt_user_log_write_int32(None, -12)
lib.dlt_user_log_write_uint32(None, c.c_uint32(4294967295))
lib.dlt_user_log_write_bool(None, 1)
lib.dlt_user_log_write_raw_formated(None, bytes([10, 255]), 2, 0)
lib.dlt_user_log_write_finish(None)
lib.dlt_user_log_write_start(ctx, None, 1)
lib.dlt_user_log_write_string(None, b'x' * 9000)
lib.dlt_user_log_write_finish(None)
"""
            result = subprocess.run(
                [sys.executable, "-c", code, str(lib)],
                capture_output=True,
                check=True,
            )
            first, second = result.stderr.splitlines()
            self.assertEqual(first, b"[DLT CP01 4] status -12 4294967295 true 0x0aff")
            self.assertEqual(len(second), 4095)
            self.assertTrue(second.startswith(b"[DLT CP01 1] x"))

    def test_delayed_edges_and_vehicle_gap(self):
        now = 0.0
        sim = BsiFeedback(clock=lambda: now)
        before = sim.car.state["temp_l"]
        for value in (128, 128, 0, 128):
            sim.on_tx(0x364, bytes([value]) + bytes(7))
        now = 0.119
        sim.flush()
        self.assertEqual(sim.car.state["temp_l"], before)
        now = 0.120
        sim.flush()
        self.assertEqual(sim.car.state["temp_l"], before + 2)
        sim.on_tx(0x364, b"ab")
        self.assertEqual(sim.vehicle.seen[0x364], b"ab")
        car = Vehicle({})
        car.on_tx(0x21B, b"x")
        car.on_tx(0x21B, bytes(8))
        car.set_frame(42, b"ab")
        self.assertEqual(car.due(0), [(42, b"ab")])
        car.touch(42)
        self.assertEqual(car.due(0.019), [(42, b"ab")])

    def test_signal_replay_and_lazy_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trip.gz"
            with gzip.open(path, "wt") as f:
                f.write("12:00:00\t641\t02\n12:00:03\t641\t01\n12:01:00\t641\t00\n")
            bsi = Bsi.__new__(Bsi)
            bsi.send_state = bsi.log = Mock()
            bsi.command(f"replay={path},12:00:02,2")
            trip = bsi.replay
            self.assertIsInstance(trip, Replay)
            for origin in (0, 22):
                trip.start(origin)
                self.assertEqual(list(trip.frames(origin)), [(0x350, b"\x08" + bytes(7))])
                self.assertEqual(trip.due(), origin + 0.5)
                self.assertEqual(list(trip.frames(origin + 0.5))[0][1][0], 4)
                self.assertEqual(list(trip.frames(origin + 1)), [(0x350, bytes(8))])
                self.assertTrue(trip.finished)
                self.assertEqual(trip.length, 1)
                self.assertEqual(list(trip.frames(origin + 2)), [(0x350, bytes(8))])
            bsi.command("replay=off")
            self.assertIsNone(bsi.replay)

    def test_cockpit_log(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trip.log"
            path.write_text("0 tx 364 00\n1 rx 123 ab # simulation\n1.001 rx 123 cd\n")
            replay = Replay(path)
            self.assertEqual(list(replay.frames(0)), [(0x123, b"\xab")])
            self.assertEqual(list(replay.frames(0.005)), [])
            self.assertEqual(list(replay.frames(0.020)), [(0x123, b"\xcd")])
            with self.assertRaises(ValueError):
                Replay(path, speed=0)

    def _run_text_round_trip(self, tcp):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            cwd = os.getcwd()
            os.chdir(tmp_path)
            try:
                path = Path("can.sock")
                queue, capture = tmp_path / "queue", tmp_path / "capture"
                backend = Backend(queue=queue, tx_capture=capture)
                backend.listen_can(**({"port": 0} if tcp else {"path": path}))
                server = backend.text_server
                try:
                    with socket.socket(server.listener.family, socket.SOCK_STREAM) as peer:
                        peer.settimeout(1)
                        peer.connect(server.listener.getsockname())
                        backend.flush_can()
                        self.assertEqual(peer.recv(64), b"caps rx key\n")
                        client = next(iter(server.clients))

                        def send(data):
                            peer.sendall(data)
                            self.assertTrue(select.select([client], [], [], 1)[0])
                            backend.flush_can()

                        send(b"rx 123 a")
                        self.assertFalse(queue.exists())
                        send(b"b\nkey car down\nkey car up\nvuckey 05010000\nvuckey2 05020001\n")
                        self.assertEqual(peer.recv(64), b"rx 123 ab\n")
                        backend.key("vuckey2 05011b05")
                        packets = [bytes.fromhex(line) for line in queue.read_text().splitlines()]
                        self.assertEqual(rtp.decode_guest_tx_packet(packets[0])[1:], (0x123, b"\xab"))
                        self.assertEqual(
                            [rtp.decode(p)[1].hex() for p in packets[1:]],
                            ["05010200", "05010205", "05010000", "05020001", "05011b05"],
                        )
                        capture.write_text(rtp.format_queue_entry(packets[0]))
                        backend.flush_can()
                        self.assertEqual(peer.recv(64), b"tx 123 ab\n")
                        send(b"rx 800 00\n")
                        self.assertTrue(peer.recv(64).startswith(b"error"))
                finally:
                    backend.close()
                self.assertFalse(path.exists())
            finally:
                os.chdir(cwd)

    def test_text_round_trip_unix(self):
        self._run_text_round_trip(tcp=False)

    def test_text_round_trip_tcp(self):
        self._run_text_round_trip(tcp=True)

    def test_carplay_session_headless(self):
        with tempfile.TemporaryDirectory() as tmp:
            children = []
            now = [0.0]

            def spawn(command, **kwargs):
                child = Mock()
                child.poll.return_value = None
                children.append(child)
                kwargs["stdout"].write((command[2] + "\n").encode())
                return child

            session = CarPlaySession(tmp, spawn=spawn, clock=lambda: now[0])
            self.assertEqual(session.state, "absent")
            session.plug()
            self.assertEqual(session.state, "running")
            self.assertEqual(len(children), 2)
            self.assertIn("carplay_rtsp_client.py", (Path(tmp) / "rtsp.log").read_text())
            self.assertIn("host_probe.py", (Path(tmp) / "wireless.log").read_text())
            session.restart()
            self.assertEqual(session.state, "stopping")
            for child in children:
                child.terminate.assert_called_once()
                child.poll.return_value = -15
            session.poll()
            self.assertEqual(session.state, "running")
            self.assertEqual(len(children), 4)
            children[-2].poll.return_value = 0
            children[-1].poll.return_value = 3
            session.poll()
            self.assertEqual(session.state, "error")
            session.plug()
            session.unplug()
            for child in children:
                child.poll.return_value = 0
            session.poll()
            self.assertEqual(session.state, "absent")
            session.close()

    @unittest.skipUnless(HAS_PYSIDE6, "PySide6 not installed")
    def test_panel_and_logs(self):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        from carplay_panel import CarPlayPanel

        with tempfile.TemporaryDirectory() as tmp:
            app = QApplication.instance() or QApplication([])
            children = []

            def spawn(command, **kwargs):
                child = Mock()
                child.poll.return_value = None
                children.append(child)
                kwargs["stdout"].write((command[2] + "\n").encode())
                return child

            session = CarPlaySession(tmp, spawn=spawn)
            widget = CarPlayPanel(session)
            widget.show()
            app.processEvents()
            try:
                widget.plug.click()
                widget.refresh()
                self.assertEqual(session.state, "running")
                self.assertFalse(widget.plug.isEnabled())
                widget.logs.poll()
                self.assertIn("carplay_rtsp_client.py", widget.logs.text.toPlainText())
                self.assertIn("[Wireless]", widget.logs.text.toPlainText())
                widget.logs.combo.setCurrentIndex(2)
                self.assertNotIn("carplay_rtsp_client.py", widget.logs.text.toPlainText())
                self.assertIn("host_probe.py", widget.logs.text.toPlainText())
                widget.restart.click()
                self.assertEqual(session.state, "stopping")
                for child in children:
                    child.terminate.assert_called_once()
                    child.poll.return_value = -15
                widget.refresh()
                self.assertEqual(session.state, "running")
                self.assertEqual(len(children), 4)
                children[-2].poll.return_value = 0
                children[-1].poll.return_value = 3
                widget.refresh()
                self.assertEqual(session.state, "error")
                widget.plug.click()
                widget.refresh()
                widget.unplug.click()
                for child in children:
                    child.poll.return_value = 0
                widget.refresh()
                self.assertEqual(session.state, "absent")
            finally:
                widget.shutdown()
                widget.close()


if __name__ == "__main__":
    unittest.main()
