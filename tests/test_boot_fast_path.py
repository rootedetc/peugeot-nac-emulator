"""Offline checks for the guest-side cold-boot fast path (no QEMU, no boot).

Covers the three speedups identified by the Astra 6.3 boot profile:

1. ``broker.sh`` queues every ``NAC_STOCK_HMI_APPS`` unit with
   ``systemctl --no-block start`` and observes readiness against ONE shared
   deadline instead of waiting up to 15 s per app.
2. ``readwrite-data.tar.gz`` is decompressed once by ``nac-prepare.service``;
   ``nac-hmi-assets.service`` reuses that extraction instead of paying a second
   gzip+tar pass over the same archive under ARM TCG.
3. ``NAC_BOOT_QUIET=1`` lowers systemd's own console chatter without touching a
   single ``NAC_FULLOS_*`` marker the witness/headless parsers read.
"""
from pathlib import Path
import os
import subprocess
import tempfile
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / "emulator-rt/guest/stock-overlay"
BROKER = OVERLAY / "broker.sh"
PREPARE = OVERLAY / "prepare.sh"
HMI_ASSETS = OVERLAY / "hmi-assets.sh"
REPORT = OVERLAY / "report.sh"
STAGE = OVERLAY / "stage.sh"
RUN_NATIVE = ROOT / "run-native-qemu.sh"


def _code_lines(text, needle):
    """Non-comment lines of `text` that mention `needle`."""
    return [line for line in text.splitlines()
            if needle in line and not line.lstrip().startswith("#")]


