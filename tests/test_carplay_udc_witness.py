import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from carplay_udc_witness import verify

BEFORE = "NAC_UDC before ci_hdrc.0 role=host udc=no modules=none bound=? state=?\n"
AFTER = "NAC_UDC after ci_hdrc.0 role=gadget udc=yes modules=g_ffs bound=g_ffs state=configured\n"


class UdcWitness(unittest.TestCase):
    def test_requires_complete_ordered_capture(self):
        for log in ("", AFTER, AFTER + BEFORE, BEFORE + AFTER * 2,
                    BEFORE + AFTER.replace(".0", ".1"), BEFORE + AFTER + "noise",
                    BEFORE.replace("host", "device") + AFTER,
                    BEFORE.replace("state=?", "state=configured") + AFTER):
            self.assertEqual(verify(log)["verdict"], "inconclusive", log)

    def test_partial_or_conflicting_evidence(self):
        for field in ("role=host", "udc=no", "modules=none", "modules=g_ncm",
                      "bound=?", "state=addressed", "state=?", "role=?"):
            key = field.split("=")[0]
            line = " ".join(field if word.startswith(key + "=") else word
                            for word in AFTER.split())
            self.assertEqual(verify(BEFORE + line)["verdict"], "inconclusive", field)

    def test_guest_probe(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            controller = root / "sys/bus/platform/devices/ci_hdrc.0"
            controller.mkdir(parents=True)
            role = controller / "role"
            role.write_text("host\n")
            modules = root / "proc/modules"
            modules.parent.mkdir()
            modules.write_text("")
            udc = root / "sys/class/udc/ci_hdrc.0"

            def capture():
                return subprocess.check_output(
                    ["sh", TOOLS / "carplay_udc_probe.sh", "0", root], text=True)

            self.assertEqual(verify(capture())["verdict"], "inconclusive")
            udc.parent.mkdir(parents=True)
            log = capture()
            self.assertEqual(log.splitlines(True)[0], BEFORE)
            self.assertEqual(verify(log)["verdict"], "absent")
            inputs = controller / "inputs"
            inputs.mkdir()
            mode = inputs / "usbmode"
            mode.write_text("1\n")
            self.assertEqual(verify(capture())["initial_role"], "device")
            role.write_text("device\n")
            mode.write_text("0\n")
            self.assertEqual(verify(capture())["initial_role"], "host")
            mode.unlink()
            udc.mkdir()
            (udc / "current_speed").write_text("high-speed\n")
            role.write_text("gadget\n")
            (udc / "state").write_text("configured\n")
            for name, function in (("g_ffs", "FunctionFS"),
                                   ("g_ncm", "CDC Network Control Model (NCM)")):
                (udc / "function").write_text(function + "\n")
                for status in ("Loading", "Live"):
                    modules.write_text(f"{name} 42 0 - {status} 0x0\n")
                    after = capture().splitlines(True)[1]
                    report = verify(BEFORE + after)
                    self.assertEqual(report["current_speed"], "high-speed")
                    expected = "pass" if status == "Live" else "inconclusive"
                    self.assertEqual(report["verdict"], expected, after)
                    for key in ("vehicle_tested", "installable", "installability_verified"):
                        self.assertFalse(report[key])


if __name__ == "__main__":
    unittest.main()
