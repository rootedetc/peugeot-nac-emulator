"""Offline tests for the opt-in S3 Dipo (CEDC) overlay wiring.

The S3 lane makes the SHIPPED Dipo service startable without touching the
shipped bytes and without faking anything:

  * emulator-rt/guest/stock-overlay/run/systemd/system/oip-pi-dipo.service.d/
    zz-nac-qemu.conf clears the unit's hardware-only Requires= edges
    (mdnsd/wayland are masked in this lane, mms/iptables/dynamicfirewall do
    not exist under QEMU) and relaxes the stock 10 s watchdog. It does NOT
    override ExecStart=/usr/bin/conn_DigitalIPodOut or the Type=dbus
    BusName=com.contiautomotive.cedc, so the real receiver still has to claim
    the name itself.
  * the CarPlay unit's S3 drop-in (zz-s3.conf) adds Wants=/After=
    oip-pi-dipo.service, while the PCL seed fixture (nac-carplay-dipo.service)
    is untouched.
  * carplay-s3.sh appends two read-only witness markers (CPS3_DIPO unit state,
    CPS3_CEDC GetNameOwner) and tools/carplay_s3_witness.py parses them.

Everything here is host-side: no QEMU, no guest, no firmware tree, and every
drop-in only exists in the image when NAC_FULLOS_CARPLAY_S3=1 (with
NAC_FULLOS_CARPLAY_UNIT=1), so the default non-CarPlay boot stays identical.
"""
import importlib.util
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from unittest.mock import Mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import stock_full_boot as stock  # noqa: E402
import carplay_s3_witness as witness  # noqa: E402

OVERLAY = stock.OVERLAY
DIPO_SERVICE = 'oip-pi-dipo.service'
DIPO_DROPIN = (OVERLAY / 'run/systemd/system' /
               f'{DIPO_SERVICE}.d/zz-nac-qemu.conf')
PROBE = OVERLAY / 'carplay-s3.sh'
SEED_UNIT = OVERLAY / 'run/systemd/system' / stock.CARPLAY_DIPO_UNIT


def s3_env(**extra):
    env = {'NAC_FULLOS_CARPLAY_UNIT': '1', 'NAC_FULLOS_CARPLAY_S3': '1'}
    env.update(extra)
    return env


def packed(builder):
    return {r['name']: r['body'] for r in stock.cpio_parse(builder.finish())
            if r['name'] != 'TRAILER!!!'}


