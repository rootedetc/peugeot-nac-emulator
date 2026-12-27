"""Offline tests for the USB MSC -> AudioApi usb1 source path.

No QEMU. Firmware pins are read from NAC_ASSETS. Guest shell and C helpers
run against fixture mounts and ListDevices text.
"""
from __future__ import annotations

import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import native_usb_media_trace as trace  # noqa: E402

NATIVE = ROOT / "emulator-rt/guest/stock-overlay/native-audio"
GUEST = NATIVE / "nac-usb-media.sh"
OBSERVE_SRC = ROOT / "emulator-rt/guest-src/nac_usb_media_observe.c"
MASK = ROOT / "emulator-rt/guest/stock-overlay/mask.list"
LAUNCHER = ROOT / "run-native-qemu.sh"

JUKEBOX_REPLY = """\
method return sender=:1.29 -> dest=:1.40 reply_serial=2
   array [
      struct {
         string ""
         string "jukebox"
         string "plug:default"
         string ""
         int32 513
         uint32 2222194
      }
   ]
"""

MSC_REPLY = """\
method return sender=:1.29 -> dest=:1.40 reply_serial=2
   array [
      struct {
         string ""
         string "4E41-434A"
         string "plug:default"
         string ""
         int32 1026
         uint32 1
      }
   ]
"""

LIVE_MSC_REPLY = """\
method return sender=:1.40 -> dest=:1.75 reply_serial=2
   array [
      struct {
         string ""
         string "jukebox"
         string "plug:default"
         string ""
         int32 513
         uint32 2222194
      }
      struct {
         string "NACJUKEBOX"
         string "MSC_4E41_434A"
         string "plug:default"
         string ""
         int32 1026
         uint32 2222134
      }
   ]
"""

BOTH_REPLY = """\
method return sender=:1.29 -> dest=:1.40 reply_serial=2
   array [
      struct {
         string ""
         string "jukebox"
         string "plug:default"
         string ""
         int32 513
         uint32 1
      }
      struct {
         string ""
         string "4E41-434A"
         string "plug:default"
         string ""
         int32 1026
         uint32 2
      }
   ]
"""

STOCK_MOUNTS = """\
tmpfs /media tmpfs rw,relatime,mode=755 0 0
/dev/sda /media/4E41-434A vfat ro,nosuid,nodev,noexec,relatime 0 0
/dev/sda /media/datastore_rw/jukebox vfat ro,nosuid,nodev,noexec,relatime 0 0
"""

JUKEBOX_ONLY_MOUNTS = """\
tmpfs /media tmpfs rw,relatime,mode=755 0 0
/dev/sda /media/datastore_rw/jukebox vfat ro,nosuid,nodev,noexec,relatime 0 0
"""


def firmware_available() -> bool:
    return trace.firmware_paths() is not None


def have_cc() -> bool:
    return bool(shutil.which("cc") or shutil.which("gcc"))


class FirmwarePinTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not firmware_available():
            raise unittest.SkipTest("set NAC_ASSETS to the firmware checkout")
        cls.paths = trace.firmware_paths()

    def test_pinned_sha256_values_match(self):
        errors = trace.verify_pins()
        self.assertEqual(errors, [])

    def test_audio_0009_binds_usb1_enabled_and_available_gate(self):
        qml = self.paths["AUDIO_0009SkinLogic.qml"].read_text()
        self.assertIn("AudioApi.audioSources.usb1.enabled", qml)
        self.assertIn("AudioApi.audioSources.usb1", qml)
        self.assertIn('title: "audio_1027_Label_Sources"', qml)
        button = self.paths["AudioButton.qml"].read_text()
        self.assertIn("visible: sourceAvailable", button)
        self.assertIn("enabled: sourceEnabled", button)
        self.assertIn("audioSource.available", button)
        self.assertIn("audioSource.enabled", button)
        self.assertIn("AudioApi.selectedAudioSource = sourceType", button)
        self.assertIn("SourceType_Usb1", button)

    def test_media_0001_distinguishes_usb1_from_jukebox(self):
        qml = self.paths["MEDIA_0001SkinLogic.qml"].read_text()
        self.assertIn("MediaTypes.DeviceType_USB1", qml)
        self.assertIn("MediaTypes.DeviceType_Jukebox", qml)
        self.assertIn("media_1071_Label_PrimaryInfo.ErrorUSB", qml)
        self.assertIn("media_1071_Label_PrimaryInfo.ErrorJKB", qml)

    def test_udev_mounts_vfat_by_uuid_under_media(self):
        rules = self.paths["50-mount-usb.rules"].read_text()
        self.assertIn('ENV{ID_FS_TYPE}!="vfat"', rules)
        self.assertIn("/media/%E{dir_name}", rules)
        self.assertIn("ID_FS_UUID", rules)
        self.assertIn('TAG+="mounted"', rules)
        self.assertNotIn("/media/jukebox", rules)
        self.assertNotIn("/mnt/", rules)

    def test_mms_conf_jukebox_path_is_not_the_usb_mount(self):
        conf = self.paths["mms.conf"].read_text()
        self.assertIn("jukebox_path=/media/datastore_rw/jukebox", conf)
        self.assertIn("mms_rw_dir=/var/lib/mms", conf)
        self.assertIn("audio_dev_type=pulse", conf)

    def test_stock_units_and_msc_player_alias(self):
        monitor_unit = self.paths["mms-device-monitor.service"].read_text()
        self.assertIn("ExecStart=/usr/bin/mms-device-monitor", monitor_unit)
        self.assertIn("WantedBy=multi-user.target", monitor_unit)
        mms_unit = self.paths["mms.service"].read_text()
        self.assertIn("Wants=mms-device-monitor.service", mms_unit)
        self.assertIn("WantedBy=unfocussed.target", mms_unit)
        msc = self.paths["msc-player"]
        self.assertTrue(msc.is_symlink())
        self.assertEqual(os.readlink(msc), "media-player")
        self.assertFalse((self.paths["mms"].parent / "jukebox-player").exists())

    def test_device_monitor_requires_mounted_tag_and_msc_player(self):
        blob = self.paths["mms-device-monitor"].read_bytes()
        for needle in (
            b"msc-player",
            b"mounted",
            b"/proc/mounts",
            b"-d %s -m %s -s %s -f %s",
            b"udev_device_has_tag",
            b"block",
            b"partition",
        ):
            self.assertIn(needle, blob, needle)

    def test_audio_hmi_usb1_symbols(self):
        hmi = self.paths["libAudioHMILib.so.1.0.0"].read_bytes()
        for needle in (
            b"updateUsb1Usb2Status",
            b"sltUsb1SourceStatusChanged",
            b"sgnUsb1SourceStatusChanged",
            b"HMI_SRC_USB_1",
            b"usb1 enabled = ",
            b"setAvailable",
            b"setEnabled",
        ):
            self.assertIn(needle, hmi, needle)
        media = self.paths["libMediaAppLogic.so.1.0.0"].read_bytes()
        for needle in (
            b"CAudioSourceAdapter",
            b"sendAvailability",
            b"isUSB1Connected",
            b"checkSourceAvailability",
        ):
            self.assertIn(needle, media, needle)
        api = self.paths["libaudioapi.so.1.0.0"].read_bytes()
        self.assertIn(b"SourceType_Usb1", api)
        self.assertIn(b"usb1Changed", api)
        plugin = self.paths["libAudioServicesPlugin.so"].read_bytes()
        self.assertIn(b"SRC_USB_1_STEREO", plugin)
        self.assertIn(b"SRC_JUKEBOX_STEREO", plugin)


