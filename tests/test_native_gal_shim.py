#!/usr/bin/env python3
"""Offline checks for the opt-in galcore-stub / gal-shim lane.

The lane (Winston fbdev option B, notes/re/winston-fbdev-design-2026-12-12.md)
adds a `/dev/galcore` stub unit and a reversible build/launch integration of
the separately delivered software libGAL shim (`nac_gal_soft2d.c`) to the
stock-only RAM overlay of `run-native-qemu.sh --stock-os`:

  NAC_STOCK_GALCORE_STUB=1   stub only (device node; wayland.service stays
                             masked — for the option-A plugin lane)
  NAC_STOCK_GAL_SHIM=1       full option B: stub + software libGAL bind +
                             unmasked stock wayland.service

These tests pin: strict flag validation, the default (flag off) assembly has
NO gal members, the appended overlay cpio carries exactly the expected
members with the wayland.service mask line removed, the guest units are
well-formed and condition-gated, the stub/bind scripts only touch RAM
paths, and the build helper fails cleanly while the shim source is not yet
delivered. The build-pipeline test uses a clearly labeled FIXTURE C file
(one symbol) purely to exercise zig/cc/cpio plumbing — it is NOT the
delivered shim and asserts an ABI-check FAIL, never a pass.

Offline: no QEMU, no firmware bytes touched. vehicle_tested=false,
installable=false, installability_verified=false.
"""
import os
import re
import fnmatch
import io
import posixpath
import shutil
import socket
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import firmware_assets  # noqa: E402

import stock_full_boot  # noqa: E402  (Builder + cpio_parse for verification)
import build_gal_shim_overlay  # noqa: E402
import native_p0_witness  # noqa: E402  (marker parser the witness consumes)

LAUNCHER = ROOT / 'run-native-qemu.sh'
BUILDER = ROOT / 'emulator-rt/guest-src/build_gal_soft2d.sh'
SHIM_DIR = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim'

# Fixture used ONLY to test the build/assemble plumbing. One symbol, clearly
# labeled; NOT the delivered nac_gal_soft2d.c and NOT a functional libGAL.
FIXTURE_C = """/* TEST FIXTURE - pipeline probe only, NOT the delivered
 * nac_gal_soft2d.c and NOT a functional libGAL implementation. */
int gcoHAL_Get2DEngine(void) { return 0; }
"""


def sh(script, *args, env=None, cwd=ROOT):
    e = dict(os.environ)
    e.pop('NAC_STOCK_LVDS', None)
    e.pop('NAC_STOCK_GAL_SHIM', None)
    e.pop('NAC_STOCK_GALCORE_STUB', None)
    e.pop('NAC_GAL_SOFT2D_SRC', None)
    if env:
        e.update(env)
    return subprocess.run([script, *args], env=e, cwd=cwd,
                          capture_output=True, text=True, timeout=600)


def zig_path():
    for cand in (ROOT / 'tools/zig/zig',
                 Path.home() / 'Documents/peugeot/tools/zig/zig'):
        if cand.is_file():
            return cand
    return None


def default_assets():
    """The asset dir run-native-qemu.sh falls back to (firmware + images)."""
    cand = Path.home() / 'Documents/peugeot'
    base = cand / 'emulator-rt/images/rt-stock-full.cpio.gz'
    dtb = cand / 'firmware/w4-44.07.33.32/emulator/images/board-rt.dtb'
    rootfs = cand / 'firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img'
    if base.is_file() and dtb.is_file() and rootfs.is_file():
        return cand
    return None


