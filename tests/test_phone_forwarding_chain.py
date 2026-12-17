#!/usr/bin/env python3
"""Offline tests for phone run13's NO_DATA cause and its guards (no QEMU).

phone run13 (2026-12-07) passed `NAC_TILE_PHONE_MODE=paired` and the fixture
knobs on the host and still ended `NO_DATA` with zero `NAC_TILE_PHONE_*` /
`NAC_PHONE_*` markers. Two independent harness drops produced that, and both
are pinned here so neither can come back silently:

  1. `tools/qemu_rt3.py` had no forward for any of the phone knobs, so they
     never entered the guest shell (`NAC_TILE_MMS_MODE` hit the same trap in
     data-fleet-2..7).
  2. `emulator-rt/guest/hmi-start.sh` wrote `/tmp/nac-tile-diag.env` from its
     own private printf key list instead of `nac_tile_diag_write`, so every
     name the shared list gained (phone included) was missing from the file
     the launcher actually reads.

The tests also pin the two "cannot be silent" rules added with them:

  * a mock that was ASKED for but did not arm prints
    `NAC_TILE_PHONE_PROVIDER_ARMED arm=0` + `..._NOT_ARMED` on the console and
    refuses the tile launch (the phone stack's exit status used to be dropped),
  * `tools/phone_preflight.py` rejects exactly that evidence, and the witness
    stops at its preflight with `phone-knob-missing` instead of burning the
    deadline to a no-claim.

No QEMU, no guest, no frame: everything here is static text and shell stubs.
"""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import qemu_rt3  # noqa: E402
import phone_preflight as PP  # noqa: E402
from nac_tile_router import APPS, PORTS, SD_HOME, whd_center, tile_at_whd  # noqa: E402

LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
DIAG_ENV = ROOT / "emulator-rt/guest/nac-tile-diag-env.sh"
HMI_START = ROOT / "emulator-rt/guest/hmi-start.sh"
WITNESS = ROOT / "tools/six_tile_witness.py"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"

# What the run14 one-liner asks for.
PHONE_KNOBS = {
    "NAC_TILE_PHONE_MODE": "paired",
    "NAC_TILE_PHONE_KEY_PROBE": "1",
    "NAC_PHONE_MOCK_DEVICE_CONNECTION": "2",
    "NAC_PHONE_MOCK_TYPE_SWEEP": "0,1,2",
}


def verbatim_names() -> set[str]:
    """The names qemu_rt3's verbatim forward list actually carries.

    Parsed from the source (not hoped for): the list is the tuple iterated by
    `if os.environ.get(name) is not None: assignments[name] = ...`.
    """
    text = QEMU_RT3.read_text()
    start = text.index("for name in ('NAC_MOCK_BROKER'")
    end = text.index("if os.environ.get(name) is not None:", start)
    return set(re.findall(r"'([A-Z][A-Z0-9_]+)'", text[start:end]))


class ForwardingChainTest(unittest.TestCase):
    """Hop 1: host env -> qemu_rt3 assignments, and off the 1015-byte line."""

    def test_every_phone_knob_is_in_the_verbatim_list(self):
        names = verbatim_names()
        for knob in PHONE_KNOBS:
            self.assertIn(knob, names,
                          f'{knob} is not forwarded by qemu_rt3 (run13 drop)')

    def test_phone_knobs_ride_the_preamble_not_the_entry_line(self):
        saved = dict(os.environ)
        try:
            os.environ.update(PHONE_KNOBS)
            os.environ.update({'NAC_RT_W': '1920', 'NAC_RT_H': '720',
                               'NAC_RT_MODE': 'combined', 'NAC_RT_SMP': '1'})
            # Exactly the names the run passes, resolved from the same lists.
            assign = {'NAC_GUEST_ENTRY': 'rt-start.sh'}
            for name, value in PHONE_KNOBS.items():
                self.assertIn(name, verbatim_names())
                assign[name] = value
            assign['NAC_RT_W'] = '1920'
            assign['NAC_RT_H'] = '720'
            pre, inline = qemu_rt3.split_diag_env(assign)
        finally:
            os.environ.clear()
            os.environ.update(saved)
        for knob in PHONE_KNOBS:
            self.assertNotIn(knob, inline,
                             f'{knob} rides the 1015-byte entry line')
            self.assertIn(knob, pre)
        self.assertLessEqual(len(qemu_rt3.guest_entry_command(inline)),
                             qemu_rt3.ENTRY_LINE_LIMIT)
        for line in qemu_rt3.diag_export_lines(pre):
            self.assertLessEqual(len(line), qemu_rt3.ENTRY_LINE_LIMIT)
            self.assertIn('PHONE', line)


