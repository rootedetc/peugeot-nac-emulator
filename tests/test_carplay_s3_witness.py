"""Synthetic parser and overlay checks only."""
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import stock_full_boot as stock
from carplay_s3_witness import owned

GOOD = """CPS3_BEGIN
CPS3_PID main=1490 owner=1490 mapped=1 iface=1
CPS3_BUS first=:1.42 last=:1.42
CPS3_DONE
NAC_FULLOS_UNIT unit=ovip-sys-conn-carplayapplication.service active=active sub=running
NAC_FULLOS_NAME name=com.ovip.carplay.CarPlayQtService owner=1
"""

DIAG_JOURNAL = ('CPS3_JOURNAL_LINES n=3\n'
                'CPS3_JOURNAL systemd[1]: Started ovip-sys-conn-carplayapplication.service.\n'
                'CPS3_JOURNAL CarPlayApplication: QtService starting\n'
                'CPS3_JOURNAL CarPlayApplication: appFwk_scGetFeature DIPO_ON_OFF=0\n')
DIAG_PROC = 'CPS3_PROC state=S wchan=do_select bus_fd=0\n'
DIAG = DIAG_JOURNAL + DIAG_PROC

# Stage discriminators appended by the extended probe: they attribute a
# mapped=0 result to a concrete init stage instead of leaving it a guess.
DIAG_STAGE = ('CPS3_MAP module=libATPPluginController.so mapped=1\n'
              'CPS3_MAP module=libCarPlayAL.so mapped=1\n'
              'CPS3_MAP module=libCarPlayHMILib.so mapped=0\n'
              'CPS3_MAP module=libCarPlayDBusSvcAdaptorPlugin.so mapped=0\n'
              'CPS3_CMDLINE /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform offscreen\n'
              'CPS3_THREADS n=3\n'
              'CPS3_THREAD tid=1490 state=S wchan=poll_schedule_timeout\n'
              'CPS3_QMLFD n=0\n'
              'CPS3_ENV QT_QPA_PLATFORM=offscreen\n'
              'CPS3_ENV QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:/usr/lib/ovip/AppFwk/Domains\n'
              'CPS3_QMLDIR present=1 path=/media/datastore/ui/HMIApplications/CarPlay/qml entries=1\n'
              'CPS3_DLT_DIR path=/tmp/dltoffline files=1\n'
              'CPS3_DLT_FILE name=dlt-log.dlt bytes=12345\n'
              'CPS3_DLT CPAL_Diag :: readInfoFromSSW Null Cfg pointer\n'
              'CPS3_BUSCONN pid=1845 connected=0 unique=\n')

OVERLAY = Path(__file__).resolve().parents[1] / 'emulator-rt/guest/stock-overlay/carplay-s3.sh'


