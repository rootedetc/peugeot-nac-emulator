import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HARNESS = Path(__file__).resolve().parents[1] / "tools" / "carplay-wireless-harness"
sys.path.insert(0, str(HARNESS))

import readiness  # noqa: E402


class CarPlayWirelessReadinessTests(unittest.TestCase):
    def test_inconclusive_when_empty(self):
        summary = readiness.summarize_readiness([])
        self.assertEqual(summary["verdict"], "inconclusive")
        self.assertFalse(summary["vehicle_tested"])
        self.assertFalse(summary["installable"])
        self.assertFalse(summary["real_iphone"])

    def test_inconclusive_when_capture_failed(self):
        markers = [
            "CWH CAPTURE_STATUS state=failed rc=2",
            "CWH DONE",
        ]
        summary = readiness.summarize_readiness(markers)
        self.assertEqual(summary["verdict"], "inconclusive")

    def test_inconclusive_when_udp_deaf_without_guest_sock_dump(self):
        probe = (
            "[mDNS] _carplay-ctrl._tcp.local. -> no answer (timeout or refused)\n"
            "RESULT {\"found\": false, \"ports\": [], \"reachability\": \"udp-deaf\"}\n"
        )
        summary = readiness.summarize_readiness(["CWH DONE"], probe)
        self.assertEqual(summary["verdict"], "inconclusive")

    def test_absent_when_guest_complete_but_no_discovery(self):
        markers = [
            "CWH MDNS_MEMBERSHIP_BEGIN",
            "eth0 FB0000E0 1 0:00000000 0",
            "CWH MDNS_MEMBERSHIP_END",
            "CWH SOCK_BEGIN",
            "udp 14E9 state=07",
            "CWH SOCK_END",
            "CWH DONE",
        ]
        summary = readiness.summarize_readiness(markers)
        self.assertEqual(summary["verdict"], "absent")
        self.assertTrue(summary["mdns"]["ipv4_multicast"])
        self.assertFalse(summary["mdns"]["ipv6_multicast"])
        self.assertTrue(summary["listeners"]["has_mdns_udp_5353"])
        self.assertFalse(summary["listeners"]["has_airplay_tcp"])

    def test_pass_when_service_and_rtsp_observed(self):
        markers = [
            "CWH MDNS_MEMBERSHIP_BEGIN",
            "eth0 FB0000E0 1 0:00000000 0",
            "eth0 ff02::fb",
            "CWH MDNS_MEMBERSHIP_END",
            "CWH SOCK_BEGIN",
            "udp 14E9 state=07",
            "tcp 1B58 state=0A",
            "CWH SOCK_END",
            "CWH DONE",
        ]
        probe = (
            "[mDNS] _carplay-ctrl._tcp.local. -> 1 record(s) via 10.0.2.15:5353\n"
            "    PTR _carplay-ctrl._tcp.local. -> CarPlay._carplay-ctrl._tcp.local.\n"
            "    SRV CarPlay._carplay-ctrl._tcp.local. -> nac.local. port=7000\n"
            "[TCP] 10.0.2.15:7000 -> open\n"
            "[RTSP] 10.0.2.15:7000 GET /info ->\n"
            "    RTSP/1.0 200 OK\n"
            "RESULT {\"found\": true, \"ports\": [7000], \"reachability\": \"answered\"}\n"
        )
        summary = readiness.summarize_readiness(markers, probe)
        self.assertEqual(summary["verdict"], "pass")
        self.assertTrue(summary["mdns"]["ipv4_multicast"])
        self.assertTrue(summary["mdns"]["ipv6_multicast"])
        self.assertTrue(summary["mdns"]["services_seen"]["_carplay-ctrl._tcp"])
        self.assertTrue(summary["listeners"]["has_airplay_tcp"])
        self.assertTrue(summary["rtsp"]["responded"])
        self.assertEqual(summary["rtsp"]["info_status"], "RTSP/1.0 200 OK")

    def test_cli_json_and_strict_exit_codes_from_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mdns = root / "mdns.txt"
            listeners = root / "listeners.txt"
            probe = root / "probe.txt"
            mdns.write_text("CWH MDNS_MEMBERSHIP_BEGIN\neth0 FB0000E0 1\nCWH DONE\n")
            listeners.write_text("udp 14E9 state=07\ntcp 1B58 state=0A\n")
            probe.write_text(
                "[mDNS] _carplay-ctrl._tcp.local. -> 1 record(s)\n"
                "[RTSP] 10.0.2.15:7000 GET /info ->\n"
                "    RTSP/1.0 200 OK\n"
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = readiness.main([
                    "--mdns", str(mdns),
                    "--listeners", str(listeners),
                    "--probe", str(probe),
                    "--json", "--strict",
                ])
            self.assertEqual(rc, 0)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["verdict"], "pass")
            self.assertTrue(payload["listeners"]["has_airplay_tcp"])

            # Absent case: non-strict exits 0, strict exits 1
            probe_empty = root / "probe_empty.txt"
            probe_empty.write_text(
                "[mDNS] _carplay-ctrl._tcp.local. -> no answer\n"
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = readiness.main([
                    "--mdns", str(mdns),
                    "--listeners", str(listeners),
                    "--probe", str(probe_empty),
                ])
            self.assertEqual(rc, 0)
            self.assertIn("verdict: absent", buf.getvalue())

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = readiness.main([
                    "--mdns", str(mdns),
                    "--listeners", str(listeners),
                    "--probe", str(probe_empty),
                    "--json", "--strict",
                ])
            self.assertEqual(rc, 1)
            self.assertEqual(json.loads(buf.getvalue())["verdict"], "absent")

    def test_cli_stdin_input(self):
        data = (
            "CWH MDNS_MEMBERSHIP_BEGIN\n"
            "eth0 FB0000E0 1\n"
            "CWH SOCK_BEGIN\n"
            "udp 14E9 state=07\n"
            "CWH SOCK_END\n"
            "CWH DONE\n"
        )
        buf = io.StringIO()
        old_stdin = sys.stdin
        try:
            sys.stdin = io.StringIO(data)
            with contextlib.redirect_stdout(buf):
                rc = readiness.main(["--markers", "-", "--json", "--strict"])
        finally:
            sys.stdin = old_stdin
        self.assertEqual(rc, 1)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["verdict"], "absent")
        self.assertFalse(payload["vehicle_tested"])


if __name__ == "__main__":
    unittest.main()