class DiagEnvFileTest(unittest.TestCase):
    """Hop 2/3: boot env -> switch file -> launcher env, in a real shell."""

    def _roundtrip(self, env: dict[str, str]) -> tuple[str, str]:
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        path = os.path.join(tmp, 'diag.env')
        write = subprocess.run(
            ['sh', '-c', '. "$0"; nac_tile_diag_write; echo RC=$?',
             str(DIAG_ENV)],
            env={**os.environ, **env, 'NAC_TILE_DIAG_ENV': path},
            capture_output=True, text=True)
        self.assertIn('RC=0', write.stdout, write.stderr)
        load = subprocess.run(
            ['sh', '-c', '. "$0"; nac_tile_diag_load || exit 9; env',
             str(DIAG_ENV)],
            env={'NAC_TILE_DIAG_ENV': path, 'PATH': '/bin:/usr/bin'},
            capture_output=True, text=True)
        self.assertEqual(load.returncode, 0, load.stderr)
        return Path(path).read_text(), load.stdout

    def test_phone_knobs_survive_write_and_load(self):
        content, exported = self._roundtrip(PHONE_KNOBS)
        for knob, value in PHONE_KNOBS.items():
            self.assertIn(f'{knob}={value}', content)
            self.assertIn(f'{knob}={value}', exported,
                          f'{knob} is not exported to launcher children')

    def test_hmi_start_uses_the_shared_writer_not_a_private_list(self):
        text = HMI_START.read_text()
        self.assertIn('nac_tile_diag_write', text,
                      'hmi-start.sh does not call the shared writer')
        self.assertIn('NAC_RT_TILE_DIAG_ENV_WRITE_FAILED', text,
                      'a failed diag-env write is silent')
        # The private printf list is what dropped the phone knobs in run13.
        self.assertNotIn("printf 'NAC_TILE_DBUS_TRACE=", text,
                         'hmi-start.sh still keeps its own key list')
        self.assertIn('nac-tile-diag-env.sh', text)


class RouterMapTest(unittest.TestCase):
    """The click path itself: the phone tile must be routable and reachable."""

    def test_phone_is_in_every_router_map(self):
        self.assertIn('phone', SD_HOME)
        self.assertIn('phone', PORTS)
        self.assertIn('phone', APPS)

    def test_phone_tile_centre_routes_to_phone(self):
        x, y = whd_center('phone')
        self.assertEqual(tile_at_whd(x, y), 'phone')
        self.assertEqual(tile_at_whd(x - 20, y), 'phone')
        self.assertEqual(tile_at_whd(x + 20, y), 'phone')

    def test_router_command_names_the_phone_launcher_branch(self):
        text = (ROOT / 'tools/nac_tile_router.py').read_text()
        self.assertIn('nac-tile-apps.sh start %s', text)
        self.assertIn(f"'phone': {PORTS['phone']}", text)
        # The launcher must serve the same port the router maps.
        launcher = LAUNCHER.read_text()
        self.assertIn('phone $(_shift 4) /usr/bin/ovip/Conn/PhoneApplication',
                      launcher)


