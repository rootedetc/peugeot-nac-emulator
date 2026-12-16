import subprocess
import tempfile
import unittest
from pathlib import Path


class PersistAliasTest(unittest.TestCase):
    def test_alias_publication(self):
        helper = (Path(__file__).resolve().parents[1] /
                  'emulator-rt/guest/stock-overlay/vuc-persist/nac-vuc-persist.sh').read_text()
        start = helper.index('fi\n', helper.index('reason=block-device-absent')) + 3
        end = helper.index('\n', helper.index('echo "NAC_VUC_PERSIST_READY"'))
        # Substitute regular files for block nodes; retain real symlink and inode checks.
        body = helper[start:end].replace('/dev/persist', './persist').replace('-b ', '-f ')
        for winner, ready in [('disk', True), ('other', False), ('missing', False),
                              ('existing-wrong', False), ('normal', True)]:
            with self.subTest(winner=winner), tempfile.TemporaryDirectory() as tmp:
                for name in ('disk', 'other'):
                    (Path(tmp) / name).touch()
                if winner == 'existing-wrong':
                    (Path(tmp) / 'persist').symlink_to('other')
                script = '''set -eu
DEVICE_PATH=$PWD/disk
ln() {
    case "$winner" in
        missing) return 1 ;;
        disk|other) command ln -s "$winner" ./persist ;;
    esac
    command ln "$@"
}
''' + body
                result = subprocess.run(['sh', '-c', 'winner=$1\n' + script, 'sh', winner],
                                        cwd=tmp, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0 if ready else 1, result)
                self.assertEqual('NAC_VUC_PERSIST_READY' in result.stdout, ready)
