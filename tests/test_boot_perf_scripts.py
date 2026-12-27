"""Offline stock boot checks with recording shell stubs."""
import subprocess
import tempfile
import unittest
from pathlib import Path

OVERLAY = Path(__file__).resolve().parents[1] / "emulator-rt/guest/stock-overlay"
BROKER = (OVERLAY / "broker.sh").read_text()
REPORT = (OVERLAY / "report.sh").read_text()


def run_shell(script, **env):
    result = subprocess.run(["sh", "-uc", script], text=True, capture_output=True,
                            env={"PATH": "/usr/bin:/bin", **env}, timeout=5)
    if result.returncode:
        raise AssertionError(result.stderr)
    return result.stdout


class BootPerfTest(unittest.TestCase):
    def test_queue_queries_once_per_pass_in_order(self):
        queue = BROKER[BROKER.index("queue_budget="):BROKER.index("# InternetApplication can")]
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "calls"
            out = run_shell("""
                hmi_app_specs='a.service:A b.service:B c.service:C'
                DEST=master IDEST=legacy hmi_probe_attempts=0
                refresh_bus_names() { :; }
                clear_bus_names() { :; }
                owned() { [ "$1" = master ] || [ "$1" = legacy ]; }
                stock_hmi_responsive() { return 0; }
                sleep() { :; }
                systemctl() {
                    echo "$*" >>"$LOG"
                    case "$2" in
                        wayland.service) echo active; echo active ;;
                        a.service) echo active; echo inactive; echo inactive ;;
                        b.service) echo activating; echo failed; return 3 ;;
                    esac
                }
            """ + queue, LOG=str(log), NAC_STOCK_HMI_QUEUE_SECS="1",
                            NAC_STOCK_HMI_STAGGER_SECS="0")
            self.assertEqual(log.read_text().splitlines(), [
                "is-active wayland.service ovip-sys-hmi-uifwksurfacemanager.service",
                "is-active a.service b.service c.service",
                "--no-block start b.service", "--no-block start c.service",
                "is-active b.service c.service", "is-active b.service c.service"])
            self.assertIn("bus=A state=already_active active=active", out)
            self.assertIn("bus=B state=deferred active=activating", out)
            self.assertIn("bus=C state=deferred active=failed", out)

    def test_short_batch_never_shifts_states(self):
        helpers = BROKER[BROKER.index("snapshot_states()"):BROKER.index("prestart_spent=0")]
        out = run_shell(helpers + """
            systemctl() {
                if [ "$#" = 3 ] || [ "$2" = b ]; then echo active; else echo failed; fi
            }
            snapshot_states a b
            next_state a; echo "$st"
            next_state b; echo "$st"
        """)
        self.assertEqual(out.splitlines(), ["failed", "active"])

    def test_bulk_dumps_are_opt_in(self):
        start = REPORT.index("if [ -x /usr/bin/journalctl ]; then", REPORT.index("NAC_FULLOS_HMIAFKW_DB_QSF"))
        code = REPORT[start:REPORT.index("# The host requires multi-user", start)]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "dltoffline").mkdir()
            (root / "dltoffline/sample.dlt").touch()
            journal = root / "journal"
            journal.write_text('#!/bin/sh\necho "ISettings interface is not available"\necho NAC_FULLOS_BROKER\n')
            journal.chmod(0o755)
            code = code.replace("/tmp/", tmp + "/").replace("/usr/bin/journalctl", str(journal))
            code = code.replace("/run/nac-full/", tmp + "/").replace("/usr/bin/timeout", "convert_stub")
            code = 'convert_stub() { echo DispMgr; }\n' + code
            for flag in (None, "0", "1"):
                with self.subTest(flag=flag):
                    out = run_shell(code, **({} if flag is None else {"NAC_FULL_REPORT_DUMP": flag}))
                    self.assertIn("NAC_FULLOS_HMIAFKW_MISSING internalapp=0 settings=1 datetime=0", out)
                    for marker in ("NAC_FULLOS_HMIAFKW_QSF", "NAC_FULLOS_BROKER_LOG",
                                   "NAC_FULLOS_DLT_BEGIN", "DispMgr", "NAC_FULLOS_DLT_END"):
                        self.assertEqual(marker in out, flag == "1", out)
                    self.assertEqual((root / "nac-fullos-dlt.rc").exists(), flag == "1")
