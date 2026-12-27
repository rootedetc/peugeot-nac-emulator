"""Offline tests for combined USB storage LUNs and usb-audio bus placement.

No QEMU boot: launcher argv is assembled with NAC_NATIVE_PRINT_ARGV=1, guest
LUN discovery is driven through the documented path seams, and --prepare-only
uses the owner asset tree when NAC_ASSETS is set.
"""
from __future__ import annotations

import os
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LAUNCHER = REPO / "run-native-qemu.sh"
AUDIO = REPO / "emulator-rt/guest/stock-overlay/native-audio/nac-native-audio.sh"
JUKEBOX = REPO / "emulator-rt/guest/assets/media-jukebox"
OWNER_ASSETS = Path(os.environ.get("NAC_ASSETS", "")) if os.environ.get("NAC_ASSETS") else Path("/path/to/nac-assets")


def base_env(**extra):
    env = {
        k: v for k, v in os.environ.items()
        if not k.startswith(("NAC_STOCK_", "NAC_NAV_MAP_", "NAC_QEMU_GATE_",
                             "NAC_AUDIO_", "NAC_NATIVE_"))
    }
    env["NAC_QEMU_GATE_HELD"] = "1"
    env.update(extra)
    return env


def make_fake_assets(root: Path) -> tuple[Path, Path]:
    img = root / "firmware/w4-44.07.33.32/emulator/images"
    img.mkdir(parents=True)
    (img / "zImage").write_bytes(b"z")
    (img / "rootfs-sd.img").write_bytes(b"r")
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


