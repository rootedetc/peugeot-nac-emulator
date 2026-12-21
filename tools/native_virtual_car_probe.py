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
    if name == "drive":
        # Vehicle Options (Start&Stop + auto headlight dipping), not OBC-only.
        rows.setdefault("ERG_DUI_BTEL_OBC_STT_000", bytes([1]))
        rows["ERG_OVIP_BTEL_AUTO_HEADLIGHT_DIPPING_000"] = bytes([1])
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
    # Calibration also runs on the minimal base, which has no display payload.
    builder.add_file("nac-full/helpers/libNacPclSeed.so",
                     (OVERLAY.parent / "libNacPclSeed.so").read_bytes(), 0o755)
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
