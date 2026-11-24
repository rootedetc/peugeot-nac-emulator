"""Local disk queue CLI for the bounded NAC browser command server; no sockets."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_QUEUE = ROOT / 'analysis/browser-evidence/command-queue'
ACTIONS = ['capabilities', 'bridges', 'device-info', 'export-js', 'inspect-bridge', 'page-context']
BRIDGES = ['Device', 'System', 'HMI', 'Car', 'AIRQ', 'Navi', 'Navigation', 'Connectivity',
           'Radio', 'Media', 'MediaAudio', 'Phone', 'Privacy', 'Testing']


def enqueue(folder, action, bridge=None, ttl=60, operation=None, source_path=None):
    if action not in ACTIONS or (action == 'inspect-bridge' and bridge not in BRIDGES):
        raise ValueError('Unsupported action or bridge')
    if not 1 <= ttl <= 120:
        raise ValueError('TTL must be 1..120 seconds')
    if source_path is not None and operation not in ['run-js', 'apply-css']:
        raise ValueError('Source requires run-js or apply-css')
    folder.mkdir(parents=True, exist_ok=True)
    ident = uuid.uuid4().hex
    now = int(time.time() * 1000)
    request = dict(type='command', id=ident, action=action, createdAt=now, expiresAt=now + ttl * 1000)
    if action == 'inspect-bridge':
        request['bridge'] = bridge
    if operation is not None:
        if action != 'page-context' or operation not in ['run-js', 'apply-css', 'remove-css', 'reload-app']:
            raise ValueError('Unsupported probe operation')
        request['operation'] = operation
        if operation in ['run-js', 'apply-css']:
            if source_path is None:
                raise ValueError('A reviewed local source file is required')
            raw = Path(source_path).read_bytes()
            if len(raw) > 2048:
                raise ValueError('Source must be at most 2048 UTF-8 bytes')
            request['source'] = raw.decode('utf-8')
            request['sourceSha256'] = hashlib.sha256(raw).hexdigest()
            request['sourceName'] = Path(source_path).name
    encoded = json.dumps(request)
    if len(encoded.encode('utf-8')) > 4096:
        raise ValueError('Encoded command exceeds existing server 4096-byte limit')
    temporary = folder / (ident + '.tmp')
    with temporary.open('x', encoding='utf-8') as stream:
        stream.write(encoded)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.rename(folder / (ident + '.pending.json'))
    return ident


def status(folder, ident):
    if len(ident) != 32 or any(c not in '0123456789abcdef' for c in ident):
        raise ValueError('Invalid request ID')
    for state in ['result', 'rejected', 'dispatched', 'pending']:
        path = folder / (ident + '.' + state + '.json')
        if path.exists():
            content = json.loads(path.read_text(encoding='utf-8-sig'))
            expired = state in ('pending', 'dispatched') and content['expiresAt'] <= int(time.time() * 1000)
            return dict(state='expired-' + state if expired else state, request=content, path=str(path))
    return dict(state='unknown', requestId=ident)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--queue', type=Path, default=DEFAULT_QUEUE)
    subs = parser.add_subparsers(dest='operation', required=True)
    query = subs.add_parser('query')
    query.add_argument('action', choices=ACTIONS)
    query.add_argument('--bridge', choices=BRIDGES)
    query.add_argument('--operation', dest='probe_operation', choices=['run-js', 'apply-css', 'remove-css', 'reload-app'])
    query.add_argument('--source', type=Path, help='Reviewed local UTF-8 JS function body or CSS file')
    query.add_argument('--ttl', type=int, default=60)
    query.add_argument('--wait', type=float, default=0, help='Wait at most 60 seconds for saved result')
    show = subs.add_parser('status')
    show.add_argument('id')
    args = parser.parse_args()
    try:
        if args.operation == 'query':
            if not 0 <= args.wait <= 60:
                raise ValueError('Wait must be 0..60 seconds')
            ident = enqueue(args.queue, args.action, args.bridge, args.ttl, args.probe_operation, args.source)
            print(json.dumps(dict(requestId=ident, action=args.action)), flush=True)
            if args.wait == 0:
                return 0
            deadline = time.monotonic() + args.wait
            while True:
                info = status(args.queue, ident)
                if info['state'] in ('result', 'rejected', 'expired-pending', 'expired-dispatched'):
                    if info['state'] == 'result' and args.probe_operation:
                        report = json.loads(Path(info['request']['report']).read_text(encoding='utf-8-sig'))
                        reply = json.loads(report['text'])
                        matched = reply.get('operation') == args.probe_operation and reply.get('clientVersion') == '2'
                        info['probeOutcome'] = dict(matched=matched, ok=reply.get('ok'),
                            clientBuild=reply.get('clientBuild'), error=reply.get('error'))
                        print(json.dumps(info, indent=2))
                        return 0 if matched and reply.get('ok') is True else 4
                    print(json.dumps(info, indent=2))
                    return 0 if info['state'] == 'result' else 2
                if time.monotonic() >= deadline:
                    print(json.dumps(info, indent=2))
                    return 3  # Dispatched timeouts have unknown effects; never automatically retry.
                time.sleep(0.2)
        else:
            print(json.dumps(status(args.queue, args.id), indent=2))
            return 0
    except (ValueError, OSError, KeyError, json.JSONDecodeError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
