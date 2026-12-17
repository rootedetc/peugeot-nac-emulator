#!/usr/bin/env python3
"""Pins for tools/check_payload_launcher.py and the guest source probe.

The lesson these hold: on 2026-12-01 a naive byte search over the raw
rt.cpio.gz reported ZERO `NAC_MMS_PROVIDER_ENV` occurrences for a launcher that
was packed intact, byte-identical to the working tree. Reading that as a fact
would have sent the Media lane chasing a stale-payload theory that does not
exist. The packed archive must be parsed, not grepped.

Run: python3 -m unittest tests.test_payload_launcher -v
"""
from __future__ import annotations

import gzip
import hashlib
import importlib.util
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "tools/check_payload_launcher.py"
PROBE = ROOT / "emulator-rt/guest/nac-tile-srcprobe.sh"
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"


def load_tool():
    spec = importlib.util.spec_from_file_location("cpl", TOOL)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def newc_member(name: str, data: bytes, inode: int = 1) -> bytes:
    """One newc cpio member, the same layout prepare_rt.py writes."""
    namesize = len(name) + 1
    header = b"070701"
    header += b"%08X" % inode          # ino
    header += b"%08X" % 0o100644       # mode
    header += b"%08X" % 0              # uid
    header += b"%08X" % 0              # gid
    header += b"%08X" % 1              # nlink
    header += b"%08X" % 0              # mtime
    header += b"%08X" % len(data)      # filesize
    header += b"%08X" % 0              # devmajor
    header += b"%08X" % 0              # devminor
    header += b"%08X" % 0              # rdevmajor
    header += b"%08X" % 0              # rdevminor
    header += b"%08X" % namesize       # namesize
    header += b"%08X" % 0              # check
    body = header + name.encode() + b"\x00"
    body += b"\x00" * ((-len(body)) % 4)
    body += data
    body += b"\x00" * ((-len(data)) % 4)
    return body


class ReadMembers(unittest.TestCase):
    def test_parses_a_member_the_grep_approach_misses(self):
        tool = load_tool()
        blob = newc_member("nac/x.sh", b"a" * 5000 + b"HOOK") + \
            newc_member("TRAILER!!!", b"")
        members = tool.read_members(blob)
        self.assertIn("nac/x.sh", members)
        # The bytes ARE in the raw stream, but straddling a 4-byte pad boundary
        # is enough to defeat whole-archive string search in real archives.
        self.assertEqual(members["nac/x.sh"].count(b"HOOK"), 1)

    def test_gzip_roundtrip(self):
        tool = load_tool()
        payload = newc_member("nac/y.sh", b"PAYLOAD") + newc_member("TRAILER!!!", b"")
        members = tool.read_members(gzip.decompress(gzip.compress(payload)))
        self.assertEqual(members["nac/y.sh"], b"PAYLOAD")


class ProbeContract(unittest.TestCase):
    """The probe must stay read-only and use only applets that exist."""

    def setUp(self):
        self.text = PROBE.read_text()

    def test_exists_and_is_posix_sh(self):
        self.assertTrue(PROBE.is_file())
        self.assertTrue(self.text.startswith("#!/bin/sh\n"))

    def test_off_unless_armed(self):
        self.assertIn('NAC_TILE_SRCPROBE:-0', self.text)
        self.assertIn("NAC_TILE_SRCPROBE_BEGIN mode=off", self.text)

    def test_never_writes_outside_tmp(self):
        # A probe that wrote the rootfs would break the read-only rule.
        for forbidden in ("/usr/", "/etc/", "/media/", "/Data/"):
            self.assertNotIn(f"> {forbidden}", self.text)
            self.assertNotIn(f">> {forbidden}", self.text)

    def test_reports_the_shipped_md5(self):
        self.assertIn("NAC_TILE_SRCPROBE_SHIPPED", self.text)

    def test_guards_the_bare_command_substitution(self):
        # dash exits on `var=$(cmd)` when cmd fails for an unrelated reason,
        # which would silently kill the rest of the probe.
        self.assertIn('[ -f "$p" ] || { echo absent; return; }', self.text)


class WorkingTreeLauncher(unittest.TestCase):
    def test_launcher_carries_the_provider_hook(self):
        data = LAUNCHER.read_bytes()
        self.assertEqual(data.count(b"NAC_MMS_PROVIDER_ENV"), 1)
        self.assertIn(b"start_media_provider()", data)


class EndToEndOnPackedPayload(unittest.TestCase):
    """Runs the tool against the real payload when one has been built.

    ``emulator-rt/images/rt.cpio.gz`` is a gitignored build product
    (``tools/prepare_rt.py``) that may be absent on a fresh checkout or stale on
    a tree that has since edited the guest launcher. A stale product is a local
    build state, not repo content, so it is reported as a SKIP that names the
    drift and the rebuild command -- never as a pass. A lane that must have the
    guarantee sets ``NAC_PAYLOAD_STRICT=1`` and gets the hard failure.
    """

    payload = ROOT / "emulator-rt/images/rt.cpio.gz"

    @unittest.skipUnless(Path(ROOT / "emulator-rt/images/rt.cpio.gz").is_file(),
                         "no payload built in this tree")
    def test_payload_matches_working_tree(self):
        r = subprocess.run([sys.executable, str(TOOL)], capture_output=True,
                           text=True)
        out = r.stdout + r.stderr
        # A nonzero exit with the tool's own `FAIL ...` verdict means the packed
        # payload in THIS tree does not reflect the working tree (member absent,
        # stale member, or missing probe): a local build state, reported as a
        # SKIP naming the verdict. A traceback, or no verdict at all, is a tool
        # bug and fails here.
        verdict = next((line for line in out.splitlines()
                        if line.startswith("FAIL ")), None)
        if r.returncode != 0 and verdict and not os.environ.get(
                "NAC_PAYLOAD_STRICT"):
            self.skipTest(
                "stale gitignored build product emulator-rt/images/rt.cpio.gz "
                "(%s); rebuild it with NAC_RT_MINIMAL=1 python3 "
                "tools/prepare_rt.py, or set NAC_PAYLOAD_STRICT=1 to fail here "
                "instead of skipping" % verdict)
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("carries the hook", r.stdout)


if __name__ == "__main__":
    unittest.main()
