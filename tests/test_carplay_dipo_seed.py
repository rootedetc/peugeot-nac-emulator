"""Offline tests for the opt-in CarPlay S3 DIPO PCL fixture.

The fixture is data only: an RCT declaration for the shipped CarPlay PCL
namespace plus the 10-byte DIPO capability and one byte (01) written through the real persistence client
before CarPlayApplication starts, so the shipped availability gate
(readSingleByteKeyFromPCL on ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000,
decomp/libCarPlayAL.c:38310) can open and the app can reach
HMIAdaptor::startDBusServer().  These tests never boot QEMU and never need
the firmware tree; they pin the data contract and the fail-closed guest
wiring so a later runtime run can be judged against them.

See notes/re/carplay-s3-next-2026-12-12.md (the "next lever" section).
"""
import sqlite3
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import make_rct_fixture as mrf  # noqa: E402
import stock_full_boot as sfb  # noqa: E402
import firmware_assets  # noqa: E402
from carplay_s3_witness import dipo_armed, dipo_view, owned  # noqa: E402

APP = 'ovip-sys-conn-carplay'
KEY = 'ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000'
CAP = 'ERG_OVIP_LOADING_SETUP_VARIANTS'
VARIANTS = bytes.fromhex('00001000000000000000')
FIXTURE = (REPO / 'emulator-rt' / 'guest' / 'assets' /
           'rct-factory-carplay-dipo.itz')
SCRIPT = REPO / 'emulator-rt' / 'guest' / 'carplay-dipo-seed.sh'
UNIT = (REPO / 'emulator-rt' / 'guest' / 'stock-overlay' / 'run' /
        'systemd' / 'system' / 'nac-carplay-dipo.service')
TARGET = (REPO / 'emulator-rt' / 'guest' / 'stock-overlay' / 'run' /
          'systemd' / 'system' / 'nac-full-os.target')
CARPLAY_UNIT = (REPO / 'emulator-rt' / 'guest' / 'stock-overlay' / 'run' /
                'systemd' / 'system' / 'ovip-sys-conn-carplayapplication.service')


def rows_of(path):
    con = sqlite3.connect(path)
    try:
        return {rid: blob for rid, blob in
                con.execute('SELECT ResourceID, Data FROM LocalDB')}
    finally:
        con.close()


