#!/usr/bin/env python3
"""Offline pins for the opt-in MMS playback-state fixture.

Source under test: `emulator-rt/guest-src/nac_mms_mock.c` (data provider), the
tile-launcher plumbing that reaches it, and the shipped binaries that pin the
wire form and field order. No QEMU, no build, no runtime claim.

The fixture answers only `com.contiautomotive.Multimedia.Playback.GetPlaybackStatus`
(`si` -> `(iiiiiii)`). It is opt-in (`NAC_TILE_MMS_PLAYBACK` / provider
`NAC_MMS_MOCK_PLAYBACK`); with the knob off the member stays in the existing
measurement path and gets the same empty reply + UNHANDLED line as before.

Run: python3 -m unittest tests.test_mms_playback_fixture -v
"""
from __future__ import annotations

import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_mms_mock.c"
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
HMI = ROOT / "emulator-rt/guest/hmi-start.sh"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"
WITNESS = ROOT / "tools/mms_provider_witness.py"
FW = ROOT / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"

# The exact shipped artifacts the field order/wire form were read from. Keep
# this table in sync with notes/re/mms-playback-fixture-2026-12-06.md.
PINNED = {
    "usr/lib/ovip/AppFwk/Domains/libAfwMediaAppFrameworkService.so":
        "8407816c2be8c67a25e6accee93bf69c8025aa6617e66c11272c5e45e1614c98",
    "usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0":
        "6a6a19095602a1960e8f9acdda37f3da408d01acd531e0a87a879a40483019d2",
    "usr/lib/libcas-mms.so":
        "4eddc071cf16a874cfe40268dd1cec00a42feddb6197e6299fb3697e21c19582",
}

# `_mms_playback_state` order recovered from MMS_PRINT_playback_state's rodata
# table in libcas-mms.so (function vaddr 0x37ac4444, table 0x37ade3f0).
EXPECTED_STATES = [
    ("error", 0),
    ("playing", 1),
    ("paused", 2),
    ("stopped", 3),
    ("fastforward", 4),
    ("rewind", 5),
    ("still", 6),
    ("trackend", 7),
]


def read(p: Path) -> str:
    return p.read_text(errors="replace")


class PlaybackFixtureSource(unittest.TestCase):
    def setUp(self):
        self.src = read(SRC)

    def test_state_name_table_is_the_pinned_mms_enum_order(self):
        table = re.search(
            r"k_playback_states\[\]\s*=\s*\{(.*?)\};", self.src, re.S)
        self.assertIsNotNone(table, "k_playback_states table moved")
        got = [(name, int(code)) for name, code
               in re.findall(r'\{"([a-z]+)",\s*(\d+)\}', table.group(1))]
        self.assertEqual(got, EXPECTED_STATES)

    def test_fixture_is_opt_in_and_defaults_off(self):
        self.assertIn("static int playback_enabled = 0;", self.src)
        self.assertIn('getenv("NAC_MMS_MOCK_PLAYBACK")', self.src)
        self.assertIn('cieq(playback, "off")', self.src)
        self.assertIn('cieq(playback, "0")', self.src)
        self.assertIn("NAC_MMS_MOCK_PLAYBACK_OFF", self.src)
        self.assertIn("NAC_MMS_MOCK_PLAYBACK_BAD", self.src)

    def test_unknown_state_is_rejected_not_guessed(self):
        # playback_lookup must return 0 for an unknown name; the constructor
        # logs BAD and never enables the fixture.
        self.assertIn("NAC_MMS_MOCK_PLAYBACK_BAD value=%s", self.src)
        self.assertIn("playback_lookup(playback, &playback_code)", self.src)
        body = re.search(r"static int playback_lookup\(.*?\n\}", self.src, re.S)
        self.assertIsNotNone(body)
        self.assertIn("return 0;", body.group(0))
        self.assertNotIn("*code = 1", body.group(0))

    def test_reply_is_the_pinned_seven_int_struct(self):
        body = re.search(
            r"static void reply_playback_status\(.*?\n\}", self.src, re.S)
        self.assertIsNotNone(body)
        text = body.group(0)
        self.assertIn("int v[7];", text)
        self.assertIn("TYPE_STRUCT", text)
        self.assertIn("i < 7; i++", text)
        self.assertIn("TYPE_INT32", text)
        self.assertIn("sig=(iiiiiii)", text)
        # Field order/derivation is documented at the reply site (the comment
        # block immediately above the function).
        self.assertIn("0x00 playback", self.src)
        self.assertIn("0x04 random", self.src)
        self.assertIn("0x08 repeat", self.src)
        self.assertIn("0x0c equalizer", self.src)
        self.assertIn("0x10 scan", self.src)
        self.assertIn("0x14 last mode", self.src)
        self.assertIn("0x18 is not labelled", self.src)

    def test_only_getplaybackstatus_is_answered(self):
        self.assertIn('cstreq(member, "GetPlaybackStatus")', self.src)
        # The branch must be gated, not unconditional.
        self.assertRegex(
            self.src,
            r'cstreq\(member, "GetPlaybackStatus"\)\s*&&\s*playback_enabled')

    def test_introspection_hides_the_member_when_the_fixture_is_off(self):
        base = re.search(r"k_introspect\[\]\s*=\s*(.*?);", self.src, re.S)
        enabled = re.search(
            r"k_introspect_playback\[\]\s*=\s*(.*?);", self.src, re.S)
        self.assertIsNotNone(base)
        self.assertIsNotNone(enabled)
        self.assertNotIn("GetPlaybackStatus", base.group(1))
        self.assertIn("GetPlaybackStatus", enabled.group(1))
        self.assertIn('type=\\"(iiiiiii)\\"', enabled.group(1))
        self.assertIn(
            "playback_enabled ? k_introspect_playback : k_introspect",
            self.src)

    def test_secondary_fields_are_pinned_codes_not_invented_values(self):
        # 0 is the shipped MMS_PRINT_*_mode code for NOT SUPPORTED.
        for comment in ("NOT SUPPORTED",):
            self.assertIn(comment, self.src)
        self.assertIn("playback_state", self.src)


