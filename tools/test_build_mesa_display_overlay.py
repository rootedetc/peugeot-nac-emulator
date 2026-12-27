#!/usr/bin/env python3
"""Offline unit tests for tools/build_mesa_display_overlay.py and systemapp ordering."""
from __future__ import annotations

import gzip
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import build_mesa_display_overlay as mod


class TestBuildMesaDisplayOverlay(unittest.TestCase):
    def _make_fake_guest(self, root: Path) -> tuple[Path, Path]:
        guest = root / 'emulator-rt/guest'
        mesa = guest / 'mesa'
        (mesa / 'dri').mkdir(parents=True)
        (mesa / 'lib').mkdir(parents=True)
        (mesa / 'dri/swrast_dri.so').write_bytes(b'DRI_FAKE')
        (mesa / 'lib/libEGL.so.1.0.0').write_bytes(b'EGL_FAKE')
        os.symlink('libEGL.so.1.0.0', mesa / 'lib/libEGL.so.1')
        (mesa / 'lib/libaudit.so.1').write_bytes(b'UNRELATED')
        assets = guest / 'assets'
        (assets / 'pixel-whd' / 'PICTOS_tactile').mkdir(parents=True)
        (assets / 'readwrite-data.tar.gz').write_bytes(b'RW_DATA')
        (assets / 'ui-app-data-resource.tar.gz').write_bytes(b'UI_DATA')
        (assets / 'pixel-whd' / 'FOND_trame_whd.png').write_bytes(b'PNG')
        (assets / 'pixel-whd' / 'PICTOS_tactile' / 'icon.png').write_bytes(b'ICON')
        for skipped in mod.ASSET_SKIP:
            (assets / skipped).mkdir()
            (assets / skipped / 'junk.wav').write_bytes(b'JUNK')
        for helper in mod.DISPLAY_HELPERS:
            (guest / helper).write_bytes(b'HELPER:' + helper.encode())
        return mesa, guest

    def test_build_and_detect_overlay(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mesa, guest = self._make_fake_guest(root)
            out = root / 'mesa-display.cpio.gz'
            info = mod.build_mesa_display_overlay(mesa, out, guest)
            self.assertTrue(out.is_file())
            self.assertEqual(info['libs'], 2)
            self.assertEqual(info['helpers'], len(mod.DISPLAY_HELPERS))
            self.assertTrue(mod.base_has_mesa_display(out))

            names = set(mod._iter_cpio_names(gzip.decompress(out.read_bytes())))
            self.assertIn('nac-full/with-display', names)
            self.assertIn('nac/mesa/dri/swrast_dri.so', names)
            self.assertIn('nac/mesa/lib/libEGL.so.1.0.0', names)
            self.assertIn('nac/mesa/lib/libEGL.so.1', names)
            self.assertNotIn('nac/mesa/lib/libaudit.so.1', names)
            # Complete display payload: the stock data tarballs and WHD art
            # prepare.sh / hmi-assets.sh need for a lit HMI.
            self.assertIn('nac/assets/readwrite-data.tar.gz', names)
            self.assertIn('nac/assets/ui-app-data-resource.tar.gz', names)
            self.assertIn('nac/assets/pixel-whd/FOND_trame_whd.png', names)
            self.assertIn('nac/assets/pixel-whd/PICTOS_tactile/icon.png', names)
            for helper in mod.DISPLAY_HELPERS:
                self.assertIn(f'nac/{helper}', names)
            # Bulky media fixtures are skipped, matching --with-display.
            for skipped in mod.ASSET_SKIP:
                self.assertFalse(
                    any(n.startswith(f'nac/assets/{skipped}/') for n in names),
                    skipped)

    def test_base_missing_mesa_returns_false(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'empty.cpio.gz'
            buf = mod._cpio_entry('init', 0o100755, b'#!/bin/sh\n', 1)
            buf += mod._cpio_entry('TRAILER!!!', 0, b'', 0)
            out.write_bytes(gzip.compress(buf))
            self.assertFalse(mod.base_has_mesa_display(out))

    def test_base_with_mesa_but_missing_assets_returns_false(self) -> None:
        """A partial base must trigger the full fallback overlay, not bypass it."""
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'partial.cpio.gz'
            buf = (mod._cpio_entry('nac-full/with-display', 0o100644, b'1\n', 1)
                   + mod._cpio_entry('nac/mesa/dri/swrast_dri.so',
                                     0o100755, b'DRI', 2)
                   + mod._cpio_entry('TRAILER!!!', 0, b'', 0))
            out.write_bytes(gzip.compress(buf))
            self.assertFalse(mod.base_has_mesa_display(out))

    def test_systemapp_waits_for_surfacemanager_and_master_broker(self) -> None:
        stage = (ROOT / 'emulator-rt/guest/stock-overlay/stage.sh').read_text()
        idx = stage.index('ovip-sys-hmi-systemapp.service.d/zz-nac-stock-wayland.conf')
        block = stage[idx:idx + 700]
        self.assertIn('ovip-sys-hmi-uifwksurfacemanager.service', block)
        self.assertIn('ExecStartPre=/bin/sh /run/nac-full/wait-master-broker.sh', block)


if __name__ == '__main__':
    unittest.main()