class DipoRctFixture(unittest.TestCase):
    def test_committed_fixture_declares_both_carplay_keys(self):
        rows = rows_of(FIXTURE)
        self.assertEqual(set(rows), {KEY, CAP})
        self.assertEqual(struct.unpack_from('<5i', rows[CAP]), (1, 0, 0, 0, 10))
        self.assertEqual(VARIANTS, bytes([0, 0, 1 << 4] + [0] * 7))
        self.assertIn(f'CAP_KEY={CAP}', SCRIPT.read_text())
        self.assertIn(f'CAP_VALUE={VARIANTS.hex()}', SCRIPT.read_text())
        self.assertEqual(len(rows[KEY]), 212)

    def test_row_is_a_local_one_byte_carplay_resource(self):
        blob = rows_of(FIXTURE)[KEY]
        policy, storage, type_, permission, max_size = struct.unpack(
            '<5i', blob[:20])
        self.assertEqual((policy, storage, type_, permission, max_size),
                         (1, 0, 0, 0, 1))
        # responsible = the shipped pclInitLibrary argument
        # (decomp/libCarPlayAL.c:42113) and the registry row's namespace
        # (OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv line 214).
        self.assertEqual(blob[20:84].split(b'\x00')[0], APP.encode())

    def test_fixture_matches_the_reproducible_builder(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'rebuilt.itz'
            mrf.build(str(out), APP, (), {KEY: b'\x01', CAP: VARIANTS})
            rebuilt = rows_of(out)
        committed = rows_of(FIXTURE)
        self.assertEqual(sorted(rebuilt), sorted(committed))
        for rid in committed:
            self.assertEqual(rebuilt[rid], committed[rid], rid)

    def test_default_fixture_stays_out_of_the_lane(self):
        # The DIPO row is a separate asset; the default lane must not gain it
        # implicitly (value 01 is a fixture choice, not the shipped default).
        rows = rows_of(REPO / 'emulator-rt' / 'guest' / 'assets' /
                       'rct-localdb.itz')
        self.assertNotIn(KEY, rows)

    def test_registry_row_pins_the_namespace_and_default(self):
        # The registry CSV lives in the gitignored firmware tree; resolve it
        # through NAC_ASSETS first (tools/firmware_assets.py) so the pin
        # verifies in secondary worktrees too.
        csv = firmware_assets.find(
            'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/'
            'share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv')
        if csv is None:
            self.skipTest('firmware tree absent: set NAC_ASSETS to the '
                          'pinned checkout (see ASSETS.md)')
        rows = [line for line in csv.read_text().splitlines() if KEY in line]
        self.assertEqual(len(rows), 1)
        fields = rows[0].split(';')
        self.assertEqual(fields[1], KEY)
        self.assertEqual(fields[3], '1', 'registry payload size is 1 byte')
        self.assertEqual(fields[6], APP, 'registry responsible namespace')
        self.assertIn('"data":"00"', fields[-1],
                      'shipped default is off; 01 is the fixture value')

    def test_sc_feature_cap_table_pins_dipo_byte_and_bit(self):
        sc = firmware_assets.find(
            'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/'
            'usr/lib/libSystemConfiguration.so')
        if sc is None:
            self.skipTest('firmware tree absent: set NAC_ASSETS to the '
                          'pinned checkout (see ASSETS.md)')
        data = sc.read_bytes()
        e_phoff, = struct.unpack_from('<I', data, 28)
        e_phentsize, e_phnum = struct.unpack_from('<HH', data, 42)

        def read_va(va, size):
            for i in range(e_phnum):
                off = e_phoff + i * e_phentsize
                pt, po, pv, _pp, pfs, _pms = struct.unpack_from(
                    '<IIIIII', data, off)
                if pt == 1 and pv <= va < pv + pfs:
                    foff = po + (va - pv)
                    return data[foff:foff + size]
            self.fail(f'vaddr {hex(va)} not mapped')

        # g_astructFeatCapTable @ 0x379644fc: 6 entries x 8 bytes.
        raw = read_va(0x379644fc, 48)
        entries = []
        for i in range(6):
            ptr, byte_idx, bit_idx, _pad = struct.unpack_from('<IBBH', raw, i * 8)
            name = read_va(ptr, 32).split(b'\x00', 1)[0].decode('ascii')
            entries.append((name, byte_idx, bit_idx))
        self.assertIn(('DIPO', 2, 4), entries)
        self.assertEqual((VARIANTS[2] >> 4) & 1, 1)
        # Key string read by scGetFeatureCapValue @ 0x37959ab0.
        self.assertEqual(
            read_va(0x37959ab0, 40).split(b'\x00', 1)[0].decode('ascii'),
            CAP)


class SeedScriptContract(unittest.TestCase):
    def test_seed_uses_the_real_pcl_client_and_carplay_namespace(self):
        text = SCRIPT.read_text()
        for needle in (
                f'NAC_CARPLAY_DIPO_APP:-{APP}',
                f'NAC_CARPLAY_DIPO_KEY:-{KEY}',
                'NAC_CARPLAY_DIPO_VALUE:-01',
                'libNacPclSeed.so',
                'NAC_PCL_SEED_APP="$APP"',
                'NAC_PCL_SEED_FILE="$SEED_FILE"',
                'NAC_PCL_SEED_READBACK=1',
                'resource-table-cfg.itz',
                'pers_admin_svc',
                'org.genivi.persistence.admin',
                'log "DONE ok=1'):
            self.assertIn(needle, text, needle)
        # Fail-closed reasons are explicit, not silent.
        for reason in ('reason=rct_not_staged', 'reason=pas_missing',
                       'reason=seed_readback'):
            self.assertIn(reason, text)

    def test_both_exact_readbacks_required(self):
        # Exercise only the actual shell verdict, with a temporary seeder log.
        script = SCRIPT.read_text()
        verdict = script[script.index('if [ "$rc" = 0 ] &&'):]
        cap = f'NAC_PCL_SEED_READ key={CAP} len=10 hex={VARIANTS.hex()}'
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / 'seed.log'
            for line, expected in [(cap, 1), ('', 0), (cap[:-2], 0),
                                   (cap.replace('len=10', 'len=9'), 0)]:
                path.write_text(f'{line}\nNAC_PCL_SEED_READ key={KEY} len=1 hex=01\n'
                                f'NAC_PCL_SEED_DONE app={APP} ok=2 fail=0\n')
                output = subprocess.check_output(
                    ['sh', '-c', 'log() { echo "$*"; }\n' + verdict],
                    env=dict(KEY=KEY, VALUE='01', APP=APP, CAP_KEY=CAP,
                             CAP_VALUE=VARIANTS.hex(), SEED_LOG=str(path), rc='0'),
                    text=True)
                self.assertIn(f'DONE ok={expected} ', output)

    def test_seed_is_valid_shell_and_fail_closed(self):
        subprocess.run(['sh', '-n', str(SCRIPT)], check=True)
        text = SCRIPT.read_text()
        self.assertIn('set -u', text)
        self.assertTrue(text.rstrip().endswith('exit 0'),
                        'every failure path exits 0 so a missing fixture '
                        'cannot block the boot')

    def test_seed_never_writes_a_firmware_or_rootfs_path(self):
        text = SCRIPT.read_text()
        for forbidden in ('firmware/', 'rootfs-nand', '/dev/mmcblk',
                          '/dev/mtd', '/dev/nand', '/usr/share/ovip'):
            self.assertNotIn(forbidden, text)
        # The only persistent-looking paths are the disposable /Data tmpfs.
        self.assertIn('/Data/mnt-wt', text)
        self.assertIn('/tmp/nac-carplay-dipo-seed.txt', text)

    def test_seed_markers_are_the_witness_contract(self):
        text = SCRIPT.read_text()
        # log() builds every marker as "NAC_CARPLAY_DIPO_$*".
        self.assertIn('echo "NAC_CARPLAY_DIPO_$*"', text)
        for marker in ('log "BEGIN app=', 'log "RCT_STAGE ',
                       'log "PAS ', 'log "STOP ',
                       'log "DONE ok=1 app=$APP key=$KEY value=$VALUE"',
                       'log "DONE ok=0 app=$APP reason=seed_readback"'):
            self.assertIn(marker, text)


class StockLaneContract(unittest.TestCase):
    def test_unit_is_condition_gated_ordered_before_carplay(self):
        text = UNIT.read_text()
        for needle in (
                'ConditionPathExists=/run/nac-full/with-carplay-dipo',
                'ConditionPathExists=/tmp/nac/carplay-dipo-seed.sh',
                'Before=ovip-sys-conn-carplayapplication.service',
                'After=nac-prepare.service dbus.service',
                'Wants=pas-daemon.service',
                'After=pas-daemon.service nac-vuc-persist.service Data-mnt-wt.service',
                'Environment=NAC_CARPLAY_DIPO_START_PAS=1',
                'ExecStart=/bin/sh /tmp/nac/carplay-dipo-seed.sh',
                'RemainAfterExit=yes'):
            self.assertIn(needle, text, needle)

    def test_target_pulls_the_condition_gated_unit(self):
        self.assertIn('Wants=nac-carplay-dipo.service', TARGET.read_text())

    def test_unit_is_not_masked(self):
        self.assertNotIn('nac-carplay-dipo.service',
                         (REPO / 'emulator-rt' / 'guest' / 'stock-overlay' /
                          'mask.list').read_text())

    def test_carplay_unit_is_the_real_service_shape(self):
        text = CARPLAY_UNIT.read_text()
        self.assertIn('ExecStart=/usr/share/ovip/CarPlayApplication/'
                      'CarPlayApplication', text)
        self.assertIn('Type=notify', text)
        self.assertIn('After=nac-prepare.service dbus.service '
                      'nac-carplay-dipo.service '
                      'ovip-sys-hmi-uifwkmasterprocess.service '
                      'ovip-sys-hmi-uifwkappprocess.service '
                      'nac-broker.service', text)
        dropin = (REPO / 'emulator-rt' / 'guest' / 'stock-overlay' / 'run' /
                  'systemd' / 'system' /
                  'ovip-sys-conn-carplayapplication.service.d' /
                  'zz-nac-qemu.conf').read_text()
        self.assertIn('After=nac-prepare.service dbus.service '
                      'nac-carplay-dipo.service '
                      'ovip-sys-hmi-uifwkmasterprocess.service '
                      'ovip-sys-hmi-uifwkappprocess.service '
                      'nac-broker.service', dropin)
        self.assertNotIn('ExecStart=/bin/true', dropin)


class StockFullBootWiring(unittest.TestCase):
    def test_knob_is_strictly_0_or_1(self):
        self.assertFalse(sfb.carplay_dipo_armed({}))
        self.assertFalse(sfb.carplay_dipo_armed({'NAC_FULLOS_CARPLAY_DIPO':
                                                 ''}))
        self.assertFalse(sfb.carplay_dipo_armed({'NAC_FULLOS_CARPLAY_DIPO':
                                                 '0'}))
        self.assertTrue(sfb.carplay_dipo_armed({'NAC_FULLOS_CARPLAY_DIPO':
                                                '1'}))
        with self.assertRaises(SystemExit):
            sfb.carplay_dipo_armed({'NAC_FULLOS_CARPLAY_DIPO': '2'})

    def test_knob_defaults_to_the_caller_environment(self):
        with self.assertRaises(SystemExit):
            sfb.carplay_dipo_armed({'NAC_FULLOS_CARPLAY_DIPO': 'yes'})

    def test_packing_requires_the_carplay_unit(self):
        builder = Mock()
        env = {'NAC_FULLOS_CARPLAY_DIPO': '1'}
        with self.assertRaises(SystemExit):
            sfb.add_carplay_dipo(builder, env)
        builder.add_file.assert_not_called()

    def test_packing_requires_the_display_payload(self):
        builder = Mock()
        env = {'NAC_FULLOS_CARPLAY_DIPO': '1', 'NAC_FULLOS_CARPLAY_UNIT': '1'}
        with self.assertRaises(SystemExit):
            sfb.add_carplay_dipo(builder, env, with_display=False)
        builder.add_file.assert_not_called()

    def test_packing_refreshes_both_inputs_before_marker(self):
        builder = Mock()
        env = {'NAC_FULLOS_CARPLAY_DIPO': '1', 'NAC_FULLOS_CARPLAY_UNIT': '1'}
        sfb.add_carplay_dipo(builder, env, with_display=True)
        self.assertEqual(builder.add_file.call_count, 3)
        self.assertEqual(builder.add_file.call_args_list[0][0],
                         ('nac/' + SCRIPT.name, SCRIPT.read_bytes(), 0o755))
        self.assertEqual(builder.add_file.call_args_list[1][0],
                         ('nac/assets/' + FIXTURE.name, FIXTURE.read_bytes(), 0o644))
        name, data, mode = builder.add_file.call_args[0]
        self.assertEqual(name, sfb.CARPLAY_DIPO_MARKER)
        self.assertEqual(data, b'1\n')
        self.assertEqual(mode, 0o644)

    def test_packing_is_inert_without_the_knob(self):
        builder = Mock()
        sfb.add_carplay_dipo(builder, {}, with_display=True)
        builder.add_file.assert_not_called()

    def test_build_image_wires_the_helper_and_the_knob_validation(self):
        text = (REPO / 'tools' / 'stock_full_boot.py').read_text()
        self.assertIn('add_carplay_dipo(builder, os.environ, '
                      'with_display=with_display)', text)
        self.assertIn("'NAC_FULLOS_CARPLAY_DIPO'", text)
        self.assertIn(sfb.CARPLAY_DIPO_MARKER, text)
        self.assertEqual(sfb.CARPLAY_DIPO_KEY, KEY)
        self.assertEqual(sfb.CARPLAY_DIPO_APP, APP)


class WitnessContract(unittest.TestCase):
    def test_dipo_view_parses_a_successful_seed(self):
        view = dipo_view(
            'NAC_CARPLAY_DIPO_BEGIN app=%s key=%s value=01 rct=r\n' % (
                APP, KEY) +
            'NAC_CARPLAY_DIPO_RCT_STAGE app=%s rct=r copies=10\n' % APP +
            'NAC_CARPLAY_DIPO_PAS wait=1s pid=99 owned=1\n'
            'NAC_PCL_SEED_READ key=%s len=1 hex=01\n' % KEY +
            'NAC_PCL_SEED_DONE app=%s ok=1 fail=0\n' % APP +
            'NAC_CARPLAY_DIPO_DONE ok=1 app=%s key=%s value=01\n' % (
                APP, KEY))
        self.assertTrue(view['begin_seen'])
        self.assertTrue(view['ok'])
        self.assertEqual(view['rct_copies'], 10)
        self.assertTrue(view['pas_owned'])
        self.assertEqual((view['app'], view['key'], view['value']),
                         (APP, KEY, '01'))

    def test_dipo_view_parses_every_fail_closed_shape(self):
        for text, stop in (
                ('NAC_CARPLAY_DIPO_STOP reason=rct_not_staged',
                 'rct_not_staged'),
                ('NAC_CARPLAY_DIPO_STOP reason=pas_missing wait=30s',
                 'pas_missing'),
                ('NAC_CARPLAY_DIPO_DONE ok=0 app=%s reason=seed_readback'
                 % APP, None)):
            with self.subTest(text=text):
                view = dipo_view(text)
                self.assertFalse(view['ok'])
                self.assertEqual(view['stop_reason'], stop)

    def test_dipo_view_of_a_plain_console_is_all_unknown(self):
        view = dipo_view('CPS3_BEGIN\nCPS3_DONE\n')
        self.assertEqual(view, {'begin_seen': False, 'ok': None,
                                'stop_reason': None, 'rct_copies': None,
                                'pas_owned': None, 'key': None,
                                'value': None, 'app': None})

    def test_dipo_armed_reads_the_host_knob(self):
        self.assertFalse(dipo_armed({}))
        self.assertTrue(dipo_armed({'NAC_FULLOS_CARPLAY_DIPO': '1'}))
        # The witness flag is a plain read; strict 0/1 validation lives in
        # stock_full_boot (carplay_dipo_armed), which fails the build.
        self.assertFalse(dipo_armed({'NAC_FULLOS_CARPLAY_DIPO': 'on'}))

    def test_owned_verdict_ignores_the_dipo_markers(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            'test_carplay_s3_witness',
            REPO / 'tests' / 'test_carplay_s3_witness.py')
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        text = mod.GOOD.replace(
            'CPS3_DONE\n', 'CPS3_DONE\n' + mod.DIAG +
            'NAC_CARPLAY_DIPO_BEGIN app=%s\n'
            'NAC_CARPLAY_DIPO_DONE ok=1 app=%s key=%s value=01\n'
            % (APP, APP, KEY))
        self.assertTrue(owned(text))
        # And a failed seed does not invent ownership either way.
        self.assertTrue(owned(text.replace('ok=1', 'ok=0')))


if __name__ == '__main__':
    unittest.main()
