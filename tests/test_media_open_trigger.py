#!/usr/bin/env python3
"""Offline tests for the Media CAS open-trigger discriminator (no QEMU, no build).

Companion to `notes/media-open-trigger-run-2026-12-07.md`. These pin the four
things the gated run depends on, entirely on the host:

  1. the guest observer's accept-line formatter, by compiling the REAL
     `nac_cas_format_open_req()` from `emulator-rt/guest-src/nac_cas_seed.c`
     natively and checking exact bytes;
  2. the moment classifier in `tools/media_open_trigger.py` accepts and rejects
     synthetic console logs (completion, attempts, absent, settings DB,
     stat-spy-only, missing sample);
  3. the guest wiring: the launcher stages the fixture before launch and
     preloads both observers, the evidence script has a `media` snapshot mode,
     and `prepare_rt.py` builds/packs the observer and the fixture;
  4. the host wiring: every knob the launcher reads is forwarded by
     `qemu_rt3.py`, and the witness drives the three moments only when opted in.

Run: python3 -m unittest tests.test_media_open_trigger -v
`vehicle_tested=false`, `installable=false`.
"""
from __future__ import annotations

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import media_open_trigger as MOT  # noqa: E402

SRC = ROOT / "emulator-rt/guest-src/nac_cas_seed.c"
BUILD = ROOT / "emulator-rt/guest-src/build_cas_seed.sh"
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
EVIDENCE = ROOT / "emulator-rt/guest/nac-evidence.sh"
STAT_SPY = ROOT / "emulator-rt/guest-src/nac_stat_spy.c"
PREPARE = ROOT / "tools/prepare_rt.py"
QEMU_RT3 = ROOT / "tools/qemu_rt3.py"
WITNESS = ROOT / "tools/six_tile_witness.py"


# --------------------------------------------------------------------------
# 1. The accept-line formatter, built from the real guest source.
# --------------------------------------------------------------------------
_HARNESS = r"""
#include <stdio.h>
#include <stdlib.h>
extern int nac_cas_format_open_req(char *buf, unsigned long cap, const char *path);
extern const char *nac_cas_resolve_target(const char *path, const char *seed,
                                          int *redirect_out);
extern int nac_cas_format_open_done(char *buf, unsigned long cap,
                                    unsigned long n_call, const char *path,
                                    const char *effective, int redirect,
                                    int rc, int clean);
int main(int argc, char **argv)
{
    char buf[640];
    int n;
    if (argc < 3) return 99;
    if (argv[1][0] == 'D') {
        const char *path = argv[2][0] == 'N' ? 0 : argv[3];
        const char *seed = (argc > 5 && argv[4][0] != 'N') ? argv[5] : 0;
        int rc = argc > 6 ? atoi(argv[6]) : 0;
        int clean = argc > 7 ? atoi(argv[7]) : 0;
        int redirect = 0;
        const char *eff = nac_cas_resolve_target(path, seed, &redirect);
        n = nac_cas_format_open_done(buf, sizeof buf, 1, path, eff,
                                     redirect, rc, clean);
    } else {
        n = nac_cas_format_open_req(buf, sizeof buf,
                                    argv[1][0] == 'N' ? 0 : argv[2]);
    }
    fwrite(buf, 1, (size_t)(n > 0 ? n : 0), stdout);
    return 0;
}
"""


