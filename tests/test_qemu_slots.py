"""One port source of truth: every lane resolves its 55xx ports the same way.

Owner directive 2026-12-06: up to ten QEMUs run concurrently on the owner Mac,
each in its own 100-port window. ``tools/qemu_slots.py`` is the only definition of that
mapping. These tests pin the contract for the four lanes that used to carry
their own copy of it:

* ``six_tile_witness.py`` (settings lane had to patch its argv),
* ``climate_witness.py`` (hardcoded 5655/5662 = the slot-2 window),
* ``instant_boot.py`` (hardcoded probe fallback 5655),
* ``w1_app_lab.py`` (hardcoded 5655 and the 5555-5561 argv).

Precedence everywhere: an explicit argument wins, then ``NAC_QEMU_SLOT``,
then ``NAC_QEMU_SLOT_PREF``, then the historic 5555 base.
"""
import ast
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_slots as slots  # noqa: E402


def code_int_constants(path):
    tree = ast.parse(Path(path).read_text())
    return {node.value for node in ast.walk(tree)
            if isinstance(node, ast.Constant) and type(node.value) is int}


class PrecedenceTests(unittest.TestCase):
    def test_order_is_explicit_then_slot_then_pref_then_legacy(self):
        both = {'NAC_QEMU_SLOT': '2', 'NAC_QEMU_SLOT_PREF': '3'}
        self.assertEqual(3, slots.resolve_slot(both, explicit=3))
        self.assertEqual(3, slots.resolve_slot(both, explicit='3'))
        self.assertEqual(2, slots.resolve_slot(both))          # gate wins
        self.assertEqual(3, slots.resolve_slot({'NAC_QEMU_SLOT_PREF': '3'}))
        self.assertEqual(0, slots.resolve_slot({}))

    def test_explicit_that_is_not_a_slot_falls_through(self):
        env = {'NAC_QEMU_SLOT': '2'}
        for junk in ('', '0', '11', 'x', None, ' 2', 11):
            with self.subTest(value=junk):
                self.assertEqual(2, slots.resolve_slot(env, explicit=junk))

    def test_padded_or_non_numeric_env_is_ignored(self):
        for bad in ('', ' 2', '2 ', 'two', '-1', '0', '11'):
            with self.subTest(value=bad):
                self.assertEqual(0, slots.slot_from_env({'NAC_QEMU_SLOT': bad}))
                self.assertEqual(0, slots.pref_from_env({'NAC_QEMU_SLOT_PREF': bad}))

    def test_explicit_port_parser(self):
        self.assertEqual(5900, slots.explicit_port('5900'))
        self.assertEqual(5900, slots.explicit_port(5900))
        for bad in (None, '', '0', '65536', '59 00', 'abc', '5900-5901'):
            with self.subTest(value=bad):
                self.assertIsNone(slots.explicit_port(bad))


class SlotWindowTests(unittest.TestCase):
    """Slots 1/2/3 and the no-slot default, as the lanes compute them."""

    def test_ten_slot_host_class_keeps_each_window_separate(self):
        for slot in range(1, slots.MAX_SLOT + 1):
            with self.subTest(slot=slot):
                self.assertEqual(5555 + 100 * (slot - 1),
                                 slots.port_for('hmi', slot))
        self.assertEqual(10, slots.MAX_SLOT)

    def test_six_tile_lane_ports(self):
        self.assertEqual('5555-5561', slots.ports_range(0))
        self.assertEqual('5655-5661', slots.ports_range(1 + 1))
        self.assertEqual('5755-5761', slots.ports_range(3))
        self.assertEqual(
            '5655=hmi,5656=media,5657=nav,5658=settings,5659=phone,'
            '5660=apps,5661=drive', slots.stream_names(2))

    def test_lane_args_explicit_wins(self):
        self.assertEqual(['--ports', '5900-5905', '--stream-names', '5900=hmi'],
                         slots.lane_args(2, explicit_ports='5900-5905',
                                         explicit_names='5900=hmi'))
        self.assertEqual(['--ports', '5900'],
                         slots.lane_args(2, explicit_ports='5900'))
        self.assertEqual(slots.lane_args(2), slots.lane_args(2, explicit_ports=''))
        self.assertEqual(['--ports', '5755-5761', '--stream-names',
                          slots.stream_names(3)], slots.lane_args(3))

    def test_climate_ports_follow_the_slot(self):
        for slot, hmi, climate, base in ((0, 5555, 5562, 5556),
                                         (1, 5555, 5562, 5556),
                                         (2, 5655, 5662, 5656),
                                         (3, 5755, 5762, 5756)):
            with self.subTest(slot=slot):
                self.assertEqual(hmi, slots.port_for('hmi', slot))
                self.assertEqual(climate, slots.port_for('climate', slot))
                self.assertEqual(base, slots.port_for('media', slot))

    def test_w1_app_lane_uses_its_own_window(self):
        # The retired default 5655 is slot 2's HMI port; the lab must instead
        # take the slot's first app stream.
        self.assertEqual(5556, slots.port_for('media', 0))
        self.assertEqual(5656, slots.port_for('media', 2))
        self.assertNotEqual(slots.port_for('hmi', 2), slots.port_for('media', 2))

    def test_probe_port_is_slot_derived_not_constant(self):
        # The probe sits inside the slot block (+50): slot 1 -> 5605, slot 2 ->
        # 5705, slot 3 -> 5805. A +100 offset would land on the next slot's
        # HMI port, so the value must move with the slot, never be a literal.
        self.assertEqual(5605, slots.probe_port(0))
        self.assertEqual(5605, slots.probe_port(1))
        self.assertEqual(5705, slots.probe_port(2))
        self.assertEqual(5805, slots.probe_port(3))
        self.assertNotIn(5705, {slots.port_for('hmi', 2)})


    def test_probe_offset_stays_inside_its_own_slot_block(self):
        for slot in (0, 1, 2, 3):
            probe = slots.probe_port(slot)
            self.assertNotIn(probe, slots.slot_ports(slot, slots.STREAMS))
            for other in (1, 2, 3):
                self.assertNotIn(probe, slots.slot_ports(other, slots.STREAMS))

