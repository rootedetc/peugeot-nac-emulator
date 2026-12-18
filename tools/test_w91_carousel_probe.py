#!/usr/bin/env python3
"""Unit tests for tools/w91_carousel_probe.py helpers."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w91_carousel_probe as probe


def _make_blank(path: Path) -> Path:
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    im.save(path)
    return path


def _make_loading(path: Path) -> Path:
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    draw = ImageDraw.Draw(im)
    draw.rectangle((465, 65, 1455, 655), outline=(20, 120, 210), width=3)
    draw.rectangle((630, 85, 860, 120), fill=(40, 140, 220))
    im.save(path)
    return path


def _make_carousel(path: Path) -> Path:
    im = Image.new("RGB", (1920, 720), (0, 0, 0))
    draw = ImageDraw.Draw(im)
    for x in (565, 1355):
        for y in (120, 360, 600):
            draw.rectangle((x - 60, y - 40, x + 60, y + 40), fill=(220, 220, 220))
    im.save(path)
    return path


def _make_foreground(path: Path, accent=(60, 140, 200)) -> Path:
    im = Image.new("RGB", (1920, 720), (10, 20, 30))
    draw = ImageDraw.Draw(im)
    # Paint a rich foreground panel in the center without matching carousel 6-tile white boxes
    draw.rectangle((500, 160, 1420, 560), fill=accent)
    im.save(path)
    return path


class _FakeQmp:
    def __init__(self, frames: list[Path]):
        self._frames = frames
        self._idx = 0

    def screendump(self, ppm: Path) -> dict:
        src = self._frames[min(self._idx, len(self._frames) - 1)]
        self._idx += 1
        with Image.open(src) as im:
            im.save(ppm)
        return {"return": {}}


class TestW91CarouselProbe(unittest.TestCase):
    def test_is_foreground_frame_distinguishes_states(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            loading = _make_loading(d / "loading.png")
            blank = _make_blank(d / "blank.png")
            carousel = _make_carousel(d / "carousel.png")
            fg = _make_foreground(d / "fg.png")

            self.assertTrue(probe.has_six_carousel_tiles(carousel))
            self.assertFalse(probe.has_six_carousel_tiles(fg))

            ok_loading, _ = probe.is_foreground_frame(loading, loading, carousel)
            self.assertFalse(ok_loading)

            ok_blank, _ = probe.is_foreground_frame(blank, loading, carousel)
            self.assertFalse(ok_blank)

            ok_carousel, _ = probe.is_foreground_frame(carousel, loading, carousel)
            self.assertFalse(ok_carousel)

            ok_fg, m = probe.is_foreground_frame(fg, loading, carousel)
            self.assertTrue(ok_fg)
            self.assertGreater(m["diff_vs_before"], 25000)
            self.assertGreater(m["diff_vs_carousel"], 20000)
            self.assertGreater(m["center_bright"], 15000)

    def test_poll_for_carousel_succeeds(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            blank = _make_blank(d / "blank.png")
            carousel = _make_carousel(d / "carousel.png")
            qmp = _FakeQmp([blank, carousel])
            ok, _ = probe.poll_for_carousel(qmp, d / "out.png", timeout_s=2.0, interval_s=0.01)
            self.assertTrue(ok)

    def test_poll_for_foreground_waits_for_settled_frame(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            loading = _make_loading(d / "loading.png")
            carousel = _make_carousel(d / "carousel.png")
            fg = _make_foreground(d / "fg.png")
            qmp = _FakeQmp([loading, fg, fg])
            # diff_pixels/center_bright_pixels walk 1.38M pixels in Python, so
            # each fake poll costs ~1.5 s on a loaded host. The budget only
            # bounds a hung poll; it is not a timing assertion.
            info = probe.poll_for_foreground(
                qmp,
                d / "fg-out.png",
                loading,
                carousel,
                timeout_s=30.0,
                interval_s=0.01,
            )
            self.assertTrue(info["settled"])
            self.assertEqual(info["diff_vs_prev"], 0)
            self.assertTrue((d / "fg-out.png").exists())

    def test_count_trace_events(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            trace.write_text(
                "begin seq=1 fd=21\n"
                "carousel event=show_call homes=0 cpu=1\n"
                "carousel event=return_path homes=0 cpu=3\n"
                "begin seq=2 fd=21\n"
                "carousel event=show_call homes=0 cpu=0\n"
                "carousel event=return_path homes=0 cpu=0\n"
            )
            ev = probe.count_trace_events(trace, 2)
            self.assertTrue(ev["begin_seq"])
            self.assertEqual(ev["carousel_show_calls"], 2)
            self.assertEqual(ev["carousel_return_paths"], 2)

    def test_registration_state_reports_numeric_prefix(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            trace.write_text(
                "carousel event=registration homes=0 cpu=0\n"
                "reg 1 1 request\n"
                "reg 2 1 deferred\n"
                "reg 3 2 request\n"
                "reg 4 2 deferred\n"
                "reg 5 0 available\n"
                "reg 6 1 replay\n"
                "reg 7 1 provider\n"
                "reg 8 1 outbound\n"
                "reg 9 2 replay\n"
                "reg 10 2 provider\n"
                "reg 11 2 outbound\n"
                "reg 12 0 home1\n"
            )
            state = probe.registration_state(trace)
            self.assertEqual(state["coverage"], "complete")
            self.assertEqual(state["request"], [1, 2])
            self.assertEqual(state["outbound"], [1, 2])
            self.assertEqual(state["broker"], [])
            self.assertEqual(state["appended"], [])

            self.assertEqual(probe.registration_state(Path(td) / "missing").get("coverage"),
                             "none")
            trace.write_text(trace.read_text() + "reg-gap\n")
            self.assertEqual(probe.registration_state(trace)["coverage"], "gap")

    def test_wait_for_registration_returns_on_outbound(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            trace.write_text(
                "reg 1 1 request\nreg 2 1 deferred\n"
                "reg 3 2 request\nreg 4 2 deferred\n"
                "reg 5 1 outbound\nreg 6 2 outbound\n"
            )
            state = probe.wait_for_registration(trace, timeout_s=2.0, interval_s=0.01)
            self.assertEqual(state["coverage"], "complete")
            self.assertEqual(state["outbound"], [1, 2])
            self.assertIn("waited_s", state)

    def test_gate_slot_accepts_any_held_slot(self):
        self.assertEqual(probe.gate_slot({"NAC_QEMU_GATE_HELD": "1",
                                          "NAC_QEMU_SLOT": "2"}), "2")
        for env in ({}, {"NAC_QEMU_GATE_HELD": "1"},
                    {"NAC_QEMU_GATE_HELD": "1", "NAC_QEMU_SLOT": "x"},
                    {"NAC_QEMU_GATE_HELD": "1", "NAC_QEMU_SLOT": "0"},
                    {"NAC_QEMU_GATE_HELD": "0", "NAC_QEMU_SLOT": "1"}):
            with self.subTest(env=env):
                with self.assertRaises(SystemExit):
                    probe.gate_slot(env)

    def test_home_filter_acceptance(self):
        with tempfile.TemporaryDirectory() as td:
            trace = Path(td) / "home-trace.local"
            trace.write_text(
                "filter seq=1 accepted=0\n"
                "filter seq=2 accepted=1\n"
            )
            self.assertFalse(probe.home_filter_acceptance(trace, 1))
            self.assertTrue(probe.home_filter_acceptance(trace, 2))
            self.assertIsNone(probe.home_filter_acceptance(trace, 3))


    def test_build_probe_env_sets_unified_flags_and_qemu(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            env = probe.build_probe_env({}, d / "mon", d / "trace", d / "trig", d / "persist")
            self.assertEqual(env["NAC_VUC_QEMU"], "/tmp/w91-qemu-vuc-key/bin/qemu-system-arm")
            self.assertEqual(env["NAC_QEMU"], "/tmp/w91-qemu-vuc-key/bin/qemu-system-arm")
            for k, v in probe.UNIFIED_7OVERLAY_ENV.items():
                self.assertEqual(env[k], v)
            self.assertEqual(env["NAC_VUC_HOME_TRIGGER_PATH"], str(d / "trig"))
            self.assertEqual(env["NAC_VUC_PERSIST_DIR"], str(d / "persist"))
            self.assertNotIn("NAC_STOCK_HMI_APPS", env)

    def test_prestart_stops_on_unfinished_unit(self):
        repo = Path(__file__).resolve().parents[1]
        broker = (repo / "emulator-rt/guest/stock-overlay/broker.sh").read_text()
        start = broker.index("for spec in $hmi_app_specs")
        loop = broker[start:broker.index("\n        done", start) + len("\n        done")]
        setup = """
            DEST=master IDEST=internal
            hmi_app_specs='climate:climate_bus media:media_bus'
            owned() { test "$1" = master || test "$1" = internal; }
            sleep() { :; }
            systemctl() {
                if test "$1" = is-active; then
                    if test "$started" = "$2"; then echo "$result"; else echo inactive; fi
                else
                    started=$3
                    echo "start $3"
                fi
            }
        """
        for result, expected in (("activating", ["start climate"]),
                                 ("active", ["start climate", "start media"])):
            output = subprocess.check_output(
                ["sh", "-c", setup + f"result={result}\n" + loop], text=True)
            self.assertEqual([x for x in output.splitlines() if x.startswith("start ")],
                             expected)

    def test_hmi_apps_opt_in_wiring(self):
        repo = Path(__file__).resolve().parent.parent
        build_py = (repo / "tools/build_gal_shim_overlay.py").read_text()
        broker_sh = (repo / "emulator-rt/guest/stock-overlay/broker.sh").read_text()
        launcher_sh = (repo / "run-native-qemu.sh").read_text()
        self.assertIn("'NAC_STOCK_HMI_APPS'", build_py)
        self.assertIn('NAC_STOCK_HMI_APPS:-0', broker_sh)
        for unit in (
            "ovip-sys-hmi-settings.service",
            "ovip-sys-veh-climate.service",
            "ovip-sys-media-app.service",
            "ovip-sys-veh-drive-app.service",
            "ovip-sys-conn-phone-app.service",
            "ovip-sys-conn-internet-app.service",
            "ovip-sys-conn-carplayapplication.service",
            "navapp.service",
        ):
            self.assertIn(unit, broker_sh)
        self.assertIn('NAC_STOCK_HMI_APPS:-0', launcher_sh)



ROOT = Path(__file__).resolve().parents[1]
HEADER = Path('/opt/homebrew/opt/qemu/include/qemu-plugin.h')


@unittest.skipUnless(sys.platform == 'darwin' and HEADER.exists(), 'native QEMU headers')
class HomeTraceRam(unittest.TestCase):
    def test_guest_ram_bounds(self):
        source = r'''
#include "native_home_trace.c"
static uint64_t translated;
bool qemu_plugin_translate_vaddr(uint64_t addr, uint64_t *pa) {
    (void)addr;
    *pa = translated;
    return true;
}
int main(void) {
    uint64_t pa;
    translated = 0x50000000;
    if (ram(0x3790de78, &pa)) return 1;
    ram_end = guest_ram_end("2G");
    if (!ram(0x3790de78, &pa)) return 2;
    translated = 0x8fffffff;
    if (!ram(0x3790de78, &pa)) return 3;
    translated++;
    if (ram(0x3790de78, &pa)) return 4;
    translated = 0x0fffffff;
    if (ram(0x3790de78, &pa)) return 5;
    return guest_ram_end(NULL) != 0x50000000 || guest_ram_end("unknown") != 0x50000000;
}
'''
        flags = subprocess.check_output(
            ['pkg-config', '--cflags', '--libs', 'glib-2.0'], text=True).split()
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / 'bounds'
            subprocess.run(['cc', '-O2', '-Wl,-dead_strip', '-I' + str(HEADER.parent),
                            '-I' + str(ROOT / 'tools'), *flags, '-x', 'c', '-', '-o', binary],
                           input=source, text=True, check=True)
            subprocess.run([binary], check=True)


if __name__ == "__main__":
    unittest.main()