class FormatterContract(unittest.TestCase):
    """The exact bytes the guest prints, without a guest."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        d = Path(cls.tmp.name)
        src = d / "fmt_unit.c"
        # Compile the real source with a guard that stops at the interposer:
        # the formatter is the first definition and needs only snprintf.
        text = SRC.read_text()
        head = text.split("int MMS_DB_open_database", 1)[0]
        src.write_text(head + "\n")
        harness = d / "harness.c"
        harness.write_text(_HARNESS)
        cls.exe = d / "fmt_test"
        r = subprocess.run(["cc", "-O0", "-o", str(cls.exe), str(harness),
                            str(src)], capture_output=True, text=True)
        if r.returncode != 0:
            raise unittest.SkipTest("native cc unavailable: " + r.stderr[-400:])

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def fmt(self, path):
        r = subprocess.run([str(self.exe), "real", path], capture_output=True,
                           text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def fmt_done(self, path, seed=None, rc=0, clean=0):
        args = [str(self.exe), "D",
                "N" if path is None else "R", "" if path is None else path,
                "N" if seed is None else "R", "" if seed is None else seed,
                str(rc), str(clean)]
        r = subprocess.run(args, capture_output=True, text=True, timeout=20)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_accept_line_for_the_shipped_reader_path(self):
        self.assertEqual(self.fmt("/var/lib/mms/jukebox.db"),
                         "NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db\n")

    def test_accept_line_keeps_the_requested_device_id(self):
        self.assertEqual(self.fmt("/var/lib/mms/USBMassStorage.db"),
                         "NAC_CAS_SEED open_req=/var/lib/mms/USBMassStorage.db\n")

    def test_null_and_empty_paths_are_labelled_not_dropped(self):
        self.assertEqual(self.fmt(""), "NAC_CAS_SEED open_req=(empty)\n")
        r = subprocess.run([str(self.exe), "NULL", "x"], capture_output=True,
                           text=True, timeout=20)
        self.assertEqual(r.stdout, "NAC_CAS_SEED open_req=(null)\n")

    def test_the_formatter_matches_the_python_parser(self):
        line = self.fmt("/var/lib/mms/jukebox.db")
        ev = MOT.parse_open_events(line)
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0]["kind"], "open_req")
        self.assertEqual(ev[0]["path"], "/var/lib/mms/jukebox.db")
        self.assertFalse(MOT.accept_line_open(line))

    def test_open_done_formatter_stock_jukebox_no_redirect_accepts(self):
        for seed in (None, "", "/var/lib/mms/jukebox.db"):
            with self.subTest(seed=seed):
                line = self.fmt_done("/var/lib/mms/jukebox.db", seed=seed)
                self.assertEqual(
                    line,
                    "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
                    "rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=0\n")
                self.assertTrue(MOT.accept_line_open(line))
                ev = MOT.parse_open_events(line)
                self.assertEqual(ev[0]["effective_path"], "/var/lib/mms/jukebox.db")
                self.assertFalse(ev[0]["redirect"])
                self.assertFalse(ev[0]["redirect_ambiguous"])

    def test_open_done_formatter_redirected_records_effective_path_and_rejects(self):
        line = self.fmt_done("/var/lib/mms/jukebox.db", seed="/tmp/seed.db")
        self.assertEqual(
            line,
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=/tmp/seed.db redirect=1\n")
        self.assertFalse(MOT.accept_line_open(line))
        ev = MOT.parse_open_events(line)
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0]["path"], "/var/lib/mms/jukebox.db")
        self.assertEqual(ev[0]["effective_path"], "/tmp/seed.db")
        self.assertTrue(ev[0]["redirect"])
        self.assertFalse(ev[0]["redirect_ambiguous"])

    def test_open_done_formatter_never_redirects_settings_db(self):
        line = self.fmt_done("/var/lib/mms/mms_settings.db", seed="/tmp/seed.db")
        self.assertEqual(
            line,
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/mms_settings.db "
            "rc=0 clean=0 effective=/var/lib/mms/mms_settings.db redirect=0\n")


# --------------------------------------------------------------------------
# 2. The moment classifier: accept and reject synthetic logs.
# --------------------------------------------------------------------------
ACCEPT = "NAC_CAS_SEED open_req=/var/lib/mms/jukebox.db\n"
DONE = ("NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
        "rc=0 clean=0\n")
LAUNCH_LOG = ("NAC_MEDIA_CAS_FIXTURE_READY path=/var/lib/mms/jukebox.db rows=7\n"
              "NAC_TILE_CAS_SEED tile=media preload=1 db=/var/lib/mms/jukebox.db\n"
              "NAC_MMS_MOCK_REPLY n=1 member=ListDevices devices=1\n")
SETTINGS_OPEN = "NAC_CAS_SEED open_req=/var/lib/mms/mms_settings.db\n"
STAT_ONLY = ("NAC_STAT_SPY open path=/var/lib/mms/jukebox.db flags=2 "
             "rc=3 errno=0\n")


class ClassifierContract(unittest.TestCase):
    def test_attempts_and_file_observations_are_not_successful_opens(self):
        failed = DONE.replace('rc=0', 'rc=7')
        for text in (ACCEPT, ACCEPT + failed, STAT_ONLY,
                     DONE.replace('jukebox.db', 'other.db')):
            with self.subTest(text=text):
                self.assertFalse(MOT.accept_line_open(text))
                res = MOT.classify_moments({m: text for m in MOT.MOMENTS})
                self.assertEqual(res['verdict'], 'no-success')
                self.assertIsNone(res['first_path'])
                self.assertGreater(res['counts']['launch'], 0)
                self.assertTrue(res['observations']['launch'])

    def test_open_is_timed_by_successful_completion_not_request(self):
        res = MOT.classify_moments({'launch': ACCEPT,
                                    'sources': ACCEPT + DONE,
                                    'select': ACCEPT + DONE})
        self.assertEqual(res['verdict'], 'open-at-sources')
        self.assertTrue(MOT.accept_line_open(ACCEPT + DONE))
        self.assertEqual(res['first_path'], '/var/lib/mms/jukebox.db')

    def test_unpaired_successful_completion_is_still_evidence(self):
        res = MOT.classify_moments({m: DONE for m in MOT.MOMENTS})
        self.assertEqual(res['verdict'], 'open-at-launch')
        self.assertTrue(MOT.accept_line_open(DONE))

    def test_failed_then_successful_retry_retains_both_outcomes(self):
        failed = DONE.replace('rc=0', 'rc=-1')
        succeeded = DONE.replace('n=1', 'n=2')
        text = ACCEPT + failed + ACCEPT + succeeded
        res = MOT.classify_moments({m: text for m in MOT.MOMENTS})
        self.assertEqual(res['verdict'], 'open-at-launch')
        self.assertEqual([r['done']['rc'] for r in res['observations']['launch']],
                         [-1, 0])

    def test_custom_directory_still_requires_its_jukebox_db(self):
        text = DONE.replace('/var/lib/mms/', '/tmp/test-mms/')
        self.assertTrue(MOT.accept_line_open(text, '/tmp/test-mms/'))
        self.assertFalse(MOT.accept_line_open(text))

    def test_explicit_no_redirect_stock_jukebox_open_accepts_unambiguously(self):
        done = ("NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
                "rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=0\n")
        text = LAUNCH_LOG + ACCEPT + done
        self.assertTrue(MOT.accept_line_open(text))
        res = MOT.classify_moments({m: text for m in MOT.MOMENTS})
        self.assertEqual(res["verdict"], "open-at-launch")
        self.assertEqual(res["first_path"], "/var/lib/mms/jukebox.db")
        self.assertEqual(res["first_effective_path"], "/var/lib/mms/jukebox.db")
        self.assertFalse(res["first_redirect"])
        self.assertFalse(res["redirect_ambiguous"])
        self.assertEqual(res["redirected_opens"], 0)

    def test_redirected_open_cannot_prove_a_real_jukebox_open(self):
        redirected_cases = (
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=/tmp/seed.db redirect=1\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=/tmp/seed.db redirect=0\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=1\n",
            "NAC_TILE_CAS_SEED tile=media preload=1 db=/tmp/seed.db\n" + DONE,
        )
        for case in redirected_cases:
            with self.subTest(case=case):
                text = ACCEPT + case
                self.assertFalse(MOT.accept_line_open(text))
                res = MOT.classify_moments({m: text for m in MOT.MOMENTS})
                self.assertEqual(res["verdict"], "no-success")
                self.assertIsNone(res["first_path"])
                self.assertEqual(res["redirected_opens"], 1)
                self.assertIn("redirected",
                              MOT.next_step(res["verdict"], redirected=True).lower())

    def test_partial_or_malformed_open_done_suffixes_are_rejected(self):
        malformed_cases = (
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=/var/lib/mms/jukebox.db\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 redirect=0\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=2\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=/var/lib/mms/jukebox.db redirect=0 extra=1\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=(null) redirect=0\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=(empty) redirect=0\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 effective=jukebox.db redirect=0\n",
            "NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db "
            "rc=0 clean=0 bogus=1\n",
        )
        for case in malformed_cases:
            with self.subTest(case=case):
                text = ACCEPT + case
                self.assertFalse(MOT.accept_line_open(text))
                self.assertFalse(MOT.accept_line_open(text, allow_ambiguous=False))
                res = MOT.classify_moments({m: text for m in MOT.MOMENTS})
                self.assertEqual(res["verdict"], "no-success")
                self.assertIsNone(res["first_path"])
                self.assertEqual(res["malformed_opens"], 1)
                self.assertIn("malformed",
                              MOT.next_step(res["verdict"], malformed=True).lower())

    def test_legacy_open_done_remains_readable_and_flagged_ambiguous(self):
        text = LAUNCH_LOG + ACCEPT + DONE
        self.assertTrue(MOT.accept_line_open(text))
        self.assertFalse(MOT.accept_line_open(text, allow_ambiguous=False))
        res = MOT.classify_moments({m: text for m in MOT.MOMENTS})
        self.assertEqual(res["verdict"], "open-at-launch")
        self.assertIsNone(res["first_effective_path"])
        self.assertIsNone(res["first_redirect"])
        self.assertTrue(res["redirect_ambiguous"])
        self.assertIn(
            "ambiguous",
            MOT.next_step(res["verdict"],
                          redirect_ambiguous=res["redirect_ambiguous"]).lower())

    def test_absent_at_all_three_moments_is_never(self):
        res = MOT.classify_moments({m: LAUNCH_LOG for m in MOT.MOMENTS})
        self.assertEqual(res["verdict"], "never")
        self.assertIsNone(res["first_path"])
        self.assertEqual(res["counts"], {m: 0 for m in MOT.MOMENTS})

    def test_launch_trigger_is_labelled_at_launch(self):
        res = MOT.classify_moments({m: LAUNCH_LOG + ACCEPT + DONE for m in MOT.MOMENTS})
        self.assertEqual(res["verdict"], "open-at-launch")
        self.assertEqual(res["first_path"], "/var/lib/mms/jukebox.db")

    def test_sources_trigger_is_labelled_at_sources(self):
        res = MOT.classify_moments({
            "launch": LAUNCH_LOG,
            "sources": LAUNCH_LOG + ACCEPT + DONE,
            "select": LAUNCH_LOG + ACCEPT + DONE,
        })
        self.assertEqual(res["verdict"], "open-at-sources")
        self.assertEqual(res["first_source"], "cas_seed")
        self.assertEqual(res["counts"]["launch"], 0)

    def test_select_trigger_is_labelled_at_select(self):
        res = MOT.classify_moments({
            "launch": LAUNCH_LOG,
            "sources": LAUNCH_LOG,
            "select": LAUNCH_LOG + ACCEPT + DONE,
        })
        self.assertEqual(res["verdict"], "open-at-select")

    def test_settings_db_open_never_satisfies_the_accept_line(self):
        text = LAUNCH_LOG + SETTINGS_OPEN
        self.assertFalse(MOT.accept_line_open(text))
        res = MOT.classify_moments({m: text for m in MOT.MOMENTS})
        self.assertEqual(res["verdict"], "never")

    def test_stat_spy_open_alone_is_recorded_but_not_the_accept_line(self):
        # A libc file observation is not the CAS completion marker.
        self.assertFalse(MOT.accept_line_open(LAUNCH_LOG + STAT_ONLY))
        ev = MOT.parse_open_events(LAUNCH_LOG + STAT_ONLY)
        self.assertEqual([e["source"] for e in ev], ["stat_spy"])
        self.assertFalse(any(e["kind"] == "open_req" for e in ev))

    def test_both_witnesses_are_kept_separately(self):
        ev = MOT.parse_open_events(LAUNCH_LOG + ACCEPT + DONE + STAT_ONLY)
        kinds = sorted(e["kind"] for e in ev)
        self.assertEqual(kinds, ["open_req", "stat_open"])
        req = next(e for e in ev if e["kind"] == "open_req")
        self.assertEqual(req["done"]["rc"], 0)
        self.assertEqual(req["done"]["clean"], 0)

    def test_missing_sample_is_no_data_not_a_verdict(self):
        res = MOT.classify_moments({"launch": LAUNCH_LOG, "sources": None,
                                    "select": LAUNCH_LOG + ACCEPT})
        self.assertEqual(res["verdict"], "no-data")
        self.assertEqual(res["missing"], ["sources"])

    def test_cumulative_console_counts_do_not_double_count(self):
        # The console is cumulative; the same line present in all three
        # samples must not read as three separate opens.
        same = LAUNCH_LOG + ACCEPT + DONE
        res = MOT.classify_moments({m: same for m in MOT.MOMENTS})
        self.assertEqual(res["verdict"], "open-at-launch")
        self.assertEqual(res["counts"], {m: 1 for m in MOT.MOMENTS})

    def test_next_step_records_the_fallback_branch(self):
        self.assertIn("stock-writer", MOT.next_step("never"))
        self.assertIn("datastore_rw/jukebox", MOT.next_step("never"))
        self.assertIn("no claim", MOT.next_step("no-data").lower().replace(
            "do not claim", "no claim"))

    def test_cli_reads_three_samples(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            (base / "l.log").write_text(LAUNCH_LOG)
            (base / "s.log").write_text(LAUNCH_LOG + ACCEPT + DONE)
            (base / "c.log").write_text(LAUNCH_LOG + ACCEPT + DONE)
            r = subprocess.run([sys.executable, str(ROOT / "tools/media_open_trigger.py"),
                                "--launch", str(base / "l.log"),
                                "--sources", str(base / "s.log"),
                                "--select", str(base / "c.log")],
                               capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("open-at-sources", r.stdout)
        self.assertIn("MEDIA_OPEN_TRIGGER", r.stdout)


# --------------------------------------------------------------------------
# 3. Guest wiring.
# --------------------------------------------------------------------------
class GuestWiring(unittest.TestCase):
    def test_launcher_stages_the_fixture_before_the_provider(self):
        src = LAUNCHER.read_text()
        self.assertIn("stage_media_cas()", src)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_READY path=", src)
        self.assertIn("                stage_media_cas\n", src)
        # ordering: staging must be its own case block ahead of the provider
        stage_at = src.index("                stage_media_cas\n")
        provider_at = src.index("                start_media_provider\n")
        self.assertLess(stage_at, provider_at)

    def test_launcher_preloads_both_observers_for_media(self):
        src = LAUNCHER.read_text()
        self.assertIn("libNacCasSeed.so", src)
        self.assertIn("NAC_TILE_CAS_SEED tile=media preload=", src)
        self.assertIn("libNacStatSpy.so", src)
        self.assertIn("NAC_TILE_STAT_SPY_MISSING", src)
        # the narrowed stat spy and the (unset by default) redirect knob
        self.assertIn('NAC_STAT_SPY_MEDIA="$stat_spy_media"', src)
        self.assertIn('NAC_RT_CAS_SEED_DB="$cas_seed_db"', src)

    def test_stat_spy_watches_the_cas_directory(self):
        src = STAT_SPY.read_text()
        self.assertIn('strstr(path, "/var/lib/mms")', src)
        self.assertIn("NAC_STAT_SPY_MEDIA", src)

    def test_observer_never_redirects_by_default(self):
        src = SRC.read_text()
        # the seed only redirects when the env var is set; the discriminator
        # run leaves it unset so open_req names the real request
        self.assertIn('getenv("NAC_RT_CAS_SEED_DB")', src)
        self.assertIn("redirect = 1", src)
        self.assertIn("NAC_CAS_SEED open_req=", src)
        # and it never defines a row reader
        for banned in ("MMS_DBs_get_track_info", "browse_", "MMS_DB_get_num_tracks"):
            self.assertNotIn(banned, src)

    def test_build_script_targets_the_guest_abi(self):
        src = BUILD.read_text()
        self.assertIn("arm-linux.3.10.0-gnueabihf.2.18", src)
        self.assertIn("-nostdlib", src)
        self.assertIn("libNacCasSeed.so", src)

    def test_evidence_script_has_a_media_snapshot_mode(self):
        src = EVIDENCE.read_text()
        self.assertIn("media)", src)
        self.assertIn("SIX_MEDIA_OPEN_CAS_SEED=", src)
        self.assertIn("SIX_MEDIA_OPEN_STAT_SPY=", src)
        self.assertIn("SIX_MEDIA_CALLS", src)

    def test_prepare_rt_builds_the_observer_and_packs_the_fixture(self):
        src = PREPARE.read_text()
        self.assertIn("def build_cas_seed()", src)
        self.assertIn("build_cas_seed()", src)
        self.assertIn("def stage_media_cas_fixture()", src)
        self.assertIn("stage_media_cas_fixture()", src)
        self.assertIn("NAC_MEDIA_CAS_FIXTURE_PACKED", src)
        self.assertIn("media-cas", src)


class FixturePackaging(unittest.TestCase):
    """The staged fixture is built by the real tool, not by hand-written SQL."""

    def test_build_and_check_roundtrip_into_an_assets_dir(self):
        # prepare_rt.stage_media_cas_fixture() calls exactly these two
        # functions; importing prepare_rt itself needs firmware at module
        # level, so the contract is pinned at the tool boundary it uses.
        import media_cas_fixture as fx
        with tempfile.TemporaryDirectory() as d:
            dest = Path(d) / "assets/media-cas"
            dest.mkdir(parents=True)
            db = dest / "jukebox.db"
            n = fx.build_db(str(db), tracks=7)
            facts = fx.check_db(str(db), expect_tracks=n)
            (dest / "jukebox.manifest.txt").write_text(
                f"rows={facts['rows']}\nversion={facts['schema_version']}\n"
                f"sha256={facts['sha256']}\n")
            self.assertEqual(facts["rows"], 7)
            self.assertEqual(facts["schema_version"], 1)
            self.assertEqual(facts["root"], "/media/datastore_rw/jukebox")
            text = (dest / "jukebox.manifest.txt").read_text()
            self.assertIn("rows=7", text)
            self.assertIn("version=1", text)

    def test_prepare_rt_stages_under_the_packed_assets_path(self):
        src = PREPARE.read_text()
        body = src.split("def stage_media_cas_fixture", 1)[1].split(
            "def ", 1)[0]
        # packed by pack_initrd() as /nac/assets/media-cas/ and read by the
        # launcher's default NAC_TILE_MEDIA_CAS_SRC
        self.assertIn('"assets" / "media-cas"', body)
        self.assertIn("build_db", body)
        self.assertIn("check_db", body)
        self.assertIn("jukebox.manifest.txt", body)
        self.assertIn("/nac/assets/media-cas", LAUNCHER.read_text())


# --------------------------------------------------------------------------
# 4. Host wiring.
# --------------------------------------------------------------------------
class HostWiring(unittest.TestCase):
    # Host knobs the guest actually reads.  Only those belong here: a name
    # with no reader would be forwarded into nothing.  NAC_TILE_STAT_SPY_MEDIA
    # and NAC_MMS_MOCK_DEVICE_TYPE were listed once but have no reader in the
    # current tree (nac-tile-apps.sh derives the guest's NAC_STAT_SPY_MEDIA
    # itself; nac_mms_mock.c reads only NAC_MMS_MOCK_DEVICE/TRACKS/ALBUM/
    # ARTIST), so they are not part of the forwarding contract.
    KNOBS = ("NAC_TILE_MEDIA_CAS", "NAC_TILE_MEDIA_CAS_SRC",
             "NAC_TILE_MEDIA_CAS_DIR", "NAC_TILE_MEDIA_CAS_DEVICE",
             "NAC_TILE_STAT_SPY",
             "NAC_MMS_MOCK_DEVICE",
             "NAC_TILE_MEDIA_SOURCES_X", "NAC_TILE_MEDIA_SELECT_X",
             "NAC_TILE_MEDIA_MOMENT_WAIT")

    def test_qemu_rt3_forwards_the_media_knobs(self):
        # A knob read in the guest but not forwarded here measures "off"
        # (media-mock-contract §4.4 plumbing trap).
        src = QEMU_RT3.read_text()
        for name in self.KNOBS:
            self.assertIn("'%s'" % name, src, name)

    def test_media_cas_device_knob_reaches_the_guest(self):
        # start_one builds $cas_dir/$cas_dev.db from it and passes it as
        # NAC_RT_CAS_SEED_DB, so a missing forward silently pins the guest to
        # the jukebox default.  This is the knob the 2026-12-08 wave merges
        # dropped from qemu_rt3 while keeping its guest reader.
        self.assertIn("NAC_TILE_MEDIA_CAS_DEVICE", LAUNCHER.read_text())
        self.assertIn("'NAC_TILE_MEDIA_CAS_DEVICE'", QEMU_RT3.read_text())

    def test_media_fixture_knobs_ride_the_preamble_not_the_entry_line(self):
        # The discriminator run sets five provider keys plus the CAS switches;
        # on the ~1015-byte entry line they would eat the boot budget. The
        # NAC_MMS_MOCK_* prefix must be typed as a preamble export.
        self.assertIn("'NAC_MMS_MOCK_'", QEMU_RT3.read_text())
        import importlib.util
        spec = importlib.util.spec_from_file_location('_qrt3', QEMU_RT3)
        mod = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(mod)
        except SystemExit:      # module-level validation only; no main() run
            pass
        assign = {'NAC_MMS_MOCK_DEVICE': 'jukebox',
                  'NAC_MMS_MOCK_DEVICE_TYPE': '0x801',
                  'NAC_MMS_MOCK_ACTIVE_DEVICE': '1',
                  'NAC_TILE_MEDIA_CAS': '1', 'NAC_TILE_STAT_SPY': '1',
                  'NAC_RT_AFW_NATIVE': '1'}
        preamble, inline = mod.split_diag_env(assign)
        for k in ('NAC_MMS_MOCK_DEVICE', 'NAC_MMS_MOCK_DEVICE_TYPE',
                  'NAC_MMS_MOCK_ACTIVE_DEVICE', 'NAC_TILE_MEDIA_CAS'):
            self.assertIn(k, preamble, k)
        self.assertNotIn('NAC_MMS_MOCK_DEVICE', inline)
        self.assertLess(len(mod.guest_entry_command(inline)),
                        mod.ENTRY_LINE_LIMIT)

    def test_witness_moments_are_opt_in_and_call_the_classifier(self):
        src = WITNESS.read_text()
        self.assertIn("SIX_MEDIA_MOMENTS", src)
        self.assertIn("def media_open_moment_step", src)
        self.assertIn("media-open-trigger.json", src)
        # the default (switch off) path must reach HOME exactly as before
        self.assertIn("if tile == 'media' and media_probe_enabled():", src)
        self.assertIn("def media_probe_enabled", src)
        # the row verdict must not consume the CAS observation
        open_verdict = src.split("def open_verdict", 1)[1].split(
            "def console_block", 1)[0]
        self.assertNotIn("cas", open_verdict.lower().replace("casual", ""))

    def test_witness_records_the_verdict_in_the_summary(self):
        src = WITNESS.read_text()
        self.assertIn("summary['media_open_trigger']", src)


class WitnessMomentMachine(unittest.TestCase):
    """Drive the real state machine with a fake server; no QEMU, no guest."""

    def setUp(self):
        # Never leak process state into the rest of the suite: the witness
        # module reads SIX_* from os.environ at import and writes evidence to
        # SIX_EVIDENCE. Both are set here and restored on exit.
        import importlib.util

        self._saved_env = dict(os.environ)
        self.addCleanup(self._restore_env)
        self._ev = tempfile.TemporaryDirectory(prefix='mot-ev-')
        self.addCleanup(self._ev.cleanup)
        os.environ['SIX_TILES'] = 'media'
        os.environ['SIX_EVIDENCE'] = self._ev.name
        spec = importlib.util.spec_from_file_location(
            '_witness_probe', WITNESS)
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.con = {'t': ''}

    def _restore_env(self):
        os.environ.clear()
        os.environ.update(self._saved_env)

    def run_three(self, appended_at_sources):
        m = self.mod
        class Srv:
            focus = 'media'
            def queue_click_burst_stream(self, name, x, y):
                return True
        srv = Srv()
        st = {'stage': 10, 'tiles': {'media': {}}}
        sent = []
        send = sent.append
        save = lambda server, name: {}
        con = lambda: self.con['t']
        step = lambda t: m.media_open_moment_step(st, t, srv, 'media', send,
                                                  save, con)
        step(0.0)                       # arm (sends the guest snapshot)
        self.con['t'] = 'SIX_MEDIA_OPEN_CAS_SEED=0\n'
        step(2.0)                       # moment 1: launch
        step(3.0)                       # moment 2: SOURCES click
        step(4.0)                       # still waiting
        if appended_at_sources:
            self.con['t'] += (ACCEPT + DONE if appended_at_sources is True
                              else appended_at_sources)
        step(40.0)                      # moment 2 sample
        step(41.0)                      # moment 3: select click
        step(42.0)                      # still waiting
        step(80.0)                      # moment 3 sample
        step(81.0)                      # classify
        return st, sent

    def test_arm_is_sent_once_even_at_time_zero(self):
        # A sentinel of `now == 0.0` used to re-arm on every poll, so the launch
        # sample was never taken. The first stage must advance exactly once.
        st, sent = self.run_three(True)
        self.assertEqual(sum(1 for s in sent if 'nac-evidence.sh media' in s), 1)

    def test_moments_run_in_order_and_reach_home(self):
        st, _ = self.run_three(True)
        self.assertEqual(st['stage'], 3)          # back to the HOME stage
        self.assertTrue(st['mm11_clicked'])
        self.assertTrue(st['mm12_clicked'])
        verdict = st['media_open_trigger']
        self.assertEqual(verdict['verdict'], 'open-at-sources')
        self.assertEqual(verdict['first_moment'], 'sources')
        self.assertEqual(verdict['counts']['launch'], 0)
        self.assertFalse(verdict['vehicle_tested'])
        self.assertFalse(verdict['installable'])

    def test_no_open_anywhere_reports_never(self):
        st, _ = self.run_three(False)
        self.assertEqual(st['media_open_trigger']['verdict'], 'never')
        self.assertIn('stock-writer', st['media_open_trigger']['next'])

    def test_request_only_does_not_report_an_open(self):
        st, _ = self.run_three(ACCEPT)
        self.assertEqual(st['media_open_trigger']['verdict'], 'no-success')
        self.assertEqual(st['media_open_trigger']['counts']['sources'], 1)

    def test_redirected_open_in_witness_reports_no_success(self):
        redirected = (
            ACCEPT
            + 'NAC_CAS_SEED open_done n=1 path=/var/lib/mms/jukebox.db '
            + 'rc=0 clean=0 effective=/tmp/seed.db redirect=1\n'
        )
        st, _ = self.run_three(redirected)
        verdict = st['media_open_trigger']
        self.assertEqual(verdict['verdict'], 'no-success')
        self.assertEqual(verdict['redirected_opens'], 1)
        self.assertIn('redirected', verdict['next'].lower())


if __name__ == "__main__":
    unittest.main()
