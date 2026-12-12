"""Host-only tests for tools/build_qemu_gpt3mhz.sh + the GPT 3 MHz patch.

Context: notes/re/gpt-clock-audit-2026-12-12.md (measured guest-clock skew
38x-46x) and notes/UPSTREAM-WATCH-2026-12-12.md section 1.2 (upstream fix,
mxtpasontop/psa_NAC-emulator commit cca5b766). The builder must stay
host-only: it never runs QEMU, never touches firmware/, and its --dry-run
must not clone, patch or build anything.

These tests validate:
* shell syntax (sh -n),
* --dry-run behaviour (plan printed, exact gated invocation printed, no
  directories created, no network or compile attempted),
* the patch: single hunk, single file (hw/timer/imx_gpt.c), the one-line
  imx6_gpt_clocks[2] CLK_IPG_HIGH -> CLK_HIGH_DIV change, and that it
  applies cleanly (patch -p1) to the real QEMU v11.1.0 source context,
* zero firmware edits: no firmware/QML/binary path appears in the patch
  or the builder.
"""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'tools' / 'build_qemu_gpt3mhz.sh'
PATCH = ROOT / 'tools' / 'patches' / 'qemu-imx6-gpt-3mhz.patch'

# The exact hw/timer/imx_gpt.c context as shipped in QEMU v11.1.0
# (raw.githubusercontent.com/qemu/qemu/v11.1.0/hw/timer/imx_gpt.c
# lines 97-103), which the patch's hunk must match.
QEMU_V11_1_CONTEXT = """\
static const IMXClk imx6_gpt_clocks[] = {
    CLK_NONE,      /* 000 No clock source */
    CLK_IPG,       /* 001 ipg_clk, 532MHz*/
    CLK_IPG_HIGH,  /* 010 ipg_clk_highfreq */
    CLK_EXT,       /* 011 External clock */
    CLK_32k,       /* 100 ipg_clk_32k */
    CLK_HIGH_DIV,  /* 101 reference clock / 8 */
"""


def run_script(args, env_extra=None, cwd=None):
    env = dict(os.environ)
    env.update(env_extra or {})
    return subprocess.run(
        ['sh', str(SCRIPT)] + args, capture_output=True, text=True,
        env=env, cwd=str(cwd or ROOT), timeout=120)