class S3(unittest.TestCase):
    def test_owner(self):
        self.assertTrue(owned(GOOD))
        for old, new in [('owner=1490', 'owner=7621'), ('iface=1', 'iface=0'),
                         ('mapped=1', 'mapped=0'), ('last=:1.42', 'last=:1.43'),
                         ('CPS3_DONE', ''), ('owner=1\n', 'owner=0\n'),
                         ('active=active', 'active=failed'), ('1490', '0')]:
            with self.subTest(old=old):
                self.assertFalse(owned(GOOD.replace(old, new)))
        self.assertFalse(owned(GOOD + GOOD))
        self.assertFalse(owned(GOOD + 'NAC_FULLOS_CARPLAY_DIRECT state=alive'))

    def test_owner_diag_markers(self):
        # The new read-only markers sit between CPS3_DONE and the NAC lines.
        self.assertTrue(owned(GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + DIAG)))
        # An empty journal still parses: count marker with no CPS3_JOURNAL lines.
        self.assertTrue(owned(GOOD.replace(
            'CPS3_DONE\n', 'CPS3_DONE\nCPS3_JOURNAL_LINES n=0\n' + DIAG_PROC)))
        for old, new in [('n=3', 'n='), ('bus_fd=0', 'bus_fd=2'),
                         ('state=S', 'state=S (sleeping)'),
                         ('CPS3_JOURNAL ', 'CPS3_JOURNAL')]:
            with self.subTest(old=old):
                self.assertFalse(owned(
                    GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + DIAG).replace(old, new)))
        # Duplicated markers fail the strict single-block parse.
        self.assertFalse(owned(GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + DIAG + DIAG)))

    def test_aec_launch_is_not_ownership(self):
        launch = 'CPS3_AEC_IDS ids=1 5\nCPS3_AEC_LAUNCH app_id=5 rc=0\n'
        management = 'CPS3_AEC_MGT method name="test"\n'
        diag = management + 'CPS3_FD fd=3 target=/dev/null\n'
        sample = GOOD.replace('CPS3_PID', launch + 'CPS3_PID').replace(
            'CPS3_DONE\n', 'CPS3_DONE\n' + DIAG_JOURNAL + management + DIAG_PROC + diag)
        self.assertTrue(owned(sample))
        self.assertFalse(owned(sample.replace('owner=1490', 'owner=0')))
        self.assertFalse(owned(sample.replace(launch, launch * 2)))

    def test_stage_discriminator_markers(self):
        # The extended probe's markers parse in script order and never change
        # the verdict; malformed counts fail the strict single-block parse.
        sample = GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + DIAG + DIAG_STAGE)
        self.assertTrue(owned(sample))
        self.assertFalse(owned(sample.replace('owner=1490', 'owner=0')))
        # No-main-pid fallback still parses (single MAP line, no threads).
        fallback = GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + DIAG +
                                'CPS3_MAP module=none mapped=0 note=no-main-pid\n'
                                'CPS3_QMLDIR present=0 path=/media/datastore/ui/HMIApplications/CarPlay/qml\n'
                                'CPS3_DLT_DIR path=/tmp/dltoffline files=0 note=absent\n'
                                'CPS3_BUSCONN pid= connected=0 unique=\n')
        self.assertTrue(owned(fallback))
        for old, new in [('CPS3_THREADS n=3', 'CPS3_THREADS n='),
                         ('CPS3_QMLFD n=0', 'CPS3_QMLFD n=x'),
                         ('CPS3_MAP module=', 'CPS3_MAPmodule='),
                         ('connected=0', 'connected=2')]:
            with self.subTest(old=old):
                self.assertFalse(owned(sample.replace(old, new)))
        # Markers out of script order fail the strict parse.
        swapped = DIAG_STAGE.replace('CPS3_THREADS n=3\nCPS3_THREAD tid=1490 state=S wchan=poll_schedule_timeout\n',
                                     'CPS3_THREAD tid=1490 state=S wchan=poll_schedule_timeout\nCPS3_THREADS n=3\n')
        self.assertFalse(owned(GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + DIAG + swapped)))

    def test_overlay(self):
        builder = Mock()
        env = {'NAC_FULLOS_CARPLAY_S3': '1'}
        with self.assertRaises(SystemExit):
            stock.add_carplay_unit(builder, env)
        env['NAC_FULLOS_CARPLAY_UNIT'] = '1'
        stock.add_carplay_unit(builder, env)
        files = {c.args[0]: c.args[1] for c in builder.add_file.call_args_list}
        conf = files[f'nac-full/run/systemd/system/{stock.CARPLAY_UNIT}.d/zz-s3.conf']
        self.assertIn(b'/usr/lib/ovip/AppFwk/Domains:', conf)
        self.assertIn(b'QML2_IMPORT_PATH=', conf)
        self.assertIn(b'After=oip-pi-dipo.service nac-carplay-dipo.service '
                      b'ovip-sys-hmi-uifwkmasterprocess.service '
                      b'ovip-sys-hmi-uifwkappprocess.service '
                      b'nac-broker.service\n', conf)
        self.assertNotIn(b'LD_PRELOAD=', conf)
        subprocess.run(['sh', '-n'], input=files['nac-full/scripts/carplay-s3.sh'], check=True)

    def test_s3_trace_optin_and_marker(self):
        builder = Mock()
        env = {'NAC_FULLOS_CARPLAY_UNIT': '1', 'NAC_FULLOS_CARPLAY_S3': '1',
               'NAC_FULLOS_CARPLAY_S3_TRACE': '1'}
        stock.add_carplay_unit(builder, env)
        files = {c.args[0]: c.args[1] for c in builder.add_file.call_args_list}
        conf = files[f'nac-full/run/systemd/system/{stock.CARPLAY_UNIT}.d/zz-s3.conf']
        self.assertIn(b'LD_PRELOAD=/run/nac-full/helpers/libNacCarPlayInitSpy.so', conf)
        self.assertIn('nac-full/helpers/libNacCarPlayInitSpy.so', files)
        traced = GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + DIAG + DIAG_STAGE +
                              'CPS3_TRACE CPS3_SPY CCarPlayAppLogicMain::start enter ptr=0x1\n')
        self.assertTrue(owned(traced))
        self.assertFalse(owned(traced.replace('owner=1490', 'owner=0')))
        # The shipped overlay probe on disk: syntax-check it directly and
        # require the new read-only markers, with no write verbs anywhere.
        overlay = OVERLAY.read_bytes()
        subprocess.run(['sh', '-n', str(OVERLAY)], check=True)
        self.assertEqual(files['nac-full/scripts/carplay-s3.sh'], overlay)
        self.assertIn(b'CPS3_JOURNAL_LINES n=$jn', overlay)
        self.assertIn(b'CPS3_PROC state=$state wchan=$wchan bus_fd=$bus_fd', overlay)
        self.assertIn(b'CPS3_MAP module=$mod mapped=$m', overlay)
        self.assertIn(b'CPS3_THREADS n=$n', overlay)
        self.assertIn(b'CPS3_QMLDIR present=', overlay)
        self.assertIn(b'CPS3_DLT_DIR path=$dlt_dir', overlay)
        self.assertIn(b'CPS3_BUSCONN pid=$main connected=$busconn', overlay)
        # Shipped-Dipo witness (S3): unit state + CEDC GetNameOwner, read-only.
        self.assertIn(b'CPS3_DIPO unit=$dipo_unit state=', overlay)
        self.assertIn(b'CARPLAY_WIFI name=$wifi_name owner=1 unique=$wifi_owner', overlay)
        self.assertIn(b'CARPLAY_DISPLAY cap=configureDipo_0x4b0', overlay)
        self.assertIn(b'CPS3_CEDC name=$cedc_name owner=1 unique=$cedc_owner',
                      overlay)
        self.assertIn(b'com.contiautomotive.cedc', overlay)
        self.assertIn(b'GetConnectionUnixProcessID', overlay)
        self.assertIn(b'libATPPluginController.so', overlay)
        self.assertIn(b'libCarPlayHMILib.so', overlay)
        self.assertIn(b'journalctl --no-pager -b -u "$unit" -n 400 -o cat', overlay)
        self.assertIn(b'/proc/$main/wchan', overlay)
        self.assertIn(b'/proc/net/unix', overlay)
        for banned in (b'> /usr/', b'>/usr/', b'tee ', b'mkdir', b'rm ', b'mv '):
            self.assertNotIn(banned, overlay)
        builder.reset_mock()
        stock.add_carplay_unit(builder, {'NAC_FULLOS_CARPLAY_UNIT': '1'})
        self.assertEqual(builder.add_file.call_count, 1)
