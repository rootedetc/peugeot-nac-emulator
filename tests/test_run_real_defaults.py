#!/usr/bin/env python3
"""Verified wins are wired as run-real.sh DEFAULTS, not opt-in env flags.

The owner's 2026-12-12 live run of `./run-real.sh --scale 2` reported three
regressions against the verified evidence lanes: the Settings gear back on the
LEFT sidebar (NAC_RT_COMPOSE / NAC_RT_STATUSBAR_SHOW opt-in), no clock or
temperature in the status bar (NAC_MOCK_VEHICLE_CLOCK opt-in), and a ~3 min
boot with slow tile launches (single-core default, NAC_PROFILE_DET unset).
The fixes existed only as opt-in flags. These tests pin them as overridable
defaults in run-real.sh (`: "${VAR:=value}"` fills only an UNSET slot), pin
the resulting guest entry line against the serial-shell budget, and pin the
honesty/snapshot invariants.

Offline: no QEMU, no firmware bytes touched. vehicle_tested=false,
installable=false.
"""
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_rt3  # noqa: E402
import env_forwarding_audit  # noqa: E402

RUN_REAL = ROOT / 'run-real.sh'

# The verified evidence-lane wins and the exact values they were verified with.
VERIFIED_DEFAULTS = {
    'NAC_RT_SMP': '4',                      # boot benchmark, wave55 slot 1
    'NAC_RT_MEM': '1G',
    'NAC_RT_FAST_BOOT': '1',                # gpt3mhz-astra-fast-1 (64.9s at 1.0x)
    'NAC_PROFILE_DET': '1',                 # b8 det stub, no master-ownership stall
    'NAC_RT_COMPOSE': '1',                  # astra-sidebar-rw-2026-12-12-slot6
    'NAC_RT_STATUSBAR_SHOW': '1',           # astra-sidebar-rw-2026-12-12-slot6
    'NAC_MOCK_VEHICLE_CLOCK': '1',          # G3 clock+temp in the status bar
    'NAC_RT_DATETIME_DISP': '1',            # G3 DateTimeDisp PCL fixture gate
    'NAC_RT_VEHICLE_KIND': 'ice',           # astra-ice-drive-2026-12-12-slot2
    'NAC_RT_DRIVE_OBC': '1',                # astra-ice-drive-2026-12-12-slot2
    'NAC_RT_MMS_SERVICE': '1',              # mms-service-optin-2026-12-11-slot8
    'NAC_TILE_MMS_MODE': 'jukebox',         # astra-mms-jukebox-2026-12-12-slot6
}

# HOME-delivery diagnostics: deliberately NOT defaulted (no verified default
# value). As NAC_HOME_* names they would ride the export preamble, never the
# entry line -- pinned by test_nac_home_diagnostics_stay_on_the_preamble.
HOME_DIAG_NAMES = ('NAC_HOME_HKS', 'NAC_HOME_SSW', 'NAC_HOME_VUC')

BEGIN_MARK = '# ---- verified defaults ('
END_MARK = '# ---- end verified defaults'

DEFAULT_LINE_RE = re.compile(r'^: "\$\{([A-Za-z_][A-Za-z_0-9]*):=([^}]*)\}"$')


def defaults_block(text=None):
    """The literal verified-defaults block from run-real.sh (marker-delimited)."""
    text = RUN_REAL.read_text() if text is None else text
    lines = text.splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(BEGIN_MARK))
    end = next(i for i, l in enumerate(lines) if l.startswith(END_MARK))
    return '\n'.join(lines[start:end + 1])


def parsed_defaults(text=None):
    """{name: value} from the `: "${NAME:=value}"` lines of the block."""
    got = {}
    for line in defaults_block(text).splitlines():
        m = DEFAULT_LINE_RE.match(line.strip())
        if m:
            got[m.group(1)] = m.group(2)
    return got


def run_block_env(extra_env=None):
    """Execute the block with sh and return the resulting exported env."""
    env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin')}
    env.update(extra_env or {})
    out = subprocess.run(['/bin/sh', '-c', defaults_block() + '\nenv'],
                         env=env, check=True, capture_output=True, text=True)
    exported = {}
    for line in out.stdout.splitlines():
        name, _, value = line.partition('=')
        exported[name] = value
    return exported


