#!/usr/bin/env python3
"""Offline tests for the opt-in CarPlay display profiles (T-CARPLAY-7).

No QEMU, no guest, no phone: pure host-side checks of
  * tools/carplay_profiles.py  (canonical profile table + env resolver)
  * emulator-rt/guest-src/nac_carplay_profile.c  (guest shim source; its
    embedded profile table must match the Python table)
  * the shipped libCarPlayAL.so.1.0.0 dynsym (stdlib-only ELF32 parser):
    the interposed symbol must exist as STB_GLOBAL STT_FUNC and the library
    must stay interposable (no DT_SYMBOLIC / DT_BIND_NOW / DT_FLAGS NOW)
  * tools/carplay_profile.sh CLI smoke (validate / list / commands)

Honesty invariants: vehicle_tested=false, installable=false; the shim is an
opt-in LD_PRELOAD, no shipped firmware/QML/binary byte is edited.
"""
import os
import re
import struct
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import carplay_profiles as cp  # noqa: E402

ROOTFS = ROOT / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root'
LIB_CARPLAY_AL = ROOTFS / 'usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0'
LIB_CARPLAY_AL_SHA256 = 'd413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377'
SHIM_SRC = ROOT / 'emulator-rt/guest-src/nac_carplay_profile.c'
SHIM_SO = ROOT / 'emulator-rt/guest/libNacCarPlayProfile.so'
SETCLIENTPROPS_SYM = ('_ZN7connsvc7carplay2al28CCarPlayConfigurationManager'
                      '19setClientPropertiesEjjjj')


# ---------------------------------------------------------------- ELF32 (stdlib)
def parse_elf32_dyn(path: Path):
    """Minimal ELF32 LE reader: returns (dynsym [(name, bind, type, value)],
    dynamic tags dict). Enough for dynsym + .dynamic inspection."""
    raw = path.read_bytes()
    assert raw[:4] == b'\x7fELF' and raw[4] == 1 and raw[5] == 1, 'not ELF32 LE'
    (e_shoff,) = struct.unpack_from('<I', raw, 0x20)
    (e_shentsize, e_shnum, e_shstrndx) = struct.unpack_from('<HHH', raw, 0x2E)
    sections = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        name, typ, flags, addr, offset, size, link, info, align, entsize = \
            struct.unpack_from('<10I', raw, off)
        sections.append(dict(name=name, type=typ, addr=addr, offset=offset,
                             size=size, link=link, entsize=entsize))
    shstr = sections[e_shstrndx]
    def secname(s):
        start = shstr['offset'] + s['name']
        end = raw.index(b'\0', start)
        return raw[start:end].decode()
    for s in sections:
        s['sname'] = secname(s)
    dynsym = next(s for s in sections if s['sname'] == '.dynsym')
    dynstr = next(s for s in sections if s['sname'] == '.dynstr')
    syms = []
    n = dynsym['size'] // 16
    for i in range(n):
        off = dynsym['offset'] + i * 16
        st_name, st_value, st_size, st_info, st_other, st_shndx = \
            struct.unpack_from('<IIIBBH', raw, off)
        start = dynstr['offset'] + st_name
        end = raw.index(b'\0', start)
        syms.append((raw[start:end].decode(), st_info >> 4, st_info & 0xF,
                     st_value, st_shndx))
    tags = {}
    dyn = next((s for s in sections if s['sname'] == '.dynamic'), None)
    if dyn:
        i = 0
        while True:
            tag, val = struct.unpack_from('<II', raw, dyn['offset'] + i * 8)
            i += 1
            if tag == 0:
                break
            tags.setdefault(tag, []).append(val)
    return syms, tags


