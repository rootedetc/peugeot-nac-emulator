#!/usr/bin/env python3
"""Contract tests for the opt-in /dev/vuc_key HOME ingress (no QEMU).

The car's HOME key is a five-byte vehicle frame read by
`CommandManager`'s `CommandReader` from `/dev/vuc_key`. The node is created by
the shipped `oip/ntw.ko`, which the diagnostic lane never loaded; the
2026-12-06 spec-home-c run wrote the faithful frame successfully but the
master held no fd, so nothing consumed it.

These tests pin the three pieces that make the next observation
discriminating instead of a blind retry:

* `hmi-start.sh` loads the shipped module only under `NAC_RT_VUC_KEY=1`, and
  before the master starts;
* `nac-home-cmd.sh` writes exactly `{0f,01,24,05,01}` and refuses to report
  `sent=1` when the master has no `/dev/vuc_key` fd;
* the host forwards the knobs into the guest (`tools/qemu_rt3.py`).

The observation still needs the real guest: a successful write is not a HOME
pass, and the carousel's counted `requestShow` remains the only verdict.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
HOME_CMD = ROOT / "emulator-rt/guest/nac-home-cmd.sh"
HMI_START = ROOT / "emulator-rt/guest/hmi-start.sh"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"


class VucInjectorTest(unittest.TestCase):
    def setUp(self):
        self.text = HOME_CMD.read_text()

    def test_vuc_mode_is_opt_in_and_exact(self):
        self.assertIn('mode=${NAC_HOME_CMD_MODE:-dbus}', self.text)
        self.assertIn('vuc_node=${NAC_HOME_VUC_NODE:-/dev/vuc_key}', self.text)
        # the five bytes are written as octal escapes: 0f 01 24 05 01
        self.assertIn("printf '\\017\\001\\044\\005\\001' > \"$vuc_node\"",
                      self.text)
        self.assertIn("frame=0f01240501", self.text)

    def test_no_reader_cannot_claim_sent(self):
        self.assertIn('vuc_require_fd=${NAC_HOME_VUC_REQUIRE_FD:-1}', self.text)
        skip = self.text.index("NAC_TILE_HOME_VUC_SKIP")
        sent_ok = self.text.index(
            'NAC_TILE_HOME_CMD sent=1 command=5 client=vehicle-frame mode=vuc')
        self.assertLess(skip, sent_ok)
        # the fd is read from the shipped master's own /proc entry
        self.assertIn("/proc/$hp/fd", self.text)
        self.assertIn("grep -ac 'vuc_key'", self.text)

    def test_dbus_path_is_unchanged_when_vuc_is_off(self):
        self.assertIn(
            'spec="org.ovip.uifwk|/Public/Broker|'
            'org.ovip.uifwk.clientbroker.sltForceInputNotification',
            self.text)
        self.assertIn('NAC_TILE_HOME_CMD sent=1 command=$cmd client=$client '
                      'reply=ok', self.text)


class VucModuleLoadTest(unittest.TestCase):
    def setUp(self):
        self.text = HMI_START.read_text()

    def test_module_is_loaded_only_under_the_opt_in(self):
        self.assertIn('if [ "${NAC_RT_VUC_KEY:-0}" = "1" ]; then', self.text)
        # The stock module comes from the read-only rootfs; no module bytes are
        # added to the repo and no shipped file is written.
        self.assertIn("/lib/modules/*/kernel/oip/ntw.ko", self.text)
        self.assertIn('insmod "$ntw"', self.text)
        self.assertIn("NAC_RT_VUC_INSMOD", self.text)
        self.assertIn("NAC_RT_VUC_NODE", self.text)

    def test_load_is_before_the_master_start(self):
        load = self.text.index("NAC_RT_VUC_MODULE")
        master = self.text.index("start_master_guarded", load)
        self.assertLess(load, master)
        # and it is inside the master-start function, not after it
        func = self.text.rindex("start_master_guarded() {", 0, load)
        self.assertLess(func, load)

    def test_marker_reports_the_device_kind(self):
        self.assertIn('kind=char', self.text)
        self.assertIn("NAC_RT_VUC_NODE path=$node kind=$kind", self.text)


class HostForwardingTest(unittest.TestCase):
    def setUp(self):
        self.text = QEMU_RT3.read_text()

    def test_all_vuc_knobs_reach_the_guest(self):
        # NAC_RT_VUC_KEY is assembled as 'NAC_RT_' + name in the first loop;
        # the HOME knobs are forwarded verbatim in the second.
        self.assertIn("'VUC_KEY'", self.text)
        for knob in ("NAC_HOME_CMD_MODE", "NAC_HOME_VUC_NODE",
                     "NAC_HOME_VUC_REQUIRE_FD"):
            self.assertIn("'%s'" % knob, self.text, knob)


if __name__ == "__main__":
    unittest.main()
