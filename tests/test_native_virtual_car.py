"""Offline unit tests for the opt-in native systemd Virtual Car layer."""
from pathlib import Path
import sys
import unittest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import native_virtual_car_probe as vcar  # noqa: E402


class TestNativeVirtualCar(unittest.TestCase):
    def test_vehicle_observer_dropin(self):
        from unittest.mock import patch
        with patch.dict("os.environ", NAC_MOCK_VEHICLE_OBSERVE="1"):
            data = vcar.overlay()
            self.assertIn(b"nac-mock-vehicle.service.d/zz-observe.conf", data)
            self.assertIn(b"Environment=NAC_MOCK_VEHICLE_OBSERVE=1\n", data)
        with patch.dict("os.environ", NAC_MOCK_VEHICLE_OBSERVE="yes"):
            with self.assertRaises(ValueError):
                vcar.overlay()

    def test_watchdog_opt_in(self):
        from unittest.mock import patch
        import native_hmi_apps_probe
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="0"):
            self.assertNotIn(b"zz-tcg.conf", vcar.overlay())
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="1"):
            # One drop-in per guarded unit; the count follows the probe's own
            # UNITS table so adding a unit can never leave this stale.
            self.assertEqual(len(native_hmi_apps_probe.UNITS), 14)
            self.assertEqual(vcar.overlay().count(b"WatchdogSec=0\n"),
                             len(native_hmi_apps_probe.UNITS))

    def test_radio_start_budget_is_opt_in(self):
        """Only the RAM drop-in is packed; the shipped unit stays byte-identical.

        brs-amfmcore.service is Type=notify with no TimeoutStartSec, so the
        radio core inherits systemd's 90 s default and systemd aborted it under
        TCG (Result=timeout). Opting in adds exactly one drop-in that moves the
        start deadline; the unit file itself is never a member, no watchdog is
        armed and the HMI watchdog lane does not imply the radio change.
        """
        from unittest.mock import patch
        unit = b"nac-full/run/systemd/system/brs-amfmcore.service"
        dropin = unit + b".d/zz-tcg-radio.conf\x00"
        with patch.dict("os.environ", NAC_TCG_RADIO_BUDGET="0"):
            raw = vcar.overlay()
        self.assertNotIn(b".service.d/zz-tcg-radio.conf", raw)
        self.assertNotIn(unit + b"\x00", raw)
        with patch.dict("os.environ", {"NAC_TCG_RADIO_BUDGET": "0",
                                       "NAC_TCG_WATCHDOG": "1"}):
            raw = vcar.overlay()
        self.assertNotIn(b"brs-amfmcore.service.d/zz-tcg-radio.conf", raw)
        with patch.dict("os.environ", NAC_TCG_RADIO_BUDGET="1"):
            raw = vcar.overlay()
        self.assertEqual(raw.count(dropin), 1)
        tail = raw[raw.index(dropin):]
        self.assertIn(b"TimeoutStartSec=600s\n", tail[:512])
        self.assertNotIn(b"WatchdogSec", tail[:512])
        self.assertNotIn(b"Restart=", tail[:512])
        self.assertNotIn(b"ExecStart=", tail[:512])
        # The shipped unit is never replaced or shadowed by the overlay.
        self.assertNotIn(unit + b"\x00", raw)
        with patch.dict("os.environ", NAC_TCG_RADIO_BUDGET="yes"):
            with self.assertRaises(ValueError):
                vcar.overlay()

    def test_opt_in_only_dropins(self):
        target_d = vcar.OVERLAY / "run" / "systemd" / "system" / "nac-full-os.target.d"
        self.assertFalse(target_d.exists(), "vcar drop-in must stay opt-in only")
        self.assertTrue((vcar.OVERLAY / "vcar-target.conf").is_file())
        self.assertTrue((vcar.OVERLAY / "vcar-sensor.conf").is_file())

    def test_internet_wifi_hwcap_and_no_obc(self):
        rows = vcar.calibration("internet")
        hw = rows["ERG_OVIP_LOADING_SETUP_HWCONFIG"]
        self.assertEqual(len(hw), 3)
        self.assertEqual(hw[2] & 1, 1)
        self.assertNotIn("ERG_DUH_BTEL_OBC_000", rows)

    def test_drive_vehicle_options_not_obc_only(self):
        rows = vcar.calibration("drive")
        self.assertEqual(rows["ERG_DUI_BTEL_OBC_STT_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_BTEL_AUTO_HEADLIGHT_DIPPING_000"], b"\x01")
        self.assertNotIn("ERG_DUH_BTEL_OBC_000", rows)
        self.assertNotIn("ERG_DUD_BTEL_OBC_PERMANENTPAGE_000", rows)

    def test_internet_connectivity_capability_keys(self):
        """Applications -> Connectivity: the four real Connected Apps entries.

        INTERNET_0006SkinLogic.qml gates the Connected Applications tab and the
        Apple CarPlay / Connected Apps / MirrorLink / Android Auto buttons on
        InternetApi.features.<x>.available.  The shipped CWifiPersistenceClient
        reads one-byte capability keys for that: MirrorLink and the internet
        browser keys come from pcl-internet.txt, CarPlay and Android Auto are
        added here (both image defaults are 00, so an unprovisioned unit shows
        an empty panel).  Baidu CarLife is deliberately NOT seeded: the owner's
        real unit does not offer it.
        """
        rows = vcar.calibration("internet")
        self.assertEqual(rows["ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_EEN_BTEL_AAP_ON_OFF_000"], b"\x01")
        self.assertEqual(rows["ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000"], b"\x01")
        self.assertNotIn("ERG_OVIP_DAT_DG_CARLIFE_CFG_1", rows)
        # one-byte codes: the PCL declares room for exactly the payload
        for key in vcar.INTERNET_CONNECTIVITY_ROWS:
            self.assertEqual(len(rows[key]), 1)
        # staging reaches the packed vcar fixture .txt and .itz members
        raw = vcar.overlay()
        for key in vcar.INTERNET_CONNECTIVITY_ROWS:
            self.assertIn(key.encode(), raw)

    def test_drive_vehicle_settings_family_keys(self):
        """Drive -> Vehicle settings: real family-name PCL keys (CDriveDiagnosisServer).

        The shipped libDiagnosisService reads one byte per family slot from
        the drive app's PCL namespace; absent keys default to
        InvalidVehicleFamilyNameValues (7), leaving DRIVE_0001SkinLogic's
        settings tab empty.  Codes are the CGlobal enum values.
        """
        rows = vcar.calibration("drive")
        names = vcar.DRIVE_FAMILY_NAME_ROWS
        self.assertEqual(len(names), 4)
        for key, code in names.items():
            self.assertEqual(rows[key], bytes([code]))
            self.assertGreaterEqual(code, 1)
            self.assertLessEqual(code, 6)  # 0 None, 7 Invalid
        self.assertEqual(
            sorted(rows[key][0] for key in names),
            [1, 2, 3, 4],
        )

    def test_drive_vehicle_settings_item_keys(self):
        """Every family gets top-5 item slots with valid EFamilyItemNameValues.

        The shipped enum has 0 Void .. 50 PrivacyMode and 51
        InvalidFamilyItemNameValues as the absent-key default, so the fixture
        must never write 0 or >= 51 (those would list as an item or vanish).
        """
        rows = vcar.calibration("drive")
        items = vcar.DRIVE_FAMILY_ITEM_ROWS
        self.assertEqual(len(items), 20)
        self.assertEqual(len(set(items)), 20)
        for key, code in items.items():
            self.assertEqual(rows[key], bytes([code]))
            self.assertTrue(1 <= code <= 50, (key, code))
        # 5 slots per family, family 1..4
        per_family = {1: 0, 2: 0, 3: 0, 4: 0}
        for key in items:
            for fam in per_family:
                if f"FAMILLE__{fam}_" in key or f"FAMILLE_{fam}_" in key:
                    per_family[fam] += 1
        self.assertEqual(per_family, {1: 5, 2: 5, 3: 5, 4: 5})
        raw = vcar.overlay()
        for key in items:
            self.assertIn(key.encode(), raw)

    def test_drive_calibration_stages_every_new_key_in_rct(self):
        """The calibration rows really become RCT declarations and seed lines."""
        import tempfile
        import make_rct_fixture
        rows = vcar.calibration("drive")
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp) / "drive.itz"
            make_rct_fixture.build(table, vcar.APPS["drive"], resource_data=rows)
            import sqlite3
            con = sqlite3.connect(str(table))
            declared = {r[0] for r in con.execute("SELECT ResourceID FROM LocalDB")}
            con.close()
        for key in list(vcar.DRIVE_FAMILY_NAME_ROWS) + list(vcar.DRIVE_FAMILY_ITEM_ROWS):
            self.assertIn(key, declared)
        # the packed vcar .txt seed file carries the same rows
        raw = vcar.overlay()
        seed_name = f"nac-full/scripts/vcar/{vcar.APPS['drive']}.txt".encode()
        self.assertIn(seed_name, raw)
        idx = raw.index(seed_name)
        block = raw[idx:idx + 65536]
        for key, value in rows.items():
            line = f"{key}\t{value.hex()}\n".encode()
            self.assertIn(line, block)

    def test_drive_function_push_keys(self):
        """Drive -> Driving functions: verified push-LED PCL telecodes.

        CDriveDiagnosisServer reads one byte per push-LED parameter:
        presence/config=1 (otherwise the entry is skipped), position nonzero
        (fillLED appends only when getValue(position) != 0), and panel=0
        (PRIMARY; updatePushLedVisibility marks the entry visible only for
        Config==1 && PanelNo==0).  Existing family/item/option keys stay.
        """
        rows = vcar.calibration("drive")
        funcs = vcar.DRIVE_FUNCTION_ROWS
        self.assertGreaterEqual(len(funcs), 45)
        for key, code in funcs.items():
            self.assertEqual(rows[key], bytes([code]), key)
            self.assertIn(code, (0, 1), key)
        # presence samples and panel samples
        self.assertEqual(rows["ERG_D8T_BTEL_ATT_DG_STT_PUSH_000"], b"\x01")
        self.assertEqual(rows["ERG_DN1_BTEL_DG_STT_PUSH_PANEL_000"], b"\x00")
        self.assertEqual(rows["ERG_OVIP_D8Q_BTEL_ATT_DG_CITYPARK_PUSH_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_BTEL_ASR_PUSH_LED_000"], b"\x01")
        self.assertEqual(rows["ERG_OVIP_D8L_BTEL_ATT_DG_CAFR_PUSH_000"], b"\x01")
        # existing settings / options survive
        for key in list(vcar.DRIVE_FAMILY_NAME_ROWS) + list(vcar.DRIVE_FAMILY_ITEM_ROWS):
            self.assertIn(key, rows)
        self.assertEqual(rows["ERG_OVIP_BTEL_AUTO_HEADLIGHT_DIPPING_000"], b"\x01")
        # staged into the packed vcar drive fixture and RCT declaration
        raw = vcar.overlay()
        for key in list(funcs)[:8]:
            self.assertIn(key.encode(), raw)
        import tempfile
        import make_rct_fixture
        with tempfile.TemporaryDirectory() as tmp:
            table = Path(tmp) / "drive.itz"
            make_rct_fixture.build(table, vcar.APPS["drive"], resource_data=rows)
            import sqlite3
            con = sqlite3.connect(str(table))
            declared = {r[0] for r in con.execute("SELECT ResourceID FROM LocalDB")}
            con.close()
        for key in funcs:
            self.assertIn(key, declared)

    def test_climate_and_profile_calibration(self):
        self.assertTrue(vcar.calibration("climate"))
        self.assertTrue(vcar.calibration("settings-userprofile"))

    def test_seeded_namespaces_are_the_consumer_unit_names(self):
        """A seeded PCL namespace must be a shipped unit name minus `.service`.

        SettingsApp initialises PCL as `ovip-sys-hmi-settings` (the unit
        `ovip-sys-hmi-settings.service` minus the suffix; see
        notes/re/settings-pers-admin-2026-12-06.md §B.2/C.3). The vcar seed
        previously used `ovip-sys-hmi-settings-app`, which matches no shipped
        unit: the RCT landed in a directory (and `responsible` row) the real
        Settings process never reads, so profile-name calibration could never
        take effect while the witness -- deriving its expected apps from the
        same APPS table -- still passed it. `a05c55d2` fixed the `Before=`
        unit name; this pins the namespace side of the same invariant for all
        four seeded apps.
        """
        unit = (vcar.OVERLAY / "run/systemd/system/vcar-calibration.service"
                ).read_text()
        before = [line.split("=", 1)[1].split() for line in unit.splitlines()
                  if line.startswith("Before=")][0]
        unit_apps = {name[:-len(".service")] for name in before}
        self.assertEqual(set(vcar.APPS.values()), unit_apps)
        self.assertEqual(vcar.APPS["settings-userprofile"],
                         "ovip-sys-hmi-settings")
        members = {entry['name'] for entry in
                   vcar.stock.cpio_parse(vcar.overlay())}
        self.assertIn("nac-full/scripts/vcar/ovip-sys-hmi-settings.itz",
                      members)
        self.assertNotIn(
            "nac-full/scripts/vcar/ovip-sys-hmi-settings-app.itz", members)

    def test_drive_pulls_the_full_calibration_before_start(self):
        members = {entry["name"]: entry["body"]
                   for entry in vcar.stock.cpio_parse(vcar.overlay())}
        system = "nac-full/run/systemd/system/"
        calibration = members[system + "vcar-calibration.service"]
        drive = members[system + "ovip-sys-veh-drive-app.service.d/vcar.conf"]
        self.assertIn(b"TimeoutStartSec=600\n", calibration)
        self.assertIn(b"RemainAfterExit=yes\n", calibration)
        self.assertIn(b"Wants=vcar-calibration.service\n", drive)
        self.assertIn(b"After=vcar-calibration.service nac-mock-vehicle.service", drive)

    def test_fresh_mock_vehicle_is_packed_last(self):
        """The launcher's freshly built helper must win over the packed copy.

        rt-stock-full.cpio.gz carries a libNacMockVehicle.so that goes stale as
        soon as nac_mock_vehicle.c changes (a stale one pushes the CarInfo
        DateTime group every 2 s and floods the console). The launcher builds
        it into its own temp dir and packs it as the same member, so the later
        initramfs member overwrites the packed one.
        """
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp) / 'libNacMockVehicle.so'
            fresh.write_bytes(b'\x7fELF fresh-mock')
            raw = vcar.overlay(mock_vehicle=fresh)
        marker = b'nac-full/helpers/libNacMockVehicle.so\x00'
        self.assertEqual(raw.count(marker), 1)
        # the fresh bytes are what the member carries
        self.assertIn(b'\x7fELF fresh-mock', raw)
        # and the launcher really stages it there (no cached copy is used)
        launcher = (REPO / 'run-native-qemu.sh').read_text()
        self.assertIn('--out "$tmp/libNacMockVehicle.so"', launcher)
        self.assertIn('--out-env NAC_MOCK_VEHICLE_OUT', launcher)
        self.assertIn('build_mock_vehicle.sh', launcher)
        self.assertIn('mock_vehicle=$tmp/libNacMockVehicle.so', launcher)
        builder = (REPO / 'emulator-rt/guest-src/build_mock_vehicle.sh').read_text()
        self.assertIn('NAC_MOCK_VEHICLE_OUT', builder)

    def test_display_manager_dropin_fails_fast(self):
        """Only the display manager gets the shorter start budget.

        DispMgrDaemon skips sd_notify("READY=1") when its 8000 ms
        getSockAddress() timer expires, so the shared 3600 s start timeout held
        the wedged unit in `activating` for an hour and blocked the HMI units
        ordered after it. The overlay must carry the short budget for exactly
        that unit and the long one for the other eleven.
        """
        import native_hmi_apps_probe as probe
        from unittest.mock import patch
        with patch.dict("os.environ", NAC_TCG_WATCHDOG="1"):
            raw = vcar.overlay()
        member = b"nac-full/run/systemd/system/"
        dm = (member + b"ovip-core-ssw-display-manager.service.d/zz-tcg.conf\x00")
        self.assertEqual(raw.count(dm), 1)
        tail = raw[raw.index(dm):]
        self.assertIn(b"TimeoutStartSec=90s\n", tail[:512])
        self.assertNotIn(b"Restart=on-failure", raw)
        self.assertNotIn(b"RestartSec=", tail[:512])
        self.assertEqual(raw.count(b"TimeoutStartSec=300\n"),
                         len(probe.UNITS) - 1)

    def test_overlay_supplies_pcl_preload_without_display_base(self):
        members = {entry['name']: entry for entry in vcar.stock.cpio_parse(vcar.overlay())}
        preload = members['nac-full/helpers/libNacPclSeed.so']
        self.assertEqual(
            preload['body'],
            vcar.stock.asset_path(
                'emulator-rt/guest/libNacPclSeed.so').read_bytes())

    def test_overlay_cpio_contains_dropins_and_fixtures(self):
        raw = vcar.overlay()
        self.assertIn(b"nac-full/run/systemd/system/nac-full-os.target.d/vcar.conf", raw)
        self.assertIn(b"nac-full/run/systemd/system/nac-mock-vehicle.service.d/vcar.conf", raw)
        self.assertIn(b"nac-full/run/systemd/system/nac-broker.service.d/vcar.conf", raw)
        self.assertEqual(raw.count(b"Environment=NAC_MOCK_EXT_TEMP_RAW=121\n"), 2)
        for unit in ("vcar-audit.service", "vcar-calibration.service"):
            self.assertIn(f"nac-full/run/systemd/system/{unit}\0".encode(), raw)
        self.assertIn(b"nac-full/scripts/vcar-audit.sh\x00", raw)
        self.assertIn(b"nac-full/scripts/vcar-seed.sh", raw)
        for app in vcar.APPS.values():
            self.assertIn(f"nac-full/scripts/vcar/{app}.itz".encode(), raw)
            self.assertIn(f"nac-full/scripts/vcar/{app}.txt".encode(), raw)


if __name__ == "__main__":
    unittest.main()
