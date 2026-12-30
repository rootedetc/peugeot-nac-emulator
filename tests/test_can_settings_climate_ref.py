#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline CAN settings/climate reference checks.

Compares the Wave 2 offline reference assumptions (nactwin v0.2.2, MIT)
against the Wave 4 ``cockpit/can-table.txt`` signal map and BSI climate state.
No guest, QEMU boot or network is involved.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from cockpit import signals
from cockpit.car import bsi, vehicle

TABLE = signals.load()

# Wave 2 reference layouts: absolute bit offsets counted from the MSB of the
# eight-byte frame. 0x361 is fitted/equipment RX, 0x260 is current RX and
# 0x15B is requested TX.
WAVE2_SETTINGS = {
    "cornering_lights": (3, 21, 21),
    "driver_only_unlock": (14, 17, 17),
    "hands_free_tailgate": (37, 55, 53),
    "powered_tailgate": (12, 35, 35),
    "hands_free_lock": (39, 50, 54),
    "rear_wiper": (9, 34, 34),
    "mirror_dip": (21, 45, 45),
    "follow_me_home": (10, 24, 24),
    "welcome_lights": (2, 28, 28),
    "ambient_lights": (5, 23, 23),
    "attention_alert": (40, 51, 55),
    "speed_advisor": (36, 54, 52),
}
WAVE2_FLAGS = {0x361: 0, 0x260: 13, 0x15B: 13}
WAVE2_CLIMATE = {0x3D0: {"rear": (30, 2)}}

# The four Wave 2 settings whose current and requested positions differ in the
# final two bytes, mapped to their Wave 4 can-table signal names.
ASYM_WAVE4_NAMES = {
    "hands_free_tailgate": {
        0x361: "LOADED_ARMS_ACCESS_MENU_PRESENCE",
        0x260: "LOADED_ARMS_ACCESS_FUNCTION_ACTIVE",
        0x15B: "LOADED_ARM_ACCESS_REQUEST",
    },
    "hands_free_lock": {
        0x361: "LOADED_ARMS_LOCK_MENU_PRESENCE",
        0x260: "LOADED_ARMS_LOCK_FUNCTION_ACTIVE",
        0x15B: "LOADED_ARM_ACCESS_LOCK_REQUEST",
    },
    "attention_alert": {
        0x361: "DRIVER_ALERT_ASSIST_MENU_PRESENCE",
        0x260: "DRIVER_ALERT_ASSIST_FUNCTION_ACTIVE",
        0x15B: "DRIVER_ALERT_ASSIST_ACTIVATION_REQUEST",
    },
    "speed_advisor": {
        0x361: "ILV_PRESENCE",
        0x260: "ILV_ITEM_STATUS",
        0x15B: "ILV_SCREEN_REQUEST",
    },
}


def _offset(byte, bit):
    """Absolute MSB-first bit offset of a can-table byte.bit."""
    return (byte - 1) * 8 + (7 - bit)


def _message(can_id):
    way = "tx" if can_id == 0x15B else "rx"
    return TABLE[(way, can_id)]


def _layout(can_id):
    if can_id in WAVE2_CLIMATE:
        return WAVE2_CLIMATE[can_id]
    column = (0x361, 0x260, 0x15B).index(can_id)
    layout = {"available": (WAVE2_FLAGS[can_id], 1)}
    layout.update({name: (row[column], 1) for name, row in WAVE2_SETTINGS.items()})
    return layout


def wave2_encode(can_id, **fields):
    """Build the Wave 2 reference fixture for settings frames or 0x3D0."""
    layout = _layout(can_id)
    if "available" in layout:
        fields.setdefault("available", 1)
    word = 0
    for name, value in fields.items():
        offset, width = layout[name]
        if not 0 <= value < 1 << width:
            raise ValueError(name)
        word |= value << (64 - offset - width)
    return word.to_bytes(8, "big")


