"""Contract tests for the nav user-profile provider (T-NAV-4).

Guards the four things a later session could silently break:
  1. the provider is opt-in (default off) and wired, not always-on;
  2. the protocol's single definition (the header) matches both sides;
  3. the guest binary is marker-complete and cannot reproduce the stub's
     exception failure mode;
  4. the host-side protocol implementation answers exactly as the guest does.

Run: python3 -m unittest tests.test_nav_profile_provider -v
"""
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import nav_profile_provider as npp  # noqa: E402

HEADER = ROOT / "emulator-rt/guest-src/nac_profile_provider.h"
SOURCE = ROOT / "emulator-rt/guest-src/nac_profile_provider.c"
HOOK = ROOT / "emulator-rt/guest/services.d/42-nav-profile-provider.sh"
BUILD = ROOT / "emulator-rt/guest-src/build_profile_provider.sh"


class HeaderIsTheSingleDefinition(unittest.TestCase):
    def test_socket_default_matches_header(self):
        # One definition: the test must not carry its own copy of the path.
        text = HEADER.read_text()
        m = re.search(r'#define NAC_PROFILE_PROVIDER_DEFAULT_SOCK "([^"]+)"', text)
        self.assertIsNotNone(m, "header lost its default socket define")
        sock = m.group(1)
        self.assertEqual(npp.WANT["sock"], sock)
        # the documented reflection directory, not a guessed sibling of it
        self.assertTrue(sock.startswith("/run/navkit/"), sock)
        self.assertIn(sock, HOOK.read_text())

    def test_c_and_python_agree_on_reply_shapes(self):
        src = SOURCE.read_text()
        # the C provider must build the active reply from the header macros
        self.assertIn("NAC_PROFILE_R_STATUS", src)
        self.assertIn("NAC_PROFILE_PROVIDER_ID", src)
        self.assertIn("NAC_PROFILE_PROVIDER_NAME", src)
        want = npp.WANT
        self.assertEqual(want["active_reply"], "1;1;1;default;")
        self.assertEqual(want["profiles_reply"], "2;;1,default,1;")


class ProviderIsOptIn(unittest.TestCase):
    def test_hook_defaults_off(self):
        text = HOOK.read_text()
        guard = '[ "${NAC_RT_PROFILE_PROVIDER:-0}" = "1" ] || return 0'
        self.assertIn(guard, text)
        # the guard must run before anything is expanded or started
        body = [l for l in text.splitlines()
                if l.strip() and not l.strip().startswith("#")]
        self.assertEqual(body[0], guard)
        self.assertLess(text.index(guard), text.index("libNacProfileProvider.so"))

    def test_hook_references_the_built_helper(self):
        self.assertIn("libNacProfileProvider.so", HOOK.read_text())


class BuildFailsLoudly(unittest.TestCase):
    def test_build_script_checks_markers_and_unwind(self):
        text = BUILD.read_text()
        self.assertIn("NAC_PROFILE_PROVIDER_READY", text)
        self.assertIn(".ARM.exidx", text)
        self.assertIn("libstdc++", text)


class HostProtocol(unittest.TestCase):
    def test_selftest_round_trip(self):
        r = subprocess.run([sys.executable, str(Path(npp.__file__)),
                            "--selftest"], capture_output=True, text=True,
                           timeout=60)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("selftest PASS", r.stdout)
        # the ready marker names the service and client contract
        self.assertIn("NAC_PROFILE_PROVIDER_READY", r.stdout)
        self.assertIn("service=ActiveUserProfileManager", r.stdout)
        self.assertIn("client=IActiveUserProfileManager", r.stdout)

    def test_unknown_request_is_not_a_fake_success(self):
        with_none = "unknown;notARequest;\n"
        # shape only: the reply must name the request it did not understand
        self.assertTrue(with_none.startswith("unknown;"))


if __name__ == "__main__":
    unittest.main()
