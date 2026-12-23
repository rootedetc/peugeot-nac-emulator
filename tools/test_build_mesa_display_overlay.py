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
    def _make_fake_mesa(self, root: Path) -> Path:
        mesa = root / 'emulator-rt/guest/mesa'
        (mesa / 'dri').mkdir(parents=True)
        (mesa / 'lib').mkdir(parents=True)
        (mesa / 'dri/swrast_dri.so').write_bytes(b'DRI_FAKE')
        (mesa / 'lib/libEGL.so.1.0.0').write_bytes(b'EGL_FAKE')
        os.symlink('libEGL.so.1.0.0', mesa / 'lib/libEGL.so.1')
        (mesa / 'lib/libaudit.so.1').write_bytes(b'UNRELATED')
        return mesa

    def _make_fake_assets(self, root: Path) -> Path:
        assets = root / 'emulator-rt/guest/assets'
        (assets / 'pixel-ambiance').mkdir(parents=True)
        (assets / 'pixel-whd/PICTOS_tactile').mkdir(parents=True)
        (assets / 'pixel-ambiance/FOND_Utilitaires.png').write_bytes(b'PNG_FAKE')
        (assets / 'pixel-ambiance/COMMON_Apps.png').write_bytes(b'PNG_FAKE')
        (assets / 'pixel-whd/FOND_trame_whd.png').write_bytes(b'PNG_FAKE')
        (assets / 'pixel-whd/PICTOS_tactile/0917_Notification_Tiny.png').write_bytes(b'PNG_FAKE')
        (assets / 'readwrite-data.tar.gz').write_bytes(b'RW_FAKE')
        (assets / 'ui-app-data-resource.tar.gz').write_bytes(b'UI_FAKE')
        (assets / 'media-jukebox').mkdir()
        (assets / 'media-jukebox/skip.bin').write_bytes(b'SKIP')
        (assets / '._FOND_Utilitaires.png').write_bytes(b'APPLEDOUBLE')
        return assets

    def test_build_and_detect_overlay(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            mesa = self._make_fake_mesa(root)
            assets = self._make_fake_assets(root)
            out = root / 'mesa-display.cpio.gz'
            info = mod.build_mesa_display_overlay(mesa, out, assets_root=assets)
            self.assertTrue(out.is_file())
            self.assertEqual(info['libs'], 2)
            self.assertTrue(mod.base_has_mesa_display(out))

            names = set(mod._iter_cpio_names(gzip.decompress(out.read_bytes())))
            self.assertIn('nac-full/with-display', names)
            self.assertIn('nac/mesa/dri/swrast_dri.so', names)
            self.assertIn('nac/mesa/lib/libEGL.so.1.0.0', names)
            self.assertIn('nac/mesa/lib/libEGL.so.1', names)
            self.assertNotIn('nac/mesa/lib/libaudit.so.1', names)
            self.assertIn('nac/assets/pixel-ambiance/FOND_Utilitaires.png', names)
            self.assertIn('nac/assets/pixel-whd/FOND_trame_whd.png', names)
            self.assertIn('nac/assets/ui-app-data-resource.tar.gz', names)
            self.assertNotIn('nac/assets/media-jukebox/skip.bin', names)
            self.assertNotIn('nac/assets/._FOND_Utilitaires.png', names)

    def test_base_missing_mesa_returns_false(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'empty.cpio.gz'
            buf = mod._cpio_entry('init', 0o100755, b'#!/bin/sh\n', 1)
            buf += mod._cpio_entry('TRAILER!!!', 0, b'', 0)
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