def wave2_decode(can_id, data):
    """Decode the Wave 2 reference fixture for settings frames, 0x3D0 or 0x0F6."""
    if len(data) != 8:
        raise ValueError("expected eight bytes")
    if can_id == 0x0F6:
        return {"outside_c": data[6] / 2 - 40}
    word = int.from_bytes(data, "big")
    layout = _layout(can_id)
    fields = {name: (word >> (64 - offset - width)) & ((1 << width) - 1)
              for name, (offset, width) in layout.items()}
    if not fields.get("available", True):
        return {"available": 0}
    return fields


class SettingsReferenceTests(unittest.TestCase):
    def setUp(self):
        self.by_offset = {}
        for can_id in (0x361, 0x260, 0x15B, 0x3D0):
            self.by_offset[can_id] = {
                _offset(s.byte, s.bit): s for s in _message(can_id).signals}

    def test_wave4_can_table_matches_wave2_setting_offsets(self):
        for name, offsets in WAVE2_SETTINGS.items():
            for can_id, offset in zip((0x361, 0x260, 0x15B), offsets):
                sig = self.by_offset[can_id].get(offset)
                self.assertIsNotNone(sig, f"{name} missing at 0x{can_id:X} offset {offset}")
                self.assertEqual(sig.length, 1, f"{name} 0x{can_id:X} width")

    def test_asymmetric_tx_rx_positions_in_last_two_bytes(self):
        asymmetric = {name: offsets for name, offsets in WAVE2_SETTINGS.items()
                      if offsets[1] != offsets[2]}
        self.assertEqual(set(asymmetric), set(ASYM_WAVE4_NAMES))
        for name, (fitted, current, requested) in asymmetric.items():
            self.assertNotEqual(current, requested, name)
            for offset in (current, requested):
                # Zero-based bytes 6-7 are MSB offsets 48..63.
                self.assertGreaterEqual(offset, 48, name)
                self.assertLess(offset, 64, name)
            for can_id, offset in ((0x361, fitted), (0x260, current), (0x15B, requested)):
                sig = self.by_offset[can_id][offset]
                self.assertEqual(sig.name, ASYM_WAVE4_NAMES[name][can_id])
                self.assertEqual(sig.length, 1)

    def test_wave2_encode_decode_and_asymmetric_raw_bits(self):
        for name, (fitted, current, requested) in WAVE2_SETTINGS.items():
            if current == requested:
                continue
            for can_id, offset in ((0x361, fitted), (0x260, current), (0x15B, requested)):
                raw = wave2_encode(can_id, **{name: 1})
                decoded = wave2_decode(can_id, raw)
                self.assertEqual(decoded[name], 1)
                self.assertEqual(decoded["available"], 1)
                sig = self.by_offset[can_id][offset]
                self.assertEqual(signals.get(raw, sig.byte, sig.bit, sig.length), 1)
            rx_raw = wave2_encode(0x260, **{name: 1})
            tx_raw = wave2_encode(0x15B, **{name: 1})
            cur = self.by_offset[0x260][current]
            req = self.by_offset[0x15B][requested]
            self.assertEqual(signals.get(rx_raw, cur.byte, cur.bit, 1), 1)
            self.assertEqual(signals.get(rx_raw, req.byte, req.bit, 1), 0)
            self.assertEqual(signals.get(tx_raw, req.byte, req.bit, 1), 1)
            self.assertEqual(signals.get(tx_raw, cur.byte, cur.bit, 1), 0)

    def test_wave4_parity_flags_and_vehicle_request_copy(self):
        # The Wave 2 availability/valid offsets are also the Wave 4 table bits.
        for can_id, offset in WAVE2_FLAGS.items():
            sig = self.by_offset[can_id][offset]
            self.assertEqual(sig.length, 1)
            expected = ("SETTINGS_MENU_INFO_AVAILABILITY" if can_id == 0x361
                        else "VEHICLE_CONFIGURATION_DATA_VALID")
            self.assertEqual(sig.name, expected)
        valid_offsets = {
            _offset(byte, bit): fields
            for (byte, bit), fields in vehicle.SETTINGS.items()
        }
        self.assertEqual(set(valid_offsets), set(WAVE2_FLAGS.values()))

        # Wave 2 decode rejects a snapshot with the valid flag clear.
        self.assertEqual(wave2_decode(0x15B, bytes(8)), {"available": 0})
        raw_invalid = wave2_encode(0x15B, available=0, hands_free_tailgate=1)
        self.assertEqual(wave2_decode(0x15B, raw_invalid), {"available": 0})

        # Wave 4 vehicle.py currently mirrors bytes 3..8 verbatim between 0x15B
        # and 0x260 (parity copy); it does not remap the asymmetric last-byte
        # fields to their RX positions. Pin that contrast explicitly.
        car = vehicle.Vehicle(profile={})
        car.on_tx(0x15B, raw_invalid)
        self.assertNotIn(0x260, car.frames)
        raw_valid = wave2_encode(0x15B, available=1, hands_free_tailgate=1)
        car.on_tx(0x15B, raw_valid)
        out = bytes(car.frames[0x260])
        cur = self.by_offset[0x260][WAVE2_SETTINGS["hands_free_tailgate"][1]]
        req = self.by_offset[0x15B][WAVE2_SETTINGS["hands_free_tailgate"][2]]
        self.assertEqual(signals.get(out, req.byte, req.bit, req.length), 1)
        self.assertEqual(signals.get(out, cur.byte, cur.bit, cur.length), 0)


