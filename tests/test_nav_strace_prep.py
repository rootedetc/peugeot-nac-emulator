#!/usr/bin/env python3
"""Offline tests for the nav-strace prep (B5 / NDS dataset question).

Everything here runs without QEMU, firmware writes or a slot: the readout
classifier is exercised on synthetic logs, the spy/wiring is checked
structurally, and the runner is checked to be fail-closed without a grant.
Runtime proof is a separate gated step; the exact command is in
notes/nav-strace-prep-2026-12-06.md.

Run: python3 -m unittest tests.test_nav_strace_prep -v
"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))

import nav_strace_readout as readout  # noqa: E402

ROOT_LINE = "NAV_SPY_ROOT path=/media/nav/map/ROOT.NDS result={res}"
SPY_LOAD = "NAV_SPY_LOAD pid=3605 log=/tmp/nav-open-spy.log"
REG_LINE = ("NAV_SPY_REG phase={phase} base=0x37970000 storage=0x3ab47344 "
            "obj=0x3a427cd0 w0=0x37c739dc w1=0x0 w2=0x0 w3=0x0")


def classify(text: str) -> dict:
    return readout.classify(text)


class TestQ1RootNds(unittest.TestCase):
    def test_enoent_is_a_negative_not_an_inconclusive(self):
        rep = classify("\n".join([SPY_LOAD, ROOT_LINE.format(res="enoent")]))
        self.assertEqual(rep["answers"]["q1_root_nds_open"]["answer"], "no:ENOENT")
        # Q2/Q3 are separate observations and may still be open in the same run.
        self.assertEqual(
            {q["question"] for q in rep["open_questions_remaining"]},
            {"q2_registry_slot0", "q3_navkit_socket"})

    def test_opened_and_read_reports_bytes(self):
        text = "\n".join([
            SPY_LOAD, ROOT_LINE.format(res="ok"),
            "NAV_SPY_READ fd=9 kind=pread64 bytes=1024 total=1024",
            "NAV_SPY_READ fd=9 kind=pread64 bytes=512 total=1536",
        ])
        ans = classify(text)["answers"]["q1_root_nds_open"]
        self.assertEqual(ans["answer"], "yes:opened")
        self.assertEqual(ans["read_bytes_total"], 1536)
        self.assertIn("consumed the file", ans["detail"])

    def test_opened_but_no_read_is_distinguished(self):
        text = "\n".join([SPY_LOAD, ROOT_LINE.format(res="ok")])
        ans = classify(text)["answers"]["q1_root_nds_open"]
        self.assertEqual(ans["answer"], "yes:opened")
        self.assertEqual(ans["read_bytes_total"], 0)
        self.assertIn("zero bytes", ans["detail"])

    def test_open_error_carries_errno_name(self):
        text = "\n".join([SPY_LOAD,
                          ROOT_LINE.format(res="error") + " errno=13"])
        ans = classify(text)["answers"]["q1_root_nds_open"]
        self.assertEqual(ans["answer"], "yes:error(errno=13:EACCES)")

    def test_missing_spy_is_inconclusive_never_a_pass(self):
        rep = classify("NAC_TILE_NAV_STACK launch=NavKitApp")
        self.assertEqual(rep["answers"]["q1_root_nds_open"]["answer"],
                         "inconclusive:spy_not_loaded")
        self.assertTrue(rep["open_questions_remaining"])

    def test_launcher_preload_without_spy_load_is_attributed(self):
        """A requested preload that never initialised is not 'never arrived'."""
        rep = classify("NAC_TILE_NAV_SPY preload=/tmp/nac/libNacNavOpenSpy.so "
                       "registry=1\nNAC_TILE_NAV_STACK launch=NavKitApp")
        self.assertEqual(rep["answers"]["q1_root_nds_open"]["answer"],
                         "inconclusive:spy_preload_not_loaded")
        self.assertTrue(rep["supporting"]["nav_spy_preload"])
        self.assertIn("NAV_SPY_LOAD", rep["answers"]["q1_root_nds_open"]["detail"])

    def test_missing_artifact_is_not_misread_as_switch_off(self):
        rep = classify("NAC_TILE_NAV_SPY_MISSING switch=1 "
                       "path=/tmp/nac/libNacNavOpenSpy.so")
        self.assertEqual(rep["answers"]["q1_root_nds_open"]["answer"],
                         "inconclusive:spy_artifact_missing")
        self.assertTrue(rep["supporting"]["nav_spy_missing"])

    def test_diag_env_failure_is_attributed(self):
        rep = classify("NAC_RT_TILE_DIAG_WRITE_MISSING "
                       "helper=/tmp/nac/nac-tile-diag-env.sh")
        self.assertEqual(rep["answers"]["q1_root_nds_open"]["answer"],
                         "inconclusive:spy_diag_env_problem")
        self.assertTrue(rep["supporting"]["nav_spy_diag_problem"])

    def test_spy_loaded_without_root_event_says_so(self):
        rep = classify("\n".join([
            SPY_LOAD,
            "NAV_SPY_OPEN kind=openat path=/media/nav/map/PSA.NKS flags=0x0 "
            "rc=7 errno=0 errno_name=? fd=7",
        ]))
        self.assertEqual(rep["answers"]["q1_root_nds_open"]["answer"],
                         "inconclusive:spy_loaded_no_root_event")

    def test_refused_staging_is_flagged_so_enoent_is_not_misread(self):
        """run5 on zeron/orch-nav-mapsd refused with missing_container; an
        ENOENT then says nothing about the dataset."""
        rep = classify("\n".join([
            SPY_LOAD, ROOT_LINE.format(res="enoent"),
            "NAC_OWNER_MAP_REFUSED reason=missing_container"]))
        ans = rep["answers"]["q1_root_nds_open"]
        self.assertEqual(ans["answer"], "no:ENOENT")
        self.assertEqual(ans["staging_refused"], "missing_container")
        self.assertIn("does NOT discriminate", ans["detail"])

    def test_successful_staging_is_reported_as_no_refusal(self):
        rep = classify("\n".join([
            SPY_LOAD, ROOT_LINE.format(res="ok"),
            "NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256=ab"]))
        self.assertEqual(rep["answers"]["q1_root_nds_open"]["staging_refused"],
                         "no")


class TestQ2Registry(unittest.TestCase):
    def test_two_phases_report_the_last_window(self):
        text = "\n".join([SPY_LOAD, ROOT_LINE.format(res="ok"),
                          REG_LINE.format(phase="open#1"),
                          REG_LINE.format(phase="open#2")
                          .replace("w1=0x0", "w1=0x3a474368")])
        ans = classify(text)["answers"]["q2_registry_slot0"]
        self.assertEqual(ans["answer"], "observed")
        self.assertEqual(ans["snapshots"], 2)
        self.assertEqual(ans["last_phase"], "open#2")
        self.assertEqual(ans["words"][1], "0x3a474368")

    def test_absent_snapshot_is_inconclusive(self):
        ans = classify(SPY_LOAD)["answers"]["q2_registry_slot0"]
        self.assertTrue(ans["answer"].startswith("inconclusive"))

    def test_unavailable_snapshot_does_not_crash_the_parser(self):
        text = "\n".join([
            SPY_LOAD,
            "NAV_SPY_REG phase=open#1 state=unavailable reason=no_proc_mem",
        ])
        ans = classify(text)["answers"]["q2_registry_slot0"]
        self.assertEqual(ans["answer"], "observed")  # a recorded observation
        self.assertIsNone(ans["words"][0])


class TestQ3Socket(unittest.TestCase):
    def test_absent_socket_marker(self):
        ans = classify("NO_NAVKIT_SOCKET / ls: /run/navkit: No such file") \
            ["answers"]["q3_navkit_socket"]
        self.assertEqual(ans["answer"], "absent")

    def test_echoed_diag_command_is_not_a_socket_line(self):
        command = ("chroot /mnt/root /bin/sh -c '... ss -lx ... "
                   "grep -a navkit || echo NO_NAVKIT_SOCKET ...'")
        ans = classify("SIX_NAV_SOCK\n" + command + "\nNO_NAVKIT_SOCKET\n") \
            ["answers"]["q3_navkit_socket"]
        self.assertEqual(ans["answer"], "absent")

    def test_ss_line_means_socket_seen(self):
        ans = classify("u_str LISTEN 0 5 /run/navkit 12345 * 6789") \
            ["answers"]["q3_navkit_socket"]
        self.assertEqual(ans["answer"], "socket_seen")

    def test_no_probe_is_inconclusive(self):
        ans = classify(SPY_LOAD)["answers"]["q3_navkit_socket"]
        self.assertTrue(ans["answer"].startswith("inconclusive"))


class TestSupportingFacts(unittest.TestCase):
    def test_dbus_calls_for_the_three_genkit_owned_names_are_counted(self):
        text = "\n".join([
            "NAC_DBUS_CALL svc=org.genivi.mapviewer.Session "
            "path=/org/genivi/mapviewer/Session "
            "iface=org.genivi.mapviewer.Session method=CreateSession",
            "NAC_DBUS_CALL svc=org.genivi.mapviewer.Session "
            "path=/org/genivi/mapviewer/Session "
            "iface=org.genivi.mapviewer.Session method=CreateSession",
            "NAC_DBUS_CALL svc=com.tomtom.mapdataaccess.MapDataAccessControl "
            "path=/com/tomtom/mapdataaccess/MapDataAccessControl "
            "iface=com.tomtom.mapdataaccess.MapDataAccessControl method=GetMapData",
        ])
        sup = classify(text)["supporting"]
        self.assertEqual(
            sup["dbus_calls"]["org.genivi.mapviewer.Session"]["CreateSession"], 2)
        self.assertIn("GetMapData",
                      sup["dbus_calls"]
                      ["com.tomtom.mapdataaccess.MapDataAccessControl"])

    def test_owner_map_and_exit_markers_land_in_supporting(self):
        text = "\n".join([
            "NAC_OWNER_MAP_READY target=/media/nav/map ro=1 manifest_sha256=e15a0849",
            "NAC_TILE_APP_EXIT tile=nav rc=139 secs=101",
            "SIX nav open pixels=0",
        ])
        sup = classify(text)["supporting"]
        self.assertEqual(len(sup["owner_map_ready"]), 1)
        self.assertEqual(len(sup["app_exit"]), 1)
        self.assertEqual(len(sup["pixels"]), 1)


class TestSpySourceContract(unittest.TestCase):
    """The C spy and its launcher wiring must stay in sync with the parser."""

    @classmethod
    def setUpClass(cls):
        cls.src = (REPO / "emulator-rt/guest-src/nac_nav_open_spy.c").read_text()
        cls.build = (REPO / "emulator-rt/guest-src/build_nav_open_spy.sh").read_text()
        cls.tile = (REPO / "emulator-rt/guest/nac-tile-apps.sh").read_text()
        cls.hmi = (REPO / "emulator-rt/guest/hmi-start.sh").read_text()
        cls.evidence = (REPO / "emulator-rt/guest/nac-evidence.sh").read_text()

    def test_every_marker_the_parser_reads_is_emitted(self):
        for marker in ("NAV_SPY_LOAD", "NAV_SPY_OPEN", "NAV_SPY_ROOT",
                       "NAV_SPY_READ", "NAV_SPY_REG"):
            self.assertIn(marker, self.src, marker)
            self.assertRegex(self.src, re.escape(marker) + r"[^(]*\(")

    def test_root_marker_uses_the_canonical_path_and_result_vocabulary(self):
        self.assertIn("/media/nav/map/ROOT.NDS", self.src)
        self.assertIn('"enoent"', self.src)
        self.assertIn('"error"', self.src)
        self.assertIn('"ok"', self.src)

    def test_registry_window_is_pinned_to_the_nav_artifacts(self):
        self.assertIn("0x3ab47344", self.src)
        self.assertIn("0x37970000", self.src)
        self.assertIn("ff996fbea0c7b42dcdf6fb3384eef885b2b69f5c130c6e42969ff762fad3950e",
                      self.src)

    def test_spy_is_data_only_and_opt_in(self):
        self.assertIn("NAC_NAV_OPEN_SPY", self.src)
        for token in ("rgb", "pixel", "eglSwapBuffers", "QImage"):
            self.assertNotIn(token, self.src, token)
        self.assertIn("NAC_NAV_OPEN_SPY", self.tile)
        self.assertIn("libNacNavOpenSpy.so", self.tile)

    def test_launcher_preload_is_gated_and_reaches_both_engines(self):
        self.assertIn('"${NAC_RT_NAV_OPEN_SPY:-0}" = "1"', self.tile)
        # NavKitApp and GenKit, fake-unit and plain branches. The plain
        # branches used to omit $nac_ld, so the switch arrived but the .so was
        # never preloaded (spy_not_loaded in the 2026-12-06 readout).
        self.assertEqual(self.tile.count('$nac_spy_env $nac_conf_env "$navkit_bin"'), 2)
        self.assertEqual(self.tile.count('$nac_spy_env $nac_conf_env "$genkit_bin"'), 2)
        self.assertEqual(self.tile.count("$nac_ld"), 10,
                         "guard + spy append + pcl guard/append + conf guard/append + four launch words")
        self.assertIn('"${NAC_RT_NAV_CONF_STORE:-0}" = "1"', self.tile)
        self.assertIn("NAC_RT_NAV_OPEN_SPY", self.hmi)
        self.assertIn("NAC_RT_TILE_DIAG_WRITE", self.hmi)

    def test_evidence_prints_the_spy_log(self):
        self.assertIn("SIX_NAV_SPY", self.evidence)
        self.assertIn("/tmp/nav-open-spy.log", self.evidence)

    def test_build_script_matches_the_guest_abi_recipe(self):
        for token in ("arm-linux.3.10.0-gnueabihf.2.18", "-nostdlib",
                      "ld.lld", "libdl-2.18.so", "libc.so.6"):
            self.assertIn(token, self.build)
        self.assertIn("emulator-rt/guest/libNacNavOpenSpy.so", self.build)


class TestRunnerFailClosed(unittest.TestCase):
    def test_script_parses(self):
        r = subprocess.run(["sh", "-n", str(REPO / "tools/nav_strace_run.sh")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_run_without_grant_exits_4_and_never_touches_a_gate(self):
        r = subprocess.run(["sh", str(REPO / "tools/nav_strace_run.sh"), "run"],
                           capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn("NAV_STRACE_NO_GO", r.stdout)
        self.assertNotIn("qemu-gate: acquired", r.stdout + r.stderr)

    def test_bad_slot_is_rejected_before_any_run(self):
        r = subprocess.run(
            ["sh", str(REPO / "tools/nav_strace_run.sh"), "run", "--go", "9"],
            capture_output=True, text=True, cwd=REPO)
        self.assertEqual(r.returncode, 2)
        self.assertIn("bad --go slot", r.stdout)

    def test_runner_calls_qemu_only_through_the_gate(self):
        text = (REPO / "tools/nav_strace_run.sh").read_text()
        self.assertIn("sh tools/qemu_gate.sh", text)
        self.assertNotIn("qemu-system-arm ", text.replace(
            "command -v qemu-system-arm", ""))

    def test_runner_hashes_the_firmware_and_map_images(self):
        text = (REPO / "tools/nav_strace_run.sh").read_text()
        for token in ("rootfs_before", "rootfs_after", "owner_image_before",
                      "owner_image_after", "readonly=on"):
            self.assertIn(token, text, token)


class TestDiagEnvRouting(unittest.TestCase):
    def test_nav_open_spy_keys_ride_the_preamble(self):
        """Both spy switches must stay off the 1015-byte entry line (§B5 trap)."""
        import qemu_rt3
        pre, inline = qemu_rt3.split_diag_env({
            'NAC_RT_NAV_OPEN_SPY': '1',
            'NAC_RT_NAV_SPY_REGISTRY': '1',
            'NAC_RT_SMP': '1'})
        self.assertEqual(pre.get('NAC_RT_NAV_OPEN_SPY'), '1')
        self.assertEqual(pre.get('NAC_RT_NAV_SPY_REGISTRY'), '1')
        self.assertEqual(inline.get('NAC_RT_SMP'), '1')


class TestMapStagingIntegration(unittest.TestCase):
    """The nav-strace lane merged with zeron/orch-nav-fdt (2026-12-06).

    These checks pin the integration contract: both evidence blocks survive,
    the staging switches actually reach the tile shell, and a refused staging
    stops the run before a click instead of producing a misleading ENOENT.
    """

    @classmethod
    def setUpClass(cls):
        cls.tile = (REPO / "emulator-rt/guest/nac-tile-apps.sh").read_text()
        cls.hmi = (REPO / "emulator-rt/guest/hmi-start.sh").read_text()
        cls.evidence = (REPO / "emulator-rt/guest/nac-evidence.sh").read_text()
        cls.witness = (REPO / "tools/six_tile_witness.py").read_text()
        cls.runner = (REPO / "tools/nav_strace_run.sh").read_text()
        cls.qemu = (REPO / "tools/qemu_rt3.py").read_text()

    def test_evidence_keeps_the_fdt_counts_and_the_spy_block(self):
        self.assertIn("SIX_NAV_FDT", self.evidence)
        self.assertIn("SIX_NAV_SPY", self.evidence)
        self.assertEqual(self.evidence.count("SIX_NAV_SPY_END"), 1)

    def test_nav_stack_all_is_persisted_and_exported(self):
        """fdt run2 set NAC_RT_NAV_STACK_ALL=1 but the tile shell never saw it
        (0 NAC_TILE_NAV_EXTRA markers). Pin the missing wiring."""
        helper = (REPO / "emulator-rt/guest/nac-tile-diag-env.sh").read_text()
        self.assertIn("NAC_RT_NAV_STACK_ALL", helper)
        self.assertIn("export NAC_RT_NAV_WAIT_SECS NAC_RT_NAV_STACK_ALL",
                      helper)
        self.assertIn("export NAC_RT_VEHICLE_KIND NAC_RT_NAV_OPEN_SPY "
                      "NAC_RT_NAV_SPY_REGISTRY", helper)
        # Both directions must use the one shared key list, not a local copy.
        self.assertIn("nac_tile_diag_write", self.hmi)
        self.assertIn("nac_tile_diag_load", self.tile)
        self.assertIn('"${NAC_RT_NAV_STACK_ALL:-0}" = "1"', self.tile)

    def test_refused_staging_fails_closed_before_the_click(self):
        self.assertIn("owner-map-refused", self.witness)
        self.assertIn("SIX nav owner-map FAIL_CLOSED", self.witness)
        self.assertIn("return finish('owner-map-refused', False)", self.witness)
        self.assertIn("'owner-map-refused'", self.witness)  # no_claim tag set
        # The staging result must be machine-readable in summary.json.
        self.assertIn("summary['owner_map']", self.witness)

    def test_runner_ignores_other_lanes_qemus_but_counts_its_own(self):
        self.assertIn("lane_qemu_pids", self.runner)
        self.assertIn('*"$ROOT/"*', self.runner)
        self.assertIn("lane QEMU left behind", self.runner)
        self.assertNotIn('die 6 "QEMU left behind', self.runner)

    def test_runner_preflights_the_merged_wiring_and_snapshot_rule(self):
        for key in ("spy_diag_env", "spy_diag_reader",
                    "runtime_nav_spy_wiring", "nav_stack_all_env",
                    "spy_evidence",
                    "nav_fdt_evidence", "rootfs_snapshot",
                    "owner_wrapper_image", "owner_helper"):
            self.assertIn(f"ok {key}", self.runner, key)
        self.assertIn("grep -q 'snapshot=on'", self.runner)
        self.assertIn("SIX_BOOT_RETRIES", self.runner)

    def test_nav_persistence_switches_are_persisted_and_preamble(self):
        """REA 2026-12-06: the pre-NavKit PAS/PCL guard must travel the same
        diag-env path as the spy switches and stay off the 1015-byte line."""
        helper = (REPO / "emulator-rt/guest/nac-tile-diag-env.sh").read_text()
        self.assertIn("NAC_RT_NAV_PERSIST", helper)
        self.assertIn("NAC_RT_NAV_PCL_SPY", helper)
        self.assertIn("NAC_RT_NAV_CONF_STORE", helper)
        self.assertIn("export NAC_RT_NAV_PERSIST NAC_RT_NAV_PCL_SPY "
                      "NAC_RT_NAV_CONF_STORE", helper)
        self.assertIn("NAC_RT_NAV_PERSIST", self.tile)
        self.assertIn("NAC_RT_NAV_PCL_SPY", self.tile)
        self.assertIn("NAC_RT_NAV_CONF_STORE", self.tile)
        import qemu_rt3
        pre, inline = qemu_rt3.split_diag_env({
            'NAC_RT_NAV_PERSIST': '1',
            'NAC_RT_NAV_PCL_SPY': '1',
            'NAC_RT_NAV_CONF_STORE': '1',
            'NAC_RT_SMP': '1'})
        self.assertIn('NAC_RT_NAV_PERSIST', pre)
        self.assertIn('NAC_RT_NAV_PCL_SPY', pre)
        self.assertIn('NAC_RT_NAV_CONF_STORE', pre)
        self.assertIn('NAC_RT_SMP', inline)

    def test_spy_and_stack_switches_stay_off_the_entry_line(self):
        import qemu_rt3
        pre, inline = qemu_rt3.split_diag_env({
            'NAC_RT_NAV_OPEN_SPY': '1',
            'NAC_RT_NAV_SPY_REGISTRY': '1',
            'NAC_RT_NAV_STACK_ALL': '1'})
        self.assertIn('NAC_RT_NAV_OPEN_SPY', pre)
        self.assertIn('NAC_RT_NAV_SPY_REGISTRY', pre)
        self.assertIn('NAC_RT_NAV_STACK_ALL', inline)


class TestRootfsProbe(unittest.TestCase):
    def test_non_ext4_input_is_refused_readably(self):
        with tempfile.NamedTemporaryFile(delete=False) as fh:
            fh.write(b"not an ext4 image at all" * 100)
            path = fh.name
        try:
            r = subprocess.run(
                [sys.executable, str(REPO / "tools/nav_rootfs_probe.py"),
                 "--no-hash", "--image", path, "--path", "/usr/bin/strace"],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("NAV_ROOTFS_UNREADABLE", r.stderr)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