# ---------------------------------------------------------------- table/resolver
class ResolveTest(unittest.TestCase):
    def test_all_profiles_resolve(self):
        for name, want in cp.PROFILES.items():
            r = cp.resolve_profile({cp.ENV_PROFILE: name})
            self.assertEqual(r['name'], name)
            self.assertTrue(r['active'])
            self.assertFalse(r['errors'])
            for field in ('w', 'h', 'phys_w', 'phys_h'):
                self.assertEqual(r[field], want[field], f'{name}.{field}')

    def test_profile_values_match_spec(self):
        # The agreed table: full=1920x720@292x109, compact=1200x720@292x109,
        # hd=1280x720@292x109, dense=1920x720@153x87.
        self.assertEqual(cp.PROFILES['full'], {'w': 1920, 'h': 720, 'phys_w': 292, 'phys_h': 109})
        self.assertEqual(cp.PROFILES['compact'], {'w': 1200, 'h': 720, 'phys_w': 292, 'phys_h': 109})
        self.assertEqual(cp.PROFILES['hd'], {'w': 1280, 'h': 720, 'phys_w': 292, 'phys_h': 109})
        self.assertEqual(cp.PROFILES['dense'], {'w': 1920, 'h': 720, 'phys_w': 153, 'phys_h': 87})
        self.assertEqual(cp.PANEL, {'w': 1920, 'h': 720, 'phys_w': 292, 'phys_h': 109})

    def test_stock_is_passthrough(self):
        r = cp.resolve_profile({cp.ENV_PROFILE: 'stock'})
        self.assertEqual(r['name'], 'stock')
        self.assertFalse(r['active'])
        for field in cp.ENV_FIELDS:
            self.assertIsNone(r[field])

    def test_unset_env_is_inactive(self):
        r = cp.resolve_profile({})
        self.assertEqual(r['name'], '')
        self.assertFalse(r['active'])

    def test_unknown_profile_fails_safe(self):
        r = cp.resolve_profile({cp.ENV_PROFILE: 'bogus'})
        self.assertEqual(r['name'], '')
        self.assertFalse(r['active'])
        self.assertTrue(any('unknown profile' in e for e in r['errors']))

    def test_explicit_fields_override_profile(self):
        r = cp.resolve_profile({cp.ENV_PROFILE: 'full', 'NAC_CARPLAY_W': '800',
                                'NAC_CARPLAY_PHYS_H': '60'})
        self.assertEqual(r['w'], 800)
        self.assertEqual(r['phys_h'], 60)
        self.assertEqual(r['h'], 720)        # from profile
        self.assertEqual(r['phys_w'], 292)   # from profile

    def test_explicit_only_without_profile(self):
        r = cp.resolve_profile({'NAC_CARPLAY_W': '1024', 'NAC_CARPLAY_H': '600'})
        self.assertEqual(r['name'], '')
        self.assertTrue(r['active'])
        self.assertEqual(r['w'], 1024)
        self.assertEqual(r['h'], 600)
        self.assertIsNone(r['phys_w'])

    def test_invalid_numbers_are_rejected(self):
        for bad in ('0', '8193', 'abc', '12x', '123456', '-5', ' 12'):
            r = cp.resolve_profile({'NAC_CARPLAY_W': bad})
            self.assertIsNone(r['w'], bad)
            self.assertTrue(r['errors'], bad)
            self.assertFalse(r['active'], bad)

    def test_empty_string_is_unset_not_error(self):
        # Both the Python resolver and the C shim treat "" as "not set".
        r = cp.resolve_profile({'NAC_CARPLAY_W': ''})
        self.assertIsNone(r['w'])
        self.assertFalse(r['errors'])
        self.assertFalse(r['active'])

    def test_mm_limits(self):
        self.assertIsNone(cp.resolve_profile({'NAC_CARPLAY_PHYS_W': '2001'})['phys_w'])
        self.assertEqual(cp.resolve_profile({'NAC_CARPLAY_PHYS_W': '2000'})['phys_w'], 2000)
        self.assertIsNone(cp.resolve_profile({'NAC_CARPLAY_PHYS_H': '0'})['phys_h'])

    def test_env_roundtrip_only_set_keys(self):
        r = cp.resolve_profile({cp.ENV_PROFILE: 'hd', 'NAC_CARPLAY_W': '900'})
        self.assertEqual(r['env'], {cp.ENV_PROFILE: 'hd', 'NAC_CARPLAY_W': '900'})


