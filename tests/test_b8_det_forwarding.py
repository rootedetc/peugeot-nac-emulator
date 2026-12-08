#!/usr/bin/env python3
"""The two host-side ways the B8 det treatment could be silently inert.

Package ``zeron/fleet-b8-det`` (notes/b8-det-2026-12-08.md).

``NAC_PROFILE_DET`` is read by the guest as a BARE name: ``hmi-start.sh``
compares ``${NAC_PROFILE_DET:-0}`` and the stub reads ``getenv("NAC_PROFILE_DET")``.
``tools/qemu_rt3.py`` assembles the guest environment from two lists:

* ``for name in (...): key = 'NAC_RT_' + name``  -> emits ``NAC_RT_<name>``
* a second tuple of VERBATIM names              -> emits ``<name>`` exactly

A bare name that is only mentioned in the first list never reaches the guest
(that is the run7/8 inert-knob class), and ``'PROFILE_DET'`` in the prefixed list
looks like a forward to a plain substring grep. These tests therefore read the
*structure* of the source with ``ast`` and assert the bare spelling is in the
verbatim tuple.

Second trap: ``tools/b8_profile_mock_diff.py`` builds the "old" arm with
``git show HEAD:...``. If ``HEAD`` already contains the change, "old" and "new"
are the same file and the diff report is meaningless. The base is pinned
explicitly instead.
"""
import ast
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QEMU_RT3 = ROOT / "tools" / "qemu_rt3.py"
DIFF_TOOL = ROOT / "tools" / "b8_profile_mock_diff.py"

# the exact bare names hmi-start.sh / nac_profile_mock.c read from getenv()
BARE_KNOBS = ("NAC_PROFILE_DET", "NAC_PROFILE_MOCK_OP1_TICKS",
              "NAC_PROFILE_MOCK_OP2_TICKS")


def _main_env_tuples():
    """The string tuples that `main()` iterates to build `assignments`."""
    tree = ast.parse(QEMU_RT3.read_text())
    main = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "main")
    out = []
    for node in ast.walk(main):
        if not isinstance(node, ast.For):
            continue
        it = node.iter
        if not isinstance(it, ast.Tuple):
            continue
        names = [e.value for e in it.elts
                 if isinstance(e, ast.Constant) and isinstance(e.value, str)]
        if names:
            out.append((node.lineno, names))
    return out


class BareKnobForwarding(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tuples = _main_env_tuples()
        cls.verbatim = [n for _, names in cls.tuples for n in names
                        if n.startswith("NAC_")]
        cls.prefixed = [n for _, names in cls.tuples for n in names
                        if not n.startswith("NAC_")]

    def test_the_lists_were_found(self):
        # a refactor that renames main() must fail loudly, not pass vacuously
        self.assertTrue(self.verbatim, "no verbatim (NAC_*) forward tuple found")
        self.assertTrue(self.prefixed, "no NAC_RT_-prefixed forward tuple found")

    def test_bare_knobs_are_forwarded_verbatim(self):
        missing = [k for k in BARE_KNOBS if k not in self.verbatim]
        self.assertEqual(missing, [],
                         "these names are read bare in the guest but are not in "
                         "qemu_rt3's verbatim forward list, so the treatment arm "
                         "would silently run the control: " + ", ".join(missing))

    def test_bare_knobs_are_not_mistaken_for_prefixed(self):
        # 'PROFILE_DET' in the prefixed list emits NAC_RT_PROFILE_DET, which the
        # guest never reads; keeping it there is harmless only if the bare name
        # is also forwarded, but the bare name must not be *replaced* by it.
        for k in BARE_KNOBS:
            self.assertNotIn("NAC_RT_" + k, self.verbatim)


class DiffToolBase(unittest.TestCase):
    def test_diff_base_is_pinned_not_head(self):
        text = DIFF_TOOL.read_text()
        self.assertNotIn("HEAD:emulator-rt/guest-src/nac_profile_mock.c", text,
                         "the old arm must not be HEAD: after this branch's own "
                         "commit HEAD IS the change, so old == new")
        self.assertIn("B8_DET_DIFF_BASE", text)

    def test_diff_base_resolves_to_the_pre_change_source(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("b8_diff", DIFF_TOOL)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        base = mod.diff_base()
        import subprocess
        src = subprocess.run(["git", "show", base + ":emulator-rt/guest-src/nac_profile_mock.c"],
                             cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(src.returncode, 0, base)
        # the base must NOT already carry the treatment
        self.assertNotIn("NAC_PROFILE_DET", src.stdout)
        self.assertIn("NAC_MOCK_PROFILE_NOTIFY", src.stdout)


if __name__ == "__main__":
    unittest.main()