class LauncherFlagValidation(unittest.TestCase):
    """Strict 0/1 flag grammar; wrong lane combination rejected."""

    def test_lvds_stock_only(self):
        # Only the 0/1 grammar is live now: the bare command is a stock lane,
        # so the stock-only gate cannot fire (it is asserted below).
        result = sh(str(LAUNCHER), '--prepare-only', env={'NAC_STOCK_LVDS': 'yes'})
        self.assertEqual(result.returncode, 2)
        self.assertIn('NAC_STOCK_LVDS', result.stderr)
        # the bare command resolves the knob on its own stock lane
        result = sh(str(LAUNCHER), '--print-config', env={'NAC_STOCK_LVDS': '1'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('lvds=1', result.stdout)
        self.assertIn('NAC_STOCK_LVDS=1 requires --stock-os',
                      (ROOT / 'run-native-qemu.sh').read_text())

    def test_lvds_restores_only_stock_match(self):
        assets = default_assets()
        if not assets or not shutil.which('dtc'):
            self.skipTest('requires local board assets and dtc')
        images = assets / 'firmware/w4-44.07.33.32/emulator/images'
        def decode(blob):
            return subprocess.check_output(
                ['dtc', '-qqq', '-I', 'dtb', '-O', 'dts'], input=blob)
        base = decode((images / 'board-rt.dtb').read_bytes())
        dts = base + (ROOT / 'tools/native-lcdif.dtsi').read_bytes()
        def compile_tree(source):
            return decode(subprocess.check_output(
                ['dtc', '-qqq', '-I', 'dts', '-O', 'dtb'], input=source))
        before = compile_tree(dts)
        after = compile_tree(dts + (ROOT / 'tools/native-lvds.dtsi').read_bytes())
        start = before.index(b'lvds_display_driver {')
        expected = before[:start] + before[start:].replace(
            b'nac-emulator,unimplemented', b'conti,lvds_display_driver', 1
        ).replace(b'status = "disabled"', b'status = "okay"', 1)
        self.assertEqual(after, expected)

    def test_bad_shim_value(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_STOCK_GAL_SHIM': '2'})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('NAC_STOCK_GAL_SHIM must be 0 or 1', r.stderr)

    def test_bad_stub_value(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_STOCK_GALCORE_STUB': 'yes'})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('NAC_STOCK_GALCORE_STUB must be 0 or 1', r.stderr)

    def test_shim_flag_requires_stock_os(self):
        # The bare command is the stock lane, so the shim is accepted there;
        # the stock-only gate remains in the launcher (see the last assert).
        r = sh(str(LAUNCHER), '--print-config',
               env={'NAC_STOCK_GAL_SHIM': '1'})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('gal_shim=1', r.stdout)
        self.assertIn('NAC_STOCK_GAL_SHIM=1 requires --stock-os',
                      (ROOT / 'run-native-qemu.sh').read_text())

    def test_diag_flag_grammar(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_STOCK_GAL_DIAG': '2'})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('NAC_STOCK_GAL_DIAG must be 0 or 1', r.stderr)

    def test_diag_requires_shim(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_STOCK_GAL_DIAG': '1'})
        self.assertNotEqual(r.returncode, 0)
        self.assertIn('NAC_STOCK_GAL_DIAG=1 requires NAC_STOCK_GAL_SHIM=1',
                      r.stderr)

    def test_diag_requires_stock_os(self):
        r = sh(str(LAUNCHER), '--print-config',
               env={'NAC_STOCK_GAL_SHIM': '1', 'NAC_STOCK_GAL_DIAG': '1'})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('NAC_STOCK_GAL_DIAG=1 requires --stock-os',
                      (ROOT / 'run-native-qemu.sh').read_text())

    def test_stub_flag_requires_stock_os(self):
        r = sh(str(LAUNCHER), '--print-config',
               env={'NAC_STOCK_GALCORE_STUB': '1'})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('galcore_stub=1', r.stdout)
        self.assertIn('NAC_STOCK_GALCORE_STUB=1 requires --stock-os',
                      (ROOT / 'run-native-qemu.sh').read_text())


class GuestUnitsStatic(unittest.TestCase):
    """The overlay units are well-formed, condition-gated and RAM-only."""

    @staticmethod
    def parse_unit(path):
        data = {}
        section = None
        for raw in path.read_text().splitlines():
            line = raw.strip()
            if line.startswith('[') and line.endswith(']'):
                section = line[1:-1]
            elif '=' in line and section:
                key, value = line.split('=', 1)
                data.setdefault(f'{section}.{key.strip()}', []).append(
                    value.strip())
        return data

    def test_stub_unit_is_gated_and_ordered(self):
        data = self.parse_unit(SHIM_DIR / 'nac-galcore-stub.service')
        self.assertIn('/run/nac-full/with-galcore-stub',
                      data['Unit.ConditionPathExists'])
        self.assertIn('wayland.service', data['Unit.Before'])
        self.assertEqual(['/bin/sh /run/nac-full/galcore-stub.sh'],
                         data['Service.ExecStart'])

    def test_bind_unit_is_gated_and_ordered(self):
        data = self.parse_unit(SHIM_DIR / 'nac-gal-bind.service')
        self.assertIn('/run/nac-full/with-gal-shim',
                      data['Unit.ConditionPathExists'])
        self.assertIn('wayland.service', data['Unit.Before'])
        self.assertIn('nac-galcore-stub.service', data['Unit.After'])
        self.assertEqual(['/bin/sh /run/nac-full/gal-bind.sh'],
                         data['Service.ExecStart'])

    def test_guest_scripts_parse(self):
        for script in ('galcore-stub.sh', 'gal-bind.sh', 'dispmgr-watch.sh',
                       'report-watch.sh'):
            r = subprocess.run(['/bin/sh', '-n', str(SHIM_DIR / script)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_stub_uses_null_clone_and_only_ram_paths(self):
        text = (SHIM_DIR / 'galcore-stub.sh').read_text()
        self.assertIn('mknod /dev/galcore c 1 3', text)
        # No writes outside /dev, /tmp, /run (RAM/devtmpfs only).
        for line in text.splitlines():
            if '#' in line:
                line = line.split('#', 1)[0]
            for target in re.findall(r'>\s*(/[\w./-]+)', line):
                self.assertTrue(target.startswith(('/dev', '/tmp', '/run')),
                                f'stub writes to {target!r}')

    def test_bind_script_mounts_over_stock_lib_only(self):
        text = (SHIM_DIR / 'gal-bind.sh').read_text()
        self.assertIn('ln -sf /tmp/nac/libGAL.so /tmp/nac/gal-shim/libGAL.so',
                      text)
        self.assertNotIn('mount --bind /tmp/nac/libGAL.so /usr/lib/libGAL.so',
                         text)
        # Skip path when the shim is not staged (stub-only boots stay clean).
        self.assertIn('reason=shim-absent', text)
        # The stock wayland.service runs as User=graphic (non-root): the
        # scoped shim directory and preloaded helpers must be traversable and
        # readable for that user.
        self.assertIn('chmod 0755 /tmp/nac /tmp/nac/gal-shim', text)
        self.assertIn('/tmp/nac/libNacGal2dMap.so', text)

    def test_stage_normalizes_tmp_nac_permissions_and_launcher_umask(self):
        launcher = LAUNCHER.read_text()
        self.assertIn('\numask 022\n', launcher)
        stage = (ROOT / 'emulator-rt/guest/stock-overlay/stage.sh').read_text()
        normalize = stage.index('chmod 0755 /tmp/nac')
        self.assertGreater(normalize, stage.index('cp -a /nac/. /tmp/nac/'))
        self.assertGreater(normalize, stage.index('cp -a /nac-full/helpers/. /tmp/nac/'))
        unit = (SHIM_DIR / 'nac-gal-bind.service').read_text()
        self.assertIn('TimeoutStartSec=300', unit)

    def test_diag_helpers_capture_wayland_globals_and_qscreen(self):
        dropins = dict(build_gal_shim_overlay.gal_diag_dropins())
        for unit in (
            'ovip-sys-hmi-uifwkappprocess.service',
            'ovip-sys-hmi-systemapp.service',
            'ovip-sys-hmi-uifwkmasterprocess.service',
        ):
            body = dropins[f'nac-full/run/systemd/system/{unit}.d/zz-nac-gal-diag.conf']
            self.assertIn(b'Environment=WAYLAND_DEBUG=1', body)
            self.assertIn(b'libNacQScreenProbe.so', body)
        self.assertIn(
            'nac-full/run/systemd/system/wayland.service.d/zz-nac-gal-diag.conf',
            dropins)


class MaskFilterAndCpioAssembly(unittest.TestCase):
    """Pure-python: mask filtering + member set, on synthetic inputs."""

    def test_stock_ui_recovers_display_payload_missing_from_cached_base(self):
        import gzip
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            guest = Path(tmp) / 'emulator-rt/guest'
            payload = {
                'mesa/lib/libEGL.so.1': b'egl',
                'mesa/lib/libGLESv2.so.2': b'gles',
                'mesa/dri/swrast_dri.so': b'dri',
                'assets/readwrite-data.tar.gz': b'var and opt data',
                'assets/ui-app-data-resource.tar.gz': b'media data',
                'assets/pixel-ambiance/COMMON_Settings.png': b'carousel artwork',
                'assets/pixel-whd/FOND_trame_whd.png': b'sidebar artwork',
                'assets/pixel-whd/PICTOS_tactile/statusbar_WHD_click.png': b'icon',
                'datetimedisp-seed.sh': b'DateTimeDisp seed script',
                'libNacPclSeed.so': b'PCL seed helper',
                'assets/rct-master-datetimedisp.itz': b'master data fixture',
            }
            for name, data in payload.items():
                file = guest / name
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(data)
            builder = stock_full_boot.Builder()
            with patch.dict(os.environ, NAC_ASSETS=tmp):
                build_gal_shim_overlay.add_stock_ui_payload(builder, base)
            overlay = builder.finish()
            files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(overlay)}
            self.assertEqual(files['nac-full/with-display'], b'1\n')
            for name, data in payload.items():
                self.assertEqual(files[f'nac/{name}'], data)

            # An older fallback may already have supplied Mesa and both tars
            # while leaving the artwork and DateTimeDisp conditions unsatisfied.
            cached = stock_full_boot.Builder()
            cached.add_file('nac-full/with-display', b'1\n')
            for name, data in payload.items():
                if name.startswith('mesa/') or name.endswith('.tar.gz'):
                    cached.add_file(f'nac/{name}', data)
            base.write_bytes(gzip.compress(cached.finish()))
            builder = stock_full_boot.Builder()
            with patch.dict(os.environ, NAC_ASSETS=tmp):
                build_gal_shim_overlay.add_stock_ui_payload(builder, base)
            files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(builder.finish())}
            self.assertEqual(files['nac/assets/pixel-whd/FOND_trame_whd.png'], b'sidebar artwork')
            self.assertEqual(files['nac/datetimedisp-seed.sh'], b'DateTimeDisp seed script')
            self.assertNotIn('nac/mesa/lib/libEGL.so.1', files)

            # A complete cached initrd needs no recompression and no host tree.
            base.write_bytes(gzip.compress(overlay))
            builder = stock_full_boot.Builder()
            with patch.dict(os.environ, NAC_ASSETS=str(Path(tmp) / 'absent')):
                build_gal_shim_overlay.add_stock_ui_payload(builder, base)
            self.assertEqual([entry['name'] for entry in
                              stock_full_boot.cpio_parse(builder.finish())],
                             ['TRAILER!!!'])

    def test_report_observer(self):
        import gzip
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            for flag in ('0', '1'):
                with patch.dict(os.environ, NAC_STOCK_REPORT_TRACE=flag):
                    build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out)
                files = {r['name']: r['body'] for r in
                         stock_full_boot.cpio_parse(
                             gzip.decompress(out.read_bytes()))}
                self.assertEqual(sum('report-watch' in k for k in files),
                                 3 if flag == '1' else 0)
            script = files['nac-full/scripts/report-watch.sh'].decode()
            self.assertNotIn('systemctl start', script)
            self.assertNotIn('systemctl restart', script)
            # Ordering/job/condition fields must ride on `systemctl show`.
            self.assertIn('systemctl show', script)
            commands = '''sleep() { :; }
systemctl() {
  case "$*" in
    *multi-user.target*) echo active ;;
    *) printf '%s\\n' ActiveState=active SubState=start Job=42 \
         ConditionResult=no \
         Conditions=ConditionPathExists=/run/nac-full/ready \
         AssertResult=yes \
         After="nac-broker.service nac-prepare.service" \
         Requires=nac-broker.service WantedBy=nac-full-os.target \
         TriggeredBy=nac-report.timer ExecMainStatus=0 ;;
  esac
}
journalctl() { echo "main process exited, status=127/NOTFOUND"; }
'''
            result = subprocess.check_output(
                ['sh', '-c', commands + script.replace(
                    'read -r up rest < /proc/uptime',
                    'up=44.93')],
                text=True)
            self.assertEqual(result.count('NAC_REPORTWATCH_SAMPLE'), 5)
            self.assertIn('NAC_REPORTWATCH_REPORT ActiveState=active', result)
            self.assertIn('NAC_REPORTWATCH_REPORT Job=42', result)
            self.assertIn('NAC_REPORTWATCH_REPORT ConditionResult=no', result)
            self.assertIn('NAC_REPORTWATCH_REPORT After=nac-broker.service,'
                          'nac-prepare.service', result)
            self.assertIn('NAC_REPORTWATCH_TIMER TriggeredBy='
                          'nac-report.timer', result)
            self.assertIn('NAC_REPORTWATCH_JOURNAL', result)
            self.assertIn('status=127', result)
            self.assertIn('NAC_REPORTWATCH_DONE', result)
            rw = native_p0_witness.parse_report_watch(result)
            self.assertEqual(rw['samples'], 5)
            self.assertEqual(rw['latest']['uptime_s'], 44.93)
            self.assertEqual(rw['latest']['report']['Job'], '42')
            self.assertEqual(rw['latest']['report']['ConditionResult'], 'no')
            self.assertEqual(rw['latest']['report']['After'],
                             'nac-broker.service,nac-prepare.service')
            self.assertEqual(rw['latest']['multiuser'], 'active')

    def _write_synthetic_base(self, tmp, mask_body: bytes) -> Path:
        import gzip
        builder = stock_full_boot.Builder()
        builder.add_file('nac-full/mask.list', mask_body)
        path = Path(tmp) / 'base.cpio.gz'
        path.write_bytes(gzip.compress(builder.finish(), mtime=0))
        return path

    def _libgal(self, tmp):
        lib = Path(tmp) / 'libGAL.so'
        lib.write_bytes(b'\x7fELF-fake-shim-bytes-for-member-packing')
        return lib

    def test_filter_removes_only_wayland_line(self):
        mask = ('# comment\n'
                'wayland.service\n'
                'ovip-core-ssw-window-manager.service\n'
                'recovery@.service\n'
                'date-and-time.service\n')
        filtered, removed = build_gal_shim_overlay.filter_mask(mask)
        self.assertEqual(removed, ['wayland.service\n'])
        self.assertNotIn('wayland.service', filtered)
        # Every other unit survives, byte-identical, comments intact.
        for token in ('ovip-core-ssw-window-manager.service',
                      'recovery@.service', 'date-and-time.service',
                      '# comment'):
            self.assertIn(token, filtered)

    def test_trace_only_in_opted_in_shim(self):
        import gzip
        from unittest.mock import patch
        name = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-trace.conf'
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            for mode, flag in [('shim', '0'), ('stub', '1'), ('shim', '1')]:
                with patch.dict(os.environ, NAC_STOCK_GAL_TRACE=flag):
                    build_gal_shim_overlay.build_overlay_cpio(
                        mode, base, self._libgal(tmp), out)
                files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes()))}
                self.assertEqual(name in files, mode == 'shim' and flag == '1')
                if name in files:
                    for key in (b'LD_DEBUG=files', b'NAC_GAL_SOFT2D_TRACE=1',
                                b'StandardError=tty', b'TTYPath=/dev/console'):
                        self.assertIn(key, files[name])

    def test_gal2d_blit_witness_is_opt_in(self):
        import gzip
        from unittest.mock import patch
        name = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf'
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            mapper = Path(tmp) / 'libNacGal2dMap.so'
            mapper.write_bytes(b'fake mapper for member packing')
            out = Path(tmp) / 'gal.cpio.gz'
            for flag, mapping in [('0', mapper), ('1', None), ('1', mapper)]:
                with patch.dict(os.environ, NAC_STOCK_GAL2D_WITNESS=flag):
                    build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out, gal2d_map=mapping)
                files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes()))}
                enabled = flag == '1' and mapping is not None
                self.assertEqual(b'Environment=NAC_GAL2D_WITNESS=1\n' in files[name], enabled)
                self.assertEqual(b'StandardError=tty\n' in files[name], enabled)

    def test_gal2d_stats_and_public_witness_flag_pack_into_wayland(self):
        import gzip
        from unittest.mock import patch
        name = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf'
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            mapper = Path(tmp) / 'libNacGal2dMap.so'
            mapper.write_bytes(b'fake mapper for member packing')
            out = Path(tmp) / 'gal.cpio.gz'
            env = {k: v for k, v in os.environ.items()
                   if k not in ('NAC_STOCK_GAL2D_WITNESS', 'NAC_GAL2D_WITNESS',
                                'NAC_GAL2D_STATS')}
            with patch.dict(os.environ, env, clear=True):
                os.environ['NAC_GAL2D_WITNESS'] = '1'
                os.environ['NAC_GAL2D_STATS'] = '1'
                build_gal_shim_overlay.build_overlay_cpio(
                    'shim', base, self._libgal(tmp), out, gal2d_map=mapper)
            files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                gzip.decompress(out.read_bytes()))}
            dropin = files[name]
            self.assertIn(b'Environment=NAC_GAL2D_WITNESS=1\n', dropin)
            self.assertIn(b'Environment=NAC_GAL2D_STATS=1\n', dropin)
            self.assertIn(b'Environment=NAC_GAL2D_MAP_TRACE=1\n', dropin)
            self.assertIn(b'StandardError=tty\n', dropin)
            self.assertIn(b'TTYPath=/dev/console\n', dropin)

    def test_gal2d_layer_trace_is_opt_in_and_routes_wayland_stderr(self):
        import gzip
        from unittest.mock import patch
        name = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf'
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            mapper = Path(tmp) / 'libNacGal2dMap.so'
            mapper.write_bytes(b'fake mapper for member packing')
            out = Path(tmp) / 'gal.cpio.gz'
            env = {k: v for k, v in os.environ.items()
                   if k not in ('NAC_STOCK_GAL2D_WITNESS', 'NAC_GAL2D_WITNESS',
                                'NAC_GAL2D_STATS', 'NAC_GAL2D_LAYER_TRACE')}
            with patch.dict(os.environ, env, clear=True):
                build_gal_shim_overlay.build_overlay_cpio(
                    'shim', base, self._libgal(tmp), out, gal2d_map=mapper)
            files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                gzip.decompress(out.read_bytes()))}
            dropin = files[name]
            self.assertNotIn(b'Environment=NAC_GAL2D_LAYER_TRACE=1\n', dropin)
            self.assertNotIn(b'StandardError=tty\n', dropin)
            with patch.dict(os.environ, env, clear=True):
                os.environ['NAC_GAL2D_LAYER_TRACE'] = '1'
                build_gal_shim_overlay.build_overlay_cpio(
                    'shim', base, self._libgal(tmp), out, gal2d_map=mapper)
            files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                gzip.decompress(out.read_bytes()))}
            dropin = files[name]
            self.assertIn(b'Environment=NAC_GAL2D_LAYER_TRACE=1\n', dropin)
            self.assertIn(b'StandardError=tty\n', dropin)
            self.assertIn(b'TTYPath=/dev/console\n', dropin)

    def test_wayland_protocol_trace_is_server_only_and_independent_of_mapper(self):
        import gzip
        from unittest.mock import patch
        name = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf'
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            for value in (None, '0', '1'):
                env = dict(os.environ)
                env.pop('NAC_WAYLAND_SERVER_TRACE', None)
                if value is not None:
                    env['NAC_WAYLAND_SERVER_TRACE'] = value
                with patch.dict(os.environ, env, clear=True):
                    build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out)
                files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes()))}
                traced = [k for k, body in files.items() if b'WAYLAND_DEBUG=server' in body]
                self.assertEqual(traced, [name] if value == '1' else [])
                self.assertEqual(b'StandardError=tty\nTTYPath=/dev/console\n' in files[name],
                                 value == '1')

    def test_swap_probe_forwards_once_and_preserves_errno(self):
        source = ROOT / 'emulator-rt/guest-src/nac_egl_swap_trace.c'
        with tempfile.TemporaryDirectory() as tmp:
            harness = Path(tmp) / 'probe.c'
            harness.write_text(r'''
#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <dlfcn.h>
#include <errno.h>
static unsigned calls;
static unsigned real_swap(void *display, void *surface) {
    assert(display == (void *)1 && surface == (void *)2 && errno == EAGAIN);
    errno = EIO;
    return calls++;
}
static void *open_mock(const char *name, int flags) {
    assert(strcmp(name, "libEGL.so.1") == 0 && (flags & RTLD_NOLOAD));
    return (void *)3;
}
static unsigned frames, swaps, creates, renders;
static void real_render(void *priv, const void *size) {
    assert(priv && !size && errno == EAGAIN);
    ++renders;
    errno = EIO;
}
static void *real_create(void *d, void *c, void *w, const int *a) {
    assert(d == (void *)1 && !c && w == (void *)4 && !a && errno == EAGAIN);
    ++creates;
    errno = EIO;
    return (void *)2;
}
static void real_qt(void *c, void *s) {
    assert(c == (void *)5 && s == (void *)16 && errno == EAGAIN);
    ++swaps;
    errno = EIO;
}
static void real_frame(void *w) {
    assert(w == (void *)8 && errno == EAGAIN);
    ++frames;
    errno = EIO;
}
static void *lookup_mock(void *handle, const char *name) {
    errno = ENOENT;
    if (handle == RTLD_NEXT) {
        if (!strcmp(name, "_ZN19QQuickWindowPrivate16renderSceneGraphERK5QSize"))
            return (void *)real_render;
        if (!strcmp(name, "_ZN12QQuickWindow12frameSwappedEv")) return (void *)real_frame;
        assert(!strcmp(name, "_ZN14QOpenGLContext11swapBuffersEP8QSurface"));
        return (void *)real_qt;
    }
    assert(handle == (void *)3);
    if (!strcmp(name, "eglCreateWindowSurface")) return (void *)real_create;
    assert(!strcmp(name, "eglSwapBuffers"));
    errno = ENOENT;
    return (void *)real_swap;
}
#define dlopen open_mock
#define dlsym lookup_mock
#define dlclose(handle) ((void)(handle))
#include "nac_egl_swap_trace.c"
int main(void) {
    errno = EAGAIN;
    assert(eglCreateWindowSurface((void *)1, NULL, (void *)4, NULL) == (void *)2);
    assert(creates == 1 && errno == EIO);
    errno = EAGAIN;
    QT_SWAP((void *)5, (void *)16);
    assert(swaps == 1 && errno == EIO);
    errno = EAGAIN;
    QT_FRAME((void *)8);
    assert(frames == 1 && errno == EIO);
    char priv[0x144 + sizeof(void *)] = {0};
    void *window = (void *)8;
    memcpy(priv + sizeof window, &window, sizeof window);
    for (unsigned i = 0; i < 2; ++i) {
        if (i) memcpy(priv + 0x144, &window, sizeof window);
        errno = EAGAIN;
        QT_RENDER(priv, NULL);
        assert(renders == i + 1 && errno == EIO);
    }
    for (unsigned i = 0; i < 2; ++i) {
        errno = EAGAIN;
        assert(eglSwapBuffers((void *)1, (void *)2) == i);
        assert(errno == EIO && calls == i + 1);
    }
}
''')
            exe = Path(tmp) / 'probe'
            subprocess.run(['cc', '-I', str(source.parent), str(harness), '-o', str(exe)],
                           check=True)
            result = subprocess.run([str(exe)], capture_output=True, text=True, check=True)
            lines = result.stderr.splitlines()
            self.assertIn('surface=0x2 event=create window=0x4', lines[1])
            self.assertIn('surface=0x10 event=qt-enter', lines[2])
            self.assertIn('surface=0x10 event=qt-return', lines[3])
            self.assertIn('surface=0x10 event=frame-other', lines[4])
            self.assertEqual([line.split('surface=')[1] for line in lines[5:9]],
                             ['0x10 event=render-enter result=0', '0x10 event=render-return result=0',
                              '0x10 event=render-enter result=1', '0x10 event=render-return result=0'])
            self.assertEqual([line.split('event=')[1] for line in lines[:1] + lines[9:]],
                             ['loaded result=0', 'enter result=0', 'return result=0',
                              'enter result=0', 'return result=1'])

    def test_native_window_trace_only_reaches_mesa_clients(self):
        import gzip
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            for flag in ('0', '1'):
                with patch.dict(os.environ, NAC_WLEGL_TRACE=flag):
                    summary = build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out)
                files = list(stock_full_boot.cpio_parse(gzip.decompress(out.read_bytes())))
                expected = {f'nac-full/run/systemd/system/{unit}.d/zz-mesa-wayland.conf'
                            for unit in summary['mesa_wayland_client_units']}
                self.assertTrue(expected)
                helper = 'nac-full/helpers/libNacEglSwapTrace.so'
                probes = [r['body'] for r in files if r['name'] == helper]
                self.assertEqual(len(probes), int(flag))
                if probes:
                    self.assertTrue(probes[0].startswith(b'\x7fELF'))
                    self.assertIn(b'eglSwapBuffers', probes[0])
                    self.assertNotIn(b'eglGetError', probes[0])
                    settings = next(r['body'] for r in files if r['name'].endswith(
                        build_gal_shim_overlay.SETTINGS_UNIT + '.d/zz-mesa-wayland.conf'))
                    self.assertIn(b'libNacWaylandEgl.so:/tmp/nac/libNacSettingsPath.so', settings)
                for marker in (b'Environment=NAC_WLEGL_TRACE=1', b'Environment=EGL_LOG_LEVEL=debug',
                               b'LD_PRELOAD=/tmp/nac/libNacEglSwapTrace.so:'):
                    self.assertEqual({r['name'] for r in files if marker in r['body']},
                                     expected if flag == '1' else set())

    def test_layer_alpha_is_opt_in_and_scoped_to_wayland(self):
        import gzip
        from unittest.mock import patch
        name = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf'
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            for flag in ('0', '1'):
                with patch.dict(os.environ, NAC_STOCK_GAL_LAYER_ALPHA=flag):
                    build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out)
                files = stock_full_boot.cpio_parse(gzip.decompress(out.read_bytes()))
                found = [record['name'] for record in files
                         if b'Environment=NAC_GAL_LAYER_ALPHA=1\n' in record['body']]
                self.assertEqual(found, [name] if flag == '1' else [])

    def test_filter_damage_only_in_opted_in_shim(self):
        import gzip
        from unittest.mock import patch
        name = 'nac-full/run/systemd/system/wayland.service.d/zz-gal-damage.conf'
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            # Unset packs no drop-in: the guest default is WINDOW.
            with patch.dict(os.environ):
                os.environ.pop('NAC_STOCK_GAL_FILTER_DAMAGE', None)
                build_gal_shim_overlay.build_overlay_cpio(
                    'shim', base, self._libgal(tmp), out)
            files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                gzip.decompress(out.read_bytes()))}
            self.assertNotIn(name, files)
            # Any set value propagates explicitly, including the "0"
            # legacy opt-out; stub mode never carries the drop-in.
            for mode, flag in [('shim', '0'), ('stub', '1'), ('shim', '1'),
                               ('stub', 'strict'), ('shim', 'strict')]:
                with patch.dict(os.environ, NAC_STOCK_GAL_FILTER_DAMAGE=flag):
                    build_gal_shim_overlay.build_overlay_cpio(
                        mode, base, self._libgal(tmp), out)
                files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes()))}
                self.assertEqual(name in files, mode == 'shim')
                if name in files:
                    self.assertIn(f'NAC_GAL_FILTER_DAMAGE={flag}'.encode(), files[name])
            with patch.dict(os.environ, NAC_STOCK_GAL_FILTER_DAMAGE='bad'):
                with self.assertRaisesRegex(SystemExit, 'NAC_STOCK_GAL_FILTER_DAMAGE'):
                    build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out)

    def test_dispmgr_observer(self):
        import gzip
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            for mode, flag in [('shim', '0'), ('stub', '1'), ('shim', '1')]:
                with patch.dict(os.environ, NAC_STOCK_DISPMGR_TRACE=flag):
                    build_gal_shim_overlay.build_overlay_cpio(
                        mode, base, self._libgal(tmp), out)
                files = {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes()))}
                self.assertFalse(any('display-manager.service' in k for k in files))
                self.assertEqual(sum('dispmgr-watch' in k for k in files),
                                 3 if mode == 'shim' and flag == '1' else 0)
            script = files['nac-full/scripts/dispmgr-watch.sh'].decode()
            task = Path(tmp, 'proc/123/task/123')
            task.mkdir(parents=True)
            Path(tmp, 'proc/uptime').write_text('20.0 0\n')
            (task / 'wchan').write_text('test_wait')
            (task / 'syscall').write_text('54 0x3 0x1234 secret_pointer')
            fd = Path(tmp, 'proc/123/fd')
            fd.mkdir()
            (fd / '3').symlink_to('/dev/lvds_ts')
            commands = '''sleep() { :; }
pidof() { echo 123; }
systemctl() { echo SubState=start; }
mock_bus() { echo '"org.freedesktop.DBus" "com.contiautomotive.DisplayManager"'; }
journalctl() { echo "ioctl failed"; }
'''
            result = subprocess.check_output(
                ['sh', '-c', commands + script.replace('/proc/', './proc/').replace('dbus-send', 'mock_bus')],
                cwd=tmp, text=True)
            self.assertEqual(result.count('NAC_DISPMGR_SAMPLE'), 5)
            for record in ('fd=3 path=/dev/lvds_ts', 'syscall=54 fd=0x3 request=0x1234',
                           'NAC_DISPMGR_CONFIG SubState=start', 'DisplayManager owner=1', 'sensor owner=0',
                           'NAC_DISPMGR_LOG ioctl failed', 'NAC_DISPMGR_DONE'):
                self.assertIn(record, result)
            self.assertNotIn('secret_pointer', result)

    def test_shim_cpio_members_and_mask(self):
        import gzip
        mask_body = (b'# comment\nwayland.service\n'
                     b'ovip-core-ssw-window-manager.service\n'
                     b'recovery@.service\ndate-and-time.service\n')
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, mask_body)
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'shim', base, self._libgal(tmp), out)
            self.assertEqual(summary['mask_src'], 'base')
            self.assertEqual(summary['mask_removed'], ['wayland.service'])
            records = stock_full_boot.cpio_parse(
                gzip.decompress(out.read_bytes()))
            members = {rec['name']: rec for rec in records
                       if rec['name'] != 'TRAILER!!!'
                       and stat.S_ISREG(rec['mode'])}
            expected = {
                'nac-full/scripts/with-galcore-stub',
                'nac-full/scripts/galcore-stub.sh',
                'nac-full/run/systemd/system/nac-galcore-stub.service',
                'nac-full/run/systemd/system/nac-full-os.target.d/'
                'zz-galcore-stub.conf',
                'nac-full/run/systemd/system/nac-xvfb.service.d/zz-gal.conf',
                'nac-full/stage.sh',
                'nac-full/scripts/prepare.sh',
                'nac-full/scripts/report.sh',
                'nac-full/scripts/stock-home.sh',
                'nac-full/scripts/wait-master-broker.sh',
                'nac-full/scripts/with-gal-shim',
                'nac-full/scripts/gal-bind.sh',
                'nac-full/run/systemd/system/nac-gal-bind.service',
                'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf',
                'nac-full/run/systemd/system/nac-broker.service.d/zz-gal-shim.conf',
                'nac-full/run/systemd/system/nac-full-os.target.d/'
                'zz-gal-shim.conf',
                'nac-full/helpers/libGAL.so',
                'nac-full/mask.list',
                # W63: the refreshed guest scripts + W2-W4 mock hooks, so a
                # source-only fix lands on a cached base image.
                'nac-full/scripts/mocks/20-vehicle-status.sh',
                'nac-full/scripts/mocks/30-radio-audio.sh',
                'nac-full/scripts/mocks/40-nav-internet.sh',
                'nac-full/run/systemd/system/'
                'ovip-sys-hmi-uifwkappprocess.service.d/zz-mesa-wayland.conf',
                'nac-full/run/systemd/system/'
                'ovip-sys-hmi-systemapp.service.d/zz-mesa-wayland.conf',
                'nac-full/run/systemd/system/'
                'ovip-sys-hmi-uifwkmasterprocess.service.d/'
                'zz-mesa-wayland.conf',
            }
            self.assertTrue(expected.issubset(set(members)))
            self.assertNotIn(
                'nac-full/run/systemd/system/wayland.service.d/'
                'zz-mesa-wayland.conf',
                members)
            stage = members['nac-full/stage.sh']['body'].decode()
            # Exercise the actual initramfs shell selection without mounting.
            selection = stage[stage.index('    if test "${stock_gal:-0}" = 1;'):
                              stage.index('    overlay_dst=')]
            units = ['ovip-core-ssw-display-manager', 'ovip-core-ssw-display-config',
                     'ovip-sys-hmi-uifwksurfacemanager', 'ovip-sys-hmi-uifwkmasterprocess',
                     'ovip-sys-hmi-uifwkappprocess', 'ovip-sys-hmi-systemapp',
                     'ovip-sys-hmi-start-luc']
            for flag in ('0', '1'):
                script = ('BB=command; stock_gal=' + flag +
                          '; for unit do rel=$unit.service.d/zz-nac-qemu.conf\n' +
                          selection + 'echo "$unit"\ndone')
                lines = subprocess.check_output(['sh', '-c', script, 'test', *units],
                                                text=True).splitlines()
                self.assertEqual([u for u in units if u in lines],
                                 units if flag == '0' else units[-1:])
            packed_mask = members['nac-full/mask.list']['body'].decode()
            self.assertIn('swl-manager.service', packed_mask.splitlines())
            self.assertNotIn('wayland.service', packed_mask)
            self.assertIn('ovip-core-ssw-window-manager.service', packed_mask)
            self.assertTrue(
                members['nac-full/helpers/libGAL.so']['body'].startswith(
                    b'\x7fELF'))
            # Exec bits on the staged scripts.
            self.assertEqual(members['nac-full/scripts/galcore-stub.sh']['mode']
                             & 0o111, 0o111)

    def test_settings_path_preserves_success_and_guards_failed_output(self):
        src = ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/settings-path.c'
        harness = r'''
#define dlsym lookup
#include "settings-path.c"
#include <assert.h>
#include <string.h>
static int fixture(unsigned db, const char *key, unsigned user, unsigned seat,
                   char **path, unsigned *size) {
    assert(db == 4 && user == 2 && seat == 3);
    if (!key) return -32;
    *path = "real";
    *size = 4;
    return 17;
}
void *lookup(void *scope, const char *name) {
    assert(scope == (void *)-1L && !strcmp(name, "pclFileCreatePath"));
    return fixture;
}
int main(void) {
    char *path = (char *)1;
    unsigned size = 99;
    assert(pclFileCreatePath(4, NULL, 2, 3, &path, &size) == -32);
    assert(path && !strlen(path) && !size);
    assert(pclFileCreatePath(4, "key", 2, 3, &path, &size) == 17);
    assert(!strcmp(path, "real") && size == 4);
}
'''
        with tempfile.TemporaryDirectory() as tmp:
            exe = Path(tmp) / 'settings-path'
            subprocess.run(['cc', '-I', str(src.parent), '-x', 'c', '-',
                            '-o', str(exe)], input=harness, text=True, check=True)
            result = subprocess.run([str(exe)], capture_output=True, check=True)
            self.assertEqual(result.stderr.count(b'NAC_SETTINGS_PCL_PATH'), 1)

    def test_shim_cpio_packs_wayland_egl_and_mesa_dropins(self):
        import gzip
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            wlegl = Path(tmp) / 'libNacWaylandEgl.so'
            subprocess.run(
                ['sh', str(ROOT / 'emulator-rt/guest-src/build_wayland_egl.sh')],
                env={**os.environ, 'NAC_WAYLAND_EGL_OUT': str(wlegl)},
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'shim', base, self._libgal(tmp), out, wayland_egl=wlegl)
            self.assertIsNotNone(summary['wayland_egl_sha256'])
            records = stock_full_boot.cpio_parse(
                gzip.decompress(out.read_bytes()))
            members = {rec['name']: rec for rec in records
                       if rec['name'] != 'TRAILER!!!'
                       and stat.S_ISREG(rec['mode'])}
            self.assertIn('nac-full/helpers/libNacWaylandEgl.so', members)
            elf = members['nac-full/helpers/libNacWaylandEgl.so']['body']
            self.assertTrue(elf.startswith(b'\x7fELF'))
            for sym in (b'wl_egl_window_create', b'wl_egl_window_destroy',
                        b'wl_egl_window_resize',
                        b'wl_egl_window_get_attached_size'):
                self.assertIn(sym, elf)
            guard = members['nac-full/helpers/libNacSettingsPath.so']['body']
            self.assertEqual(guard[18:20], b'\x28\x00')  # EM_ARM
            self.assertIn(b'pclFileCreatePath', guard)
            self.assertIn('ovip-sys-hmi-settings.service',
                          build_gal_shim_overlay.MESA_WAYLAND_CLIENT_UNITS)
            for unit in build_gal_shim_overlay.MESA_WAYLAND_CLIENT_UNITS:
                key = f'nac-full/run/systemd/system/{unit}.d/zz-mesa-wayland.conf'
                body = members[key]['body'].decode()
                self.assertEqual(
                    'After=wayland.service ovip-sys-hmi-uifwksurfacemanager.service\n' in body,
                    unit in build_gal_shim_overlay.HMI_APP_UNITS)
                self.assertEqual(
                    'Wants=ovip-sys-hmi-uifwksurfacemanager.service\n' in body,
                    unit in build_gal_shim_overlay.HMI_APP_UNITS)
                self.assertEqual('/tmp/nac/libNacSettingsPath.so' in body,
                                 unit == 'ovip-sys-hmi-settings.service')
                self.assertIn('EGL_PLATFORM=wayland', body)
                self.assertIn('LIBGL_ALWAYS_SOFTWARE=1', body)
                self.assertIn('GALLIUM_DRIVER=softpipe', body)
                self.assertIn('LD_LIBRARY_PATH=/tmp/nac-mesa-client', body)
                self.assertIn('LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so', body)
                self.assertIn('QSG_RENDER_LOOP=basic', body)
                self.assertIn('LP_NUM_THREADS=1', body)
            wl_dropin = members[
                'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf'
            ]['body'].decode()
            self.assertEqual(
                wl_dropin.strip(),
                '[Service]\nEnvironment=LD_LIBRARY_PATH=/tmp/nac/gal-shim',
            )

    def test_stub_cpio_has_no_mask_and_no_shim(self):
        import gzip
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'stub', base, None, out)
            self.assertIsNone(summary['mask_src'])
            records = stock_full_boot.cpio_parse(
                gzip.decompress(out.read_bytes()))
            members = {rec['name'] for rec in records
                       if rec['name'] != 'TRAILER!!!'
                       and stat.S_ISREG(rec['mode'])}
            self.assertNotIn('nac-full/mask.list', members)
            self.assertNotIn('nac-full/helpers/libGAL.so', members)
            self.assertIn('nac-full/run/systemd/system/'
                          'nac-galcore-stub.service', members)
            self.assertNotIn('nac-full/run/systemd/system/'
                             'nac-gal-bind.service', members)

    def test_fallback_mask_source_when_base_lacks_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            import gzip
            builder = stock_full_boot.Builder()
            base = Path(tmp) / 'stale-base.cpio.gz'
            base.write_bytes(gzip.compress(builder.finish(), mtime=0))
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'shim', base, self._libgal(tmp), out)
            self.assertEqual(summary['mask_src'], 'overlay-source')
            self.assertEqual(summary['mask_removed'], ['wayland.service'])

    def _write_concatenated_base(self, tmp, mask_body: bytes) -> Path:
        """A base shaped like the real one: firmware archive + overlay archive.

        `emulator-rt/images/rt-stock-full.cpio.gz` is
        `<firmware initramfs><nac-full overlay>` (each written by cpio/newc and
        block-padded); Linux unpacks both and later members win.
        stock_full_boot.cpio_parse() stops on the first bytes that are not a
        newc header, i.e. on the padding between the two archives, so it only
        ever sees the firmware half - which is exactly why the mask lookup used
        to miss the packed copy.
        """
        import gzip
        firmware = stock_full_boot.Builder()
        firmware.add_file('init', b'#!/bin/sh\n', 0o755)
        overlay = stock_full_boot.Builder()
        overlay.add_file('nac-full/mask.list', mask_body)
        overlay.add_file('nac-full/scripts/mocks/40-nav-internet.sh',
                         b'#!/bin/sh\n# stale cached W4 hook\n'
                         b'nac_mock_w4_xvfb_required() { return 0; }\n', 0o755)
        path = Path(tmp) / 'concatenated-base.cpio.gz'
        # cpio -o pads each archive to a 512-byte block; the padding is what
        # stops the single-archive parser (stock_full_boot.cpio_parse).
        path.write_bytes(gzip.compress(firmware.finish() + b'\0' * 512 +
                                       overlay.finish(), mtime=0))
        return path

    def test_mask_lookup_walks_the_concatenated_base_archives(self):
        """The authoritative packed mask.list lives in the SECOND archive."""
        import gzip
        mask_body = (b'# packed copy\nwayland.service\n'
                     b'ovip-core-ssw-window-manager.service\n')
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_concatenated_base(tmp, mask_body)
            # The single-archive read (stock_full_boot.cpio_parse, which stops
            # at the inter-archive padding) only ever sees the firmware half;
            # every nac-full member lives in the second archive.
            whole = gzip.decompress(base.read_bytes())
            first_half = [rec['name']
                          for rec in stock_full_boot.cpio_parse(whole)]
            self.assertNotIn('nac-full/mask.list', first_half)
            self.assertIn('init', first_half)
            # The walker reaches the packed overlay copy ...
            self.assertEqual(
                build_gal_shim_overlay.extract_member(base, 'nac-full/mask.list'),
                mask_body)
            # ... so the authoritative packed mask.list is used, not the
            # overlay-source fallback.
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'shim', base, self._libgal(tmp), out)
            self.assertEqual(summary['mask_src'], 'base')
            self.assertEqual(summary['mask_removed'], ['wayland.service'])

    def test_shim_cpio_refreshes_the_stale_mock_net_hook(self):
        """W63: a cached base must not keep the old 240 s Xvfb wait alive.

        `nac-mock-*.service` sources the STAGED copy
        (`. /run/nac-full/mocks/40-nav-internet.sh`, i.e. /nac-full/scripts/
        mocks from the image, copied by stage.sh). The appended gal cpio is
        unpacked last, so packing the worktree copy here overrides the cached
        member without a full prepare_rt.py rebuild.
        """
        import gzip
        source = (ROOT / 'emulator-rt/guest/stock-overlay/scripts/mocks/'
                         '40-nav-internet.sh').read_bytes()
        self.assertIn(b'NAC_MOCK_W4_SHIM_MARKER', source)
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_concatenated_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            summary = build_gal_shim_overlay.build_overlay_cpio(
                'shim', base, self._libgal(tmp), out)
            for member in ('nac-full/scripts/mocks/40-nav-internet.sh',
                           'nac-full/scripts/mocks/20-vehicle-status.sh',
                           'nac-full/scripts/mocks/30-radio-audio.sh',
                           'nac-full/stage.sh',
                           'nac-full/scripts/prepare.sh',
                           'nac-full/scripts/report.sh',
                           'nac-full/scripts/wait-master-broker.sh'):
                self.assertIn(member, summary['refreshed'])
            # Later members win at boot: the last record for the name is the
            # worktree copy, not the stale cached one.
            last = {}
            for rec in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes())):
                if stat.S_ISREG(rec['mode']):
                    last[rec['name']] = rec
            hook = last['nac-full/scripts/mocks/40-nav-internet.sh']
            self.assertEqual(hook['body'], source)
            self.assertIn(b'NAC_MOCK_NET_ENV_DISPLAY', hook['body'])
            self.assertEqual(hook['mode'] & 0o111, 0o111)
            # The refreshed report.sh is the fixed one, and every mock hook
            # source that exists in the tree is packed.
            self.assertEqual(
                last['nac-full/scripts/report.sh']['body'],
                (ROOT / 'emulator-rt/guest/stock-overlay/report.sh')
                .read_bytes())
            packed_mocks = {name for name in last
                            if name.startswith('nac-full/scripts/mocks/')}
            tree_mocks = {f'nac-full/scripts/mocks/{p.name}'
                          for p in (ROOT / 'emulator-rt/guest/stock-overlay/'
                                           'scripts/mocks').glob('*.sh')}
            self.assertEqual(packed_mocks, tree_mocks)
            # Stub mode carries none of them (its job is the device node).
            out_stub = Path(tmp) / 'stub.cpio.gz'
            stub = build_gal_shim_overlay.build_overlay_cpio(
                'stub', base, None, out_stub)
            self.assertEqual(stub['refreshed'], [])
            stub_names = {rec['name'] for rec in stock_full_boot.cpio_parse(
                gzip.decompress(out_stub.read_bytes()))}
            self.assertFalse(any('mocks/' in name for name in stub_names))

    def test_home_bus_listener_independent_opt_in(self):
        import gzip
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_concatenated_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            lib = self._libgal(tmp)

            def packed(flag):
                with mock.patch.dict(os.environ, {'NAC_STOCK_HOME_BUS': flag}):
                    build_gal_shim_overlay.build_overlay_cpio('shim', base, lib, out)
                return {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes())) if 'home-bus' in r['name']}

            self.assertEqual(packed('0'), {})
            with self.assertRaisesRegex(SystemExit, 'requires nac-home-bus'):
                packed('1')
            lib.with_name('nac-home-bus').write_bytes(b'listener')
            members = packed('1')
            self.assertEqual(len(members), 3)
            self.assertEqual(members['nac-full/scripts/nac-home-bus'], b'listener')
            units = 'nac-full/run/systemd/system/'
            self.assertIn(b'Wants=nac-home-bus.service',
                          members[units + 'nac-full-os.target.d/zz-home-bus.conf'])
            unit = members[units + 'nac-home-bus.service']
            self.assertIn(b'/usr/bin/timeout -t 185 -s KILL /run/nac-full/nac-home-bus', unit)
            self.assertNotIn(b'nac-broker.service', unit)
            self.assertNotIn(b'LD_PRELOAD', unit)

    def test_vuc_watch_only_inherits_keeper_fd_when_requested(self):
        import gzip
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_concatenated_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            lib = self._libgal(tmp)
            def packed(flag):
                with mock.patch.dict(os.environ, {'NAC_STOCK_VUC_WATCH': flag}):
                    build_gal_shim_overlay.build_overlay_cpio('shim', base, lib, out)
                return {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes())) if 'nac-vuc-watch' in r['name']
                        or 'nac-vuc-key.service.d/zz-watch.conf' in r['name']}

            self.assertEqual(packed('0'), {})
            with self.assertRaisesRegex(SystemExit, 'requires nac-vuc-watch'):
                packed('1')
            lib.with_name('nac-vuc-watch').write_bytes(b'fixture')
            members = packed('1')
            self.assertEqual(members['nac-full/scripts/nac-vuc-watch'], b'fixture')
            unit = members['nac-full/run/systemd/system/nac-vuc-key.service.d/zz-watch.conf']
            self.assertEqual(unit.count(b'/dev/vuc_key'), 1)
            self.assertIn(b'exec 9<>/dev/vuc_key; /run/nac-full/nac-vuc-watch; '
                          b'while :; do /bin/sleep 3600; done', unit)

    def test_private_home_call_requires_pinned_helper(self):
        import gzip
        from unittest import mock
        with tempfile.TemporaryDirectory() as tmp:
            base = self._write_concatenated_base(tmp, b'wayland.service\n')
            out = Path(tmp) / 'gal.cpio.gz'
            lib = self._libgal(tmp)
            helper = lib.with_name('libNacHomeCall.so')
            def packed(flag):
                with mock.patch.dict(os.environ, {'NAC_STOCK_HOME_CALL': flag}):
                    build_gal_shim_overlay.build_overlay_cpio('shim', base, lib, out)
                return {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes()))}
            with self.assertRaisesRegex(SystemExit, 'libNacHomeCall'):
                packed('1')
            helper.write_bytes(b'old send-only helper')
            with self.assertRaisesRegex(SystemExit, 'libNacHomeCall'):
                packed('1')
            members = packed('0')
            self.assertNotIn('nac-full/scripts/libNacHomeCall.so', members)
            broker = 'nac-full/run/systemd/system/nac-broker.service.d/zz-gal-shim.conf'
            self.assertNotIn(b'NAC_STOCK_HOME_CALL', members[broker])

    def test_home_watch_is_independent_and_opt_in(self):
        import gzip
        from unittest import mock

        def packed(flag, retry='0'):
            with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(
                    os.environ, {'NAC_STOCK_HOME_TRACE': flag, 'NAC_STOCK_HOME_RETRY': retry}):
                base = self._write_concatenated_base(tmp, b'wayland.service\n')
                out = Path(tmp) / 'gal.cpio.gz'
                build_gal_shim_overlay.build_overlay_cpio(
                    'shim', base, self._libgal(tmp), out)
                return {r['name']: r['body'] for r in stock_full_boot.cpio_parse(
                    gzip.decompress(out.read_bytes())) if 'home-watch' in r['name']
                        or 'home-retry' in r['name'] or
                        (retry == '1' and 'nac-broker.service.d/zz-gal-shim' in r['name'])}

        self.assertEqual(packed('0'), {})
        members = packed('1')
        units = 'nac-full/run/systemd/system/'
        self.assertEqual(len(members), 3)
        self.assertIn(b'Wants=nac-home-watch.service',
                      members[units + 'nac-full-os.target.d/zz-home-watch.conf'])
        unit = members[units + 'nac-home-watch.service']
        self.assertIn(b'After=nac-report.service', unit)
        self.assertIn(b'/usr/bin/timeout -t 65 ', unit)
        script = members['nac-full/scripts/home-watch.sh']
        self.assertNotIn(b'/dev/vuc_key', script)
        self.assertNotIn(b'of=/dev/', script)
        retry = packed('0', '1')
        self.assertEqual(len(retry), 3)
        self.assertIn(b'Environment=NAC_STOCK_HOME_RETRY=1',
                      retry[units + 'nac-broker.service.d/zz-gal-shim.conf'])
        self.assertIn(b'Wants=nac-home-retry.service',
                      retry[units + 'nac-full-os.target.d/zz-home-retry.conf'])
        service = retry[units + 'nac-home-retry.service']
        self.assertIn(b'After=nac-broker.service', service)
        self.assertNotIn(b'nac-report', service)
        self.assertIn(b'/usr/bin/timeout -t 25 -s KILL /bin/sh /run/nac-full/stock-home.sh retry', service)

    def test_broker_lifecycle_opt_ins_propagated_independently(self):
        """NAC_STOCK_SETTINGS_START and NAC_STOCK_NSM_ADVANCE are default-off
        and independently propagated into nac-broker.service.d/zz-gal-shim.conf.
        """
        import gzip
        from unittest import mock
        dropin = 'nac-full/run/systemd/system/nac-broker.service.d/zz-gal-shim.conf'

        def build_dropin(env_overrides):
            with tempfile.TemporaryDirectory() as tmp:
                base = self._write_concatenated_base(tmp, b'wayland.service\n')
                out = Path(tmp) / 'gal.cpio.gz'
                clean = {k: v for k, v in os.environ.items()
                         if k not in ('NAC_STOCK_SETTINGS_START',
                                      'NAC_STOCK_NSM_ADVANCE',
                                      'NAC_STOCK_HOME_SKIP',
                                      'NAC_STOCK_HMI_APPS')}
                clean.update(env_overrides)
                with mock.patch.dict(os.environ, clean, clear=True):
                    build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out)
                for rec in stock_full_boot.cpio_parse(
                        gzip.decompress(out.read_bytes())):
                    if rec['name'] == dropin:
                        return rec['body']
                self.fail(f'{dropin} missing from shim overlay')

        default_body = build_dropin({})
        self.assertNotIn(b'NAC_STOCK_SETTINGS_START', default_body)
        self.assertNotIn(b'NAC_STOCK_NSM_ADVANCE', default_body)
        self.assertIn(b'TimeoutStartSec=300s\n', default_body)
        self.assertIn(b'NAC_FULLOS_BROKER_MASTER_SECS=120\n', default_body)
        self.assertIn(b'NAC_FULLOS_BROKER_HMI_SECS=120\n', default_body)

        for mode in ('1', 'all'):
            with self.subTest(hmi_apps=mode):
                body = build_dropin({'NAC_STOCK_HMI_APPS': mode})
                self.assertIn(f'Environment=NAC_STOCK_HMI_APPS={mode}\n'.encode(), body)
                self.assertEqual(re.findall(rb'^TimeoutStartSec=\d+s$', body, re.M),
                                 [b'TimeoutStartSec=600s'])

        settings_only = build_dropin({'NAC_STOCK_SETTINGS_START': '1'})
        self.assertIn(b'Environment=NAC_STOCK_SETTINGS_START=1\n', settings_only)
        self.assertNotIn(b'NAC_STOCK_NSM_ADVANCE', settings_only)
        # Settings prestart waits for the HMI responsiveness retry loop too.
        self.assertEqual(
            re.findall(rb'^TimeoutStartSec=\d+s$', settings_only, re.M),
            [b'TimeoutStartSec=600s'])

        nsm_only = build_dropin({'NAC_STOCK_NSM_ADVANCE': '1'})
        self.assertNotIn(b'NAC_STOCK_SETTINGS_START', nsm_only)
        self.assertIn(b'Environment=NAC_STOCK_NSM_ADVANCE=1\n', nsm_only)

        both = build_dropin({'NAC_STOCK_SETTINGS_START': '1',
                             'NAC_STOCK_NSM_ADVANCE': '1'})
        self.assertIn(b'Environment=NAC_STOCK_SETTINGS_START=1\n', both)
        self.assertIn(b'Environment=NAC_STOCK_NSM_ADVANCE=1\n', both)

        skip = build_dropin({'NAC_STOCK_HOME_SKIP': '1'})
        self.assertIn(b'Environment=NAC_STOCK_HOME_SKIP=1\n', skip)
        self.assertNotIn(b'NAC_STOCK_SETTINGS_START', skip)

        for var in ('NAC_STOCK_SETTINGS_START', 'NAC_STOCK_NSM_ADVANCE',
                    'NAC_STOCK_HOME_SKIP'):
            with self.subTest(invalid=var):
                with self.assertRaises(SystemExit):
                    build_dropin({var: '2'})

    def test_queue_pacing_knobs_are_validated_and_propagated(self):
        """Tuning knobs reach the guest, and an invalid value never boots.

        broker.sh owns the defaults; an explicit host value is range-checked
        here and written into the same broker drop-in. Nothing is propagated
        when unset, so the guest script stays the single source of truth.
        """
        import gzip
        from unittest import mock
        dropin = 'nac-full/run/systemd/system/nac-broker.service.d/zz-gal-shim.conf'
        knobs = ('NAC_STOCK_HMI_STAGGER_SECS', 'NAC_STOCK_HMI_QUEUE_SECS',
                 'NAC_STOCK_HMI_PRESTART_SECS', 'NAC_STOCK_HMI_PROBE_TRIES')

        def build_dropin(env_overrides):
            with tempfile.TemporaryDirectory() as tmp:
                base = self._write_concatenated_base(tmp, b'wayland.service\n')
                out = Path(tmp) / 'gal.cpio.gz'
                clean = {k: v for k, v in os.environ.items() if k not in knobs}
                clean.update(env_overrides)
                with mock.patch.dict(os.environ, clean, clear=True):
                    build_gal_shim_overlay.build_overlay_cpio(
                        'shim', base, self._libgal(tmp), out)
                for rec in stock_full_boot.cpio_parse(
                        gzip.decompress(out.read_bytes())):
                    if rec['name'] == dropin:
                        return rec['body']
                self.fail(f'{dropin} missing from shim overlay')

        default_body = build_dropin({})
        for knob in knobs:
            self.assertNotIn(knob.encode(), default_body)

        body = build_dropin({'NAC_STOCK_HMI_STAGGER_SECS': '4',
                             'NAC_STOCK_HMI_QUEUE_SECS': '60',
                             'NAC_STOCK_HMI_PRESTART_SECS': '0',
                             'NAC_STOCK_HMI_PROBE_TRIES': '2'})
        for line in (b'Environment=NAC_STOCK_HMI_STAGGER_SECS=4\n',
                     b'Environment=NAC_STOCK_HMI_QUEUE_SECS=60\n',
                     b'Environment=NAC_STOCK_HMI_PRESTART_SECS=0\n',
                     b'Environment=NAC_STOCK_HMI_PROBE_TRIES=2\n'):
            self.assertIn(line, body)

        for knob, bad in (('NAC_STOCK_HMI_STAGGER_SECS', '31'),
                          ('NAC_STOCK_HMI_STAGGER_SECS', '-1'),
                          ('NAC_STOCK_HMI_STAGGER_SECS', 'later'),
                          ('NAC_STOCK_HMI_QUEUE_SECS', '0'),
                          ('NAC_STOCK_HMI_PRESTART_SECS', '121'),
                          ('NAC_STOCK_HMI_PROBE_TRIES', '0'),
                          ('NAC_STOCK_HMI_PROBE_TRIES', '7')):
            with self.subTest(knob=knob, value=bad):
                with self.assertRaises(SystemExit):
                    build_dropin({knob: bad})

        def timeout_of(body):
            match = re.search(rb'^TimeoutStartSec=(\d+)s$', body, re.M)
            return int(match.group(1))

        # The queue must fit inside the oneshot deadline, so tuned pacing can
        # never be cut off by systemd: 300 s base + barrier + 5 gaps + poll.
        self.assertEqual(timeout_of(build_dropin(
            {'NAC_STOCK_HMI_APPS': '1'})), 600)
        self.assertEqual(timeout_of(build_dropin(
            {'NAC_STOCK_HMI_APPS': '1',
             'NAC_STOCK_HMI_STAGGER_SECS': '4',
             'NAC_STOCK_HMI_QUEUE_SECS': '60'})), 600)
        self.assertEqual(timeout_of(build_dropin(
            {'NAC_STOCK_HMI_APPS': '1',
             'NAC_STOCK_HMI_STAGGER_SECS': '30',
             'NAC_STOCK_HMI_QUEUE_SECS': '300',
             'NAC_STOCK_HMI_PRESTART_SECS': '120'})), 870)
        # Without the app queue the non-queue deadline stays at the 300 s floor.
        self.assertEqual(timeout_of(build_dropin(
            {'NAC_STOCK_HMI_QUEUE_SECS': '300'})), 300)


