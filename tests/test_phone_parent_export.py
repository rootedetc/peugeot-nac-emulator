#!/usr/bin/env python3
"""Offline tests for the phone lane's parent-activation evidence export.

Wave 5 (2026-12-10): the phone parent observation. The launcher's bus replies
prove the parent (TelephonyService) lives, but they cannot show whether the
parent's own handler forwarded SetActivation to the plugin stand-in - that is
only in the parent's DLT records and in telephony.log
(notes/w5-fu2-phone-run15c-2026-12-09.md, "Where the activate request dies").
The export is read-only, bounded and filtered (the 2026-12-10 slot-3 climate
run showed a whole-file DLT export can never survive the serial console), and
it runs in the COMMON finish export only when a phone lane ran.

Tested here, no QEMU and no guest:

  * the guest side: nac-evidence.sh's phone_lane_export exports the filtered
    parent DLT frame + telephony.log only when the tile list names `phone`,
    and is a no-op (no lines at all) otherwise;
  * the filter default keeps exactly the activation-record tokens the parent
    logs (CPluginManagerHandler::SetActivation ... reqError = ...);
  * the host side: the established collector picks the frame up through the
    app-log channel and records the filter provenance as phone_dlt_filter.
"""
import base64
import hashlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import guest_artifact_export as G  # noqa: E402

EVIDENCE = REPO / "emulator-rt" / "guest" / "nac-evidence.sh"


def busybox_shim(dirpath: Path) -> Path:
    """A host stand-in for the guest's /bin/busybox applet calls."""
    real = shutil.which("sha256sum")
    shasum = shutil.which("shasum")
    if real:
        sha_line = 'exec sha256sum "$@"'
    elif shasum:
        sha_line = f'exec {shasum} -a 256 "$@"'
    else:  # pragma: no cover - every supported host has one
        raise unittest.SkipTest("no sha256sum/shasum on this host")
    bb = dirpath / "busybox"
    bb.write_text("#!/bin/sh\n"
                  "app=$1; shift\n"
                  'case "$app" in\n'
                  f"  sha256sum) {sha_line} ;;\n"
                  '  *) exec "$app" "$@" ;;\n'
                  "esac\n")
    bb.chmod(0o755)
    return bb


def guest_fn(src: str, name: str) -> str:
    """One top-level shell function from nac-evidence.sh, verbatim."""
    start = src.index(f"{name}() {{")
    end = src.index("\n}\n", start) + 3
    return src[start:end]


def log_frame(data: bytes, name: str, file_bytes: int,
              truncated: bool) -> str:
    """One guest-format log frame (mirrors nac-evidence.sh)."""
    b64 = base64.b64encode(data).decode()
    lines = [f"SIX_GUEST_LOG_BEGIN name={name} file_bytes={file_bytes} "
             f"export_bytes={len(data)} truncated={1 if truncated else 0} "
             f"sha256={hashlib.sha256(data).hexdigest()}"]
    lines += [f"SIX_GUEST_LOG_DATA name={name} seq={i:04d} {p}"
              for i, p in enumerate(
                  [b64[j:j + 1024] for j in range(0, len(b64), 1024)])]
    lines.append(f"SIX_GUEST_LOG_END name={name} status=ok")
    return "\n".join(lines) + "\n"


