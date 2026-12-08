#!/usr/bin/env python3
"""Guard ordinary B8 provider evidence capture (OFFLINE).

The opt-in multi-client ProfileManagement stand-in writes its owner,
register and notify records only to guest ``/tmp/nac-profile-multi.log``,
which teardown discards. ``nac-evidence.sh`` is the collector the witness
drives, so this test protects the three things a later edit could silently
break:

  1. ``finish`` carries the B8 block -- and both witness exits (owned and
     no-master) go through ``finish``, so no witness edit is needed;
  2. each record class has its own delimited, counted section, with an
     absent log reported as ``present=0`` and zero counts (never inferred);
  3. the provider stays opt-in (default OFF).

Read-only on the host: no QEMU, no guest, no build of guest code.
"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVID = ROOT / "emulator-rt/guest/nac-evidence.sh"
WITNESS = ROOT / "tools/six_tile_witness.py"
HOOK = ROOT / "emulator-rt/guest/services.d/45-profile-provider-multi.sh"
PROVIDER = ROOT / "emulator-rt/guest-src/nac_profile_provider_multi.c"
LOG = "/tmp/nac-profile-multi.log"


class ProfileMultiEvidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = EVID.read_text()
        # The finish branch only: the block must ride the end-of-run dump.
        cls.finish = cls.text.split("finish)", 1)[1].split("timeout)", 1)[0]

    def test_finish_carries_the_b8_block(self):
        self.assertIn("profile_multi_block()", self.text)
        self.assertIn("profile_multi_block", self.finish)

    def test_the_log_is_the_provider_log(self):
        self.assertIn('PROFILE_LOG=' + LOG, self.text)

    def test_each_record_class_has_its_own_section(self):
        for marker in ("SIX_PROFILE_MULTI_LOG", "SIX_PROFILE_MULTI_PID",
                       "SIX_PROFILE_MULTI_COUNT", "SIX_PROFILE_MULTI_OWNER",
                       "SIX_PROFILE_MULTI_REGISTER",
                       "SIX_PROFILE_MULTI_NOTIFY", "SIX_PROFILE_MULTI_END"):
            self.assertIn(marker, self.text, marker)

    def test_sections_are_anchored_to_the_provider_markers(self):
        # Anchored patterns: a READY line can never be counted as a NOTIFY,
        # and the owner split distinguishes the stand-in from the real AFW.
        for pattern in ("^NAC_PROFILE_MULTI_NAME_OWNED ",
                        "^NAC_PROFILE_MULTI_NAME_BUSY ",
                        "^NAC_PROFILE_MULTI_REGISTER ",
                        "^NAC_PROFILE_MULTI_NOTIFY ",
                        "^NAC_PROFILE_MULTI_NOTIFY .* op=1 ",
                        "^NAC_PROFILE_MULTI_NOTIFY .* op=2 "):
            self.assertIn(pattern, self.text, pattern)
        # The provider really emits those records.
        prov = PROVIDER.read_text()
        for marker in ("NAC_PROFILE_MULTI_NAME_OWNED",
                       "NAC_PROFILE_MULTI_NAME_BUSY",
                       "NAC_PROFILE_MULTI_REGISTER",
                       "NAC_PROFILE_MULTI_NOTIFY"):
            self.assertIn(marker, prov, marker)

    def test_reads_are_bounded_and_absence_fails_closed(self):
        self.assertIn('tail -n 400 "$PROFILE_LOG"', self.text)
        self.assertIn('head -n 200 "$PROFILE_LOG"', self.text)
        self.assertIn("present=0", self.text)
        self.assertIn('${n:-0}', self.text)   # count is always a number

    def test_no_master_exit_still_collects(self):
        # Both preflight exits (deadline and all-ABSENT) are no-master
        # finishes; finish() is what sends the evidence dump.
        w = WITNESS.read_text()
        self.assertGreaterEqual(w.count("return finish('no-master', False)"), 2)
        self.assertIn("send_cmd('sh /tmp/nac/nac-evidence.sh finish '", w)

    def test_provider_stays_opt_in(self):
        hook = HOOK.read_text()
        self.assertIn('[ "${NAC_RT_PROFILE_PROVIDER_MULTI:-0}" = "1" ]', hook)

    def test_shell_parses(self):
        subprocess.run(["/bin/sh", "-n", str(EVID)], check=True)


if __name__ == "__main__":
    unittest.main()