class DefaultsWired(unittest.TestCase):
    def test_sh_n_parses(self):
        proc = subprocess.run(['sh', '-n', str(RUN_REAL)], capture_output=True,
                              text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_all_verified_defaults_present_with_verified_values(self):
        self.assertEqual(VERIFIED_DEFAULTS, parsed_defaults())

    def test_defaults_use_the_override_idiom(self):
        # Every verified default must be wired with the `${VAR:=value}` idiom
        # (fills only an unset slot), not a hard `export X=1`.
        block = defaults_block()
        for name, value in VERIFIED_DEFAULTS.items():
            self.assertIn(f': "${{{name}:={value}}}"', block,
                          f'{name} must default via : "${{{name}:={value}}}"')
        # and none of them may also be hard-wired anywhere else in the script
        for name, value in VERIFIED_DEFAULTS.items():
            for m in re.finditer(rf'^export {name}=(.+)$', RUN_REAL.read_text(),
                                 re.M):
                self.assertNotEqual(
                    m.group(1).strip().strip('"'), value,
                    f'{name} is hard-wired to {value} with export; use the '
                    'verified-defaults block so callers can override')

    def test_defaults_set_when_env_unset(self):
        exported = run_block_env()
        for name, value in VERIFIED_DEFAULTS.items():
            self.assertEqual(exported.get(name), value,
                             f'{name} not exported with its verified default')

    def test_defaults_remain_overridable(self):
        overrides = {name: 'caller-value' for name in VERIFIED_DEFAULTS}
        exported = run_block_env(overrides)
        for name in VERIFIED_DEFAULTS:
            self.assertEqual(exported.get(name), 'caller-value',
                             f'caller-set {name} was clobbered by the default')


class GuestEntryLineBudget(unittest.TestCase):
    """The serial shell accepts ~1015 bytes on the entry line (qemu_rt3).

    Simulate exactly what the default run-real.sh lane hands to
    tools/qemu_rt3.py: every exported NAC_* name it forwards (classified with
    tools/env_forwarding_audit.py against the real forwarding lists), plus the
    NAC_RT_EPOCH qemu_rt3 always adds itself.
    """

    @classmethod
    def setUpClass(cls):
        cls.prefixed, cls.verbatim = env_forwarding_audit.forward_lists(
            ROOT / 'tools' / 'qemu_rt3.py')
        cls.diag_prefixes = env_forwarding_audit.diag_prefixes(
            ROOT / 'tools' / 'qemu_rt3.py')
        text = RUN_REAL.read_text()
        # `export NAME=value` / `export A=1 B=2` lines with literal values.
        # Lines carrying a `$` are lane-conditional or host-only and are
        # skipped, so the simulation can only OVERSTATE the real entry line
        # (never understate it).
        env = {}
        for m in re.finditer(
                r'^export ((?:[A-Za-z_][A-Za-z_0-9]*=(?:"[^"$]*"|[^\s$]+)'
                r'(?: |$))+)$', text, re.M):
            for pair in re.finditer(
                    r'([A-Za-z_][A-Za-z_0-9]*)=("[^"$]*"|[^\s$]+)', m.group(1)):
                env[pair.group(1)] = pair.group(2).strip('"')
        # `export NAME="${NAME:-default}"` lines: the resolved default.
        for m in re.finditer(
                r'^export ([A-Za-z_][A-Za-z_0-9]*)="\$\{[A-Za-z_][A-Za-z_0-9]*'
                r':-([^}]*)\}"', text, re.M):
            env[m.group(1)] = m.group(2)
        # The verified defaults (same values the block resolves to).
        env.update(VERIFIED_DEFAULTS)
        env.update(NAC_RT_PORT='5755', NAC_RT_HMI_PORT='5755',
                   NAC_RT_APP_PORT_BASE='5756', NAC_TILE_PORT_BASE='5755',
                   NAC_RT_TRACE_HMI='1', NAC_RT_STATUSBAR_REPARENT='1',
                   NAC_RT_STATUSBAR_SHARED_LAYOUT='1')
        # Keep only what qemu_rt3 actually forwards into the guest.
        assignments = {}
        for name, value in env.items():
            if name in cls.verbatim:
                assignments[name] = value
            elif name.startswith('NAC_RT_') and name[len('NAC_RT_'):] in cls.prefixed:
                assignments[name] = value
        # qemu_rt3 always adds the host wall-clock epoch (10 digits today).
        assignments['NAC_RT_EPOCH'] = '1750000000'
        cls.assignments = assignments

    def test_every_verified_default_reaches_the_guest(self):
        for name in VERIFIED_DEFAULTS:
            self.assertIn(name, self.assignments,
                          f'{name} is exported by run-real.sh but not '
                          'forwarded by qemu_rt3: the default is inert')

    def test_entry_line_stays_well_under_the_serial_cap(self):
        _pre, inline = qemu_rt3.split_diag_env(self.assignments)
        line = qemu_rt3.guest_entry_command(inline)
        self.assertLess(len(line), qemu_rt3.ENTRY_LINE_LIMIT,
                        'guest entry line over the serial cap')
        # "well under": room for a future NAC_RT_*=value (~40 bytes) plus the
        # longest single assignment, so one more knob cannot strand a boot.
        longest = max(len(k) + len(v) for k, v in inline.items())
        self.assertLessEqual(len(line) + longest + 40,
                             qemu_rt3.ENTRY_LINE_LIMIT)

    def test_diag_export_preamble_lines_stay_short(self):
        pre, _inline = qemu_rt3.split_diag_env(self.assignments)
        for line in qemu_rt3.diag_export_lines(pre):
            self.assertLessEqual(len(line), qemu_rt3.ENTRY_LINE_LIMIT)
        # The two default-carrying preamble families land there, not inline.
        self.assertIn('NAC_TILE_MMS_MODE', pre)
        self.assertIn('NAC_MOCK_VEHICLE_CLOCK', pre)

    def test_nac_home_diagnostics_stay_on_the_preamble(self):
        _pre, inline = qemu_rt3.split_diag_env(
            dict.fromkeys(HOME_DIAG_NAMES, '1'))
        self.assertFalse(inline,
                         'NAC_HOME_* must never ride the 1015-byte entry line')
        # and they stay undefaulted in run-real.sh
        defaults = parsed_defaults()
        for name in HOME_DIAG_NAMES:
            self.assertNotIn(name, defaults)


class CombinedVisuals(unittest.TestCase):
    def combined(self, slot, **overrides):
        src = RUN_REAL.read_text()
        ports = src[src.index('SLOT_PORTS=$('):src.index('MODE=combined')]
        combined = src[src.index('export NAC_RT_MODE=combined'):src.index('echo "run-real.sh: REAL NAC')]
        return subprocess.check_output(
            ['sh', '-ec', ports + defaults_block() + '\n' + combined + '\nenv'],
            cwd=ROOT, env=dict(PATH=os.environ['PATH'], NAC_QEMU_SLOT=str(slot),
                               NAC_TILE_PORT_BASE='5555', **overrides), text=True)

    def test_shared_whd_and_seed_reach_guest(self):
        env = dict(line.split('=', 1) for line in self.combined(3).splitlines())
        prefixed, bare = env_forwarding_audit.forward_lists()
        for key in ('TRACE_HMI', 'STATUSBAR_SHOW', 'STATUSBAR_REPARENT',
                    'STATUSBAR_SHARED_LAYOUT', 'COMPOSE', 'DATETIME_DISP'):
            self.assertIn(key, prefixed)
            self.assertEqual(env['NAC_RT_' + key], '1')
        self.assertIn('NAC_TILE_PORT_BASE', bare)
        self.assertIn('NAC_MOCK_VEHICLE_CLOCK', bare)
        self.assertEqual(env['NAC_MOCK_VEHICLE_CLOCK'], '1')
        disabled = self.combined(3, NAC_RT_STATUSBAR_SHOW='0')
        self.assertNotIn('NAC_RT_STATUSBAR_REPARENT=', disabled)
        self.assertIn('NAC_RT_STATUSBAR_SHARED_LAYOUT=0', disabled)

    def test_guest_tile_ports_focus_and_logs(self):
        import tempfile
        from types import SimpleNamespace
        import nac_tile_router
        import qemu_slots
        script = (ROOT / 'emulator-rt/guest/nac-tile-apps.sh').read_text()
        lookup = script[script.index('_tile_base='):script.index('app_pid()')]
        for slot in (1, 3, 6, 10):
            env = dict(line.split('=', 1) for line in self.combined(slot).splitlines())
            ports = {t: qemu_slots.port_for(t, slot) for t in qemu_slots.LANE_STREAMS}
            focus, logs = [], []
            server = SimpleNamespace(streams=list(ports), stream_ports=ports,
                                     set_focus=focus.append)
            with tempfile.TemporaryDirectory() as tmp:
                router = nac_tile_router.TileRouter(server, tmp, log=logs.append)
                for tile in nac_tile_router.APPS:
                    dial = subprocess.check_output(
                        ['sh', '-ec', lookup + f'\nfield {tile} port'], env=env, text=True)
                    self.assertEqual(int(dial), ports[tile])
                    self.assertTrue(router.launch(tile))
                    self.assertEqual(focus[-1], tile)
                    self.assertIn(f'port={ports[tile]} focus={tile}', logs[-1])


class InvariantsPreserved(unittest.TestCase):
    def test_snapshot_on_is_untouched(self):
        # The guest SD rootfs is opened snapshot=on in qemu_rt3; run-real.sh
        # must not have grown a snapshot=off / writable-firmware path.
        for path in (RUN_REAL, ROOT / 'tools' / 'qemu_rt3.py'):
            src = path.read_text()
            self.assertIn('snapshot=on', src)
            self.assertNotIn('snapshot=off', src)

    def test_honesty_flags_still_printed(self):
        src = RUN_REAL.read_text()
        self.assertIn('vehicle_tested=false', src)
        self.assertIn('installable=false', src)
        # The echo the owner sees on every run carries both flags.
        self.assertRegex(src, r'echo "  vehicle_tested=false\s+installable=false"')

    def test_no_firmware_edits_lurk_behind_the_defaults(self):
        # The defaults block only sets env values; it must not touch the
        # emulator payload or shipped firmware.
        block = defaults_block()
        self.assertNotIn('prepare_rt', block)
        self.assertNotIn('rootfs-sd', block)
        self.assertNotIn('emulator-rt/images', block)


if __name__ == '__main__':
    unittest.main()
