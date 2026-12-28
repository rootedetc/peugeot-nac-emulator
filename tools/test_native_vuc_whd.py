"""Offline checks for the unmodified stock Pixel_hd members."""
import io
import tarfile
import os
from pathlib import Path
import unittest

from native_vuc_whd import ARCHIVE, BUNDLED, carousel_members


class WhdAssets(unittest.TestCase):
    def test_shipping_archive(self):
        root = Path(os.environ.get("NAC_ASSETS", Path.home() / "Documents/peugeot"))
        if not (root / ARCHIVE).is_file():
            self.skipTest("W4 HD archive unavailable")
        (path, data, mode), = carousel_members(root)
        self.assertEqual((path, mode), ("nac-full/scripts/whd-ambiance.tar", 0o644))
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            images = {m.name: archive.extractfile(m).read() for m in archive if m.isfile()}
            self.assertEqual(len(images), len(archive.getmembers()))
        self.assertIn("trameAbiance_MenuGeneral.png", images)
        self.assertIn("FOND_trame_whd.png", images)
        track = "FOND_SLIDER_Z5_CLIMATE.png"
        bundled = Path(__file__).resolve().parents[1] / "emulator-rt/guest/assets/pixel-whd"
        self.assertEqual(images[track], (bundled / track).read_bytes())
        self.assertIn("PICTOS_tactile/0917_Notification_Tiny_vert.png", images)
        self.assertIn("PICTOS_click/0917_Notification_Tiny.png", images)
        for app in ("Media", "Phone", "Nav", "Apps", "Climate", "Drive"):
            data = images[f"PP_secondary/COMMON_{app}.png"]
            self.assertTrue(data.startswith(b"\x89PNG"))
            self.assertNotEqual(data, images[f"PP_secondary/COMMON_{app}_click.png"])

    def test_bundled_fallback_when_archive_is_absent(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            (path, data, mode), = carousel_members(Path(tmp))
            self.assertEqual((path, mode),
                             ("nac-full/scripts/whd-ambiance.tar", 0o644))
            with tarfile.open(fileobj=io.BytesIO(data)) as archive:
                images = {m.name: archive.extractfile(m).read()
                          for m in archive if m.isfile()}
            self.assertEqual(
                images["trameAbiance_MenuGeneral.png"],
                (BUNDLED / "pixel-ambiance/FOND_Utilitaires.png").read_bytes())
            for app in ("Media", "Nav", "Climate", "Settings", "Phone",
                        "Apps", "Drive", "androidAuto", "carplay"):
                self.assertEqual(
                    images[f"PP_secondary/COMMON_{app}.png"],
                    (BUNDLED / f"pixel-ambiance/COMMON_{app}.png").read_bytes())
                self.assertEqual(
                    images[f"PP_secondary/COMMON_{app}_click.png"],
                    (BUNDLED / f"pixel-ambiance/COMMON_{app}_click.png").read_bytes())
                # The unavailable disabled variant is never fabricated.
                self.assertNotIn(f"PP_secondary/COMMON_{app}_disable.png", images)
            for name, png in images.items():
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"), name)

    def test_overlay_is_opt_in(self):
        import gzip
        import tempfile
        from unittest.mock import patch
        import build_gal_shim_overlay as overlay
        from stock_full_boot import cpio_parse

        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "libGAL.so"
            lib.write_bytes(b"fixture")
            (Path(tmp) / "base").write_bytes(b"base fixture")
            out = Path(tmp) / "overlay.gz"
            def build(sync, late, retry="0"):
                with patch.dict(os.environ, NAC_NATIVE_VUC_SYNC=sync,
                                NAC_VUC_LATE_HOME=late, NAC_STOCK_HOME_RETRY=retry), \
                     patch.object(overlay, "load_mask_text", return_value=("wayland.service\n", "base")), \
                     patch("native_vuc_whd.carousel_members", return_value=[]):
                    overlay.build_overlay_cpio("shim", Path(tmp) / "base", lib, out)
                    return {r["name"]: r["body"] for r in cpio_parse(gzip.decompress(out.read_bytes()))}

            default = build("0", "0")
            self.assertEqual(default, build("0", "1"))
            service = "nac-full/run/systemd/system/nac-report.service.d/zz-vuc-home.conf"
            self.assertNotIn(service, build("1", "0"))
            self.assertIn(b"stock-home.sh late", build("1", "1")[service])
            with self.assertRaises(SystemExit):
                build("1", "1", "1")
