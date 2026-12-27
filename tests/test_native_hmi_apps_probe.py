"""Offline checks for the native HMI diagnostics."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
BROKER = ROOT / "emulator-rt/guest/stock-overlay/broker.sh"

sys.path.insert(0, str(ROOT / "tools"))
import native_hmi_apps_probe as probe


class HmiProbeTests(unittest.TestCase):
    def test_default_and_invalid(self):
        builder = Mock()
        probe.pack(builder, {})
        for key in ("NAC_TCG_WATCHDOG", "NAC_HMI_DIAG", "NAC_TCG_WAYLAND_GRACE",
                    "NAC_TCG_RADIO_BUDGET"):
            with self.assertRaises(ValueError):
                probe.pack(builder, {key: "yes"})
        builder.add_file.assert_not_called()

    def test_wayland_grace_only_changes_watchdog(self):
        builder = Mock()
        probe.pack(builder, {"NAC_TCG_WAYLAND_GRACE": "1"})
        builder.add_file.assert_called_once_with(
            "nac-full/run/systemd/system/wayland.service.d/zz-tcg-grace.conf",
            b"[Service]\nWatchdogSec=60s\n")

    def test_scoped_overrides(self):
        builder = Mock()
        probe.pack(builder, {"NAC_TCG_WATCHDOG": "1"})
        calls = builder.add_file.call_args_list
        paths = {c.args[0] for c in calls}
        for unit in ("ovip-sys-hmi-uifwkappprocess.service",
                     "ovip-sys-hmi-uifwksurfacemanager.service",
                     "ovip-core-audio-system-adapter.service",
                     "ovip-core-ssw-display-manager.service",
                     # The two `NAC_STOCK_HMI_APPS=all` extra carousel entries.
                     "ovip-sys-conn-carplayapplication.service",
                     "navapp.service"):
            self.assertIn(f"nac-full/run/systemd/system/{unit}.d/zz-tcg.conf",
                          paths)
        self.assertEqual(len(calls), 14)
        self.assertEqual(len(paths), 14)
        for call in calls:
            path, data = call.args
            self.assertTrue(path.endswith(".service.d/zz-tcg.conf"))
            self.assertIn(b"WatchdogSec=0\n", data)
        # Exactly one unit gets its own (fail-fast) budget; the other thirteen
        # keep the default TCG start budget.
        self.assertEqual(len(probe.UNITS), 14)
        defaults = [c for c in calls if c.args[1] == probe.DEFAULT_DROPIN]
        self.assertEqual(len(defaults), 13)
        self.assertEqual(probe.DEFAULT_DROPIN,
                         b"[Service]\nWatchdogSec=0\nTimeoutStartSec=300\n")

    def test_display_manager_fails_fast(self):
        """A wedged DispMgrDaemon must not hold `activating` for an hour.

        DispMgrDaemon hardcodes an 8000 ms getSockAddress() timer and skips
        sd_notify("READY=1") when it misses it. Under the shared
        TimeoutStartSec=3600s drop-in systemd kept the wedged unit in
        `activating` for the full start budget, and every HMI unit ordered after
        it waited there too. Bound startup without forcing retries.
        """
        builder = Mock()
        probe.pack(builder, {"NAC_TCG_WATCHDOG": "1"})
        conf = {c.args[0]: c.args[1] for c in builder.add_file.call_args_list}
        dm = conf.pop("nac-full/run/systemd/system/"
                      "ovip-core-ssw-display-manager.service.d/zz-tcg.conf")
        self.assertIn(b"WatchdogSec=0\n", dm)
        self.assertIn(b"TimeoutStartSec=90s\n", dm)
        self.assertNotIn(b"Restart=", dm)
        self.assertNotIn(b"RestartSec=", dm)
        self.assertNotIn(b"TimeoutStartSec=300", dm)
        for path, data in conf.items():
            self.assertEqual(data, probe.DEFAULT_DROPIN, path)

    def test_sync_budget_only_for_master_with_tcg_override(self):
        builder = Mock()
        probe.pack(builder, {"NAC_NATIVE_VUC_SYNC": "1"})
        builder.add_file.assert_not_called()
        probe.pack(builder, {"NAC_NATIVE_VUC_SYNC": "1", "NAC_TCG_WATCHDOG": "1"})
        conf = dict(call.args for call in builder.add_file.call_args_list)
        for unit in probe.UNITS:
            expected = (b"[Service]\nWatchdogSec=0\nTimeoutStartSec=600s\n"
                        if unit == probe.MASTER else probe.dropin_for(unit))
            self.assertEqual(conf[f"nac-full/run/systemd/system/{unit}.d/zz-tcg.conf"],
                             expected)

    def test_radio_start_budget_is_opt_in(self):
        """brsCore keeps the stock 90 s start deadline unless asked otherwise.

        The shipped brs-amfmcore.service is Type=notify with no
        TimeoutStartSec, so the radio core inherited systemd's 90 s default and
        systemd aborted it under TCG (`operation timed out. Aborting with
        crashDump.`, brsCore signal 6, Result=timeout). The drop-in moves only
        the start deadline and stays independent of the HMI watchdog lane.
        """
        radio = ("nac-full/run/systemd/system/"
                 "brs-amfmcore.service.d/zz-tcg-radio.conf")
        builder = Mock()
        probe.pack(builder, {})
        builder.add_file.assert_not_called()
        # The HMI watchdog lane alone must not extend the radio deadline.
        probe.pack(builder, {"NAC_TCG_WATCHDOG": "1"})
        paths = {c.args[0] for c in builder.add_file.call_args_list}
        self.assertNotIn(radio, paths)
        self.assertEqual(len(paths), len(probe.UNITS))

        builder.reset_mock()
        probe.pack(builder, {"NAC_TCG_RADIO_BUDGET": "1"})
        builder.add_file.assert_called_once_with(
            radio, b"[Service]\nTimeoutStartSec=600s\n")

        builder.reset_mock()
        probe.pack(builder, {"NAC_TCG_RADIO_BUDGET": "1",
                             "NAC_TCG_WATCHDOG": "1"})
        conf = {}
        for call in builder.add_file.call_args_list:
            self.assertNotIn(call.args[0], conf)
            conf[call.args[0]] = call.args[1]
        data = conf.pop(radio)
        self.assertEqual(data, probe.RADIO_BUDGET_DROPIN)
        self.assertIn(b"TimeoutStartSec=600s\n", data)
        # The shipped unit arms no watchdog; do not arm, disable, mask, restart
        # or pre-notify anything, and keep the stock unit itself untouched.
        for directive in (b"WatchdogSec", b"Restart", b"ExecStart", b"Type=",
                          b"Mask", b"NotifyAccess"):
            self.assertNotIn(directive, data)
        self.assertEqual(len(conf), len(probe.UNITS))
        for unit in probe.UNITS:
            self.assertEqual(
                conf[f"nac-full/run/systemd/system/{unit}.d/zz-tcg.conf"],
                probe.dropin_for(unit), unit)

    def test_diagnostics_independent(self):
        builder = Mock()
        probe.pack(builder, {"NAC_HMI_DIAG": "1"})
        files = {Path(c.args[0]).name: c.args[1] for c in builder.add_file.call_args_list}
        self.assertIn(b"/run/nac-full/hmi-diag.sh", files["nac-hmi-diag.service"])
        subprocess.run(["sh", "-n"], input=files["hmi-diag.sh"], check=True)
        self.assertIn(b"GetConnectionUnixProcessID string:org.ovip.uifwk", files["hmi-diag.sh"])
        self.assertIn(b'nac-broker.service wayland.service', files["hmi-diag.sh"])
        self.assertIn(b'audioconfig|audiocontextprovider', files["hmi-diag.sh"])
        self.assertIn(b'brs-amfmcore.service', files["hmi-diag.sh"])
        # A burst of UI chatter must not evict the earlier kill record.
        awk = files["hmi-diag.sh"].split(b"awk '", 1)[1].split(b"'", 1)[0]
        rows = b"SETT Zone DistriDog::bark() Killed pid sucessfully: 42\n" + b"UIAP other\n" * 100
        out = subprocess.check_output(["awk", awk.decode()], input=rows)
        self.assertIn(b"HMI_PEER_WATCHDOG SETT Zone", out)
        self.assertEqual(out.count(b"UIAP other"), 80)
        self.assertIn(b"-p OnFailure -p Restart", files["hmi-diag.sh"])
        self.assertIn(b'journalctl --no-pager --full -o cat -n 100 -u "$u"', files["hmi-diag.sh"])
        self.assertIn(b'audio=com.contiautomotive.Ovip.Audio.IAudioConfig', files["hmi-diag.sh"])
        self.assertIn(b'--reply-timeout=8000 --dest="$unique" / "$audio.sltGetConfigValue" int32:19', files["hmi-diag.sh"])
        self.assertNotIn("zz-tcg.conf", files)

    def test_observed_and_declared_bus_names(self):
        broker = (Path(__file__).resolve().parents[1] /
                  "emulator-rt/guest/stock-overlay/broker.sh").read_text()
        for unit, name in (("veh-climate", "ClimateService"),
                           ("veh-drive-app", "DriveService"),
                           ("conn-phone-app", "PhoneService"),
                           ("conn-internet-app", "internet.InternetDataService")):
            self.assertIn(f"ovip-sys-{unit}.service:com.ovip.hmi.{name}\n", broker)


class MockVehicleClockTests(unittest.TestCase):
    """kick_carinfo_clock() must never block the single-threaded sensor.

    Probe evidence (Gemini 4 Neon, isolated checkout of dev 6f99decc): three
    sequential 8000 ms dbus_connection_send_with_reply_and_block() calls froze
    the com.contiautomotive.sensor server for 8-24 s. A DispMgrDaemon
    getSockAddress() inside that window exceeded its hardcoded 8000 ms timer,
    skipped sd_notify("READY=1") and wedged
    ovip-core-ssw-display-manager.service in `activating`, blocking the whole
    HMI stack. The pair of guards below is the offline half of that fix: the C
    sends are fire-and-forget, and the display manager fails fast (see
    HmiProbeTests.test_display_manager_fails_fast).
    """

    SRC = ROOT / "emulator-rt/guest-src/nac_mock_vehicle.c"

    def _clock_body(self):
        src = self.SRC.read_text()
        start = src.index("static int kick_send_async")
        return src[start:src.index("static int g_carinfo_owner_last")]

    def test_no_blocking_send_in_kick_carinfo_clock(self):
        body = self._clock_body()
        self.assertIn("static void kick_carinfo_clock(void)", body)
        self.assertNotIn("dbus_connection_send_with_reply_and_block(", body)
        # The one helper every DateTime call now goes through.
        self.assertIn("dbus_message_set_no_reply(msg, 1)", body)
        self.assertIn("dbus_connection_send(g_sys_conn, msg, &serial)", body)
        self.assertIn("dbus_connection_flush(g_sys_conn)", body)
        self.assertEqual(body.count("= kick_send_async("), 3,  # one per call
                         body)
        for member in ("SetTime", "GetDateTimeStatus",
                       "CompleteDateTimeSettings"):
            self.assertIn(f'"{member}"', body)

    def test_statusline_markers_survive(self):
        body = self._clock_body()
        for marker in ("NAC_MOCK_STATUSLINE_CARINFO_NAME",
                       "NAC_MOCK_STATUSLINE_CLOCK_SET ",
                       "NAC_MOCK_STATUSLINE_CLOCK_SET_MSG",
                       "NAC_MOCK_STATUSLINE_CLOCK_SET_REPLY",
                       "NAC_MOCK_STATUSLINE_DATETIME_STATUS",
                       "NAC_MOCK_STATUSLINE_COMPLETE"):
            self.assertIn(marker, body)


class HmiAppQueueTests(unittest.TestCase):
    """The stock HMI app queue must not be cancelled by one stuck unit.

    /tmp/nac-headed-best.log (2026-12-18, dev 2ccb67c5) line 1773 shows
    ``ovip-sys-veh-climate.service ... active=activating`` and line 1774
    ``NAC_STOCK_HMI_DEFER after=ovip-sys-veh-climate.service`` - and nothing
    after it: the old ``break`` left Settings, Drive, Internet, Phone and Media
    unstarted, so the user saw only the sidebars and "The module is loading".
    """

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.act = self.dir / "active"
        self.act.mkdir()

    def _run(self, stuck=("ovip-sys-veh-climate.service",), **env):
        broker = BROKER.read_text()
        start = broker.index('if [ "${NAC_STOCK_FOREGROUND:-0}" = 1 ]; then')
        # The FOREGROUND block that owns the HMI app queue (second occurrence).
        start = broker.index('if [ "${NAC_STOCK_FOREGROUND:-0}" = 1 ]; then',
                             start + 1)
        block = broker[start:broker.index('echo "NAC_FULLOS_HMIAFKW_FINAL"')]
        stuck_pat = "|".join(stuck)
        script = textwrap.dedent(f"""
            ACT='{self.act}'
            DEST=master
            IDEST=legacy
            systemctl() {{
                last=
                for last in "$@"; do :; done
                case "$1" in
                    is-active)
                        case "$2" in
                            {stuck_pat}) echo activating; return 0 ;;
                        esac
                        [ -e "$ACT/$2" ] && echo active || echo activating
                        return 0 ;;
                esac
                echo "SYSTEMCTL $last"
                case "$last" in
                    {stuck_pat}) return 0 ;;   # accepted, never active
                    *hmi-settings*) b=com.ovip.interHMI.Communication.SettingsHMI ;;
                    *media-app*) b=com.ovip.interHMI.Communication.MediaHMI ;;
                    *veh-drive-app*) b=com.ovip.hmi.DriveService ;;
                    *conn-phone-app*) b=com.ovip.hmi.PhoneService ;;
                    *conn-internet-app*) b=com.ovip.hmi.internet.InternetDataService ;;
                    *veh-climate*) b=com.ovip.hmi.ClimateService ;;
                    *) b= ;;
                esac
                : >"$ACT/$last"
                [ -z "$b" ] || : >"$ACT/$b"
                return 0
            }}
            refresh_bus_names() {{ :; }}
            clear_bus_names() {{ :; }}
            owned() {{
                case "$1" in
                    master|legacy) return 0 ;;
                esac
                [ -e "$ACT/$1" ]
            }}
            stock_hmi_responsive() {{ return 0; }}
            sleep() {{ :; }}
        """) + block
        full = dict(os.environ, NAC_STOCK_FOREGROUND="1", NAC_STOCK_HMI_APPS="1")
        full.update(env)
        proc = subprocess.run(["/bin/sh", "-c", script], capture_output=True,
                              text=True, env=full, timeout=120, cwd=self.dir)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout.splitlines()

    def test_settings_is_queued_first(self):
        lines = self._run()
        started = [l.split()[-1] for l in lines if l.startswith("SYSTEMCTL ")]
        self.assertTrue(started, lines)
        self.assertEqual(started[0], "ovip-sys-hmi-settings.service", started)

    def test_stuck_climate_does_not_cancel_the_queue(self):
        lines = self._run()
        defer = [l for l in lines if l.startswith("NAC_STOCK_HMI_DEFER ")]
        self.assertEqual(len(defer), 1, lines)
        self.assertIn("after=ovip-sys-veh-climate.service", defer[0])
        self.assertIn("next=continue", defer[0])
        # Every carousel app is handed to systemd before the shared deadline
        # pass reports the stuck unit: the queue is never serialised behind it.
        queued = [l.split()[-1] for l in lines if l.startswith("SYSTEMCTL ")]
        reports = {l.split()[1].split("=")[1]: l for l in lines
                   if l.startswith("NAC_STOCK_HMI_APP ")}
        for unit in ("ovip-sys-media-app.service",
                     "ovip-sys-veh-drive-app.service",
                     "ovip-sys-conn-phone-app.service",
                     "ovip-sys-conn-internet-app.service"):
            self.assertIn(unit, queued, lines)
            self.assertIn(f"unit={unit} bus=", "\n".join(lines))
            self.assertIn("SYSTEMCTL " + unit, lines)
            self.assertLess(lines.index("SYSTEMCTL " + unit), lines.index(defer[0]),
                            lines)
            self.assertIn(unit, reports)

    def test_one_shared_deadline_for_the_whole_queue(self):
        """No per-unit 15 s wait: unresolved units share one bounded budget."""
        # Climate-only remainder now takes the short extra hold. Leave a second
        # unresolved unit so this pin still measures the shared 45 s budget.
        lines = self._run(stuck=("ovip-sys-veh-climate.service",
                                 "ovip-sys-media-app.service"))
        # The pacing markers carry `waited=<n>s ready=..` too; Climate-only
        # hold lines carry `budget=`. Readiness lines keep `waited=<n>s`.
        waits = [l for l in lines if "waited=" in l
                 and "ready=" not in l and "state=internet_owner" not in l
                 and "CLIMATE_HOLD" not in l]
        self.assertTrue(waits, lines)
        budget = 45
        for line in waits:
            spent = int(line.split("waited=", 1)[1].split("s", 1)[0])
            self.assertLessEqual(spent, budget, line)
        # Two stuck units keep the queue on the shared deadline. The later
        # Internet ownership observation is a separate knob.
        defer = [l for l in lines if l.startswith("NAC_STOCK_HMI_DEFER ")]
        self.assertEqual(len(defer), 2, lines)
        for line in defer:
            self.assertIn("waited=45s", line, lines)
        self.assertFalse(any(l.startswith("NAC_STOCK_HMI_CLIMATE_HOLD ")
                             for l in lines), lines)
        internet = [l for l in lines if "state=internet_owner" in l]
        self.assertEqual(len(internet), 1, lines)
        self.assertGreater(lines.index(internet[0]), lines.index(defer[-1]), lines)
        self.assertIn("owner=1", internet[0])
        text = BROKER.read_text()
        # One budget knob, and no per-unit `tries < 15` polling loop in the app
        # queue any more (the NAC_STOCK_SETTINGS block keeps its own 15-tick
        # bound, which tests/test_stock_wayland_carousel.py pins).
        self.assertIn("NAC_STOCK_HMI_QUEUE_SECS:-45", text)
        self.assertIn("NAC_STOCK_INTERNET_WAITS:-90", text)
        queue = text[text.index("queue_budget="):]
        self.assertNotIn('while [ "$tries" -lt 15 ]', queue)

    def test_no_break_aborts_the_queue(self):
        text = BROKER.read_text()
        i = text.index("NAC_STOCK_HMI_DEFER")
        # Stop before the later Internet ownership observation: that bounded
        # wait may `break` only after the bus is owned, and it cannot cancel
        # a queued unit.
        tail = text[i:text.index("internet_bus=")]
        # The old code did `break` here, which is what stranded the carousel.
        self.assertNotIn("break", tail)
        self.assertIn("next=continue", tail)
        extra = text[text.index("internet_bus="):text.index("NAC_FULLOS_HMIAFKW_FINAL")]
        self.assertIn('if owned "$internet_bus"; then', extra)
        self.assertIn("internet_owner=1", extra)
        self.assertIn("break", extra)
        self.assertLess(extra.index('if owned "$internet_bus"; then'),
                        extra.index("break"))
        # Settings first in the spec list, before the heavy apps.
        specs = text.index("hmi_app_specs=\"")
        self.assertLess(text.index("ovip-sys-hmi-settings.service:", specs),
                        text.index("ovip-sys-veh-climate.service:", specs))
