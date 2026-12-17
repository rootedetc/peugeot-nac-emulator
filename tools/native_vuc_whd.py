"""Read the W4 Pixel HD carousel PNGs into the ephemeral stock overlay."""
from pathlib import Path
import tarfile

ARCHIVE = Path("firmware/w4-44.07.33.32/extract/SWL/001315031692686757/Firmware/AUTO/Universes/ui-pixel-hd.tar.gz")
PREFIX = "./media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/ambiance_1/"


def carousel_members(root):
    names = {f"PP_secondary/COMMON_{app}{suffix}.png"
             for app in ("Apps", "Phone", "Climate", "Drive", "Media", "Settings",
                         "Nav", "androidAuto", "carplay")
             for suffix in ("", "_click", "_disable")}
    names.add("trameAbiance_MenuGeneral.png")
    links = {"trameAbiance_MenuGeneral.png": "common_util/FOND_Utilitaires.png",
             "PP_secondary/COMMON_androidAuto_click.png": "PP_secondary/AndroidAuto_click.png"}
    files = {}
    wanted = {PREFIX + name for name in names | set(links.values())}
    with tarfile.open(Path(root) / ARCHIVE, "r|gz") as archive:
        for member in archive:
            if member.name not in wanted:
                continue
            name = member.name[len(PREFIX):]
            if member.islnk() and name in links and member.linkname == PREFIX + links[name]:
                continue
            if not member.isfile() or not 0 < member.size <= 4 * 1024 * 1024:
                raise ValueError(f"Unexpected WHD asset {name}")
            data = archive.extractfile(member).read()
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                raise ValueError(f"Invalid PNG {name}")
            files[name] = data
    for name in sorted(names):
        data = files[name] if name in files else files[links[name]]
        yield "nac-full/scripts/whd-" + Path(name).name, data, 0o644
