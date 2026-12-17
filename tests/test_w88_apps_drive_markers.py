#!/usr/bin/env python3
"""Offline tests for the W88 Apps/Drive ownership & DLT-sink markers (no QEMU).

What these pin (all fail-closed, none changes a verdict rule):

1. `emulator-rt/guest/nac-tile-apps.sh`
   - `tile_app_bus` maps apps -> com.ovip.hmi.internet.InternetDataService and
     drive -> com.ovip.hmi.DriveService (W88 added drive; show_master_or_reclick
     is never called for drive, so the mapping is inert there).
   - `show_master_or_reclick` now labels WHERE its registration proof came
     from: `NAC_TILE_APP_REGISTERED ... via=bus` (the app's own well-known name
     is owned) vs `via=log` (only broker-session lines sltAlive /
     sltApplicationIdAvailable in the app log). The old marker printed own=1
     for both, which read as service ownership in the
     evidence/internet-app-dbus-2026-12-10-slot4 console while ownership was
     still open. A fresh `NAC_TILE_APP_BUS_OWNED tile=<t> bus=<name> owned=<0|1>`
     line now records real NameHasOwner state unambiguously.
   - The launch path carries the W88 DLT-sink honesty marker
     (NAC_TILE_APP_DLT_SINK / NAC_TILE_APP_DLT_LOST) for the apps and drive
     tiles: when /tmp/dlt is absent the shipped apps discard their own
     diagnostic lines ("Buffer full! Messages will be discarded"), so a run
     must record that instead of letting silence read as a negative.

2. `emulator-rt/guest/nac-evidence.sh`
   - `apps_drive_lane_export` runs the filtered DLT export only when an apps
     or drive tile is in the run (SIX_APP_LOG_TILES / primary tile), and keeps
     every other tile's dump unchanged.
   - `apps_drive_dlt_export` actually selects the decisive lines
     (InternetDBusServer registration, CWifiManagerService replies, CObcLogic,
     DRIVE_3515/Hybrid0110 panel selection) out of a noisy DLT log, bounded and
     tail-preserving, under the distinct name nac-dlt-apps-drive.log.

Run: python3 -m unittest tests.test_w88_apps_drive_markers -v
"""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / "emulator-rt/guest/nac-tile-apps.sh"
EVIDENCE = ROOT / "emulator-rt/guest/nac-evidence.sh"


def guest_fn(src: str, name: str) -> str:
    """One top-level shell function from a guest script, verbatim."""
    start = src.index(f"{name}() {{")
    end = src.index("\n}\n", start) + 3
    return src[start:end]


def busybox_shim(dirpath: Path) -> Path:
    """A host stand-in for the guest's /bin/busybox applet calls."""
    real = shutil.which("sha256sum")
    shasum = shutil.which("shasum")
    if real:
        sha_line = 'exec sha256sum "$@"'
    elif shasum:
        sha_line = f'exec {shasum} -a 256 "$@"'
    else:  # pragma: no cover
        raise unittest.SkipTest("no sha256sum/shasum on this host")
    bb = dirpath / "busybox"
    bb.write_text("#!/bin/sh\n"
                  "app=$1; shift\n"
                  'case "$app" in\n'
                  f"  sha256sum) {sha_line} ;;\n"
                  '  pidof) exit 1 ;;\n'
                  '  *) exec "$app" "$@" ;;\n'
                  "esac\n")
    bb.chmod(0o755)
    return bb


