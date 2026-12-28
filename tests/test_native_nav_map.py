"""Offline tests for --nav-map / NAC_NAV_MAP_IMG wiring, USB alias safety, and nac-nav-map.sh."""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import sqlite3
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import firmware_assets  # noqa: E402
LAUNCHER = REPO / "run-native-qemu.sh"
HELPER = REPO / "emulator-rt/guest/stock-overlay/nav-map/nac-nav-map.sh"
UNIT = REPO / "emulator-rt/guest/stock-overlay/nav-map/nac-nav-map.service"
FIRMWARE_TAR = firmware_assets.require(
    "emulator-rt/guest/assets/nav-app-data-resource.tar.gz")


def make_sqlite(path: Path, tables=None) -> Path:
    tables = tables or {
        "versionTable": ["versionId", "creationDateTime"],
        "productDbTable": ["ndsDbSupplierId", "baselineMapId", "productId",
                           "versionId", "isDirty"],
        "buildingBlockTable": ["buildingBlockId"],
        "tileContentIndexTable": ["level", "tileId"],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path))
    try:
        for table, cols in tables.items():
            con.execute(f'CREATE TABLE "{table}" ({", ".join(cols)})')
            con.execute(
                f'INSERT INTO "{table}" VALUES ({", ".join("?" * len(cols))})',
                [1] + ["x"] * (len(cols) - 1),
            )
        con.commit()
    finally:
        con.close()
    return path


def make_ext4_magic_file(path: Path, label: str = "NAC_OWNER_NAV", size: int = 8192) -> Path:
    buf = bytearray(size)
    buf[1080:1082] = b"\x53\xef"
    enc = label.encode("ascii")[:16]
    buf[1144:1144 + len(enc)] = enc
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(bytes(buf))
    return path


def placeholder_bytes() -> bytes:
    with tarfile.open(FIRMWARE_TAR) as archive:
        return archive.extractfile("./media/nav/map/PSA.NKS").read()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def base_env(**extra):
    env = {
        k: v for k, v in os.environ.items()
        if not k.startswith(("NAC_STOCK_", "NAC_NAV_MAP_", "NAC_QEMU_GATE_"))
    }
    env["NAC_QEMU_GATE_HELD"] = "1"
    env.update(extra)
    return env


def field(line: str, name: str):
    m = re.search(rf"\b{re.escape(name)}=(\S+)", line)
    return m.group(1) if m else None


def make_fake_assets(root: Path) -> tuple[Path, Path]:
    img = root / "firmware/w4-44.07.33.32/emulator/images"
    img.mkdir(parents=True)
    (img / "zImage").write_bytes(b"z")
    (img / "rootfs-sd.img").write_bytes(b"r")
    # Build a minimal valid DTB if dtc is installed; otherwise placeholder (argv tests skip without dtc).
    if shutil.which("dtc"):
        dts = root / "min.dts"
        dts.write_text(
            "/dts-v1/;\n"
            "/ {\n"
            "  model = \"test\";\n"
            "  aliases {};\n"
            "  clocks {};\n"
            "  soc {\n"
            "    aips-bus@02100000 {\n"
            "      i2c@021a4000 {};\n"
            "    };\n"
            "  };\n"
            "};\n"
        )
        subprocess.run(["dtc", "-qqq", "-I", "dts", "-O", "dtb",
                        "-o", str(img / "board-rt.dtb"), str(dts)], check=True)
    else:
        (img / "board-rt.dtb").write_bytes(b"d")
    base = root / "emulator-rt/images/rt-stock-full.cpio.gz"
    base.parent.mkdir(parents=True)
    base.write_bytes(b"\x1f\x8b\x08\x00\x00\x00\x00\x00\x00\x03\x03\x00\x00\x00\x00\x00\x00\x00\x00\x00")
    qemu = root / "fake-qemu"
    qemu.write_text("#!/bin/sh\nexit 0\n")
    qemu.chmod(0o755)
    zig = root / "tools/zig/zig"
    zig.parent.mkdir(parents=True, exist_ok=True)
    zig.write_text(
        "#!/bin/sh\n"
        "out=\n"
        "while [ $# -gt 0 ]; do\n"
        "  if [ \"$1\" = -o ]; then out=$2; shift 2; else shift; fi\n"
        "done\n"
        "[ -n \"$out\" ] && : > \"$out\"\n"
        "exit 0\n"
    )
    zig.chmod(0o755)
    return root, qemu


