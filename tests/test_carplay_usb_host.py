#!/usr/bin/env python3
"""Unit tests for tools/carplay_usb_host.py using an in-process fake NUDC v1 server."""

from __future__ import annotations

import json
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools import carplay_iap2_wire as iap2_wire
from tools import carplay_milestone_check as milestone_check
from tools import carplay_usb_host as usb_host


def _build_string_desc(text: str) -> bytes:
    encoded = text.encode("utf-16-le")
    return struct.pack("<BB", 2 + len(encoded), 0x03) + encoded


def _build_composite_config_desc() -> bytes:
    # Interface 0: CDC-NCM (class 0x02, subclass 0x0d, 1 interrupt IN EP)
    iface_ncm = struct.pack("<BBBBBBBBB", 9, 4, 0, 0, 1, 0x02, 0x0D, 0x00, 0)
    ep_ncm_int = struct.pack("<BBBBHB", 7, 5, 0x81, 0x03, 16, 9)
    # Interface 1: FunctionFS / vendor-specific iAP2 (class 0xff, bulk IN 0x82, bulk OUT 0x03)
    iface_iap2 = struct.pack("<BBBBBBBBB", 9, 4, 1, 0, 2, 0xFF, 0xF0, 0x00, 0)
    ep_iap2_in = struct.pack("<BBBBHB", 7, 5, 0x82, 0x02, 512, 0)
    ep_iap2_out = struct.pack("<BBBBHB", 7, 5, 0x03, 0x02, 512, 0)
    body = iface_ncm + ep_ncm_int + iface_iap2 + ep_iap2_in + ep_iap2_out
    total_len = 9 + len(body)
    cfg = struct.pack("<BBHBBBBB", 9, 2, total_len, 2, 1, 0, 0xC0, 50)
    return cfg + body


def _build_device_desc() -> bytes:
    return struct.pack(
        "<BBHBBBBHHHBBBB",
        18,      # bLength
        1,       # bDescriptorType (DEVICE)
        0x0200,  # bcdUSB
        0xEF,    # bDeviceClass (Misc)
        0x02,    # bDeviceSubClass
        0x01,    # bDeviceProtocol
        64,      # bMaxPacketSize0
        0x1D6B,  # idVendor (Linux Foundation)
        0x0104,  # idProduct (Multifunction Composite Gadget)
        0x0100,  # bcdDevice
        1,       # iManufacturer
        2,       # iProduct
        3,       # iSerialNumber
        1,       # bNumConfigurations
    )