class LauncherAssembly(unittest.TestCase):
    """End-to-end --prepare-only runs (zig + dtc + assets required)."""

    @classmethod
    def setUpClass(cls):
        cls.zig = zig_path()
        cls.assets = default_assets()
        if not (cls.zig and shutil.which('dtc') and cls.assets):
            raise unittest.SkipTest('zig/dtc/base image not available on '
                                    'this host')

    def test_default_assembly_has_no_gal_members(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_ASSETS': str(self.assets)})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn('NAC_STOCK_LVDS platform=', r.stdout)
        self.assertNotIn('NAC_GAL_SHIM_CPIO', r.stdout)
        self.assertNotIn('NAC_GALCORE_STUB', r.stdout)
        # Default (non-shim) lane keeps the fb0 bridge staging.
        self.assertNotIn('native_fb_bridge=excluded', r.stdout)

    def test_asset_fallback_discovers_stock_wayland_clients(self):
        from unittest import mock

        if (ROOT / 'firmware').exists():
            self.skipTest('launcher asset fallback requires an asset-free checkout')
        media = (self.assets / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/'
                 'ubifs-root/etc/systemd/system/ovip-sys-media-app.service')
        if not media.is_file():
            self.skipTest('unpacked stock Media unit unavailable')
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('NAC_ASSETS', None)
            os.environ.pop('NAC_GAL_ROOTFS', None)
            r = sh(str(LAUNCHER), '--stock-ui', '--headless', '--prepare-only')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('NAC_GAL_SHIM_MEMBER nac-full/run/systemd/system/'
                      'ovip-sys-media-app.service.d/zz-mesa-wayland.conf', r.stdout)

    def test_shim_assembly_with_pipeline_fixture(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / 'nac_gal_soft2d_fixture.c'
            fixture.write_text(FIXTURE_C)
            r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
                   env={'NAC_ASSETS': str(self.assets),
                        'NAC_STOCK_GAL_SHIM': '1',
                        'NAC_GAL_SOFT2D_SRC': str(fixture)})
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn('NAC_STOCK_LVDS platform=conti,lvds_display_driver status=okay', r.stdout)
            self.assertIn('NAC_STOCK_GAL_SHIM native_fb_bridge=excluded', r.stdout)
            self.assertIn('NAC_GAL_SOFT2D_BUILD', r.stdout)
            self.assertIn('NAC_GAL_SHIM_CPIO mode=shim', r.stdout)
            self.assertIn('mask_removed=wayland.service', r.stdout)
            for member in ('nac-full/helpers/libGAL.so',
                           'nac-full/scripts/galcore-stub.sh',
                           'nac-full/run/systemd/system/nac-galcore-stub.service',
                           'nac-full/run/systemd/system/nac-gal-bind.service',
                'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf',
                'nac-full/run/systemd/system/nac-broker.service.d/zz-gal-shim.conf',
                           'nac-full/mask.list'):
                self.assertIn(f'NAC_GAL_SHIM_MEMBER {member}', r.stdout)
            # A cached base image carries the harness script from its own build;
            # the appended overlay must refresh it so an interactive boot skips
            # the diagnostic cwh_capture (468c9b9c) instead of running it.
            self.assertIn('NAC_GAL_SHIM_REFRESHED '
                          'nac-full/scripts/carplay-wireless-harness.sh',
                          r.stdout)

    def test_lvds_opt_out_preserves_gal(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_ASSETS': str(self.assets), 'NAC_STOCK_GAL_SHIM': '1',
                    'NAC_STOCK_LVDS': '0'})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('NAC_GAL_SHIM_CPIO mode=shim', r.stdout)
        self.assertNotIn('NAC_STOCK_LVDS platform=', r.stdout)

    def test_diag_keeps_lvds_disabled(self):
        # The old bare diag lane is now --stock-os; the bare command is the
        # full stock-UI lane, which enables the LVDS match with the GAL shim.
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_ASSETS': str(self.assets)})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertNotIn('NAC_STOCK_LVDS platform=', r.stdout)

    def test_stub_assembly(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_ASSETS': str(self.assets),
                    'NAC_STOCK_GALCORE_STUB': '1'})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn('NAC_STOCK_LVDS platform=', r.stdout)
        self.assertIn('NAC_GAL_SHIM_CPIO mode=stub', r.stdout)
        self.assertIn('NAC_GAL_SHIM_MEMBER nac-full/scripts/with-galcore-stub',
                      r.stdout)
        self.assertNotIn('nac-full/helpers/libGAL.so', r.stdout)
        # Stub-only keeps the fb0 bridge (it is the observation/prep lane for
        # option A); only the shim mode is the genuine stock display.
        self.assertNotIn('native_fb_bridge=excluded', r.stdout)

    def test_diag_assembly_packs_hmi_console_dropin(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture = Path(tmp) / 'nac_gal_soft2d_fixture.c'
            fixture.write_text(FIXTURE_C)
            common = {'NAC_ASSETS': str(self.assets),
                      'NAC_STOCK_GAL_SHIM': '1',
                      'NAC_GAL_SOFT2D_SRC': str(fixture)}
            with_diag = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
                           env={**common, 'NAC_STOCK_GAL_DIAG': '1'})
            self.assertEqual(with_diag.returncode, 0,
                             with_diag.stdout + with_diag.stderr)
            self.assertIn('diag=1', with_diag.stdout)
            for unit in (
                'ovip-sys-hmi-uifwkappprocess.service',
                'ovip-sys-hmi-systemapp.service',
                'ovip-sys-hmi-uifwkmasterprocess.service',
                'wayland.service',
            ):
                dropin = f'nac-full/run/systemd/system/{unit}.d/zz-nac-gal-diag.conf'
                self.assertIn(f'NAC_GAL_SHIM_MEMBER {dropin}', with_diag.stdout)
            self.assertIn('NAC_GAL_SHIM_MEMBER nac-full/helpers/libNacQScreenProbe.so',
                          with_diag.stdout)
            without = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
                         env=common)
            self.assertEqual(without.returncode, 0, without.stderr)
            self.assertIn('diag=0', without.stdout)
            self.assertNotIn('zz-nac-gal-diag.conf', without.stdout)

    def test_undelivered_source_fails_cleanly(self):
        r = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
               env={'NAC_ASSETS': str(self.assets),
                    'NAC_STOCK_GAL_SHIM': '1',
                    'NAC_GAL_SOFT2D_SRC': str(
                        Path(tempfile.gettempdir()) / 'not-delivered.c')})
        self.assertEqual(r.returncode, 3)
        self.assertIn('nac_gal_soft2d.c not delivered yet', r.stderr)

    def test_broker_lifecycle_opt_in_validation(self):
        for var in ('NAC_STOCK_SETTINGS_START', 'NAC_STOCK_NSM_ADVANCE',
                    'NAC_STOCK_HOME_TRACE', 'NAC_STOCK_HOME_RETRY', 'NAC_STOCK_HOME_CALL',
                    'NAC_STOCK_VUC_WATCH', 'NAC_STOCK_HOME_BUS'):
            with self.subTest(var=var):
                bad = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
                         env={'NAC_ASSETS': str(self.assets),
                              'NAC_STOCK_GAL_SHIM': '1', var: '2'})
                self.assertEqual(bad.returncode, 2)
                self.assertIn(f'{var} must be 0 or 1', bad.stderr)
                no_shim = sh(str(LAUNCHER), '--stock-os', '--prepare-only',
                             env={'NAC_ASSETS': str(self.assets), var: '1'})
                self.assertEqual(no_shim.returncode, 2)
                self.assertIn(f'{var}=1 requires NAC_STOCK_GAL_SHIM=1',
                              no_shim.stderr)


