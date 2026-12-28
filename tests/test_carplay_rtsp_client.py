"""Unit tests for tools/carplay_rtsp_client.py using a loopback fake RTSP server."""

from __future__ import annotations

import json
import plistlib
import socket
import subprocess
import sys
import threading
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "tools"))

import carplay_rtsp_client as rtsp  # noqa: E402


class _FakeRtspServer:
    """Minimal single-threaded loopback fake RTSP/1.0 server."""

    def __init__(self, handler):
        self._handler = handler
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(8)
        self._sock.settimeout(0.2)
        self.host, self.port = self._sock.getsockname()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._serve, daemon=True)

    def __enter__(self):
        self._thread.start()
        return self

    def __exit__(self, exc_type, exc, tb):
        self._stop.set()
        self._thread.join(timeout=2.0)
        self._sock.close()

    def _serve(self):
        while not self._stop.is_set():
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                conn.settimeout(1.0)
                try:
                    data = conn.recv(4096)
                except OSError:
                    continue
                if not data:
                    continue
                resp = self._handler(data)
                if resp:
                    try:
                        conn.sendall(resp)
                    except OSError:
                        pass


def _make_response(status: str, body: bytes = b"", content_type: str = "text/plain", cseq: str = "1") -> bytes:
    headers = [f"RTSP/1.0 {status}", f"CSeq: {cseq}"]
    if body:
        headers.append(f"Content-Type: {content_type}")
        headers.append(f"Content-Length: {len(body)}")
    return ("\r\n".join(headers) + "\r\n\r\n").encode("ascii") + body


def _parse_cseq(req: bytes) -> str:
    for line in req.decode("ascii", errors="ignore").split("\r\n"):
        if line.lower().startswith("cseq:"):
            return line.split(":", 1)[1].strip()
    return "1"


def _unused_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class CarPlayRtspClientTests(unittest.TestCase):
    def test_request_builder_methods(self):
        for method in ("OPTIONS", "GET", "SETUP", "RECORD", "TEARDOWN"):
            raw = rtsp.build_rtsp_request(method, "/info", 3, content_type="text/parameters", body=b"abc")
            self.assertTrue(raw.startswith(f"{method} /info RTSP/1.0\r\n".encode("ascii")))
            self.assertIn(b"CSeq: 3\r\n", raw)
            self.assertIn(b"Content-Length: 3\r\n", raw)
            self.assertIn(b"Content-Type: text/parameters\r\n", raw)
            self.assertTrue(raw.endswith(b"\r\n\r\nabc"))

    def test_probe_200_ok_options_and_info_bplist(self):
        info_payload = plistlib.dumps({"deviceID": "00:11:22:33:44:55", "features": 0}, fmt=plistlib.FMT_BINARY)

        def handler(req: bytes) -> bytes:
            cseq = _parse_cseq(req)
            if req.startswith(b"OPTIONS "):
                return _make_response("200 OK", cseq=cseq)
            if req.startswith(b"GET /info "):
                return _make_response("200 OK", body=info_payload, content_type="application/x-apple-binary-plist", cseq=cseq)
            return _make_response("404 Not Found", cseq=cseq)

        with _FakeRtspServer(handler) as srv:
            res = rtsp.probe_rtsp(srv.host, srv.port, timeout=2.0)

        self.assertEqual(res["rtsp_handshake"], "pass")
        self.assertEqual(res["milestones"]["rtsp_handshake"], "pass")
        self.assertFalse(res["vehicle_tested"])
        self.assertFalse(res["installable"])
        self.assertFalse(res["real_iphone_verified"])
        self.assertEqual(res["steps"][1]["body_kind"], "bplist")

    def test_probe_403_and_404_inconclusive(self):
        for code in ("403 Forbidden", "404 Not Found"):
            with self.subTest(code=code):
                def handler(req: bytes, status=code) -> bytes:
                    return _make_response(status, cseq=_parse_cseq(req))

                with _FakeRtspServer(handler) as srv:
                    res = rtsp.probe_rtsp(srv.host, srv.port, timeout=2.0)

                self.assertEqual(res["rtsp_handshake"], "inconclusive")
                self.assertFalse(res["vehicle_tested"])
                self.assertFalse(res["installable"])
                self.assertFalse(res["real_iphone_verified"])

    def test_probe_malformed_response(self):
        def handler(_req: bytes) -> bytes:
            return b"NOT-RTSP garbage without terminator"

        with _FakeRtspServer(handler) as srv:
            res = rtsp.probe_rtsp(srv.host, srv.port, timeout=2.0)

        self.assertEqual(res["rtsp_handshake"], "inconclusive")
        self.assertTrue(any("malformed" in w.lower() for w in res["warnings"]))

    def test_probe_connection_refused_absent(self):
        port = _unused_port()
        res = rtsp.probe_rtsp("127.0.0.1", port, timeout=1.0)
        self.assertEqual(res["rtsp_handshake"], "absent")
        self.assertEqual(res["milestones"]["rtsp_handshake"], "absent")
        self.assertFalse(res["vehicle_tested"])
        self.assertFalse(res["installable"])
        self.assertFalse(res["real_iphone_verified"])

    def test_cli_json_output(self):
        def handler(req: bytes) -> bytes:
            cseq = _parse_cseq(req)
            return _make_response("200 OK", body=b"ok", content_type="text/plain", cseq=cseq)

        with _FakeRtspServer(handler) as srv:
            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "tools" / "carplay_rtsp_client.py"),
                    "--host",
                    srv.host,
                    "--port",
                    str(srv.port),
                    "--timeout",
                    "2.0",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["rtsp_handshake"], "pass")
        self.assertFalse(payload["vehicle_tested"])
        self.assertFalse(payload["installable"])
        self.assertFalse(payload["real_iphone_verified"])


if __name__ == "__main__":
    unittest.main()