class FakeNudcServer:
    """Minimal in-process NUDC v1 server simulating a ChipIdea UDC."""

    def __init__(
        self,
        sock_path: Path,
        *,
        detached_on_reset: bool = False,
        stall_strings: bool = False,
        reply_iap2_ack: bool = True,
        ready_after_pings: int = 2,
    ) -> None:
        self.sock_path = sock_path
        self.detached_on_reset = detached_on_reset
        self.stall_strings = stall_strings
        self.reply_iap2_ack = reply_iap2_ack
        self.ready_after_pings = ready_after_pings
        self.ping_count = 0
        self.address = 0
        self.configuration = 0
        self.last_setup: tuple[int, int, int, int, int] = (0, 0, 0, 0, 0)
        self.received_bulk_out: list[bytes] = []
        self._stop = threading.Event()
        self._srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self._srv.bind(str(sock_path))
        self._srv.listen(1)
        self._srv.settimeout(0.2)
        self._thread = threading.Thread(target=self._serve, daemon=True)

        self.dev_desc = _build_device_desc()
        self.cfg_desc = _build_composite_config_desc()
        self.strings = {
            0: struct.pack("<BBH", 4, 0x03, 0x0409),
            1: _build_string_desc("NAC-Test"),
            2: _build_string_desc("NCM+iAP2"),
            3: _build_string_desc("0001"),
        }

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=2.0)
        try:
            self._srv.close()
        except OSError:
            pass
        if self.sock_path.exists():
            try:
                self.sock_path.unlink()
            except OSError:
                pass

    def _recv_exact(self, conn: socket.socket, n: int) -> bytes | None:
        buf = bytearray()
        while len(buf) < n:
            chunk = conn.recv(n - len(buf))
            if not chunk:
                return None
            buf.extend(chunk)
        return bytes(buf)

    def _send(self, conn: socket.socket, msg_type: int, ep: int, payload: bytes) -> None:
        conn.sendall(usb_host.NUDC_HEADER.pack(usb_host.NUDC_MAGIC, msg_type, ep, len(payload)) + payload)

    def _serve(self) -> None:
        while not self._stop.is_set():
            try:
                conn, _ = self._srv.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                conn.settimeout(1.0)
                while not self._stop.is_set():
                    try:
                        hdr = self._recv_exact(conn, usb_host.NUDC_HEADER.size)
                    except (socket.timeout, OSError):
                        break
                    if hdr is None:
                        break
                    magic, mtype, ep, length = usb_host.NUDC_HEADER.unpack(hdr)
                    if magic != usb_host.NUDC_MAGIC:
                        break
                    payload = self._recv_exact(conn, length) if length else b""
                    if payload is None:
                        break
                    self._handle(conn, mtype, ep, payload)

    def _handle(self, conn: socket.socket, mtype: int, ep: int, payload: bytes) -> None:
        if mtype == usb_host.NUDC_PING:
            self.ping_count += 1
            if self.ping_count >= self.ready_after_pings:
                self._send(conn, usb_host.NUDC_STATE, 0, usb_host.NUDC_STATE_BODY.pack(1, 2))
            else:
                self._send(conn, usb_host.NUDC_STATE, 0, usb_host.NUDC_STATE_BODY.pack(0, 0))
            return

        if mtype == usb_host.NUDC_RESET:
            status = usb_host.NUDC_STATUS_ENODEV if self.detached_on_reset else 0
            self._send(conn, usb_host.NUDC_XFER_DONE, 0, usb_host.NUDC_I32.pack(status))
            return

        if mtype == usb_host.NUDC_SETUP:
            self.last_setup = struct.unpack("<BBHHH", payload)
            bm, req, val, _idx, _wlen = self.last_setup
            if bm == 0x00 and req == usb_host.USB_REQ_SET_ADDRESS:
                self.address = val
            elif bm == 0x00 and req == usb_host.USB_REQ_SET_CONFIGURATION:
                self.configuration = val
            self._send(conn, usb_host.NUDC_XFER_DONE, 0, usb_host.NUDC_I32.pack(0))
            return

        if mtype == usb_host.NUDC_XFER_OUT:
            if ep != 0 and payload:
                self.received_bulk_out.append(payload)
            self._send(conn, usb_host.NUDC_XFER_DONE, ep, usb_host.NUDC_I32.pack(0))
            return

        if mtype == usb_host.NUDC_XFER_IN:
            (max_len,) = usb_host.NUDC_U32.unpack(payload)
            if ep == 0x80:
                bm, req, val, _idx, _wlen = self.last_setup
                if bm == 0x80 and req == usb_host.USB_REQ_GET_DESCRIPTOR:
                    dtype = (val >> 8) & 0xFF
                    didx = val & 0xFF
                    if dtype == usb_host.USB_DESC_DEVICE:
                        self._send(conn, usb_host.NUDC_DATA_IN, 0x80, self.dev_desc[:max_len])
                        return
                    if dtype == usb_host.USB_DESC_CONFIGURATION:
                        self._send(conn, usb_host.NUDC_DATA_IN, 0x80, self.cfg_desc[:max_len])
                        return
                    if dtype == usb_host.USB_DESC_STRING:
                        if self.stall_strings:
                            self._send(conn, usb_host.NUDC_XFER_DONE, 0x80, usb_host.NUDC_I32.pack(usb_host.NUDC_STATUS_EPIPE))
                            return
                        data = self.strings.get(didx, b"")
                        self._send(conn, usb_host.NUDC_DATA_IN, 0x80, data[:max_len])
                        return
                self._send(conn, usb_host.NUDC_DATA_IN, 0x80, b"")
                return

            if ep == 0x82 and self.reply_iap2_ack:
                ack = iap2_wire.Packet(iap2_wire.Flag.SYN | iap2_wire.Flag.ACK, seq=0, ack=0).encode()
                self._send(conn, usb_host.NUDC_DATA_IN, 0x82, ack[:max_len])
                return

            self._send(conn, usb_host.NUDC_XFER_DONE, ep, usb_host.NUDC_I32.pack(usb_host.NUDC_STATUS_EPIPE))


