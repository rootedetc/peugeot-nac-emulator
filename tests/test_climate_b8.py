#!/usr/bin/env python3
"""Offline tests for tools/climate_b8.py (b4-run3 B8 prep).

No QEMU, no guest, no network. Two kinds of test:

  * the honesty rules the module promises (absent => None, never False;
    an env delta is never a cause; ordering only when both line numbers exist);
  * the **static contracts** the b4-run3 plan depends on, checked against the
    repo's own source so the plan cannot silently go inert the way ext-temp
    run7/8 did:
      - every knob a variant passes must be forwarded to the guest by
        tools/qemu_rt3.py's entry-line assembly;
      - the witness must keep setting the env its control diff assumes;
      - `hmi-start.sh` appends `.service` to NAC_RT_SEED_HMI_LUC_UNIT, so the
        documented `--luc-unit` must NOT carry the suffix (the b4-run2 shape).

The last contract is the one b4-run2 broke: its guest entry line carried
`NAC_RT_SEED_HMI_LUC_UNIT=ovip-sys-veh-climate.service` and the guest wrote
`luc@ovip-sys-veh-climate.service.service`.
"""
import re
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import climate_b8  # noqa: E402

HMI_START = (REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh').read_text()
QEMU_RT3 = (REPO / 'tools' / 'qemu_rt3.py').read_text()
WITNESS = (REPO / 'tools' / 'climate_witness.py').read_text()


def entry_lines(raw):
    """Console text -> lines, as the parser sees them."""
    return raw.splitlines()


# A synthetic console in the exact shape qemu_rt3.py types: the serial shell
# echoes it wrapped at ~80 columns, with a kernel printk record glued on.
WRAPPED = '''\
[    0.000000] Booting Linux on physical CPU 0x0
/ # export PATH=/bin:/sbin; NAC_GUEST_ENTRY=rt-start.sh[  292.454820] hrtimer: took 7766000 ns
 NAC_RT_MODE=combined NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 NAC_RT_SE
ED_HMI_LUC_UNIT=ovip-sys-veh-climate NAC_MOCK_VEHICLE_TAGIDS=1 NAC_RT_EPOCH=17
96668798 /bin/sh /nac/enter-guest.sh &
/ # [  904.567083] sdhci: SDHCI controller on 219c000.usdhc
'''.splitlines()


class TestEntryEnv(unittest.TestCase):
    def test_reassembles_a_wrapped_entry_line(self):
        env = climate_b8.entry_env(WRAPPED)
        self.assertIsNotNone(env)
        self.assertEqual(env['NAC_RT_AFW_NATIVE'], '1')
        self.assertEqual(env['NAC_MASTER_OWN_WAIT_SECS'], '180')
        # A key split across the wrap ("NAC_RT_SE|ED_HMI_LUC_UNIT") is one key.
        self.assertEqual(env['NAC_RT_SEED_HMI_LUC_UNIT'], 'ovip-sys-veh-climate')
        # A value split across the wrap ("17|96668798") is one value, not 17.
        self.assertEqual(env['NAC_RT_EPOCH'], '1796668798')

    def test_no_entry_line_is_none_not_empty(self):
        # A console without the entry line is unmeasured, never "no knobs".
        self.assertIsNone(climate_b8.entry_env(['[ 0.0] Booting Linux']))

    def test_truncated_entry_line_is_none(self):
        # The closing "/bin/sh /nac/enter-guest.sh" never appeared: the line was
        # not fully typed, so nothing may be claimed about the env.
        self.assertIsNone(climate_b8.entry_env(
            ['NAC_GUEST_ENTRY=rt-start.sh NAC_RT_MODE=combined']))

    def test_mid_token_wrap_at_the_end_marker(self):
        env = climate_b8.entry_env([
            'NAC_GUEST_ENTRY=rt-start.sh NAC_RT_SMP=1 NAC_RT_MEM=512M/',
            'bin/sh /nac/enter-guest.sh &',
        ])
        self.assertIsNotNone(env)
        self.assertEqual(env['NAC_RT_SMP'], '1')

    def test_entry_bytes_counts_inline_keys(self):
        env = {'NAC_RT_SMP': '1', 'NAC_RT_MEM': '512M'}
        # Each key costs len("K=V") + 3, matching climate_witness.py's own
        # forwarded = sum(len(k) + len(v) + 3 ...).
        self.assertEqual(climate_b8.entry_bytes(env),
                         len('NAC_RT_SMP')+len('1')+3 +
                         len('NAC_RT_MEM')+len('512M')+3)


class TestEnvDiff(unittest.TestCase):
    def test_one_sided_keys_are_deltas_not_causes(self):
        d = climate_b8.env_diff({'A': '1'}, {'B': '2'})
        self.assertEqual(d['only_left'], {'A': '1'})
        self.assertEqual(d['only_right'], {'B': '2'})
        self.assertEqual(d['changed'], {})
        self.assertFalse(d['unmeasured'])

    def test_changed_values_reported(self):
        d = climate_b8.env_diff({'X': 'a'}, {'X': 'b'})
        self.assertEqual(d['changed'], {'X': ('a', 'b')})

    def test_unreadable_side_means_no_delta(self):
        d = climate_b8.env_diff(None, {'A': '1'})
        self.assertTrue(d['unmeasured'])
        self.assertEqual(d['only_left'], {})
        self.assertEqual(d['only_right'], {})


class TestMarkerOrder(unittest.TestCase):
    def test_before_only_when_both_lines_exist(self):
        lines = ['NAC_PCL_SEED_INIT', 'NAC_MASTER_START attempt=1']
        _, _, before = climate_b8.marker_order(lines, 'NAC_PCL_SEED_INIT')
        self.assertTrue(before)

    def test_marker_without_anchor_is_unmeasured(self):
        _, _, before = climate_b8.marker_order(['NAC_PCL_SEED_INIT'],
                                               'NAC_PCL_SEED_INIT')
        self.assertIsNone(before)

    def test_fixture_after_master_is_reported_as_after(self):
        lines = ['NAC_MASTER_START attempt=1', 'NAC_PCL_SEED_INIT']
        row = climate_b8.fixture_order(lines)['NAC_PCL_SEED_INIT']
        self.assertFalse(row['before'])
        self.assertEqual(row['line'], 2)
        self.assertEqual(row['master_start_line'], 1)


class TestMasterBlock(unittest.TestCase):
    def test_owned_boot(self):
        lines = ['NAC_MASTER_START attempt=1',
                 'NAC_MASTER_WAIT owned=1 wait=15s attempt=1']
        mb = climate_b8.master_block(lines)
        self.assertTrue(mb['owned'])
        self.assertFalse(mb['start_failed'])
        self.assertEqual(mb['start_attempts'], 1)
        self.assertEqual(climate_b8.boot_verdict(lines), 'owned')

    def test_stall_boot(self):
        lines = ['NAC_MASTER_START attempt=1',
                 'NAC_MASTER_WAIT owned=0 wait=60s attempt=1',
                 'NAC_MASTER_START attempt=2',
                 'NAC_MASTER_WAIT owned=0 wait=60s attempt=2',
                 'NAC_MASTER_START_FAILED attempts=2']
        mb = climate_b8.master_block(lines)
        self.assertFalse(mb['owned'])
        self.assertTrue(mb['start_failed'])
        self.assertEqual(mb['start_attempts'], 2)
        self.assertEqual(climate_b8.boot_verdict(lines), 'stall')

    def test_no_wait_line_is_unknown_not_stall(self):
        self.assertEqual(climate_b8.boot_verdict(['NAC_MASTER_START attempt=1']),
                         'unknown')
        self.assertIsNone(climate_b8.master_block([])['owned'])


class TestStallShape(unittest.TestCase):
    def test_absent_trace_is_unmeasured(self):
        shape = climate_b8.stall_shape(['NAC_MASTER_START attempt=1'])
        self.assertFalse(shape['trace_present'])
        # Never a dict of zeros: zeros would read as "the master never sent
        # confirm", which is a claim; None is "not measured here".
        self.assertIsNone(shape['counts'])

    def test_counts_inside_the_block_only(self):
        lines = ['method=confirm outside',
                 'SIX_MASTER_TAIL',
                 'method=confirm',
                 'onRequestApplicationDetails',
                 'onRequestApplicationDetails',
                 'SIX_MASTER_TAIL_END',
                 'method=confirm after']
        shape = climate_b8.stall_shape(lines)
        self.assertTrue(shape['trace_present'])
        self.assertEqual(shape['counts']['method=confirm'], 1)
        self.assertEqual(shape['counts']['onRequestApplicationDetails'], 2)
        self.assertEqual(shape['counts']['method=RequestName'], 0)


class TestVariants(unittest.TestCase):
    def test_three_variants_in_order(self):
        cmds = climate_b8.variants('4')
        self.assertEqual(climate_b8.VARIANT_ORDER, ('a', 'b', 'c'))
        for key in climate_b8.VARIANT_ORDER:
            self.assertIn(key, cmds)
            self.assertIn('qemu_gate.sh', cmds[key])
            self.assertIn('tools/climate_witness.py', cmds[key])
            self.assertIn('NAC_QEMU_SLOT_PREF=4', cmds[key])

    def test_slot_placeholder_used_when_not_given(self):
        self.assertIn('<slot>', climate_b8.variants()['a'])

    def test_variants_only_pass_supported_witness_flags(self):
        # --run-dir belongs to the witness's internal run_visible_emu call, not
        # to the witness CLI: a variant carrying it dies in argparse before any
        # guest boots. The witness derives its run dir from --out, which stays
        # short for the QMP path limit.
        supported = set(re.findall(r"add_argument\('(--[a-z0-9-]+)'", WITNESS))
        self.assertNotIn('--run-dir', supported)
        for key, cmd in climate_b8.variants('1').items():
            witness_part = cmd.split('tools/climate_witness.py', 1)[1]
            flags = {tok for tok in witness_part.split()
                     if tok.startswith('--')}
            self.assertTrue(flags)
            self.assertEqual(sorted(flags - supported), [],
                             f'variant {key} passes unsupported witness flags')
            m = re.search(r'--out (\S+)', witness_part)
            self.assertIsNotNone(m)
            self.assertTrue(m.group(1).startswith('/tmp/'))
            self.assertLess(len(m.group(1)), 40)

    def test_variant_a_is_the_owned_run_control(self):
        a = climate_b8.variants('3')['a']
        self.assertIn('NAC_RT_AFW_NATIVE=1', a)
        # No knob that changes what is measured: this is the control.
        self.assertNotIn('SENSOR_RENAME', a)
        self.assertNotIn('SEED_RCT=0', a)
        # The 180 s window is NOT passed, because it cannot reach the guest
        # (GUARD_WAIT_NOTE); passing it would make the command lie about what
        # it measures.
        self.assertNotIn('MASTER_OWN_WAIT_SECS', a)

    def test_variant_b_turns_the_seed_off(self):
        b = climate_b8.variants('3')['b']
        self.assertIn('NAC_RT_SEED_RCT=0', b)
        self.assertIn('NAC_RT_PCL_FIXTURE=0', b)

    def test_variant_c_arms_the_rename_knob(self):
        c = climate_b8.variants('3')['c']
        self.assertIn('NAC_MOCK_VEHICLE_SENSOR_RENAME=1', c)


class TestForwardingContract(unittest.TestCase):
    """Every knob a variant passes must reach the guest (the ext-temp trap)."""

    def _forwarded(self, key):
        """True when qemu_rt3.py's entry-line assembly can emit `key`."""
        if key.startswith('NAC_RT_'):
            name = key[len('NAC_RT_'):]
            return f"'{name}'" in QEMU_RT3 or f'"{name}"' in QEMU_RT3
        return f"'{key}'" in QEMU_RT3 or f'"{key}"' in QEMU_RT3

    def test_every_variant_knob_is_forwarded(self):
        keys = set()
        for cmd in climate_b8.variants('3').values():
            for tok in cmd.split():
                m = re.match(r'^(NAC_(?:RT|MOCK)_[A-Z0-9_]+)=', tok)
                if m:
                    keys.add(m.group(1))
        self.assertTrue(keys)
        missing = sorted(k for k in keys if not self._forwarded(k))
        self.assertEqual(missing, [],
                         'knob(s) never reach the guest, so the variant would '
                         'be INERT: ' + ', '.join(missing))

    def test_master_own_wait_is_forwarded_verbatim(self):
        """b835c273 put the bare name in qemu_rt3's verbatim forward list.

        hmi-start.sh reads NAC_MASTER_OWN_WAIT_SECS, so the bare spelling is
        the one that reaches the guard; the old NAC_RT_-prefixed forward was
        inert. If this regresses, a >60 s ownership window silently disappears.
        """
        self.assertTrue(self._forwarded(climate_b8.GUARD_WAIT_KEY))
        self.assertIn('${%s:-60}' % climate_b8.GUARD_WAIT_KEY, HMI_START)
        self.assertNotIn('NAC_RT_MASTER_OWN_WAIT_SECS', HMI_START)
        self.assertNotIn('not forwarded', climate_b8.GUARD_WAIT_NOTE)

    def test_afw_native_is_forwarded(self):
        self.assertTrue(self._forwarded('NAC_RT_AFW_NATIVE'))

    def test_sensor_rename_is_forwarded(self):
        self.assertTrue(self._forwarded('NAC_MOCK_VEHICLE_SENSOR_RENAME'))


class TestLUCUnitContract(unittest.TestCase):
    """hmi-start.sh appends `.service`; --luc-unit must not already carry it."""

    def test_hmi_start_appends_the_suffix(self):
        self.assertIn(
            'nac_hmi_luc_unit="luc@${NAC_RT_SEED_HMI_LUC_UNIT:-', HMI_START)
        # The template ends in ".service" after the variable.
        line = next(l for l in HMI_START.splitlines()
                    if 'nac_hmi_luc_unit="luc@' in l)
        self.assertTrue(line.rstrip().rstrip('"').endswith('.service'))

    def test_witness_default_luc_unit_has_no_suffix(self):
        m = re.search(r"--luc-unit', default='([^']+)'", WITNESS)
        self.assertIsNotNone(m)
        self.assertEqual(m.group(1), 'ovip-sys-veh-climate')
        self.assertFalse(m.group(1).endswith('.service'))

    def test_documented_command_uses_the_bare_unit(self):
        note = (REPO / 'notes' / 'climate-r1-run-2026-12-07.md').read_text()
        for m in re.finditer(r'--luc-unit (\S+)', note):
            self.assertFalse(m.group(1).endswith('.service'),
                             'a .service-suffixed unit yields '
                             'luc@<unit>.service.service in the guest')

    def test_witness_sets_the_env_the_diff_assumes(self):
        for key, value in climate_b8.WITNESS_SETS.items():
            if value is None:
                continue
            self.assertRegex(
                WITNESS, r"'%s': (?:'%s'|a\.\w+)" % (re.escape(key),
                                                     re.escape(value)),
                f'tools/climate_witness.py no longer sets {key}={value}')

    def test_afw_native_and_own_wait_are_not_set_by_the_witness(self):
        # climate_b8.WITNESS_SETS records them as None: the witness must keep
        # leaving them unset so that variant (a) is a real intervention.
        for key in ('NAC_RT_AFW_NATIVE', 'NAC_MASTER_OWN_WAIT_SECS'):
            self.assertIsNone(climate_b8.WITNESS_SETS[key])
            self.assertNotIn(f"'{key}':", WITNESS)


if __name__ == '__main__':
    unittest.main()
