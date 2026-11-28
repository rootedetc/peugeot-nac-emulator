"""Static interface pins for the data-services lane (offline).

These tests read the pinned W4 rootfs the same way the lane's notes were
produced: the shipped introspection XML embedded in the adaptor binaries and
the resource-ID literals in the app binaries. They fail if the interfaces or
keys the fixtures rely on are not actually in the shipped artifacts.

Skipped when the read-only firmware tree is not staged.
"""
import re
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
ROOTFS = (REPO / 'firmware' / 'w4-44.07.33.32' / 'unpacked' /
          'rootfs-nand' / 'ubifs-root')

INTERNET_APP = 'usr/bin/ovip/Conn/InternetApplication'
INTERNET_HMI = 'usr/lib/ovip/Conn/libInternetHMILib.so.1.0.0'
INTERNET_ADAPTOR = ('usr/lib/ovip/AppFwk/Domains/'
                    'libInternetDataServiceAdaptorPlugin.so')
CLIMATE_APP = 'usr/bin/ovip/Vehicle/ClimateApplication/ClimateApplication'
MEDIA_LOGIC = 'usr/lib/ovip/Media/libMediaAppLogic.so.1.0.0'
SETTINGS_LOGIC = ('usr/lib/ovip/Settings/SettingsAppLogicLib/'
                  'libSettingsAppLogic.so.1.0.0')


def read(rel):
    path = ROOTFS / rel
    if not path.exists():
        raise unittest.SkipTest(f'firmware rootfs not staged: {rel}')
    return path.read_bytes()


def interface_xml(data, name):
    start = data.find(f'<interface name="{name}">'.encode())
    if start < 0:
        return ''
    end = data.find(b'</interface>', start)
    return data[start:end + len(b'</interface>')].decode('latin-1')


class InternetInterface(unittest.TestCase):
    def test_internet_data_service_xml(self):
        xml = interface_xml(
            read(INTERNET_ADAPTOR),
            'com.ovip.hmi.internet.InternetDataService.IInternetDBusServer')
        self.assertTrue(xml, 'IInternetDBusServer XML not found')
        for member in ('sgnWiFiAvailabilityChanged',
                       'sgnWiFiStateChanged',
                       'sgnWiFiSignalStrengthChanged',
                       'sltRequestUpdateInformations'):
            self.assertIn(member, xml)
        # pinned argument types
        self.assertRegex(xml, r'sgnWiFiAvailabilityChanged">\s*'
                              r'<arg direction="out" type="b"')
        self.assertRegex(xml, r'sgnWiFiStateChanged">\s*'
                              r'<arg direction="out" type="i"')
        self.assertRegex(xml, r'sgnWiFiSignalStrengthChanged">\s*'
                              r'<arg direction="out" type="i"')

    def test_internet_data_service_bus_and_path(self):
        data = read(INTERNET_ADAPTOR)
        self.assertTrue(b'com.ovip.hmi.internet.InternetDataService' in data)
        self.assertTrue(b'/com/ovip/hmi/internet/InternetDataService' in data)

    def test_wifi_manager_dependency_literal(self):
        data = read(INTERNET_APP)
        self.assertTrue(b'com.contiautomotive.WIFI.MgrService' in data)

    def test_telecoding_keys_present_in_app(self):
        data = read(INTERNET_APP)
        for key in (b'ERG_DUU_BTEL_HW_WIFI_000',
                    b'ERG_E2R_BTEL_OPTION_WIFI_000',
                    b'ERG_DTU_BTEL_CONNECT_WIFI_CLI_000',
                    b'ERG_DTW_BTEL_CONNECT_WIFI_AP_000',
                    b'ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000',
                    b'ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000',
                    b'ERG_OVIP_EHT_BTEL_CONF_WEB_PORTAL_001',
                    b'ERG_DUH_BTEL_OBC_000'):
            self.assertTrue(key in data, key[:60])

    def test_primary_panel_is_feature_gated(self):
        # Proof that the empty panel is a data problem, not a missing screen:
        # every tab visibility in the shipped QML is a feature flag.
        qml = REPO / 'emulator-rt' / 'guest' / 'assets'
        self.assertTrue(qml.exists())
        # The QML lives inside the asset tar; a cheap check keeps this test
        # offline without extracting 50 MB.
        tar = qml / 'ui-app-data-resource.tar.gz'
        if not tar.exists():
            self.skipTest('ui asset tar not staged')
        import tarfile
        with tarfile.open(tar) as tf:
            member = ('./media/datastore/ui/HMIApplications/Conn/Internet/'
                      'qml/InternetHMILib/INTERNET_0006SkinLogic.qml')
            try:
                text = tf.extractfile(member).read().decode()
            except KeyError:
                self.skipTest('INTERNET_0006 not in the asset tar')
        self.assertIn('InternetApi.features.mirrorLink.available', text)
        self.assertIn('InternetApi.features.internetBrowser.available', text)
        self.assertIn('connectedCenterVisibility', text)


