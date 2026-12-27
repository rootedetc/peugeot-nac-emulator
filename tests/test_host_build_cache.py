#!/usr/bin/env python3
"""Offline unit tests for tools/host_build_cache.py.

Covers the contract run-native-qemu.sh relies on:

  * miss -> build -> hit (the builder runs exactly once, the artifact and the
    replayed build marker still reach the caller),
  * source-change invalidation (a new key, so the builder runs again),
  * atomic publish (no partial or leftover temp entries under the cache),
  * NAC_BUILD_CACHE=0 bypass (always rebuilds, never touches the cache).

No QEMU, no Zig, no network: the "builder" is a tiny generated script.
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HELPER = ROOT / "tools" / "host_build_cache.py"

BUILDER = """\
#!/bin/sh
# Fake guest cross-build: one marker line on stdout, one artifact at --out.
set -eu
out="$1"
printf 'BUILD_RUN\\n' >>  "{count}"
printf 'NAC_FAKE_BUILD src={src} out=%s bytes=8 sha256=deadbeef\\n' "$out"
printf 'ENVOUT=%s\\n' "${{NAC_FAKE_OUT_ENV:-none}}" >> "{envlog}"
printf 'artifact-from-{src}' > "$out"
exit 0
"""

FAILING_BUILDER = """\
#!/bin/sh
set -eu
printf 'BOOM\\n' >&2
exit 7
"""


class HostBuildCacheTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.tmp = Path(self._tmp.name)
        self.cache = self.tmp / "cache"
        self.src = self.tmp / "guest_thing.c"
        self.src.write_text("int main(void){return 0;}\n")
        self.count = self.tmp / "runs.txt"
        self.count.write_text("")
        self.out = self.tmp / "build" / "thing.so"
        self.builder = self.tmp / "build_thing.sh"
        self.envlog = self.tmp / "envouts.txt"
        self.envlog.write_text("")
        self.builder.write_text(BUILDER.format(src=self.src.name,
                                               count=self.count,
                                               envlog=self.envlog))
        self.builder.chmod(0o755)

    def run_helper(self, env=None, extra=None, builder=None):
        argv = [
            sys.executable, str(HELPER), "--name", "thing",
            "--out", str(self.out),
            "--key-file", str(self.builder),
            "--key-file", str(self.src),
            "--key-file-optional", str(self.tmp / "absent-header.h"),
            "--key-env", "NAC_FAKE_BUILD_MODE",
        ]
        argv += list(extra or [])
        argv += ["--", "sh", str(builder or self.builder), "{out}"]
        base = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "HOME": str(self.tmp / "home"),
                "NAC_BUILD_CACHE_DIR": str(self.cache)}
        base.update(env or {})
        return subprocess.run(argv, capture_output=True, text=True,
                              env=base, timeout=120)

    def runs(self):
        return self.count.read_text().count("BUILD_RUN")

    def entries(self):
        return sorted(p for p in self.cache.glob("thing-*") if p.is_dir())

    def test_miss_then_hit_replays_marker_and_artifact(self):
        first = self.run_helper()
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(self.runs(), 1)
        self.assertIn("NAC_FAKE_BUILD", first.stdout)
        self.assertIn("result=build", first.stdout)
        self.assertEqual(self.out.read_bytes(),
                         b"artifact-from-guest_thing.c")
        self.assertTrue(self.out.stat().st_mode & 0o111, "artifact must stay +x")
        self.assertEqual(len(self.entries()), 1)

        self.out.unlink()
        second = self.run_helper()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.runs(), 1, "cache hit must not re-run the builder")
        self.assertIn("result=hit", second.stdout)
        # The build marker survives a hit, rewritten to the requested path.
        self.assertIn("NAC_FAKE_BUILD src=guest_thing.c "
                      f"out={self.out} bytes=8 sha256=deadbeef", second.stdout)
        self.assertEqual(self.out.read_bytes(),
                         b"artifact-from-guest_thing.c")

    def test_source_change_invalidates_the_entry(self):
        self.assertEqual(self.run_helper().returncode, 0)
        self.src.write_text("int main(void){return 1;}\n")
        second = self.run_helper()
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.runs(), 2, "changed source must rebuild")
        self.assertIn("result=build", second.stdout)
        self.assertEqual(len(self.entries()), 2, "both keys are kept")

    def test_key_env_change_invalidates_the_entry(self):
        self.assertEqual(self.run_helper().returncode, 0)
        second = self.run_helper(env={"NAC_FAKE_BUILD_MODE": "1"})
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.runs(), 2)
        self.assertEqual(len(self.entries()), 2)

    def test_key_tree_change_invalidates_the_entry(self):
        tree = self.tmp / "assets"
        (tree / "sub").mkdir(parents=True)
        asset = tree / "sub" / "blob.bin"
        asset.write_bytes(b"one")
        first = self.run_helper(extra=["--key-tree", str(tree)])
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(self.runs(), 1)
        # Content change -> new key, builder runs again.
        asset.write_bytes(b"two")
        second = self.run_helper(extra=["--key-tree", str(tree)])
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertEqual(self.runs(), 2)
        # Unchanged tree -> cache hit.
        third = self.run_helper(extra=["--key-tree", str(tree)])
        self.assertEqual(third.returncode, 0, third.stderr)
        self.assertEqual(self.runs(), 2)
        self.assertIn("result=hit", third.stdout)
        # Added file -> new key too.
        (tree / "sub" / "extra.bin").write_bytes(b"three")
        fourth = self.run_helper(extra=["--key-tree", str(tree)])
        self.assertEqual(fourth.returncode, 0, fourth.stderr)
        self.assertEqual(self.runs(), 3)

    def test_publish_is_atomic_and_leaves_no_temp_dirs(self):
        # --out-env points the builder at the private cache work path, never at
        # the caller's path, so a partial build can never be consumed.
        result = self.run_helper(extra=["--out-env", "NAC_FAKE_OUT_ENV"])
        self.assertEqual(result.returncode, 0, result.stderr)
        recorded = self.envlog.read_text()
        self.assertIn("ENVOUT=", recorded)
        env_out = recorded.split("ENVOUT=", 1)[1].splitlines()[0]
        self.assertNotEqual(env_out, "none", "--out-env must reach the builder")
        self.assertNotEqual(env_out, str(self.out))
        self.assertTrue(Path(env_out).name.startswith("artifact"), env_out)
        leftovers = [p.name for p in self.cache.iterdir()
                     if p.name.startswith(".tmp-") or p.name.startswith(".thing")]
        self.assertEqual(leftovers, [], "no partial temp entries may survive")
        entry = self.entries()[0]
        self.assertEqual(sorted(p.name for p in entry.iterdir()),
                         ["artifact", "build.log", "meta.json"])

    def test_cache_hit_is_byte_identical_for_parallel_slots(self):
        slots = [self.tmp / f"slot{i}" / "thing.so" for i in range(3)]
        procs = []
        for slot in slots:
            argv = [sys.executable, str(HELPER), "--name", "thing",
                    "--out", str(slot), "--key-file", str(self.builder),
                    "--key-file", str(self.src), "--", "sh", str(self.builder),
                    "{out}"]
            procs.append(subprocess.Popen(
                argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                     "HOME": str(self.tmp / "home"),
                     "NAC_BUILD_CACHE_DIR": str(self.cache)}))
        for proc in procs:
            stdout, stderr = proc.communicate(timeout=120)
            self.assertEqual(proc.returncode, 0, stderr)
            self.assertIn("NAC_FAKE_BUILD", stdout)
        payloads = {slot.read_bytes() for slot in slots}
        self.assertEqual(payloads, {b"artifact-from-guest_thing.c"})
        self.assertEqual(len(self.entries()), 1, "one key, one entry")

    def test_failed_build_does_not_publish_or_touch_out(self):
        failing = self.tmp / "build_fail.sh"
        failing.write_text(FAILING_BUILDER)
        failing.chmod(0o755)
        result = self.run_helper(builder=failing)
        self.assertEqual(result.returncode, 7)
        self.assertIn("BOOM", result.stderr)
        self.assertFalse(self.out.exists())
        self.assertEqual(self.entries(), [])
        self.assertEqual([p.name for p in self.cache.iterdir()
                          if p.name.startswith(".tmp-")], [])

    def test_bypass_env_forces_a_fresh_build(self):
        for _ in range(2):
            result = self.run_helper(env={"NAC_BUILD_CACHE": "0"})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("NAC_BUILD_CACHE", result.stdout)
            self.assertIn("NAC_FAKE_BUILD", result.stdout)
        self.assertEqual(self.runs(), 2, "NAC_BUILD_CACHE=0 must always rebuild")
        self.assertFalse(self.cache.exists(), "bypass writes nothing to the cache")
        self.assertEqual(self.out.read_bytes(),
                         b"artifact-from-guest_thing.c")

    def test_default_cache_dir_is_xdg_based(self):
        result = self.run_helper(env={"NAC_BUILD_CACHE_DIR": "",
                                      "XDG_CACHE_HOME": str(self.tmp / "xdg")})
        self.assertEqual(result.returncode, 0, result.stderr)
        expected = self.tmp / "xdg" / "nac-emulator" / "guest-bins"
        self.assertTrue(any(expected.glob("thing-*")),
                        f"expected an entry under {expected}")

    def test_launcher_wires_every_guest_build_through_the_cache(self):
        launcher = (ROOT / "run-native-qemu.sh").read_text()
        for name, index in (("gal-soft2d", "build_gal_soft2d.sh"),
                            ("wayland-egl", "build_wayland_egl.sh"),
                            ("mt-touch-bridge", "build_nac_mt_touch_bridge.sh"),
                            ("statusline-shm", "build_statusline_shm.sh"),
                            ("mp3-decode", "build_mp3_decode.sh")):
            self.assertIn(f"--name {name}", launcher)
            self.assertIn(f"sh emulator-rt/guest-src/{index}", launcher)
        self.assertIn("tools/host_build_cache.py", launcher)
        # NAC_BUILD_CACHE=0 is documented in the helper's own docstring.
        self.assertIn("NAC_BUILD_CACHE", HELPER.read_text())


if __name__ == "__main__":
    unittest.main()
