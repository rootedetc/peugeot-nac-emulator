"""Offline launcher checks. No guest or firmware needed."""
import subprocess
import tempfile
import unittest
from pathlib import Path


class LiveJukebox(unittest.TestCase):
    def run_hook(self, response, owner="true"):
        source = (Path(__file__).resolve().parents[1] /
                  "emulator-rt/guest/nac-tile-apps.sh").read_text()
        hook = source[source.index("start_live_jukebox()"):source.index("start_media_indexer()")]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            player = root / "media-player"
            player.write_text('#!/bin/sh\necho "$0 $* $DBUS_SYSTEM_BUS_ADDRESS" >args\nexec sleep 10\n')
            player.chmod(0o755)
            hook = hook.replace("dbus-send", "dbus_send").replace("/usr/bin/media-player", str(player)).replace("/bin/busybox env", "env")
            script = hook + r"""
NAC_DIR=$PWD work=$PWD NAC_BUS=testbus
owned() { "$OWNER"; }
stage_media_jukebox() { test "$NAC_TILE_MMS_INDEX" = 1; }
nac_mms_rw_dir() { echo "$PWD"; }
nac_ensure_dbdir() { test "$1" = "$PWD"; }
sleep() { :; }
dbus_send() {
    echo "$*" >>calls
    while [ ! -s args ]; do /bin/sleep 0.01; done
    if [ "$(wc -l <calls)" -eq 1 ]; then echo NoDevicesConnected; return 1; fi
    echo "$RESPONSE"
}
start_live_jukebox
rc=$?
if [ -f jukebox.pid ]; then kill "$(cat jukebox.pid)"; fi
exit "$rc"
"""
            result = subprocess.run(["sh", "-c", script], cwd=root, timeout=5,
                                    env={"OWNER": owner, "RESPONSE": response, "PATH": "/bin:/usr/bin"},
                                    capture_output=True, text=True)
            if owner == "true":
                self.assertTrue((root / "args").exists(), result)
                self.assertEqual((root / "args").read_text().strip(),
                                 f"{root.resolve()}/jukebox-player -u jukebox testbus")
                self.assertIn("Manager.ListDevices int32:0", (root / "calls").read_text())
            else:
                self.assertFalse((root / "jukebox.pid").exists())
            return result

    def test_delayed_registration(self):
        r = self.run_hook('struct {\n string "jukebox"\n}')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("attempt=2", r.stdout)

    def test_other_device(self):
        r = self.run_hook('struct {\n string "USB"\n}')
        self.assertEqual(r.returncode, 1)
        self.assertIn("UNCONFIRMED", r.stdout)

    def test_no_owner(self):
        r = self.run_hook("", "false")
        self.assertEqual(r.returncode, 1)
        self.assertIn("reason=no_owner", r.stdout)