class ShimSourceSyncTest(unittest.TestCase):
    """The C shim's embedded table and limits must match tools/carplay_profiles.py."""

    def test_c_table_matches_python(self):
        src = SHIM_SRC.read_text()
        m = re.search(r'static const struct nac_profile kProfiles\[\] = \{(.*?)\};',
                      src, re.S)
        self.assertIsNotNone(m, 'kProfiles table not found in shim source')
        rows = re.findall(r'\{\s*"(\w+)",\s*(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\s*\}', m.group(1))
        c_table = {name: {'w': int(w), 'h': int(h), 'phys_w': int(pw), 'phys_h': int(ph)}
                   for name, w, h, pw, ph in rows}
        self.assertEqual(c_table, cp.PROFILES)

    def test_c_limits_match_python(self):
        src = SHIM_SRC.read_text()
        self.assertIn('parse_u32(ew, 1, 8192, &g_w)', src)
        self.assertIn('parse_u32(eh, 1, 8192, &g_h)', src)
        self.assertIn('parse_u32(epw, 1, 2000, &g_pw)', src)
        self.assertIn('parse_u32(eph, 1, 2000, &g_ph)', src)
        self.assertEqual(cp.LIMITS, {'w': (1, 8192), 'h': (1, 8192),
                                     'phys_w': (1, 2000), 'phys_h': (1, 2000)})

    def test_shim_interposes_the_right_symbol(self):
        src = SHIM_SRC.read_text()
        self.assertIn(SETCLIENTPROPS_SYM, src)
        self.assertIn('NAC_CARPLAY_PROFILE_APPLIED', src)
        self.assertIn('NAC_CARPLAY_PROFILE_LOADED', src)
        self.assertIn('dlsym((void *)-1, SETCLIENTPROPS_SYM)', src)


class ShippedLibTest(unittest.TestCase):
    """Prove (offline, on the shipped bytes) that LD_PRELOAD interposition of
    setClientProperties is possible."""

    @classmethod
    def setUpClass(cls):
        if not LIB_CARPLAY_AL.is_file():
            raise unittest.SkipTest('firmware rootfs not unpacked')
        cls.syms, cls.tags = parse_elf32_dyn(LIB_CARPLAY_AL)

    def test_lib_sha256_pinned(self):
        import hashlib
        digest = hashlib.sha256(LIB_CARPLAY_AL.read_bytes()).hexdigest()
        self.assertEqual(digest, LIB_CARPLAY_AL_SHA256)

    def test_interposed_symbol_is_global_func(self):
        hits = [s for s in self.syms if s[0] == SETCLIENTPROPS_SYM]
        self.assertEqual(len(hits), 1, 'symbol must appear exactly once in .dynsym')
        _, bind, typ, value, shndx = hits[0]
        self.assertEqual(bind, 1, 'STB_GLOBAL')   # 1 = GLOBAL
        self.assertEqual(typ, 2, 'STT_FUNC')      # 2 = FUNC
        self.assertEqual(value, 0x37d5e4fc, 'pinned vaddr')
        self.assertNotEqual(shndx, 0, 'must be defined, not undefined')

    def test_lib_is_interposable(self):
        # No DT_SYMBOLIC (30), no DT_BIND_NOW (24), no DT_FLAGS (30) with
        # DF_NOW/DF_BIND_NOW => lazy PLT lookup => LD_PRELOAD wins.
        self.assertNotIn(30, self.tags, 'DT_SYMBOLIC present')
        self.assertNotIn(24, self.tags, 'DT_BIND_NOW present')
        flags = self.tags.get(0x1E, [])  # DT_FLAGS
        for f in flags:
            self.assertFalse(f & 0x8 or f & 0x2, 'DF_BIND_NOW/DF_NOW set')

    def test_other_useful_exported_symbols(self):
        names = {s[0] for s in self.syms}
        for sym in (
            '_ZN7connsvc7carplay2al20CCarPlayManagerModel13setScreenSizeEjj',
            '_ZN7connsvc7carplay2al20CCarPlayManagerModel13configureDipoEv',
            '_ZN7connsvc7carplay2al18CCarPlayScreenType13setScreenTypeENS1_10eEcranTypeERjS4_',
        ):
            self.assertIn(sym, names)


@unittest.skipUnless(SHIM_SO.is_file(), 'shim not built (run tools/prepare_rt.py)')
class BuiltShimTest(unittest.TestCase):
    def test_shim_exports_the_symbol(self):
        syms, _ = parse_elf32_dyn(SHIM_SO)
        hits = [s for s in syms if s[0] == SETCLIENTPROPS_SYM and s[4] != 0]
        self.assertEqual(len(hits), 1, 'shim must define the interposed symbol')
        self.assertEqual(hits[0][1], 1, 'STB_GLOBAL')
        self.assertEqual(hits[0][2], 2, 'STT_FUNC')