class TileAppBusTest(unittest.TestCase):
    """tile_app_bus mapping, sourced from the real launcher (lib-only)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        (self.bin / "dbus-send").write_text(
            "#!/bin/sh\n"
            'case "$*" in\n'
            "  *NameHasOwner*) echo 'boolean false' ;;\n"
            "  *) echo 'method return' ;;\n"
            "esac\n")
        (self.bin / "sleep").write_text("#!/bin/sh\nexit 0\n")
        for n in ("dbus-send", "sleep"):
            (self.bin / n).chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_sh(self, body):
        env = dict(
            os.environ,
            PATH="%s:/usr/bin:/bin:/usr/sbin:/sbin" % self.bin,
            NAC_TILE_LIB_ONLY="1",
            NAC_TILE_NAC_DIR=str(self.base / "nac"),
            NAC_TILE_WORK=str(self.base / "work"),
        )
        for key in list(env):
            if key.startswith("NAC_TILE_") and key not in (
                    "NAC_TILE_LIB_ONLY", "NAC_TILE_NAC_DIR", "NAC_TILE_WORK"):
                env.pop(key, None)
        script = '. "%s"\n%s\n' % (LAUNCHER, body)
        return subprocess.run(["sh", "-c", script, "sh"], env=env,
                              capture_output=True, text=True, timeout=60)

    def last_line(self, r):
        lines = [l for l in r.stdout.splitlines() if l.strip()]
        return lines[-1] if lines else ""

    def test_apps_bus_is_internet_data_service(self):
        r = self.run_sh('tile_app_bus apps')
        self.assertEqual(self.last_line(r),
                         "com.ovip.hmi.internet.InternetDataService")

    def test_drive_bus_is_drive_service(self):
        r = self.run_sh('tile_app_bus drive')
        self.assertEqual(self.last_line(r), "com.ovip.hmi.DriveService")

    def test_other_tiles_have_no_app_bus(self):
        for tile in ("media", "nav", "settings", "phone", "climate"):
            r = self.run_sh('tile_app_bus %s' % tile)
            self.assertNotIn("com.ovip", r.stdout, tile)


class RegistrationMarkerTest(unittest.TestCase):
    """show_master_or_reclick via= bus|log and the BUS_OWNED readout."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.bin = self.base / "bin"
        self.bin.mkdir()
        self.work = self.base / "work"
        self.work.mkdir()
        (self.base / "nac").mkdir()
        # Fake dbus-send: NameHasOwner answers per APP_OWNED / master always
        # owned; every other call looks like a method return.
        (self.bin / "dbus-send").write_text(
            "#!/bin/sh\n"
            'case "$*" in\n'
            "  *NameHasOwner*org.ovip.uifwk*) echo 'boolean true' ;;\n"
            "  *NameHasOwner*) echo \"boolean ${APP_OWNED:-false}\" ;;\n"
            "  *) echo 'method return sender=:1.1' ;;\n"
            "esac\n")
        (self.bin / "sleep").write_text("#!/bin/sh\nexit 0\n")
        for n in ("dbus-send", "sleep"):
            (self.bin / n).chmod(0o755)

    def tearDown(self):
        self.tmp.cleanup()

    def run_reclick(self, tile="apps", app_owned="false", log_lines="",
                    reg_wait="6"):
        log = self.work / ("%s.log" % tile)
        log.write_text(log_lines)
        env = dict(
            os.environ,
            PATH="%s:/usr/bin:/bin:/usr/sbin:/sbin" % self.bin,
            NAC_TILE_LIB_ONLY="1",
            NAC_TILE_NAC_DIR=str(self.base / "nac"),
            NAC_TILE_WORK=str(self.work),
            NAC_TILE_REG_WAIT_SECS=reg_wait,
            NAC_TILE_SHOW_WAIT_SECS="2",
            NAC_TILE_LUC_REARM_MAX="1",
            APP_OWNED=app_owned,
        )
        for key in list(env):
            if key.startswith("NAC_TILE_") and key not in (
                    "NAC_TILE_LIB_ONLY", "NAC_TILE_NAC_DIR", "NAC_TILE_WORK",
                    "NAC_TILE_REG_WAIT_SECS", "NAC_TILE_SHOW_WAIT_SECS",
                    "NAC_TILE_LUC_REARM_MAX"):
                env.pop(key, None)
        script = '. "%s"\nshow_master_or_reclick %s\n' % (LAUNCHER, tile)
        return subprocess.run(["sh", "-c", script, "sh"], env=env,
                              capture_output=True, text=True, timeout=120)

    def test_bus_owned_labels_via_bus_and_bus_owned_1(self):
        r = self.run_reclick(app_owned="true")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_TILE_APP_REGISTERED tile=apps after=0s own=1 via=bus",
                      r.stdout)
        self.assertIn("NAC_TILE_APP_BUS_OWNED tile=apps "
                      "bus=com.ovip.hmi.internet.InternetDataService owned=1",
                      r.stdout)

    def test_log_only_proof_labels_via_log_and_bus_owned_0(self):
        # The 2026-12-10 slot4 shape: broker session lines exist, the app's
        # own bus name does not. The old marker printed own=1 here.
        r = self.run_reclick(
            app_owned="false",
            log_lines="NAC_DBUS_CALL svc=org.ovip.uifwk path=/Public/Broker "
                      "iface=org.ovip.uifwk.clientbroker method=sltAlive\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("own=1 via=log", r.stdout)
        self.assertIn("NAC_TILE_APP_BUS_OWNED tile=apps "
                      "bus=com.ovip.hmi.internet.InternetDataService owned=0",
                      r.stdout)
        self.assertNotIn("via=bus", r.stdout)

    def test_no_proof_times_out_with_via_none_and_bus_owned_0(self):
        r = self.run_reclick(app_owned="false", log_lines="", reg_wait="4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_TILE_APP_REGISTERED tile=apps timeout=4s own=0 "
                      "via=none", r.stdout)
        self.assertIn("NAC_TILE_APP_BUS_OWNED tile=apps "
                      "bus=com.ovip.hmi.internet.InternetDataService owned=0",
                      r.stdout)

    def test_drive_bus_owned_readout_uses_drive_service(self):
        r = self.run_reclick(tile="drive", app_owned="true")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("NAC_TILE_APP_BUS_OWNED tile=drive "
                      "bus=com.ovip.hmi.DriveService owned=1", r.stdout)


class DltSinkMarkerStaticTest(unittest.TestCase):
    """The launch-path DLT-sink marker exists and is gated to apps|drive."""

    def setUp(self):
        self.src = LAUNCHER.read_text()

    def test_markers_present(self):
        self.assertIn("NAC_TILE_APP_DLT_SINK tile=$t fifo=", self.src)
        self.assertIn("NAC_TILE_APP_DLT_LOST tile=$t reason=no_dlt_fifo", self.src)

    def test_gated_to_apps_and_drive(self):
        i = self.src.index("NAC_TILE_APP_DLT_SINK")
        window = self.src[max(0, i - 400):i]
        self.assertIn("apps|drive)", window)

    def test_marker_is_after_launch_echo(self):
        launch = self.src.index("NAC_TILE_APP_LAUNCH tile=$t pid=$apppid")
        sink = self.src.index("NAC_TILE_APP_DLT_SINK")
        self.assertLess(launch, sink)


class AppsDriveDltExportTest(unittest.TestCase):
    """nac-evidence.sh apps/drive filtered DLT export, run on the host."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        self.bb = busybox_shim(self.d)
        src = EVIDENCE.read_text()
        self.fns = "\n".join(
            guest_fn(src, n) for n in (
                "guest_log_export", "apps_drive_dlt_export",
                "apps_drive_lane_export"))
        # The default filter pattern is a top-level variable in the guest
        # script; extract its assignment verbatim so the host run uses the
        # real pattern, not a copy.
        pat_line = next(l for l in src.splitlines()
                        if l.startswith("APPS_DRIVE_DLT_FILTER_DEFAULT="))
        self.fns = pat_line + "\n" + self.fns
        self.dlt = self.d / "nac-dlt-receive.log"
        self.dlt.write_text(
            "noise line one\n"
            "[ 100.1]~DLT~ 1~INFO ~InternetDBusServer::registerService\n"
            "more noise\n"
            "[ 101.1]~DLT~ 1~INFO ~Service was registered over systemBus\n"
            "[ 102.1]~DLT~ 1~INFO ~CWifiManagerService::sltGetStatusReplyReceived:emitting sgnGetStatus\n"
            "[ 103.1]~DLT~ 1~WARNING ~CObcLogic::notify() - Obc not is in STATE_OBC_PRESENT state\n"
            "[ 104.1]~DLT~ 1~INFO ~Append DRIVE_3515 as primary panel\n"
            "[ 105.1]~DLT~ 1~INFO ~Hybrid0110PanelID is not registered\n"
            "trailing noise\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_lane(self, tiles, primary):
        script = self.d / "run.sh"
        script.write_text(
            "NAC_TILE_BUSYBOX='%s'\n"
            "DLT='%s'\n"
            "SIX_APP_LOG_TILES='%s'\n"
            "%s\n"
            "apps_drive_lane_export '%s'\n"
            % (self.bb, self.dlt, tiles, self.fns, primary))
        return subprocess.run(["sh", str(script)], capture_output=True,
                              text=True, timeout=180)

    def test_apps_tile_triggers_filtered_export(self):
        r = self.run_lane("apps", "apps")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_APPS_DRIVE_DLT_FILTER mode=filtered-tail", r.stdout)
        self.assertIn("SIX_GUEST_LOG_BEGIN name=nac-dlt-apps-drive.log", r.stdout)
        self.assertIn("SIX_GUEST_LOG_END name=nac-dlt-apps-drive.log status=ok",
                      r.stdout)

    def test_drive_tile_triggers_filtered_export(self):
        r = self.run_lane("drive", "drive")
        self.assertIn("SIX_GUEST_LOG_BEGIN name=nac-dlt-apps-drive.log", r.stdout)

    def test_primary_tile_alone_triggers_export(self):
        # SIX_APP_LOG_TILES unset/empty: the primary tile argument still gates.
        r = self.run_lane("", "apps")
        self.assertIn("SIX_GUEST_LOG_BEGIN name=nac-dlt-apps-drive.log", r.stdout)

    def test_other_tiles_keep_the_old_dump(self):
        for tiles, primary in (("media", "media"), ("nav", "nav"),
                               ("phone", "phone"), ("settings", "settings")):
            r = self.run_lane(tiles, primary)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertNotIn("SIX_APPS_DRIVE_DLT_FILTER", r.stdout, tiles)
            self.assertNotIn("nac-dlt-apps-drive.log", r.stdout, tiles)

    def test_filter_selects_decisive_lines_only(self):
        r = self.run_lane("apps", "apps")
        self.assertEqual(r.returncode, 0, r.stderr)
        # Reassemble the exported bytes from the base64 data records.
        import base64
        chunks = {}
        for line in r.stdout.splitlines():
            if line.startswith("SIX_GUEST_LOG_DATA name=nac-dlt-apps-drive.log "):
                parts = line.split(" ", 3)
                seq = int(parts[2].split("=", 1)[1])
                chunks[seq] = parts[3].strip()
        self.assertTrue(chunks, "no data records exported")
        raw = base64.b64decode("".join(chunks[i] for i in sorted(chunks)))
        text = raw.decode(errors="replace")
        self.assertIn("InternetDBusServer::registerService", text)
        self.assertIn("Service was registered over systemBus", text)
        self.assertIn("sltGetStatusReplyReceived", text)
        self.assertIn("STATE_OBC_PRESENT", text)
        self.assertIn("DRIVE_3515", text)
        self.assertIn("Hybrid0110PanelID", text)
        self.assertNotIn("noise line one", text)
        self.assertNotIn("trailing noise", text)

    def test_missing_dlt_log_is_absent_not_fabricated(self):
        self.dlt.unlink()
        r = self.run_lane("apps", "apps")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("SIX_GUEST_LOG_ABSENT name=nac-dlt-apps-drive.log", r.stdout)
        self.assertNotIn("SIX_GUEST_LOG_BEGIN name=nac-dlt-apps-drive.log",
                         r.stdout)


if __name__ == "__main__":
    unittest.main()
