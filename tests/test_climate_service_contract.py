"""Offline contract test for the climate (AC) service entry point.

The ownership note (notes/re/climate-service-ownership-2026-12-06.md) proves
statically that the shipped adaptor registers the bus name
``com.ovip.hmi.ClimateService`` and exports ``/OClimateHMIService`` with
interface ``com.ovip.hmi.ClimateHMIService``. The latter is the interface and
D-Bus activation alias, never an owned name.

This test drives the real guest launcher functions against a tiny stand-in
``dbus-send`` fixture: the fixture answers ``NameHasOwner`` from a real switch
table and records every call. That is enough to prove which name the launcher
waits on and where it sends the show call, without QEMU or a firmware image.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LAUNCHER = REPO / 'emulator-rt' / 'guest' / 'nac-tile-apps.sh'
WITNESS = REPO / 'tools' / 'climate_witness.py'

SERVICE = 'com.ovip.hmi.ClimateService'
ALIAS = 'com.ovip.hmi.ClimateHMIService'
OBJECT_PATH = '/OClimateHMIService'

FAKE_DBUS = r"""#!/bin/sh
printf '%s\n' "$*" >> "$DBUS_CALL_LOG"
case "$*" in
    *NameHasOwner*)
        case "$*" in
            *"string:com.ovip.hmi.ClimateService"*)
                echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
                echo "   boolean true"
                ;;
            *)
                echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
                echo "   boolean false"
                ;;
        esac
        ;;
    *)
        echo "method return sender=:1.1 -> dest=:1.2 reply_serial=2"
        ;;
