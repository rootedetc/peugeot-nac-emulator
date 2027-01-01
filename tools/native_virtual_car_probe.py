"""Pack opt-in systemd vehicle fixtures into a private stock display initrd."""
import os
import native_hmi_apps_probe
import gzip
from pathlib import Path
import tempfile

import make_rct_fixture
import stock_full_boot as stock
import vehicle_presets

OVERLAY = stock.OVERLAY
APPS = {
    "internet": "ovip-sys-conn-internet-app",
    # PCL namespaces are the shipped unit names minus ".service": SettingsApp
    # initialises as ovip-sys-hmi-settings (notes/re/settings-pers-admin-2026-12-06.md
    # §B.2/C.3), so -app would stage an RCT and PCL writes the app never reads.
    "settings-userprofile": "ovip-sys-hmi-settings",
    "climate": "ovip-sys-veh-climate",
    "drive": "ovip-sys-veh-drive-app",
}
DIAG_TELECODING_APP = "ovip-core-ssw-diag-telecoding"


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


# Drive -> Driving functions tab (DRIVE_0001SkinLogic.qml / DriveApi.driveFunctionListModel).
# The shipped CDriveDiagnosisServer reads one-byte PCL telecodes through
# readSimpleOneByteParameter() for every push-LED entry; each visible entry has
# a presence/config parameter (must be 1), a position parameter (nonzero so
# fillLED() appends it and processList() sorts it) and a panel parameter
# (PRIMARY=0 so updatePushLedVisibility() marks the function visible).  The
# parameter -> key mapping was recovered from libDiagnosisService.so and the
# getValue() call sites in DriveApplication (44.07.33.32).  Existing family /
# item / vehicle-option keys stay untouched below.
DRIVE_FUNCTION_ROWS = {
    # CityPark (EPushLEDNames 1): params 13/14/15
    "ERG_OVIP_D8Q_BTEL_ATT_DG_CITYPARK_PUSH_000": 1,
    "ERG_OVIP_DMH_BTEL_DG_CPAS_PUSH_POS_000": 1,
    "ERG_OVIP_DMH_BTEL_DG_CPAS_PUSH_PANEL_000": 0,
    # Blind spot monitoring (SAM/BSM, 12): params 16/17/18
    "ERG_D8P_BTEL_ATT_DG_SAM_PUSH_000": 1,
    "ERG_DMG_BTEL_DG_SAM_PUSH_POS_000": 1,
    "ERG_DMR_BTEL_DG_SAM_PUSH_PANEL_000": 0,
    # Stop & Start (STT, 9): params 7/8/9
    "ERG_D8T_BTEL_ATT_DG_STT_PUSH_000": 1,
    "ERG_DMQ_BTEL_DG_STT_PUSH_LED_POS_000": 1,
    "ERG_DN1_BTEL_DG_STT_PUSH_PANEL_000": 0,
    # Indirect under-pressure tyre check (DSGI/DSG, 14): params 10/11/12
    "ERG_OVIP_DRG_BTEL_INIT_DSGI_001": 1,
    "ERG_OVIP_DMI_BTEL_DG_DGSI_PUSH_POS_000": 1,
    "ERG_OVIP_DMT_BTEL_DG_DGSI_PUSH_PANEL_000": 0,
    "ERG_DNF_BTEL_DAT_DG_TYRES_PRES_000": 1,
    # Inter-vehicle time respect assistance (ARTIV/Ivtra, 19): params 22/23/24
    "ERG_OVIP_D8M_BTEL_ATT_DG_ARTIV_PUSH_000": 1,
    "ERG_OVIP_DMX_BTEL_DG_ARTIV_PUSH_POS_000": 1,
    "ERG_OVIP_DMU_BTEL_DG_ARTIV_PUSH_PANEL_000": 0,
    "ERG_OVIP_DOE_BTEL_DAT_DG_ARTIV_PUSHES_000": 1,
    # Lane keeping / unwanted crossing alert (LKA/LPC/AFIL, 7/8): params 99-101, 29-31
    "ERG_DM9_BTEL_DAT_DG_LKA_PUSH_LED_000": 1,
    "ERG_DML_BTEL_DG_LKA_PUSH_POS_000": 1,
    "ERG_DMW_BTEL_DG_LKA_PUSH_PANEL_000": 0,
    "ERG_OVIP_D8N_BTEL_ATT_DG_AFIL_PUSH_000": 1,
    "ERG_OVIP_DMK_BTEL_DG_AFIL_PUSH_POS_000": 1,
    "ERG_OVIP_DMV_BTEL_DG_AFIL_PUSH_PANEL_000": 0,
    # Parking assistance (AAS/PAS, 11): params 19/20/21
    "ERG_OVIP_DUL_BTEL_AAS_PUSH_LED_000": 1,
    "ERG_OVIP_DMM_BTEL_DG_AAS_PUSH_POS_000": 1,
    "ERG_OVIP_DMX_BTEL_DG_AAS_PUSH_PANEL_000": 0,
    # Speed regulation RLVV/RVV (10/17): params 0/1/2 (+ RVVI config 80)
    "ERG_OVIP_E09_BTEL_RVV_RVVI_PUSH_LED_000": 1,
    "ERG_OVIP_E4J_BTEL_RVV_RVVI_PUSH_LED_PO_000": 1,
    "ERG_OVIP_E4I_BTEL_RVV_RVVI_PUSH_LED_PA_000": 0,
    "ERG_DSV_BTEL_CONF_RVVI_000": 1,
    # Smart beam / automatic high beam (SBM/CAFR, 2): params 25/26/27
    "ERG_OVIP_D8L_BTEL_ATT_DG_CAFR_PUSH_000": 1,
    "ERG_OVIP_DMO_BTEL_DG_CAFR_PUSH_POS_000": 1,
    "ERG_OVIP_DMZ_BTEL_DG_CAFR_PUSH_PANEL_000": 0,
    # Space measurement / MPD push LED (SAM): params 4/5/6
    "ERG_OVIP_D8O_BTEL_ATT_DG_MPD_PUSH_POS_000": 1,
    "ERG_OVIP_DMP_BTEL_DG_MPD_PUSH_POS_000": 1,
    "ERG_OVIP_DN0_BTEL_DG_MPD_PUSH_PANEL_000": 0,
    # Check push LED (16): param 28
    "ERG_OVIP_DMB_BTEL_DAT_DG_CHECK_PUSH_000": 1,
    # Traction control / ASR (13): params 96/97/98, ASR+ config 105
    "ERG_OVIP_BTEL_ASR_PUSH_LED_000": 1,
    "ERG_OVIP_BTEL_ASR_PUSH_LED_POS_000": 1,
    "ERG_OVIP_BTEL_ASR_PUSH_LED_PANEL_000": 0,
    "ERG_DNJ_BTEL_DAT_DG_DRIVE_ASRPLUS_000": 1,
    # VisioPark camera (PVC/AVP/VP, 3/4): params 71/72/73 + menu/type gates
    "ERG_OVIP_PVC_PUSH": 1,
    "ERG_OVIP_PVC_PUSH_POS": 1,
    "ERG_OVIP_PVC_PUSH_PANEL": 0,
    "ERG_OVIP_PVC_MENU": 1,
    "ERG_OVIP_PVC_TYPE": 1,
    # Night vision (NV, 5): params 122/123/124
    "ERG_OVIP_EO9_BTEL_NV_PUSH_LED_000_1": 1,
    "ERG_OVIP_EO8_BTEL_NV_PUSH_LED_PANEL_000_1": 0,
    "ERG_OVIP_EON_BTEL_NV_PUSH_LED_POS_000_1": 1,
    # Forward collision warning (FCW, 18): params 112/113/114 (PN=panel, PO=pos)
    "ERG_OVIP_IDVR_FCW_PUSH_LED": 1,
    "ERG_OVIP_IDVR_FCW_PUSH_LED_PN": 0,
    "ERG_OVIP_IDVR_FCW_PUSH_LED_PO": 1,
    # Lane departure warning (LDW, 6): params 115/116/117 (PN=panel, PO=pos)
    "ERG_OVIP_IDVR_LDW_PUSH_LED": 1,
    "ERG_OVIP_IDVR_LDW_PUSH_LED_PN": 0,
    "ERG_OVIP_IDVR_LDW_PUSH_LED_PO": 1,
}

