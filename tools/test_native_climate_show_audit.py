import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from native_climate_show_audit import audit  # noqa: E402

LOG = '''\
NAC_HOME_DLT screen 1 x [ tid: 0x1: [ZoneManagementUser::requestShow( CLIMATE_0055SkinLogic.qml opaqueRegions:  ( QRect( topLeft: QPoint( x: 0 , y: 0 ) , bottomRight: QPoint( x: 1279 , y: 719 ) ) ) )]]
NAC_HOME_DLT screen 2 x [ tid: 0x1: [ZoneManagementUser::requestShow(result= SR_SHOWN_UNFOCUSED )] for screen:  CLIMATE_0055SkinLogic.qml]
NAC_HOME_DLT screen 3 x [ tid: 0x1: [ZoneManagementUser::sgnFocusChanged(context= HMI_2115_MenuPopup_GeneralMenu , focus= TRUE )] Found Screen:  CLIMATE_0055SkinLogic.qml]
NAC_HOME_DLT screen 4 x [ GS: 5440 CLIMATE_0055SkinLogic.qml TRUE FALSE FG HMI_2115_MenuPopup_GeneralMenu]
NAC_HOME_DLT climate 5 x [pclCheckDataAccess: Not RCT available for application ovip-sys-veh-climate]
NAC_FULLOS_FAILED unit=ovip-sys-veh-drive-app.service load=loaded active=failed sub=failed
NAC_FULLOS_FAILED unit=ovip-sys-veh-drive-app.service load=loaded active=failed sub=failed
Exception: Crash in DriveApplicatio<4940>, thread 5088, signal 11, pc 000b1c9c
NAC_HOME_OWNER uptime=1 name=com.ovip.hmi.ClimateHMIService rc=0    boolean false
'''


class AuditTest(unittest.TestCase):
    def test_show_requested_and_rct_not_causal(self):
        r = audit(LOG)
        self.assertTrue(r['climate_show_requested'])
        self.assertEqual(r['climate_shows'][0]['region_br'], [1279, 719])
        self.assertEqual(r['climate_show_results'][0]['result'], 'SR_SHOWN_UNFOCUSED')
        self.assertTrue(r['climate_focus_events'][0]['focus'])
        self.assertEqual(r['climate_fg_screens'], ['CLIMATE_0055SkinLogic.qml'])
        self.assertEqual(r['climate_rct_denied_reads'], 1)
        self.assertEqual(r['failed_units'], ['ovip-sys-veh-drive-app.service'])
        self.assertEqual(r['crashes'][0]['signal'], 11)
        self.assertFalse(r['climate_bus_owners']['com.ovip.hmi.ClimateHMIService'])
        self.assertFalse(r['proves_rendered_frame'])

    def test_empty(self):
        r = audit('')
        self.assertFalse(r['climate_show_requested'])

    def test_real_evidence_if_present(self):
        p = Path(__file__).resolve().parents[1] / 'evidence/native-climate-mac-2026-12-24/console.log'
        if not p.exists():
            self.skipTest('evidence absent')
        r = audit(p.read_text(errors='replace'))
        self.assertTrue(r['climate_show_requested'])
        self.assertEqual(r['climate_rct_denied_reads'], 160)
        self.assertEqual(sorted(r['failed_units']),
                         ['bluetooth.service', 'connman.service', 'ovip-sys-veh-drive-app.service'])


if __name__ == '__main__':
    unittest.main()
