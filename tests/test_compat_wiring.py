"""Offline tests for native launcher and guest compatibility staging."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'
STAGE = OVERLAY / 'scripts/compat-stage.sh'
SENSOR = 'ovip-core-ssw-sensorframework.service'
MASTER = 'ovip-sys-hmi-uifwkmasterprocess.service'


class CompatStageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.units = self.root / 'run/nac-etc-systemd'
        self.units.mkdir(parents=True)
        self.payload = self.root / 'nac-full'
        (self.payload / 'helpers').mkdir(parents=True)
        (self.payload / 'compat').mkdir()
        (self.units / MASTER).write_text('[Service]\nEnvironment=LD_PRELOAD=/old.so\n')
        (self.units / SENSOR).write_text('[Service]\n')
        self.bb = self.root / 'busybox'
        self.bb.write_text('#!/bin/sh\ncmd=$1; shift\nexec "$cmd" "$@"\n')
        self.bb.chmod(0o755)
        script = STAGE.read_text().replace('/run/nac-etc-systemd', str(self.units))
        script = script.replace('/run/nac-vlow.so', str(self.root / 'run/nac-vlow.so'))
        script = script.replace('/run/nac-iio', str(self.root / 'run/nac-iio'))
        script = script.replace('/nac-full/', str(self.payload) + '/')
        script = script.replace('/mnt/root/', str(self.root / 'guest') + '/')
        self.script = self.root / 'stage.sh'
        self.script.write_text(script)

    def enable(self, name, lib, value=''):
        (self.payload / 'compat' / name).write_text(value)
        (self.payload / 'helpers' / lib).write_bytes(b'shim')

    def run_stage(self):
        return subprocess.run(['sh', str(self.script)], env=dict(os.environ, BB=str(self.bb)),
                              capture_output=True, text=True, check=True)

    def test_default_gate_and_no_preloads(self):
        self.run_stage()
        gate = (self.units / (SENSOR + '.d/zzz-nac-sensordatatx.conf')).read_text()
        self.assertIn('sensordatatx-wait.sh $MAINPID', gate)
        self.assertFalse((self.units / (MASTER + '.d/zzz-nac-compat.conf')).exists())
        self.assertFalse((self.units / 'nac-gyro-fifo.service').exists())

    def test_combines_luc_and_erg_and_preserves_existing_preload(self):
        self.enable('luc', 'libNacLucCompat.so', 'navapp.service\n')
        self.enable('erg', 'libNacErgDefaults.so')
        self.run_stage()
        config = (self.units / (MASTER + '.d/zzz-nac-compat.conf')).read_text()
        self.assertIn('/tmp/nac/libNacLucCompat.so:/tmp/nac/libNacErgDefaults.so:/old.so', config)
        self.assertIn('Environment=LUC_UNIT=navapp.service', config)

    def test_gyro_adds_preload_and_fifo_service(self):
        self.enable('gyro', 'libNacGyroSleep.so')
        self.run_stage()
        self.assertIn('libNacGyroSleep.so', (self.units / (SENSOR + '.d/zzz-nac-compat.conf')).read_text())
        self.assertIn('Requires=nac-gyro-fifo.service', (self.units / (SENSOR + '.d/zzz-nac-gyro.conf')).read_text())
        fifo = (OVERLAY / 'scripts/gyro-fifo.sh').read_text()
        self.assertIn('mkfifo /dev/gyro', fifo)
        self.assertIn('exec 3<>/dev/gyro', fifo)
        self.assertIn('[ ! -p /dev/gyro ]', fifo)

    def test_masked_sensor_stays_masked(self):
        (self.units / SENSOR).unlink()
        (self.units / SENSOR).symlink_to('/dev/null')
        self.enable('gyro', 'libNacGyroSleep.so')
        self.assertIn('reason=sensor-masked', self.run_stage().stdout)
        self.assertFalse((self.units / (SENSOR + '.d')).exists())
        self.assertFalse((self.units / 'nac-gyro-fifo.service').exists())

    def test_missing_libraries_are_logged(self):
        names = ('gyro', 'vlow', 'erg', 'luc', 'iio', 'fb2')
        for name in names:
            (self.payload / 'compat' / name).touch()
        result = self.run_stage()
        for name in names:
            self.assertIn(f'feature={name} enabled=0 reason=library-missing', result.stdout)
        self.assertFalse((self.units / 'nac-gyro-fifo.service').exists())
        self.assertFalse(list(self.units.rglob('zzz-nac-compat.conf')))

    def test_iio_composes_with_erg_and_fb2_targets_export_protocol(self):
        self.enable('erg', 'libNacErgDefaults.so')
        self.enable('iio', 'libNacIioShim.so')
        self.enable('fb2', 'libNacFb2Shim.so')
        self.run_stage()
        master = (self.units / (MASTER + '.d/zzz-nac-compat.conf')).read_text()
        self.assertIn('libNacErgDefaults.so:/tmp/nac/libNacIioShim.so:/old.so', master)
        self.assertIn(f'Environment=IIO_DIR={self.root}/run/nac-iio', master)
        self.assertTrue((self.root / 'run/nac-iio').is_dir())
        self.assertNotIn('Fb2', master)
        export = self.units / 'ovip-core-ssw-export-protocol.service.d'
        self.assertIn('LD_PRELOAD=/tmp/nac/libNacFb2Shim.so',
                      (export / 'zzz-nac-compat.conf').read_text())

    def test_complex_existing_preload_is_not_overwritten(self):
        (self.units / MASTER).write_text('[Service]\nEnvironment="LD_PRELOAD=/old.so OTHER=1"\n')
        self.enable('erg', 'libNacErgDefaults.so')
        result = self.run_stage()
        self.assertIn('reason=complex-preload', result.stdout)
        self.assertFalse((self.units / (MASTER + '.d/zzz-nac-compat.conf')).exists())

    def test_vlow_bind_uses_tmpfs_copy(self):
        self.enable('vlow', 'libNacVLowStub.so')
        target = self.root / 'guest/usr/lib/libssw_vlow_plugin.so.1.0.0'
        target.parent.mkdir(parents=True)
        target.write_bytes(b'original')
        self.bb.write_text(self.bb.read_text().replace(
            'exec "$cmd"', 'if [ "$cmd" = mount ]; then echo "$@"; exit 0; fi\nexec "$cmd"'))
        result = self.run_stage()
        staged = self.root / 'run/nac-vlow.so'
        self.assertIn(f'--bind {staged} {target}', result.stdout)
        self.assertEqual(staged.read_bytes(), b'shim')
        self.assertEqual(target.read_bytes(), b'original')

    def test_vlow_missing_target_is_graceful(self):
        self.enable('vlow', 'libNacVLowStub.so')
        self.assertIn('reason=mount-or-file', self.run_stage().stdout)

    def test_host_wires_flags_and_no_nav(self):
        code = (ROOT / 'run-native-qemu.sh').read_text()
        for name in ('NAC_VLOW_STUB', 'NAC_GYRO_SLEEP', 'NAC_ERG_DEFAULTS', 'NAC_LUC_COMPAT', 'NAC_LUC_UNIT'):
            self.assertIn(name, code)
        self.assertIn('--light-no-nav) light=1; light_no_nav=1', code)
        self.assertIn('with-light-no-nav', code)
        self.assertIn('navapp.service navkit.service', (OVERLAY / 'stage.sh').read_text())
        self.assertIn('navigation=unchanged', code)


class LauncherTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.guest = self.root / 'emulator-rt/guest'
        self.guest.mkdir(parents=True)
        (self.guest / 'stock-overlay').symlink_to(OVERLAY)
        self.assets = self.root / 'external assets'
        self.external = self.assets / 'emulator-rt/guest'
        self.external.mkdir(parents=True)
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('NAC_')}

    def pack(self, **flags):
        # Execute the launcher's actual archive block against isolated fixture libraries.
        code = (ROOT / 'run-native-qemu.sh').read_text()
        start = code.index('    compat_root="$tmp/compat/nac-full"')
        end = code.index('    if [ "$light" = 1 ];', start)
        result = subprocess.run(['sh', '-eu', '-c', code[start:end]], cwd=self.root,
                                env=dict(self.env, tmp=str(self.root), assets=str(self.assets), **flags),
                                capture_output=True, text=True, check=True)
        out = self.root / 'unpacked'
        out.mkdir()
        subprocess.run(['sh', '-c', 'gzip -dc ../boot.img | cpio -id'], cwd=out,
                       check=True, capture_output=True)
        return out / 'nac-full', result.stderr

    def test_auto_and_cached_initrd_refresh(self):
        for lib in ('libNacVLowStub.so', 'libNacErgDefaults.so', 'libNacIioShim.so',
                    'libNacFb2Shim.so', 'libNacLucCompat.so'):
            (self.guest / lib).write_bytes(b'shim')
        (self.external / 'libNacGyroSleep.so').write_bytes(b'shim')
        payload, _ = self.pack()
        self.assertEqual({p.name for p in (payload / 'compat').iterdir()}, {'vlow', 'gyro', 'erg'})
        for path in ('stage.sh', 'scripts/compat-stage.sh', 'scripts/gyro-fifo.sh',
                     'scripts/sensordatatx-wait.sh', 'scripts/sensordatatx-ready.sh'):
            self.assertEqual((payload / path).read_bytes(), (OVERLAY / path).read_bytes())

    def test_opt_out_and_builder_spellings(self):
        for lib in ('libNacVLowStub.so', 'libNacGyroSleep.so', 'libNacErgDefaults.so',
                    'libNaciioShim.so', 'libNacfb2Shim.so', 'libNacLucCompat.so'):
            (self.guest / lib).write_bytes(b'shim')
        payload, _ = self.pack(NAC_VLOW_STUB='0', NAC_GYRO_SLEEP='0', NAC_ERG_DEFAULTS='0',
                               NAC_LUC_COMPAT='1', NAC_LUC_UNIT='navapp.service',
                               NAC_IIO_SHIM='1', NAC_FB2_SHIM='1')
        self.assertEqual({p.name for p in (payload / 'compat').iterdir()}, {'luc', 'iio', 'fb2'})
        self.assertEqual((payload / 'compat/luc').read_text(), 'navapp.service\n')
        self.assertEqual({p.name for p in (payload / 'helpers').iterdir()},
                         {'libNacIioShim.so', 'libNacFb2Shim.so', 'libNacLucCompat.so'})

    def test_missing_libs_keep_readiness_scripts(self):
        payload, log = self.pack(NAC_IIO_SHIM='1', NAC_FB2_SHIM='1', NAC_LUC_COMPAT='1')
        self.assertEqual(log.count('reason=library-missing'), 6)
        self.assertFalse((payload / 'compat').exists())
        self.assertTrue((payload / 'scripts/sensordatatx-wait.sh').is_file())

    def test_bsi_rejects_disabled_peer(self):
        result = subprocess.run(['sh', ROOT / 'run-native-qemu.sh', '--stock-os', '--print-config'],
                                env=dict(self.env, NAC_BSI_LOOP='1', NAC_NATIVE_VUC_SYNC='0'),
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2)
        self.assertIn('requires NAC_NATIVE_VUC_SYNC=1', result.stderr)

    def test_bsi_arms_peer_and_announces_queue(self):
        for custom in ('', '/tmp/bsi queue'):
            result = subprocess.run(['sh', ROOT / 'run-native-qemu.sh', '--stock-os', '--print-config'],
                                    env=dict(self.env, NAC_BSI_LOOP='1', NAC_VUC_INJECT_PATH=custom),
                                    check=True, capture_output=True, text=True)
            self.assertIn('NAC_NATIVE_VUC_SYNC=1 source=bsi-loop', result.stderr)
            self.assertIn('vuc_inject=1', result.stdout)
            self.assertIn('NAC_VUC_INJECT path=' + (custom or 'per-run'), result.stdout)


if __name__ == '__main__':
    unittest.main()