class ClimateReferenceTests(unittest.TestCase):
    def test_0x350_climate_frame_collision_resolved(self):
        table_text = signals.TABLE_FILE.read_text()
        self.assertIn("CSS_SUSPENSION_STATUS", table_text)  # audit note retained
        msg = _message(0x350)
        self.assertEqual(msg.name, "CLIMATE_HMI_STATUS")
        self.assertEqual(len(msg.signals), 17)
        self.assertEqual([s.sid for s in msg.signals], list(range(640, 657)))
        self.assertFalse(any("SUSPENSION" in s.name for s in msg.signals))

        # bsi.Car's 0x350 payload matches the climate signals in can-table.txt.
        car = bsi.Car(zones=2)
        car.state.update(ac=1, acmax=1, mono=1, temp_l=12, temp_r=13, aqs=1,
                         recirc=1, fan=5, dir_l=4, dir_r=5)
        f350 = dict(car.frames())[0x350]
        expected = {641: 1, 643: 1, 644: 1, 645: 12, 647: 13, 648: 1, 649: 3,
                    650: 5, 651: 4, 652: 5}
        by_sid = {s.sid: s for s in msg.signals}
        for sid, value in expected.items():
            sig = by_sid[sid]
            self.assertEqual(signals.get(f350, sig.byte, sig.bit, sig.length),
                             value, sig.name)

    def test_0x3d0_rear_climate_encode_decode_reference(self):
        raw = wave2_encode(0x3D0, rear=2)
        self.assertEqual(raw, bytes.fromhex("0000000200000000"))
        self.assertEqual(wave2_decode(0x3D0, raw), {"rear": 2})

        msg = _message(0x3D0)
        by_name = {s.name: s for s in msg.signals}
        rear = by_name["REAR_CLIMATE_FUNCTION_STATUS"]
        self.assertEqual((_offset(rear.byte, rear.bit), rear.length), (30, 2))
        table = signals.Table()
        for value in (0, 1, 2):
            frame = bytearray(8)
            signals.put(frame, rear.byte, rear.bit, rear.length, value)
            self.assertEqual(signals.get(frame, rear.byte, rear.bit, rear.length), value)
            self.assertIn((659, "REAR_CLIMATE_FUNCTION_STATUS", value, ""),
                          table.decode("rx", 0x3D0, bytes(frame)))

        # Rear left/right setpoints round-trip using their Wave 4 table layout.
        left = by_name["REAR_LEFT_TEMP_SETPOINT"]
        right = by_name["REAR_RIGHT_TEMP_SETPOINT"]
        frame = bytearray(8)
        signals.put(frame, left.byte, left.bit, left.length, 7)
        signals.put(frame, right.byte, right.bit, right.length, 19)
        signals.put(frame, rear.byte, rear.bit, rear.length, 1)
        decoded = {sid: value for sid, _, value, _ in
                   table.decode("rx", 0x3D0, bytes(frame))}
        self.assertEqual(decoded, {657: 7, 658: 19, 659: 1})

    def test_0x0f6_outside_temperature_half_degree_offset(self):
        msg = _message(0x0F6)
        ext = next(s for s in msg.signals if s.sid == 405)
        self.assertEqual((ext.byte, ext.bit, ext.length), (7, 7, 8))
        self.assertEqual(_offset(ext.byte, ext.bit), 48)

        for celsius, raw in ((-40, 0), (-7, 66), (15, 110), (18.5, 117),
                             (20.5, 121), (85, 250)):
            data = bytes(6) + bytes([raw]) + bytes(1)
            self.assertEqual(wave2_decode(0x0F6, data)["outside_c"], celsius)
            self.assertEqual(signals.get(data, ext.byte, ext.bit, ext.length) / 2 - 40,
                             celsius)

        car = bsi.Car()
        for celsius in (-40, -7, 15, 20, 85):
            car.command("ext", celsius)
            frame = dict(car.frames())[0x0F6]
            raw = (celsius + 40) * 2
            self.assertEqual(frame[6], raw)
            self.assertEqual(signals.get(frame, ext.byte, ext.bit, ext.length), raw)
            self.assertEqual(frame[6] / 2 - 40, celsius)

        # The neighbouring wheel-position field in byte 8 is left at its default.
        wheel = next(s for s in msg.signals if s.sid == 407)
        frame = dict(car.frames())[0x0F6]
        self.assertEqual((wheel.byte, wheel.bit, wheel.length), (8, 5, 2))
        self.assertEqual(signals.get(frame, wheel.byte, wheel.bit, wheel.length), 1)

    def test_climate_zone_parity_1zone_vs_2zone(self):
        one = bsi.Car(zones=1)
        one.press(253)  # temp_l +1
        self.assertEqual((one.state["temp_l"], one.state["temp_r"]), (12, 12))
        one.press(255)  # temp_r +1 also syncs in 1-zone
        self.assertEqual((one.state["temp_l"], one.state["temp_r"]), (13, 13))
        one.command("temp_l", 4)
        self.assertEqual((one.state["temp_l"], one.state["temp_r"]), (4, 4))
        one.command("temp_r", 19)
        self.assertEqual((one.state["temp_l"], one.state["temp_r"]), (19, 19))
        f350 = dict(one.frames())[0x350]
        self.assertEqual(signals.get(f350, 4, 4, 5), 19)
        self.assertEqual(signals.get(f350, 5, 4, 5), 19)

        two = bsi.Car(zones=2)
        self.assertEqual((two.state["mono"], two.state["temp_l"], two.state["temp_r"]),
                         (0, 11, 11))
        two.press(253)  # temp_l +1 -> 12
        two.press(256)  # temp_r -1 -> 10
        self.assertEqual((two.state["temp_l"], two.state["temp_r"]), (12, 10))
        two.command("temp_l", 16)
        two.command("temp_r", 4)
        self.assertEqual((two.state["temp_l"], two.state["temp_r"]), (16, 4))
        f350 = dict(two.frames())[0x350]
        self.assertEqual(signals.get(f350, 4, 4, 5), 16)
        self.assertEqual(signals.get(f350, 5, 4, 5), 4)

        # mono=1 syncs the passenger zone when the driver zone changes.
        two.press(264)
        self.assertEqual(two.state["mono"], 1)
        two.press(253)
        self.assertEqual((two.state["temp_l"], two.state["temp_r"]), (17, 17))
        two.command("temp_l", 9)
        self.assertEqual((two.state["temp_l"], two.state["temp_r"]), (9, 9))

        # zones=1 syncs current temps and clears mono; zones=2 is independent again.
        two.command("zones", 1)
        self.assertEqual((two.zones, two.state["mono"],
                          two.state["temp_l"], two.state["temp_r"]), (1, 0, 9, 9))
        two.command("temp_r", 2)
        self.assertEqual((two.state["temp_l"], two.state["temp_r"]), (2, 2))
        two.command("zones", 2)
        two.command("temp_l", 6)
        self.assertEqual((two.state["temp_l"], two.state["temp_r"]), (6, 2))


if __name__ == "__main__":
    unittest.main()