def s3_sample():
    """The existing S3 witness fixture module (single source for GOOD/DIAG)."""
    spec = importlib.util.spec_from_file_location(
        'test_carplay_s3_witness', REPO / 'tests' / 'test_carplay_s3_witness.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class DipoServiceDropin(unittest.TestCase):
    """The overlay drop-in for the shipped oip-pi-dipo.service."""

    def data(self):
        return stock.parse_unit(DIPO_DROPIN)

    def test_dropin_lives_at_the_stage_sh_glob_depth(self):
        # stage.sh copies /nac-full/run/systemd/system/* and */* only, so the
        # drop-in must be exactly <unit>.d/<name> one level down.
        self.assertTrue(DIPO_DROPIN.is_file())
        rel = DIPO_DROPIN.relative_to(OVERLAY / 'run/systemd/system')
        self.assertEqual(len(rel.parts), 2, rel)
        self.assertEqual(rel.parts[0], DIPO_SERVICE + '.d')
        self.assertEqual(rel.parts[1], 'zz-nac-qemu.conf')

    def test_shipped_execstart_and_bus_name_are_not_overridden(self):
        data = self.data()
        # No ExecStart=/BusName=/Type= line: the shipped values win, so the
        # real conn_DigitalIPodOut still has to claim com.contiautomotive.cedc.
        for key in ('Service.ExecStart', 'Service.BusName', 'Service.Type',
                    'Service.ExecStartPre', 'Service.Restart'):
            self.assertNotIn(key, data, key)
        text = DIPO_DROPIN.read_text()
        self.assertIn('/usr/bin/conn_DigitalIPodOut', text)
        self.assertIn('com.contiautomotive.cedc', text)

    def test_hardware_only_requires_edges_are_cleared(self):
        data = self.data()
        self.assertEqual(data['Unit.Requires'], [''])
        deps = set()
        for value in data['Unit.Requires']:
            deps.update(value.split())
        self.assertEqual(deps, set())
        # The edges named in the stock unit text are documented in the comment
        # and none of them survives as a Requires= dependency.
        text = DIPO_DROPIN.read_text()
        for edge in ('mdnsd', 'wayland', 'mms', 'iptables',
                     'oip-pi-dynamicfirewall'):
            self.assertIn(edge, text)
        self.assertEqual(stock._dep_set(data, 'Unit.Requires'), set())

    def test_ordering_and_tcg_allowances(self):
        data = self.data()
        after = set(' '.join(data['Unit.After']).split())
        self.assertIn('nac-prepare.service', after)
        self.assertIn('dbus.service', after)
        self.assertEqual(data['Service.WatchdogSec'], ['1800s'])
        self.assertEqual(data['Service.TimeoutStartSec'], ['600s'])

    def test_no_write_or_stub_verbs(self):
        text = DIPO_DROPIN.read_text()
        active = [line.strip() for line in text.splitlines()
                  if line.strip() and not line.strip().startswith(('#', ';'))]
        self.assertEqual(active, ['[Unit]', 'Requires=',
                                  'After=nac-prepare.service dbus.service',
                                  '[Service]', 'WatchdogSec=1800s',
                                  'TimeoutStartSec=600s'])
        for banned in ('> /usr/', '>/usr/', 'tee ', 'mkdir', 'rm ', 'mv '):
            self.assertNotIn(banned, text)

    def test_not_masked(self):
        self.assertNotIn(DIPO_SERVICE + '.d', stock.mask_list())


class OptInIsolation(unittest.TestCase):
    """The S3 wiring must be invisible to the default non-CarPlay boot."""

    DROPIN_DIR = stock.CARPLAY_DIPO_SERVICE + '.d'

    def test_default_and_carplay_only_builds_exclude_the_dropin(self):
        for env in ({}, {'NAC_FULLOS_CARPLAY_S3': '0'},
                    {'NAC_FULLOS_CARPLAY_UNIT': '1'},
                    {'NAC_FULLOS_CARPLAY_UNIT': '1',
                     'NAC_FULLOS_CARPLAY_S3': '0'}):
            with self.subTest(env=env):
                self.assertIn(self.DROPIN_DIR,
                              stock.overlay_unit_excludes(env))
                self.assertFalse(stock.carplay_s3_armed(env))

    def test_s3_arms_the_dropin(self):
        env = s3_env()
        self.assertTrue(stock.carplay_s3_armed(env))
        self.assertNotIn(self.DROPIN_DIR, stock.overlay_unit_excludes(env))

    def test_default_tree_walk_carries_no_dipo_member(self):
        builder = stock.Builder()
        builder.add_tree(OVERLAY / 'run', 'nac-full/run',
                         skip=stock.overlay_unit_excludes({}))
        names = packed(builder)
        self.assertFalse([n for n in names if DIPO_SERVICE in n], names)
        self.assertIn('nac-full/run/systemd/system/nac-prepare.service',
                      names)

    def test_s3_tree_walk_packs_the_dropin(self):
        builder = stock.Builder()
        builder.add_tree(OVERLAY / 'run', 'nac-full/run',
                         skip=stock.overlay_unit_excludes(s3_env()))
        names = packed(builder)
        record = stock.CARPLAY_DIPO_SERVICE_DROPIN
        self.assertIn(record, names)
        self.assertEqual(names[record], DIPO_DROPIN.read_bytes())
        # Same glob depth the S3 drop-in itself must sit at.
        self.assertEqual(len(record.split('/')), 6, record)

    def test_s3_dropin_wires_wants_and_after(self):
        builder = Mock()
        stock.add_carplay_unit(builder, s3_env())
        files = {c.args[0]: c.args[1] for c in builder.add_file.call_args_list}
        conf = files[f'nac-full/run/systemd/system/'
                     f'{stock.CARPLAY_UNIT}.d/zz-s3.conf']
        self.assertIn(b'[Unit]\nWants=oip-pi-dipo.service\n'
                      b'Wants=nac-carplay-dipo.service\n'
                      b'After=oip-pi-dipo.service nac-carplay-dipo.service '
                      b'ovip-sys-hmi-uifwkmasterprocess.service '
                      b'ovip-sys-hmi-uifwkappprocess.service '
                      b'nac-broker.service\n'
                      b'[Service]\n', conf)
        # The Qt/env contract the S3 stage already had stays intact.
        self.assertIn(b'QML2_IMPORT_PATH=', conf)
        self.assertIn(b'QT_PLUGIN_PATH=', conf)
        # No bus stub / name grab of any kind in the drop-in.
        self.assertNotIn(b'BusName=', conf)

    def test_carplay_only_build_keeps_no_s3_dropin(self):
        builder = Mock()
        stock.add_carplay_unit(builder, {'NAC_FULLOS_CARPLAY_UNIT': '1'})
        names = [c.args[0] for c in builder.add_file.call_args_list]
        self.assertFalse([n for n in names if 'zz-s3.conf' in n], names)
        self.assertFalse([n for n in names if DIPO_SERVICE in n], names)

    def test_s3_without_the_unit_knob_still_fails(self):
        with self.assertRaises(SystemExit):
            stock.add_carplay_unit(Mock(), {'NAC_FULLOS_CARPLAY_S3': '1'})

    def test_s3_refuses_a_missing_dipo_dropin(self):
        # A fresh overlay tree with the CarPlay unit but no Dipo drop-in: the
        # build must stop instead of wiring a Wants= with no unit support.
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / 'run/systemd/system'
            tree.mkdir(parents=True)
            for name in (stock.CARPLAY_UNIT,):
                shutil.copy(OVERLAY / 'run/systemd/system' / name, tree / name)
            # mask_list() reads <OVERLAY>/mask.list, which add_carplay_unit
            # consults before it wires anything.
            shutil.copy(OVERLAY / 'mask.list', Path(tmp) / 'mask.list')
            shutil.copy(OVERLAY / 'carplay-s3.sh', Path(tmp) / 'carplay-s3.sh')
            with self.subTest('missing'):
                with mock.patch.object(stock, 'OVERLAY', Path(tmp)):
                    with self.assertRaises(SystemExit):
                        stock.add_carplay_unit(Mock(), s3_env())
            (tree / f'{DIPO_SERVICE}.d').mkdir()
            shutil.copy(DIPO_DROPIN, tree / f'{DIPO_SERVICE}.d/zz-nac-qemu.conf')
            builder = Mock()
            with mock.patch.object(stock, 'OVERLAY', Path(tmp)):
                stock.add_carplay_unit(builder, s3_env())
            self.assertTrue(builder.add_file.called)

    def test_pcl_seed_fixture_is_intact(self):
        # The S3 Dipo wiring is additive: the availability-gate seed unit keeps
        # its own markers, gate and ExecStart (it is what lets the shipped app
        # reach HMIAdaptor::startDBusServer()).
        data = stock.parse_unit(SEED_UNIT)
        self.assertEqual(data['Service.ExecStart'],
                         ['/bin/sh /tmp/nac/carplay-dipo-seed.sh'])
        self.assertEqual(data['Unit.ConditionPathExists'],
                         ['/run/nac-full/with-carplay-dipo',
                          '/tmp/nac/carplay-dipo-seed.sh'])
        self.assertEqual(data['Install.WantedBy'], ['nac-full-os.target'])
        # And nothing in this change touches it.
        conf = stock.parse_unit(DIPO_DROPIN)
        self.assertNotIn('Unit.Wants', conf)
        self.assertNotIn('Unit.Before', conf)


class WitnessParsing(unittest.TestCase):
    """CPS3_DIPO / CPS3_CEDC parsing and its place in the marker contract."""

    HEAD = ('CPS3_DIPO unit=oip-pi-dipo.service state=active sub=running\n'
            'CPS3_CEDC name=com.contiautomotive.cedc owner=1 unique=:1.77\n')

    def sample(self):
        mod = s3_sample()
        text = mod.GOOD.replace('CPS3_DONE\n', 'CPS3_DONE\n' + mod.DIAG +
                                mod.DIAG_STAGE)
        return mod, text

    def test_markers_parse_in_script_order(self):
        _, text = self.sample()
        self.assertTrue(witness.owned(text + self.HEAD))

    def test_absent_markers_are_reported_as_none(self):
        view = witness.dipo_service_view('CPS3_BEGIN\nCPS3_DONE\n')
        self.assertEqual(view, {'unit': None, 'state': None, 'sub': None,
                                'cedc_name': None, 'cedc_owned': None,
                                'cedc_unique': None})

    def test_view_reads_the_markers(self):
        _, text = self.sample()
        view = witness.dipo_service_view(text + self.HEAD)
        self.assertEqual(view, {'unit': 'oip-pi-dipo.service',
                                'state': 'active', 'sub': 'running',
                                'cedc_name': 'com.contiautomotive.cedc',
                                'cedc_owned': True, 'cedc_unique': ':1.77'})
        failed = text + ('CPS3_DIPO unit=oip-pi-dipo.service state=failed '
                         'sub=failed\n'
                         'CPS3_CEDC name=com.contiautomotive.cedc owner=0 '
                         'unique=\n')
        self.assertTrue(witness.owned(failed))
        view = witness.dipo_service_view(failed)
        self.assertEqual((view['state'], view['sub'], view['cedc_owned']),
                         ('failed', 'failed', False))
        self.assertEqual(view['cedc_unique'], '')

    def test_markers_never_change_the_ownership_verdict(self):
        _, text = self.sample()
        # CEDC owned does not make the CarPlay interface owned...
        self.assertFalse(witness.owned(
            (text + self.HEAD).replace('owner=1490', 'owner=0')))
        # ...and CEDC unowned does not break it either (separate service).
        self.assertTrue(witness.owned(text + self.HEAD.replace('owner=1', 'owner=0')))

    def test_malformed_or_reordered_markers_fail_the_strict_parse(self):
        _, text = self.sample()
        for bad in ('CPS3_DIPO unit= state=active sub=running\n',
                    'CPS3_DIPO unit=oip-pi-dipo.service state= sub=running\n',
                    'CPS3_DIPO unit=oip-pi-dipo.service state=active\n',
                    'CPS3_CEDC name=com.contiautomotive.cedc owner=2 unique=\n',
                    'CPS3_CEDC name= owner=1 unique=\n',
                    'CPS3_CEDC owner=1 name=com.contiautomotive.cedc unique=\n'):
            with self.subTest(bad=bad):
                self.assertFalse(witness.owned(text + bad))
        reordered = (self.HEAD.splitlines(keepends=True)[1] +
                     self.HEAD.splitlines(keepends=True)[0])
        self.assertFalse(witness.owned(text + reordered))
        # Duplicates fail the single-block parse too.
        self.assertFalse(witness.owned(text + self.HEAD + self.HEAD))

    def test_constants_match_the_shipped_names(self):
        self.assertEqual(witness.DIPO_SERVICE, DIPO_SERVICE)
        self.assertEqual(witness.CEDC_BUS_NAME,
                         'com.contiautomotive.cedc')
        self.assertEqual(stock.CARPLAY_DIPO_SERVICE, DIPO_SERVICE)

    def test_probe_on_disk_is_read_only_and_packs_with_s3(self):
        data = PROBE.read_bytes()
        subprocess.run(['sh', '-n', str(PROBE)], check=True)
        self.assertIn(b'CPS3_DIPO unit=$dipo_unit state=', data)
        self.assertIn(b'CPS3_CEDC name=$cedc_name owner=1 unique=$cedc_owner', data)
        self.assertIn(b'CPS3_CEDC name=$cedc_name owner=0 unique=', data)
        self.assertIn(b'com.contiautomotive.cedc', data)
        self.assertIn(b'systemctl show -p ActiveState', data)
        self.assertIn(b'GetNameOwner', data)
        for banned in (b'> /usr/', b'>/usr/', b'tee ', b'mkdir', b'rm ', b'mv ',
                       b'dbus-send --system --print-reply --dest=com.contiautomotive'):
            self.assertNotIn(banned, data)
        builder = Mock()
        stock.add_carplay_unit(builder, s3_env())
        files = {c.args[0]: c.args[1] for c in builder.add_file.call_args_list}
        self.assertEqual(files['nac-full/scripts/carplay-s3.sh'], data)


if __name__ == '__main__':
    unittest.main()
