"""Installs the NACL v3 loader into System.Settings[L] and verifies it settled."""
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
CLIENT = ROOT / 'scripts' / 'nac_browser_command.py'


def run_probe(source):
    result = subprocess.run(
        [sys.executable, str(CLIENT), 'query', 'page-context',
         '--operation', 'run-js', '--source', str(source), '--wait', '30'],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f'NAC probe failed or timed out.\n{result.stdout}{result.stderr}')
    lines = result.stdout.splitlines()
    data = json.loads('\n'.join(lines[1:]))
    report = json.loads(Path(data['request']['report']).read_text(encoding='utf-8'))
    return json.loads(report['text'])['value']


print('Installing NACL v3 loader into System.Settings[L]...')
installed = run_probe(HERE / 'install-loader.js')
if 'error' in installed:
    raise RuntimeError(f"Install probe error: {installed['error']}")
print(f"Written: {installed['length']} bytes")

print('Waiting for System.Settings to settle (2 s)...')
time.sleep(2)

print('Verifying...')
check = run_probe(HERE / 'verify-loader.js')
if 'error' in check:
    raise RuntimeError(f"Verify probe error: {check['error']}")
print(f"Status : {check['status']}")
print(f"Version: {check['version']}")
print(f"Length : {check['length']}")
print(f"Preview: {check['preview']}")
