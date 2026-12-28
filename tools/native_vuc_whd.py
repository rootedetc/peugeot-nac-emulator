"""Read the W4 Pixel HD carousel PNGs into the ephemeral stock overlay.

When the 414 MB W4 `ui-pixel-hd.tar.gz` archive is present it is the source
(only the referenced Pixel_hd ambiance PNGs are repacked, as before). A
staged-bundle checkout without that archive falls back to the repository's
original bundled Pixel artwork (`emulator-rt/guest/assets/pixel-ambiance` and
`pixel-whd`) so the VUC-synced lane can still stage real stock art instead of
failing before boot. No artwork bytes are fabricated: the bundled PNGs are the
same stock images; only the unavailable `_disable` variants are omitted.
"""
from pathlib import Path
import io
import sys
import tarfile

import firmware_assets

ARCHIVE = Path("firmware/w4-44.07.33.32/extract/SWL/001315031692686757/Firmware/AUTO/Universes/ui-pixel-hd.tar.gz")
PREFIX = "./media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1/"
BUNDLED = firmware_assets.require("emulator-rt/guest/assets")
WHITE = ("Apps", "Phone", "Climate", "Drive", "Media", "Settings", "Nav",
         "androidAuto", "carplay")


def _tar_bytes(files):
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode="w", format=tarfile.USTAR_FORMAT) as out:
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            out.addfile(info, io.BytesIO(data))
    return payload.getvalue()


def _bundled_artwork():
    """Original bundled Pixel ambiance icons + Pixel HD sidebar art fallback."""
    ambiance = BUNDLED / "pixel-ambiance"
    whd = BUNDLED / "pixel-whd"
    files = {}
    trame = ambiance / "FOND_Utilitaires.png"
    if trame.is_file():
        # In the W4 archive trameAbiance_MenuGeneral.png is a hardlink to
        # ambiance_1/common_util/FOND_Utilitaires.png.
        files["trameAbiance_MenuGeneral.png"] = trame.read_bytes()
    for app in ("Apps", "Phone", "Climate", "Drive", "Media", "Settings",
                "Nav", "androidAuto", "carplay"):
        for suffix in ("", "_click"):
            source = ambiance / f"COMMON_{app}{suffix}.png"
            if source.is_file():
                files[f"PP_secondary/COMMON_{app}{suffix}.png"] = source.read_bytes()
    if not files:
        raise ValueError(f"bundled Pixel artwork missing under {BUNDLED}")
    return files


def carousel_members(root):
    names = {f"PP_secondary/COMMON_{app}{suffix}.png"
             for app in WHITE
             for suffix in ("", "_click", "_disable")}
    names.add("trameAbiance_MenuGeneral.png")
    archive_path = Path(root) / ARCHIVE
    if not archive_path.is_file():
        files = _bundled_artwork()
        for name, data in files.items():
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(f"Invalid bundled PNG {name}")
        print(f"NAC_WHD_SOURCE mode=bundled files={len(files)} "
              f"archive={archive_path} missing=1", file=sys.stderr)
        yield "nac-full/scripts/whd-ambiance.tar", _tar_bytes(files), 0o644
        return
    print(f"NAC_WHD_SOURCE mode=w4-archive archive={archive_path}",
          file=sys.stderr)
    files, links = {}, {}
    total = 0
    with tarfile.open(archive_path, "r|gz") as archive:
        for member in archive:
            if not member.name.startswith(PREFIX) or not member.name.endswith(".png"):
                continue
            name = member.name[len(PREFIX):]
            if any(part in ("", ".", "..") for part in name.split("/")) or name in files or name in links:
                raise ValueError(f"Unexpected WHD path {name}")
            if member.islnk() and member.linkname.startswith(PREFIX):
                links[name] = member.linkname[len(PREFIX):]
                continue
            total += member.size
            if not member.isfile() or not 0 < member.size <= 4 * 1024 * 1024 or total > 32 * 1024 * 1024:
                raise ValueError(f"Unexpected WHD asset {name}")
            data = archive.extractfile(member).read()
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(f"Invalid PNG {name}")
            files[name] = data
    # Repack only validated PNG data. Never extract archive links on the guest.
    for name, target in links.items():
        files[name] = files[target]
    if not names.issubset(files):
        raise ValueError("Incomplete stock carousel")
    yield "nac-full/scripts/whd-ambiance.tar", _tar_bytes(files), 0o644