# Climate calibration (ovip-sys-veh-climate). Verified against Wave 4
# 44.07.33.32 libClimateApplicationGroupPlugin.so ClimateGroup::calculateScreenType():
#   ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001 = 3 (RFTA: automatic regulated temp)
#   ERG_OVIP_BTEL_ATT_DG_TYPE_MIX_000      = 0 (1-zone) | 1 (2-zone)
#   ERG_OVIP_DBH_BTEL_ATT_DG_TYPE_DIST_000 = 0 (monozone distribution)
#   -> groupType 2 (RFTA_Monozone) for 1-zone, 0 (RFTA_BizoneTemp_MonozoneDist) for 2-zone.
# Both render numeric temperatures on the WHD left/right sidebars + bottom-right
# AUTO/fan/airflow/A/C/recirc indicators instead of the manual RF_Monozone slider.
CLIMATE_COMMON_ROWS = {
    "ERG_OVIP_DG5_BTEL_CLIM_ACTIVATION_000": 1,
    "ERG_OVIP_DBD_BTEL_ATT_DG_TYPE_CLIM_001": 3,
    "ERG_OVIP_DBH_BTEL_ATT_DG_TYPE_DIST_000": 0,
    "ERG_OVIP_DFV_BTEL_TEMP_ADJUST_000": 1,
    "ERG_OVIP_D8W_BTEL_ATT_DG_PRES_RECYCL_000": 1,
    "ERG_OVIP_E85_BTEL_CLIM_STATUSLINE_000": 1,
    "ERG_OVIP_DFY_BTEL_CLIM_AUTO_000": 1,
    "ERG_OVIP_DFW_BTEL_AIRFLOW_DIR_ADJUST_000": 1,
    "ERG_OVIP_DFZ_BTEL_AIRFLOW_BY_INC_000": 1,
    "ERG_OVIP_DFQ_BTEL_AIRFLOW_BY_LEVEL_000": 1,
    "ERG_OVIP_E8M_BTEL_CLIM_OFF_BUTTON_000": 1,
    "ERG_OVIP_D9Y_BTEL_ATT_DG_PRES_TYPAGE_000": 1,
    "ERG_OVIP_DBI_BTEL_ATT_DG_PRES_AC_MAX_000": 1,
}


