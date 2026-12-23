"""Offline checks: no guest, devices or host sysctls touched."""
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'


class InteractiveBoot(unittest.TestCase):
    def test_arm_framebuffer_layout(self):
        src = ROOT / 'emulator-rt/guest-src/nac_boot_splash.c'
        subprocess.run(['cc', '-std=c11', '-fsyntax-only', '-x', 'c', '-'],
                       input=f'''#include "{src}"
#include <stddef.h>
_Static_assert(sizeof(struct nac_fb_var_screeninfo) == 160, "full ioctl copy");
_Static_assert(offsetof(struct nac_fb_fix_screeninfo, line_length) == 44, "stride");
_Static_assert(sizeof(struct nac_fb_fix_screeninfo) == 68, "ARM32 fixed record");
''', text=True, check=True)

    def test_interactive_only(self):
        stage_src = (OVERLAY / 'stage.sh').read_text()

        def stage_block(marker):
            start = stage_src.index(marker)
            end = stage_src.index('\n    fi', start) + len('\n    fi\n')
            return stage_src[start:end]

        stage = (stage_block("if $BB grep -qw 'nac[.]interactive=1'")
                 + stage_block("if $BB grep -qw 'nac[.]core_null=1'"))
        prepare = (OVERLAY / 'prepare.sh').read_text().split('# Interactive TCG only:')[1]
        prepare = prepare[prepare.index('if /bin/busybox'):].split('\nfi', 1)[0] + '\nfi\n'
        capture = (ROOT / 'tools/carplay-wireless-harness/guest-setup.sh').read_text()
        capture = capture[capture.index("if grep -qw 'nac[.]interactive=1'"):].split('elif [ -x /tmp/nac/cwh_capture ]', 1)[0] + 'fi\n'
        # The initramfs busybox only symlinks mount/mkdir/sed/modprobe/sh/ash;
        # any other applet MUST be called as `$BB <applet>`. A bare `printf`
        # (even after `&&`, which is where 468c9b9c put it) failed with
        # "printf: not found" while the redirection still created an EMPTY
        # Restart=no drop-in, so every interactive boot kept the storm.
        for applet in ('printf', 'ln', 'mkdir', 'cat', 'grep', 'sed', 'cp',
                       'rm', 'mount', 'chmod', 'ls', 'chown', 'awk', 'tr'):
            stripped = re.sub(rf'\$BB {applet}\b', '', stage)
            self.assertIsNone(
                re.search(rf'(?<![\w.-]){applet}\s', stripped),
                f'stage.sh must call {applet} as $BB {applet}')
        script = ('say() { echo "$@"; }\n' + stage + prepare + capture).replace(
            '$BB ', '').replace('/bin/busybox ', '').replace('/proc/cmdline', 'cmdline').replace(
            '/proc/sys/kernel/core_pattern', 'pattern').replace(
            '/run/nac-etc-systemd/', './').replace('/run/sysctl.d', './sysctl.d')
        # nac-headed-v5: Restart=no did not stop the storming because stock
        # D-Bus activation and Wants= re-trigger those units, and
        # systemd-sysctl re-applied the stock core_pattern after prepare.sh.
        # Both need a unit mask / a sysctl.d file, headless keeps stock.
        cases = (
            ('', False, False, False),
            ('nac.interactive=0', False, False, False),
            ('nac.interactive=1', True, False, True),
            ('nac.interactive=1 nac.bt_hci=1', True, True, True),
            ('nac.core_null=1', False, False, True),
        )
        for flag, masked, bt_hci, core in cases:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / 'cmdline').write_text('console=tty ' + flag + '\n')
                out = subprocess.check_output(['sh', '-c', script], cwd=root, text=True)
                self.assertEqual('note=interactive-boot' in out, masked)
                self.assertEqual('NAC_FULLOS_STAGE_CORE_POLICY' in out,
                                 'nac.core_null=1' in flag)
                # prepare.sh's direct write, and the sysctl.d file that survives
                # the later systemd-sysctl ("Apply Kernel Variables") run.
                self.assertEqual((root / 'pattern').exists(), core)
                if core:
                    self.assertEqual((root / 'pattern').read_text(), '/dev/null\n')
                conf = root / 'sysctl.d/99-nac-interactive.conf'
                self.assertEqual(conf.exists(), core)
                if core:
                    self.assertEqual(conf.read_text(), 'kernel.core_pattern = /dev/null\n')
                # wd_trigger@<pid>.service compresses a 68-100 MB core for every
                # aborting process; interactive masks the template, headless
                # keeps the stock template but core_pattern discards the core.
                mask = root / 'wd_trigger@.service'
                self.assertEqual(mask.is_symlink(), masked)
                if masked:
                    self.assertEqual(os.readlink(mask), '/dev/null')
                # connman/bluetooth are masked in the interactive lane and in
                # the headless stock-UI lane (nac.core_null=1): in both the
                # mock connection hook owns net.connman and there is no HCI
                # responder unless nac.bt_hci=1, and each stock restart printed
                # ~10 console lines under TCG. wd_trigger@ is masked only in
                # the interactive lane; core_null already discards cores.
                masked_net = masked or 'nac.core_null=1' in flag
                for unit, want in (('connman.service', masked_net),
                                   ('bluetooth.service', masked_net and not bt_hci)):
                    mask = root / unit
                    self.assertEqual(mask.is_symlink(), want, unit)
                    if want:
                        self.assertEqual(os.readlink(mask), '/dev/null', unit)
                if bt_hci:
                    self.assertIn('bt=stock', out)
                elif masked_net:
                    self.assertIn('bt=masked', out)

    def test_headless_stock_ui_sets_core_null(self):
        run = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertIn('append="$append nac.core_null=1"', run)
        self.assertIn('elif [ "$stock_ui" = 1 ]; then', run)

    def test_connmand_owner_survives_the_mask(self):
        """A masked connman.service must not remove the connection stack."""
        hook = (ROOT / 'emulator-rt/guest/services.d/40-nav-internet.sh').read_text()
        self.assertIn('NAC_MOCK_NET_CONNMAN=${NAC_MOCK_NET_CONNMAN:-1}', hook)
        self.assertIn('/usr/sbin/connmand -n -r', hook)
        unit = (OVERLAY / 'run/systemd/system/nac-mock-net.service').read_text()
        self.assertIn('. /run/nac-full/mocks/40-nav-internet.sh', unit)
        stage = (OVERLAY / 'stage.sh').read_text()
        self.assertIn('ln -sfn /dev/null /run/nac-etc-systemd/connman.service', stage)

    def test_bt_hci_cmdline_flag(self):
        """run-native-qemu.sh must signal the HCI responder on the cmdline."""
        run = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertIn('append="$append nac.bt_hci=1"', run)
        self.assertIn('if [ "$bt_hci" = 1 ]; then', run)
        stage = (OVERLAY / 'stage.sh').read_text()
        self.assertIn("if $BB grep -qw 'nac[.]bt_hci=1' /proc/cmdline; then", stage)