REPORT_SH = ROOT / 'emulator-rt/guest/stock-overlay/report.sh'


class StockLaneWiringTest(unittest.TestCase):
    """The emulator dry-run reads its proof from the serial console, so the
    stock-lane wiring that emits it is pinned here (offline, no QEMU)."""

    def setUp(self):
        self.text = REPORT_SH.read_text()

    def test_profile_branch_polls_for_applied(self):
        # configureDipo -> setClientProperties happens after the HMI adaptor
        # initialises, well past the 8 s stock window; the lane must wait for
        # the marker (bounded), not guess a shorter sleep.
        self.assertIn("_budget=${NAC_FULLOS_CARPLAY_SETTLE:-150}", self.text)
        self.assertIn("grep -q 'NAC_CARPLAY_PROFILE_APPLIED'", self.text)

    def test_guard_state_is_always_reported(self):
        # full-run1 reached the CarPlay block with the app alive but no profile:
        # this line is what distinguishes "env missing" from "shim missing".
        self.assertIn('NAC_FULLOS_CARPLAY_GUARD env=[', self.text)

    def test_shim_resolved_from_both_staging_paths(self):
        self.assertIn('/tmp/nac/libNacCarPlayProfile.so', self.text)
        self.assertIn('/nac/libNacCarPlayProfile.so', self.text)

    def test_profile_markers_are_emitted(self):
        for marker in ('LOADED_COUNT', 'APPLIED_COUNT', 'INVALID_COUNT',
                       'ERROR_COUNT', 'GEOM'):
            self.assertIn(f'NAC_FULLOS_CARPLAY_{marker}', self.text)

    def test_stock_path_keeps_the_8s_window(self):
        # Default lane behaviour must not change: the profile poll is opt-in.
        self.assertIn('sleep "${NAC_FULLOS_CARPLAY_SETTLE:-8}"', self.text)

    def test_geometry_marker_fits_the_uart(self):
        # console.log is the evidence file and the emulated UART wraps at ~80
        # columns, so the widest emitted line must stay below it.
        line = ('NAC_FULLOS_CARPLAY_GEOM '
                'width=1920 height=720 physW=292 physH=109')
        self.assertLess(len(line), 80)
        self.assertIn('NAC_FULLOS_CARPLAY_GEOM $_geom', self.text)


class StockImageWiringTest(unittest.TestCase):
    """tools/stock_full_boot.py bakes the profile into nac-report.service."""

    def setUp(self):
        import stock_full_boot
        self.sfb = stock_full_boot

    def test_env_lines_carry_the_profile(self):
        self.assertEqual(self.sfb.carplay_env_lines({'NAC_CARPLAY_PROFILE': 'full'}),
                         ['NAC_CARPLAY_PROFILE=full'])

    def test_no_profile_means_no_drop_in(self):
        self.assertEqual(self.sfb.carplay_env_lines({}), [])

    def test_explicit_override_is_forwarded(self):
        lines = self.sfb.carplay_env_lines({'NAC_CARPLAY_W': '1920',
                                            'NAC_CARPLAY_PHYS_H': '109'})
        self.assertEqual(lines, ['NAC_CARPLAY_W=1920',
                                 'NAC_CARPLAY_PHYS_H=109'])

    def test_invalid_profile_refuses_the_build(self):
        with self.assertRaises(SystemExit):
            self.sfb.carplay_env_lines({'NAC_CARPLAY_PROFILE': 'bogus'})

    def test_settle_budget_is_optional_and_validated(self):
        self.assertEqual(self.sfb.carplay_settle_line({}), [])
        self.assertEqual(self.sfb.carplay_settle_line({'NAC_FULLOS_CARPLAY_SETTLE': '240'}),
                         ['NAC_FULLOS_CARPLAY_SETTLE=240'])
        for bad in ('0', '901', 'abc', '1e3', '-5'):
            with self.assertRaises(SystemExit):
                self.sfb.carplay_settle_line({'NAC_FULLOS_CARPLAY_SETTLE': bad})

    def test_unit_gets_the_env_as_a_second_channel(self):
        # The drop-in alone did not reach report.sh in full-run1; the unit file
        # we own is what actually runs, so it must carry the same assignments.
        unit = (ROOT / 'emulator-rt/guest/stock-overlay/run/systemd/system/'
                'nac-report.service').read_text()
        out = self.sfb.carplay_unit_text(
            unit, ['NAC_CARPLAY_PROFILE=full', 'NAC_FULLOS_CARPLAY_SETTLE=240'])
        self.assertIn('[Service]\nEnvironment=NAC_CARPLAY_PROFILE=full\n'
                      'Environment=NAC_FULLOS_CARPLAY_SETTLE=240\n'
                      'Type=oneshot\n', out)
        self.assertIn('ExecStart=/run/nac-full/report.sh', out)
        with self.assertRaises(SystemExit):
            self.sfb.carplay_unit_text('no service section\n', ['X=1'])