class PlaybackPlumbing(unittest.TestCase):
    def test_hmi_persists_the_knob_into_the_diag_env(self):
        hmi = read(HMI)
        self.assertIn("NAC_TILE_MMS_PLAYBACK=%s", hmi)
        self.assertIn('"${NAC_TILE_MMS_PLAYBACK:-off}"', hmi)

    def test_launcher_exports_and_passes_it_to_the_provider(self):
        sh = read(LAUNCHER)
        self.assertIn("export NAC_TILE_PORT_BASE NAC_TILE_MMS_MODE "
                      "NAC_TILE_MMS_PLAYBACK", sh)
        self.assertIn(
            'NAC_MMS_MOCK_PLAYBACK="${NAC_TILE_MMS_PLAYBACK:-'
            '${NAC_MMS_MOCK_PLAYBACK:-off}}"', sh)
        # The provider must start before the app (same reason as the mode knob).
        hook = sh.index("start_media_provider() {")
        call = sh.index("media) start_media_provider ;;")
        launch = sh.index("NAC_TILE_APP_LAUNCH tile=$t")
        self.assertLess(hook, call)
        self.assertLess(call, launch)

    def test_qemu_forwards_the_tile_knob_verbatim(self):
        src = read(QEMU_RT3)
        m = re.search(r"for name in \('NAC_MOCK_BROKER'.*?\):", src, re.S)
        self.assertIsNotNone(m, "the verbatim passthrough list moved")
        self.assertIn("'NAC_TILE_MMS_PLAYBACK'", m.group(0))

    def test_witness_can_request_the_fixture_and_records_it(self):
        src = read(WITNESS)
        self.assertIn("--playback-state", src)
        self.assertIn("NAC_TILE_MMS_PLAYBACK", src)
        self.assertIn("playback_fixture", src)
        self.assertIn("playback_calls", src)
        self.assertIn("playback_observed", src)


@unittest.skipUnless(FW.is_dir(), "firmware tree not present in this worktree")
class PlaybackPinsInShippedBinaries(unittest.TestCase):
    def test_pinned_artifact_hashes(self):
        for rel, expected in PINNED.items():
            p = FW / rel
            self.assertTrue(p.is_file(), f"missing {p}")
            got = hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertEqual(got, expected, rel)

    def test_demarshaller_and_slot_labels_exist(self):
        data = (FW / "usr/lib/ovip/AppFwk/Domains/"
                      "libAfwMediaAppFrameworkService.so").read_bytes()
        # SPlaybackStatus (iiiiiii) demarshaller and marshaller.
        self.assertIn(
            b"_ZN3com15contiautomotive10MultimediarsERK13QDBusArgumentRNS1_"
            b"15SPlaybackStatusE", data)
        self.assertIn(
            b"_ZN3com15contiautomotive10MultimedialsER13QDBusArgumentRKNS1_"
            b"15SPlaybackStatusE", data)
        # The seven field labels the reply struct must satisfy.
        for label in (b"PlaybackStatusChangedSlot(): playback",
                      b"PlaybackStatusChangedSlot(): random",
                      b"PlaybackStatusChangedSlot(): repeat",
                      b"PlaybackStatusChangedSlot(): equalizer",
                      b"PlaybackStatusChangedSlot(): scan",
                      b"PlaybackStatusChangedSlot(): last mode"):
            self.assertIn(label, data)

    def test_state_and_mode_names_come_from_the_shipped_lib(self):
        data = (FW / "usr/lib/libcas-mms.so").read_bytes()
        self.assertIn(b"MMS_PRINT_playback_state", data)
        for name in (b"ERROR", b"PLAYING", b"PAUSED", b"STOPPED",
                     b"FASTFORWARD", b"REWIND", b"STILL", b"TRACKEND"):
            self.assertIn(name, data)
        for name in (b"MMS_PRINT_random_mode", b"MMS_PRINT_repeat_mode",
                     b"MMS_PRINT_equalizer_mode", b"MMS_PRINT_scan_mode"):
            self.assertIn(name, data)
        self.assertIn(b"NOT SUPPORTED", data)
        self.assertIn(b"REPEAT ONE", data)
        self.assertIn(b"RANDOM TRACKLIST", data)
        self.assertIn(b"SCAN TRACKLIST", data)
        self.assertIn(b"ON", data)

    def test_app_consumer_uses_the_state_field(self):
        data = (FW / "usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0").read_bytes()
        # Consumer symbols the fixture is justified by (see the note for the
        # field offsets read at each address).
        for sym in (b"CMMSPlayerAdapter20playbackStatusChange",
                    b"CMMSPlayerAdapter27createPlaybackStatusTrigger",
                    b"CMMSPlayerAdapter28createPlaybackStatusForAudio",
                    b"CMMSPlayerAdapter20playbackStatusResult"):
            self.assertIn(sym, data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
