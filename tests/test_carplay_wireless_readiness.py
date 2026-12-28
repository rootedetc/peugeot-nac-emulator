import sys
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


if __name__ == "__main__":
    unittest.main()