def make_sqlite(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(str(path))
    try:
        con.execute('CREATE TABLE "versionTable" (versionId, creationDateTime)')
        con.execute('INSERT INTO "versionTable" VALUES (1, "x")')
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


def make_fat32_magic_file(path: Path, size: int = 2048) -> Path:
    buf = bytearray(size)
    buf[82:87] = b"FAT32"
    buf[510:512] = b"\x55\xaa"
    path.write_bytes(bytes(buf))
    return path


def argv_from(stdout: str) -> list[str]:
    return [ln.removeprefix("NAC_NATIVE_ARGV ")
            for ln in stdout.splitlines()
            if ln.startswith("NAC_NATIVE_ARGV ")]


def fake_persist_hook(tmp: Path, persist_img: Path) -> Path:
    persist_img.write_bytes(b"\x00" * 4096)
    hook = tmp / "fake-persist-hook.sh"
    hook.write_text(
        f'vuc_cpio=""\n'
        f'vuc_qemu_args="-drive file={persist_img},if=none,id=nacvucpersist,'
        f'format=raw,snapshot=on -device usb-storage,drive=nacvucpersist,bus=usb-bus.1"\n'
    )
    return hook


@unittest.skipUnless(shutil.which("dtc") and shutil.which("cpio") and shutil.which("gzip"),
                     "dtc/cpio/gzip required for launcher argv tests")
class UsbMultilunArgvTests(unittest.TestCase):
    def _run(self, tmp: Path, extra_args=(), extra_env=None, *,
             persist=False, usb_mp3=False, nav_map=False, audio_live=False):
        assets, qemu = make_fake_assets(tmp / "assets")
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
            NAC_MP3_DECODER=str(LAUNCHER),
            NAC_AUDIO_USB_PROBE="1",
        )
        if persist:
            hook = fake_persist_hook(tmp, tmp / "mnt-wt.img")
            env["NAC_STOCK_VUC_PERSIST"] = "1"
            env["NAC_STOCK_VUC_HOOK"] = str(hook)
        else:
            env["NAC_STOCK_VUC_PERSIST"] = "0"
        args = ["sh", str(LAUNCHER), "--stock-os", "--headless"]
        if usb_mp3:
            mp3 = tmp / "tone.mp3"
            mp3.write_bytes(b"\xff\xfb\x90\x00" + b"\x00" * 512)
            args += ["--usb-mp3", str(mp3)]
        if nav_map:
            owner_dir = tmp / "owner"
            make_sqlite(owner_dir / "map/ROOT.NDS")
            make_sqlite(owner_dir / "map/DATA/0001/PRODUCT.NDS")
            image = make_ext4_magic_file(tmp / "owner.ext4")
            env["NAC_NAV_MAP_DIR"] = str(owner_dir)
            env["NAC_DEBUGFS"] = str(tmp / "no-such-debugfs")
            args += ["--nav-map", str(image)]
        if audio_live:
            args += ["--audio-live"]
        args += list(extra_args)
        if extra_env:
            env.update(extra_env)
        res = subprocess.run(args, cwd=str(REPO), env=env,
                             capture_output=True, text=True)
        return res, argv_from(res.stdout)

    def test_single_usb_mp3_keeps_usb_storage_on_bus0(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(Path(t), usb_mp3=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-storage,")), 1)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-bot,")), 0)
            self.assertIn("usb-storage,drive=nacjukebox,bus=usb-bus.0", argv)
            self.assertFalse(any("nacvucpersist" in a for a in argv))

    def test_persist_plus_usb_mp3_uses_two_unique_luns(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(Path(t), persist=True, usb_mp3=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("mode=usb-bot-multilun", res.stderr)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-storage,")), 0)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-bot,")), 1)
            self.assertIn("usb-bot,id=nacusbstorage,bus=usb-bus.0", argv)
            self.assertIn(
                "scsi-hd,drive=nacjukebox,id=nacjukebox-hd,bus=nacusbstorage.0,scsi-id=0,lun=0",
                argv)
            self.assertIn(
                "scsi-hd,drive=nacvucpersist,id=nacvucpersist-hd,bus=nacusbstorage.0,scsi-id=0,lun=1",
                argv)
            self.assertTrue(any("id=nacjukebox,format=raw,snapshot=on" in a for a in argv))
            self.assertTrue(any("id=nacvucpersist,format=raw,snapshot=on" in a for a in argv))
            bot_idx = next(i for i, a in enumerate(argv) if a.startswith("usb-bot,"))
            hd_idxs = [i for i, a in enumerate(argv) if a.startswith("scsi-hd,")]
            self.assertTrue(all(bot_idx < i for i in hd_idxs))
            self.assertNotIn("usb-storage,drive=nacvucpersist,bus=usb-bus.1", argv)

    def test_persist_plus_nav_map_plus_usb_mp3_uses_three_unique_luns(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(Path(t), persist=True, usb_mp3=True, nav_map=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-storage,")), 0)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-bot,")), 1)
            self.assertIn(
                "scsi-hd,drive=nacjukebox,id=nacjukebox-hd,bus=nacusbstorage.0,scsi-id=0,lun=0",
                argv)
            self.assertIn(
                "scsi-hd,drive=nacvucpersist,id=nacvucpersist-hd,bus=nacusbstorage.0,scsi-id=0,lun=1",
                argv)
            self.assertIn(
                "scsi-hd,drive=nac-owner-map,id=nac-owner-map-hd,bus=nacusbstorage.0,scsi-id=0,lun=2",
                argv)
            self.assertTrue(any("id=nac-owner-map,format=raw,readonly=on" in a for a in argv))

    def test_usb_mp3_plus_audio_live_places_usb_audio_on_bus1(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(Path(t), usb_mp3=True, audio_live=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("usb-storage,drive=nacjukebox,bus=usb-bus.0", argv)
            self.assertTrue(any(a.startswith("usb-audio,") and "bus=usb-bus.1" in a
                                for a in argv), argv)
            self.assertIn("bus=usb-bus.1 reason=usb-bus.0-holds-storage", res.stderr)

    def test_persist_usb_mp3_audio_live_keeps_multilun_and_audio_on_bus1(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(Path(t), persist=True, usb_mp3=True, audio_live=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(sum(1 for a in argv if a.startswith("usb-bot,")), 1)
            self.assertTrue(any(a.startswith("usb-audio,") and "bus=usb-bus.1" in a
                                for a in argv), argv)
            self.assertFalse(any("usb-storage,drive=nacvucpersist" in a for a in argv))

    def test_explicit_audio_bus0_with_usb_mp3_fails_closed(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(
                Path(t), usb_mp3=True, audio_live=True,
                extra_env={"NAC_AUDIO_USB_BUS": "usb-bus.0"})
            self.assertEqual(res.returncode, 2)
            self.assertEqual(argv, [])
            self.assertIn("NAC_AUDIO_USB_BUS=usb-bus.0 conflicts", res.stderr)

    def test_explicit_audio_bus1_with_solo_persist_fails_closed(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(
                Path(t), persist=True, audio_live=True,
                extra_env={"NAC_AUDIO_USB_BUS": "usb-bus.1"})
            self.assertEqual(res.returncode, 2)
            self.assertEqual(argv, [])
            self.assertIn("NAC_AUDIO_USB_BUS=usb-bus.1 conflicts", res.stderr)

    def test_solo_persist_keeps_audio_on_bus0_and_persist_on_bus1(self):
        with tempfile.TemporaryDirectory() as t:
            res, argv = self._run(Path(t), persist=True, audio_live=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("usb-storage,drive=nacvucpersist,bus=usb-bus.1", argv)
            self.assertTrue(any(a.startswith("usb-audio,") and "bus=usb-bus.0" in a
                                for a in argv), argv)


class GuestVfatLunDiscoveryTests(unittest.TestCase):
    def _fixture(self, tmp: Path, order=("sda", "sdb", "sdc")):
        sys_block = tmp / "sys"
        dev_root = tmp / "dev"
        proc = tmp / "proc"
        media = tmp / "media"
        for path in (sys_block, dev_root, proc, media):
            path.mkdir()
        (proc / "mounts").write_text("")
        images = {
            "sda": make_ext4_magic_file(tmp / "persist.img", label="persist"),
            "sdb": make_ext4_magic_file(tmp / "nav.img", label="NAC_OWNER_NAV"),
            "sdc": make_fat32_magic_file(tmp / "mp3.img"),
        }
        # Allow any letter assignment so discovery is independent of LUN order.
        assigned = dict(zip(order, ("persist", "nav", "mp3")))
        sources = {
            "persist": images["sda"],
            "nav": images["sdb"],
            "mp3": images["sdc"],
        }
        for letter, kind in assigned.items():
            (sys_block / letter).mkdir()
            target = dev_root / letter
            target.write_bytes(sources[kind].read_bytes())
        return sys_block, dev_root, proc, media, assigned

    def _pick(self, tmp: Path, order):
        sys_block, dev_root, proc, media, assigned = self._fixture(tmp, order)
        src = AUDIO.read_text()
        start = src.index("device_is_ext4() {")
        end = src.index("\njukebox_mms_owned()")
        script = (
            f'proc_root="{proc}"\n'
            f'sys_block="{sys_block}"\n'
            f'dev_root="{dev_root}"\n'
            f'media_root="{media}"\n'
            + src[start:end]
            + "\npick_vfat_lun\n"
        )
        res = subprocess.run(["sh", "-c", script], capture_output=True, text=True)
        return res, assigned, dev_root

    def test_picks_vfat_when_sda_persist_sdb_nav(self):
        with tempfile.TemporaryDirectory() as t:
            res, assigned, dev_root = self._pick(Path(t), ("sda", "sdb", "sdc"))
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.strip(), str(dev_root / "sdc"))
            self.assertEqual(assigned["sdc"], "mp3")

    def test_picks_vfat_regardless_of_lun_letter_order(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            sys_block = tmp / "sys"
            dev_root = tmp / "dev"
            proc = tmp / "proc"
            media = tmp / "media"
            for path in (sys_block, dev_root, proc, media):
                path.mkdir()
            (proc / "mounts").write_text("")
            layout = {"sda": "mp3", "sdb": "persist", "sdc": "nav"}
            blobs = {
                "persist": make_ext4_magic_file(tmp / "persist.img", "persist").read_bytes(),
                "nav": make_ext4_magic_file(tmp / "nav.img", "NAC_OWNER_NAV").read_bytes(),
                "mp3": make_fat32_magic_file(tmp / "mp3.img").read_bytes(),
            }
            for letter, kind in layout.items():
                (sys_block / letter).mkdir()
                (dev_root / letter).write_bytes(blobs[kind])
            src = AUDIO.read_text()
            script = (
                f'proc_root="{proc}"\n'
                f'sys_block="{sys_block}"\n'
                f'dev_root="{dev_root}"\n'
                f'media_root="{media}"\n'
                + src[src.index("device_is_ext4() {"):src.index("\njukebox_mms_owned()")]
                + "\npick_vfat_lun\n"
            )
            res = subprocess.run(["sh", "-c", script], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.strip(), str(dev_root / "sda"))

    def test_device_is_vfat_rejects_ext4_and_accepts_fat32(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            ext4 = make_ext4_magic_file(tmp / "ext4.img", "persist")
            fat = make_fat32_magic_file(tmp / "fat.img")
            src = AUDIO.read_text()
            fn = src[src.index("device_is_ext4() {"):src.index("\ndevice_mounted_non_media() {")]
            script = (
                fn
                + f'\ndevice_is_vfat "{fat}" && echo FAT_YES || echo FAT_NO\n'
                + f'device_is_vfat "{ext4}" && echo EXT4_FAT || echo EXT4_NOT_FAT\n'
                + f'device_is_ext4 "{ext4}" && echo EXT4_YES || echo EXT4_NO\n'
            )
            res = subprocess.run(["sh", "-c", script], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(res.stdout.splitlines(),
                             ["FAT_YES", "EXT4_NOT_FAT", "EXT4_YES"])


@unittest.skipUnless(
    OWNER_ASSETS.is_dir() and (OWNER_ASSETS / "firmware/w4-44.07.33.32/emulator/images/zImage").is_file(),
    "owner NAC_ASSETS tree required")
class PrepareOnlyOwnerAssetsTests(unittest.TestCase):
    def _prepare(self, extra_args, extra_env=None):
        env = base_env(
            NAC_ASSETS=str(OWNER_ASSETS),
            NAC_QEMU_GATE_HELD="1",
        )
        if extra_env:
            env.update(extra_env)
        args = ["sh", str(LAUNCHER), "--stock-os", "--headless", "--prepare-only",
                *extra_args]
        return subprocess.run(args, cwd=str(REPO), env=env,
                              capture_output=True, text=True, timeout=180)

    def test_prepare_only_single_usb_mp3(self):
        if not JUKEBOX.is_dir():
            self.skipTest("media-jukebox fixture absent")
        res = self._prepare(["--usb-mp3", str(JUKEBOX)],
                            extra_env={"NAC_STOCK_VUC_PERSIST": "0"})
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NAC_NATIVE_USB_MP3", res.stdout + res.stderr)

    def test_prepare_only_persist_plus_usb_mp3(self):
        if not JUKEBOX.is_dir():
            self.skipTest("media-jukebox fixture absent")
        res = self._prepare(["--usb-mp3", str(JUKEBOX)])
        self.assertEqual(res.returncode, 0, res.stderr)
        combined = res.stdout + res.stderr
        self.assertIn("NAC_NATIVE_USB_MP3", combined)
        self.assertIn("NAC_STOCK_VUC_PERSIST", combined)
        self.assertNotIn("usb-mp3-usb-storage-port-conflict", combined)

    def test_prepare_only_usb_mp3_plus_audio_live(self):
        if not JUKEBOX.is_dir():
            self.skipTest("media-jukebox fixture absent")
        res = self._prepare(["--usb-mp3", str(JUKEBOX), "--audio-live"],
                            extra_env={"NAC_STOCK_VUC_PERSIST": "0"})
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("bus=usb-bus.1", res.stderr)
        self.assertIn("NAC_NATIVE_AUDIO_USB", res.stderr)

    def test_prepare_only_persist_nav_map_usb_mp3(self):
        if not JUKEBOX.is_dir():
            self.skipTest("media-jukebox fixture absent")
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            owner_dir = tmp / "owner"
            make_sqlite(owner_dir / "map/ROOT.NDS")
            make_sqlite(owner_dir / "map/DATA/0001/PRODUCT.NDS")
            image = make_ext4_magic_file(tmp / "owner.ext4")
            res = self._prepare(
                ["--usb-mp3", str(JUKEBOX), "--nav-map", str(image)],
                extra_env={"NAC_NAV_MAP_DIR": str(owner_dir),
                           "NAC_DEBUGFS": str(tmp / "no-such-debugfs")})
            self.assertEqual(res.returncode, 0, res.stderr)
            combined = res.stdout + res.stderr
            self.assertIn("NAC_NAV_MAP_OVERLAY", combined)
            self.assertIn("NAC_NATIVE_USB_MP3", combined)


if __name__ == "__main__":
    unittest.main()
