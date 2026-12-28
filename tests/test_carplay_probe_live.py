#!/usr/bin/env python3
"""Offline unit tests for tools/carplay-wireless-harness/probe_live.py."""
from __future__ import annotations

import importlib.util
import socket
import struct
import sys
import threading
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[1]
HARNESS_DIR = REPO_ROOT / "tools" / "carplay-wireless-harness"
TOOLS_DIR = REPO_ROOT / "tools"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


probe_live = _load_module("carplay_probe_live", HARNESS_DIR / "probe_live.py")
readiness = _load_module("carplay_readiness", HARNESS_DIR / "readiness.py")
milestone_check = _load_module("carplay_milestone_check", TOOLS_DIR / "carplay_milestone_check.py")


def _build_fake_ptr_response(qname: str, target_name: str, srv_target: str, port: int, ip: str) -> bytes:
    header = struct.pack(">HHHHHH", 0, 0x8400, 1, 1, 0, 2)
    q_wire = probe_live.encode_dns_name(qname)
    question = q_wire + struct.pack(">HH", probe_live.DNS_TYPE_PTR, probe_live.DNS_CLASS_IN)

    # PTR answer using compression pointer to question name at offset 12
    t_wire = probe_live.encode_dns_name(target_name)
    ptr_rr = b"\xc0\x0c" + struct.pack(">HHIH", probe_live.DNS_TYPE_PTR, 1, 120, len(t_wire)) + t_wire

    # SRV additional record
    srv_host_wire = probe_live.encode_dns_name(srv_target)
    srv_rdata = struct.pack(">HHH", 0, 0, port) + srv_host_wire
    srv_rr = t_wire + struct.pack(">HHIH", probe_live.DNS_TYPE_SRV, 1, 120, len(srv_rdata)) + srv_rdata

    # A additional record
    ip_bytes = socket.inet_aton(ip)
    a_rr = srv_host_wire + struct.pack(">HHIH", probe_live.DNS_TYPE_A, 1, 120, len(ip_bytes)) + ip_bytes

    return header + question + ptr_rr + srv_rr + a_rr


class _LoopbackRtspServer:
    def __init__(self) -> None:
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(4)
        self.port = self._sock.getsockname()[1]
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._serve, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        try:
            with socket.create_connection(("127.0.0.1", self.port), timeout=0.5):
                pass
        except OSError:
            pass
        self._sock.close()
        self._thread.join(timeout=1.0)

    def _serve(self) -> None:
        self._sock.settimeout(0.2)
        while not self._stop.is_set():
            try:
                conn, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            with conn:
                conn.settimeout(0.5)
                try:
                    data = conn.recv(1024)
                except OSError:
                    continue
                if data.startswith(b"GET /info RTSP/1.0"):
                    conn.sendall(
                        b"RTSP/1.0 200 OK\r\n"
                        b"CSeq: 1\r\n"
                        b"Content-Length: 0\r\n\r\n"
                    )


class TestDnsCodec(unittest.TestCase):
    def test_encode_decode_name_roundtrip(self) -> None:
        wire = probe_live.encode_dns_name("_carplay-ctrl._tcp.local")
        decoded, end = probe_live.decode_dns_name(wire, 0)
        self.assertEqual(decoded, "_carplay-ctrl._tcp.local")
        self.assertEqual(end, len(wire))

    def test_build_query_and_parse_response(self) -> None:
        pkt = probe_live.build_mdns_ptr_query("_airplay._tcp.local", unicast_response=True)
        parsed_q = probe_live.parse_mdns_response(pkt)
        self.assertEqual(len(parsed_q["questions"]), 1)
        self.assertEqual(parsed_q["questions"][0]["name"], "_airplay._tcp.local")
        self.assertEqual(parsed_q["questions"][0]["type"], probe_live.DNS_TYPE_PTR)

        resp = _build_fake_ptr_response(
            "_airplay._tcp.local",
            "NAC-CarPlay._airplay._tcp.local",
            "nac.local",
            7000,
            "10.0.2.15",
        )
        parsed = probe_live.parse_mdns_response(resp)
        types = {r["type"] for r in parsed["records"]}
        self.assertEqual(types, {"PTR", "SRV", "A"})
        srv = next(r for r in parsed["records"] if r["type"] == "SRV")
        self.assertEqual(srv["port"], 7000)
        self.assertEqual(srv["target"], "nac.local")


class TestProbeLiveLoopback(unittest.TestCase):
    def test_tcp_and_rtsp_loopback(self) -> None:
        srv = _LoopbackRtspServer()
        srv.start()
        try:
            res = probe_live.run_probe(
                host="127.0.0.1",
                ports=(srv.port,),
                tcp_timeout=1.0,
                rtsp=True,
                skip_mdns=True,
            )
        finally:
            srv.stop()

        self.assertEqual(res["tcp_ports"], [{"port": srv.port, "open": True, "error": None}])
        self.assertTrue(res["rtsp"]["responded"])
        self.assertEqual(res["rtsp"]["info_status"], "RTSP/1.0 200 OK")
        self.assertEqual(res["milestones"]["rtsp_handshake"], "pass")
        self.assertFalse(res["vehicle_tested"])
        self.assertFalse(res["installable"])
        self.assertFalse(res["real_iphone"])

        # Verify readiness.py can parse probe_text
        rtsp_ev = readiness.parse_rtsp_evidence(res["probe_text"])
        self.assertTrue(rtsp_ev["probed"])
        self.assertTrue(rtsp_ev["responded"])
        self.assertIn(srv.port, rtsp_ev["tcp_open_ports"])

        # Verify carplay_milestone_check.py can consume the JSON bundle
        verified = milestone_check.verify_session(bundle=res)
        self.assertEqual(verified["milestones"]["rtsp_handshake"], "pass")
        self.assertFalse(verified["vehicle_tested"])
        self.assertFalse(verified["installable"])
        self.assertFalse(verified["real_iphone_verified"])


class TestProbeLiveErrors(unittest.TestCase):
    def test_multicast_permission_error_is_inconclusive(self) -> None:
        def _deny_socket(*_args, **_kwargs):
            raise PermissionError("operation not permitted")

        with mock.patch.object(probe_live.socket, "socket", side_effect=_deny_socket):
            res = probe_live.run_probe(host=None, mdns_timeout=0.05)

        self.assertEqual(res["verdict"], "inconclusive")
        self.assertFalse(res["mdns"]["ipv4_multicast"])
        self.assertFalse(res["mdns"]["ipv6_multicast"])
        self.assertEqual(res["milestones"]["mdns_discovery"], "inconclusive")
        self.assertTrue(res["mdns"]["errors"])
        self.assertFalse(res["vehicle_tested"])
        self.assertFalse(res["installable"])
        self.assertFalse(res["real_iphone"])


if __name__ == "__main__":
    unittest.main()
