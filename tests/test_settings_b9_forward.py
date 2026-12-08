"""G7/B9: the profile-name fixture knob must reach the guest runtime.

``hmi-start.sh`` and ``17-pcl-fixture.sh`` read ``NAC_RT_PCL_PROFILE_NAMES`` to
stage the declared Settings RCT and to write ``ERG_OVIP_PROFILE_NAME_1..3``.
``qemu_rt3.py`` forwards only the ``NAC_RT_*`` names in its literal list, so a
knob missing there is silently inert: the host passes 1, the guest keeps its
``:-0`` default, and the run measures nothing (the same failure class as the
media-mode and ext-temp forwarding bugs).

The check is source/AST based because the forward list is a literal inside
``main()`` and a behavioural test would have to boot QEMU. It re-derives the
list from the real file, reconstructs the assignments the way ``main()`` does,
and feeds them through the real ``split_diag_env`` / ``guest_entry_command``
helpers, so the generated entry text is the shipping one, not a copy.

Offline only: no QEMU, no build, no guest.
"""
import ast
import sys
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import qemu_rt3  # noqa: E402

QEMU_RT3 = REPO / 'tools' / 'qemu_rt3.py'
GUEST_READERS = (
    REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh',
    REPO / 'emulator-rt' / 'guest' / 'services.d' / '17-pcl-fixture.sh',
)
# The B9 run's own runtime knobs (the smallest Settings fixture run).
B9_RUN_ENV = {
    'STREAM_PARK': '0',
    'SMP': '1',
    'MEM': '1G',
    'APP_SERVICES': '1',
    'SEED_RCT': '1',
    'SEED_RCT_FACTORY': '1',
    'PCL_FIXTURE': '1',
    'PCL_FIXTURE_APPS': 'ovip-sys-hmi-settings',
    'PCL_PROFILE_NAMES': '1',
}


def forwarded_nac_rt_names(source):
    """The real ``NAC_RT_*`` forward tuple, read from qemu_rt3.py's AST.

    ``main()`` builds ``NAC_RT_<name>`` from this tuple; the verbatim list
    (``NAC_MOCK_*`` etc.) is a different loop and is skipped by keying on
    ``PCL_FIXTURE``, which only the NAC_RT_* list carries.
    """
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if not (isinstance(node, ast.For) and isinstance(node.iter, ast.Tuple)):
            continue
        values = [elt.value for elt in node.iter.elts
                  if isinstance(elt, ast.Constant) and isinstance(elt.value, str)]
        if 'PCL_FIXTURE' in values:
            return tuple(values)
    raise AssertionError('the NAC_RT_* forward list moved; update this test')


class ProfileNamesIsForwarded(unittest.TestCase):
    def setUp(self):
        self.source = QEMU_RT3.read_text()
        self.names = forwarded_nac_rt_names(self.source)

    def test_guest_readers_exist(self):
        # A forward without a reader would be dead wiring; the reverse (a
        # reader without a forward) is the bug this file pins.
        for path in GUEST_READERS:
            self.assertIn('NAC_RT_PCL_PROFILE_NAMES', path.read_text(), str(path))

    def test_knob_is_in_the_forward_list(self):
        self.assertIn('PCL_PROFILE_NAMES', self.names)

    def test_real_b9_env_reaches_the_generated_guest_entry(self):
        # Mirror main(): only names in the forward list become assignments.
        assignments = {'NAC_GUEST_ENTRY': 'rt-start.sh'}
        for name, value in B9_RUN_ENV.items():
            if name in self.names:
                assignments['NAC_RT_' + name] = value
        self.assertIn('NAC_RT_PCL_PROFILE_NAMES', assignments)
        preamble, inline = qemu_rt3.split_diag_env(assignments)
        typed = '\n'.join(qemu_rt3.diag_export_lines(preamble)
                          + [qemu_rt3.guest_entry_command(inline)])
        self.assertIn('NAC_RT_PCL_PROFILE_NAMES=1', typed)
        for line in typed.splitlines():
            self.assertLessEqual(len(line), qemu_rt3.ENTRY_LINE_LIMIT, line)


if __name__ == '__main__':
    unittest.main()