class TestCarplayUsbHost(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.sock_path = Path(self._tmpdir.name) / "nudc.sock"

    def tearDown(self) -> None:
        self._tmpdir.cleanup()

    def test_enumerate_composite_and_iap2_probe(self) -> None:
        srv = FakeNudcServer(self.sock_path, ready_after_pings=2, reply_iap2_ack=True)
        srv.start()
        try:
            with patch.object(usb_host.time, "sleep") as pause:
                report = usb_host.enumerate_guest(self.sock_path, timeout=2.0, wait_ready=2.0,
                                                  iap2_probe=True, hold_configured=10)
                pause.assert_any_call(0.010)
                pause.assert_called_with(10)
        finally:
            srv.stop()

        self.assertTrue(report["ok"], report.get("error"))
        self.assertEqual(srv.address, 1)
        self.assertEqual(srv.configuration, 1)
        self.assertEqual(report["device"]["idVendor"], "0x1d6b")
        self.assertEqual(report["device"]["idProduct"], "0x0104")
        self.assertTrue(report["ncm_detected"])
        self.assertIsNotNone(report["iap2_endpoints"])
        self.assertEqual(report["iap2_endpoints"]["in_addr"], "0x82")
        self.assertEqual(report["iap2_endpoints"]["out_addr"], "0x03")
        self.assertEqual(report["strings"]["manufacturer"], "NAC-Test")
        self.assertEqual(report["strings"]["product"], "NCM+iAP2")
        self.assertTrue(report["iap2_probe"]["sent"])
        self.assertTrue(report["iap2_probe"]["reply_received"])
        self.assertEqual(report["milestones"]["ncm_gadget"], "pass")
        self.assertEqual(report["milestones"]["iap2_transport"], "pass")
        self.assertFalse(report["vehicle_tested"])
        self.assertFalse(report["installable"])
        self.assertFalse(report["real_iphone_verified"])

        # Confirm compatibility with carplay_milestone_check.verify_session
        verified = milestone_check.verify_session(bundle=report)
        self.assertEqual(verified["milestones"]["ncm_gadget"], "pass")
        self.assertEqual(verified["milestones"]["iap2_transport"], "pass")
        self.assertFalse(verified["vehicle_tested"])
        self.assertFalse(verified["installable"])

    def test_strings_stall_does_not_fail_enumeration(self) -> None:
        srv = FakeNudcServer(self.sock_path, stall_strings=True, ready_after_pings=1)
        srv.start()
        try:
            report = usb_host.enumerate_guest(self.sock_path, timeout=2.0, wait_ready=2.0)
        finally:
            srv.stop()

        self.assertTrue(report["ok"])
        self.assertEqual(report["strings"], {})
        self.assertTrue(report["ncm_detected"])

    def test_detached_on_reset(self) -> None:
        srv = FakeNudcServer(self.sock_path, detached_on_reset=True, ready_after_pings=1)
        srv.start()
        try:
            report = usb_host.enumerate_guest(self.sock_path, timeout=2.0, wait_ready=2.0)
        finally:
            srv.stop()

        self.assertFalse(report["ok"])
        self.assertIn("detached", report["error"])
        self.assertFalse(report["vehicle_tested"])
        self.assertFalse(report["installable"])

    def test_cli_json_output(self) -> None:
        srv = FakeNudcServer(self.sock_path, ready_after_pings=1)
        srv.start()
        try:
            out_path = Path(self._tmpdir.name) / "report.json"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "tools" / "carplay_usb_host.py"),
                    "--sock",
                    str(self.sock_path),
                    "--json",
                    "--out",
                    str(out_path),
                    "--iap2-probe",
                ],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        finally:
            srv.stop()

        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertTrue(data["ok"])
        self.assertTrue(out_path.exists())
        self.assertEqual(json.loads(out_path.read_text(encoding="utf-8")), data)
        self.assertFalse(data["vehicle_tested"])
        self.assertFalse(data["installable"])


if __name__ == "__main__":
    unittest.main()