WITNESS = ROOT / 'tools/carplay_profile_witness.py'

PASS_CONSOLE = """\
NAC_FULLOS_CARPLAY_PROFILE profile=full preload=/tmp/nac/libNacCarPlayProfile.so
NAC_FULLOS_CARPLAY_SETTLE waited=45s budget=240s
NAC_FULLOS_CARPLAY_DIRECT state=alive pid=2951
NAC_FULLOS_CARPLAY_LOADED_COUNT n=1
NAC_FULLOS_CARPLAY_APPLIED_COUNT n=1
NAC_FULLOS_CARPLAY_INVALID_COUNT n=0
NAC_FULLOS_CARPLAY_ERROR_COUNT n=0
NAC_FULLOS_CARPLAY_GEOM width=1920 height=720 physW=292 physH=109
NAC_FULLOS_REPORT_DONE
"""


class WitnessTest(unittest.TestCase):
    """tools/carplay_profile_witness.py turns a console.log into a verdict."""

    def verdict(self, text: str) -> dict:
        sys.path.insert(0, str(ROOT / 'tools'))
        import carplay_profile_witness as w
        return w.verdict(w.parse(text))

    def test_pass_geometry(self):
        import tempfile
        with tempfile.NamedTemporaryFile('w', suffix='.log', delete=False) as fh:
            fh.write(PASS_CONSOLE)
            path = fh.name
        try:
            r = subprocess.run([sys.executable, str(WITNESS), path],
                               capture_output=True, text=True)
        finally:
            os.unlink(path)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('"verdict": "PASS"', r.stdout)
        self.assertIn('"width": 1920', r.stdout)
        self.assertIn('"physW": 292', r.stdout)

    def test_no_applied_is_no_claim(self):
        text = PASS_CONSOLE.replace('APPLIED_COUNT n=1', 'APPLIED_COUNT n=0')
        text = '\n'.join(line for line in text.splitlines() if 'GEOM' not in line)
        v = self.verdict(text + '\n')
        self.assertEqual(v['verdict'], 'NO_CLAIM')
        self.assertTrue(any('APPLIED never appeared' in r for r in v['reasons']))

    def test_dead_app_is_no_claim(self):
        text = PASS_CONSOLE.replace('state=alive pid=2951', 'state=exited rc=139')
        v = self.verdict(text)
        self.assertEqual(v['verdict'], 'NO_CLAIM')
        self.assertTrue(any('exited rc=139' in r for r in v['reasons']))

    def test_missing_symbol_is_no_claim(self):
        text = PASS_CONSOLE.replace('ERROR_COUNT n=0', 'ERROR_COUNT n=1')
        v = self.verdict(text)
        self.assertEqual(v['verdict'], 'NO_CLAIM')
        self.assertTrue(any('symbol was not found' in r for r in v['reasons']))

    def test_carriage_returns_and_ansi_are_stripped(self):
        sys.path.insert(0, str(ROOT / 'tools'))
        import tempfile
        import carplay_profile_witness as w
        raw = PASS_CONSOLE.replace('\n', '\r\n').replace(
            'NAC_FULLOS_CARPLAY_GEOM', '\x1b[32mNAC_FULLOS_CARPLAY_GEOM\x1b[0m')
        with tempfile.NamedTemporaryFile('w', suffix='.log', delete=False,
                                         newline='') as fh:
            fh.write(raw)
            path = fh.name
        try:
            text = w.read_console(Path(path))
        finally:
            os.unlink(path)
        self.assertNotIn('\r', text)
        self.assertNotIn('\x1b', text)
        self.assertEqual(w.verdict(w.parse(text))['verdict'], 'PASS')