class FailLoudTest(unittest.TestCase):
    """A fixture that was asked for and did not arm must speak, not time out."""

    def _source(self) -> str:
        return LAUNCHER.read_text()

    def test_stack_status_is_not_dropped(self):
        text = self._source()
        stack = text.split('start_phone_stack() {', 1)[1].split('\n}', 1)[0]
        # The contract pins the plain call; the status must be read right after.
        self.assertIn('start_phone_provider\n    nac_phone_arm_rc=$?', stack,
                      'start_phone_provider still runs with its status dropped')
        self.assertIn('NAC_TILE_PHONE_PROVIDER_ARMED', stack)
        self.assertIn('cconsole "NAC_TILE_PHONE_PROVIDER_ARMED', stack,
                      'the arm verdict must reach the console, not only the '
                      'RAM launcher log')
        self.assertIn('NAC_TILE_PHONE_PROVIDER_NOT_ARMED', stack)
        self.assertIn('return 1', stack,
                      'a phone stack that did not arm must fail its caller')

    def test_not_armed_refuses_the_tile_launch(self):
        text = self._source()
        start_one = text.split('start_one() {', 1)[1]
        self.assertIn('if ! start_phone_stack; then', start_one)
        self.assertIn('NAC_TILE_APP_START_FAIL tile=phone', start_one)
        self.assertIn("cconsole \"NAC_TILE_APP_START_FAIL tile=phone", start_one)

    def test_off_lane_is_still_silent_success(self):
        """No regression for the historic lane: mode=off is not a failure."""
        text = self._source()
        stack = text.split('start_phone_stack() {', 1)[1].split('\n}', 1)[0]
        self.assertIn('off|"") _phone_why=disabled', stack)
        self.assertIn('"$_phone_why" != disabled', stack)


class PreflightTest(unittest.TestCase):
    """The host gate that turns 'no markers' into a named cause."""

    def test_self_test_passes(self):
        self.assertEqual(PP.self_test(verbose=False), 0)

    def test_run13_signature_is_rejected(self):
        run13 = ('NAC_PHONE_PROVIDER_ENV mode=off diagenv=present\n'
                 'NAC_PHONE_PROVIDER_OFF mode=off\n')
        rep = PP.preflight(run13)
        self.assertFalse(rep['ok'])
        self.assertIn('knob_not_in_guest',
                      {p['check'] for p in rep['problems']})

    def test_armed_run_passes(self):
        good = ('NAC_DIAG_EXPORT_OK_NAC_TILE_PHONE_MODE=paired\n'
                'NAC_DIAG_EXPORT_OK_NAC_TILE_PHONE_KEY_PROBE=1\n'
                'NAC_DIAG_EXPORT_OK_NAC_PHONE_MOCK_DEVICE_CONNECTION=2\n'
                'NAC_PHONE_PROVIDER_ENV mode=paired diagenv=present\n'
                'NAC_TILE_PHONE_PROVIDER_ARMED arm=1 mode=paired '
                'reason=armed rc=0\n')
        self.assertTrue(PP.preflight(good)['ok'])

    def test_witness_stops_at_preflight_when_knobs_are_missing(self):
        text = WITNESS.read_text()
        self.assertIn('phone-knob-missing', text)
        # The tag is registered in the summary's no_claim expression, so a run
        # that stopped here can never read as a pass. Read the expression
        # itself instead of one exact call shape: the tag list is a tuple and
        # has gained entries since it was first pinned.
        no_claim = text.split("'no_claim':", 1)[1].split("'rcu_stall'", 1)[0]
        self.assertIn("'phone-knob-missing'", no_claim,
                      'the tag must count as a no-claim in summary.json')
        self.assertIn('PRE_PHONE_DIAG', text,
                      'the guest knob dump is not part of the preflight block')
        # The gate must run BEFORE the click stage.
        gate = text.index("finish('phone-knob-missing'")
        self.assertLess(gate, text.index("print(f'SIX {tile} click="))


if __name__ == '__main__':
    unittest.main()
