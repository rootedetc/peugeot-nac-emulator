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

LANES = ('six_tile_witness.py', 'climate_witness.py', 'instant_boot.py',
         'w1_app_lab.py')
# The concrete values that used to be literals. Checked as INTEGER CONSTANTS
# (ast), so an explanatory comment may still name them.
RETIRED_LITERALS = {5655, 5855, 5662, 5755, 5762}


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


class LaneWiringTests(unittest.TestCase):
    """The four lanes really call the shared resolver (not a private copy)."""

    def test_no_retired_port_literals_in_code(self):
        for name in LANES:
            with self.subTest(lane=name):
                found = code_int_constants(ROOT / 'tools' / name) & RETIRED_LITERALS
                self.assertEqual(set(), found,
                                 f'{name} still carries port literal(s) {sorted(found)}')

    def test_lanes_import_the_shared_module(self):
        for name in LANES:
            with self.subTest(lane=name):
                source = (ROOT / 'tools' / name).read_text()
                self.assertIn('qemu_slots', source)
                self.assertNotIn("'--ports', '5555-5561'", source)
                self.assertNotIn('"--ports", "5555-5561"', source)

    def test_probe_offset_stays_inside_its_own_slot_block(self):
        # The probe must never equal another slot's stream port. It also has to
        # agree with qemu_rt3.PARK_PROBE_OFFSET, or the guest (which derives it
        # when nothing is exported) and the host would listen on two ports.
        import qemu_rt3
        self.assertEqual(qemu_rt3.PARK_PROBE_OFFSET, slots.PARK_PROBE_OFFSET)
        for slot in (0, 1, 2, 3):
            probe = slots.probe_port(slot)
            self.assertNotIn(probe, slots.slot_ports(slot, slots.STREAMS))
            for other in (1, 2, 3):
                self.assertNotIn(probe, slots.slot_ports(other, slots.STREAMS))

    def test_instant_boot_lane_tables_are_slot_derived(self):
        script = ('import sys; sys.path.insert(0, "tools")\n'
                  'import instant_boot as i\n'
                  'print(i.slot_number(), ",".join(str(p) for p in i.lane_ports()))\n'
                  'print(i.stream_names())\n')
        # slot_number() maps the resolver's legacy 0 to slot 1 (same window).
        for slot, reported, first in ((0, 1, 5555), (2, 2, 5655), (3, 3, 5755)):
            with self.subTest(slot=slot):
                env = dict(os.environ)
                env.pop('NAC_QEMU_SLOT', None)
                env.pop('NAC_QEMU_SLOT_PREF', None)
                if slot:
                    env['NAC_QEMU_SLOT'] = str(slot)
                out = subprocess.run([sys.executable, '-c', script], cwd=ROOT,
                                     env=env, capture_output=True, text=True)
                self.assertEqual(0, out.returncode, out.stderr)
                lines = out.stdout.strip().splitlines()
                self.assertEqual(f'{reported} ' + ','.join(
                    str(p) for p in range(first, first + 7)), lines[0])
                self.assertTrue(lines[1].startswith(f'{first}=hmi,{first + 1}=media'))

    def test_resume_probe_default_comes_from_the_shared_map(self):
        # run-real.sh is the launcher that exports the probe port for a resume;
        # it must ask qemu_slots instead of hardcoding slot 1's 5655.
        text = (ROOT / 'run-real.sh').read_text()
        self.assertIn('import qemu_slots', text)
        self.assertIn('q.probe_port(s)', text)
        self.assertIn('NAC_RT_STREAM_PARK_PORT:-$PARK_PROBE_PORT_DEFAULT', text)
        # No second copy of the arithmetic and no literal probe port.
        self.assertNotIn('PORT_BASE=$((5555', text)
        self.assertNotIn('NAC_RT_STREAM_PARK_PORT:-5655', text)

    def test_lanes_resolve_at_import_in_each_slot(self):
        script = (
            'import sys; sys.path.insert(0, "tools")\n'
            'import qemu_slots as s, climate_witness as c, w1_app_lab as w\n'
            'print(s.resolve_slot(), c.HMI_PORT, c.CLIMATE_PORT, w.SLOT,\n'
            '      s.probe_port(s.resolve_slot()))\n')
        expected = {
            '': (0, 5555, 5562, 0, 5605),
            '1': (1, 5555, 5562, 1, 5605),
            '2': (2, 5655, 5662, 2, 5705),
            '3': (3, 5755, 5762, 3, 5805),
        }
        for value, want in expected.items():
            with self.subTest(slot=value):
                env = dict(os.environ)
                env.pop('NAC_QEMU_SLOT', None)
                env.pop('NAC_QEMU_SLOT_PREF', None)
                if value:
                    env['NAC_QEMU_SLOT'] = value
                out = subprocess.run([sys.executable, '-c', script], cwd=ROOT,
                                     env=env, capture_output=True, text=True)
                self.assertEqual(0, out.returncode, out.stderr)
                self.assertEqual(want, tuple(int(v) for v in out.stdout.split()))

    def test_pref_alone_moves_the_lanes(self):
        script = (
            'import sys; sys.path.insert(0, "tools")\n'
            'import qemu_slots as s, w1_app_lab as w\n'
            'print(s.resolve_slot(), s.ports_range(s.resolve_slot()), w.SLOT)\n')
        env = dict(os.environ, NAC_QEMU_SLOT_PREF='2')
        env.pop('NAC_QEMU_SLOT', None)
        out = subprocess.run([sys.executable, '-c', script], cwd=ROOT, env=env,
                             capture_output=True, text=True)
        self.assertEqual(0, out.returncode, out.stderr)
        parts = out.stdout.split()
        self.assertEqual(['2', '5655-5661', '2'], parts)