def climate_zones(env=None):
    """Return configured climate zone count (1 = mono-zone default, 2 = bi-zone)."""
    env = os.environ if env is None else env
    raw = str(env.get("NAC_CLIMATE_ZONES", "1")).strip() or "1"
    if raw not in ("1", "2"):
        raise ValueError(f"NAC_CLIMATE_ZONES must be 1 or 2 (got {raw!r})")
    return int(raw)


def engineering_mode(env=None):
    """Return whether engineering mode (PCL key + fast semapplication boot) is enabled."""
    env = os.environ if env is None else env
    raw = str(env.get("NAC_ENGINEERING_MODE", "0")).strip() or "0"
    if raw not in ("0", "1"):
        raise ValueError(f"NAC_ENGINEERING_MODE must be 0 or 1 (got {raw!r})")
    return raw == "1"


def car_preset_rows(env=None):
    """Resolve ``NAC_CAR_PRESET`` + ``NAC_ENGINEERING_MODE`` into ``{pcl_key: bytes}``."""
    env = os.environ if env is None else env
    spec = str(env.get("NAC_CAR_PRESET", "")).strip()
    eng = engineering_mode(env)
    return vehicle_presets.resolve_coding(spec or "dump", engineering_mode=eng)


def calibration(name, zones=None, env=None):
    env = os.environ if env is None else env
    source = stock.asset_path(f"emulator-rt/guest/assets/pcl-{name}.txt")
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
    if name == "climate":
        z = climate_zones(env) if zones is None else int(zones)
        if z not in (1, 2):
            raise ValueError(f"climate zones must be 1 or 2 (got {z!r})")
        for key, value in CLIMATE_COMMON_ROWS.items():
            rows[key] = bytes([value])
        rows["ERG_OVIP_BTEL_ATT_DG_TYPE_MIX_000"] = bytes([0 if z == 1 else 1])
        rows["ERG_OVIP_DBE_BTEL_ATT_DG_PRES_MONO_000"] = bytes([0 if z == 1 else 1])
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
        for key, value in DRIVE_FUNCTION_ROWS.items():
            rows[key] = bytes([value])
        # Apply brand/powertrain overrides when NAC_CAR_PRESET is configured.
        preset = car_preset_rows(env)
        for key, value in preset.items():
            if key != vehicle_presets.KEY_ENGINEERING_MODE:
                rows[key] = value
    return rows


