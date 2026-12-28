"""No GPU required unless explicitly requested via NAC_TEST_GLES=1 on macOS."""
import ctypes as c
import os
import sys
import unittest

from tools.gles_bridge.offscreen import Offscreen, _bind, U, I


def _probe_gles():
    if os.environ.get("NAC_TEST_GLES") != "1" and not sys.platform.startswith("linux"):
        return False
    try:
        with Offscreen(1, 1, os.environ.get("NAC_GLES_LIBDIR")):
            return True
    except Exception:
        return False


GLES_READY = _probe_gles()


class OffscreenTests(unittest.TestCase):
    def test_bad_sizes_before_library_load(self):
        for size in [(0, 1), (-1, 5), (4097, 1), (4096, 4096)]:
            with self.assertRaises(ValueError):
                Offscreen(*size, library_dir="/missing")

    def test_missing_library_fails_cleanly(self):
        with self.assertRaises((OSError, RuntimeError, ValueError)):
            Offscreen(4, 4, library_dir="/definitely/missing-gles-libs")

    @unittest.skipUnless(GLES_READY, "requires host GLES")
    def test_readback_order_channels_and_lifecycle(self):
        with Offscreen(3, 2, os.environ.get("NAC_GLES_LIBDIR")) as ctx:
            gl = ctx.gl
            color = _bind(gl, "glClearColor", None, *([c.c_float] * 4))
            clear = _bind(gl, "glClear", None, U)
            color(1, 0, 0, 1)
            clear(0x4000)
            _bind(gl, "glEnable", None, U)(0x0C11)
            _bind(gl, "glScissor", None, I, I, I, I)(0, 0, 3, 1)
            color(0, 0, 1, 1)
            clear(0x4000)
            self.assertTrue(ctx.renderer)
            self.assertEqual(ctx.read_rgba(), bytes.fromhex("ff0000ff" * 3 + "0000ffff" * 3))
            self.assertEqual(ctx.read_bgra(), bytes.fromhex("0000ffff" * 3 + "ff0000ff" * 3))
        ctx.close()
        with self.assertRaises(RuntimeError):
            ctx.read_rgba()
        with self.assertRaises(RuntimeError):
            ctx.read_bgra()


if __name__ == '__main__':
    unittest.main()
