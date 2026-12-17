"""Regression tests for Navigation LUC app-services wiring in six_tile_witness.py."""

from __future__ import annotations

import pathlib
import re
import unittest


ROOT = pathlib.Path(__file__).resolve().parents[1]
WITNESS = ROOT / "tools" / "six_tile_witness.py"


class NavLucServicesTest(unittest.TestCase):
    def test_nav_enables_app_services_and_w1_broker_hook(self):
        """Nav needs pers_admin_svc + W1 broker registration for CKey::save(navapp.service)=TRUE."""
        src = WITNESS.read_text(encoding="utf-8")
        m = re.search(
            r"if 'apps' in SELECTED or 'nav' in SELECTED:\s+"
            r"os\.environ\.setdefault\('NAC_RT_APP_SERVICES',\s*'1'\)\s+"
            r"os\.environ\.setdefault\('NAC_W1_BROKER_HOOK',\s*'1'\)",
            src,
        )
        self.assertIsNotNone(
            m,
            "six_tile_witness.py must auto-enable NAC_RT_APP_SERVICES=1 and "
            "NAC_W1_BROKER_HOOK=1 for both 'apps' and 'nav' via setdefault",
        )


if __name__ == "__main__":
    unittest.main()
