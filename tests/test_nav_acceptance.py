"""Tests for the T-NAV-4 acceptance verdict in tools/six_tile_witness.py.

The verdict decides whether one nav boot *proved* that the user-profile
provider took effect.  Because it is the only thing standing between a
convenient story and the evidence, every branch is pinned here — in
particular that no combination rounds up to 'proved'.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
# The module reads knobs at import; do not leak them to the surrounding suite.
_evidence = tempfile.TemporaryDirectory(prefix='nav-acceptance-')
with patch.dict(os.environ, SIX_TILES='nav', SIX_EVIDENCE=_evidence.name):
    import six_tile_witness as w  # noqa: E402


def verdict(con: str) -> dict:
    return w.nav_acceptance_verdict(con)


class NoRoundUp(unittest.TestCase):
    def test_only_full_evidence_proves(self):
        con = ("NAC_MOCK_PROFILE_PROVIDER_HOOK start=x\n"
               "NAC_PROFILE_PROVIDER_READY path=/tmp/navkit/activeuserprofilemanager\n"
               "NAC_PROFILE_PROVIDER_REQUEST req=getActiveProfile client=1\n"
               "Failed to open read-only PRODUCT.NDS")
        v = verdict(con)
        self.assertEqual(v["result"], "proved", v)
        self.assertTrue(v["provider_ready"] and v["provider_requests"])
        self.assertEqual(v["profile_crash_text"], [])

    def test_nothing_is_no_claim(self):
        v = verdict("NAC_TILE_APP_LAUNCH tile=nav")
        self.assertEqual(v["result"], "no_claim")
        self.assertIn("never started", v["reason"])

    def test_crash_without_provider_is_no_claim(self):
        v = verdict("terminate called after throwing an instance of "
                    "'std::bad_function_call'")
        self.assertEqual(v["result"], "no_claim")

    def test_unasked_provider_is_no_claim(self):
        v = verdict("NAC_PROFILE_PROVIDER_READY p\n"
                    "terminate called after throwing")
        self.assertEqual(v["result"], "no_claim")
        self.assertIn("never asked", v["reason"])

    def test_diag_plus_crash_is_not_proved(self):
        v = verdict("NAC_PROFILE_PROVIDER_READY p\n"
                    "NAC_PROFILE_PROVIDER_REQUEST req=\n"
                    "/SD/ROOT.NDS does not exist.\n"
                    "terminate called after throwing")
        self.assertEqual(v["result"], "no_claim", v)
        self.assertIn("cannot attribute", v["reason"])

    def test_silent_engine_is_no_claim(self):
        v = verdict("NAC_PROFILE_PROVIDER_READY p\nNAC_PROFILE_PROVIDER_REQUEST req=\n")
        self.assertEqual(v["result"], "no_claim")
        self.assertIn("SIX_NAV_DIAG2", v["reason"])

    def test_reason_always_present(self):
        for con in ("", "NAC_PROFILE_PROVIDER_READY", "ROOT.NDS"):
            self.assertTrue(verdict(con)["reason"])


if __name__ == "__main__":
    unittest.main()