class GuestContractTests(unittest.TestCase):
    """The guest launcher agrees with the host for every slot."""

    def test_guest_table_matches_host_mapping(self):
        # The launcher's own arithmetic (nac-tile-apps.sh): media = base+1 ..
        # climate = base+7. NAC_TILE_PORT_BASE is the HMI port, as rt-start.sh
        # defaults it ($nac_hmi_port).
        sh = (
            'p0=${NAC_TILE_PORT_BASE:-5555}; p1=$((p0+1)); '
            'echo $p1 $((p1+1)) $((p1+2)) $((p1+3)) $((p1+4)) $((p1+5)) $((p1+6))')
        for slot in (0, 1, 2, 3):
            with self.subTest(slot=slot):
                env = dict(os.environ)
                env.pop('NAC_TILE_PORT_BASE', None)
                env.pop('NAC_TILE_CLIMATE_PORT', None)
                if slot:
                    env.update(slots.env_for_slot(slot))
                out = subprocess.run(['sh', '-c', sh], env=env,
                                     capture_output=True, text=True)
                self.assertEqual(0, out.returncode, out.stderr)
                got = [int(v) for v in out.stdout.split()]
                want = slots.slot_ports(slot, slots.STREAMS[1:])
                self.assertEqual(want, got)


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


if __name__ == '__main__':
    unittest.main()


class TestMasterOwnWaitForward(unittest.TestCase):
    """2026-12-07: hmi-start.sh reads the BARE NAC_MASTER_OWN_WAIT_SECS, so the
    knob must be in qemu_rt3's verbatim forward list (the NAC_RT_-prefixed
    forward never reached the guest and the >60 s guard was inert)."""

    def test_bare_master_own_wait_secs_is_forwarded_verbatim(self):
        src = (Path(__file__).resolve().parents[1] / 'tools' / 'qemu_rt3.py').read_text()
        self.assertIn("'NAC_MASTER_OWN_WAIT_SECS'", src)
        self.assertIn("'MASTER_GATE'", src)
        self.assertIn("'PROFILE_PROVIDER_MULTI'", src)