class ClimateInterface(unittest.TestCase):
    def test_airq_interface_is_owned_by_the_shipped_app(self):
        data = read(CLIMATE_APP)
        xml = interface_xml(data, 'com.vehicle.airq')
        self.assertTrue(xml, 'com.vehicle.airq XML not found')
        self.assertEqual(xml.count('<method name="setAirQualityParameters">'), 2)
        self.assertIn('<arg direction="in" type="i" name="hmiVariable"/>', xml)
        self.assertIn('<arg direction="in" type="i" name="value"/>', xml)
        self.assertIn('<arg direction="in" type="s" name="value"/>', xml)
        self.assertTrue(b'/AirQualityInternetVariableSetter' in data)
        self.assertTrue(b'com.ovip.afw.HmiAfwk.SettingsInterface' in data)
        self.assertTrue(b'com.continental.thermal.sem' in data)
        self.assertTrue(b'com.continental.thermal.shm' in data)


class MediaAndSettingsKeys(unittest.TestCase):
    def test_media_persistence_keys(self):
        data = read(MEDIA_LOGIC)
        for key in (b'ERG_OVIP_ENT_LAST_CONNECTED_DEVICES',
                    b'ERG_OVIP_ENT_USB_MAPPING',
                    b'ERG_OVIP_ENT_DEVS_IDS_MAPPING',
                    b'ERG_OVIP_ENT_USB_SERIAL_NUM',
                    b'ERG_OVIP_ENT_LOCAL_DEV_PLAYMODE_INFO',
                    b'ERG_OVIP_ENT_REMOTE_DEV_PLAYMODE_INFO',
                    b'ERG_WAVE2_ENT_LAST_USB_SOURCE',
                    b'ERG_PSA_NAC_WAVE2_MEDIA_SEARCH_ENABLED',
                    b'ERG_OVIP_ACS_BTEL_CDC_000'):
            self.assertTrue(key in data, key[:60])

    def test_media_library_is_mms_not_pcl(self):
        # The app's media business logic loads the QSF MediaAppFrameworkService
        # (IMediaServices) — the MMS service owns the library. PCL is only the
        # device/play-mode memory.
        data = read(MEDIA_LOGIC)
        self.assertTrue(b'MediaAppFrameworkService' in data)
        self.assertTrue(b'IMediaServices' in data)

    def test_settings_privacy_key(self):
        data = read(SETTINGS_LOGIC)
        self.assertTrue(b'ERG_OVIP_PRIVACY_MODE_VALUE' in data)

    def test_language_availability_keys_belong_to_the_master(self):
        # Not a Settings fixture: the language-availability telecoding is read
        # by the UIFwk master at start (so a post-master seeder cannot apply).
        data = read('usr/bin/ovip/UIFwkMasterProcess/UIFwkMasterProcess')
        self.assertTrue(b'ERG_OVIP_DAT_DG_ENGLISH' in data)
        self.assertFalse(b'ERG_OVIP_DAT_DG_ENGLISH' in read(SETTINGS_LOGIC))


if __name__ == '__main__':
    unittest.main()
