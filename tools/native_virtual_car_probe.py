"""Pack opt-in systemd vehicle fixtures into a private stock display initrd."""
import os
import native_hmi_apps_probe
import gzip
from pathlib import Path
import tempfile

import make_rct_fixture
import stock_full_boot as stock

OVERLAY = stock.OVERLAY
APPS = {
    "internet": "ovip-sys-conn-internet-app",
    "settings-userprofile": "ovip-sys-hmi-settings-app",
    "climate": "ovip-sys-veh-climate",
    "drive": "ovip-sys-veh-drive-app",
}


# Applications -> Connectivity (INTERNET_0006SkinLogic.qml) gates the Connected
# Applications tab and its buttons on InternetApi.features.<x>.available. The
# shipped CWifiPersistenceClient reads these one-byte capability keys from the
# internet app's PCL namespace; MirrorLink
# (ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000), the internet browser
# (ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000) and the web portal
# (ERG_OVIP_EHT_BTEL_CONF_WEB_PORTAL_001) already come from pcl-internet.txt.
INTERNET_CONNECTIVITY_ROWS = {
    # CWifiPersistenceClient::readCarPlayState -> Apple CarPlay
    "ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000": b"\x01",
    # CWifiPersistenceClient::readAndroidAutoAppState -> Android Auto
    "ERG_OVIP_EEN_BTEL_AAP_ON_OFF_000": b"\x01",
}

# Drive -> Vehicle settings (DRIVE_0001SkinLogic.qml tab 2). The shipped
# CDriveDiagnosisServer (libDiagnosisService.so) reads a one-byte
# CGlobal::EVehicleFamilyNameValues code per family slot; an absent key leaves
# InvalidVehicleFamilyNameValues = 7, so an unprovisioned unit lists no
# families at all.
DRIVE_FAMILY_NAME_ROWS = {
    "ERG_OVIP_DRU_BTEL_FAMILY_NAME_1_000": 1,   # DrivingAssistance
    "ERG_OVIP_DRV_BTEL_FAMILY_NAME_2_000": 2,   # VehicleAccess
    "ERG_DRW_BTEL_FAMILY_NAME_3_000": 3,        # Lighting
    "ERG_DRX_BTEL_FAMILY_NAME_4_000": 4,        # DrivingLights
}

# The item slots inside each family (top 5 of 10): one-byte
# CGlobal::EFamilyItemNameValues codes (absent key leaves
# InvalidFamilyItemNameValues = 51). Family order matches
# DRIVE_FAMILY_NAME_ROWS.
DRIVE_FAMILY_ITEM_ROWS = {
    # Family 1 - DrivingAssistance
    "ERG_DSA_BTEL_NOM_ITEM1_FAMILLE__1_000": 11,        # ParkingAidSystem
    "ERG_OVIP_DSB_BTEL_NOM_ITEM2_FAMILLE__1_000": 14,   # BlindSpotMonitoring
    "ERG_DSC_BTEL_NOM_ITEM3_FAMILLE__1_000": 28,        # DriverAlertAssist
    "ERG_OVIP_DY3_BTEL_NOM_ITEM4_FAMILLE__1_001": 48,   # AutoBrake
    "ERG_OVIP_DZ6_BTEL_NOM_ITEM5_FAMILLE_1_000": 24,    # SpeedAdvisor
    # Family 2 - VehicleAccess
    "ERG_DS9_BTEL_NOM_ITEM1_FAMILLE__2_000": 2,         # AutoElectricParkingBrake
    "ERG_DS8_BTEL_NOM_ITEM2_FAMILLE__2_000": 35,        # AutoFoldingMirrors
    "ERG_DS7_BTEL_NOM_ITEM3_FAMILLE__2_000": 38,        # HandsFreePassSystem
    "ERG_DS6_BTEL_NOM_ITEM4_FAMILLE__2_000": 26,        # BusyArmsAccess
    "ERG_OVIP_DZ0_BTEL_NOM_ITEM5_FAMILLE_2_000": 27,    # BusyArmsAccessAutolocking
    # Family 3 - Lighting
    "ERG_DS2_BTEL_NOM_ITEM1_FAMILLE__3_000": 12,        # AutoLights
    "ERG_DS3_BTEL_NOM_ITEM2_FAMILLE__3_000": 5,         # Daylight
    "ERG_DS4_BTEL_NOM_ITEM3_FAMILLE__3_000": 10,        # HighwayLighting
    "ERG_DS5_BTEL_NOM_ITEM4_FAMILLE__3_000": 1,         # AdaptiveLighting
    "ERG_OVIP_DZ7_BTEL_NOM_ITEM5_FAMILLE_3_000": 30,    # SmartBeam
    # Family 4 - DrivingLights
    "ERG_DS1_BTEL_NOM_ITEM1_FAMILLE__4_000": 3,         # FollowMeHome
    "ERG_DS0_BTEL_NOM_ITEM2_FAMILLE__4_000": 15,        # ReleaseLighting
    "ERG_DRZ_BTEL_NOM_ITEM3_FAMILLE__4_000": 4,         # AmbienceLighting
    "ERG_DRY_BTEL_NOM_ITEM4_FAMILLE__4_000": 36,        # AdaptiveRearlightsystm
    "ERG_OVIP_DYN_BTEL_NOM_ITEM5_FAMILLE_4_000": 25,    # RadiatorGrillLighting
}