class AbiChecker(unittest.TestCase):
    """The checker rejects a non-conforming shim and reads real ELFs."""

    def _build_fixture(self, tmp):
        zig = zig_path()
        if not zig:
            self.skipTest('zig not available')
        src = Path(tmp) / 'fixture.c'
        src.write_text(FIXTURE_C)
        out = Path(tmp) / 'libGAL.so'
        r = subprocess.run(
            [str(zig), 'cc', '-target', 'arm-linux.3.10.0-gnueabihf.2.18',
             '-mcpu=cortex_a9', '-Os', '-fno-stack-protector', '-fPIC',
             '-shared', '-Wl,-soname,libGAL.so', '-o', str(out), str(src)],
            capture_output=True, text=True, timeout=300,
            env={**os.environ,
                 'ZIG_CACHE_DIR': '/tmp/zig-cache',
                 'ZIG_GLOBAL_CACHE_DIR': '/tmp/zig-global-cache'})
        self.assertEqual(r.returncode, 0, r.stderr)
        return out

    def test_fixture_fails_with_missing_symbols(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = self._build_fixture(tmp)
            r = subprocess.run(
                [sys.executable, str(ROOT / 'tools/check_gal_shim_abi.py'),
                 str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn('verdict=fail', r.stdout)
            self.assertIn('gco2D_Blit', r.stdout)

    def test_missing_file_errors(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / 'tools/check_gal_shim_abi.py'),
             str(ROOT / 'emulator-rt/guest/does-not-exist.so')],
            capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)

    def test_shipped_libgal_passes(self):
        """Sanity: the shipped Vivante libGAL.so exports the full surface.

        Read-only firmware inspection; skipped when the tree is absent.
        """
        shipped = (Path.home() / 'Documents/peugeot/firmware/w4-44.07.33.32/'
                   'unpacked/rootfs-nand/ubifs-root/usr/lib/libGAL.so')
        if not shipped.is_file():
            self.skipTest('firmware tree not present')
        r = subprocess.run(
            [sys.executable, str(ROOT / 'tools/check_gal_shim_abi.py'),
             str(shipped)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('verdict=pass', r.stdout)


class ReportDisplayWatch(unittest.TestCase):
    """report.sh exposes the display-stack owners and the no-bridge fact."""

    def test_watch_rows_and_bridge_probe(self):
        text = (ROOT / 'emulator-rt/guest/stock-overlay/report.sh').read_text()
        # Wayland compositor + every display-stack owner is watched.
        for token in ('wayland.service', 'DispMgrDaemon', 'SurfaceManager',
                      'DisplayConfigurationService', 'wayland-viv-compositor',
                      'winston'):
            self.assertIn(token, text)
        # Provenance markers: display mode + native-fb bridge absence.
        self.assertIn('NAC_FULLOS_DISPLAY_MODE', text)
        self.assertIn('NAC_FULLOS_FB_BRIDGE', text)

    def test_launcher_excludes_bridge_in_shim_mode(self):
        text = (ROOT / 'run-native-qemu.sh').read_text()
        self.assertIn('native_fb_bridge=excluded', text)


class ClosureChecker(unittest.TestCase):
    """The closure checker isolates the HMI 127 offline (rootfs required)."""

    ROOTFS = (Path.home() / 'Documents/peugeot/firmware/w4-44.07.33.32/'
              'unpacked/rootfs-nand/ubifs-root')

    def _run(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / 'tools/check_gal_client_closure.py'),
             '--root', str(self.ROOTFS),
             '--client', str(self.ROOTFS / 'usr/bin/ovip/HMIInternalApplication/HMIInternalApplication'),
             *args], capture_output=True, text=True, timeout=300)

    def test_shim_missing_vs_vendor_complete(self):
        if not self.ROOTFS.is_dir():
            self.skipTest('firmware rootfs not present')
        vendor = self.ROOTFS / 'usr/lib/libGAL.so'
        # Vendor libGAL in scope: the closure resolves completely.
        r = self._run('--libgal', str(vendor))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('verdict=complete', r.stdout)
        self.assertIn('gco_imports=319', r.stdout)

    def test_shim_reports_missing_and_first_candidates(self):
        if not self.ROOTFS.is_dir():
            self.skipTest('firmware rootfs not present')
        # Any non-libGAL ELF as the "shim" must leave the EGL/GLES closure
        # unsatisfied; the checker names the first-call candidates.
        r = self._run('--libgal', str(ROOT / 'emulator-rt/guest/libEmpty.so'),
                      '--strict')
        self.assertEqual(r.returncode, 1)
        self.assertIn('verdict=missing', r.stdout)
        for candidate in ('gcoSURF_ResolveRect', 'gcoOS_GetDisplayByIndex',
                          'gcoOS_WaitSignal'):
            self.assertIn(f'first-call candidate: {candidate}', r.stdout)


HOOKS = (ROOT / 'emulator-rt/guest/stock-overlay/scripts/mocks/40-nav-internet.sh',
         ROOT / 'emulator-rt/guest/services.d/40-nav-internet.sh')


def hook_function(path, name):
    """The exact shell function body `name` from a guest hook file.

    The hooks start the mock services and are not sourceable in a unit test, so
    every assertion below runs the real function text in a stub environment
    (same technique as tests/test_wifi_control_mode.py).
    """
    text = path.read_text()
    start = text.index(f'{name}() {{')
    end = text.index('\n}\n', start) + 3
    return text[start:end]


class MockNetEnvWaitShimAware(unittest.TestCase):
    """The mock net/nav environment wait must not wait for Xvfb in shim mode.

    `NAC_STOCK_GAL_SHIM=1` boots the stock Wayland compositor and
    condition-skips `nac-xvfb.service` (build_gal_shim_overlay.py packs
    `ConditionPathExists=!/run/nac-full/with-gal-shim` on that unit), so
    /tmp/.X11-unix/X0 is never created. The old unconditional
    `[ -S /tmp/.X11-unix/X0 ]` requirement therefore burned the whole
    NAC_MOCK_NAV_NET_ENV_WAIT cap (240 s) on every gated shim run, and it does
    so twice per boot because nac-mock-net.service and nac-mock-nav.service
    both source this hook. The legacy Xvfb lane must keep the old contract.
    """

    def _wait(self, hook, marker=None, xvfb=None, cap='2', net='10.0.2.15',
              socket_present=False):
        with tempfile.TemporaryDirectory() as tmp:
            tmpdir = Path(tmp)
            fake = tmpdir / 'ifconfig'
            body = '#!/bin/sh\n'
            body += 'echo "eth0      Link encap:Ethernet"\n' if net else 'exit 1\n'
            if net:
                body += f'echo "          inet addr:{net}  Bcast:10.0.2.255"\n'
            fake.write_text(body)
            fake.chmod(0o755)
            sock_path = tmpdir / 'X0'
            hold = None
            if socket_present:
                hold = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                hold.bind(str(sock_path))
            env = {
                'PATH': f'{tmpdir}:/usr/bin:/bin:/usr/sbin:/sbin',
                'NAC_MOCK_NAV_NET_ENV_WAIT': cap,
                'NAC_MOCK_W4_SHIM_MARKER': str(tmpdir / 'with-gal-shim'),
                'NAC_MOCK_W4_X11_SOCKET': str(sock_path),
            }
            if marker:
                (tmpdir / 'with-gal-shim').write_text('1\n')
            if xvfb is not None:
                env['NAC_MOCK_NAV_NET_XVFB'] = xvfb
            script = (hook_function(hook, 'nac_mock_w4_xvfb_required') + '\n' +
                      hook_function(hook, 'nac_mock_w4_env_wait') + '\n' +
                      'nac_mock_w4_env_wait\n')
            try:
                r = subprocess.run(['sh', '-c', script], env=env,
                                   capture_output=True, text=True, timeout=120)
            finally:
                if hold is not None:
                    hold.close()
            self.assertEqual(r.returncode, 0, r.stderr)
            return r.stdout

    def test_legacy_lane_still_requires_the_x_socket(self):
        for hook in HOOKS:
            with self.subTest(hook=hook.name, path=str(hook.parent)):
                out = self._wait(hook, cap='2')
                # Requirement unchanged: no socket -> the cap is consumed.
                self.assertIn('NAC_MOCK_NET_ENV_READY xvfb=0 net=1 wait=2s', out)
                self.assertNotIn('NAC_MOCK_NET_ENV_DISPLAY', out)

    def test_legacy_lane_breaks_immediately_when_socket_and_net_are_up(self):
        for hook in HOOKS:
            with self.subTest(hook=hook.name, path=str(hook.parent)):
                out = self._wait(hook, cap='5', socket_present=True)
                self.assertIn('NAC_MOCK_NET_ENV_READY xvfb=1 net=1 wait=0s', out)
                self.assertNotIn('NAC_MOCK_NET_ENV_DISPLAY', out)

    def test_shim_lane_does_not_wait_for_the_disabled_xvfb(self):
        for hook in HOOKS:
            with self.subTest(hook=hook.name, path=str(hook.parent)):
                out = self._wait(hook, marker=True, cap='240')
                self.assertIn('NAC_MOCK_NET_ENV_READY xvfb=n/a net=1 wait=0s', out)
                self.assertIn('NAC_MOCK_NET_ENV_DISPLAY mode=stock-wayland '
                              'xvfb=skipped reason=with-gal-shim', out)

    def test_shim_lane_still_waits_for_the_slirp_address(self):
        for hook in HOOKS:
            with self.subTest(hook=hook.name, path=str(hook.parent)):
                out = self._wait(hook, marker=True, cap='1', net=None)
                self.assertIn('NAC_MOCK_NET_ENV_READY xvfb=n/a net=0 wait=1s', out)

    def test_explicit_override_wins_over_the_marker(self):
        for hook in HOOKS:
            with self.subTest(hook=hook.name, path=str(hook.parent)):
                # Legacy lane may be forced back on (byte-identical contract).
                out = self._wait(hook, marker=True, xvfb='1', cap='1')
                self.assertIn('NAC_MOCK_NET_ENV_READY xvfb=0 net=1 wait=1s', out)
                # ... and the X requirement may be dropped without the marker.
                out = self._wait(hook, xvfb='0', cap='5')
                self.assertIn('NAC_MOCK_NET_ENV_READY xvfb=n/a net=1 wait=0s', out)

    def test_worker_uses_the_guard_and_the_marker_matches_the_shim_overlay(self):
        overlay = (ROOT / 'tools/build_gal_shim_overlay.py').read_text()
        # The guard mirrors the exact marker the shim overlay condition-ships.
        self.assertIn('ConditionPathExists=!/run/nac-full/with-gal-shim', overlay)
        for hook in HOOKS:
            text = hook.read_text()
            self.assertIn('nac_mock_w4_env_wait\n', text)
            self.assertIn(
                'NAC_MOCK_W4_SHIM_MARKER=${NAC_MOCK_W4_SHIM_MARKER:'
                '-/run/nac-full/with-gal-shim}', text)
            # The unconditional X-socket requirement is gone from the worker.
            self.assertNotIn('[ -S /tmp/.X11-unix/X0 ] && xok=1', text)


REPORT = ROOT / 'emulator-rt/guest/stock-overlay/report.sh'
CRASH_EXTRACT = ROOT / 'emulator-rt/guest/stock-overlay/crash-extract.sh'


def source_block(path, start, end):
    """The exact shell text from `start` through `end` in a guest script."""
    text = path.read_text()
    first = text.index(start)
    last = text.index(end, first) + len(end)
    return text[first:last]


class ReportLaneWaitBudget(unittest.TestCase):
    """W63: report.sh's three journal waits must not run to bound in the
    GAL-shim / stock-wayland lane.

    The Slot 3 W62 console (`/tmp/w62-p0-mesa-slot3`) brackets the report at
    uptime 60.25 s (BEGIN) to ~236 s (DONE) with three bound-exhausted waits:
    the mock readiness wait (`NAC_FULLOS_MOCK_READY … line=-` for all four
    units, 62 s), the HMI stream wait (`NAC_FULLOS_HMI_STREAM connected=0
    line=-`, 58 s) and crash-extract's 20 x 1 s absence wait (26 s). The markers
    those waits poll for cannot appear in that lane (the mocks log to the serial
    tty, the native-fb bridge is not staged), so only the budgets change. The
    legacy Xvfb lane must keep 12 x 5 s / 20 s exactly.
    """

    def _run_wait(self, marker_found=False, shim=True, override=None):
        """Run the real report_journal_wait() with stubbed journalctl/sleep."""
        script = (hook_function(REPORT, 'report_journal_wait') + '\n' +
                  'report_journal_wait ovip-sys-hmi-uifwkappprocess.service '
                  "'NAC_RT_STREAM_CONNECTED|NAC_NATIVE_FB_FRAME'\n")
        env = {
            'PATH': '/usr/bin:/bin:/usr/sbin:/sbin',
            'report_shim': '1' if shim else '0',
        }
        if shim:
            env.update({'journal_iters': '2', 'journal_step': '2'})
        else:
            env.update({'journal_iters': '12', 'journal_step': '5'})
        if override:
            env.update(override)
        prelude = ('journalctl() { '
                   + ('echo "NAC_NATIVE_FB_FRAME frame=1"; ' if marker_found
                      else ':; ') + '}\n'
                   'sleep() { echo "SLEPT $1"; }\n'
                   # report.sh calls /usr/bin/journalctl by absolute path; point
                   # that at the stub through a shell function is impossible, so
                   # the stub is injected by rewriting the call.
                   '')
        script = script.replace('/usr/bin/journalctl', 'journalctl')
        r = subprocess.run(['sh', '-c', prelude + script], env=env,
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        sleeps = [line for line in r.stdout.splitlines()
                  if line.startswith('SLEPT ')]
        return r.stdout.strip().splitlines()[-1], sleeps

    def test_shim_lane_uses_the_short_journal_budget(self):
        attempts, sleeps = self._run_wait(shim=True)
        self.assertEqual(attempts, '2')
        self.assertEqual(sleeps, ['SLEPT 2'])

    def test_legacy_lane_keeps_the_60s_journal_budget(self):
        attempts, sleeps = self._run_wait(shim=False)
        self.assertEqual(attempts, '12')
        self.assertEqual(sleeps, ['SLEPT 5'] * 11)

    def test_a_present_marker_breaks_the_wait_immediately(self):
        for shim in (True, False):
            with self.subTest(shim=shim):
                attempts, sleeps = self._run_wait(marker_found=True, shim=shim)
                self.assertEqual(attempts, '0')
                self.assertEqual(sleeps, [])

    def test_lane_budgets_and_the_legacy_defaults_are_pinned(self):
        text = REPORT.read_text()
        # The lane marker is the one build_gal_shim_overlay.py ships.
        self.assertIn('[ -e /run/nac-full/with-gal-shim ]', text)
        self.assertIn('journal_iters=${NAC_FULLOS_REPORT_JOURNAL_ITERS:-2}',
                      text)
        self.assertIn('journal_iters=${NAC_FULLOS_REPORT_JOURNAL_ITERS:-12}',
                      text)
        self.assertIn('journal_step=${NAC_FULLOS_REPORT_JOURNAL_STEP:-5}',
                      text)
        self.assertIn('crash_wait=${NAC_FULLOS_CRASH_WAIT:-20}', text)
        self.assertIn('crash_wait=${NAC_FULLOS_CRASH_WAIT:-2}', text)
        # The two journal waits go through the shared bounded helper.
        self.assertEqual(text.count('report_journal_wait '), 2)
        # crash-extract.sh keeps its evidence rows with the shorter budget.
        crash = CRASH_EXTRACT.read_text()
        for row in ('NAC_FULLOS_CRASH_REPORT_BEGIN',
                    'NAC_FULLOS_CRASH_REPORT_WAIT',
                    'NAC_FULLOS_CRASH_REPORT state=absent',
                    'NAC_FULLOS_CRASH_REPORT_END'):
            self.assertIn(row, crash)

    def test_every_required_witness_row_survives_the_shorter_budgets(self):
        text = REPORT.read_text()
        for row in ('NAC_FULLOS_UNIT', 'NAC_FULLOS_PROC', 'NAC_FULLOS_NAME',
                    'NAC_FULLOS_FAILED', 'NAC_FULLOS_MULTIUSER',
                    'NAC_FULLOS_MOCK_READY', 'NAC_FULLOS_HMI_STREAM',
                    'NAC_FULLOS_READY', 'NAC_FULLOS_REPORT_DONE'):
            self.assertIn(row, text)
        # New self-measuring rows (additive, never a replacement).
        for row in ('NAC_FULLOS_REPORT_STEP step=mock_journal_wait',
                    'NAC_FULLOS_REPORT_STEP step=stream_journal_wait',
                    'NAC_FULLOS_REPORT_SPAN'):
            self.assertIn(row, text)
        # report.sh still forwards the crash budget to crash-extract.sh.
        self.assertIn('NAC_FULLOS_CRASH_WAIT="$crash_wait"', text)

    def test_crash_extract_budget_is_lane_aware_and_env_overridable(self):
        block = source_block(CRASH_EXTRACT, 'crash_wait=${NAC_FULLOS_CRASH_WAIT',
                             'esac\n')
        for marker_file, override, expected in (
                ('missing', None, '20'),
                ('present', None, '2'),
                ('missing', 'NAC_FULLOS_CRASH_WAIT=7', '7'),
                # Report-forwarded garbage falls back to the lane default.
                ('present', 'NAC_FULLOS_CRASH_WAIT=abc', '2'),
                ('missing', 'NAC_FULLOS_CRASH_WAIT=', '20'),):
            with self.subTest(marker=marker_file, override=override):
                script = block.replace('/run/nac-full/with-gal-shim', './marker')
                with tempfile.TemporaryDirectory() as tmp:
                    if marker_file == 'present':
                        Path(tmp, 'marker').write_text('1\n')
                    env = {'PATH': '/usr/bin:/bin:/usr/sbin:/sbin'}
                    if override:
                        key, value = override.split('=', 1)
                        env[key] = value
                    r = subprocess.run(['sh', '-c', script + 'echo "$crash_wait"'],
                                       cwd=tmp, env=env, capture_output=True,
                                       text=True, timeout=60)
                    self.assertEqual(r.returncode, 0, r.stderr)
                    self.assertEqual(r.stdout.strip(), expected)


class MesaWaylandHardening(unittest.TestCase):
    # Synthetic-base and fake-libGAL fixtures shared with the cpio assembly
    # tests; overlay packing for the six HMI app units is asserted here too.
    _write_synthetic_base = MaskFilterAndCpioAssembly._write_synthetic_base
    _libgal = MaskFilterAndCpioAssembly._libgal
    """W66-U: 0x0 ABI, explicit Mesa staging, and general client coverage."""

    @staticmethod
    def _elf_needed(data):
        if data[:4] != b'\x7fELF':
            raise AssertionError('expected ELF binary')
        endian = '<' if data[5] == 1 else '>'
        elf_class = data[4]
        header_fmt = 'HHIIIIIHHHHHH' if elf_class == 1 else 'HHIQQQIHHHHHH'
        header = struct.unpack_from(endian + header_fmt, data, 16)
        section_offset, section_size, section_count = (
            header[5], header[10], header[11])
        section_fmt = 'IIIIIIIIII' if elf_class == 1 else 'IIQQQQIIQQ'
        sections = [
            struct.unpack_from(endian + section_fmt,
                               data, section_offset + i * section_size)
            for i in range(section_count)
        ]
        needed = []
        for section in sections:
            if section[1] != 6:
                continue
            strings_section = sections[section[6]]
            strings = data[strings_section[4]:
                           strings_section[4] + strings_section[5]]
            entry_size = 8 if elf_class == 1 else 16
            entry_fmt = 'II' if elf_class == 1 else 'QQ'
            for offset in range(section[4],
                                section[4] + section[5], entry_size):
                tag, value = struct.unpack_from(
                    endian + entry_fmt, data, offset)
                if tag == 1:
                    end = strings.find(b'\0', value)
                    needed.append(strings[value:end].decode('ascii'))
        return needed

    @staticmethod
    def _mesa_deb_files():
        files = {}
        links = {}
        for deb in (ROOT / 'emulator-rt/debs').glob('*.deb'):
            archive = deb.read_bytes()
            offset = 8
            while offset + 60 <= len(archive):
                header = archive[offset:offset + 60]
                member_name = header[:16].decode('ascii').strip().rstrip('/')
                member_size = int(header[48:58].decode('ascii').strip())
                member = archive[offset + 60:offset + 60 + member_size]
                offset += 60 + member_size + (member_size & 1)
                if not member_name.startswith('data.tar'):
                    continue
                with tarfile.open(fileobj=io.BytesIO(member), mode='r:*') as data_tar:
                    for entry in data_tar.getmembers():
                        name = posixpath.normpath(entry.name.lstrip('./'))
                        if not name.startswith(('usr/lib/arm-linux-gnueabihf/',
                                                'lib/')):
                            continue
                        if entry.isfile():
                            files[name] = data_tar.extractfile(entry).read()
                        elif entry.issym() or entry.islnk():
                            link = entry.linkname
                            if link.startswith('./usr/'):
                                target = link[2:]
                            elif link.startswith('/'):
                                target = link.lstrip('/')
                            else:
                                target = posixpath.normpath(
                                    posixpath.join(posixpath.dirname(name), link))
                            links[name] = target
        for _ in range(len(links) + 1):
            for name, target in links.items():
                if target in files:
                    files[name] = files[target]
        return {posixpath.basename(name): data for name, data in files.items()}

    @staticmethod
    def _stock_rootfs():
        rootfs = (Path(firmware_assets.fw_root()) /
                  'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root')
        return rootfs if rootfs.is_dir() else None

    @staticmethod
    def _stock_lib_names():
        rootfs = MesaWaylandHardening._stock_rootfs()
        if rootfs is None:
            return set()
        return {path.name for path in rootfs.rglob('*.so*')}

    def test_shell_scripts_parse(self):
        for path in (
            ROOT / 'emulator-rt/guest/stock-overlay/gal-shim/gal-bind.sh',
            ROOT / 'emulator-rt/guest-src/build_wayland_egl.sh',
        ):
            r = subprocess.run(['sh', '-n', str(path)],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_arm_and_host_build_and_zero_sized_host_smoke(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            arm = tmp / 'libNacWaylandEgl-arm.so'
            r = subprocess.run(
                ['sh', str(ROOT / 'emulator-rt/guest-src/build_wayland_egl.sh')],
                env={**os.environ, 'NAC_WAYLAND_EGL_OUT': str(arm)},
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            elf = arm.read_bytes()
            self.assertTrue(elf.startswith(b'\x7fELF'))
            # Per-thread shm tracking resolves TLS through the stock ARM loader.
            self.assertIn(b'__tls_get_addr', elf)
            self.assertEqual(self._elf_needed(elf), ['libc.so.6', 'ld-linux-armhf.so.3'])
            for symbol in (
                b'wl_egl_window_create',
                b'wl_egl_window_destroy',
                b'wl_egl_window_resize',
                b'wl_egl_window_get_attached_size',
            ):
                self.assertIn(symbol, elf)

            host = tmp / 'libNacWaylandEgl-host.so'
            r = subprocess.run(
                ['sh', str(ROOT / 'emulator-rt/guest-src/build_wayland_egl.sh')],
                env={
                    **os.environ,
                    'NAC_WAYLAND_EGL_OUT': str(host),
                    'NAC_WAYLAND_EGL_HOST': '1',
                },
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            # The Linux build records SONAME=libNacWaylandEgl.so, so the
            # loader resolves the DT_NEEDED name, not the output file name.
            # A macOS dylib records its install_name instead. Provide the
            # SONAME beside the build so the smoke binary runs on both hosts.
            soname = tmp / 'libNacWaylandEgl.so'
            if soname != host and not soname.exists():
                soname.symlink_to(host.name)

            smoke = tmp / 'wlegl_smoke.c'
            smoke.write_text(
                '#include <assert.h>\n'
                '#include <stdint.h>\n'
                'struct wl_egl_window;\n'
                'extern struct wl_egl_window *wl_egl_window_create(void *, int, int);\n'
                'extern void wl_egl_window_resize(struct wl_egl_window *, int, int, int, int);\n'
                'extern void wl_egl_window_get_attached_size(struct wl_egl_window *, int *, int *);\n'
                'extern void wl_egl_window_destroy(struct wl_egl_window *);\n'
                'struct smoke_window { void *surface; int width,height,dx,dy,a_width,a_height; void *private; void (*resize)(struct smoke_window *,void *); void (*destroy)(void *); };\n'
                'int main(void) {\n'
                '  struct wl_egl_window *w = wl_egl_window_create((void *)0, 0, 0);\n'
                '  assert(w != 0);\n'
                '  wl_egl_window_resize(w, 0, 0, -1, -1);\n'
                '  int aw = -1, ah = -1;\n'
                '  wl_egl_window_get_attached_size(w, &aw, &ah);\n'
                '  wl_egl_window_destroy(w);\n'
                '  w = wl_egl_window_create(0, 1, 1);\n'
                '  wl_egl_window_destroy(w);\n'
                '  w = wl_egl_window_create(0, 1280, 720);\n'
                '  wl_egl_window_destroy(w);\n'
                '  struct smoke_window layout;\n'
                '  (void)layout;\n'
                '  return 0;\n'
                '}\n'
            )
            exe = tmp / 'wlegl_smoke'
            r = subprocess.run(
                ['cc', '-o', str(exe), str(smoke), str(host),
                 '-Wl,-rpath,' + str(tmp)],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            for flag in ('0', '1', '10'):
                r = subprocess.run([str(exe)], capture_output=True, text=True,
                                   env={**os.environ, 'NAC_WLEGL_TRACE': flag})
                self.assertEqual(r.returncode, 0, r.stderr)
                lines = [line for line in r.stderr.splitlines() if 'NAC_WLEGL pid=' in line]
                if flag != '1':
                    self.assertEqual(lines, [])
                    continue
                self.assertEqual(len(lines), 7)
                self.assertIn('event=resize', lines[1])
                for line, size in zip(lines[3:], ('1x1', '1x1', '1280x720', '1280x720')):
                    self.assertIn(f'size={size} attached=0x0', line)

    def test_lazy_backend_guard_and_zero_sized_windows(self):
        source = ROOT / 'emulator-rt/guest-src/nac_wayland_egl.c'
        with tempfile.TemporaryDirectory() as tmp:
            test_c = Path(tmp) / 'wlegl_guard_test.c'
            test_c.write_text(
                '#include <assert.h>\n'
                '#include <stdint.h>\n'
                '#include <string.h>\n'
                'static int mock_vivante_egl, mock_mesa_egl, mock_gal;\n'
                'void *nac_test_dlsym(void *, const char *);\n'
                '#define dlsym nac_test_dlsym\n'
                f'#include "{source}"\n'
                '#undef dlsym\n'
                'void *nac_test_dlsym(void *handle, const char *name) {\n'
                '  (void)handle;\n'
                '  if (mock_gal && strcmp(name, "gcoOS_Construct") == 0)\n'
                '    return (void *)(uintptr_t)1;\n'
                '  if (mock_vivante_egl && strcmp(name, "fbGetDisplay") == 0)\n'
                '    return (void *)(uintptr_t)1;\n'
                '  if (mock_mesa_egl && strcmp(name, "eglGetPlatformDisplayEXT") == 0)\n'
                '    return (void *)(uintptr_t)1;\n'
                '  return 0;\n'
                '}\n'
                'int main(int argc, char **argv) {\n'
                '  mock_gal = argc > 1 && strcmp(argv[1], "gal") == 0;\n'
                '  mock_vivante_egl = argc > 1 && strcmp(argv[1], "vivante") == 0;\n'
                '  mock_mesa_egl = argc > 1 && strcmp(argv[1], "mesa") == 0;\n'
                '  struct wl_egl_window *w = wl_egl_window_create(0, 0, 0);\n'
                '  if (mock_vivante_egl) {\n'
                '    assert(w == 0);\n'
                '    assert(wl_egl_window_create(0, 0, 0) == 0);\n'
                '    return 0;\n'
                '  }\n'
                '  assert(w && w->width == 0 && w->height == 0);\n'
                '  wl_egl_window_resize(w, 0, 0, -2, 3);\n'
                '  assert(w->width == 0 && w->height == 0);\n'
                '  assert(w->dx == -2 && w->dy == 3);\n'
                '  wl_egl_window_destroy(w);\n'
                '  w = wl_egl_window_create(0, -1, -2);\n'
                '  assert(w && w->width == -1 && w->height == -2);\n'
                '  wl_egl_window_resize(w, -3, 0, 0, 0);\n'
                '  assert(w->width == -3 && w->height == 0);\n'
                '  wl_egl_window_destroy(w);\n'
                '  return 0;\n'
                '}\n'
            )
            exe = Path(tmp) / 'wlegl_guard_test'
            build = subprocess.run(
                ['cc', '-O2', '-o', str(exe), str(test_c)],
                capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            mesa = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(mesa.returncode, 0, mesa.stderr)
            gal = subprocess.run(
                [str(exe), 'gal'], capture_output=True, text=True)
            self.assertEqual(gal.returncode, 0, gal.stderr)
            self.assertNotIn('NAC_WLEGL_BACKEND mismatched', gal.stderr)
            mesa_egl = subprocess.run(
                [str(exe), 'mesa'], capture_output=True, text=True)
            self.assertEqual(mesa_egl.returncode, 0, mesa_egl.stderr)
            self.assertNotIn('NAC_WLEGL_BACKEND mismatched', mesa_egl.stderr)
            vivante = subprocess.run(
                [str(exe), 'vivante'], capture_output=True, text=True)
            self.assertEqual(vivante.returncode, 0, vivante.stderr)
            self.assertEqual(
                vivante.stderr.count(
                    'NAC_WLEGL_BACKEND mismatched '
                    'reason=vivante-libegl-loaded'),
                1)
            self.assertNotIn('vivante-libgal-loaded', vivante.stderr)
        source_text = source.read_text()
        self.assertNotIn('__attribute__((constructor))', source_text)
        self.assertIn('dlsym(RTLD_DEFAULT, "fbGetDisplay")', source_text)
        self.assertIn(
            '!dlsym(RTLD_DEFAULT, "eglGetPlatformDisplayEXT")', source_text)

    def test_backend_resolution_never_waits_and_survives_fork(self):
        """A stale in-progress state and a forked child must not spin.

        The Dec 18 stock-UI lane sat on the Settings LOADING dialog and then
        blanked to background-only. The shim is LD_PRELOADed into the stock
        HMI clients, which fork; the old resolver published a process-global
        "resolving" (2) with a CAS and spun `while (state == 2)` in every
        other caller. A fork taken in that window leaves the child with
        state == 2 and no decider, i.e. an unkillable spin inside
        wl_egl_window_create(): the client never returns to its event loop,
        never commits another buffer, and the compositor paints background
        only. Every entry point must therefore make progress with no wait,
        including with a stale 2 and in a forked child.
        """
        source = ROOT / 'emulator-rt/guest-src/nac_wayland_egl.c'
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            test_c = tmp / 'wlegl_progress_test.c'
            test_c.write_text(
                '#include <assert.h>\n'
                '#include <stdint.h>\n'
                '#include <string.h>\n'
                '#include <unistd.h>\n'
                '#include <sys/wait.h>\n'
                'static int mock_mesa_egl;\n'
                'void *nac_test_dlsym(void *, const char *);\n'
                '#define dlsym nac_test_dlsym\n'
                f'#include "{source}"\n'
                '#undef dlsym\n'
                'void *nac_test_dlsym(void *handle, const char *name) {\n'
                '  (void)handle;\n'
                '  if (mock_mesa_egl &&\n'
                '      strcmp(name, "eglGetPlatformDisplayEXT") == 0)\n'
                '    return (void *)(uintptr_t)1;\n'
                '  return 0;\n'
                '}\n'
                'int main(void) {\n'
                '  struct wl_egl_window *w;\n'
                '  int status = 0;\n'
                '  pid_t pid;\n'
                '  mock_mesa_egl = 1;\n'
                '  /* Stale "resolving" left by an interrupted/older decider. */\n'
                '  nac_wlegl_backend_state = 2;\n'
                '  w = wl_egl_window_create(0, 0, 0);\n'
                '  assert(w != 0);\n'
                '  wl_egl_window_destroy(w);\n'
                '  /* And a child forked with that same stale state. */\n'
                '  nac_wlegl_backend_state = 2;\n'
                '  pid = fork();\n'
                '  assert(pid >= 0);\n'
                '  if (pid == 0) {\n'
                '    w = wl_egl_window_create(0, 0, 0);\n'
                '    if (!w) _exit(11);\n'
                '    wl_egl_window_destroy(w);\n'
                '    _exit(0);\n'
                '  }\n'
                '  assert(waitpid(pid, &status, 0) == pid);\n'
                '  assert(WIFEXITED(status));\n'
                '  assert(WEXITSTATUS(status) == 0);\n'
                '  return 0;\n'
                '}\n')
            exe = tmp / 'wlegl_progress_test'
            build = subprocess.run(
                ['cc', '-O2', '-o', str(exe), str(test_c)],
                capture_output=True, text=True)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(exe)], capture_output=True, text=True,
                                 timeout=20)
            self.assertEqual(run.returncode, 0, run.stderr)
        text = source.read_text()
        # The wait-for-another-thread form must not come back.
        self.assertNotIn('while (state == 2) {', text)
        self.assertNotIn('compare_and_swap(&nac_wlegl_backend_state, 0, 2)',
                         text)
        self.assertIn('nac_wlegl_resolve_backend', text)

    def test_mesa_elf_transitive_needed_closure(self):
        mesa = self._mesa_deb_files()
        stock = self._stock_lib_names()
        if not stock:
            self.skipTest('stock rootfs libs not staged: set NAC_ASSETS to the '
                          'populated firmware checkout')
        missing_roots = [name for name in ('libm.so.6',
                                           'libstdc++.so.6.0.19')
                         if name not in stock]
        if missing_roots:
            self.skipTest('stock rootfs is a partial staging (missing %s): set '
                          'NAC_ASSETS to the populated firmware checkout'
                          % ', '.join(missing_roots))
        allowed_patterns = (
            'libEGL.so*', 'libGLESv2.so*', 'libglapi.so*', 'libgbm.so*',
            'libdrm*.so*', 'libLLVM-3.8.so*', 'libstdc++.so*', 'libgcc_s.so*',
            'libX11-xcb.so*', 'libX11.so*', 'libXau.so*', 'libXdmcp.so*',
            'libxcb*.so*', 'libxshmfence.so*', 'libbsd.so*', 'libedit.so*',
            'libelf*.so*', 'libexpat.so*', 'libffi.so*', 'libsensors.so*',
            'libtinfo.so*', 'libz.so*',
        )
        script = (SHIM_DIR / 'gal-bind.sh').read_text()
        allowlist = next(
            line for line in script.splitlines()
            if line.strip().startswith('libEGL.so*|'))
        for pattern in allowed_patterns:
            self.assertIn(pattern, allowlist)
        for excluded in ('libwayland-client.so.0',
                         'libwayland-server.so.0', 'libfreetype.so.6'):
            self.assertNotIn(excluded, allowlist)

        pending = [
            'libEGL.so.1', 'libGLESv2.so.2', 'swrast_dri.so',
        ]
        self.assertTrue(all(name in mesa for name in pending),
                        f'Mesa package files missing roots: {pending}')
        visited = set()
        while pending:
            name = pending.pop()
            if name in visited:
                continue
            visited.add(name)
            data = mesa[name]
            for dependency in self._elf_needed(data):
                if any(fnmatch.fnmatchcase(dependency, pattern)
                       for pattern in allowed_patterns):
                    self.assertIn(
                        dependency, mesa,
                        f'allowlisted DT_NEEDED {dependency} is absent from Mesa packages')
                    pending.append(dependency)
                else:
                    self.assertIn(
                        dependency, stock,
                        f'unallowlisted DT_NEEDED {dependency} is absent from stock rootfs')

        for name in ('libLLVM-3.8.so.1', 'swrast_dri.so',
                     'libstdc++.so.6'):
            self.assertIn(b'GLIBCXX_3.4.20', mesa[name], name)
        stock_stdlib = next(
            (path for path in (
                Path(firmware_assets.require(
                    'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/'
                    'lib/libstdc++.so.6.0.19')),
                ROOT / 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/'
                'lib/libstdc++.so.6.0.19',
            ) if path.is_file()),
            None)
        self.assertIsNotNone(stock_stdlib, 'stock libstdc++.so.6.0.19 missing')
        self.assertNotIn(b'GLIBCXX_3.4.20', stock_stdlib.read_bytes())

    def test_gal_bind_uses_explicit_allowlist(self):
        text = (SHIM_DIR / 'gal-bind.sh').read_text()
        allowlist = next(
            line for line in text.splitlines()
            if line.strip().startswith('libEGL.so*|'))
        self.assertIn('libGLESv2.so*', allowlist)
        self.assertIn('libglapi.so*', allowlist)
        self.assertIn('libgbm.so*', allowlist)
        self.assertIn('libdrm*.so*', allowlist)
        self.assertIn('libLLVM-3.8.so*', allowlist)
        for pattern in (
            'libstdc++.so*', 'libgcc_s.so*', 'libX11-xcb.so*',
            'libX11.so*', 'libXau.so*', 'libXdmcp.so*', 'libxcb*.so*',
            'libxshmfence.so*', 'libbsd.so*', 'libedit.so*', 'libelf*.so*',
            'libexpat.so*', 'libffi.so*', 'libsensors.so*', 'libtinfo.so*',
            'libz.so*',
        ):
            self.assertIn(pattern, allowlist)
        self.assertNotIn('libwayland-client.so*', allowlist)
        self.assertNotIn('libwayland-server.so*', allowlist)
        self.assertNotIn('libfreetype.so*', allowlist)

    def test_general_stock_qt_units_and_wayland_isolation(self):
        rootfs = self._stock_rootfs()
        if rootfs is None or not any(
                (rootfs / rel).is_dir() for rel in (
                    'etc/systemd/system', 'lib/systemd/system',
                    'usr/lib/systemd/system')):
            self.skipTest('stock systemd units not staged: set NAC_ASSETS to '
                          'the populated firmware checkout')
        units = build_gal_shim_overlay.discover_mesa_wayland_client_units()
        for unit in (
            'ovip-sys-hmi-uifwkappprocess.service',
            'ovip-sys-hmi-systemapp.service',
            'ovip-sys-hmi-uifwkmasterprocess.service',
            'ovip-sys-hmi-settings.service',
            'ovip-sys-media-app.service',
            'ovip-sys-conn-phone-app.service',
            'ovip-sys-veh-climate.service',
            'ovip-sys-conn-carplayapplication.service',
            'navapp.service',
        ):
            self.assertIn(unit, units)
        self.assertNotIn('wayland.service', units)
        wl_text = (
            b'[Service]\n'
            b'Environment=LD_LIBRARY_PATH=/tmp/nac/gal-shim\n'
        )
        self.assertNotIn(b'LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so', wl_text)
        self.assertNotIn(b'nac-mesa-client', wl_text)

    def test_six_hmi_apps_always_get_mesa_dropins_without_unit_tree(self):
        """The app units must not depend on discovery finding the unit files.

        The live wave-3 run staged the Mesa/wayland drop-in only for settings +
        the three uifwk units (5 members of the shipped overlay were missing),
        because the asset checkout held a shallow rootfs (libs only, no
        etc/systemd unit tree), so discovery silently fell back to the old
        4-unit default. media/drive/phone/internet/climate then started with
        stock EGL/GAL and SIGSEGV'd (status=11). The mandatory app set is now
        static, so an asset rootfs WITHOUT any unit tree must still yield all
        six drop-ins.
        """
        import gzip
        from unittest.mock import patch

        if not (os.environ.get('NAC_GAL_ZIG') or zig_path()):
            self.skipTest('zig not available: the overlay packs the compiled '
                          'libNacSettingsPath.so guard')
        with tempfile.TemporaryDirectory() as tmp:
            empty_rootfs = Path(tmp) / 'shallow-rootfs'
            empty_rootfs.mkdir()
            base = self._write_synthetic_base(tmp, b'wayland.service\n')
            wlegl = Path(tmp) / 'libNacWaylandEgl.so'
            wlegl.write_bytes(b'\x7fELF-fake-wayland-egl')
            out = Path(tmp) / 'gal.cpio.gz'
            with patch.dict(os.environ, {'NAC_GAL_ROOTFS': str(empty_rootfs)}):
                summary = build_gal_shim_overlay.build_overlay_cpio(
                    'shim', base, self._libgal(tmp), out, wayland_egl=wlegl)
            self.assertEqual(
                [u for u in summary['mesa_wayland_client_units']
                 if u in build_gal_shim_overlay.HMI_APP_UNITS],
                sorted(build_gal_shim_overlay.HMI_APP_UNITS))
            members = {rec['name']: rec for rec in
                       stock_full_boot.cpio_parse(
                           gzip.decompress(out.read_bytes()))}
            for unit in ('ovip-sys-media-app.service',
                         'ovip-sys-veh-drive-app.service',
                         'ovip-sys-conn-phone-app.service',
                         'ovip-sys-conn-internet-app.service',
                         'ovip-sys-veh-climate.service'):
                key = (f'nac-full/run/systemd/system/{unit}.d/'
                       'zz-mesa-wayland.conf')
                self.assertIn(key, members)
                body = members[key]['body'].decode()
                self.assertIn('Environment=EGL_PLATFORM=wayland', body)
                self.assertIn('Environment=LIBGL_ALWAYS_SOFTWARE=1', body)
                self.assertIn('Environment=GALLIUM_DRIVER=softpipe', body)
                self.assertIn('Environment=LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri',
                              body)
                self.assertIn('Environment=LD_LIBRARY_PATH=/tmp/nac-mesa-client',
                              body)
                self.assertIn('Environment=LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so',
                              body)
                self.assertIn('Environment=QSG_RENDER_LOOP=basic', body)
                self.assertIn('Environment=LP_NUM_THREADS=1', body)
                # Only Settings may carry the PCL path guard preload; adding it
                # to every app would write a PCL path from the wrong process.
                self.assertNotIn('libNacSettingsPath.so', body)

    def test_discovery_unions_every_readable_rootfs(self):
        """A populated sibling tree may only ADD units, never drop defaults."""
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as tmp:
            rootfs = Path(tmp) / 'rootfs'
            unitd = rootfs / 'etc/systemd/system'
            unitd.mkdir(parents=True)
            (unitd / 'navapp.service').write_text(
                '[Service]\nExecStart=/usr/bin/nav -platform wayland\n')
            # A stock unit that must stay out (it IS the compositor).
            (unitd / 'wayland.service').write_text(
                '[Service]\nExecStart=/usr/bin/wayland-viv-compositor\n')
            # No marker at all: not a Qt/Wayland client.
            (unitd / 'ovip-core-ssw-display-manager.service').write_text(
                '[Service]\nExecStart=/usr/bin/DispMgrDaemon\n')
            with patch.dict(os.environ, {'NAC_GAL_ROOTFS': str(rootfs)}):
                units = build_gal_shim_overlay.discover_mesa_wayland_client_units()
            self.assertIn('navapp.service', units)
            self.assertNotIn('wayland.service', units)
            self.assertNotIn('ovip-core-ssw-display-manager.service', units)
            for unit in build_gal_shim_overlay.MESA_WAYLAND_CLIENT_UNITS_DEFAULT:
                self.assertIn(unit, units)


if __name__ == '__main__':
    unittest.main()
