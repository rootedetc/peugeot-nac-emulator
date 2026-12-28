# SPDX-License-Identifier: GPL-3.0-or-later
"""Offline unit tests for cockpit.screens.map_crop feature 06 config parsing."""
import importlib
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_screens():
    """Import cockpit.screens with minimal PySide6 stubs if PySide6 is absent."""
    if "PySide6" not in sys.modules:
        pyside6 = types.ModuleType("PySide6")
        qt_core = types.ModuleType("PySide6.QtCore")
        qt_gui = types.ModuleType("PySide6.QtGui")
        qt_net = types.ModuleType("PySide6.QtNetwork")

        class _Dummy:
            def __init__(self, *args, **kwargs):
                pass

        qt_core.QObject = _Dummy
        qt_core.Qt = _Dummy
        qt_core.QTimer = _Dummy
        qt_core.Signal = lambda *args, **kwargs: None
        qt_gui.QImage = _Dummy
        qt_gui.QPainter = _Dummy
        qt_net.QLocalSocket = _Dummy

        sys.modules["PySide6"] = pyside6
        sys.modules["PySide6.QtCore"] = qt_core
        sys.modules["PySide6.QtGui"] = qt_gui
        sys.modules["PySide6.QtNetwork"] = qt_net

    return importlib.import_module("cockpit.screens")


screens = _load_screens()

CONFIG_REL = Path("opt/nac-unchained/features/06-aa-cluster-map/config")


def _write_config(rootfs, text):
    cfg = Path(rootfs) / CONFIG_REL
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text(text, encoding="utf-8")


class TestMapCrop(unittest.TestCase):
    def test_missing_config_returns_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(screens.map_crop(tmp), (0, 80, 800, 396))
            self.assertEqual(screens.map_crop(tmp), screens.MAP_CROP)

    def test_crop_full_preferred_over_src_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_config(
                tmp,
                'SRC_FULL="10,20,700,350"\nCROP_FULL="0,60,800,420"\n',
            )
            self.assertEqual(screens.map_crop(tmp), (0, 60, 800, 420))

    def test_crop_full_unquoted_and_last_line_wins(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_config(
                tmp,
                "CROP_FULL=1,2,3,4\nCROP_FULL=5,6,780,380\n",
            )
            self.assertEqual(screens.map_crop(tmp), (5, 6, 780, 380))

    def test_src_full_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_config(tmp, 'SRC_FULL="12,34,760,360"\n')
            self.assertEqual(screens.map_crop(tmp), (12, 34, 760, 360))

    def test_malformed_crop_full_falls_back_to_src_full(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_config(
                tmp,
                'CROP_FULL="bad,value"\nSRC_FULL="0,100,800,300"\n',
            )
            self.assertEqual(screens.map_crop(tmp), (0, 100, 800, 300))

    def test_malformed_config_falls_back_to_default(self):
        cases = [
            "",
            "CROP_FULL=\n",
            'CROP_FULL="10,20,30"\n',
            'CROP_FULL="a,b,c,d"\n',
            'SRC_FULL="not-a-crop"\n',
            'CROP_FULL_ROUTE="0,0,640,480"\n',
        ]
        for content in cases:
            with self.subTest(content=content):
                with tempfile.TemporaryDirectory() as tmp:
                    _write_config(tmp, content)
                    self.assertEqual(screens.map_crop(tmp), (0, 80, 800, 396))


if __name__ == "__main__":
    unittest.main()