class TestDefaultSlotResolvesFromEnv(unittest.TestCase):
    """The documented usage must not silently pick the legacy window.

    ``slot_ports()`` is advertised in the module docstring as "for the current
    slot". With the old ``slot=0`` default it returned 5555.. inside a slot-2/3
    run -- the exact collision the module exists to prevent. An explicit 0
    still means legacy, so existing callers are unchanged.
    """

    def _env_slot_ports(self, env_value):
        code = ('import sys; sys.path.insert(0, %r); import qemu_slots as q;'
                'print(q.ports_range())' % str(ROOT / 'tools'))
        env = {k: v for k, v in os.environ.items()
               if k not in ('NAC_QEMU_SLOT', 'NAC_QEMU_SLOT_PREF')}
        if env_value is not None:
            env['NAC_QEMU_SLOT'] = env_value
        out = subprocess.run([sys.executable, '-c', code], env=env,
                             capture_output=True, text=True)
        self.assertEqual(0, out.returncode, out.stderr)
        return out.stdout.strip()

    def test_default_follows_nac_qemu_slot(self):
        self.assertEqual('5655-5661', self._env_slot_ports('2'))
        self.assertEqual('5755-5761', self._env_slot_ports('3'))

    def test_no_env_stays_legacy(self):
        self.assertEqual('5555-5561', self._env_slot_ports(None))

    def test_explicit_zero_is_still_legacy(self):
        self.assertEqual([5555, 5556], slots.slot_ports(0)[:2])
        self.assertEqual([5655, 5656], slots.slot_ports(2)[:2])


class SlotStatusTests(unittest.TestCase):
    def test_status_is_read_only_and_reports_live_stale_and_ports(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / 'gate.lock'
            live = Path(str(lock) + '.slot2')
            live.mkdir()
            (live / 'pid').write_text('%d\n' % os.getpid())
            stale = Path(str(lock) + '.slot3')
            stale.mkdir()
            (stale / 'pid').write_text('999999\n')
            env = {
                'NAC_QEMU_GATE': str(lock),
                'NAC_QEMU_SLOTS': '3',
            }
            report = slots.slot_status_report(env)
            self.assertTrue(report['read_only'])
            self.assertEqual(report['slot_count'], 3)
            self.assertEqual(report['slots'][1]['lock']['state'], 'held')
            self.assertEqual(report['slots'][1]['ports'], '5655-5661')
            self.assertEqual(report['slots'][1]['probe_port'], 5705)
            self.assertEqual(report['slots'][2]['lock']['state'], 'stale')
            self.assertEqual(report['live_slots'], 1)
            self.assertGreaterEqual(report['stale_locks'], 1)
            self.assertFalse(report['vehicle_tested'])
            self.assertTrue(live.is_dir())
            self.assertTrue(stale.is_dir())
            self.assertEqual((stale / 'pid').read_text(), '999999\n')
            text = slots.format_slot_status(report)
            self.assertIn('never deletes locks', text)
            self.assertIn('slot 2: state=held', text)
            self.assertIn('ports=5655-5661', text)
            self.assertIn('quick-buttons=--slot 2', text)
            self.assertIn('nac_quick_buttons.py --slot N', text)

    def test_status_cli_json_never_deletes_locks(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            lock = Path(tmp) / 'gate.lock'
            held = Path(str(lock) + '.slot1')
            held.mkdir()
            (held / 'pid').write_text('%d\n' % os.getpid())
            env = {k: v for k, v in os.environ.items()}
            env['NAC_QEMU_GATE'] = str(lock)
            env['NAC_QEMU_SLOTS'] = '2'
            run = subprocess.run(
                [sys.executable, str(ROOT / 'tools/qemu_slots.py'),
                 '--status', '--json'],
                env=env, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            payload = json.loads(run.stdout)
            self.assertTrue(payload['read_only'])
            self.assertEqual(payload['slots'][0]['lock']['state'], 'held')
            self.assertEqual(payload['slots'][0]['ports'], '5555-5561')
            self.assertTrue(held.is_dir())
            self.assertEqual((held / 'pid').read_text(), '%d\n' % os.getpid())
            self.assertFalse(payload['installability_verified'])

    def test_status_default_slot_count_matches_owner_host(self):
        self.assertEqual(10, slots.slot_count({}))
        self.assertEqual(1, slots.slot_count({'NAC_QEMU_SLOTS': 'nope'}))
        self.assertEqual(4, slots.slot_count({
            'NAC_QEMU_SLOTS': '10', 'NAC_QEMU_MAX_HOST_SLOTS': '4'}))


if __name__ == '__main__':
    unittest.main()
