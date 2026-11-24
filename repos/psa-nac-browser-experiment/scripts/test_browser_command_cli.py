"""Test CLI file-queue behavior exclusively in a private temporary directory."""
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from contextlib import contextmanager
import unittest
import uuid

spec = importlib.util.spec_from_file_location('command', Path(__file__).with_name('nac_browser_command.py'))
command = importlib.util.module_from_spec(spec)
spec.loader.exec_module(command)


@contextmanager
def private_directory():
    folder = command.ROOT / 'analysis/browser-evidence/host-tests' / ('cli-command-test-' + uuid.uuid4().hex)
    folder.mkdir(parents=True)
    yield str(folder)  # Retain synthetic evidence; no recursive cleanup.


class QueueTests(unittest.TestCase):
    def test_queue_and_status(self):
        with private_directory() as tmp:
            folder = Path(tmp)
            ident = command.enqueue(folder, 'inspect-bridge', 'Testing')
            self.assertEqual(command.status(folder, ident)['state'], 'pending')
            self.assertFalse(list(folder.glob('*.tmp')))
            path = folder / (ident + '.pending.json')
            data = json.loads(path.read_text())
            self.assertEqual(data['bridge'], 'Testing')
            path.rename(folder / (ident + '.dispatched.json'))
            self.assertEqual(command.status(folder, ident)['state'], 'dispatched')
            (folder / (ident + '.result.json')).write_text(json.dumps({'status': 'saved'}))
            self.assertEqual(command.status(folder, ident)['state'], 'result')

    def test_reject_and_expire(self):
        with private_directory() as tmp:
            folder = Path(tmp)
            for action, bridge, ttl in [('execute-code', None, 60),
                                        ('inspect-bridge', '__proto__', 60), ('bridges', None, 121)]:
                with self.assertRaises(ValueError):
                    command.enqueue(folder, action, bridge, ttl)
            with self.assertRaises(ValueError):
                command.status(folder, '../outside')
            ident = command.enqueue(folder, 'bridges')
            path = folder / (ident + '.pending.json')
            data = json.loads(path.read_text()); data['expiresAt'] = 1
            path.write_text(json.dumps(data))
            self.assertEqual(command.status(folder, ident)['state'], 'expired-pending')

    def test_versioned_probe_source(self):
        with private_directory() as tmp:
            folder = Path(tmp)
            source = folder / 'benign.js'
            source.write_text('return probe.context();', encoding='utf-8')
            ident = command.enqueue(folder, 'page-context', operation='run-js', source_path=source)
            wire = command.status(folder, ident)['request']
            self.assertEqual(wire['source'], source.read_text())
            self.assertEqual(len(wire['sourceSha256']), 64)
            self.assertEqual(wire['operation'], 'run-js')
            with self.assertRaises(ValueError):
                command.enqueue(folder, 'bridges', operation='run-js', source_path=source)
            source.write_text('x' * 2049)
            with self.assertRaises(ValueError):
                command.enqueue(folder, 'page-context', operation='run-js', source_path=source)

    def test_real_cli_argument_routes(self):
        with private_directory() as tmp:
            source = Path(tmp) / 'benign.js'; source.write_text('return 7;')
            cli = Path(command.__file__)
            for extra in [[], ['--operation', 'run-js', '--source', str(source)]]:
                completed = subprocess.run([sys.executable, str(cli), '--queue', tmp,
                    'query', 'page-context'] + extra, capture_output=True, text=True)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                ident = json.loads(completed.stdout)['requestId']
                completed = subprocess.run([sys.executable, str(cli), '--queue', tmp,
                    'status', ident], capture_output=True, text=True)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertEqual(json.loads(completed.stdout)['state'], 'pending')


if __name__ == '__main__':
    unittest.main()