class NavMapCliConfigTests(unittest.TestCase):
    def test_shell_syntax(self):
        subprocess.run(["sh", "-n", str(LAUNCHER)], check=True)
        subprocess.run(["sh", "-n", str(HELPER)], check=True)

    def test_print_config_reports_nav_map_flag(self):
        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--print-config"],
            cwd=str(REPO), env=base_env(), capture_output=True, text=True, check=True)
        self.assertEqual("0", field(res.stdout, "nav_map"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless",
             "--nav-map", "/abs/owner.ext4", "--print-config"],
            cwd=str(REPO), env=base_env(), capture_output=True, text=True, check=True)
        self.assertEqual("1", field(res.stdout, "nav_map"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--print-config"],
            cwd=str(REPO), env=base_env(NAC_NAV_MAP_IMG="/abs/owner.ext4"),
            capture_output=True, text=True, check=True)
        self.assertEqual("1", field(res.stdout, "nav_map"))

    def test_nav_map_allows_auto_persist_and_usb_mp3(self):
        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless",
             "--usb-mp3", "song.mp3", "--nav-map", "/abs/owner.ext4",
             "--print-config"],
            cwd=str(REPO), env=base_env(), capture_output=True, text=True, check=True)
        self.assertEqual("1", field(res.stdout, "nav_map"))
        self.assertEqual("1", field(res.stdout, "vuc_persist"))
        self.assertEqual("1", field(res.stdout, "usb_mp3"))

    def test_nav_map_rejects_qemu_option_injection_chars(self):
        for bad in ("/abs/a,b.ext4", "/abs/a=b.ext4", "/abs/a\nb.ext4"):
            with self.subTest(bad=bad):
                res = subprocess.run(
                    ["sh", str(LAUNCHER), "--stock-ui", "--headless",
                     "--nav-map", bad, "--print-config"],
                    cwd=str(REPO), env=base_env(), capture_output=True, text=True)
                self.assertEqual(res.returncode, 2)
                self.assertIn("unsafe QEMU option character", res.stderr)

    def test_nav_map_places_usb_audio_on_bus1_when_bus0_holds_storage(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets, qemu = make_fake_assets(Path(tmp))
            image = make_ext4_magic_file(Path(tmp) / "owner.ext4")
            res = subprocess.run(
                ["sh", str(LAUNCHER), "--stock-os", "--headless",
                 "--audio-live", "--nav-map", str(image),
                 "--prepare-only"],
                cwd=str(REPO),
                env=base_env(NAC_ASSETS=str(assets), NAC_QEMU=str(qemu),
                             NAC_STOCK_VUC_PERSIST="0"),
                capture_output=True, text=True)
            # Auto bus placement happens before nav-map preflight; a later
            # image inspection may still fail, but the lane must not reject
            # --audio-live merely because usb-bus.0 holds storage.
            self.assertIn("bus=usb-bus.1 reason=usb-bus.0-holds-storage",
                          res.stderr)
            self.assertNotIn("conflicts with USB storage on usb-bus.0",
                             res.stderr)

    def test_nav_map_rejects_explicit_usb_audio_bus0_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets, qemu = make_fake_assets(Path(tmp))
            image = make_ext4_magic_file(Path(tmp) / "owner.ext4")
            res = subprocess.run(
                ["sh", str(LAUNCHER), "--stock-os", "--headless",
                 "--audio-live", "--nav-map", str(image),
                 "--prepare-only"],
                cwd=str(REPO),
                env=base_env(NAC_ASSETS=str(assets), NAC_QEMU=str(qemu),
                             NAC_AUDIO_USB_BUS="usb-bus.0",
                             NAC_STOCK_VUC_PERSIST="0"),
                capture_output=True, text=True)
            self.assertEqual(res.returncode, 2)
            self.assertIn("usb-bus.0", res.stderr)

    def test_systemd_unit_ordering(self):
        text = UNIT.read_text()
        self.assertIn("After=systemd-udevd.service nac-prepare.service", text)
        self.assertIn("Before=nac-mock-nav.service nac-mock-net.service navkit.service genkit.service positioning-app.service navapp.service", text)
        self.assertIn("ExecStart=/bin/sh /run/nac-full/nac-nav-map.sh", text)

    def test_print_config_nav_start_default_and_override(self):
        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--print-config"],
            cwd=str(REPO), env=base_env(), capture_output=True, text=True, check=True)
        self.assertEqual("0", field(res.stdout, "nav_start"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless",
             "--nav-map", "/abs/owner.ext4", "--print-config"],
            cwd=str(REPO), env=base_env(), capture_output=True, text=True, check=True)
        self.assertEqual("1", field(res.stdout, "nav_start"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless",
             "--nav-map", "/abs/owner.ext4", "--print-config"],
            cwd=str(REPO), env=base_env(NAC_STOCK_NAV_START="0"),
            capture_output=True, text=True, check=True)
        self.assertEqual("0", field(res.stdout, "nav_start"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--print-config"],
            cwd=str(REPO), env=base_env(NAC_STOCK_NAV_START="1"),
            capture_output=True, text=True, check=True)
        self.assertEqual("1", field(res.stdout, "nav_start"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--print-config"],
            cwd=str(REPO), env=base_env(NAC_STOCK_NAV_START="yes"),
            capture_output=True, text=True)
        self.assertEqual(res.returncode, 2)
        self.assertIn("NAC_STOCK_NAV_START must be 0 or 1", res.stderr)

    def test_audio_skips_ext4_magic_device(self):
        audio = REPO / "emulator-rt/guest/stock-overlay/native-audio/nac-native-audio.sh"
        src = audio.read_text()
        subprocess.run(["sh", "-n", str(audio)], check=True)
        fn = src[src.index("device_is_ext4() {"):src.index("device_mounted_non_media() {")]
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            ext4_img = make_ext4_magic_file(tmp / "persist.img", label="PERSIST")
            vfat_img = tmp / "usb.img"
            vfat_img.write_bytes(b"\x00" * 4096)
            script = (
                fn
                + f'\ndevice_is_ext4 "{ext4_img}" && echo EXT4_YES || echo EXT4_NO\n'
                + f'device_is_ext4 "{vfat_img}" && echo VFAT_YES || echo VFAT_NO\n'
                + f'device_is_ext4 "{tmp / "missing"}" && echo MISS_YES || echo MISS_NO\n'
            )
            res = subprocess.run(["sh", "-c", script], capture_output=True, text=True, check=True)
            self.assertEqual(res.stdout.splitlines(), ["EXT4_YES", "VFAT_NO", "MISS_NO"])

    def test_nav_hook_stages_positioning_dirs_and_prefers_systemd(self):
        hook = REPO / "emulator-rt/guest/stock-overlay/scripts/mocks/40-nav-internet.sh"
        subprocess.run(["sh", "-n", str(hook)], check=True)
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            bindir = tmp / "bin"
            bindir.mkdir()
            calls = tmp / "calls.log"
            (bindir / "systemctl").write_text(
                f'#!/bin/sh\n'
                f'echo "systemctl $*" >> "{calls}"\n'
                f'if [ "$1" = show ]; then echo "LoadState=loaded"; fi\n'
                f'exit 0\n'
            )
            (bindir / "dbus-send").write_text("#!/bin/sh\necho 'boolean false'\nexit 0\n")
            (bindir / "pidof").write_text("#!/bin/sh\nexit 1\n")
            for p in bindir.iterdir():
                p.chmod(0o755)
            etc_src = tmp / "etc-navkit"
            etc_src.mkdir()
            (etc_src / "deauville-genkit-config.xml").write_text("<config/>\n")
            (etc_src / "logCfg.xml").write_text(
                '<log name="default" loglevel="40" console="0" />\n'
            )
            data_src = tmp / "usr-share-navkit-data"
            (data_src / "home/resources").mkdir(parents=True)
            (data_src / "home/resources/translations.sqlite").write_bytes(b"sqlite")
            (data_src / "home/SceneRenderer").mkdir(parents=True)
            (data_src / "tmcserver").write_bytes(b"tmc")
            (data_src / "tmcserver").chmod(0o755)
            (data_src / "mapviewer2memoryconfig.xml").write_text("<mem/>\n")
            (data_src / "home/mctx.dat").write_bytes(b"01234567890123456789")
            nav_data = tmp / "navengine"
            nav_run = tmp / "run-navkit"
            nav_map = tmp / "map"
            nav_map.mkdir()
            (nav_map / "ROOT.NDS").write_bytes(b"root")
            env = dict(
                os.environ,
                PATH=f"{bindir}:{os.environ['PATH']}",
                NAC_MOCK_NAV_NET_WORKER="0",
                NAC_MOCK_NAV_DATA=str(nav_data),
                NAC_MOCK_NAV_DATA_SRC=str(data_src),
                NAC_MOCK_NAV_RUN_DIR=str(nav_run),
                NAC_MOCK_NAV_MAP=str(nav_map),
                NAC_MOCK_NAV_ETC_SRC=str(etc_src),
                NAC_MOCK_W4_DIR=str(tmp / "w4"),
                NAC_MOCK_W4_LOG=str(tmp / "w4.log"),
                NAC_MOCK_W4_NAV_MARKER=str(tmp / "no-marker"),
                NAC_STOCK_NAV_START="1",
            )
            res = subprocess.run(
                ["sh", "-c", f'. "{hook}"; nac_mock_w4_nav_stack'],
                env=env, capture_output=True, text=True, check=True,
            )
            self.assertIn("NAC_MOCK_NAV_MAP=present", res.stdout)
            self.assertNotIn("mkdir", res.stdout)
            self.assertFalse((nav_map / "current").exists())
            self.assertTrue((nav_data / "etc/deauville-genkit-config.xml").is_file())
            self.assertTrue((nav_data / "home").is_dir())
            self.assertTrue((nav_data / "content").is_dir())
            self.assertFalse((nav_data / "content").is_symlink())
            self.assertTrue((nav_data / "sharedContent").is_dir())
            self.assertFalse((nav_data / "sharedContent").is_symlink())
            self.assertTrue((nav_data / "temporary").is_dir())
            self.assertTrue((nav_data / "persistent").is_dir())
            self.assertTrue((nav_data / "etc/positioning/settings").is_dir())
            self.assertTrue((nav_data / "etc/positioning/logs").is_dir())
            # Shipped /usr/share/navkit/data/*: large read-only items symlinked,
            # small mutable home/mctx.dat copied.
            self.assertIn(
                f"NAC_MOCK_NAV_DATA_STAGE src={data_src} resources=linked "
                "scenerenderer=linked tmcserver=linked mapviewer=linked mctx=copied",
                res.stdout,
            )
            for rel in (
                "home/resources",
                "home/SceneRenderer",
                "tmcserver",
                "mapviewer2memoryconfig.xml",
            ):
                dst = nav_data / rel
                self.assertTrue(dst.is_symlink(), f"{rel} should be a symlink")
                self.assertEqual(os.readlink(dst), str(data_src / rel))
            mctx = nav_data / "home/mctx.dat"
            self.assertTrue(mctx.is_file())
            self.assertFalse(mctx.is_symlink())
            self.assertEqual(mctx.read_bytes(), b"01234567890123456789")
            # Re-running is idempotent and preserves a modified mctx.dat.
            mctx.write_bytes(b"modified-mctx-bytes!")
            res_re = subprocess.run(
                ["sh", "-c", f'. "{hook}"; nac_mock_w4_stage_nav_data'],
                env=env, capture_output=True, text=True, check=True,
            )
            self.assertIn(
                f"NAC_MOCK_NAV_DATA_STAGE src={data_src} resources=present "
                "scenerenderer=present tmcserver=present mapviewer=present mctx=present",
                res_re.stdout,
            )
            self.assertEqual(mctx.read_bytes(), b"modified-mctx-bytes!")
            # RAM-only logCfg.xml copies enable console="1"; source stays untouched.
            self.assertIn('console="0"', (etc_src / "logCfg.xml").read_text())
            self.assertIn('console="1"', (nav_data / "etc/logCfg.xml").read_text())
            self.assertIn('console="1"', (nav_data / "home/logCfg.xml").read_text())
            self.assertIn("NAC_MOCK_NAV_LOGCFG target=etc console=1", res.stdout)
            self.assertIn("NAC_MOCK_NAV_LOGCFG target=home console=1", res.stdout)
            # Existing home/logCfg.xml is preserved, and opt-out disables rewrites.
            (nav_data / "home/logCfg.xml").write_text("<custom-log/>\n")
            (nav_data / "etc/logCfg.xml").write_text('<log name="default" console="0" />\n')
            env_off = dict(env, NAC_MOCK_NAV_LOG_CONSOLE="0")
            res_off = subprocess.run(
                ["sh", "-c", f'. "{hook}"; nac_mock_w4_stage_nav_data'],
                env=env_off, capture_output=True, text=True, check=True,
            )
            self.assertEqual((nav_data / "home/logCfg.xml").read_text(), "<custom-log/>\n")
            self.assertIn('console="0"', (nav_data / "etc/logCfg.xml").read_text())
            self.assertNotIn("NAC_MOCK_NAV_LOGCFG", res_off.stdout)
            self.assertTrue(nav_run.is_dir())
            self.assertEqual(nav_run.stat().st_mode & 0o777, 0o755)
            self.assertIn(f"NAC_MOCK_NAV_RUN dir={nav_run}", res.stdout)
            self.assertIn("NAC_MOCK_NAV_FDT state=staged", res.stdout)
            fdt_text = (nav_data / "emulator-fdt.txt").read_text()
            for key in (
                "/features/device-serial",
                "/features/media-id-0",
                "/features/ota-name",
                "/options/gps/firmware-version",
                "/options/gps/type",
                "/options/screen/is-wide",
                "/options/gprs/imei",
                "/options/gprs/iccid",
            ):
                self.assertIn(key, fdt_text)
            self.assertIn("PLACEHOLDER-SERIAL-000000", fdt_text)
            # Re-running preserves an existing emulator-fdt.txt verbatim.
            (nav_data / "emulator-fdt.txt").write_text("custom-fdt\n")
            res2 = subprocess.run(
                ["sh", "-c", f'. "{hook}"; nac_mock_w4_stage_nav_data'],
                env=env, capture_output=True, text=True, check=True,
            )
            self.assertIn("NAC_MOCK_NAV_FDT state=present", res2.stdout)
            self.assertEqual((nav_data / "emulator-fdt.txt").read_text(), "custom-fdt\n")
            self.assertIn("NAC_MOCK_NAV_STACK mode=systemd unit=navkit.service state=queued", res.stdout)
            self.assertIn("NAC_MOCK_NAV_STACK mode=systemd unit=genkit.service state=queued", res.stdout)
            self.assertIn("NAC_MOCK_NAV_STACK mode=systemd unit=positioning-app.service state=queued", res.stdout)
            self.assertIn("NAC_MOCK_NAV_BUS name=org.genivi.navigationcore.MapMatchedPosition owner=0", res.stdout)
            self.assertIn("NAC_MOCK_NAV_BUS name=com.tomtom.mapupdate.MapUpdate owner=0", res.stdout)
            log_text = calls.read_text()
            self.assertIn("systemctl --no-block start positioning-app.service", log_text)
            self.assertIn("systemctl --no-block start navkit.service", log_text)
            self.assertIn("systemctl --no-block start genkit.service", log_text)

    def test_mock_vehicle_nav_sock_contract(self):
        src = (REPO / "emulator-rt/guest-src/nac_mock_vehicle.c").read_text()
        self.assertNotIn("getGNSSockAddress", src)
        self.assertIn('cstreq(member, "getGNSSSockAddress")', src)
        self.assertIn('cstreq(member, "getSNSSockAddress")', src)
        m = re.search(
            r'if \(cstreq\(member, "getGNSSSockAddress"\).*?return 1;\n    \}',
            src,
            re.S,
        )
        self.assertIsNotNone(m, "missing getGNSSSockAddress/getSNSSockAddress handler")
        block = m.group(0)
        self.assertIn("DBUS_TYPE_STRUCT", block)
        self.assertNotIn("DBUS_TYPE_VARIANT", block)
        self.assertIn("dbus_server_get_address(g_server)", block)
        self.assertIn("ensure_nav_mq(is_gnss)", block)
        self.assertIn("#define NAC_SYS_fchmod 94L", src)
        self.assertIn("#define NAC_SYS_mq_open 274L", src)
        self.assertIn('"/nac-gnss-mq"', src)
        self.assertIn('"/nac-sns-mq"', src)
        self.assertIn("syscall(NAC_SYS_mq_open, name + 1, NAC_O_CREAT_RDWR, 0644, &attr)", src)
        self.assertIn("syscall(NAC_SYS_fchmod, fd, 0644)", src)


@unittest.skipUnless(shutil.which("dtc") and shutil.which("cpio") and shutil.which("gzip"),
                     "dtc/cpio/gzip required for launcher argv tests")
class NavMapLauncherArgvTests(unittest.TestCase):
    def _run_argv(self, tmp: Path, extra_args=(), extra_env=None, *,
                  with_dir=True, persist_img: Path | None = None,
                  usb_mp3_file: Path | None = None, empty_path_no_debugfs=True):
        assets, qemu = make_fake_assets(tmp / "assets")
        owner_dir = tmp / "owner"
        make_sqlite(owner_dir / "map/ROOT.NDS")
        make_sqlite(owner_dir / "map/DATA/0001/PRODUCT.NDS")
        image = make_ext4_magic_file(tmp / "owner.ext4")

        env = base_env(
            NAC_ASSETS=str(assets),
            NAC_QEMU=str(qemu),
            NAC_NATIVE_PRINT_ARGV="1",
            NAC_STOCK_GAL_SHIM="0",
            NAC_STOCK_GALCORE_STUB="0",
            NAC_STOCK_LVDS="0",
            NAC_STOCK_INPUT="0",
            NAC_STOCK_MT_TOUCH="0",
            NAC_STOCK_AUDIO_NULL="0",
            NAC_STOCK_VUC_AUDIO_OFFLINE="0",
            NAC_STOCK_VCAR="0",
            NAC_STOCK_HMI_APPS="0",
            NAC_BOOT_SPLASH="0",
        )
        if with_dir:
            env["NAC_NAV_MAP_DIR"] = str(owner_dir)
        if empty_path_no_debugfs:
            env["NAC_DEBUGFS"] = str(tmp / "no-such-debugfs")
        if persist_img is not None:
            hook = tmp / "fake-persist-hook.sh"
            persist_img.write_bytes(b"\x00" * 4096)
            hook.write_text(
                f'vuc_cpio=""\n'
                f'vuc_qemu_args="-drive file={persist_img},if=none,id=nacvucpersist,format=raw,snapshot=on -device usb-storage,drive=nacvucpersist,bus=usb-bus.1"\n'
            )
            env["NAC_STOCK_VUC_PERSIST"] = "1"
            env["NAC_STOCK_VUC_HOOK"] = str(hook)
        else:
            env["NAC_STOCK_VUC_PERSIST"] = "0"
        if extra_env:
            env.update(extra_env)

        args = ["sh", str(LAUNCHER), "--stock-os", "--headless",
                "--nav-map", str(image)]
        if usb_mp3_file is not None:
            args += ["--usb-mp3", str(usb_mp3_file)]
        args += list(extra_args)

        res = subprocess.run(args, cwd=str(REPO), env=env,
                             capture_output=True, text=True)
        argv = [ln.removeprefix("NAC_NATIVE_ARGV ")
                for ln in res.stdout.splitlines()
                if ln.startswith("NAC_NATIVE_ARGV ")]
        return res, argv

    def test_solo_nav_map_uses_readonly_single_usb_storage(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run_argv(Path(t))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("state=dir-verified-image-uninspected", res.stderr)
            joined = " ".join(argv)
            self.assertIn("id=nac-owner-map,format=raw,readonly=on", joined)
            self.assertNotIn("snapshot=on", joined)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-storage,")), 1)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-bot,")), 0)
            self.assertIn("usb-storage,drive=nac-owner-map,bus=usb-bus.0", argv)

    def test_nav_map_without_dir_or_debugfs_fails_closed(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run_argv(Path(t), with_dir=False)
            self.assertEqual(res.returncode, 2)
            self.assertEqual(argv, [])
            self.assertIn("NAC_NAV_MAP_DIR", res.stderr)

    def test_nav_map_with_placeholder_dir_fails_closed(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            bad_dir = tmp / "bad"
            (bad_dir / "map").mkdir(parents=True)
            (bad_dir / "map/PSA.NKS").write_bytes(placeholder_bytes())
            res, argv = self._run_argv(
                tmp, with_dir=False, extra_env={"NAC_NAV_MAP_DIR": str(bad_dir)})
            self.assertEqual(res.returncode, 1)
            self.assertEqual(argv, [])
            self.assertIn("placeholder_psa.nks", res.stderr)

    def test_nav_map_plus_persist_uses_single_usb_bot_multilun(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            res, argv = self._run_argv(tmp, persist_img=tmp / "mnt-wt.img")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("mode=usb-bot-multilun", res.stderr)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-storage,")), 0)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-bot,")), 1)
            self.assertIn("usb-bot,id=nacusbstorage,bus=usb-bus.0", argv)
            # Sequential LUNs 0 (persist) and 1 (nav-map), distinct IDs.
            self.assertIn("scsi-hd,drive=nacvucpersist,id=nacvucpersist-hd,bus=nacusbstorage.0,scsi-id=0,lun=0", argv)
            self.assertIn("scsi-hd,drive=nac-owner-map,id=nac-owner-map-hd,bus=nacusbstorage.0,scsi-id=0,lun=1", argv)
            # Persist stays snapshot=on, owner map stays readonly=on.
            self.assertTrue(any("id=nacvucpersist,format=raw,snapshot=on" in a for a in argv))
            self.assertTrue(any("id=nac-owner-map,format=raw,readonly=on" in a for a in argv))
            # usb-bot must precede scsi-hd devices so QEMU knows the bus.
            bot_idx = next(i for i, a in enumerate(argv) if a.startswith("usb-bot,"))
            hd_idxs = [i for i, a in enumerate(argv) if a.startswith("scsi-hd,")]
            self.assertTrue(all(bot_idx < i for i in hd_idxs))

    def test_nav_map_plus_persist_plus_usb_mp3_uses_three_unique_luns(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            mp3 = tmp / "tone.mp3"
            mp3.write_bytes(b"\xff\xfb\x90\x00" + b"\x00" * 512)
            # Stub native_audio_mp3_probe only? No, let's check if it runs offline cleanly.
            res, argv = self._run_argv(
                tmp, persist_img=tmp / "mnt-wt.img", usb_mp3_file=mp3,
                extra_env={"NAC_MP3_DECODER": str(LAUNCHER)})
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-storage,")), 0)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-bot,")), 1)
            self.assertIn("lun=0", " ".join(argv))
            self.assertIn("lun=1", " ".join(argv))
            self.assertIn("lun=2", " ".join(argv))
            self.assertIn("scsi-hd,drive=nacjukebox,id=nacjukebox-hd,bus=nacusbstorage.0,scsi-id=0,lun=0", argv)
            self.assertIn("scsi-hd,drive=nacvucpersist,id=nacvucpersist-hd,bus=nacusbstorage.0,scsi-id=0,lun=1", argv)
            self.assertIn("scsi-hd,drive=nac-owner-map,id=nac-owner-map-hd,bus=nacusbstorage.0,scsi-id=0,lun=2", argv)

    def test_prepare_only_packs_nav_map_overlay_members(self):
        with tempfile.TemporaryDirectory() as t:
            res, _ = self._run_argv(Path(t), extra_args=("--prepare-only",),
                                    extra_env={"NAC_NATIVE_PRINT_ARGV": "0"})
            self.assertEqual(res.returncode, 0, res.stderr)
            for member in (
                "NAC_NAV_MAP_MEMBER nac-full/scripts/nac-nav-map.sh",
                "NAC_NAV_MAP_MEMBER nac-full/run/systemd/system/nac-nav-map.service",
                "NAC_NAV_MAP_MEMBER nac-full/run/systemd/system/nac-full-os.target.wants/nac-nav-map.service",
                "NAC_NAV_MAP_MEMBER nac-full/with-nav-start",
            ):
                self.assertIn(member, res.stdout)

    def test_prepare_only_nav_start_opt_out_omits_marker(self):
        with tempfile.TemporaryDirectory() as t:
            res, _ = self._run_argv(
                Path(t), extra_args=("--prepare-only",),
                extra_env={"NAC_NATIVE_PRINT_ARGV": "0", "NAC_STOCK_NAV_START": "0"})
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn("NAC_NAV_MAP_MEMBER nac-full/with-nav-start", res.stdout)


