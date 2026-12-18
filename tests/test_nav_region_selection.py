"""Exercise the guest mount predicate and the shipped asynchronous contract."""
import subprocess
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'emulator-rt/guest-src/nac_navcore_mock.c'


class RegionSelection(unittest.TestCase):
    def test_readonly_nonempty_map_only(self):
        src = SOURCE.read_text()
        predicate = src[src.index('static int readonly_owner_map'):src.index('static void region_selection_status')]
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / 'probe.c').write_text('#include <stdio.h>\n#include <string.h>\n' +
                predicate + 'int main(void) { return !readonly_owner_map("mounts", "ROOT.NDS"); }')
            subprocess.run(['cc', 'probe.c', '-o', 'probe'], cwd=root, check=True)
            for path, opts, data, expected in [
                    ('/media/nav/map', 'ro,nosuid', b'nds', 0),
                    ('/media/nav/map', 'rw,nosuid', b'nds', 1),
                    ('/media/nav/map2', 'ro', b'nds', 1),
                    ('/media/nav/map', 'ro', b'', 1)]:
                (root / 'mounts').write_text(f'/dev/sda {path} ext4 {opts} 0 0\n')
                (root / 'ROOT.NDS').write_bytes(data)
                self.assertEqual(subprocess.run(['./probe'], cwd=root).returncode, expected)

    def test_empty_reply_and_separate_signal(self):
        src = SOURCE.read_text()
        self.assertIn('reply_empty(call);\n            region_selection_status(iface);', src)
        self.assertIn('dbus_message_new_signal(MAPUPDATE_PATH, iface, "RegionSelectionStatus")', src)
        self.assertIn('DBUS_TYPE_BOOLEAN, &active', src)
