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
    """The `--no-block` launches are paced instead of fired all at once."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.act = Path(self.tmp.name) / "active"
        self.act.mkdir()
        self.log = Path(self.tmp.name) / "log"
        self.log.unlink(missing_ok=True)
        text = BROKER.read_text()
        start = text.index("queue_budget=")
        defer = text.index('echo "NAC_STOCK_HMI_DEFER')
        self.queue = text[start:text.index("\n        done", defer) + len("\n        done")]
        specs = text[text.index('hmi_app_specs="'):
                     text.index('if [ "${NAC_STOCK_HMI_APPS:-0}" = "all" ]')]
        self.specs = specs

    def _run(self, **env):
        self.log.write_text("")
        # The broker's own spec list, so Climate's position is what ships.
        harness = textwrap.dedent(f"""
            ACT='{self.act}'
            LOG='{self.log}'
            DEST=master
            IDEST=legacy
            hmi_apps_enabled=1
        """) + self.specs + textwrap.dedent("""
            systemctl() {
                if [ "$1" = is-active ]; then
                    if [ "${PREV_ACTIVE:-0}" = 1 ] && [ -e "$ACT/$2" ]; then
                        echo active
                    else
                        echo activating
                    fi
                    return 0
                fi
                last=
                for last in "$@"; do :; done
                echo "START $last" >>"$LOG"
                : >"$ACT/$last"
                return 0
            }
            owned() {
                case "$1" in master|legacy) return 0 ;; esac
                return 1
            }
            stock_hmi_responsive() {
                [ "${HMI_RESPONSIVE:-1}" = 1 ]
            }
            sleep() {
                # Record both the stagger sleeps and the 1 s readiness ticks.
                echo "SLEEP $1" >>"$LOG"
            }
        """) + self.queue
        full = dict(os.environ)
        full.update(env)
        proc = subprocess.run(["/bin/sh", "-c", harness], capture_output=True,
                              text=True, env=full, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        events = [line.split() for line in self.log.read_text().splitlines()]
        return proc.stdout.splitlines(), events

    def test_bus_ownership_alone_does_not_start_more_apps(self):
        out, events = self._run(HMI_RESPONSIVE="0")
        self.assertEqual(events, [])
        self.assertEqual(sum("state=unresponsive_hmi" in line for line in out),
                         len(DEFAULT_ORDER))

    def test_climate_is_queued_last(self):
        """Climate never leaves `activating` without CAN frames: queue it last."""
        order = [line.split(":", 1)[0] for line in
                 self.specs.split("hmi_app_specs=\"", 1)[1].strip().splitlines()
                 if ":" in line]
        self.assertEqual(order, DEFAULT_ORDER, self.specs)
        # Settings stays first: the user needs one real screen immediately.
        self.assertEqual(order[0], "ovip-sys-hmi-settings.service")

    def test_starts_are_staggered_by_default_30s(self):
        out, events = self._run()
        starts = [e[1] for e in events if e[0] == "START"]
        self.assertEqual(starts, DEFAULT_ORDER, out)
        # The stagger is an upper bound: each wait polls the previous Type=notify
        # unit in 2 s ticks. With the stub always reporting `activating`, every
        # following app waits the full 30 s (15 * 2 s).
        gaps, pending = [], []
        for event in events:
            if event[0] == "SLEEP":
                pending.append(event[1])
            else:  # START
                gaps.append(pending)
                pending = []
        self.assertEqual(len(gaps), len(starts), events)
        self.assertEqual(gaps[0], [], events)
        for gap in gaps[1:]:
            self.assertEqual(gap, ["2"] * 15, events)
        markers = [line for line in out if line.startswith("NAC_STOCK_HMI_STAGGER ")]
        self.assertEqual(len(markers), len(starts) - 1, out)
        for line in markers:
            self.assertIn("sleep=30s", line)
            self.assertIn("budget=30s", line)
        self.assertIn("NAC_STOCK_HMI_STAGGER_SECS:-30", BROKER.read_text())

    def test_stagger_continues_early_when_previous_app_is_active(self):
        out, events = self._run(PREV_ACTIVE="1")
        starts = [e[1] for e in events if e[0] == "START"]
        self.assertEqual(starts, DEFAULT_ORDER, out)
        self.assertEqual([e for e in events if e[0] == "SLEEP"], [])
        markers = [line for line in out if line.startswith("NAC_STOCK_HMI_STAGGER ")]
        self.assertEqual(len(markers), len(starts) - 1, out)
        for line in markers:
            self.assertIn("sleep=0s", line)
            self.assertIn("prev_ready=1", line)

    def test_stagger_knob_is_env_tunable_and_clamped(self):
        def stagger_ticks(**env):
            _, events = self._run(**env)
            ticks = [int(e[1]) for e in events if e[0] == "SLEEP"]
            return [t for t in ticks if t != 1]

        self.assertEqual(len(stagger_ticks(NAC_STOCK_HMI_STAGGER_SECS="20")),
                         5 * 10)
        self.assertTrue(all(t == 2 for t in
                            stagger_ticks(NAC_STOCK_HMI_STAGGER_SECS="20")))
        # 0 disables the pacing (old parallel behaviour, opt-in only).
        self.assertEqual(stagger_ticks(NAC_STOCK_HMI_STAGGER_SECS="0"), [])
        # Junk falls back to the 30 s default, never to "no pacing".
        self.assertEqual(len(stagger_ticks(NAC_STOCK_HMI_STAGGER_SECS="later")),
                         5 * 15)
        # A runaway value is clamped so a typo cannot stall the boot.
        self.assertEqual(len(stagger_ticks(NAC_STOCK_HMI_STAGGER_SECS="999")),
                         5 * 30)

    def test_shared_readiness_deadline_is_untouched(self):
        """Pacing delays starts only; it never re-serialises readiness waits."""
        out, events = self._run()
        self.assertIn("NAC_STOCK_HMI_QUEUE_SECS:-45", self.queue)
        # Every unit is still queued and reported; no `break` aborts the queue.
        queued = [line for line in out
                  if line.startswith("NAC_STOCK_HMI_APP ") and "state=queued" in line]
        self.assertEqual(len(queued), 6, out)
        self.assertEqual(len([line for line in out
                              if line.startswith("NAC_STOCK_HMI_DEFER ")]), 6, out)
        self.assertNotIn("break", "\n".join(
            line for line in self.queue.splitlines()
            if not line.lstrip().startswith("#")))

    def test_responsiveness_probe_gets_a_bounded_tcg_grace(self):
        text = BROKER.read_text()
        self.assertIn('--reply-timeout="${4:-3000}"', text)
        self.assertIn(
            'introspect_has "$IPATH" "$IDEST" "$IDEST" "${NAC_STOCK_HMI_PROBE_MS:-15000}"',
            text)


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
        # The TCG watchdog/start/stop budget is preserved, ExecStart untouched.
        self.assertIn("WatchdogSec=0", body)
        self.assertIn("TimeoutStartSec=300", body)
        self.assertIn("TimeoutStopSec=600s", body)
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
            for line in ("WatchdogSec=0", "TimeoutStartSec=300",
                         "TimeoutStopSec=600s"):
                self.assertIn(line, body, unit)
            self.assertNotIn("ExecStart=", body, unit)
        # Their .d directories are created with the initramfs busybox.
        for unit in ("ovip-sys-media-app", "ovip-sys-veh-drive-app",
                     "ovip-sys-conn-phone-app", "ovip-sys-conn-internet-app"):
            self.assertIn(f"/run/nac-etc-systemd/{unit}.service.d \\\n",
                          self.stage)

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


if __name__ == "__main__":
    unittest.main()
