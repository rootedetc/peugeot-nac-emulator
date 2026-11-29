"""Per-slot stream ports stay in sync between host tools and the guest.

Owner directive 2026-11-29: up to three QEMUs run concurrently. Each lane owns
a 100-port window; slot 1 is the historic allocation and must stay
byte-identical, so these tests pin both the mapping and the "no slot means no
change" property.

They also check the *sources* that hardcoded slot-1 ports before
(``tools/six_tile_witness.py`` argv and the guest ``nac-tile-apps.sh`` PORTS
table), because a stray 5556 in either would collide in a slot-2 run and no
unit test would notice until a live boot.
"""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_slots as slots  # noqa: E402


class SlotMappingTests(unittest.TestCase):
    def test_legacy_slot_one(self):
        self.assertEqual([5555, 5556, 5557, 5558, 5559, 5560, 5561],
                         slots.slot_ports(0))
        self.assertEqual(slots.slot_ports(0), slots.slot_ports(1))
        self.assertEqual('5555-5561', slots.ports_range(0))
        self.assertEqual(
            '5555=hmi,5556=media,5557=nav,5558=settings,5559=phone,'
            '5560=apps,5561=drive', slots.stream_names(0))

    def test_slots_two_and_three(self):
        for slot, base in ((2, 5655), (3, 5755)):
            with self.subTest(slot=slot):
                ports = slots.slot_ports(slot)
                self.assertEqual(base, ports[0])
                self.assertEqual(7, len(ports))
                self.assertEqual(f'{base}-{base + 6}', slots.ports_range(slot))
                self.assertIn(f'{base}=hmi', slots.stream_names(slot))

    def test_windows_never_overlap(self):
        seen = set()
        for slot in (1, 2, 3):
            ports = set(slots.slot_ports(slot, slots.STREAMS))
            self.assertFalse(seen & ports, f'slot {slot} overlaps')
            seen |= ports
        self.assertEqual(8 * 3, len(seen))

    def test_every_stream_is_addressable(self):
        for name in slots.STREAMS:
            self.assertEqual(slots.BASE_HMI + slots.STREAMS.index(name),
                             slots.port_for(name, 0))
            self.assertEqual(slots.port_for(name, 0) + 100,
                             slots.port_for(name, 1 + 1))
        with self.assertRaises(ValueError):
            slots.port_for('carplay', 1)

    def test_env_parsing_fails_closed_to_legacy(self):
        self.assertEqual(0, slots.slot_from_env({}))
        self.assertEqual(2, slots.slot_from_env({'NAC_QEMU_SLOT': '2'}))
        for bad in ('', '0', '4', '-1', 'two', ' 2'):
            with self.subTest(value=bad):
                self.assertEqual(0, slots.slot_from_env({'NAC_QEMU_SLOT': bad}))

    def test_env_for_slot(self):
        self.assertEqual({}, slots.env_for_slot(0))
        env = slots.env_for_slot(3)
        self.assertEqual('5755', env['NAC_RT_HMI_PORT'])
        self.assertEqual('5756', env['NAC_RT_APP_PORT_BASE'])
        self.assertEqual('5756', env['NAC_TILE_PORT_BASE'])
        self.assertEqual('5762', env['NAC_TILE_CLIMATE_PORT'])
        self.assertEqual('10.0.2.2:5755', env['NAC_RT_STREAM'])


class SourceContractTests(unittest.TestCase):
    """The hardcoded slot-1 ports are gone from the paths that mattered."""

    def test_witness_uses_slot_helper(self):
        source = (ROOT / 'tools/six_tile_witness.py').read_text()
        self.assertIn('qemu_slots.ports_range(slot)', source)
        self.assertIn('qemu_slots.stream_names(slot)', source)
        self.assertNotIn("'--ports', '5555-5561'", source)
        self.assertNotIn('5555=hmi,5556=media', source)

    def test_guest_launcher_derives_from_base(self):
        text = (ROOT / 'emulator-rt/guest/nac-tile-apps.sh').read_text()
        self.assertIn('p0=${NAC_TILE_PORT_BASE:-5556}', text)
        for literal, offset in (('media', ''), ('nav', '+1'), ('settings', '+2'),
                                ('phone', '+3'), ('apps', '+4'), ('drive', '+5')):
            with self.subTest(tile=literal):
                self.assertRegex(text, rf'{literal} \$\(\(p0{re.escape(offset)}\)\)|\b{literal} \$p0\b')
        # No bare 5557..5561 dial targets may remain in the table.
        head = text.split('PORTS="', 1)[1].split('"', 1)[0]
        self.assertNotRegex(head, r'\b55(5[6-9]|6[0-2])\b')

    def test_guest_and_host_agree_on_climate(self):
        env = slots.env_for_slot(2)
        self.assertEqual(str(slots.port_for('climate', 2)),
                         env['NAC_TILE_CLIMATE_PORT'])
        self.assertEqual(5662, slots.port_for('climate', 2))


if __name__ == '__main__':
    unittest.main()
