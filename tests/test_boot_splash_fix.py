"""Host replays of the headed splash, without QEMU or guest assets."""
from pathlib import Path
import subprocess
import tempfile
import time
import unittest


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "emulator-rt/guest-src/nac_boot_splash.c"
UNIT = ROOT / "emulator-rt/guest/stock-overlay/boot-splash/nac-boot-splash.service"
WIDTH, HEIGHT = 640, 240
PAGE = WIDTH * HEIGHT * 4


class SplashFix(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.binary = Path(tmp.name) / "splash"
        subprocess.run(["cc", "-Wall", "-Wextra", "-O2", SRC, "-o", cls.binary],
                       check=True)

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.fb = base / "fb"
        self.fb.write_bytes(bytes(PAGE))
        self.ws = base / "wayland"
        self.log = base / "stdout"
        self.ms = base / "milestones"
        self.ms.mkdir()
        self.kmsg = base / "kmsg"
        self.kmsg.touch()

    def start(self, *args):
        with self.log.open("w") as log:
            self.proc = subprocess.Popen([
                self.binary, "--fb", self.fb, "--width", str(WIDTH),
                "--height", str(HEIGHT), "--wait-hmi-frame", "--no-proc",
                "--wayland-socket", self.ws, "--milestones", self.ms,
                "--kmsg", self.kmsg, "--interval-ms", "50",
                "--estimate-seconds", "100000", "--timeout", "12", *args,
            ], stdout=log)
        self.addCleanup(self.stop)
        self.wait_for(lambda: "LINE row=0" in self.log.read_text())

    def stop(self):
        if self.proc.poll() is None:
            self.proc.terminate()
            self.proc.wait(timeout=3)

    def wait_for(self, check, timeout=2):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            if check():
                return
            time.sleep(.01)
        self.fail(self.log.read_text()[-1500:])

    def paint(self, offset, data):
        with self.fb.open("r+b") as fb:
            fb.seek(offset)
            fb.write(data)

    def test_partial_black_wipe_repairs_glyph_even_with_bar_intact(self):
        self.start()
        original = self.fb.read_bytes()
        offset = next(i for i, b in enumerate(original) if b)
        self.paint(offset, bytes(80))
        self.wait_for(lambda: self.fb.read_bytes() == original)

    def test_transient_overlay_does_not_turn_old_text_into_hmi(self):
        self.kmsg.write_text("".join(f"6,{i},0,-;kernel record {i}\n" for i in range(32)))
        self.start()
        self.wait_for(lambda: "kernel record 31" in self.log.read_text())
        # A single scanline must be seen on both odd and even polls.
        self.paint(0, b"\x01\x02\x03\xff" * 100)
        self.wait_for(lambda: "hold=1" in self.log.read_text())
        self.ws.touch()
        self.wait_for(lambda: "WAYLAND state=ready" in self.log.read_text())
        self.paint(0, bytes(400))
        self.wait_for(lambda: "text=Wayland compositor ready" in self.log.read_text())
        time.sleep(.35)
        self.assertIsNone(self.proc.poll())
        self.paint(0, b"\x11\x22\x33\xff" * 100)
        self.assertEqual(self.proc.wait(timeout=3), 0)
        self.assertIn("EXIT reason=hmi-frame", self.log.read_text())
        self.assertEqual(self.fb.read_bytes()[:400], b"\x11\x22\x33\xff" * 100)

    def test_long_record_quiet_ticker_and_late_milestone(self):
        self.kmsg.write_text("6,1,0,-;" + "x" * 1500 + "\n6,2,0,-;NAC_BOOT_SPLASH echo\n"
                             "6,3,0,-;spi_imx 2010000.ecspi: imx6 optimized irq\n")
        self.ws.touch()
        self.start()
        self.wait_for(lambda: "optimized irq" in self.log.read_text())
        before = self.fb.read_bytes()
        self.wait_for(lambda: "Waiting for first NAC HMI frame" in self.log.read_text(), 5)
        self.assertNotEqual(before, self.fb.read_bytes())
        (self.ms / "75-broker").touch()
        self.wait_for(lambda: "text=broker" in self.log.read_text())
        self.assertNotIn("NAC_BOOT_SPLASH echo", self.log.read_text())
        self.assertEqual(self.log.read_text().count("kind=raw"), 3)

    def test_console_and_cache_inputs(self):
        unit = UNIT.read_text().splitlines()
        for setting in ("StandardOutput=tty", "StandardError=tty", "TTYPath=/dev/console"):
            self.assertIn(setting, unit)
        block = (ROOT / "run-native-qemu.sh").read_text().split("--name boot-splash", 1)[1]
        block = block.split("-- sh", 1)[0]
        for name in ("build_nac_boot_splash.sh", SRC.name, "nac_menu_font.h"):
            self.assertIn("--key-file emulator-rt/guest-src/" + name, block)
