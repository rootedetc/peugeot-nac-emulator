"""Offline tests for the opt-in B3 status-line DateTimeDisp PCL fixture.

The fixture is data only: an RCT declaration plus one byte written through the
shipped persistence client before the HMI master starts.  These tests never
boot QEMU and never need the firmware tree; they pin the data contract and the
fail-closed guest wiring so a later runtime run can be judged against them.

See notes/re/statusline-datetimedisp-reconcile-2026-12-06.md.
"""
import sqlite3
import struct
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import make_rct_fixture as mrf  # noqa: E402
import stock_full_boot as sfb  # noqa: E402

APP = 'ovip-sys-hmi-uifwkmasterprocess'
KEY = 'ERG_DSN_BTEL_DATE_TIME_DISP_000'
TEMP_KEY = 'ERG_OVIP_AD4_BTEL_T_EXT_000'
FIXTURE = REPO / 'emulator-rt' / 'guest' / 'assets' / 'rct-master-datetimedisp.itz'
SCRIPT = REPO / 'emulator-rt' / 'guest' / 'datetimedisp-seed.sh'
HMI_START = REPO / 'emulator-rt' / 'guest' / 'hmi-start.sh'
UNIT = (REPO / 'emulator-rt' / 'guest' / 'stock-overlay' / 'run' /
        'systemd' / 'system' / 'nac-datetimedisp.service')
TARGET = (REPO / 'emulator-rt' / 'guest' / 'stock-overlay' / 'run' /
          'systemd' / 'system' / 'nac-full-os.target')


def rows_of(path):
    con = sqlite3.connect(path)
    try:
        return {rid: blob for rid, blob in
                con.execute('SELECT ResourceID, Data FROM LocalDB')}
    finally:
        con.close()


