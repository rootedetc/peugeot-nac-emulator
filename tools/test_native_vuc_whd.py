"""Offline checks for the unmodified stock Pixel_hd members."""
import os
from pathlib import Path
import unittest

from native_vuc_whd import ARCHIVE, carousel_members


class WhdAssets(unittest.TestCase):
    def test_shipping_archive(self):
        root = Path(os.environ.get("NAC_ASSETS", Path.home() / "Documents/peugeot"))
        if not (root / ARCHIVE).is_file():
            self.skipTest("W4 HD archive unavailable")
        members = list(carousel_members(root))
        self.assertEqual(len(members), 28)
        images = {Path(path).name: data for path, data, mode in members
                  if mode == 0o644 and Path(path).parent == Path("nac-full/scripts")}
        self.assertEqual(len(images), 28)
        self.assertIn("whd-trameAbiance_MenuGeneral.png", images)
        for app in ("Media", "Phone", "Nav", "Apps", "Climate", "Drive"):
            data = images[f"whd-COMMON_{app}.png"]
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertNotEqual(data, images[f"whd-COMMON_{app}_click.png"])

    def test_overlay_is_opt_in(self):
        import gzip
        import tempfile
        from unittest.mock import patch
        import build_gal_shim_overlay as overlay
        from stock_full_boot import cpio_parse

        with tempfile.TemporaryDirectory() as tmp:
            lib = Path(tmp) / "libGAL.so"
            lib.write_bytes(b"fixture")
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
