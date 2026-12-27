"""Exercise the actual BusyBox staging snippets on temporary trees."""
from pathlib import Path
import subprocess
import tempfile
import unittest


STAGE = (Path(__file__).resolve().parents[1] /
         "emulator-rt/guest/stock-overlay/stage.sh").read_text()


class StageSpeed(unittest.TestCase):
    def run_stage(self, root, name):
        body = STAGE.split("<<'NAC_STAGE_" + name + "'", 1)[1].split(
            "\n", 1)[1].split("\nNAC_STAGE_" + name, 1)[0]
        body = body.replace("/run/nac-etc-systemd", "./ram").replace(
            "/nac-full/mask.list", "./mask.list").replace(
            "/mnt/root/usr/lib/systemd/system /mnt/root/lib/systemd/system",
            "./vendor ./missing")
        script = 'bb() { echo "$1" >> calls; command "$@"; }\nBB=bb\n' + body
        subprocess.run(["sh", "-c", script], cwd=root, check=True,
                       capture_output=True)
        return (root / "calls").read_text().splitlines()

    def test_one_invocation_per_mask(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ram = root / "ram"
            ram.mkdir()
            (ram / "stock").write_text("stock")
            (ram / "link").symlink_to("missing")
            (ram / "target").mkdir()
            (ram / "alias").symlink_to("target")
            names = ["absent", "link", "stock", "alias", "stock"]
            (root / "mask.list").write_text("\n".join(names) + "\n")
            calls = self.run_stage(root, "MASKS")
            self.assertEqual(calls, ["ln"] * len(names))
            self.assertFalse(list((ram / "target").iterdir()))
            for name in names:
                self.assertEqual(str((ram / name).readlink()), "/dev/null")

    def test_only_missing_dropin_parent_needs_mkdir(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ram").mkdir()
            (root / "vendor/example.service.d").mkdir(parents=True)
            names = ["example.service", "example.service.d/a.conf",
                     "example.service.d/b.conf"]
            for name in names:
                (root / "vendor" / name).write_text(
                    "[Unit]\nOnFailure=recovery@%p.service keep.service\n")
            calls = self.run_stage(root, "FILTER")
            self.assertEqual(calls.count("mkdir"), 1)
            for name in names:
                self.assertEqual((root / "ram" / name).read_text(),
                                 "[Unit]\nOnFailure=keep.service\n")
