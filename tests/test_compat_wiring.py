"""Offline tests for opt-in guest compatibility staging."""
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
        script = script.replace('/nac-full/', str(self.payload) + '/')
        script = script.replace('/mnt/root/', str(self.root / 'guest') + '/')
        self.script = self.root / 'stage.sh'
        self.script.write_text(script)

    def enable(self, name, lib, value=''):
        (self.payload / 'compat' / name).write_text(value)
        (self.payload / 'helpers' / lib).touch()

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

    def test_missing_library_does_not_activate(self):
        (self.payload / 'compat/gyro').touch()
        self.run_stage()
        self.assertFalse((self.units / 'nac-gyro-fifo.service').exists())

    def test_complex_existing_preload_is_not_overwritten(self):
        (self.units / MASTER).write_text('[Service]\nEnvironment="LD_PRELOAD=/old.so OTHER=1"\n')
        self.enable('erg', 'libNacErgDefaults.so')
        result = self.run_stage()
        self.assertIn('reason=complex-preload', result.stdout)
        self.assertFalse((self.units / (MASTER + '.d/zzz-nac-compat.conf')).exists())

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


if __name__ == '__main__':
    unittest.main()
