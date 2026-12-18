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
        stage = stage_src.split("if $BB grep -qw 'nac[.]interactive=1'", 1)[1]
        stage = ("if $BB grep -qw 'nac[.]interactive=1'" + stage).split(
            '\n    fi', 1)[0] + '\n    fi\n'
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
            '/proc/sys/kernel/core_pattern', 'pattern').replace('/run/nac-etc-systemd/', './')
        for flag in ('', 'nac.interactive=0', 'nac.interactive=1'):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / 'cmdline').write_text('console=tty ' + flag + '\n')
                out = subprocess.check_output(['sh', '-c', script], cwd=root, text=True)
                enabled = flag.endswith('1')
                self.assertEqual('note=interactive-boot' in out, enabled)
                self.assertEqual((root / 'pattern').exists(), enabled)
                for unit in ('connman', 'bluetooth'):
                    conf = root / f'{unit}.service.d/zz-nac-interactive.conf'
                    self.assertEqual(conf.exists(), enabled)
                    if enabled:
                        self.assertEqual(conf.read_text(), '[Service]\nRestart=no\n')
                # wd_trigger@<pid>.service compresses a 68-100 MB core for every
                # aborting process; interactive masks the template, headless
                # keeps the stock crash-report path untouched.
                mask = root / 'wd_trigger@.service'
                self.assertEqual(mask.is_symlink(), enabled)
                if enabled:
                    self.assertEqual(os.readlink(mask), '/dev/null')