class SyntaxTests(unittest.TestCase):
    def test_shell_syntax_is_valid(self):
        r = subprocess.run(['sh', '-n', str(SCRIPT)],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(0, r.returncode, r.stderr)

    def test_script_is_executable_and_posix_sh(self):
        self.assertTrue(os.access(SCRIPT, os.X_OK))
        shebang = SCRIPT.read_text().splitlines()[0]
        self.assertEqual('#!/bin/sh', shebang)


class DryRunTests(unittest.TestCase):
    """--dry-run validates the whole plan without cloning or compiling."""

    def run_dry_run(self, home, src, dest):
        return run_script(
            ['--dry-run', '--tag', 'v11.1.4', '--src', str(src),
             '--dest', str(dest)],
            env_extra={'HOME': str(home), 'QEMU_JOBS': '4'})

    def test_dry_run_exits_zero_and_prints_the_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            r = self.run_dry_run(home, home / 'src', home / 'out')
            self.assertEqual(0, r.returncode, r.stderr)
            out = r.stdout + r.stderr
            for needle in (
                'git clone',                      # step 1: source checkout
                'patches/qemu-imx6-gpt-3mhz.patch',  # step 2: the GPT fix
                'configure --target-list=arm-softmmu',  # step 3
                'make -C', 'qemu-system-arm',     # step 4
                'dry-run',                        # explicit nothing-built marker
            ):
                self.assertIn(needle, out, needle)

    def test_dry_run_creates_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            src = home / 'qemu-src'
            dest = home / 'nac-qemu-gpt3mhz'
            r = self.run_dry_run(home, src, dest)
            self.assertEqual(0, r.returncode, r.stderr)
            self.assertFalse(src.exists(), 'dry-run must not clone')
            self.assertFalse(dest.exists(), 'dry-run must not create the output dir')
            self.assertFalse((home / 'build-arm').exists())

    def test_dry_run_prints_exact_gated_invocations(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp)
            dest = home / 'nac-qemu-gpt3mhz'
            r = self.run_dry_run(home, home / 'src', dest)
            out = r.stdout
            self.assertIn('NAC_QEMU="%s/qemu-system-arm" sh tools/qemu_gate.sh'
                          % dest, out)
            self.assertIn('tools/bench_boot.py', out)
            self.assertIn('tools/six_tile_witness.py', out)
            # The gate is mandatory: no ungated qemu-system-arm invocation.
            for line in out.splitlines():
                if 'qemu-system-arm' in line and 'qemu_gate.sh' not in line \
                        and 'NAC_QEMU=' in line:
                    self.fail('ungated invocation printed: %s' % line)

    def test_default_tag_follows_host_qemu_version(self):
        r = run_script(['--dry-run'], env_extra={'QEMU_JOBS': '2'})
        self.assertEqual(0, r.returncode, r.stderr)
        m = re.search(r'^  tag:     (v\S+)', r.stdout, re.M)
        self.assertIsNotNone(m, r.stdout)
        # Either the host qemu-system-arm version (v11.1.4 here) or the
        # documented fallback when no host binary exists (v11.1.0).
        self.assertTrue(re.fullmatch(r'v\d+\.\d+\.\d+', m.group(1)),
                        'tag must be a QEMU release tag, got %s' % m.group(1))
        host = shutil.which('qemu-system-arm')
        if host:
            ver = subprocess.run([host, '--version'], capture_output=True,
                                 text=True, timeout=60).stdout
            vm = re.search(r'version (\d+\.\d+\.\d+)', ver)
            if vm:
                self.assertEqual('v' + vm.group(1), m.group(1))

    def test_unknown_option_fails_cleanly(self):
        r = run_script(['--no-such-flag'])
        self.assertEqual(2, r.returncode)
        self.assertIn('unknown option', r.stderr)


class PatchContentTests(unittest.TestCase):
    def test_patch_targets_hw_timer_imx_gpt_c_only(self):
        text = PATCH.read_text()
        targets = {re.sub(r'^[ab]/', '', t)
                   for t in re.findall(r'^[-+]{3} (\S+)', text, re.M)}
        self.assertEqual({'hw/timer/imx_gpt.c'}, targets,
                         'patch must touch exactly hw/timer/imx_gpt.c')

    def test_patch_is_one_hunk_changing_one_line(self):
        text = PATCH.read_text()
        hunks = re.findall(r'^@@ -\d+(?:,\d+)? \+\d+(?:,\d+)? @@', text, re.M)
        self.assertEqual(1, len(hunks), 'expected a single 1-line hunk')
        removed = re.findall(r'^-(?!-).+$', text, re.M)
        added = re.findall(r'^\+(?!\+).+$', text, re.M)
        # One removed line and one added line (file headers excluded).
        self.assertEqual(1, len(removed), removed)
        self.assertEqual(1, len(added), added)
        self.assertIn('CLK_IPG_HIGH', removed[0])
        self.assertIn('CLK_HIGH_DIV', added[0])

    def test_changed_line_is_imx6_gpt_clocks_index_2(self):
        text = PATCH.read_text()
        self.assertIn('imx6_gpt_clocks[]', text)
        # The hunk context must contain the two neighbouring source-2 table
        # entries so the change can only be imx6_gpt_clocks[2].
        self.assertIn('CLK_IPG,       /* 001 ipg_clk, 532MHz*/', text)
        self.assertIn('CLK_EXT,       /* 011 External clock */', text)
        # The 3 MHz rationale must be stated (CLK_HIGH_DIV = ref clock / 8).
        self.assertIn('(3 MHz)', text)

    def test_patch_applies_to_real_qemu_v11_1_0_source_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / 'hw' / 'timer'
            target.mkdir(parents=True)
            (target / 'imx_gpt.c').write_text(QEMU_V11_1_CONTEXT)
            r = subprocess.run(
                ['patch', '-p1', '--dry-run', '--forward', '-i', str(PATCH),
                 '-d', tmp],
                capture_output=True, text=True, timeout=60)
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            # Apply for real and assert the resulting table.
            r2 = subprocess.run(
                ['patch', '-p1', '--forward', '-i', str(PATCH), '-d', tmp],
                capture_output=True, text=True, timeout=60)
            self.assertEqual(0, r2.returncode, r2.stdout + r2.stderr)
            fixed = (target / 'imx_gpt.c').read_text()
            self.assertIn('CLK_HIGH_DIV,  /* 010 reference clock / 8 (3 MHz) */',
                          fixed)
            self.assertNotIn('CLK_IPG_HIGH,  /* 010 ipg_clk_highfreq */',
                             fixed)
            self.assertIn('CLK_HIGH_DIV,  /* 101 reference clock / 8 */',
                          fixed, 'index 5 must stay untouched')


class NoFirmwareEditsTests(unittest.TestCase):
    """The lane edits the emulator's source at build time, nothing else."""

    FORBIDDEN = re.compile(
        r'firmware/|\.QML|\.qml|rootfs|\.img|\.qcow2|NAND|eMMC|SWL',
        re.IGNORECASE)

    def test_patch_and_builder_mention_no_firmware_or_image_paths(self):
        for path in (PATCH, SCRIPT):
            text = path.read_text()
            for line in text.splitlines():
                # The builder's header comment states the no-firmware rule;
                # allow the words themselves there, forbid path-like uses.
                if re.match(r'^\s*#', line) and 'firmware/' in line.lower():
                    # "never touches firmware/" in a comment is a rule, ok.
                    self.assertNotRegex(
                        line.replace('never touches', '').replace(
                            'no firmware,', ''),
                        r'(cp|mv|dd|write|install).{0,40}firmware/', line)
                elif self.FORBIDDEN.search(line):
                    self.fail('%s mentions firmware/image path: %s'
                              % (path.name, line))

    def test_builder_only_writes_into_src_and_dest(self):
        text = SCRIPT.read_text()
        for cp in re.findall(r'^\s*(?:mkdir -p \S+ && )?cp .*$', text, re.M):
            self.assertIn('BUILD_DIR', cp, 'cp must read the built binary')
            self.assertTrue('DEST' in cp or 'BIN' in cp,
                            'cp must target the chosen output dir')


if __name__ == '__main__':
    unittest.main()