class DateTimeDispRctFixture(unittest.TestCase):
    def test_committed_fixture_declares_only_the_master_rows_plus_the_keys(self):
        rows = rows_of(FIXTURE)
        self.assertEqual(sorted(rows),
                         sorted(set(mrf.DEFAULT_RESOURCES) | {KEY, TEMP_KEY}))
        self.assertEqual(len(rows[KEY]), 212)
        self.assertEqual(len(rows[TEMP_KEY]), 212)

    def test_rows_are_local_one_byte_master_resources(self):
        rows = rows_of(FIXTURE)
        for key in (KEY, TEMP_KEY):
            blob = rows[key]
            policy, storage, type_, permission, max_size = struct.unpack(
                '<5i', blob[:20])
            self.assertEqual((policy, storage, type_, permission, max_size),
                             (1, 0, 0, 0, 1), key)
            self.assertEqual(blob[20:84].split(b'\x00')[0], APP.encode())
            self.assertEqual(blob[84:148].split(b'\x00')[0], b'')
            self.assertEqual(blob[148:212].split(b'\x00')[0], b'A_CUSTOM_ID')

    def test_fixture_matches_the_reproducible_builder(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / 'rebuilt.itz'
            mrf.build(str(out), APP, (),
                      {KEY: b'\x01', TEMP_KEY: b'\x01'})
            rebuilt = rows_of(out)
        committed = rows_of(FIXTURE)
        self.assertEqual(sorted(rebuilt), sorted(committed))
        for rid in committed:
            self.assertEqual(rebuilt[rid], committed[rid], rid)

    def test_default_master_fixture_stays_opt_out(self):
        # The fixture is a separate asset; the lane default must not gain the
        # key implicitly (the value is a fixture choice, not a car default).
        rows = rows_of(REPO / 'emulator-rt' / 'guest' / 'assets' /
                       'rct-localdb.itz')
        self.assertEqual(sorted(rows), sorted(mrf.DEFAULT_RESOURCES))
        self.assertNotIn(KEY, rows)


class SeedScriptContract(unittest.TestCase):
    def test_seed_uses_the_real_pcl_client_and_master_namespace(self):
        text = SCRIPT.read_text()
        for needle in (
                f'NAC_DATETIMEDISP_APP:-{APP}',
                f'NAC_DATETIMEDISP_KEY:-{KEY}',
                'NAC_DATETIMEDISP_VALUE:-01',
                f'NAC_DATETIMEDISP_TEMP_KEY:-{TEMP_KEY}',
                'NAC_DATETIMEDISP_TEMP:-0',
                'libNacPclSeed.so',
                'NAC_PCL_SEED_APP="$APP"',
                'NAC_PCL_SEED_FILE="$SEED_FILE"',
                'resource-table-cfg.itz',
                'pers_admin_svc',
                'org.genivi.persistence.admin',
                'log "DONE ok=1'):
            self.assertIn(needle, text)
        # Fail-closed reasons are explicit, not silent.
        for reason in ('reason=rct_not_staged', 'reason=pas_missing',
                       'reason=seed_readback'):
            self.assertIn(reason, text)

    def test_seed_can_write_the_temperature_display_key(self):
        text = SCRIPT.read_text()
        self.assertIn('NAC_DATETIMEDISP_TEMP:-0', text)
        self.assertIn('NAC_DATETIMEDISP_TEMP_KEY:-', text)
        self.assertIn('$TEMP_KEY', text)
        self.assertIn('"$TEMP_VALUE"', text)

    def test_seed_never_writes_a_firmware_or_rootfs_path(self):
        text = SCRIPT.read_text()
        for forbidden in ('firmware/', 'rootfs-nand', '/dev/mmcblk',
                          '/dev/mtd', '/dev/nand'):
            self.assertNotIn(forbidden, text)
        # The only persistent-looking paths are the disposable /Data tmpfs.
        self.assertIn('/Data/mnt-wt', text)
        self.assertIn('/tmp/nac-datetimedisp-seed.txt', text)

    def test_hmi_start_seeds_after_the_rct_copy_and_before_the_master(self):
        text = HMI_START.read_text()
        rct = text.index('NAC_RCT_SEED units=')
        seed = text.index('/bin/sh /tmp/nac/datetimedisp-seed.sh')
        master = text.index('start_master_guarded', seed)
        self.assertLess(rct, seed)
        self.assertLess(seed, master)

    def test_master_early_is_disabled_when_the_fixture_is_requested(self):
        text = HMI_START.read_text()
        early = text.index('NAC_RT_MASTER_EARLY_SKIPPED reason=persistence_seed')
        window = text[max(0, early - 420):early]
        self.assertIn('NAC_RT_DATETIME_DISP', window)


class StockLaneContract(unittest.TestCase):
    def test_unit_is_condition_gated_ordered_before_master_and_fail_open(self):
        text = UNIT.read_text()
        for needle in (
                'ConditionPathExists=/run/nac-full/with-datetimedisp',
                'ConditionPathExists=/tmp/nac/datetimedisp-seed.sh',
                'Before=ovip-sys-hmi-uifwkmasterprocess.service',
                'After=nac-prepare.service dbus.service',
                'Environment=NAC_DATETIMEDISP_START_PAS=1',
                'Environment=NAC_DATETIMEDISP_TEMP=1',
                'ExecStart=/bin/sh /tmp/nac/datetimedisp-seed.sh',
                'RemainAfterExit=yes'):
            self.assertIn(needle, text)

    def test_target_pulls_the_condition_gated_unit(self):
        self.assertIn('Wants=nac-datetimedisp.service', TARGET.read_text())

    def test_stock_full_boot_marker_is_opt_in(self):
        self.assertIsNone(sfb.datetimedisp_marker({}))
        self.assertIsNone(sfb.datetimedisp_marker({'NAC_RT_DATETIME_DISP': '0'}))
        self.assertEqual(sfb.datetimedisp_marker({'NAC_RT_DATETIME_DISP': '1'}),
                         b'1\n')
        with self.assertRaises(SystemExit):
            sfb.datetimedisp_marker({'NAC_RT_DATETIME_DISP': '2'})

    def test_build_packs_the_marker_only_through_the_helper(self):
        text = (REPO / 'tools' / 'stock_full_boot.py').read_text()
        self.assertIn("builder.add_file('nac-full/scripts/with-datetimedisp'",
                      text)
        self.assertIn('NAC_RT_DATETIME_DISP', text)

    def test_grab_statusline_reaches_the_hmi_unit_not_just_the_host(self):
        # The bridge reads the variable inside the shipped HMI process; a host
        # shell variable alone never crosses into the guest.  The build must
        # append it to the HMI unit variant (opt-in), or the pixel readout is a
        # guaranteed no-claim.
        text = (REPO / 'tools' / 'stock_full_boot.py').read_text()
        self.assertIn("os.environ.get('NAC_RT_GRAB_STATUSLINE') == '1'", text)
        self.assertIn('Environment=NAC_RT_GRAB_STATUSLINE=1', text)


if __name__ == '__main__':
    unittest.main()
