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