class RwDataSingleExtractionTests(unittest.TestCase):
    """One decompression of readwrite-data.tar.gz, feeding both consumers."""

    def setUp(self):
        self.prepare = PREPARE.read_text()
        self.assets = HMI_ASSETS.read_text()

    def test_scripts_parse(self):
        for path in (PREPARE, HMI_ASSETS, BROKER, RUN_NATIVE):
            subprocess.run(["sh", "-n", str(path)], check=True)

    def test_prepare_does_the_single_extraction(self):
        lines = _code_lines(self.prepare, "readwrite-data.tar.gz")
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("-C / $rw_data_scope", lines[0])
        # ./var is always needed; ./opt only where it is the RAM-only mount, so
        # one tar pass covers both destination roots.
        self.assertIn('rw_data_scope="./var"', self.prepare)
        self.assertIn('[ -w /opt ] && rw_data_scope=', self.prepare)
        self.assertIn("NAC_FULLOS_PREPARE_TAR file=readwrite-data rc=$rw_data_rc",
                      self.prepare)
        self.assertIn("NAC_FULLOS_PREPARE_TAR file=ui-app-data-resource rc=$?",
                      self.prepare)

    def test_hmi_assets_reuses_instead_of_re_extracting(self):
        lines = _code_lines(self.assets, "readwrite-data.tar.gz")
        self.assertEqual(len(lines), 1, lines)
        # The one remaining tar call is the fallback, gated on the stamp.
        self.assertLess(self.assets.index("rw_data_scope=$(cat"),
                        self.assets.index(lines[0]))
        self.assertIn('*" ./opt "*)', self.assets)
        self.assertIn("NAC_FULLOS_HMI_ASSETS_OPT rc=0 state=reused", self.assets)
        self.assertIn("NAC_FULLOS_HMI_ASSETS_OPT rc=$? state=extracted", self.assets)

    def test_stamp_lifecycle(self):
        self.assertIn("/run/nac-full/rw-data-tar.scope", self.prepare)
        # A failed or payload-less boot must not leave a stamp behind.
        self.assertIn('if [ "$rw_data_rc" = 0 ]; then', self.prepare)
        self.assertIn("rm -f /run/nac-full/rw-data-tar.scope", self.prepare)
        # Same members, same destination root, same permissions as before.
        for line in _code_lines(self.assets, "tar -xzf"):
            self.assertIn("-C / ./opt", line)

    def _run_assets_stanza(self, tmp, stamp_contents):
        """Run the hmi-assets.sh extraction stanza with a counting `tar`."""
        stamp = tmp / "rw-data-tar.scope"
        calls = tmp / "tar.calls"
        if calls.exists():
            calls.unlink()
        if stamp_contents is None:
            if stamp.exists():
                stamp.unlink()
        else:
            stamp.write_text(stamp_contents + "\n")
        stanza = self.assets[self.assets.index('rw_data_scope=$(cat'):
                             self.assets.index("welcome_target=")]
        harness = textwrap.dedent(f"""
            tar() {{ echo "TAR $*" >>'{calls}'; return 0; }}
        """) + (stanza.replace("/run/nac-full/rw-data-tar.scope", str(stamp))
                      .replace("/tmp/nac/assets", str(tmp))
                      .replace("/bin/tar", "tar"))
        proc = subprocess.run(["/bin/sh", "-c", harness], capture_output=True,
                              text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        calls_text = calls.read_text() if calls.exists() else ""
        marker = [line for line in proc.stdout.splitlines()
                  if line.startswith("NAC_FULLOS_HMI_ASSETS_OPT ")]
        self.assertEqual(len(marker), 1, proc.stdout)
        return calls_text.splitlines(), marker[0]

    def test_reuse_skips_the_tar_and_fallback_keeps_it(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            calls, marker = self._run_assets_stanza(tmp, "./var ./opt")
            self.assertEqual(calls, [], marker)
            self.assertIn("state=reused", marker)
            self.assertIn("rc=0", marker)

            # prepare.sh ran but /opt was not writable there: extract locally,
            # exactly the single ./opt pass of the old code.
            calls, marker = self._run_assets_stanza(tmp, "./var")
            self.assertEqual(len(calls), 1, calls)
            self.assertIn("-C / ./opt", calls[0])
            self.assertIn("state=extracted", marker)

            # No stamp at all (old payload / prepare.sh skipped).
            calls, marker = self._run_assets_stanza(tmp, None)
            self.assertEqual(len(calls), 1, calls)
            self.assertIn("-C / ./opt", calls[0])
            self.assertIn("state=extracted", marker)


class ParallelHmiQueueTests(unittest.TestCase):
    """Queue-first, one shared deadline: no per-unit 15 s block."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.act = Path(self.tmp.name) / "active"
        self.act.mkdir()
        text = BROKER.read_text()
        start = text.index("queue_budget=")
        defer = text.index('echo "NAC_STOCK_HMI_DEFER')
        self.queue = text[start:text.index("\n        done", defer) + len("\n        done")]

    def _run(self, stuck=(), **env):
        script = textwrap.dedent(f"""
            ACT='{self.act}'
            DEST=master
            IDEST=legacy
            hmi_apps_enabled=1
            hmi_app_specs="
ovip-sys-hmi-settings.service:com.ovip.interHMI.Communication.SettingsHMI
ovip-sys-media-app.service:com.ovip.interHMI.Communication.MediaHMI
ovip-sys-veh-drive-app.service:com.ovip.hmi.DriveService
ovip-sys-conn-phone-app.service:com.ovip.hmi.PhoneService
ovip-sys-conn-internet-app.service:com.ovip.hmi.internet.InternetDataService
ovip-sys-veh-climate.service:com.ovip.hmi.ClimateService
"
            STUCK='{ " ".join(stuck) }'
            systemctl() {{
                if [ "$1" = is-active ]; then
                    # The broker only reaches this queue once the HMI app owns
                    # its internal service, i.e. the compositor stack is up.
                    case "$2" in
                        wayland.service|*surfacemanager*) echo active; return 0 ;;
                    esac
                    case " $STUCK " in
                        *" $2 "*) echo activating; return 0 ;;
                    esac
                    [ -e "$ACT/$2" ] && echo active || echo activating
                    return 0
                fi
                last=
                for last in "$@"; do :; done
                echo "SYSTEMCTL $last"
                : >"$ACT/$last"
                return 0
            }}
            refresh_bus_names() {{ :; }}
            clear_bus_names() {{ :; }}
            owned() {{
                case "$1" in master|legacy) return 0 ;; esac
                [ -e "$ACT/$1" ]
            }}
            # The slice starts at the queue, so the real gate (at the top of
            # broker.sh) is out of scope here.
            hmi_probe_attempts=0
            stock_hmi_responsive() {{ hmi_probe_attempts=1; return 0; }}
            sleep() {{ :; }}
        """) + self.queue
        full = dict(os.environ)
        full.update(env)
        proc = subprocess.run(["/bin/sh", "-c", script], capture_output=True,
                              text=True, env=full, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout.splitlines()

    def test_every_unit_is_queued_before_the_deadline_pass(self):
        lines = self._run(stuck=("ovip-sys-veh-climate.service",))
        queued = [line.split()[-1] for line in lines if line.startswith("SYSTEMCTL ")]
        self.assertEqual(queued, [
            "ovip-sys-hmi-settings.service",
            "ovip-sys-media-app.service",
            "ovip-sys-veh-drive-app.service",
            "ovip-sys-conn-phone-app.service",
            "ovip-sys-conn-internet-app.service",
            "ovip-sys-veh-climate.service",
        ], lines)
        # Starts are paced on the previous app's readiness (one gap before each
        # start after the first), and the readiness reporting pass begins only
        # after the last start: no app is queued behind another one's
        # readiness *report*.
        stagger = [line for line in lines if line.startswith("NAC_STOCK_HMI_STAGGER ")]
        self.assertEqual(len(stagger), len(queued) - 1, lines)
        last_start = max(i for i, line in enumerate(lines)
                         if line.startswith("SYSTEMCTL "))
        first_report = min(i for i, line in enumerate(lines)
                           if "state=active " in line or "state=deferred " in line)
        self.assertLess(last_start, first_report, lines)

    def test_one_stuck_unit_costs_one_shared_budget(self):
        lines = self._run(stuck=("ovip-sys-veh-climate.service",))
        defer = [line for line in lines if line.startswith("NAC_STOCK_HMI_DEFER ")]
        self.assertEqual(len(defer), 1, lines)
        self.assertIn("after=ovip-sys-veh-climate.service", defer[0])
        self.assertIn("next=continue", defer[0])
        # Every other app still reports its own ownership state.
        for unit in ("ovip-sys-media-app.service", "ovip-sys-veh-drive-app.service",
                     "ovip-sys-conn-phone-app.service",
                     "ovip-sys-conn-internet-app.service"):
            self.assertIn(f"unit={unit} bus=", "\n".join(lines))

    def test_climate_only_remainder_does_not_burn_the_full_queue_budget(self):
        """Once the other apps resolve, Climate gets a short extra hold.

        Live 312 s boots left Climate `activating` for the whole 45 s budget
        after Internet had already registered. The unit stays queued and is
        still reported deferred; only the leftover wait is bounded.
        """
        lines = self._run(stuck=("ovip-sys-veh-climate.service",),
                          NAC_STOCK_HMI_STAGGER_SECS="4")
        defer = [line for line in lines if line.startswith("NAC_STOCK_HMI_DEFER ")]
        self.assertEqual(len(defer), 1, lines)
        waited = int(defer[0].rsplit("waited=", 1)[1].rstrip("s"))
        self.assertLess(waited, 45, defer[0])
        self.assertGreaterEqual(waited, 4, defer[0])
        self.assertTrue(any(line.startswith("NAC_STOCK_HMI_CLIMATE_HOLD ")
                            for line in lines), lines)
        self.assertIn("NAC_STOCK_CLIMATE_QUEUE_SECS:-$stagger", BROKER.read_text())

    def test_shared_budget_comes_from_one_knob(self):
        lines = self._run(NAC_STOCK_HMI_QUEUE_SECS="3",
                          stuck=("ovip-sys-veh-climate.service",))
        defer = [line for line in lines if line.startswith("NAC_STOCK_HMI_DEFER ")][0]
        self.assertIn("waited=3s", defer)
        self.assertIn("NAC_STOCK_HMI_QUEUE_SECS:-45", self.queue)
        self.assertIn("NAC_STOCK_INTERNET_WAITS:-90", BROKER.read_text())
        self.assertIn("state=internet_owner", BROKER.read_text())

    def test_no_unit_is_cancelled(self):
        lines = self._run(stuck=("ovip-sys-veh-climate.service",
                                 "ovip-sys-media-app.service"))
        self.assertEqual(len([line for line in lines
                              if line.startswith("NAC_STOCK_HMI_DEFER ")]), 2, lines)
        self.assertEqual(len([line for line in lines
                              if line.startswith("SYSTEMCTL ")]), 6, lines)

    def test_settings_still_reported_separately(self):
        """The NAC_STOCK_SETTINGS contract (bounded owner wait) is untouched."""
        text = BROKER.read_text()
        self.assertIn("NAC_STOCK_SETTINGS=queued owner=", text)
        self.assertIn('while [ "$tries" -lt "$settings_waits" ]', text)
        self.assertIn('settings_waits=${NAC_STOCK_SETTINGS_WAITS:-90}', text)
        # ...and it is not part of the app-queue budget section.
        self.assertNotIn('while [ "$tries" -lt "$settings_waits" ]',
                         text[text.index("queue_budget="):])


class QuietBootTests(unittest.TestCase):
    """NAC_BOOT_QUIET=1 lowers systemd chatter, keeps every marker."""

    def setUp(self):
        self.text = RUN_NATIVE.read_text()

    def test_defaults_and_quiet_flags(self):
        self.assertIn("systemd.log_level=$boot_log_level", self.text)
        self.assertIn("systemd.show_status=$boot_show_status", self.text)
        self.assertIn("systemd.log_target=console", self.text)
        self.assertIn("boot_log_level=info", self.text)
        self.assertIn("boot_show_status=1", self.text)
        self.assertIn("boot_log_level=warning", self.text)
        self.assertIn("boot_show_status=0", self.text)

    def test_strict_value(self):
        self.assertIn("boot_quiet=${NAC_BOOT_QUIET:-0}", self.text)
        proc = subprocess.run([str(RUN_NATIVE), "--stock-os"], capture_output=True,
                              text=True, timeout=120,
                              env=dict(os.environ, NAC_BOOT_QUIET="yes",
                                       NAC_QEMU_GATE_HELD="1"))
        self.assertEqual(proc.returncode, 2, proc.stderr)
        self.assertIn("NAC_BOOT_QUIET must be 0 or 1", proc.stderr)

    def test_fullos_markers_are_guest_emitted(self):
        # The witness/headless parsers read NAC_FULLOS_* from the console; those
        # lines come from unit scripts straight to /dev/console, so systemd's
        # log level cannot drop them.
        self.assertIn("exec >/dev/console 2>&1", PREPARE.read_text())
        for path, token in (
                (PREPARE, "NAC_FULLOS_PREPARE_BEGIN"),
                (PREPARE, "NAC_FULLOS_BUS_READY addr=unix:path=/run/dbus/system_bus_socket"),
                (BROKER, "NAC_FULLOS_BROKER_BEGIN"),
                (BROKER, "NAC_FULLOS_HMIAFKW_FINAL"),
                (REPORT, "NAC_FULLOS_SYSTEM state="),
                (HMI_ASSETS, "NAC_FULLOS_HMI_ASSETS_DONE")):
            self.assertIn(token, path.read_text())
        # Quieting is a boot-cmdline knob only: no unit script reads it.
        for path in (PREPARE, BROKER, HMI_ASSETS):
            self.assertNotIn("NAC_BOOT_QUIET", path.read_text())


class InitramfsDisplayStagingTests(unittest.TestCase):
    def test_helpers_override_display_payload_with_one_copy(self):
        stage = STAGE.read_text()
        start = stage.index("$BB mkdir -p /tmp/nac 2>/dev/null")
        end = stage.index("# Software-compose selection marker", start)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "nac").mkdir()
            (root / "nac/libGAL.so").write_text("display copy")
            (root / "nac/assets").write_text("display assets")
            (root / "nac-full/helpers").mkdir(parents=True)
            (root / "nac-full/helpers").chmod(0o770)
            (root / "nac-full/helpers/libGAL.so").write_text("current helper")
            script = (stage[start:end]
                      .replace("/tmp/nac", '"$FIXTURE/staged"')
                      .replace("/nac-full", '"$FIXTURE/nac-full"')
                      .replace("/nac/", '"$FIXTURE/nac"/')
                      .replace("test -d /nac;", 'test -d "$FIXTURE/nac";'))
            worker = """busybox() {
                if [ "$1" = cp ]; then echo "$3" >>"$FIXTURE/copies"; fi
                command "$@"
            }
            BB=busybox
            """
            subprocess.run(["sh", "-ec", worker + script], check=True,
                           capture_output=True, text=True,
                           env=dict(os.environ, FIXTURE=td, NAC_FULLOS_WITH_DISPLAY="1"))
            self.assertEqual((root / "staged/libGAL.so").read_text(), "current helper")
            self.assertEqual((root / "staged/assets").read_text(), "display assets")
            self.assertEqual((root / "staged").stat().st_mode & 0o777, 0o755)
            self.assertEqual((root / "copies").read_text().splitlines(),
                             [f"{td}/nac/.", f"{td}/nac-full/helpers/."])


if __name__ == "__main__":
    unittest.main()
