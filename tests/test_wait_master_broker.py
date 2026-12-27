"""Offline unit tests for the UIFwkMasterProcess /Public/Broker readiness gate."""

from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'emulator-rt/guest/stock-overlay/wait-master-broker.sh'
STAGE = ROOT / 'emulator-rt/guest/stock-overlay/stage.sh'
BOOT_PY = ROOT / 'tools/stock_full_boot.py'


class TestWaitMasterBroker(unittest.TestCase):
    def test_script_exists_and_valid_sh(self):
        self.assertTrue(SCRIPT.is_file(), f'missing {SCRIPT}')
        proc = subprocess.run(['sh', '-n', str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_packed_in_stock_full_boot(self):
        text = BOOT_PY.read_text(encoding='utf-8')
        self.assertIn("'wait-master-broker.sh'", text)

    def test_refreshed_by_the_appended_gal_shim_overlay(self):
        """The stock lane boots a cached base initramfs (rt-stock-full.cpio.gz).

        stage.sh ships the unit with ExecStartPre=/run/nac-full/
        wait-master-broker.sh, so the appended gal-shim overlay must refresh the
        script as a later member; otherwise the script is absent at boot and the
        unit dies with sh exit status 2 (HMIInternalApplication never starts).
        """
        sys.path.insert(0, str(ROOT / 'tools'))
        import build_gal_shim_overlay as overlay
        refreshed = dict(overlay.REFRESHED_SCRIPTS)
        self.assertEqual(
            refreshed.get('nac-full/scripts/wait-master-broker.sh'),
            'wait-master-broker.sh')
        members = overlay.refreshed_script_members()
        self.assertIn('nac-full/scripts/wait-master-broker.sh',
                      [name for name, _ in members])

    def test_wired_in_stage_dropin(self):
        text = STAGE.read_text(encoding='utf-8')
        dropin_marker = 'ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-stock-wayland.conf'
        idx = text.index(dropin_marker)
        snippet = text[idx:idx + 700]
        self.assertIn('ExecStartPre=/bin/sh /run/nac-full/wait-master-broker.sh', snippet)

    def test_waits_until_owner_and_broker_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            state_file = tmp_path / 'calls'
            fake_dbus = tmp_path / 'dbus-send'
            # 1st check: NameHasOwner -> false
            # 2nd check: NameHasOwner -> true, Introspect -> fail
            # 3rd check: NameHasOwner -> true, Introspect -> ok
            fake_dbus.write_text(
                f'#!/bin/sh\n'
                f'n=$(cat "{state_file}" 2>/dev/null || echo 0)\n'
                f'n=$((n + 1))\n'
                f'echo "$n" > "{state_file}"\n'
                f'case "$*" in\n'
                f'  *ListNames*)\n'
                f'    if [ "$n" -eq 1 ]; then echo "   string \\"org.freedesktop.DBus\\""; exit 0; fi\n'
                f'    echo "   string \\"org.freedesktop.DBus\\""\n'
                f'    echo "   string \\"org.ovip.uifwk\\""\n'
                f'    exit 0\n'
                f'    ;;\n'
                f'  *NameHasOwner*)\n'
                f'    if [ "$n" -eq 1 ]; then echo "   boolean false"; exit 0; fi\n'
                f'    echo "   boolean true"; exit 0\n'
                f'    ;;\n'
                f'  *Introspect*)\n'
                f'    if [ "$n" -le 3 ]; then exit 1; fi\n'
                f'    echo "<node/>"; exit 0\n'
                f'    ;;\n'
                f'esac\n'
                f'exit 1\n',
                encoding='utf-8',
            )
            fake_dbus.chmod(0o755)
            # Patch /usr/bin/dbus-send in a copy of the script for hermetic host testing
            test_script = tmp_path / 'wait.sh'
            patched = SCRIPT.read_text(encoding='utf-8').replace(
                '/usr/bin/dbus-send', str(fake_dbus)
            ).replace('sleep 1', ':')
            test_script.write_text(patched, encoding='utf-8')
            env = dict(os.environ, NAC_FULLOS_MASTER_WAIT_SECS='5')
            proc = subprocess.run(['sh', str(test_script)], capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('NAC_FULLOS_MASTER_WAIT ready=1 wait=2s', proc.stdout)

    def test_timeout_exits_zero_with_ready_0(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            fake_dbus = tmp_path / 'dbus-send'
            fake_dbus.write_text(
                '#!/bin/sh\n'
                'case "$*" in\n'
                '  *ListNames*) echo "   string \\"org.freedesktop.DBus\\""; exit 0 ;;\n'
                'esac\n'
                'echo "   boolean false"\n'
                'exit 0\n',
                encoding='utf-8',
            )
            fake_dbus.chmod(0o755)
            test_script = tmp_path / 'wait.sh'
            patched = SCRIPT.read_text(encoding='utf-8').replace(
                '/usr/bin/dbus-send', str(fake_dbus)
            ).replace('sleep 1', ':')
            test_script.write_text(patched, encoding='utf-8')
            env = dict(os.environ, NAC_FULLOS_MASTER_WAIT_SECS='3')
            proc = subprocess.run(['sh', str(test_script)], capture_output=True, text=True, env=env)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn('NAC_FULLOS_MASTER_WAIT ready=0 wait=3s', proc.stdout)


if __name__ == '__main__':
    unittest.main()
