#!/usr/bin/env python3
"""Offline tests for the tile launcher's LUC-context gate (no QEMU, no guest).

The Apps tile needs one piece of *data* the cold emulator rootfs does not have:
the last-user-context app id that a real car writes when the HMI activates an
app's main screen. `NAC_RT_TILE_LUC_SET_APP=1` makes the launcher reproduce
exactly that stock ClientBroker call (`sltMainScreenActive(unit)`) before the
app starts. apps-i (2 landed calls) opened, apps-j (1) and apps-k (0) did not,
so the gate must:

  * create `/tmp/nac/luc-show-enabled` itself (not depend on hmi-start.sh),
  * wait (bounded) for the real master to own `org.ovip.uifwk`,
  * send the stock call with a reply wait (`NAC_DBUS_CALL_WAIT_MS`) and count
    real `REPLY ok` answers,
  * reach the app launch only through that gate: armed when >= 1 ok, or the
    explicit bounded-failure marker (`NAC_TILE_LUC_SET_APP_UNCONFIRMED`),
  * after launch, re-arm (sltLUCEnable + sltMainScreenActive) only while the
    app has not yet performed its own first swap, and stop at the first swap.

These tests source the real launcher (NAC_TILE_LIB_ONLY=1) with fake
dbus-send/call/sleep on PATH and assert the observable markers. They do not
change any verdict rule; `tools/six_tile_witness.py` is untouched here.
"""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
WITNESS = ROOT / "tools/six_tile_witness.py"
HOME_CMD = ROOT / "emulator-rt/guest/nac-home-cmd.sh"
UNIT = "ovip-sys-conn-internet-app.service"


class LucGateTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.nac = self.base / "nac"
        self.work = self.base / "work"
        self.calls = self.base / "calls.log"
        self.count = self.base / "calls.count"
        self.seed_log = self.base / "seed.log"

        # Fake dbus-send: NameHasOwner answers from OWNED, every other call
        # looks like a successful method return.
        (self.bin / "dbus-send").write_text(
            "#!/bin/sh\n"
            "echo \"$@\" >> \"$DBUS_CALLS\"\n"
            "case \"$*\" in\n"
            "  *NameHasOwner*) echo \"boolean ${OWNED:-true}\" ;;\n"
            "  *) echo \"method return sender=:1.1 -> dest=:1.2 reply_serial=2\" ;;\n"
            "esac\n")
        # Fake ld-preload host program: prints the D-Bus reply for a mode.
        (self.bin / "call").write_text(
            "#!/bin/sh\n"
            "n=$(cat \"$CALL_COUNT\" 2>/dev/null || echo 0)\n"
            "n=$((n + 1))\n"
            "echo $n > \"$CALL_COUNT\"\n"
            "echo \"$NAC_DBUS_CALL\" >> \"$CALL_LOG\"\n"
            "if [ -n \"$CALL_DLT\" ]; then\n"
            "  echo \"CPersistence::CKey::save(QString: $CALL_DLT_UNIT ): TRUE\" >> \"$CALL_DLT\"\n"
            "fi\n"
            "case \"$CALL_MODE\" in\n"
            "  ok) echo \"REPLY ok type=2\" ;;\n"
            "  error) echo \"REPLY error=org.freedesktop.DBus.Error.ServiceUnknown msg=x\" ;;\n"
            "  mixed) if [ \"$n\" -ge \"${CALL_OK_AT:-2}\" ]; then\n"
            "           echo \"REPLY ok type=2\"\n"
            "         else\n"
            "           echo \"REPLY error=org.freedesktop.DBus.Error.ServiceUnknown msg=x\"\n"
            "         fi ;;\n"
            "  *) echo \"SENT nothing\" ;;\n"
            "esac\n")
        (self.bin / "sleep").write_text("#!/bin/sh\nexit 0\n")
        for name in ("dbus-send", "call", "sleep"):
            (self.bin / name).chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    # -- harness ------------------------------------------------------------
    def env(self, **extra):
        env = dict(
            os.environ,
            PATH="%s:/usr/bin:/bin:/usr/sbin:/sbin" % self.bin,
            NAC_TILE_LIB_ONLY="1",
            NAC_TILE_NAC_DIR=str(self.nac),
            NAC_TILE_WORK=str(self.work),
            NAC_TILE_CALL_EXE=str(self.bin / "call"),
            NAC_BUS="unix:path=%s/bus" % self.base,
            DBUS_CALLS=str(self.calls),
            CALL_LOG=str(self.calls),
            CALL_COUNT=str(self.count),
            SEED_LOG=str(self.seed_log),
            OWNED="true",
        )
        # Never inherit guest tuning from the developer shell.
        for key in list(env):
            if key.startswith("NAC_TILE_") and key not in (
                    "NAC_TILE_LIB_ONLY", "NAC_TILE_NAC_DIR", "NAC_TILE_WORK",
                    "NAC_TILE_CALL_EXE"):
                env.pop(key, None)
        env.update(extra)
        return env

    def run_sh(self, body, **extra):
        script = '. "%s"\n%s\n' % (LAUNCHER, body)
        return subprocess.run(["sh", "-c", script, "sh"], env=self.env(**extra),
                              capture_output=True, text=True, timeout=60)

    def install_seed(self):
        seed_dir = self.nac / "services.d"
        seed_dir.mkdir(parents=True, exist_ok=True)
        (self.nac / "libNacLucSeed.so").write_text("stub\n")
        (self.nac / "libNacLucSeed.so").chmod(0o755)
        seed = seed_dir / "96-luc-seed.sh"
        seed.write_text('#!/bin/sh\necho "SEED unit=$NAC_RT_SEED_LUC_UNIT" >> "$SEED_LOG"\n')
        seed.chmod(0o755)
        return seed

    # -- 1. the launcher creates the marker itself --------------------------
    def test_env_opt_in_creates_the_marker_and_logs_it(self):
        self.assertFalse(self.nac.exists())
        r = self.run_sh('luc_set_app_enabled && echo ENABLED=1 || echo ENABLED=0',
                        NAC_RT_TILE_LUC_SET_APP="1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.nac / "luc-show-enabled").is_file())
        self.assertIn("NAC_TILE_LUC_SET_APP_MARKER created=1", r.stdout)
        self.assertIn("ENABLED=1", r.stdout)

    def test_hmi_start_marker_is_honoured_when_env_is_off(self):
        self.nac.mkdir(parents=True)
        (self.nac / "luc-show-enabled").write_text("")
        r = self.run_sh('luc_set_app_enabled && echo ENABLED=1 || echo ENABLED=0')
        self.assertIn("ENABLED=1", r.stdout)
        self.assertNotIn("NAC_TILE_LUC_SET_APP_MARKER", r.stdout)

    # -- 2. bounded master wait + reply-wait calls --------------------------
    def test_pre_launch_gate_waits_for_the_master_and_counts_ok_replies(self):
        r = self.run_sh(
            'luc_context_arm apps %s; echo RC=$?' % UNIT,
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_PRE_WAIT_SECS="5",
            NAC_TILE_PRE_RETRIES="3",
            CALL_MODE="ok")
        self.assertIn("NAC_TILE_PRE_MASTER_WAIT tile=apps wait=0s limit=5s owned=1",
                      r.stdout)
        self.assertEqual(r.stdout.count("NAC_TILE_SLT_MSA tile=apps unit=%s" % UNIT), 3)
        self.assertEqual(r.stdout.count("reply=ok"), 3)
        self.assertIn("NAC_TILE_LUC_SET_APP tile=apps unit=%s attempts=3 ok=3" % UNIT,
                      r.stdout)
        self.assertIn("RC=0", r.stdout)
        self.assertNotIn("UNCONFIRMED", r.stdout)
        specs = self.calls.read_text()
        self.assertEqual(specs.count(
            "org.ovip.uifwk|/Public/Broker|"
            "org.ovip.uifwk.clientbroker.sltMainScreenActive|"
            "V:s:HMIInternalApplication|s:%s" % UNIT), 3)
        # The launcher asks nac_dbus_call for the real method return.
        self.assertIn("NAC_TILE_CALL_EXE", LAUNCHER.read_text())
        self.assertIn("NAC_DBUS_CALL_WAIT_MS", LAUNCHER.read_text())

    def test_gate_waits_for_a_new_save_true(self):
        """apps-m11: reply=ok without CKey::save TRUE leaves the requested id
        unset; the gate must see a NEW save line before it arms."""
        dlt = self.base / "dlt.log"
        dlt.write_text("")
        r = self.run_sh(
            'luc_context_arm apps %s; echo RC=$?' % UNIT,
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_PRE_WAIT_SECS="0",
            NAC_TILE_PRELAND_ATTEMPTS="3",
            CALL_MODE="ok", CALL_DLT=str(dlt), CALL_DLT_UNIT=UNIT,
            NAC_TILE_DLT_LOG=str(dlt))
        self.assertIn("NAC_TILE_PRELAND_SAVE attempt=1 before=0 after=1", r.stdout)
        self.assertIn("attempts=1 ok=1 saved=1", r.stdout)
        self.assertIn("RC=0", r.stdout)

    def test_gate_refuses_when_no_save_true_appears(self):
        dlt = self.base / "dlt.log"
        dlt.write_text("")
        r = self.run_sh(
            'luc_context_arm apps %s; echo RC=$?' % UNIT,
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_PRE_WAIT_SECS="0",
            NAC_TILE_PRELAND_ATTEMPTS="3",
            CALL_MODE="ok", CALL_DLT="", CALL_DLT_UNIT=UNIT,
            NAC_TILE_DLT_LOG=str(dlt))
        self.assertIn("before=0 after=0", r.stdout)
        self.assertIn("NAC_TILE_PRELAND_SAVE_UNCONFIRMED", r.stdout)
        self.assertIn("attempts=3 ok=3 saved=0", r.stdout)
        self.assertIn("RC=1", r.stdout)

    def test_hard_deadlines_cannot_hang_the_run(self):
        w = WITNESS.read_text()
        self.assertIn("if st['pre_owned'] is None and now >= st['pre_deadline']:",
                      w)
        self.assertIn("SIX PREFLIGHT DEADLINE", w)
        launcher = LAUNCHER.read_text()
        self.assertIn("NAC_TILE_PRELAND_SECS", launcher)
        self.assertIn("NAC_TILE_PRELAND_DEADLINE", launcher)

    def test_launch_is_skipped_when_the_gate_refuses(self):
        text = LAUNCHER.read_text()
        self.assertIn("NAC_TILE_APP_LAUNCH_SKIPPED tile=$t "
                      "reason=preland_save_unconfirmed", text)
        self.assertIn("return 4", text)
        self.assertIn('[ "$start_rc" = 4 ] && exit 0', text)
        witness = WITNESS.read_text()
        self.assertIn("preland-save-unconfirmed", witness)

    def test_gate_takes_the_bounded_failure_path_without_any_ok(self):
        r = self.run_sh(
            'luc_context_arm apps %s; echo RC=$?' % UNIT,
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_PRE_WAIT_SECS="0",
            NAC_TILE_PRE_RETRIES="4",
            CALL_MODE="error")
        self.assertEqual(r.stdout.count("NAC_TILE_SLT_MSA tile=apps"), 4)
        self.assertIn("attempts=4 ok=0", r.stdout)
        self.assertIn("NAC_TILE_LUC_SET_APP_UNCONFIRMED tile=apps", r.stdout)
        self.assertIn("reason=no_reply_ok", r.stdout)
        self.assertIn("RC=1", r.stdout)
        # Bounded: exactly the configured number of calls, no infinite retry.
        self.assertEqual(self.calls.read_text().count("sltMainScreenActive"), 4)

    def test_partial_ok_still_arms(self):
        r = self.run_sh(
            'luc_context_arm apps %s; echo RC=$?' % UNIT,
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_PRE_WAIT_SECS="0",
            NAC_TILE_PRE_RETRIES="3",
            CALL_MODE="mixed", CALL_OK_AT="3")
        self.assertIn("attempts=3 ok=1", r.stdout)
        self.assertIn("RC=0", r.stdout)
        self.assertNotIn("UNCONFIRMED", r.stdout)

    def test_gate_blocks_on_the_master_before_sending(self):
        r = self.run_sh(
            'luc_context_arm apps %s; echo RC=$?' % UNIT,
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_PRE_WAIT_SECS="0",
            NAC_TILE_PRE_RETRIES="1",
            OWNED="false", CALL_MODE="error")
        self.assertIn("NAC_TILE_PRE_MASTER_WAIT tile=apps wait=0s limit=0s owned=0",
                      r.stdout)
        self.assertIn("NAC_TILE_LUC_SET_APP_UNCONFIRMED", r.stdout)

    # -- 3. the launch is only reachable through the gate -------------------
    def test_app_launch_comes_after_the_gate_in_start_one(self):
        text = LAUNCHER.read_text()
        start = text.index("start_one() {")
        end = text.index("\nowner_or_fail()", start)
        body = text[start:end]
        gate = body.index('luc_context_arm "$t" "$nac_unit"')
        arm = body.index('NAC_TILE_LUC_ARM tile=$t')
        launch = body.index('NAC_TILE_APP_LAUNCH tile=$t')
        self.assertLess(gate, arm)
        self.assertLess(arm, launch)
        self.assertIn("if luc_set_app_enabled; then", body)
        self.assertIn("NAC_TILE_LUC_SET_APP_SKIPPED", body)
        # The gate is what emits the armed/unconfirmed state.
        self.assertIn("state=armed", body)
        self.assertIn("state=unconfirmed", body)
        # The launcher creates the marker itself.
        self.assertIn(': > "$NAC_DIR/luc-show-enabled"', text)

    def test_witness_verdicts_are_not_weakened_by_this_change(self):
        text = WITNESS.read_text()
        self.assertIn("def open_verdict(", text)
        self.assertIn("def home_verdict(", text)
        self.assertIn("and not capture_skip", text)
        self.assertIn("return bool(home_queued and focus_now == 'hmi' and guest_home)",
                      text)

    def test_witness_home_proof_counts_guest_shows_and_fails_closed(self):
        """HOME needs a strictly larger counted carousel-show total.

        A line-offset tail plus console text matching was fail-open: a
        corrupted baseline (apps-i recorded 555 but fetched `tail -n +3`) made
        startup requestShow lines look like a post-click HOME show.
        """
        text = WITNESS.read_text()
        self.assertIn("SIX_HMI_BASE_COUNT=", text)
        self.assertIn("SIX_HMI_HOME_COUNT=", text)
        self.assertNotIn("tail -n +{base + 1}", text)
        self.assertIn("guest_home = guest_hmi or guest_marker", text)
        self.assertNotIn("guest_home = guest_hmi or guest_marker or", text)
        self.assertIn("and shows_now > int(st.get('hmi_base') or 0)", text)
        self.assertIn("bool(st.get('hmi_base_ok'))", text)

    # -- 4. post-launch re-arm: bounded, stops at the app's own swap --------    def test_rearm_stops_at_the_first_real_swap(self):
        self.work.mkdir(parents=True)
        (self.work / "apps.log").write_text(
            "RegisterClient method=sltAlive\n"
            "NAC_RT_BRIDGE_LOADED\n"
            "NAC_RT_GLDIAG swap#0 1920x720\n")
        self.install_seed()
        (self.nac / "luc-show-enabled").write_text("")
        r = self.run_sh(
            'show_master_or_reclick apps; echo RC=$?',
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_MASTER_WAIT_SECS="0",
            NAC_TILE_REG_WAIT_SECS="1",
            NAC_TILE_SHOW_WAIT_SECS="1",
            NAC_TILE_LUC_REARM_MAX="3",
            CALL_MODE="ok")
        self.assertIn("NAC_TILE_APP_REGISTERED tile=apps after=0s own=1", r.stdout)
        self.assertIn("NAC_TILE_LUC_REARM tile=apps attempt=1", r.stdout)
        self.assertIn("registered=1", r.stdout)
        self.assertIn("NAC_TILE_APP_SHOWN tile=apps attempt=1", r.stdout)
        self.assertNotIn("attempt=2", r.stdout)
        self.assertNotIn("EXHAUSTED", r.stdout)
        self.assertIn("RC=0", r.stdout)
        # The stock NSC LUC reseed ran once, for this unit.
        self.assertEqual(self.seed_log.read_text().count("SEED unit="), 1)
        self.assertEqual(self.calls.read_text().count("sltLUCEnable"), 1)

    def test_rearm_is_bounded_when_the_app_never_swaps(self):
        self.work.mkdir(parents=True)
        (self.work / "apps.log").write_text("method=sltAlive\n")
        self.install_seed()
        (self.nac / "luc-show-enabled").write_text("")
        r = self.run_sh(
            'show_master_or_reclick apps; echo RC=$?',
            NAC_RT_TILE_LUC_SET_APP="1",
            NAC_TILE_MASTER_WAIT_SECS="0",
            NAC_TILE_REG_WAIT_SECS="1",
            NAC_TILE_SHOW_WAIT_SECS="1",
            NAC_TILE_LUC_REARM_MAX="2",
            CALL_MODE="ok")
        self.assertEqual(r.stdout.count("NAC_TILE_LUC_REARM tile=apps attempt="), 2)
        self.assertIn("NAC_TILE_LUC_REARM_EXHAUSTED tile=apps attempts=2", r.stdout)
        self.assertNotIn("NAC_TILE_APP_SHOWN", r.stdout)

    def test_no_luc_call_when_the_opt_in_is_off(self):
        self.work.mkdir(parents=True)
        (self.work / "apps.log").write_text("method=sltAlive\n")
        r = self.run_sh(
            'show_master_or_reclick apps; echo RC=$?',
            NAC_TILE_MASTER_WAIT_SECS="0",
            NAC_TILE_REG_WAIT_SECS="0",
            NAC_TILE_SHOW_WAIT_SECS="0",
            NAC_TILE_LUC_REARM_MAX="1",
            CALL_MODE="ok")
        self.assertIn("NAC_TILE_MASTER_LUC_ENABLE", r.stdout)
        self.assertNotIn("NAC_TILE_SLT_MSA", r.stdout)
        self.assertNotIn("NAC_TILE_LUC_RESEED", r.stdout)


if __name__ == "__main__":
    unittest.main()


class HomeCommandTest(unittest.TestCase):
    """The stock HOME input command injector (no QEMU, fake call host)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.nac = self.base / "nac"
        self.nac.mkdir()
        self.call = self.base / "call"
        self.calls = self.base / "calls.log"
        self.call.write_text(
            "#!/bin/sh\n"
            "echo \"$NAC_DBUS_CALL\" >> \"$CALL_LOG\"\n"
            "if [ -n \"$CALL_DLT\" ]; then\n"
            "  echo \"CPersistence::CKey::save(QString: $CALL_DLT_UNIT ): TRUE\" >> \"$CALL_DLT\"\n"
            "fi\n"
            "case \"$CALL_MODE\" in\n"
            "  ok) echo 'REPLY ok type=2' ;;\n"
            "  error) echo 'REPLY error=org.freedesktop.DBus.Error.ServiceUnknown msg=no' ;;\n"
            "  *) echo 'SENT nothing' ;;\n"
            "esac\n")
        self.call.chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, *args, mode="ok"):
        env = dict(os.environ,
                   NAC_TILE_NAC_DIR=str(self.nac),
                   NAC_TILE_CALL_EXE=str(self.call),
                   CALL_LOG=str(self.calls),
                   CALL_MODE=mode,
                   NAC_BUS="unix:path=%s/bus" % self.base)
        for key in list(env):
            if key.startswith("NAC_TILE_") and key not in (
                    "NAC_TILE_NAC_DIR", "NAC_TILE_CALL_EXE"):
                env.pop(key, None)
        return subprocess.run(["sh", str(HOME_CMD), *args], env=env,
                              capture_output=True, text=True, timeout=30)

    def test_default_is_the_stock_0x20_home_command(self):
        r = self.run_cmd()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_TILE_HOME_CMD_SPEC dest=org.ovip.uifwk "
                      "path=/Public/Broker method=sltForceInputNotification "
                      "client=HMIInternalApplication command=32", r.stdout)
        self.assertIn("NAC_TILE_HOME_CMD sent=1 command=32 "
                      "client=HMIInternalApplication reply=ok", r.stdout)
        lines = self.calls.read_text().strip().splitlines()
        # the injector first enables HKs with the stock broker method, then
        # sends the HOME command
        self.assertEqual(lines[0], "org.ovip.uifwk|/Public/Broker|"
                                   "org.ovip.uifwk.clientbroker."
                                   "sltSetFirstTimeRunupIsDone|"
                                   "V:s:HMIInternalApplication")
        self.assertEqual(lines[-1], "org.ovip.uifwk|/Public/Broker|"
                                    "org.ovip.uifwk.clientbroker."
                                    "sltForceInputNotification|"
                                    "V:s:HMIInternalApplication|i:32")

    def test_command_override_and_client_override(self):
        env_override = {"NAC_HOME_CLIENT_ID": "HMIInternalApplication",
                        "NAC_HOME_CMD": "36"}
        old = os.environ.copy()
        try:
            os.environ.update(env_override)
            r = self.run_cmd("33")
        finally:
            os.environ.clear()
            os.environ.update(old)
        self.assertIn("command=33", r.stdout)
        self.assertIn("i:33", self.calls.read_text())

    def test_bus_error_is_reported_and_fails(self):
        r = self.run_cmd(mode="error")
        self.assertEqual(r.returncode, 1)
        self.assertIn("NAC_TILE_HOME_CMD sent=0 command=32", r.stdout)
        self.assertIn("REPLY error=org.freedesktop.DBus.Error.ServiceUnknown", r.stdout)
        self.assertNotIn("reply=ok", r.stdout.split("NAC_TILE_HOME_CMD sent=")[-1])

    def test_no_reply_output_fails_closed(self):
        r = self.run_cmd(mode="silent")
        self.assertEqual(r.returncode, 1)
        self.assertIn("reply=no-output", r.stdout)

    def test_script_is_posix_and_ships_in_the_guest_payload(self):
        text = HOME_CMD.read_text()
        self.assertTrue(text.startswith("#!/bin/sh"))
        self.assertNotIn("local ", text)
        self.assertNotIn("[[", text)
        self.assertEqual(HOME_CMD.parent.name, "guest")


class WitnessHomeWiringTest(unittest.TestCase):
    def test_preflight_probes_are_ack_paced(self):
        """apps-m7: 6 s probes overwrote unread ones (2 answers in 120 s)."""
        text = WITNESS.read_text()
        self.assertIn("st['pre_outstanding']", text)
        self.assertIn("st['pre_answers']", text)
        self.assertIn("probes=%d", text)

    def test_proof_label_cannot_contradict_the_verdict(self):
        text = WITNESS.read_text()
        self.assertIn("guest_shows=shows_now if guest_hmi else 0", text)
        script = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertIn("SIX_MASTER_TAIL", script)
        self.assertIn("CKey::save", script)

    def test_master_preflight_runs_before_the_tile(self):
        """A failed show must be attributable: master ownership + CKey::save."""
        text = WITNESS.read_text()
        self.assertIn("SIX_PREFLIGHT_BEGIN", text)
        self.assertIn("PRE_MASTER_OWNED", text)
        self.assertIn("not in PRCT|CKey::save|startLUCApp", text)
        self.assertIn("elif st['stage'] == 9:", text)
        self.assertIn("summary['preflight']", text)

    def test_preflight_retries_for_a_late_master_then_no_claims(self):
        """apps-m3 failed only because the master was late: wait, then decide."""
        text = WITNESS.read_text()
        self.assertIn("SIX_PREFLIGHT_WAIT", text)
        self.assertIn("PRE_MASTER_STATE=$y", text)
        self.assertNotIn("echo PRE_MASTER_STATE=OWNED", text)
        self.assertIn("st['pre_deadline']", text)
        self.assertIn("finish('no-master', False)", text)
        # The no-claim tag set also carries the nav owner-map fail-closed tag
        # (2026-12-06 integration); keep both preflight outcomes in it.
        self.assertIn("tag in ('stalled', 'no-master',", text)
        self.assertIn("'owner-map-refused'", text)
        # The click must not happen without the master.
        self.assertIn("SIX PREFLIGHT NO-MASTER", text)
        self.assertIn("'master_owned': st.get('master_owned', 'na')", text)
        self.assertIn("'ckey_save': ckey_save", text)
        script = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertIn("SIX_DLT_HOME", script)

    def test_slt_msa_error_replies_are_counted(self):
        text = WITNESS.read_text()
        self.assertIn("low = line.lower()", text)
        self.assertIn("elif 'reply=' in low:", text)

    def test_clientbroker_call_evidence_is_dumped(self):
        """The watcher now decodes clientbroker calls: keep the ClientId +
        registered input line in the evidence."""
        script = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertIn("SIX_WATCH_CB", script)
        self.assertIn("allocateBroker|sltStartSession|setHMIInternalAppId|"
                      "sltRegisterInputCommand", script)
        text = WITNESS.read_text()
        self.assertIn("nac-evidence.sh home", text)

    def test_evidence_dump_has_an_ack_retry(self):
        text = WITNESS.read_text()
        self.assertIn("SIX_DUMP_RETRY_WAIT", text)
        self.assertIn("console().count('SIX_DONE') <= dump_before", text)
        script = (ROOT / "emulator-rt/guest/nac-evidence.sh").read_text()
        self.assertIn("SIX_MASTER_ATTEMPT1", script)

    def test_early_guest_exit_still_writes_evidence(self):
        """A failed boot must leave summary.json + the master/DLT dump."""
        text = WITNESS.read_text()
        self.assertIn("if not st.get('finished'):", text)
        self.assertIn("finish('guest-exit', False)", text)
        self.assertIn("if st.get('finished'):", text)          # idempotent
        self.assertIn("except OSError as exc:  # noqa: BLE001 - dead guest/run dir",
                      text)
        self.assertIn("SIX evidence dump skipped", text)
        self.assertIn("nac-evidence.sh finish", text)         # short command
        self.assertNotIn("echo SIX_SCRIPT", text)

    def test_six_diag_zero_is_off(self):
        """SIX_DIAG=0 used to be truthy and overwrote a pending tile start."""
        text = WITNESS.read_text()
        self.assertIn("os.environ.get('SIX_DIAG', '0').strip().lower()", text)
        self.assertIn("('', '0', 'no', 'false')", text)

    def test_witness_imports_every_module_it_uses(self):
        """A missing `import re` crashed a live apps-m run at the HOME stage."""
        text = WITNESS.read_text()
        for module in ("hashlib", "json", "os", "re", "shutil", "sys", "time"):
            self.assertIn("\nimport %s\n" % module, "\n" + text, module)
        self.assertRegex(text, r"\nimport re\n")

    def test_witness_uses_the_stock_home_command_not_a_sidebar_click(self):
        text = WITNESS.read_text()
        self.assertIn("nac-home-cmd.sh", text)
        self.assertIn("NAC_TILE_HOME_CMD sent=(\\d+) command=(\\d+)", text)
        self.assertNotIn("click(server, 120, 150)", text)
        self.assertIn("cmd_ok", text)
        self.assertIn("st['home_cmd_attempts']", text)
        # The proof is still a strictly larger counted carousel-show total.
        self.assertIn("SIX_HMI_BASE_COUNT=", text)
        self.assertIn("SIX_HMI_HOME_COUNT=", text)
        self.assertIn("'home_cmd': rec.get('home_queued'", text)


class DriveMasterShowPath(unittest.TestCase):
    """Drive uses the stock LUC main-screen path, not purpose 0.

    RE 2026-12-06: HMITransitionHandler::sltShowDriveScreen(0) explicitly
    calls ElectricalBusinessApp::writeHybridLucKey(true) and shows
    HYBRID_0110. The owner's car is ICE; the drive tile must show the shipped
    DRIVE_0001 primary screen through the master's own LUC show. These are
    source-contract checks only (the runtime observation is evidence).
    """

    def test_drive_unit_is_in_the_luc_table(self):
        text = LAUNCHER.read_text()
        self.assertIn("drive) echo ovip-sys-veh-drive-app.service ;;", text)

    def test_drive_master_show_is_opt_in_and_skips_purpose_zero(self):
        text = LAUNCHER.read_text()
        self.assertIn("NAC_TILE_DRIVE_MASTER_SHOW", text)
        self.assertIn('echo "NAC_TILE_APP_SHOW tile=drive via=master-luc"', text)
        self.assertIn("show_master_or_reclick drive", text)
        # The old domain purpose-0 call remains only as the compatibility
        # branch; the master-show branch must not call it.
        self.assertIn("sltShowDriveScreen", text)
        master = text.split('echo "NAC_TILE_APP_SHOW tile=drive via=master-luc"')[1]
        self.assertNotIn("sltShowDriveScreen", master.split("else", 1)[0])

    def test_drive_master_show_does_not_require_the_preland_save(self):
        text = LAUNCHER.read_text()
        self.assertIn('NAC_TILE_PRELAND_REQUIRE=${NAC_TILE_PRELAND_REQUIRE:-0}',
                      text)

    def test_switch_is_written_and_loaded_by_the_shared_helper(self):
        helper = (ROOT / "emulator-rt/guest/nac-tile-diag-env.sh").read_text()
        self.assertIn("NAC_TILE_DRIVE_MASTER_SHOW", helper)
        self.assertIn("NAC_RT_DRIVE_MASTER_SHOW", helper)
        qemu = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("'DRIVE_MASTER_SHOW'", qemu)

    def test_drive_show_purpose_is_a_stock_enum_not_a_boolean(self):
        text = LAUNCHER.read_text()
        self.assertIn("NAC_TILE_DRIVE_SHOW_ARG", text)
        self.assertIn("int32:${NAC_TILE_DRIVE_SHOW_ARG:-0}", text)
        helper = (ROOT / "emulator-rt/guest/nac-tile-diag-env.sh").read_text()
        self.assertIn("NAC_RT_DRIVE_SHOW_ARG", helper)
        qemu = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("'DRIVE_SHOW_ARG'", qemu)

    def test_drive_no_show_is_an_explicit_hypothesis_switch(self):
        text = LAUNCHER.read_text()
        self.assertIn("NAC_TILE_DRIVE_NO_SHOW", text)
        self.assertIn("via=none reason=default_primary_screen", text)
        helper = (ROOT / "emulator-rt/guest/nac-tile-diag-env.sh").read_text()
        self.assertIn("NAC_RT_DRIVE_NO_SHOW", helper)
        qemu = (ROOT / "tools/qemu_rt3.py").read_text()
        self.assertIn("'DRIVE_NO_SHOW'", qemu)

    def test_fake_unit_preload_is_applied_after_the_wrapper(self):
        launcher = LAUNCHER.read_text()
        wrapper = (ROOT / "emulator-rt/guest/nac-fake-unit.sh").read_text()
        # The bridge needs libpthread; busybox (the wrapper) does not link it,
        # so the wrapper must start without LD_PRELOAD and apply the chain only
        # when exec'ing the app.
        self.assertIn("preload_arg=\"NAC_FAKE_UNIT_APP_PRELOAD=$preload\"", launcher)
        self.assertIn("NAC_FAKE_UNIT_APP_PRELOAD", wrapper)
        self.assertIn('exec "$@"', wrapper)