class OverlayMaskAndContractTests(unittest.TestCase):
    def test_mask_list_still_masks_stock_device_monitor(self):
        text = MASK.read_text()
        self.assertIn("mms-device-monitor.service", text)

    def test_overlay_starts_shipped_monitor_and_does_not_draw_ui(self):
        script = GUEST.read_text()
        self.assertIn("mms-device-monitor", script)
        self.assertIn("ListDevices", script)
        self.assertIn("1026", script)
        self.assertIn("/media/", script)
        self.assertNotIn("SkinLogic", script)
        self.assertNotIn("requestShow", script)
        unit = (NATIVE / "nac-usb-media.service").read_text()
        self.assertIn("ExecStart=/bin/sh /run/nac-full/nac-usb-media.sh arm", unit)
        self.assertIn("After=nac-prepare.service mms.service", unit)
        drop = (NATIVE / "nac-usb-media-os.conf").read_text()
        self.assertIn("nac-usb-media.service", drop)
        monitor_drop = (NATIVE / "mms-device-monitor.conf").read_text()
        self.assertIn("WatchdogSec=0", monitor_drop)

    def test_shell_syntax(self):
        result = subprocess.run(["sh", "-n", str(GUEST)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_launcher_snippet_is_documented_by_overlay_files(self):
        # Exclusive scope forbids editing run-native-qemu.sh; the files the
        # integration snippet must copy have to exist.
        for name in (
            "nac-usb-media.sh",
            "nac-usb-media.service",
            "nac-usb-media-os.conf",
            "mms-device-monitor.conf",
        ):
            self.assertTrue((NATIVE / name).is_file(), name)
        self.assertTrue(OBSERVE_SRC.is_file())
        launcher = LAUNCHER.read_text()
        self.assertIn("nac-native-jukebox.service", launcher)


class ListDevicesAndMountClassifierTests(unittest.TestCase):
    def test_jukebox_type_513_is_internal_not_msc(self):
        devices = trace.parse_listdevices(JUKEBOX_REPLY)
        self.assertEqual(len(devices), 1)
        self.assertEqual(devices[0]["uuid"], "jukebox")
        self.assertEqual(devices[0]["type_id"], 513)
        self.assertEqual(devices[0]["type_hex"], "0x201")
        self.assertTrue(devices[0]["is_jukebox"])
        self.assertFalse(devices[0]["is_msc"])

    def test_live_msc_uuid_is_not_the_udev_mount_name(self):
        devices = trace.parse_listdevices(LIVE_MSC_REPLY)
        msc = [dev for dev in devices if dev["is_msc"]]
        self.assertEqual(len(msc), 1)
        self.assertEqual(msc[0]["uuid"], "MSC_4E41_434A")
        self.assertEqual(trace.msc_uuid_from_mount("4E41-434A"), "MSC_4E41_434A")
        self.assertEqual(
            trace.msc_db_candidates("MSC_4E41_434A", "4E41-434A"),
            [
                "/var/lib/mms/MSC_4E41_434A.db",
                "/tmp/mms/MSC_4E41_434A/MSC_4E41_434A.db",
                "/var/lib/mms/4E41-434A.db",
            ],
        )

    def test_msc_type_1026_unlocks_usb1_when_stock_mount_exists(self):
        mounts = trace.classify_mounts(STOCK_MOUNTS)
        devices = trace.parse_listdevices(MSC_REPLY)
        verdict = trace.usb1_ready(mounts, devices)
        self.assertTrue(verdict["usb1"])
        self.assertEqual(verdict["reason"], "msc-listed")
        self.assertEqual(verdict["stock_mounts"][0]["mount"], "/media/4E41-434A")

    def test_jukebox_only_does_not_enable_usb1(self):
        mounts = trace.classify_mounts(STOCK_MOUNTS)
        devices = trace.parse_listdevices(JUKEBOX_REPLY)
        verdict = trace.usb1_ready(mounts, devices)
        self.assertFalse(verdict["usb1"])
        self.assertEqual(verdict["reason"], "no-msc-device")
        self.assertEqual(len(verdict["jukebox_devices"]), 1)

    def test_msc_without_stock_uuid_mount_is_not_ready(self):
        mounts = trace.classify_mounts(JUKEBOX_ONLY_MOUNTS)
        devices = trace.parse_listdevices(MSC_REPLY)
        verdict = trace.usb1_ready(mounts, devices)
        self.assertFalse(verdict["usb1"])
        self.assertEqual(verdict["reason"], "no-stock-usb-mount")

    def test_both_jukebox_and_msc_still_ready(self):
        mounts = trace.classify_mounts(STOCK_MOUNTS)
        devices = trace.parse_listdevices(BOTH_REPLY)
        verdict = trace.usb1_ready(mounts, devices)
        self.assertTrue(verdict["usb1"])
        self.assertEqual(len(devices), 2)

    def test_no_devices_connected(self):
        devices = trace.parse_listdevices(
            "Error com.contiautomotive.Multimedia.Error.NoDevicesConnected: "
            "NoDevicesConnected\n")
        self.assertEqual(devices, [])

    def test_cli_ready_and_not_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            mounts = Path(tmp) / "mounts"
            listing = Path(tmp) / "list"
            mounts.write_text(STOCK_MOUNTS)
            listing.write_text(MSC_REPLY)
            ok = subprocess.run(
                [sys.executable, str(ROOT / "tools/native_usb_media_trace.py"),
                 "--mounts", str(mounts), "--listdevices", str(listing)],
                capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("usb1=1", ok.stdout)
            listing.write_text(JUKEBOX_REPLY)
            bad = subprocess.run(
                [sys.executable, str(ROOT / "tools/native_usb_media_trace.py"),
                 "--mounts", str(mounts), "--listdevices", str(listing)],
                capture_output=True, text=True)
            self.assertEqual(bad.returncode, 1)
            self.assertIn("usb1=0", bad.stdout)
            self.assertIn("reason=no-msc-device", bad.stdout)


class HostObserverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not have_cc():
            raise unittest.SkipTest("no host C compiler")
        cls.tmp = tempfile.TemporaryDirectory()
        cls.bin = Path(cls.tmp.name) / "nac-usb-media-observe"
        cc = shutil.which("cc") or shutil.which("gcc")
        built = subprocess.run(
            [cc, "-DNAC_USB_MEDIA_HOST", "-O2", "-o", str(cls.bin),
             str(OBSERVE_SRC)],
            capture_output=True, text=True)
        if built.returncode != 0:
            raise unittest.SkipTest(built.stderr)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _write(self, name, text):
        path = Path(self.tmp.name) / name
        path.write_text(text)
        return path

    def test_classify_msc_ready(self):
        mounts = self._write("mounts", STOCK_MOUNTS)
        listing = self._write("list", MSC_REPLY)
        result = subprocess.run(
            [str(self.bin), "classify", str(mounts), str(listing)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("state=stock-udev", result.stdout)
        self.assertIn("uuid=4E41-434A", result.stdout)
        self.assertIn("type=MSC type_id=1026", result.stdout)
        self.assertIn("NAC_USB_MEDIA_READY usb1=1 reason=msc-listed",
                      result.stdout)

    def test_classify_jukebox_only_not_ready(self):
        mounts = self._write("mounts", STOCK_MOUNTS)
        listing = self._write("list", JUKEBOX_REPLY)
        result = subprocess.run(
            [str(self.bin), "classify", str(mounts), str(listing)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("type=INTERNAL type_id=513", result.stdout)
        self.assertIn("usb1=0 reason=no-msc-device", result.stdout)

    def test_jukebox_alias_mount_is_not_stock_usb(self):
        mounts = self._write("mounts", JUKEBOX_ONLY_MOUNTS)
        result = subprocess.run(
            [str(self.bin), "mounts", str(mounts)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn("state=jukebox-alias", result.stdout)
        self.assertIn("state=absent", result.stdout)


class GuestArmFixtureTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        self.proc = self.root / "proc"
        self.proc.mkdir()
        (self.root / "media").mkdir()
        (self.root / "var/lib/mms").mkdir(parents=True)
        (self.root / "tmp").mkdir()
        (self.root / "run").mkdir()
        self.mounts = self.proc / "mounts"
        self.mounts.write_text(STOCK_MOUNTS)
        self._stub("dbus-send", self._dbus_script(MSC_REPLY, owned=True))
        self._stub("pidof", "#!/bin/sh\n"
                   "case \"$1\" in\n"
                   "  mms) echo 2180 ;;\n"
                   "  mms-device-monitor) echo 3001 ;;\n"
                   "  msc-player) echo 3002 ;;\n"
                   "esac\n")
        self._stub("mms-device-monitor", "#!/bin/sh\necho monitor-started\n"
                   "sleep 30\n")

    def tearDown(self):
        self.tmp.cleanup()

    def _stub(self, name, body):
        path = self.bin / name
        path.write_text(body)
        path.chmod(path.stat().st_mode | stat.S_IEXEC)

    def _dbus_script(self, reply, owned):
        owned_line = "boolean true" if owned else "boolean false"
        return (
            "#!/bin/sh\n"
            "for arg in \"$@\"; do\n"
            "  case \"$arg\" in\n"
            "    *NameHasOwner*) echo '   boolean %s'; exit 0 ;;\n"
            "    *ListDevices*) cat <<'EOF'\n%s\nEOF\nexit 0 ;;\n"
            "  esac\n"
            "done\n"
            "echo unexpected dbus-send \"$@\" >&2\n"
            "exit 1\n"
        ) % ("true" if owned else "false", reply)

    def run_arm(self, **extra):
        env = os.environ.copy()
        env.update({
            "NAC_USB_MEDIA_PROC_ROOT": str(self.proc),
            "NAC_USB_MEDIA_MEDIA_ROOT": str(self.root / "media"),
            "NAC_USB_MEDIA_VAR_LIB": str(self.root / "var/lib"),
            "NAC_USB_MEDIA_TMP": str(self.root / "tmp"),
            "NAC_USB_MEDIA_RUN": str(self.root / "run"),
            "NAC_USB_MEDIA_BIN": str(self.bin),
            "NAC_USB_MEDIA_PIDOF": str(self.bin / "pidof"),
            "NAC_USB_MEDIA_MOUNTS": str(self.mounts),
            "NAC_USB_MEDIA_MMS_WAIT": "1",
            "NAC_USB_MEDIA_MOUNT_WAIT": "1",
            "NAC_USB_MEDIA_MSC_WAIT": "1",
            "NAC_USB_MEDIA_LIST_ATTEMPTS": "2",
            "NAC_USB_MEDIA_DB_WAIT": "0",
            "PATH": str(self.bin) + os.pathsep + env.get("PATH", ""),
        })
        env.update(extra)
        return subprocess.run(["sh", str(GUEST), "arm"],
                              capture_output=True, text=True, env=env)

    def test_arm_succeeds_when_msc_listed(self):
        result = self.run_arm()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_USB_MEDIA_MMS owned=1", result.stdout)
        self.assertIn("mount=/media/4E41-434A uuid=4E41-434A", result.stdout)
        self.assertIn("NAC_USB_MEDIA_MONITOR state=already-running pid=3001",
                      result.stdout)
        self.assertIn("NAC_USB_MEDIA_MSC pid=3002", result.stdout)
        self.assertIn("type=MSC type_id=1026", result.stdout)
        self.assertIn("NAC_USB_MEDIA_READY usb1=1 reason=msc-listed",
                      result.stdout)
        self.assertIn("NAC_USB_MEDIA_DB path=", result.stdout)
        self.assertIn("state=absent", result.stdout)
        self.assertTrue((self.root / "run/nac-full/usb-media-armed").is_file())

    def test_arm_finds_msc_db_named_from_listdevices_uuid(self):
        self._stub("dbus-send", self._dbus_script(LIVE_MSC_REPLY, owned=True))
        db = self.root / "var/lib/mms/MSC_4E41_434A.db"
        db.write_bytes(b"SQLite format 3\x00" + b"\x00" * 32)
        result = self.run_arm()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_USB_MEDIA_LISTED uuid=MSC_4E41_434A", result.stdout)
        self.assertIn("mount_uuid=4E41-434A", result.stdout)
        self.assertIn(f"NAC_USB_MEDIA_DB path={db}", result.stdout)
        self.assertNotIn("state=absent", result.stdout)
        self.assertIn("NAC_USB_MEDIA_READY usb1=1 reason=msc-listed",
                      result.stdout)

    def test_arm_finds_working_tmp_mms_db(self):
        self._stub("dbus-send", self._dbus_script(LIVE_MSC_REPLY, owned=True))
        work = self.root / "tmp/mms/MSC_4E41_434A"
        work.mkdir(parents=True)
        db = work / "MSC_4E41_434A.db"
        db.write_bytes(b"SQLite format 3\x00" + b"\x00" * 16)
        result = self.run_arm()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"NAC_USB_MEDIA_DB path={db}", result.stdout)

    def test_arm_does_not_treat_mount_uuid_db_as_the_only_candidate(self):
        self._stub("dbus-send", self._dbus_script(LIVE_MSC_REPLY, owned=True))
        stale = self.root / "var/lib/mms/4E41-434A.db"
        stale.write_bytes(b"SQLite format 3\x00" + b"\x00" * 8)
        result = self.run_arm()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        # Fallback still records a present mount-named DB, but the listed
        # UUID remains the MMS device id.
        self.assertIn("uuid=MSC_4E41_434A", result.stdout)
        self.assertIn(f"NAC_USB_MEDIA_DB path={stale}", result.stdout)

    def test_arm_fails_closed_on_jukebox_only_listdevices(self):
        self._stub("dbus-send", self._dbus_script(JUKEBOX_REPLY, owned=True))
        result = self.run_arm()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("NAC_USB_MEDIA_READY usb1=0 reason=no-msc-device",
                      result.stdout)
        self.assertNotIn("usb1=1", result.stdout)

    def test_arm_fails_closed_without_mms(self):
        self._stub("dbus-send", self._dbus_script(MSC_REPLY, owned=False))
        result = self.run_arm()
        self.assertEqual(result.returncode, 1)
        self.assertIn("reason=no_mms_owner", result.stdout)

    def test_arm_fails_closed_without_stock_uuid_mount(self):
        self.mounts.write_text(JUKEBOX_ONLY_MOUNTS)
        result = self.run_arm()
        self.assertEqual(result.returncode, 1)
        self.assertIn("reason=no-stock-usb-mount", result.stdout)

    def test_monitor_starts_shipped_binary_when_absent(self):
        self._stub("pidof", "#!/bin/sh\n"
                   "case \"$1\" in\n"
                   "  mms) echo 2180 ;;\n"
                   "  msc-player) echo 3002 ;;\n"
                   "esac\n")
        result = self.run_arm()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("NAC_USB_MEDIA_MONITOR state=started", result.stdout)
        pidfile = self.root / "tmp/nac-usb-media-monitor.pid"
        self.assertTrue(pidfile.is_file())
        pid = int(pidfile.read_text().strip())
        try:
            os.kill(pid, 15)
        except OSError:
            pass


class ZigGuestBuildTests(unittest.TestCase):
    def test_cross_compile_observe_helper_when_toolchain_present(self):
        zig = trace.zig_toolchain()
        rootfs = trace.guest_rootfs()
        if not zig or rootfs is None or not (rootfs / "lib/libc.so.6").is_file():
            self.skipTest("Zig or guest libc missing")
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "nac-usb-media-observe"
            trace.build_guest_observe(out)
            self.assertTrue(out.is_file())
            header = out.read_bytes()[:20]
            self.assertEqual(header[:4], b"\x7fELF")
            self.assertEqual(header[4], 1)  # ELFCLASS32
            self.assertEqual(header[18], 40)  # EM_ARM


if __name__ == "__main__":
    unittest.main()
