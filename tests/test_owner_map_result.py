import sys
import unittest
import ast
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

    def test_nav_spy_knobs_are_actually_forwarded(self):
        source = (Path(__file__).resolve().parents[1] / "tools" / "qemu_rt3.py").read_text()
        tree = ast.parse(source)
        main = next(node for node in tree.body
                    if isinstance(node, ast.FunctionDef) and node.name == "main")
        # Prefix classification alone does not forward a host environment key:
        # it must also occur in the explicit NAC_RT_ assignment tuple in main.
        tuples = [node for node in ast.walk(main) if isinstance(node, ast.Tuple)]
        values = [{elt.value for elt in node.elts
                   if isinstance(elt, ast.Constant) and isinstance(elt.value, str)}
                  for node in tuples]
        self.assertTrue(any({"NAV_OPEN_SPY", "NAV_SPY_REGISTRY", "NAV_FDT"} <= v
                            for v in values))
