import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from owner_map_result import owner_map_result


class OwnerMapResultTests(unittest.TestCase):
    def test_echoed_command_is_not_a_completed_result(self):
        text = "/ # sh /tmp/nac/nac-owner-map.sh; echo SIX_OWNER_MAP_RC=$?; echo SIX_OWNER_MAP_END\n"
        self.assertEqual(owner_map_result(text), (False, False))

    def test_requires_ready_and_successful_exit(self):
        marker = "chroot NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256=" + "a" * 64
        self.assertEqual(owner_map_result(marker + "\nSIX_OWNER_MAP_RC=0\n"), (True, True))
        self.assertEqual(owner_map_result(marker + "\nSIX_OWNER_MAP_RC=1\n"), (True, False))
        self.assertEqual(owner_map_result("SIX_OWNER_MAP_RC=0\n"), (True, False))

    def test_refusal_cannot_be_overridden_by_ready(self):
        text = ("NAC_OWNER_MAP_REFUSED reason=bad\n"
                "NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256="
                + "a" * 64 + "\nSIX_OWNER_MAP_RC=0\n")
        self.assertEqual(owner_map_result(text), (True, False))