class CombinedLaneWiringTest(unittest.TestCase):
    """The combined lane carries the shim into the app child (T-CARPLAY-7)."""

    def setUp(self):
        self.text = (ROOT / 'emulator-rt/guest/rt-start.sh').read_text()
        self.host = (ROOT / 'tools/qemu_rt3.py').read_text()

    def test_app_child_preloads_the_shim_only_when_asked(self):
        self.assertIn('carplay_ld=/tmp/nac/libNacStreamBridge.so', self.text)
        self.assertIn('NAC_RT_CARPLAY_PRELOAD=', self.text)
        self.assertIn('LD_PRELOAD="$carplay_ld"', self.text)
        # exactly one consumer, and its default value is the bridge alone
        self.assertEqual(self.text.count('LD_PRELOAD="$carplay_ld"'), 1)
        self.assertIn('carplay_ld=/tmp/nac/libNacStreamBridge.so', self.text)

    def test_host_forwards_the_carplay_env(self):
        self.assertIn('CARPLAY_ENV_KEYS', self.host)
        for key in ('NAC_CARPLAY_PROFILE', 'NAC_CARPLAY_W', 'NAC_CARPLAY_H',
                    'NAC_CARPLAY_PHYS_W', 'NAC_CARPLAY_PHYS_H'):
            self.assertIn(key, self.host)
        self.assertIn('resolve_profile(carplay_vars)', self.host)

    def test_witness_targets_the_shipped_app_and_stays_honest(self):
        w = (ROOT / 'tools/carplay_combined_witness.py').read_text()
        self.assertIn('/usr/share/ovip/CarPlayApplication/CarPlayApplication', w)
        self.assertIn('NAC_CARPLAY_PROFILE_APPLIED', w)
        self.assertIn("'does_not_prove': 'any phone session", w)
        self.assertIn("'vehicle_tested': False", w)


class MissingWorkspaceTest(unittest.TestCase):
    """A fresh agent worktree has no emulator-rt/images (gitignored).

    tools/carplay_combined_witness.py drives tools/qemu_rt3.py, which opened
    its single-session lock there. Failing with a bare OSError (evidence:
    evidence/carplay-fleet-run1) wasted a gated runtime slot, so the missing
    workspace must be named together with the build command.
    """

    def test_missing_images_dir_names_prepare_rt(self):
        src = (ROOT / 'tools/qemu_rt3.py').read_text()
        guard = src.index('is missing: this workspace has no guest runtime')
        lock = src.index(".qemu-rt.lock').open('a')")
        self.assertLess(guard, lock, 'the guard must run before the lock open')
        self.assertIn('python3 tools/prepare_rt.py', src[guard:lock])
        self.assertIn('read-only', src[guard:lock])


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / 'tools/carplay_profiles.py'),
                               *args], capture_output=True, text=True)

    def test_validate_ok(self):
        r = self.run_cli('validate-cmd', 'full')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('profile=full w=1920 h=720 physW=292 physH=109', r.stdout)

    def test_validate_rejects_bogus(self):
        r = self.run_cli('validate-cmd', 'bogus')
        self.assertEqual(r.returncode, 2)
        self.assertIn('unknown profile', r.stderr)

    def test_real_unit_command_full(self):
        r = self.run_cli('real-unit-command', 'full')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('LD_PRELOAD=/tmp/libNacCarPlayProfile.so NAC_CARPLAY_PROFILE=full', r.stdout)
        self.assertIn('/usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland', r.stdout)
        self.assertIn('NAC_CARPLAY_PROFILE_APPLIED', r.stdout)

    def test_guest_command_stock_has_no_preload(self):
        r = self.run_cli('guest-command', 'stock')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn('LD_PRELOAD', r.stdout)
        self.assertIn('CarPlayApplication -platform offscreen', r.stdout)

    def test_shell_wrapper(self):
        r = subprocess.run(['sh', str(ROOT / 'tools/carplay_profile.sh'), 'validate', 'dense'],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('profile=dense w=1920 h=720 physW=153 physH=87', r.stdout)


if __name__ == '__main__':
    unittest.main()
