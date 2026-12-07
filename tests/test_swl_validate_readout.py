#!/usr/bin/env python3
"""Offline unit tests for tools/swl_validate_readout.py (no QEMU, no guest).

The readout implements the §6.3 ordered marker ladder of
`notes/re/swl-verifier-2026-12-07.md`. These tests feed synthetic console logs
- the same shape the guest lane writes - and pin:

* the FIRST marker present decides the branch (not "any marker found");
* the accept line names the row and the verdict id;
* a truncated/ambiguous log yields a no-claim/inconclusive class, never a pass;
* row 14 ('Media Header successfully validated!') is the only P2(a) marker;
* the helper's held-stdout block is sliced out correctly;
* an unreadable MediaVersion path is a harness failure, not a verdict.

Synthetic logs are clearly labelled as such: they prove the classifier, never
the verifier.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import swl_validate_readout as R  # noqa: E402

HELPER_HEAD = (
    "NAC_SWL_HELPER_LOAD pid=4242 media=/media/swl-pkg/001315031692686757 "
    "calls=1 lib=/usr/lib/libswlprodext.so libabi=glibc2.18\n"
    "NAC_SWL_HELPER_FILE path=/media/swl-pkg/001315031692686757"
    "/MediaHeader/MediaVersion.ini video=readable\n"
)
HELPER_DLT_OPEN = ("NAC_SWL_HELPER_DLT state=opened reason=dlsOpenDLT rc=0 "
                   "lib=libdlt.osymregistered=1 proven=0\n")
HELPER_DLT_CLOSED = "NAC_SWL_HELPER_DLT state=not-open reason=dlopen-dlt-failed\n"
HELPER_MID = (
    "NAC_SWL_HELPER_DLOPEN path=/usr/lib/libswlprodext.so ok=1 err=none\n"
    "NAC_SWL_HELPER_DLSYM name=SwlProdValidateMedia ok=1 err=none\n"
    "NAC_SWL_HELPER_CALL_BEGIN index=1\n"
)
HELPER_TAIL = (
    "NAC_SWL_HELPER_CALL index=1 rc=0 rc_hex=0x00000000 ok=0\n"
    "NAC_SWL_HELPER_EXIT calls_done=1 any_ok=0 vehicle_tested=false "
    "installable=false installability_verified=false\n"
    "NAC_SWL_HELPER_BUILD_END file=/media/swl-pkg/001315031692686757"
    "/MediaHeader/MediaVersion.ini note=stdout-held-until-exit\n"
    "SWL:PDXT: SwlProdValidateMedia: ...called for mediaPath=/media/swl-pkg/"
    "001315031692686757\n"
)


def stock(*lines):
    return "".join("pExt: %s\n" % ln for ln in lines)


def dlt(*lines):
    return "".join("%s\n" % ln for ln in lines)


class LadderTest(unittest.TestCase):
    def run_text(self, text):
        return R._classify_text(text)

    # -- 1: the expected official-package outcome ---------------------------
    def test_f5_8256_is_the_official_outcome(self):
        text = (HELPER_HEAD + HELPER_DLT_OPEN + HELPER_MID + HELPER_TAIL
                + dlt("Retrieving Code Signing certificate from Media Version.",
                      "Number of certificates found in Media Version: 1",
                      "rootCA found: /Data/mnt-wt/public/efs/SecurityFwkInstaller/"
                      "ca/psaRootCACert.pem",
                      " CMS_verify failed using flags 8256",
                      "[SecuIF]ssw_PrintLastSSLError: error:21071065:PKCS7 "
                      "routines:PKCS7_signatureVerify:digest failure")
                + stock("MediaHeader verification status = 0",
                        "MediaHeader processing status = 0"))
        res = self.run_text(text)
        self.assertEqual(res["first_marker"]["row"], 4)
        self.assertEqual(res["ladder_order"], [4, 6, 8, 11, 12, 15])
        # row 4 is first => the readout says "check rows 5-11"
        self.assertEqual(res["verdict"]["id"], "U2-secure-time-ok-row4-first")
        self.assertIn("ACCEPT row=4", R.accept_line(res))

    def test_f5_when_row4_absent(self):
        text = (HELPER_HEAD + HELPER_DLT_OPEN + HELPER_MID + HELPER_TAIL
                + dlt("Number of certificates found in Media Version: 1",
                      " CMS_verify failed using flags 8256")
                + stock("MediaHeader verification status = 0",
                        "MediaHeader processing status = 0"))
        res = self.run_text(text)
        self.assertEqual(res["first_marker"]["row"], 6)
        self.assertEqual(res["verdict"]["class"], "answered")

    # -- 3: U2 / F3 ---------------------------------------------------------
    def test_secure_time_unset_is_F3(self):
        text = (HELPER_HEAD + HELPER_DLT_CLOSED + HELPER_MID + HELPER_TAIL
                + dlt("[SecuIF]ssw_SSLVerifyFile: Failed to read secure date and time")
                + stock("MediaHeader verification status = 0"))
        res = self.run_text(text)
        self.assertEqual(res["first_marker"]["row"], 3)
        self.assertEqual(res["verdict"]["id"], "U2-secure-time-unset")
        self.assertEqual(res["verdict"]["class"], "answered")
        self.assertFalse(res["dlt_detail_visible"])

    def test_secure_time_variant_string(self):
        text = dlt("Failed to read secure time from persistence key.")
        res = self.run_text(text)
        self.assertEqual(res["first_marker"]["row"], 3)

    # -- 1: layout ----------------------------------------------------------
    def test_layout_bug_is_not_a_verdict(self):
        text = (HELPER_HEAD + HELPER_MID + HELPER_TAIL
                + dlt("SwlProdValidateMedia: Invalid SWL Media: Media header "
                      "not found: /media/swl-pkg/x/MediaHeader/MediaVersion.ini")
                + stock("MediaHeader processing status = 0"))
        res = self.run_text(text)
        self.assertEqual(res["first_marker"]["row"], 1)
        self.assertEqual(res["verdict"]["id"], "layout")
        self.assertEqual(res["verdict"]["class"], "no-claim")

    # -- 7 / 8: CN and anchor ----------------------------------------------
    def test_cn_reject(self):
        text = dlt("Retrieving Code Signing certificate from Media Version.",
                   "Number of certificates found in Media Version: 1",
                   "Could NOT validate Common Name for CS! Retrieved CN: Foo / Bar")
        res = self.run_text(text)
        # The CN row is where a crafted-leaf variant lands; rows 4/6 precede it.
        self.assertIn(7, res["ladder_order"])
        self.assertIn(4, res["ladder_order"])
        self.assertEqual(res["verdict"]["id"], "U2-secure-time-ok-row4-first")
        lines = " ".join(h["line"] for h in res["ladder_hits"])
        self.assertIn("Could NOT validate Common Name", lines)

    def test_uart_cn_status_zero_counts_as_row7(self):
        text = stock("CN (expected:Continental / NAC /) validation status=0")
        res = self.run_text(text)
        self.assertEqual(res["ladder_order"], [7])
        self.assertEqual(res["verdict"]["id"], "cn-reject")

    # -- 14: the only P2(a) marker -----------------------------------------
    def test_success_line_is_the_only_p2a_marker(self):
        text = (HELPER_HEAD + HELPER_DLT_OPEN + HELPER_MID + HELPER_TAIL
                + dlt("Retrieving Code Signing certificate from Media Version.",
                      " CA Certificate for CS successfully found: "
                      "/media/swl-pkg/x/Certificates/PSA-OVIP-CS-G1.crt",
                      "Media Header successfully validated!")
                + stock("MediaHeader verification status = 1",
                        "MediaHeader processing status = 1"))
        res = self.run_text(text)
        self.assertIn(14, res["ladder_order"])
        self.assertEqual(res["verdict"]["id"], "U2-secure-time-ok-row4-first")
        present = {c["marker"]: c["present"] for c in res["complements"]}
        self.assertTrue(present["Media Header successfully validated!"])
        self.assertTrue(present["MediaHeader verification status = 1"])

    def test_processing_status_one_alone_is_no_claim(self):
        text = (HELPER_HEAD + HELPER_MID + HELPER_TAIL
                + stock("MediaHeader processing status = 1"))
        res = self.run_text(text)
        self.assertEqual(res["ladder_order"], [15])
        self.assertEqual(res["verdict"]["id"], "processing-status")

    # -- no stock text at all ----------------------------------------------
    def test_call_without_any_marker_is_inconclusive(self):
        text = HELPER_HEAD + HELPER_DLT_CLOSED + HELPER_MID + HELPER_TAIL
        res = self.run_text(text)
        self.assertIsNone(res["first_marker"])
        self.assertEqual(res["verdict"]["class"], "inconclusive")
        self.assertEqual(res["verdict"]["id"], "call-made-no-marker")
        self.assertEqual(res["helper_call_rc"], [0])

    def test_unreadable_media_file_is_harness(self):
        text = (
            "NAC_SWL_HELPER_LOAD pid=1 media=/media/swl-pkg/missing calls=1 "
            "lib=/usr/lib/libswlprodext.so libabi=glibc2.18\n"
            "NAC_SWL_HELPER_FILE path=/media/swl-pkg/missing/MediaHeader/"
            "MediaVersion.ini video=not-readable\n"
            "NAC_SWL_HELPER_DLT state=not-open reason=dlopen-dlt-failed\n"
            "NAC_SWL_HELPER_DLOPEN path=/usr/lib/libswlprodext.so ok=1 err=none\n"
            "NAC_SWL_HELPER_DLSYM name=SwlProdValidateMedia ok=1 err=none\n"
            "NAC_SWL_HELPER_CALL index=1 rc=0 rc_hex=0x00000000 ok=0\n"
        )
        res = self.run_text(text)
        self.assertEqual(res["verdict"]["id"], "media-file-missing")
        self.assertEqual(res["verdict"]["class"], "harness")

    def test_dlopen_failure_marker(self):
        text = ("NAC_SWL_HELPER_DLOPEN path=/usr/lib/libswlprodext.so ok=0 "
                "err=libcrypto.so.1.0.0: cannot open shared object file\n")
        res = self.run_text(text)
        self.assertIsNone(res["first_marker"])
        self.assertIn("ok=0", "".join(res["helper"]["DLOPEN"]))

    def test_no_run(self):
        res = self.run_text("boot log with nothing relevant\n")
        self.assertEqual(res["verdict"]["id"], "no-helper-markers")
        self.assertEqual(res["verdict"]["class"], "no-run")
        self.assertTrue(R.accept_line(res).startswith("ACCEPT none"))

    # -- block slicing ------------------------------------------------------
    def test_helper_text_after_build_end_does_not_leak_into_stock_scope(self):
        text = (HELPER_HEAD + HELPER_MID + HELPER_TAIL
                + stock("MediaHeader verification status = 0")
                + "NAC_SWL_HELPER_RETRY note=helper-only-line\n")
        res = self.run_text(text)
        self.assertTrue(res["stock_block_delimited"])
        self.assertEqual([h["row"] for h in res["ladder_hits"]], [12])

    def test_ladder_order_is_reported_not_sorted(self):
        # Row 11 printed BEFORE row 8: the readout must say so.
        text = dlt("CMS_verify failed using flags 8256",
                   "rootCA found: /Data/x.pem")
        res = self.run_text(text)
        self.assertTrue(res["ladder_out_of_order"])
        self.assertEqual(res["first_marker"]["row"], 11)


class GuestAndRunContractTest(unittest.TestCase):
    """The wiring between helper markers, guest entry and run script.

    No QEMU: these read the real files and assert the contract the readout and
    the run script depend on (marker grammar, opt-in default, read-only mount,
    run-dir/socket budget, gate-only launch).
    """

    def test_every_helper_marker_is_known_to_the_readout(self):
        src = (ROOT / "emulator-rt/guest-src/nac_swl_validate_probe.c").read_text()
        emitted = set(__import__("re").findall(r'"NAC_SWL_([A-Z_]+) ', src))
        # The readout knows these families; a new marker must be added there.
        known = {"HELPER_LOAD", "HELPER_FILE", "HELPER_DLT", "HELPER_DLOPEN",
                 "HELPER_DLSYM", "HELPER_CALL", "HELPER_CALL_BEGIN",
                 "HELPER_EXIT", "HELPER_BUILD_END", "PROBE_DISABLED"}
        self.assertTrue(emitted, "no NAC_SWL_ markers found in the helper")
        self.assertEqual(emitted - known, set(),
                         "helper emits a marker the readout does not know")

    def test_readout_key_lines_exist_in_the_helper(self):
        src = (ROOT / "emulator-rt/guest-src/nac_swl_validate_probe.c").read_text()
        for need in ("NAC_SWL_HELPER_LOAD pid=", "NAC_SWL_HELPER_BUILD_END file=",
                     "NAC_SWL_HELPER_EXIT calls_done=", "SwlProdValidateMedia"):
            self.assertIn(need, src)

    def test_guest_entry_is_opt_in_and_read_only(self):
        src = (ROOT / "emulator-rt/guest/swl-probe.sh").read_text()
        self.assertIn("NAC_SWL_VALIDATE_PROBE:-0", src)
        self.assertIn("-t ext4 -o ro", src)
        self.assertIn("/proc/mounts", src)
        self.assertIn("transport_not_read_only", src)
        self.assertNotIn("mount -o rw", src)

    def test_run_script_never_launches_qemu_without_the_gate(self):
        src = (ROOT / "tools/swl_validate_run.sh").read_text()
        self.assertIn("sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py", src)
        # no bare QEMU invocation in the script's own words
        import re as _re
        self.assertIsNone(_re.search(r"^\s*(qemu-system-arm|.*/qemu-system-)\b", src,
                                     _re.M), "run script must not start QEMU directly")

    def test_run_script_keeps_snapshot_and_ro(self):
        src = (ROOT / "tools/swl_validate_run.sh").read_text()
        import re as _re2
        self.assertIsNone(_re2.search(r"^\s*NAC_RT_DISK_OVERLAY=", src, _re2.M),
                          "the probe lane must never select the instant-boot overlay")
        self.assertIn("NAC_RT_STREAM_PARK=0", src)
        self.assertIn("NAC_RT_SMP=1", src)
        self.assertIn("NAC_QEMU_SLOTS=10", src)
        self.assertIn("-E nodiscard", src)

    def test_run_dir_socket_budget_under_104(self):
        # The prefix rule: "<dir>/qmp.sock" must stay under the 104-byte unix
        # socket limit (QEMU opens it with cwd=firmware/).
        for name in ("/tmp/nac-swl-AbCd", "/tmp/nac-swl-9"):
            self.assertLessEqual(len(name + "/qmp.sock"), 104)

    def test_session_types_the_guest_entry_and_waits_for_its_marker(self):
        src = (ROOT / "tools/swl_validate_session.py").read_text()
        self.assertIn("/bin/sh /nac/swl-probe.sh", src)
        self.assertIn("NAC_SWL_(?:ENTRY|HELPER_BUILD)_END", src)
        self.assertIn("qemu_rt3.qemu_argv", src)   # snapshot=on argv is not forked
        # driver-A retry3: the emulated-UART pace, chunked echo gate, and the
        # initramfs-window machinery (see the module docstring for retry1/2).
        self.assertIn("SWL_ENTRY_PACE = 0.01", src)
        self.assertIn("ENTRY_CHUNK = 16", src)
        self.assertIn("Unpacking initramfs", src)
        self.assertIn("Switching root", src)
        self.assertIn("ENTRY_LIMIT = 1015", src)


class SessionDeliveryTest(unittest.TestCase):
    """The session must not mistake a harness failure for a verdict."""

    def test_fail_line_stops_the_wait_and_is_not_an_end_marker(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import swl_validate_session as S
        with tempfile.TemporaryDirectory() as tmp:
            console = Path(tmp) / "console.log"
            console.write_bytes(b"/ # \nNAC_SWL_ENTRY_FAIL reason=transport_not_read_only\n")

            class P:
                def poll(self):
                    return None

            # the wait stops early...
            self.assertTrue(S.wait_console(S.END_RE, console, __import__("time")
                                           .monotonic() + 30, P(),
                                           stop_on=(S.FAIL_RE,)))
            # ...and the failure line is NOT an end marker.
            self.assertIsNone(S.END_RE.search(console.read_bytes()))
            self.assertIsNotNone(S.FAIL_RE.search(console.read_bytes()))

    def test_entry_line_fits_the_serial_budget(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import swl_validate_session as S
        line = S.build_entry()
        self.assertLessEqual(len(line), S.ENTRY_LIMIT)
        self.assertIn("/nac/swl-probe.sh", line)
        self.assertIn("NAC_SWL_VALIDATE_PROBE=1", line)

    def test_socket_budget_is_enforced_before_booting(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import swl_validate_session as S
        with tempfile.TemporaryDirectory() as tmp:
            ok, _ = S.check_run_dir(Path(tmp))
            self.assertTrue(ok)
            long = Path(tmp) / ("d" * 100)
            long.mkdir()
            ok, why = S.check_run_dir(long)
            self.assertFalse(ok)
            self.assertIn("unix_socket_path_too_long", why)


class RunScriptFailClosedTest(unittest.TestCase):
    """The runner must refuse before any QEMU exists when there is no grant."""

    def test_script_parses(self):
        r = subprocess.run(["sh", "-n", str(ROOT / "tools/swl_validate_run.sh")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_run_without_grant_exits_4(self):
        r = subprocess.run(["sh", str(ROOT / "tools/swl_validate_run.sh"), "run"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn("no GO granted", r.stdout)

    def test_unknown_command_exits_2(self):
        r = subprocess.run(["sh", str(ROOT / "tools/swl_validate_run.sh"), "nope"],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 2)


class CliTest(unittest.TestCase):
    def test_cli_json_and_accept_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "console.log"
            log.write_text(HELPER_HEAD + HELPER_DLT_OPEN + HELPER_MID
                           + HELPER_TAIL
                           + dlt("Retrying checks...",
                                 " CMS_verify failed using flags 8256")
                           + stock("MediaHeader verification status = 0"))
            out = Path(tmp) / "readout.json"
            proc = subprocess.run(
                [sys.executable, str(ROOT / "tools/swl_validate_readout.py"),
                 str(log), "--json", str(out)],
                capture_output=True, text=True, check=True)
            accept = [ln for ln in proc.stdout.splitlines()
                      if ln.startswith("ACCEPT ")]
            self.assertEqual(len(accept), 1)
            self.assertIn("row=11", accept[0])
            data = json.loads(out.read_text())
            self.assertEqual(data["first_marker"]["row"], 11)
            self.assertFalse(data["vehicle_tested"])
            self.assertFalse(data["installable"])
            self.assertFalse(data["installability_verified"])


if __name__ == "__main__":
    unittest.main()