esac
exit 0
"""


class LauncherContract(unittest.TestCase):
    def setUp(self):
        self.td = Path(tempfile.mkdtemp(prefix='nac-climate-contract-'))
        self.bin = self.td / 'bin'
        self.work = self.td / 'work'
        self.nac = self.td / 'nac'
        self.call_log = self.td / 'dbus-calls.log'
        self.bin.mkdir()
        self.work.mkdir()
        self.nac.mkdir()
        fake = self.bin / 'dbus-send'
        fake.write_text(FAKE_DBUS)
        fake.chmod(0o755)

    def tearDown(self):
        shutil.rmtree(self.td, ignore_errors=True)

    def _run(self, body):
        env = dict(os.environ)
        env.update({
            'PATH': str(self.bin) + os.pathsep + env.get('PATH', ''),
            'DBUS_CALL_LOG': str(self.call_log),
            'NAC_TILE_LIB_ONLY': '1',
            'NAC_TILE_WORK': str(self.work),
            'NAC_TILE_NAC_DIR': str(self.nac),
        })
        # The launcher mirrors the decisive climate markers to /dev/console
        # (cconsole). On the owner Mac that node is writable by the user; on a
        # non-root Linux host it is not, and since the script runs with `set -e`
        # the redirection failure aborts the body before any D-Bus assertion can
        # run (measured: "cannot create /dev/console: Permission denied"). Skip
        # ONLY the console mirror when the node is not writable: the D-Bus
        # destination/interface assertions this class makes are unchanged, and a
        # writable /dev/console (the Mac lane) still exercises the real function.
        guard = 'if [ ! -w /dev/console ]; then cconsole() { :; }; fi\n'
        script = 'set -e\n. "$LAUNCHER"\n' + guard + body
        return subprocess.run(
            ['/bin/sh', '-c', script],
            env=dict(env, LAUNCHER=str(LAUNCHER)),
            capture_output=True, text=True)

    def test_show_domain_sends_to_the_owned_name_with_the_hmi_interface(self):
        r = self._run(
            'show_domain climate "$CLIMATE_SERVICE" "$CLIMATE_PATH" '
            '"$CLIMATE_ALIAS.sltShowClimateScreen" int32:0\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        calls = self.call_log.read_text()
        self.assertIn('--dest=' + SERVICE, calls)
        self.assertIn(OBJECT_PATH, calls)
        self.assertIn(ALIAS + '.sltShowClimateScreen', calls)
        self.assertIn('int32:0', calls)
        # The alias is the interface name, never the destination.
        self.assertNotIn('--dest=' + ALIAS, calls)
        self.assertIn('NAC_TILE_APP_SHOW tile=climate', r.stdout)

    def test_ownership_probe_asks_for_the_owned_name(self):
        r = self._run(
            'name_owned "$CLIMATE_SERVICE" && echo OWNED_EXPECTED\n'
            'if name_owned "$CLIMATE_ALIAS"; then echo OWNED_ALIAS; '
            'else echo NOT_OWNED_ALIAS; fi\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('OWNED_EXPECTED', r.stdout)
        self.assertIn('NOT_OWNED_ALIAS', r.stdout)
        calls = self.call_log.read_text()
        self.assertIn('string:' + SERVICE, calls)
        self.assertIn('string:' + ALIAS, calls)

    def test_climate_branch_waits_and_shows_on_the_owned_name(self):
        s = LAUNCHER.read_text()
        branch = s.split('    climate)\n', 1)[1].split('\n    nav)', 1)[0]
        self.assertIn('owner_or_fail climate "$CLIMATE_SERVICE"', branch)
        self.assertIn('show_domain climate "$CLIMATE_SERVICE" "$CLIMATE_PATH"',
                      branch)
        self.assertIn('"$CLIMATE_ALIAS.sltShowClimateScreen" int32:0', branch)
        self.assertNotIn('owner_or_fail climate com.ovip.hmi.ClimateHMIService',
                         branch)

    def test_defaults_match_the_static_re_result(self):
        s = LAUNCHER.read_text()
        self.assertIn(
            'CLIMATE_SERVICE=${NAC_TILE_CLIMATE_SERVICE:-'
            'com.ovip.hmi.ClimateService}', s)
        self.assertIn(
            'CLIMATE_ALIAS=${NAC_TILE_CLIMATE_ALIAS:-'
            'com.ovip.hmi.ClimateHMIService}', s)


class WitnessContract(unittest.TestCase):
    def test_witness_prints_the_service_contract(self):
        s = WITNESS.read_text()
        self.assertIn(SERVICE, s)
        self.assertIn(ALIAS, s)
        self.assertIn('owned_expected', s)
        self.assertIn('climate-service-', s)

    def test_service_verdict_reads_the_guest_report(self):
        sys.path.insert(0, str(REPO / 'tools'))
        import climate_witness  # noqa: PLC0415
        lines = [
            'NAC_TILE_CLIMATE_BUS expected=%s alias=%s' % (SERVICE, ALIAS),
            'NAC_TILE_CLIMATE_OWNER name=%s owned=1' % SERVICE,
            'NAC_TILE_CLIMATE_OWNER name=%s owned=0' % ALIAS,
        ]
        self.assertEqual(climate_witness._service_verdict(lines), (True, False))
        self.assertEqual(climate_witness._service_verdict([]), (None, None))
        self.assertEqual(
            climate_witness._service_verdict(
                ['NAC_TILE_CLIMATE_OWNER name=%s owned=0' % SERVICE]),
            (False, None))

    def test_service_verdict_is_not_overwritten_by_the_owner_pid_line(self):
        # B21 repro, verbatim from
        # evidence/wave5-climate-b4-a2-2026-12-09/service-verdict-repro.txt:
        # OWNER_PID contains 'NAC_TILE_CLIMATE_OWNER' as a substring and has a
        # name= token but no owned=, so the old substring match overwrote the
        # real owned=1 with None == '1' -> False (the driver printed
        # owned_expected=False while its own evidence said owned=1).
        sys.path.insert(0, str(REPO / 'tools'))
        import climate_witness  # noqa: PLC0415
        lines = [
            'NAC_TILE_CLIMATE_OWNER name=%s owned=1' % SERVICE,
            'NAC_TILE_CLIMATE_OWNER_PID name=%s    uint32 3120' % SERVICE,
            'NAC_TILE_CLIMATE_OWNER name=%s owned=0' % ALIAS,
            'NAC_TILE_CLIMATE_OWNER name=%s owned=1' % SERVICE,
            'NAC_TILE_CLIMATE_OWNER_PID name=%s    uint32 3120' % SERVICE,
            'NAC_TILE_CLIMATE_OWNER name=%s owned=0' % ALIAS,
        ]
        self.assertEqual(climate_witness._service_verdict(lines), (True, False))

    def test_service_lines_are_saved_verbatim(self):
        sys.path.insert(0, str(REPO / 'tools'))
        import climate_witness  # noqa: PLC0415
        lines = [
            'noise',
            'NAC_TILE_CLIMATE_BUS expected=%s alias=%s' % (SERVICE, ALIAS),
            'NAC_TILE_START_BEGIN tile=climate mode=start',
        ]
        got = climate_witness._climate_service(lines)
        self.assertEqual(got, lines[1:])


if __name__ == '__main__':
    unittest.main()
