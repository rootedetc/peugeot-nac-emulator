#!/usr/bin/env python3
"""Offline tests for app queue pacing and stock systemd unit staging."""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / "emulator-rt/guest/stock-overlay"
BROKER = OVERLAY / "broker.sh"
STAGE = OVERLAY / "stage.sh"

DEFAULT_ORDER = [
    "ovip-sys-hmi-settings.service",
    "ovip-sys-media-app.service",
    "ovip-sys-veh-drive-app.service",
    "ovip-sys-conn-phone-app.service",
    "ovip-sys-conn-internet-app.service",
    "ovip-sys-veh-climate.service",
]


class StaggeredHmiQueueTests(unittest.TestCase):
    """The `--no-block` launches are paced by readiness, not fixed sleeps."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.act = self.dir / "act"
        self.act.mkdir()
        self.log = self.dir / "log"
        text = BROKER.read_text()
        # The broker's own spec list, so Climate's position is what ships.
        self.specs = text[text.index('hmi_app_specs="'):
                          text.index('if [ "${NAC_STOCK_HMI_APPS:-0}" = "all" ]')]
        # Pass 1..3 exactly as packed: from the budget knobs to the last
        # deferred report (the leading Settings block is covered elsewhere).
        queue = text[text.index("queue_budget="):
                     text.index('echo "NAC_STOCK_HMI_DEFER')]
        defer = text.index('echo "NAC_STOCK_HMI_DEFER', text.index("queue_budget="))
        self.queue = queue + text[defer:text.index("\n        done", defer)
                                 + len("\n        done")]
        # The real responsiveness gate, with its retry loop.
        self.probe = text[text.index("HMI_PROBE_TRIES="):text.index("maps() {")]

    def _run(self, *, ready_after=0, probe_after=1, wayland="active",
             surface="active", **env):
        self.log.write_text("")
        for stale in self.act.iterdir():
            stale.unlink()
        harness = textwrap.dedent(f"""
            ACT='{self.act}'
            LOG='{self.log}'
            DEST=master
            IDEST=legacy
            hmi_apps_enabled=1
            STARTED=
            systemctl() {{
                if [ "$1" = is-active ]; then
                    case "$2" in
                        wayland.service) echo "${{WAYLAND:-active}}" ;;
                        *surfacemanager*) echo "${{SURFACE:-active}}" ;;
                        *)
                            # Type=simple starts are `active` at exec; a unit
                            # that never finishes initialising stays
                            # `activating`, like the stuck Climate unit.
                            case " $STARTED " in
                                *" $2 "*) ;;
                                *) echo activating; return 0 ;;
                            esac
                            at=$(cat "$ACT/unit.$2" 2>/dev/null || echo 0)
                            now=$(cat "$ACT/tick" 2>/dev/null || echo 0)
                            if [ $((now - at)) -ge "${{READY_AFTER:-0}}" ]; then
                                echo active
                            else
                                echo activating
                            fi ;;
                    esac
                    return 0
                fi
                last=
                for last in "$@"; do :; done
                echo "START $last" >>"$LOG"
                echo "START $last"
                STARTED="$STARTED $last"
                case "$last" in
                    *hmi-settings*) b=com.ovip.interHMI.Communication.SettingsHMI ;;
                    *media-app*) b=com.ovip.interHMI.Communication.MediaHMI ;;
                    *veh-drive-app*) b=com.ovip.hmi.DriveService ;;
                    *conn-phone-app*) b=com.ovip.hmi.PhoneService ;;
                    *conn-internet-app*) b=com.ovip.hmi.internet.InternetDataService ;;
                    *veh-climate*) b=com.ovip.hmi.ClimateService ;;
                    *) b= ;;
                esac
                # The unit registers its declared Name= READY_AFTER ticks later.
                echo "$(cat "$ACT/tick" 2>/dev/null || echo 0)" >"$ACT/unit.$last"
                [ -z "$b" ] || echo "$(cat "$ACT/tick" 2>/dev/null || echo 0)" >"$ACT/bus.$b"
                return 0
            }}
            refresh_bus_names() {{ :; }}
            clear_bus_names() {{ :; }}
            owned() {{
                case "$1" in
                    master|legacy) return 0 ;;
                esac
                [ -e "$ACT/bus.$1" ] || return 1
                now=$(cat "$ACT/tick" 2>/dev/null || echo 0)
                at=$(cat "$ACT/bus.$1")
                [ $((now - at)) -ge "${{READY_AFTER:-0}}" ]
            }}
            introspect_has() {{
                n=$(cat "$ACT/probe" 2>/dev/null || echo 0)
                n=$((n + 1))
                echo "$n" >"$ACT/probe"
                [ "$n" -ge "${{PROBE_AFTER:-1}}" ]
            }}
            sleep() {{
                # The stagger/readiness ticks and the probe back-off share one
                # guest clock, exactly like the boot.
                echo "SLEEP $1" >>"$LOG"
                n=$(cat "$ACT/tick" 2>/dev/null || echo 0)
                echo $((n + $1)) >"$ACT/tick"
            }}
        """) + self.specs + self.probe + textwrap.dedent("""
            hmi_apps_enabled=1
        """) + self.queue
        full = dict(os.environ, WAYLAND=wayland, SURFACE=surface,
                    READY_AFTER=str(ready_after), PROBE_AFTER=str(probe_after))
        full.update(env)
        proc = subprocess.run(["/bin/sh", "-c", harness], capture_output=True,
                              text=True, env=full, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        events = [line.split() for line in self.log.read_text().splitlines()]
        return proc.stdout.splitlines(), events

    @staticmethod
    def _markers(lines, name):
        return [line for line in lines if line.startswith(name + " ")]

    @staticmethod
    def _gaps(events):
        """Sleep seconds recorded before each START, in order."""
        gaps, pending = [], []
        for event in events:
            if event[0] == "SLEEP":
                pending.append(event[1])
            else:
                gaps.append(pending)
                pending = []
        return gaps

    def test_climate_is_queued_last(self):
        """Climate never leaves `activating` without CAN frames: queue it last."""
        order = [line.split(":", 1)[0] for line in
                 self.specs.split('hmi_app_specs="', 1)[1].strip().splitlines()
                 if ":" in line]
        self.assertEqual(order, DEFAULT_ORDER, self.specs)
        # Settings stays first: the user needs one real screen immediately.
        self.assertEqual(order[0], "ovip-sys-hmi-settings.service")

    def test_home_ready_requires_responsive_hmi_and_emits_once(self):
        source = BROKER.read_text()
        probe = source[source.index('stock_hmi_responsive()'):source.index('maps() {')]
        script = """
        HMI_PROBE_TRIES=1
        refresh_bus_names() { :; }
        clear_bus_names() { :; }
        owned() { return 0; }
        introspect_has() { return "$rc"; }
        """ + probe + """
        rc=1
        stock_hmi_responsive || echo failed
        rc=0
        stock_hmi_responsive
        stock_hmi_responsive
        """
        # Use a fixture on hosts without Linux procfs.
        uptime = self.dir / 'uptime'
        uptime.write_text('12.34 56.78\n')
        output = subprocess.check_output(['sh', '-c', script.replace('/proc/uptime', str(uptime))],
                                         text=True)
        self.assertEqual(output.splitlines(), ['failed',
            'NAC_FULLOS_MILESTONE name=HOME_READY guest_s=12.34 source=hmi_introspection'])

    def test_compositor_stack_is_awaited_once_before_the_first_app(self):
        out, events = self._run(wayland="activating", surface="activating",
                                NAC_STOCK_HMI_PRESTART_SECS="5")
        prestart = self._markers(out, "NAC_STOCK_HMI_PRESTART")
        self.assertEqual(len(prestart), 1, out)
        self.assertIn("waited=5s", prestart[0])
        self.assertIn("wayland=activating", prestart[0])
        # The barrier is bounded and never blocks the queue: every app is still
        # handed to systemd afterwards, in order.
        self.assertEqual([e[1] for e in events if e[0] == "START"],
                         DEFAULT_ORDER, out)

    def test_active_compositor_stack_costs_no_wait(self):
        out, events = self._run()
        self.assertIn("NAC_STOCK_HMI_PRESTART wayland=active surface=active waited=0s",
                      out)
        self.assertNotIn("SLEEP", [e[0] for e in events], events)

    def test_pacing_waits_only_until_the_previous_app_registers(self):
        """The stagger is an upper bound: readiness ends the wait early."""
        out, events = self._run(ready_after=2, NAC_STOCK_HMI_STAGGER_SECS="10")
        stagger = self._markers(out, "NAC_STOCK_HMI_STAGGER")
        self.assertEqual(len(stagger), 5, out)
        for line in stagger:
            self.assertIn("ready=1", line)
            self.assertIn("waited=2s", line)
            self.assertIn("sleep=10s", line)
        # 5 gaps x 2 ticks instead of the old fixed 5 x 30 s.
        gaps = self._gaps(events)
        self.assertEqual(gaps[0], [], events)
        self.assertEqual(gaps[1:], [["1", "1"]] * 5, events)

    def test_pacing_pays_the_full_bound_for_an_app_that_never_registers(self):
        out, events = self._run(ready_after=99, NAC_STOCK_HMI_STAGGER_SECS="4")
        stagger = self._markers(out, "NAC_STOCK_HMI_STAGGER")
        self.assertEqual(len(stagger), 5, out)
        for line in stagger:
            self.assertIn("ready=0", line)
            self.assertIn("waited=4s", line)
        gaps = self._gaps(events)
        self.assertEqual(gaps[0], [], events)
        self.assertEqual(gaps[1:], [["1"] * 4] * 5, events)
        # A stuck app still does not cancel the queue: all six are queued.
        queued = self._markers(out, "NAC_STOCK_HMI_APP")
        self.assertEqual(len([x for x in queued if "state=queued" in x]), 6, out)

    def test_pacing_default_is_ten_seconds_and_clamped_to_30(self):
        def first_stagger(**env):
            out, _ = self._run(ready_after=99, **env)
            return self._markers(out, "NAC_STOCK_HMI_STAGGER")[0]

        self.assertIn("sleep=10s", first_stagger())
        self.assertIn("NAC_STOCK_HMI_STAGGER_SECS:-10", BROKER.read_text())
        self.assertIn("sleep=20s", first_stagger(NAC_STOCK_HMI_STAGGER_SECS="20"))
        # Junk falls back to the 10 s default, never to "no pacing".
        self.assertIn("sleep=10s", first_stagger(NAC_STOCK_HMI_STAGGER_SECS="later"))
        # A runaway value is clamped so a typo cannot stall the boot.
        self.assertIn("sleep=30s", first_stagger(NAC_STOCK_HMI_STAGGER_SECS="999"))

    def test_pacing_zero_is_the_explicit_opt_out(self):
        out, events = self._run(ready_after=99, NAC_STOCK_HMI_STAGGER_SECS="0")
        self.assertEqual(self._markers(out, "NAC_STOCK_HMI_STAGGER"), [], out)
        # Every start lands back to back; only the bounded readiness poll after
        # the last one still sleeps.
        gaps = self._gaps(events)
        self.assertEqual(gaps[:len(DEFAULT_ORDER)], [[]] * len(DEFAULT_ORDER), events)
        self.assertEqual([e[1] for e in events if e[0] == "START"],
                         DEFAULT_ORDER, out)

    def test_one_responsiveness_probe_serves_the_whole_queue(self):
        """A live HMI is proved once, not 2 s + 2 s + 3 s per app."""
        out, events = self._run(NAC_STOCK_HMI_STAGGER_SECS="0")
        probe = self._markers(out, "NAC_STOCK_HMI_PROBE")
        self.assertEqual(probe, ["NAC_STOCK_HMI_PROBE phase=barrier "
                                 "responsive=1 probes=1"], out)
        self.assertEqual((self.act / "probe").read_text().strip(), "1")
        self.assertFalse([x for x in out if "state=unresponsive_hmi" in x], out)

    def test_transient_probe_failure_is_retried_instead_of_skipping_apps(self):
        """One slow introspection must not skip the whole carousel.

        2026-12-20: a single `NAC_STOCK_SETTINGS=unresponsive_hmi` left
        Settings, Media, Drive, Phone and Internet unstarted for the run.
        """
        out, events = self._run(probe_after=2, NAC_STOCK_HMI_STAGGER_SECS="0")
        self.assertFalse([x for x in out if "state=unresponsive_hmi" in x], out)
        self.assertIn("probes=2", self._markers(out, "NAC_STOCK_HMI_PROBE")[0], out)
        self.assertEqual([e[1] for e in events if e[0] == "START"],
                         DEFAULT_ORDER, out)

    def test_probe_attempts_are_clamped_and_junk_falls_back(self):
        """A wedged HMI must cost a bounded number of probes per app."""

        def attempts(value):
            out, _ = self._run(probe_after=999, NAC_STOCK_HMI_STAGGER_SECS="0",
                               NAC_STOCK_HMI_PROBE_TRIES=value)
            line = self._markers(out, "NAC_STOCK_HMI_PROBE")[0]
            return int(line.rsplit("probes=", 1)[1])

        self.assertEqual(attempts("3"), 3)
        self.assertEqual(attempts("1"), 1)
        self.assertEqual(attempts("0"), 1)
        self.assertEqual(attempts("99"), 6)
        self.assertEqual(attempts("later"), 3)

    def test_dead_probe_reports_every_app_without_breaking_the_queue(self):
        out, _ = self._run(probe_after=999, NAC_STOCK_HMI_STAGGER_SECS="0")
        skipped = [x for x in out if "state=unresponsive_hmi" in x]
        self.assertEqual(len(skipped), len(DEFAULT_ORDER), out)
        # The safety gate is intact: still skipped, with the attempt count.
        for line in skipped:
            self.assertIn("probes=3", line)
        # ...and the gate is re-armed for every app instead of being skipped
        # silently after the first failure: one barrier probe plus three
        # attempts per app.
        self.assertEqual((self.act / "probe").read_text().strip(), "21")

    def test_readiness_deadline_is_shared_and_wall_clock_bounded(self):
        out, _ = self._run(ready_after=99, NAC_STOCK_HMI_STAGGER_SECS="0")
        self.assertIn("NAC_STOCK_HMI_QUEUE_SECS:-45", self.queue)
        self.assertIn("NAC_STOCK_CLIMATE_QUEUE_SECS:-$stagger", BROKER.read_text())
        waits = [line for line in out if line.startswith("NAC_STOCK_HMI_APP ")
                 and "waited=" in line]
        self.assertTrue(waits, out)
        for line in waits:
            spent = int(line.rsplit("waited=", 1)[1].rstrip("s"))
            self.assertLessEqual(spent, 45, line)
        # A dead queue still ends at the shared deadline instead of looping.
        self.assertIn("waited=45s", waits[-1], waits)
        # The deadline is measured on the guest clock, so a probe that takes
        # longer than its 1 s tick cannot stretch it.
        self.assertIn('wall=$(( queue_clock - poll_start ))', self.queue)

    def test_queue_clock_is_fork_free_and_handles_invalid_uptime(self):
        self.assertNotIn('$(uptime_now)', self.queue)
        self.assertNotIn('$(read_queue_clock)', self.queue)
        reader = self.queue.split('read_queue_clock() {', 1)[1].split('\n        }', 1)[0]
        for sample, expected in [('195.19 12.30', '195'), ('bad', '0'), ('', '0')]:
            script = reader.replace('< /proc/uptime', '') + '\necho "$queue_clock"'
            result = subprocess.run(['sh', '-eu', '-c', script], text=True,
                                    input=sample + '\n', capture_output=True, check=True)
            self.assertEqual(result.stdout.strip(), expected)

    def test_no_per_unit_retry_loop_in_the_queue(self):
        # One budget, no per-unit `tries < 15` polling loop any more (the
        # leading Settings block keeps its own 15-tick bound, which
        # tests/test_stock_wayland_carousel.py pins).
        self.assertNotIn('while [ "$tries" -lt 15 ]', self.queue)
        body = "\n".join(line for line in self.queue.splitlines()
                         if not line.lstrip().startswith("#"))
        # No `break` aborts the app loop: every unit is either queued or
        # reported with a state marker.
        loop = body[body.index("for spec in $hmi_app_specs; do"):]
        loop = loop[:loop.index("\n        done")]
        # Nested readiness polls may break; the app loop itself never does.
        self.assertFalse([line for line in loop.splitlines()
                          if line == " " * 12 + "break"], loop)
        for state in ("already_active", "missing_hmi", "unresponsive_hmi",
                      "start_failed", "queued"):
            self.assertIn(f"state={state}", loop)

    def test_every_app_is_queued_even_when_none_resolves(self):
        out, _ = self._run(ready_after=99, NAC_STOCK_HMI_STAGGER_SECS="0")
        queued = [line for line in out
                  if line.startswith("NAC_STOCK_HMI_APP ") and "state=queued" in line]
        self.assertEqual(len(queued), 6, out)
        deferred = [line for line in out
                    if line.startswith("NAC_STOCK_HMI_DEFER ")]
        self.assertEqual(len(deferred), 6, out)
        self.assertTrue(all("next=continue" in line for line in deferred), out)


class PostAbortRecoveryDropinTests(unittest.TestCase):
    """stage.sh drop-ins that survive an abort / slow Mesa softpipe start."""

    @classmethod
    def setUpClass(cls):
        cls.stage = STAGE.read_text()

    def _body(self, unit):
        pattern = (r"\$BB cat <<'EOF' > /run/nac-etc-systemd/"
                   + re.escape(unit) + r"\.service\.d/zz-nac-stock-wayland\.conf\n(.*?)\nEOF")
        m = re.search(pattern, self.stage, re.S)
        self.assertIsNotNone(m, f"missing stock-wayland drop-in for {unit}")
        return m.group(1)

    def test_uifwkappprocess_retries_after_cooldown(self):
        body = self._body("ovip-sys-hmi-uifwkappprocess")
        self.assertIn("Restart=on-failure", body)
        self.assertIn("RestartSec=30s", body)
        self.assertNotIn("ExecStart=", body)

    def test_master_orders_stock_audio_provider_before_hmi(self):
        body = self._body("ovip-sys-hmi-uifwkmasterprocess")
        self.assertIn("Wants=ovip-core-audio-system-adapter.service", body)
        self.assertIn("After=ovip-core-audio-system-adapter.service", body)
        self.assertRegex(self._body("ovip-sys-hmi-uifwkappprocess"),
                         r"After=[^\n]*ovip-sys-hmi-uifwkmasterprocess.service")

    def test_carousel_apps_get_tcg_budgets(self):
        for unit in ("ovip-sys-media-app", "ovip-sys-veh-drive-app",
                     "ovip-sys-conn-phone-app", "ovip-sys-conn-internet-app"):
            body = self._body(unit)
            for line in ("WatchdogSec=0", "TimeoutStartSec=900",
                         "TimeoutStopSec=600s"):
                self.assertIn(line, body, unit)
            self.assertNotIn("ExecStart=", body, unit)
        # Their .d directories are created with the initramfs busybox.
        for unit in ("ovip-sys-media-app", "ovip-sys-veh-drive-app",
                     "ovip-sys-conn-phone-app", "ovip-sys-conn-internet-app"):
            self.assertIn(f"/run/nac-etc-systemd/{unit}.service.d \\\n",
                          self.stage)

    def test_stock_wayland_writes_bounded_watchdog_dropins(self):
        begin = self.stage.index("        $BB mkdir -p", self.stage.index(
            "# Restore only the non-display"))
        end = self.stage.index("\nNAC_STAGE_STOCK_DROPINS", begin)
        script = self.stage[begin:end] + "\nNAC_STAGE_STOCK_DROPINS\n"
        script = script.replace("/run/nac-etc-systemd/", "./units/")
        with tempfile.TemporaryDirectory() as tmp:
            units = ("wayland", "ovip-core-ssw-display-manager",
                     "node-health-monitor", "ovip-sys-hmi-uifwkmasterprocess",
                     "ovip-sys-hmi-uifwkappprocess", "ovip-sys-hmi-settings",
                     "ovip-sys-veh-climate")
            for unit in units:
                directory = Path(tmp) / "units" / (unit + ".service.d")
                directory.mkdir(parents=True)
                (directory / "zz-tcg.conf").write_text(
                    "[Service]\nWatchdogSec=0\nTimeoutStartSec=300\n")
            subprocess.run(["sh", "-ec", script], cwd=tmp, check=True,
                           capture_output=True)
            for unit in units:
                directory = Path(tmp) / "units" / (unit + ".service.d")
                with self.subTest(unit=unit):
                    dropin = sorted(directory.glob("*.conf"))[-1]
                    self.assertEqual(dropin.read_text().splitlines(), [
                        "[Service]", "WatchdogSec=1800s", "TimeoutStartSec=900",
                        "TimeoutStopSec=600s",
                    ])

    def test_removes_recovery_from_all_ram_units_and_dropins(self):
        import shutil
        stock = Path(os.environ.get("NAC_TEST_STOCK_UNITS", str(
            Path(os.environ.get("NAC_ASSETS", ROOT)) / "firmware/w4-44.07.33.32/"
            "unpacked/rootfs-nand/ubifs-root/etc/systemd/system")))
        fix = self.stage.split("    # Promote lower-priority stock definitions", 1)[1]
        fix = fix[fix.index("    $BB sh <<'NAC_STAGE_FILTER'"):
                  fix.index("    # Masks:")]
        with tempfile.TemporaryDirectory() as tmp:
            ram = Path(tmp) / "ram"
            if stock.is_dir():
                shutil.copytree(stock, ram, symlinks=True)
            else:
                ram.mkdir()
            (ram / "example.service").write_text(
                "[Unit]\nOnFailure=conn_recovery@%p.service recovery@%p:3.service keep.service\n"
                "OnFailure=emergency.target\n[Service]\nExecStart=/bin/false\n")
            (ram / "example.service.d").mkdir(exist_ok=True)
            (ram / "example.service.d" / "99-test.conf").write_text(
                "[Unit]\nOnFailure=recovery@%p:3.service\n")
            vendor = Path(tmp) / "vendor"
            vendor.mkdir()
            (vendor / "vendor.service").write_text("[Unit]\nOnFailure=recovery@%p:3.service\n")
            (vendor / "example.service").write_text("[Unit]\nOnFailure=recovery@%p:9.service\n")
            files = [p for p in list(ram.iterdir()) + list(ram.glob("*.d/*.conf"))
                     if p.is_file() and not p.is_symlink()]
            before = {p: p.read_bytes() for p in files}
            script = fix.replace("/run/nac-etc-systemd/", "./ram/").replace(
                "/mnt/root/usr/lib/systemd/system /mnt/root/lib/systemd/system", "./vendor ./empty")
            subprocess.run(["sh", "-ec", script], cwd=tmp, check=True,
                           capture_output=True)
            for path, data in before.items():
                # Only recovery tokens may disappear; all other lines survive.
                expected = []
                for line in data.decode().splitlines():
                    if re.match(r"^\s*OnFailure\s*=", line):
                        prefix, value = line.split("=", 1)
                        words = value.split()
                        kept = [w for w in words if not re.match(r"^(conn_)?recovery@", w)]
                        if kept != words:
                            if kept:
                                expected.append("OnFailure=" + " ".join(kept))
                            continue
                    expected.append(line)
                self.assertEqual(path.read_text().splitlines(), expected, str(path))
            self.assertEqual((ram / "vendor.service").read_text(), "[Unit]\n")
            self.assertIn("swl-manager.service", (OVERLAY / "mask.list").read_text().splitlines())

    def test_initramfs_busybox_rules_still_hold(self):
        subprocess.run(["sh", "-n", str(STAGE)], check=True)
        subprocess.run(["sh", "-n", str(BROKER)], check=True)
        executable = "\n".join(line for line in self.stage.splitlines()
                               if not line.lstrip().startswith("#"))
        self.assertNotIn("$((", executable)

    def test_nav_start_dropins_are_gated_and_give_tcg_budgets(self):
        self.assertIn(
            "if $BB grep -qw 'nac[.]nav_start=1' /proc/cmdline || $BB test -e /nac-full/with-nav-start; then",
            self.stage,
        )
        for unit in ("navkit", "genkit", "positioning-app", "navapp"):
            self.assertIn(f"/run/nac-etc-systemd/{unit}.service.d", self.stage)
            m = re.search(
                r"\$BB cat <<'EOF' > /run/nac-etc-systemd/"
                + re.escape(unit) + r"\.service\.d/zz-nac-stock-nav\.conf\n(.*?)\nEOF",
                self.stage, re.S,
            )
            self.assertIsNotNone(m, f"missing zz-nac-stock-nav.conf for {unit}")
            body = m.group(1)
            for expected in ("WatchdogSec=0", "TimeoutStartSec=900", "TimeoutStopSec=600s"):
                self.assertIn(expected, body, unit)
            self.assertNotIn("ExecStart=", body, unit)
            if unit == "genkit":
                self.assertIn("TimeoutSec=900s", body)

    def test_nav_start_emits_mesa_dropins_for_genkit_and_navapp_only(self):
        m = re.search(
            r'for _nav_wl_unit in ([^;]+); do\s+'
            r'if ! \$BB test -f "/run/nac-etc-systemd/\$\{_nav_wl_unit\}\.d/zz-mesa-wayland\.conf"; then\s+'
            r'\$BB cat <<\'EOF\' > "/run/nac-etc-systemd/\$\{_nav_wl_unit\}\.d/zz-mesa-wayland\.conf"\n(.*?)\nEOF',
            self.stage,
            re.S,
        )
        self.assertIsNotNone(m, "missing nav Mesa/Wayland drop-in loop in stage.sh")
        units = m.group(1).split()
        self.assertEqual(units, ["genkit.service", "navapp.service"])
        self.assertNotIn("navkit.service", units)
        self.assertNotIn("positioning-app.service", units)
        body = m.group(2)
        for expected in (
            "Wants=ovip-sys-hmi-uifwksurfacemanager.service",
            "After=wayland.service ovip-sys-hmi-uifwksurfacemanager.service",
            "Environment=EGL_PLATFORM=wayland",
            "Environment=LIBGL_ALWAYS_SOFTWARE=1",
            "Environment=GALLIUM_DRIVER=softpipe",
            "Environment=LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri",
            "Environment=LD_LIBRARY_PATH=/tmp/nac-mesa-client",
            "Environment=LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so",
            "Environment=LP_NUM_THREADS=1",
        ):
            self.assertIn(expected, body)
        self.assertIn("NAC_FULLOS_STAGE_NAV_START enabled=1 dropins=6", self.stage)

    def test_nav_start_preloads_nav_holder_only_on_navkit_when_staged(self):
        block = (
            "if $BB test -f /nac-full/helpers/libNacNavHolderBind.so; then\n"
            "            $BB cat <<'EOF' >> /run/nac-etc-systemd/navkit.service.d/zz-nac-stock-nav.conf\n"
            "Environment=LD_PRELOAD=/tmp/nac/libNacNavHolderBind.so\n"
            "Environment=NAC_NAV_HOLDER_BIND=1\n"
            "Environment=NAC_NAV_HOLDER_FDWATCH=1\n"
            "EOF\n"
            '            echo "NAC_FULLOS_STAGE_NAV_HOLDER enabled=1 unit=navkit.service"\n'
            "        fi"
        )
        self.assertIn(block, self.stage)
        self.assertEqual(self.stage.count("libNacNavHolderBind.so"), 2)

    def test_broker_queues_nav_stack_only_when_nav_start_enabled(self):
        broker = BROKER.read_text()
        self.assertIn('if [ "$nav_start_enabled" = 1 ]; then', broker)
        self.assertIn("positioning-app.service:org.genivi.positioning.EnhancedPosition", broker)
        self.assertIn("genkit.service:org.genivi.navigationcore.MapMatchedPosition", broker)
        self.assertIn("navkit.service:", broker)
        self.assertIn('elif [ "$nav_start_enabled" = 1 ]; then', broker)
        # Non---nav-map path skips nav units and never duplicates navapp under all.
        self.assertIn('if [ "${NAC_STOCK_HMI_APPS:-0}" != "all" ]; then', broker)


if __name__ == "__main__":
    unittest.main()