class GuestNavMapScriptTests(unittest.TestCase):
    """Run nac-nav-map.sh directly with stubbed mount/modprobe/pidof binaries."""

    def _setup(self, tmp: Path, *, with_psa: bool = False,
               psa_data: bytes | None = None, with_root: bool = True,
               with_product: bool = True, media_fs: str = "tmpfs",
               nav_mounted: bool = False, running_proc: str = "",
               share_opts: str = "ro,noload", bind_opts: str = "ro,relatime",
               bad_manifest: bool = False, config_map_base: str = "/media/nav/map"):
        bindir = tmp / "bin"
        bindir.mkdir()
        log = tmp / "calls.log"
        mounts = tmp / "mounts"
        mounts.write_text(f"tmpfs {tmp}/media {media_fs} rw 0 0\n"
                          + (f"/dev/sda {tmp}/media/nav ext4 ro 0 0\n" if nav_mounted else ""))
        share = tmp / "mnt/owner-nav"
        map_dir = share / "map"
        map_dir.mkdir(parents=True)
        if with_psa:
            (map_dir / "PSA.NKS").write_bytes(psa_data if psa_data is not None else b"ZV-zlib\x00" + b"a" * 1024)
        if with_root:
            (map_dir / "ROOT.NDS").write_bytes(b"ZV-zlib\x00" + b"b" * 1024)
        if with_product:
            (map_dir / "DATA/p").mkdir(parents=True)
            (map_dir / "DATA/p/PRODUCT.NDS").write_bytes(b"ZV-zlib\x00" + b"c" * 1024)

        manifest = share / "owner-map-sentinel.sha256"
        if with_root:
            h = "0" * 64 if bad_manifest else sha256_file(map_dir / "ROOT.NDS")
            manifest.write_text(f"{h}  ./map/ROOT.NDS\n")

        cfg = tmp / "deauville-genkit-config.xml"
        cfg.write_text(f'<config><entry name="map_base_path" value="{config_map_base}"/></config>\n')

        # Stubs
        for name, body in {
            "modprobe": "#!/bin/sh\nexit 0\n",
            "pidof": f'#!/bin/sh\n[ "$1" = "{running_proc}" ] && echo 123 && exit 0\nexit 1\n',
            "sha256sum": (
                "#!/bin/sh\nexec python3 -c '\n"
                "import hashlib, sys, os\n"
                "args = sys.argv[1:]\n"
                "if args and args[0] == \"-c\":\n"
                "    for line in open(args[1]):\n"
                "        line = line.strip()\n"
                "        if not line: continue\n"
                "        want, path = line.split(None, 1)\n"
                "        if not os.path.isfile(path): sys.exit(1)\n"
                "        got = hashlib.sha256(open(path,\"rb\").read()).hexdigest()\n"
                "        if got != want: sys.exit(1)\n"
                "    sys.exit(0)\n"
                "for p in args:\n"
                "    print(hashlib.sha256(open(p,\"rb\").read()).hexdigest() + \"  \" + p)\n"
                "' \"$@\"\n"
            ),
            "mount": (
                f'#!/bin/sh\n'
                f'echo "mount $*" >> "{log}"\n'
                f'if [ "$1" = "-t" ]; then\n'
                f'  echo "$5 $6 ext4 {share_opts} 0 0" >> "{mounts}"\n'
                f'elif [ "$1" = "--bind" ]; then\n'
                f'  echo "/dev/sdb $3 ext4 rw 0 0" >> "{mounts}"\n'
                f'elif [ "$1" = "-o" ] && [ "$2" = "remount,bind,ro" ]; then\n'
                f'  grep -v " $3 " "{mounts}" > "{mounts}.tmp" || true\n'
                f'  echo "/dev/sdb $3 ext4 {bind_opts} 0 0" >> "{mounts}.tmp"\n'
                f'  mv "{mounts}.tmp" "{mounts}"\n'
                f'fi\nexit 0\n'
            ),
            "umount": f'#!/bin/sh\necho "umount $*" >> "{log}"\nexit 0\n',
        }.items():
            p = bindir / name
            p.write_text(body)
            p.chmod(0o755)

        # Pre-seed a fake ext4 image node check by wrapping resolve_device via PATH isn't
        # enough because [ -b "$_dev" ] checks a real block device. Source-test via a
        # tiny wrapper that overrides resolve_device for offline execution.
        wrapper = tmp / "run-helper.sh"
        helper_src = HELPER.read_text()
        helper_src = helper_src.replace(
            'resolve_device() {',
            'resolve_device() { DEV_PATH=/bin/sh; return 0; }\n_orig_resolve_device() {'
        ).replace(
            '[ -b "$DEV_PATH" ]',
            '[ -e "$DEV_PATH" ]'
        ).replace(
            '[ ! -b "$DEV_PATH" ]',
            '[ ! -e "$DEV_PATH" ]'
        )
        wrapper.write_text(helper_src)
        env = dict(
            os.environ,
            PATH=f"{bindir}:{os.environ['PATH']}",
            NAC_NAV_MAP_SHARE=str(share),
            NAC_NAV_MAP_TARGET=str(tmp / "media/nav/map"),
            NAC_NAV_MAP_MOUNTS=str(mounts),
            NAC_NAV_MAP_CONFIG_STOCK=str(cfg),
            NAC_NAV_MAP_CONFIG_LIVE=str(tmp / "nonexistent-live.xml"),
            NAC_NAV_MAP_WAIT="1",
        )
        return wrapper, env, log

    def test_happy_path_mounts_ro_noload_and_binds_ro(self):
        with tempfile.TemporaryDirectory() as t:
            wrapper, env, log = self._setup(Path(t))
            res = subprocess.run(["sh", str(wrapper)], env=env,
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("NAC_OWNER_MAP_READY target=", res.stdout)
            self.assertIn("NAC_OWNER_MAP_DIAG nks=absent root=", res.stdout)
            self.assertIn("ro=1", res.stdout)
            calls = log.read_text()
            self.assertIn("mount -t ext4 -o ro,noload ", calls)
            self.assertIn("mount --bind ", calls)
            self.assertIn("mount -o remount,bind,ro ", calls)

    def test_accepts_tomtom_data_subdir_root_nds(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            wrapper, env, _ = self._setup(tmp, with_root=False)
            map_dir = tmp / "mnt/owner-nav/map"
            (map_dir / "DATA/ROOT.NDS").write_bytes(b"ZV-zlib\x00" + b"d" * 1024)
            manifest = tmp / "mnt/owner-nav/owner-map-sentinel.sha256"
            h = sha256_file(map_dir / "DATA/ROOT.NDS")
            manifest.write_text(f"{h}  ./map/DATA/ROOT.NDS\n")
            res = subprocess.run(["sh", str(wrapper)], env=env,
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("NAC_OWNER_MAP_READY target=", res.stdout)
            self.assertIn(f"NAC_OWNER_MAP_DIAG nks=absent root={map_dir}/DATA/ROOT.NDS", res.stdout)

    def test_nav_hook_accepts_data_subdir_root_nds(self):
        hook = REPO / "emulator-rt/guest/stock-overlay/scripts/mocks/40-nav-internet.sh"
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            nav_map = tmp / "map"
            (nav_map / "DATA").mkdir(parents=True)
            (nav_map / "DATA/ROOT.NDS").write_bytes(b"root")
            env = dict(
                os.environ,
                NAC_MOCK_NAV_NET_WORKER="0",
                NAC_MOCK_NAV_DATA=str(tmp / "navengine"),
                NAC_MOCK_NAV_DATA_SRC=str(tmp / "no-src"),
                NAC_MOCK_NAV_RUN_DIR=str(tmp / "run-navkit"),
                NAC_MOCK_NAV_MAP=str(nav_map),
                NAC_MOCK_NAV_ETC_SRC=str(tmp / "no-etc"),
                NAC_MOCK_W4_DIR=str(tmp / "w4"),
                NAC_MOCK_W4_LOG=str(tmp / "w4.log"),
            )
            res = subprocess.run(
                ["sh", "-c", f'. "{hook}"; nac_mock_w4_stage_nav_data'],
                env=env, capture_output=True, text=True, check=True,
            )
            self.assertIn(f"NAC_MOCK_NAV_MAP=present dir={nav_map}", res.stdout)

    def test_refuses_invalid_states(self):
        cases = [
            ("media_not_tmpfs", {"media_fs": "ext4"}),
            ("nav_already_mounted", {"nav_mounted": True}),
            ("nav_already_running", {"running_proc": "NavKitApp"}),
            ("invalid_map_base", {"config_map_base": "/tmp/wrong"}),
            ("share_not_read_only", {"share_opts": "rw,relatime"}),
            ("placeholder_container", {"with_psa": True, "psa_data": placeholder_bytes()}),
            ("missing_container", {"with_product": False}),
            ("hash_mismatch", {"bad_manifest": True}),
            ("bind_not_read_only", {"bind_opts": "rw,relatime"}),
        ]
        for expected, kwargs in cases:
            with self.subTest(expected=expected):
                with tempfile.TemporaryDirectory() as t:
                    wrapper, env, _ = self._setup(Path(t), **kwargs)
                    res = subprocess.run(["sh", str(wrapper)], env=env,
                                         capture_output=True, text=True)
                    self.assertNotEqual(res.returncode, 0, expected)
                    self.assertIn(f"NAC_OWNER_MAP_REFUSED reason={expected}",
                                  res.stdout + res.stderr)


class NavHolderBindTests(unittest.TestCase):
    """Offline checks for the minimal NavKitApp holder-bind + FDWatcher shim."""

    SRC = REPO / "emulator-rt/guest-src/nac_nav_holder_bind.c"
    BUILD = REPO / "emulator-rt/guest-src/build_nav_holder_bind.sh"

    def test_print_config_nav_holder_bind_default_and_override(self):
        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--print-config"],
            cwd=str(REPO), env=base_env(), capture_output=True, text=True, check=True)
        self.assertEqual("0", field(res.stdout, "nav_holder_bind"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless",
             "--nav-map", "/abs/owner.ext4", "--print-config"],
            cwd=str(REPO), env=base_env(), capture_output=True, text=True, check=True)
        self.assertEqual("1", field(res.stdout, "nav_holder_bind"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless",
             "--nav-map", "/abs/owner.ext4", "--print-config"],
            cwd=str(REPO), env=base_env(NAC_STOCK_NAV_HOLDER_BIND="0"),
            capture_output=True, text=True, check=True)
        self.assertEqual("0", field(res.stdout, "nav_holder_bind"))

        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--print-config"],
            cwd=str(REPO), env=base_env(NAC_STOCK_NAV_HOLDER_BIND="bad"),
            capture_output=True, text=True)
        self.assertEqual(res.returncode, 2)
        self.assertIn("NAC_STOCK_NAV_HOLDER_BIND must be 0 or 1", res.stderr)

    def test_source_is_minimal_no_text_writes_and_scoped_to_navkit(self):
        subprocess.run(["sh", "-n", str(self.BUILD)], check=True)
        src = self.SRC.read_text()
        code = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
        self.assertNotIn("mprotect", code)
        self.assertIn('if (!streq(comm, "NavKitApp")) return;', src)
        self.assertIn('if (!streq(on, "1")) return;', src)
        self.assertIn("FDWATCH_INIT 0x381ac2d8UL", src)
        self.assertIn("FDWATCH_SLOT 0x3ab6997cUL", src)
        self.assertIn("NAVKIT_SET_VA           0x37c74a50UL", src)
        self.assertIn("FX_MUTEX   0x38", src)

    def test_pinned_opcodes_match_shipped_libnavkit_and_build_succeeds(self):
        assets = Path(os.environ.get("NAC_ASSETS") or (Path.home() / "Documents/peugeot"))
        libnavkit = assets / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/navkit/libNavKit.NDS.so"
        zig = assets / "tools/zig/zig"
        if not libnavkit.is_file():
            self.skipTest(f"libNavKit.NDS.so absent at {libnavkit}")
        data = libnavkit.read_bytes()
        base = 0x37970000
        def rd(va: int) -> int:
            return struct.unpack_from("<I", data, va - base)[0]
        pins = [
            (0x381ac2d8, 0xe92d4038), (0x381ac2e4, 0xe5904010),
            (0x381ac2f0, 0xe3a00f4e), (0x381ac300, 0xebffff2e),
            (0x381ac30c, 0xe5845010), (0x381ac334, 0xeafffb9e),
            (0x381ac344, 0x3ab6997c - 0x10 - 0x381ac2e8),
            (0x381ac348, 0x3ab6997c - 0x10 - 0x381ac310),
            (0x381ab33c, 0x3ab6997c - 0x10 - 0x381ab2f4),
            (0x381ab250, 0xe2800018), (0x381ab258, 0xeb023bb7),
            (0x3823a150, 0xe2806038), (0x3823a164, 0xebe5c396),
            (0x37c74a48, 0xe5900004), (0x37c74a4c, 0xe12fff1e),
            (0x37c74a50, 0xe5801004), (0x37c74a54, 0xe12fff1e),
            (0x37c7cab4, 0xe92d4038),
            (0x38f8b2a8, 0xe5845040), (0x38f8b2c8, 0xe5843038),
            (0x38f8b2cc, 0xe595e000),
            (0x3822740c, 0xe3a00000), (0x38227410, 0xe12fff1e),
            (0x38227414, 0xe3e00000), (0x38227418, 0xe12fff1e),
        ]
        for va, exp in pins:
            self.assertEqual(rd(va), exp, f"opcode mismatch at {va:#x}")
        if not zig.is_file():
            self.skipTest(f"zig absent at {zig}")
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "libNacNavHolderBind.so"
            env = dict(os.environ)
            env["NAC_ASSETS"] = str(assets)
            env["NAC_NAV_HOLDER_OUT"] = str(out)
            res = subprocess.run(["sh", str(self.BUILD)], env=env,
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("NAC_NAV_HOLDER_BUILD ", res.stdout)
            self.assertTrue(out.is_file())
            self.assertEqual(out.stat().st_mode & 0o111, 0o111)


if __name__ == "__main__":
    unittest.main()
