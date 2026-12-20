"""Read the W4 Pixel HD carousel PNGs into the ephemeral stock overlay."""
from pathlib import Path
import tarfile
import io

ARCHIVE = Path("firmware/w4-44.07.33.32/extract/SWL/001315031692686757/Firmware/AUTO/Universes/ui-pixel-hd.tar.gz")
PREFIX = "./media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1/"


def carousel_members(root):
    names = {f"PP_secondary/COMMON_{app}{suffix}.png"
             for app in ("Apps", "Phone", "Climate", "Drive", "Media", "Settings",
                         "Nav", "androidAuto", "carplay")
             for suffix in ("", "_click", "_disable")}
    names.add("trameAbiance_MenuGeneral.png")
    files, links = {}, {}
    total = 0
    with tarfile.open(Path(root) / ARCHIVE, "r|gz") as archive:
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
    payload = io.BytesIO()
    with tarfile.open(fileobj=payload, mode="w", format=tarfile.USTAR_FORMAT) as out:
        for name, data in sorted(files.items()):
            info = tarfile.TarInfo(name)
            info.size = len(data)
            out.addfile(info, io.BytesIO(data))
    yield "nac-full/scripts/whd-ambiance.tar", payload.getvalue(), 0o644