def overlay(statusline=None, mock_vehicle=None, env=None):
    env = os.environ if env is None else env
    builder = stock.Builder()
    native_hmi_apps_probe.pack(builder, env)
    for unit, name in (("nac-full-os.target", "target"),
                       ("nac-mock-vehicle.service", "sensor")):
        builder.add_file(f"nac-full/run/systemd/system/{unit}.d/vcar.conf",
                         (OVERLAY / f"vcar-{name}.conf").read_bytes())
    builder.add_file(
        "nac-full/run/systemd/system/ovip-sys-veh-drive-app.service.d/vcar.conf",
        b"[Unit]\nWants=vcar-calibration.service\n"
        b"After=vcar-calibration.service nac-mock-vehicle.service "
        b"wayland.service ovip-sys-hmi-uifwksurfacemanager.service "
        b"ovip-sys-hmi-uifwkmasterprocess.service\n",
    )
    builder.add_file(
        "nac-full/run/systemd/system/ovip-sys-veh-climate.service.d/vcar.conf",
        b"[Unit]\nWants=vcar-calibration.service\n"
        b"After=vcar-calibration.service nac-mock-vehicle.service "
        b"wayland.service ovip-sys-hmi-uifwksurfacemanager.service "
        b"ovip-sys-hmi-uifwkmasterprocess.service\n",
    )
    zones = climate_zones(env)
    builder.add_file(
        "nac-full/run/systemd/system/nac-mock-vehicle.service.d/zz-climate.conf",
        f"[Service]\nEnvironment=NAC_CLIMATE_ZONES={zones}\n".encode(),
    )
    # The stock initrd is prebuilt, so host observation flags need a RAM drop-in.
    observe = env.get("NAC_MOCK_VEHICLE_OBSERVE")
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
    # Calibration also runs on the minimal base, which has no display payload.
    builder.add_file("nac-full/helpers/libNacPclSeed.so",
                     stock.asset_path("emulator-rt/guest/libNacPclSeed.so").read_bytes(),
                     0o755)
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
    eng = engineering_mode(env)
    if eng:
        builder.add_file("nac-full/with-eng-menu", b"1\n")
        builder.add_file(
            "nac-full/run/systemd/system/ovip-core-ssw-semdaemon.service.d/90-nac-engmenu.conf",
            b"[Unit]\nWants=ovip-sys-spy-semapplication.path\n"
            b"After=ovip-sys-spy-semapplication.path\n",
        )
        builder.add_file(
            "nac-full/run/systemd/system/ovip-sys-spy-semapplication.service.d/90-nac-engmenu.conf",
            b"[Unit]\nAfter=wayland.service ovip-sys-hmi-uifwkmasterprocess.service\n",
        )
    preset_rows = car_preset_rows(env)
    if preset_rows:
        builder.add_file(
            "nac-full/run/systemd/system/vcar-calibration.service.d/zz-diag-telecoding.conf",
            f"[Unit]\nBefore={DIAG_TELECODING_APP}.service\n".encode(),
        )
    with tempfile.TemporaryDirectory() as tmp:
        for name, app in APPS.items():
            rows = calibration(name, env=env)
            table = Path(tmp) / f"{app}.itz"
            make_rct_fixture.build(table, app, resource_data=rows)
            base = f"nac-full/scripts/vcar/{app}"
            builder.add_file(base + ".itz", table.read_bytes())
            builder.add_file(base + ".txt", "".join(
                f"{key}\t{value.hex()}\n" for key, value in rows.items()).encode())
        if preset_rows:
            table = Path(tmp) / f"{DIAG_TELECODING_APP}.itz"
            make_rct_fixture.build(table, DIAG_TELECODING_APP, resource_data=preset_rows)
            base = f"nac-full/scripts/vcar/{DIAG_TELECODING_APP}"
            builder.add_file(base + ".itz", table.read_bytes())
            builder.add_file(base + ".txt", "".join(
                f"{key}\t{value.hex()}\n" for key, value in preset_rows.items()).encode())
    return builder.finish()