class GuestPhoneLaneExport(unittest.TestCase):
    """phone_lane_export, executed on the host against real files."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bb = busybox_shim(self.d)
        src = EVIDENCE.read_text()
        default = next(l for l in src.splitlines()
                       if l.startswith("PHONE_DLT_FILTER_DEFAULT="))
        self.fns = "\n".join(
            [default]
            + [guest_fn(src, n) for n in ("guest_log_export",
                                          "phone_dlt_export",
                                          "phone_lane_export")])
        self.dlt = self.d / "nac-dlt-receive.log"
        # One realistic activation record next to pure noise: the parent's
        # own handler log (the template the RE note reconstructed).
        self.dlt.write_text(
            "2010/12/13 noise line one\n"
            "TSO CPluginManagerHandler::SetActivation( phoneID = "
            "/com/contiautomotive/Telephony/BtObject0, activ = 1, "
            "reqError = 0 )\n"
            "2010/12/13 noise line two\n"
            "TSO CPluginManagerHandler::GetActivation( phoneID = x )\n"
            "2010/12/13 noise line three\n")
        self.work = self.d / "tile-apps"
        self.work.mkdir()
        (self.work / "telephony.log").write_text(
            "NAC_TILE_PHONE_STACK launch=TelephonyService\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_lane(self, tile: str, tiles: str = None) -> subprocess.CompletedProcess:
        script = self.d / "run.sh"
        tiles_line = "" if tiles is None else f"SIX_APP_LOG_TILES='{tiles}'\n"
        script.write_text(
            f"NAC_TILE_BUSYBOX='{self.bb}'\n"
            f"WORK='{self.work}'\n"
            f"DLT='{self.dlt}'\n"
            f"{tiles_line}"
            f"{self.fns}\n"
            f"phone_lane_export '{tile}'\n")
        return subprocess.run(["sh", str(script)], capture_output=True,
                              text=True, timeout=180)

    def test_phone_tile_exports_filtered_dlt_and_telephony_log(self):
        r = self.run_lane("phone")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_PHONE_DLT_FILTER mode=filtered-tail "
                      "keep_bytes=262144", r.stdout)
        self.assertIn(f"source={self.dlt}", r.stdout)
        self.assertIn("pattern=CPluginManagerHandler|", r.stdout)
        self.assertIn(f"SIX_APP_LOG_SOURCE name=nac-dlt-receive.log "
                      f"path={self.dlt}", r.stdout)
        self.assertIn(f"SIX_APP_LOG_SOURCE name=telephony.log "
                      f"path={self.work}/telephony.log", r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        kept = man["files"]["nac-dlt-receive.log"]
        self.assertEqual(kept["status"], "exported")
        # Filtered: only the two activation records survive, the noise does
        # not, and the frame is the tail of the KEPT lines (file_bytes is the
        # true source size, truncated=1).
        body = (self.d / "app-logs" / "nac-dlt-receive.log").read_text()
        self.assertIn("reqError = 0", body)
        self.assertIn("GetActivation", body)
        self.assertNotIn("noise line", body)
        self.assertTrue(kept["truncated"])
        self.assertEqual(kept["file_bytes"], len(self.dlt.read_bytes()))
        tel = man["files"]["telephony.log"]
        self.assertEqual(tel["status"], "exported")
        self.assertFalse(tel["truncated"])
        self.assertIn("launch=TelephonyService",
                      (self.d / "app-logs" / "telephony.log").read_text())

    def test_non_phone_tile_exports_nothing(self):
        for tile, tiles in (("media", "media"), ("drive", "media,drive"),
                            ("unknown", None)):
            with self.subTest(tile=tile, tiles=tiles):
                r = self.run_lane(tile, tiles)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("SIX_PHONE_DLT_FILTER", r.stdout)
                self.assertNotIn("SIX_GUEST_LOG_BEGIN", r.stdout)
                self.assertNotIn("telephony.log", r.stdout)

    def test_missing_telephony_log_is_absent_not_empty(self):
        (self.work / "telephony.log").unlink()
        r = self.run_lane("phone")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_GUEST_LOG_ABSENT name=telephony.log", r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        self.assertEqual(man["files"]["telephony.log"]["status"], "absent")

    def test_dlt_filter_matching_nothing_is_an_empty_verified_frame(self):
        self.dlt.write_text("only noise\n")
        r = self.run_lane("phone")
        self.assertEqual(r.returncode, 0, r.stderr)
        man = G.export_app_logs(r.stdout, self.d)
        rec = man["files"]["nac-dlt-receive.log"]
        self.assertEqual(rec["status"], "exported")
        self.assertEqual(rec["bytes"], 0)

    def test_pattern_and_cap_knobs_are_honoured(self):
        script = self.d / "run.sh"
        script.write_text(
            f"NAC_TILE_BUSYBOX='{self.bb}'\n"
            f"WORK='{self.work}'\n"
            f"DLT='{self.dlt}'\n"
            "SIX_APP_LOG_TILES='phone'\n"
            "SIX_PHONE_DLT_PATTERN='reqError'\n"
            "SIX_PHONE_DLT_MAX=64\n"
            f"{self.fns}\n"
            "phone_lane_export 'phone'\n")
        r = subprocess.run(["sh", str(script)], capture_output=True,
                           text=True, timeout=180)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("keep_bytes=64", r.stdout)
        self.assertIn("pattern=reqError", r.stdout)
        man = G.export_app_logs(r.stdout, self.d)
        body = (self.d / "app-logs" / "nac-dlt-receive.log").read_text()
        self.assertIn("reqError = 0", body)
        self.assertNotIn("GetActivation( phoneID", body)


class FilterDefault(unittest.TestCase):
    """The default pattern keeps the parent activation-record tokens."""

    def test_default_keeps_the_activation_tokens(self):
        src = EVIDENCE.read_text()
        line = next(l for l in src.splitlines()
                    if l.startswith("PHONE_DLT_FILTER_DEFAULT="))
        for token in ("CPluginManagerHandler", "SetActivation",
                      "GetActivation", "GetDeviceConnection", "GetPhoneType",
                      "GetPhoneDeviceList", "reqError"):
            self.assertIn(token, line)

    def test_bounded_default_is_256kib(self):
        src = EVIDENCE.read_text()
        self.assertIn("SIX_PHONE_DLT_MAX:-262144", src)

    def test_finish_gates_the_export_on_the_phone_tile(self):
        src = EVIDENCE.read_text()
        finish_start = src.index("finish)\n")
        finish_end = src.index("\n    ;;\n", finish_start)
        finish = src[finish_start:finish_end]
        self.assertIn('phone_lane_export "$TILE"', finish)
        # And the gate itself: the case matches `phone` as a whole token of
        # the primary tile or the inline SIX_APP_LOG_TILES list.
        fn = guest_fn(src, "phone_lane_export")
        self.assertIn('case " $1 $(echo "$SIX_APP_LOG_TILES" | tr \',\' \' \') "',
                      fn)
        self.assertIn('*" phone "*)', fn)


class CollectorProvenance(unittest.TestCase):
    """The manifest records the phone filter next to the climate one."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.ev = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_manifest_carries_the_phone_filter(self):
        data = b"TSO CPluginManagerHandler::SetActivation( reqError = 0 )\n"
        text = (f"SIX_PHONE_DLT_FILTER mode=filtered-tail keep_bytes=262144 "
                f"source=/tmp/nac-dlt-receive.log "
                f"pattern=CPluginManagerHandler|reqError\n"
                f"SIX_APP_LOG_SOURCE name=nac-dlt-receive.log "
                f"path=/tmp/nac-dlt-receive.log\n"
                + log_frame(data, name="nac-dlt-receive.log",
                            file_bytes=2875392, truncated=True))
        man = G.collect_finish_artifacts(text, self.ev)
        self.assertEqual(man["phone_dlt_filter"]["mode"], "filtered-tail")
        self.assertEqual(man["phone_dlt_filter"]["keep_bytes"], 262144)
        self.assertEqual(man["phone_dlt_filter"]["pattern"],
                         "CPluginManagerHandler|reqError")
        self.assertEqual(man["app_logs"]["files"]["nac-dlt-receive.log"]
                         ["status"], "exported")
        self.assertTrue(man["app_logs"]["files"]["nac-dlt-receive.log"]
                        ["truncated"])
        self.assertNotIn("climate_dlt_filter", man)

    def test_manifest_has_no_phone_filter_without_the_line(self):
        man = G.collect_finish_artifacts("", self.ev)
        self.assertNotIn("phone_dlt_filter", man)

    def test_newest_phone_filter_line_wins(self):
        text = ("SIX_PHONE_DLT_FILTER mode=filtered-tail keep_bytes=1 "
                "source=/a pattern=x\n"
                "SIX_PHONE_DLT_FILTER mode=filtered-tail keep_bytes=2 "
                "source=/b pattern=y\n")
        got = G.parse_phone_dlt_filter(text)
        self.assertEqual(got["keep_bytes"], 2)
        self.assertEqual(got["source"], "/b")
        self.assertIsNone(G.parse_phone_dlt_filter("plain console\n"))


if __name__ == "__main__":
    unittest.main()
