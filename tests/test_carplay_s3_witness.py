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
        subprocess.run(['sh', '-n'], input=files['nac-full/scripts/carplay-s3.sh'], check=True)
        builder.reset_mock()
        stock.add_carplay_unit(builder, {'NAC_FULLOS_CARPLAY_UNIT': '1'})
        self.assertEqual(builder.add_file.call_count, 1)