def build_overlay_file(out, helper=None, mock_vehicle=None, env=None):
    """Build/cache the vcar overlay cpio.gz at `out`."""
    import overlay_cache
    env = os.environ if env is None else env
    out = Path(out)
    helper = Path(helper) if helper is not None else None
    mock_vehicle = Path(mock_vehicle) if mock_vehicle is not None else None
    material = [
        "code=" + overlay_cache.fingerprint_file(Path(__file__)),
        "hmi_apps_probe=" + overlay_cache.fingerprint_file(
            Path(native_hmi_apps_probe.__file__)),
        "make_rct_fixture=" + overlay_cache.fingerprint_file(
            Path(make_rct_fixture.__file__)),
        "vehicle_presets=" + overlay_cache.fingerprint_file(
            Path(vehicle_presets.__file__)),
        "stock_full_boot=" + overlay_cache.fingerprint_file(
            Path(stock.__file__)),
        "overlay_tree=" + overlay_cache.tree_fingerprint(OVERLAY),
    ]
    for name in APPS:
        material.append(
            f"pcl_{name}=" + overlay_cache.fingerprint_file(
                stock.asset_path(f"emulator-rt/guest/assets/pcl-{name}.txt"),
                required=False))
    material.append("pcl_seed=" + overlay_cache.fingerprint_file(
        stock.asset_path("emulator-rt/guest/libNacPclSeed.so"),
        required=False))
    for key in ("NAC_MOCK_VEHICLE_OBSERVE", "NAC_CLIMATE_ZONES", "NAC_TCG_WATCHDOG",
                "NAC_HMI_DIAG", "NAC_TCG_WAYLAND_GRACE",
                "NAC_TCG_RADIO_BUDGET", "NAC_NATIVE_VUC_SYNC",
                "NAC_CAR_PRESET", "NAC_ENGINEERING_MODE"):
        material.append(f"env {key}=" + str(env.get(key, "<unset>")))
    for label, path in (("statusline", helper),
                        ("mock_vehicle", mock_vehicle)):
        if path is None:
            material.append(f"{label}=none")
        else:
            material.append(f"{label}=" + overlay_cache.fingerprint_file(path))
    material.append("codec=gzip-mtime0-default")
    overlay_cache.cached_bytes(
        "vcar-overlay", material, out,
        lambda: gzip.compress(overlay(helper, mock_vehicle, env=env), mtime=0),
        mode=0o644)


if __name__ == "__main__":
    import sys
    if len(sys.argv) in (3, 4, 5) and sys.argv[1] == "--overlay-out":
        out = Path(sys.argv[2])
        helper = Path(sys.argv[3]) if len(sys.argv) >= 4 else None
        mock_vehicle = Path(sys.argv[4]) if len(sys.argv) == 5 else None
        build_overlay_file(out, helper, mock_vehicle)
    else:
        path = stock.build_image(True)
        with path.open("ab") as archive:
            archive.write(gzip.compress(overlay(), mtime=0))
        print("NAC_STOCK_INITRD=" + str(path))
