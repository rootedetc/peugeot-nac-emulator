import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from nac_tile_router import TileRouter
from rt_viewer import ViewerServer


class RouterDeliveryTest(unittest.TestCase):
    def test_rejected_input_does_not_launch_or_leave_a_stale_press(self):
        with tempfile.TemporaryDirectory() as tmp, ViewerServer(port=0) as server:
            router = TileRouter(server, tmp, log=lambda *_: None)
            # A disconnected viewer rejects the press and release.
            for event in (1, 2):
                accepted = server.queue_input(event, 568, 120)
                self.assertFalse(accepted)
                router.on_event(event, 568, 120, accepted=accepted)
            self.assertFalse((Path(tmp) / 'extra.cmd').exists())
            self.assertIsNone(router._press)

    def test_rejected_release_clears_previous_press(self):
        with tempfile.TemporaryDirectory() as tmp, ViewerServer(port=0) as server:
            router = TileRouter(server, tmp, log=lambda *_: None)
            router.on_event(1, 568, 120, accepted=True)
            router.on_event(2, 568, 120, accepted=False)
            self.assertIsNone(router._press)
            self.assertFalse((Path(tmp) / 'extra.cmd').exists())

    def test_release_after_rejected_press_does_not_launch(self):
        with tempfile.TemporaryDirectory() as tmp, ViewerServer(port=0) as server:
            router = TileRouter(server, tmp, log=lambda *_: None)
            router.on_event(1, 568, 120, accepted=False)
            router.on_event(2, 568, 120, accepted=True)
            self.assertFalse((Path(tmp) / 'extra.cmd').exists())


if __name__ == '__main__':
    unittest.main()
