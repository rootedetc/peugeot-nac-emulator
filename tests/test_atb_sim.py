"""Offline tests for the clean-room TelematicBoxManagerSvc (ATB) helpers."""

import random
import unittest

from tools.protocols import atb_sim


class TopicSchemaTests(unittest.TestCase):
    def test_mqtt_topic_schema(self):
        self.assertEqual(
            atb_sim.TOPICS,
            {
                "location": "atb/location",
                "telco_status": "atb/telco/status",
                "state": "atb/state",
                "hmi_req": "atb/hmi_req",
                "btel_sms": "atb/btel_sms",
                "telco_con_req": "btel/telco/con_req",
                "hmi_ack": "btel/hmi_ack",
            },
        )
        self.assertIs(atb_sim.MQTT_TOPICS, atb_sim.TOPICS)
        self.assertIs(atb_sim.TOPIC_SCHEMA, atb_sim.TOPICS)
        self.assertEqual(set(atb_sim.ALL_TOPICS), set(atb_sim.TOPICS.values()))
        self.assertEqual(atb_sim.TOPIC_LOCATION, "atb/location")
        self.assertEqual(atb_sim.TOPIC_TELCO_STATUS, "atb/telco/status")
        self.assertEqual(atb_sim.TOPIC_STATE, "atb/state")
        self.assertEqual(atb_sim.TOPIC_HMI_REQ, "atb/hmi_req")
        self.assertEqual(atb_sim.TOPIC_BTEL_SMS, "atb/btel_sms")
        self.assertEqual(atb_sim.TOPIC_TELCO_CON_REQ, "btel/telco/con_req")
        self.assertEqual(atb_sim.TOPIC_HMI_ACK, "btel/hmi_ack")


class SignalBarsTests(unittest.TestCase):
    def test_threshold_boundaries(self):
        expected = {
            0: 0,
            1: 1, 25: 1,
            26: 2, 50: 2,
            51: 3, 75: 3,
            76: 4, 100: 4,
        }
        for percent, bars in expected.items():
            with self.subTest(percent=percent):
                self.assertEqual(atb_sim.signal_bars(percent), bars)
                self.assertEqual(atb_sim.signal_bars_from_percent(percent), bars)
        for percent in range(101):
            bars = atb_sim.signal_bars(percent)
            self.assertGreaterEqual(bars, 0)
            self.assertLessEqual(bars, 4)
            if percent:
                self.assertGreaterEqual(bars, 1)

    def test_invalid_inputs_rejected(self):
        for bad in (-1, 101):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    atb_sim.signal_bars(bad)
        for bad in (True, False, 12.5, "50", None):
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    atb_sim.signal_bars(bad)


class MacHelperTests(unittest.TestCase):
    def test_generated_mac_is_unicast_and_locally_administered(self):
        for seed in range(20):
            mac = atb_sim.generate_usb0_mac(random.Random(seed))
            with self.subTest(seed=seed, mac=mac):
                self.assertEqual(atb_sim.validate_usb0_mac(mac), mac)
                self.assertTrue(atb_sim.is_valid_usb0_mac(mac))
                self.assertTrue(atb_sim.is_locally_administered_mac(mac))
                first = int(mac[:2], 16)
                self.assertEqual(first & 0x01, 0)
                self.assertEqual(first & 0x02, 0x02)
                self.assertEqual(len(mac.split(":")), 6)

    def test_generation_without_rng_is_valid(self):
        mac = atb_sim.generate_usb0_mac()
        self.assertTrue(atb_sim.is_valid_usb0_mac(mac))

    def test_validation_normalizes_and_rejects_unsuitable_macs(self):
        self.assertEqual(
            atb_sim.validate_usb0_mac("02:AB:CD:EF:01:23"), "02:ab:cd:ef:01:23")
        # Unicast but globally administered (bit 1 clear).
        self.assertFalse(atb_sim.is_valid_usb0_mac("00:11:22:33:44:55"))
        # Locally administered but multicast (bit 0 set).
        self.assertFalse(atb_sim.is_valid_usb0_mac("03:11:22:33:44:55"))
        for bad in ("02:11:22:33:44", "02-11-22-33-44-55", "zz:11:22:33:44:55",
                    "02:11:22:33:44:55:66", "", None, 123):
            with self.subTest(bad=bad):
                self.assertFalse(atb_sim.is_valid_usb0_mac(bad))
                self.assertFalse(atb_sim.is_locally_administered_mac(bad))
                with self.assertRaises(ValueError):
                    atb_sim.validate_usb0_mac(bad)


class DhcpConfigTests(unittest.TestCase):
    def test_default_config_serves_192_168_193_pair(self):
        config = atb_sim.build_dhcp_config()
        self.assertIn("interface=usb0\n", config)
        self.assertIn(
            "dhcp-range=192.168.193.2,192.168.193.2,255.255.255.0,12h\n",
            config)
        self.assertIn("dhcp-option=option:router,192.168.193.1\n", config)
        self.assertIn("dhcp-option=option:dns-server,192.168.193.1\n", config)
        self.assertTrue(config.endswith("\n"))

    def test_overrides_and_validation(self):
        config = atb_sim.build_dhcp_config(
            interface="usb1", server_ip="192.168.193.2",
            client_ip="192.168.193.1", lease_time="1h")
        self.assertIn("interface=usb1\n", config)
        self.assertIn(
            "dhcp-range=192.168.193.1,192.168.193.1,255.255.255.0,1h\n",
            config)
        for kwargs in (
            {"interface": ""},
            {"interface": "usb0\nrest"},
            {"server_ip": "not-an-ip"},
            {"client_ip": "192.168.194.2"},
            {"client_ip": "192.168.193.1"},
            {"client_ip": "192.168.193.0"},
            {"client_ip": "192.168.193.255"},
            {"lease_time": " "},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    atb_sim.build_dhcp_config(**kwargs)


class UsbProductIdTests(unittest.TestCase):
    def test_reference_table_has_expected_ids(self):
        self.assertEqual(set(atb_sim.USB_PRODUCT_IDS),
                         {"0201", "0102", "0103", "ffff"})
        for pid in ("0201", "0102", "0103", "ffff"):
            self.assertTrue(atb_sim.is_known_usb_product_id(pid))
            self.assertTrue(atb_sim.is_known_usb_product_id(pid.upper()))
            self.assertTrue(atb_sim.is_known_usb_product_id(f"0x{pid}"))

    def test_normalization_and_unknown_ids(self):
        self.assertEqual(atb_sim.normalize_usb_product_id(0x0201), "0201")
        self.assertEqual(atb_sim.normalize_usb_product_id("201"), "0201")
        self.assertEqual(atb_sim.normalize_usb_product_id("FFFF"), "ffff")
        for unknown in ("0000", "1234"):
            self.assertFalse(atb_sim.is_known_usb_product_id(unknown))
        for bad in (-1, 0x10000, "xyz", "0x10000", "", True, None):
            with self.subTest(bad=bad):
                self.assertFalse(atb_sim.is_known_usb_product_id(bad))
                if bad in (-1, 0x10000, "xyz", "0x10000"):
                    with self.assertRaises(ValueError):
                        atb_sim.normalize_usb_product_id(bad)


if __name__ == "__main__":
    unittest.main()