def calibration(name):
    source = OVERLAY.parent / "assets" / f"pcl-{name}.txt"
    rows = {}
    for line in source.read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            key, value = line.split()
            if name == "drive" and key in (
                "ERG_DUH_BTEL_OBC_000",
                "ERG_DUD_BTEL_OBC_PERMANENTPAGE_000",
            ):
                continue
            if name != "drive" and "BTEL_OBC" in key:
                continue
            rows[key] = bytes.fromhex(value)
    if name == "internet":
        # Synthetic minimal capability field, not a dump of vehicle coding.
        rows["ERG_OVIP_LOADING_SETUP_HWCONFIG"] = bytes([0, 0, 1])
        rows.update(INTERNET_CONNECTIVITY_ROWS)
    if name == "drive":
        # Vehicle Options (Start&Stop + auto headlight dipping), not OBC-only.
        rows.setdefault("ERG_DUI_BTEL_OBC_STT_000", bytes([1]))
        rows["ERG_OVIP_BTEL_AUTO_HEADLIGHT_DIPPING_000"] = bytes([1])
        for key, value in DRIVE_FAMILY_NAME_ROWS.items():
            rows[key] = bytes([value])
        for key, value in DRIVE_FAMILY_ITEM_ROWS.items():
            rows[key] = bytes([value])
    return rows


def overlay(statusline=None, mock_vehicle=None):
    builder = stock.Builder()
    native_hmi_apps_probe.pack(builder, os.environ)
    for unit, name in (("nac-full-os.target", "target"),
                       ("nac-mock-vehicle.service", "sensor")):
        builder.add_file(f"nac-full/run/systemd/system/{unit}.d/vcar.conf",
                         (OVERLAY / f"vcar-{name}.conf").read_bytes())
    # The stock initrd is prebuilt, so host observation flags need a RAM drop-in.
    observe = os.environ.get("NAC_MOCK_VEHICLE_OBSERVE")
    if observe is not None:
        if observe not in ("0", "1"):
            raise ValueError("NAC_MOCK_VEHICLE_OBSERVE must be 0 or 1")
        builder.add_file("nac-full/run/systemd/system/nac-mock-vehicle.service.d/zz-observe.conf",
                         f"[Service]\nEnvironment=NAC_MOCK_VEHICLE_OBSERVE={observe}\n".encode())
    # The broker writes SettingsSharedMemory in tenths of a degree. Give
    # it the same BSI input as the mock sensor without changing other units.
    sensor, = (line for line in (OVERLAY / "vcar-sensor.conf").read_text().splitlines()
               if line.startswith("Environment=NAC_MOCK_EXT_TEMP_RAW="))
    builder.add_file("nac-full/run/systemd/system/nac-broker.service.d/vcar.conf",
                     f"[Service]\n{sensor}\n".encode())
    builder.add_file("nac-full/run/systemd/system/vcar-audit.service",
                     (OVERLAY / "run/systemd/system/vcar-audit.service").read_bytes())
    builder.add_file("nac-full/run/systemd/system/vcar-calibration.service",
                     (OVERLAY / "run/systemd/system/vcar-calibration.service").read_bytes())
    builder.add_file("nac-full/scripts/vcar-audit.sh",
                     (OVERLAY / "scripts/vcar-audit.sh").read_bytes(), 0o755)
    builder.add_file("nac-full/scripts/vcar-seed.sh",
                     (OVERLAY / "scripts/vcar-seed.sh").read_bytes(), 0o755)
    if statusline is not None:
        builder.add_file("nac-full/helpers/libNacStatuslineShm.so",
                         statusline.read_bytes(), 0o755)
    if mock_vehicle is not None:
        # Freshly built by build_mock_vehicle.sh in the launcher's temp dir.
        # Appended after rt-stock-full.cpio.gz, so this member wins over the
        # copy baked into that image and the guest never boots a stale mock
        # (the 2 s -> 45 s DateTime pacing lives in this binary).
        builder.add_file("nac-full/helpers/libNacMockVehicle.so",
                         mock_vehicle.read_bytes(), 0o755)
    with tempfile.TemporaryDirectory() as tmp:
        for name, app in APPS.items():
            rows = calibration(name)
            table = Path(tmp) / f"{app}.itz"
            make_rct_fixture.build(table, app, resource_data=rows)
            base = f"nac-full/scripts/vcar/{app}"
            builder.add_file(base + ".itz", table.read_bytes())
            builder.add_file(base + ".txt", "".join(
                f"{key}\t{value.hex()}\n" for key, value in rows.items()).encode())
    return builder.finish()


if __name__ == "__main__":
    import sys
    if len(sys.argv) in (3, 4, 5) and sys.argv[1] == "--overlay-out":
        out = Path(sys.argv[2])
        helper = Path(sys.argv[3]) if len(sys.argv) >= 4 else None
        mock_vehicle = Path(sys.argv[4]) if len(sys.argv) == 5 else None
        out.write_bytes(gzip.compress(overlay(helper, mock_vehicle), mtime=0))
    else:
        path = stock.build_image(True)
        with path.open("ab") as archive:
            archive.write(gzip.compress(overlay(), mtime=0))
        print("NAC_STOCK_INITRD=" + str(path))
