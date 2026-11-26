#!/usr/bin/env python3
"""Build/validate a pers_admin resource-installation JSON fixture.

Schema (recovered from the shipped configurableDefaultData-factory-settings-*
files, see notes/re/rct-resource-install-schema.md):

    {
      "config_appl": "<app or 'shared'>",
      "version": "<semver-ish>",
      "resources": {
        "<ResourceID>": {"size": "<n bytes>", "data": "<hex>"}
      }
    }

Offline tool: it only crafts/validates JSON; installation runs on the guest
via `persadmin_tool -c install -p <tar.gz>` (runtime step, local agent).
"""
import argparse
import json
import tarfile
import sys
from pathlib import Path

REQUIRED_TOP = ('config_appl', 'version', 'resources')
REQUIRED_RES = ('size', 'data')


def validate(doc):
    """Validate a parsed resource-installation document.

    Returns a list of error strings; empty list == conformant.
    """
    errs = []
    if not isinstance(doc, dict):
        return ['document is not a JSON object']
    for k in REQUIRED_TOP:
        if k not in doc:
            errs.append(f'missing top-level key {k!r}')
    if 'config_appl' in doc and not isinstance(doc['config_appl'], str):
        errs.append('config_appl must be a string')
    if 'version' in doc and not isinstance(doc['version'], str):
        errs.append('version must be a string')
    res = doc.get('resources')
    if not isinstance(res, dict):
        if 'resources' in doc:
            errs.append('resources must be an object')
        return errs
    for rid, val in res.items():
        if not isinstance(val, dict):
            errs.append(f'{rid}: value is not an object')
            continue
        for k in REQUIRED_RES:
            if k not in val:
                errs.append(f'{rid}: missing key {k!r}')
        if 'size' not in val or 'data' not in val:
            continue
        try:
            size = int(val['size'])
        except (TypeError, ValueError):
            errs.append(f'{rid}: size is not an integer string')
            continue
        data = val.get('data')
        if not isinstance(data, str):
            errs.append(f'{rid}: data is not a string')
            continue
        try:
            raw = bytes.fromhex(data)
        except ValueError:
            errs.append(f'{rid}: data is not valid hex')
            continue
        if len(raw) != size:
            errs.append(f'{rid}: size {size} != len(data)/2 {len(raw)}')
    return errs


def build(app, version, resources, out):
    doc = {
        'config_appl': app,
        'version': version,
        'resources': {
            rid: {'size': str(len(raw)), 'data': raw.hex()}
            for rid, raw in resources.items()
        },
    }
    errs = validate(doc)
    if errs:
        raise SystemExit('internal fixture invalid: ' + '; '.join(errs))
    out.write_text(json.dumps(doc, indent='\t', sort_keys=True) + '\n')
    return doc


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='cmd', required=True)

    b = sub.add_parser('build', help='build a fixture JSON + optional tar.gz')
    b.add_argument('--app', default='shared')
    b.add_argument('--version', default='0.1.0')
    b.add_argument('--resource', action='append', default=[],
                   metavar='ID=HEX', help='resource entry, e.g. K=01')
    b.add_argument('--out', required=True, help='output .json path')
    b.add_argument('--tar', help='also wrap as <app>.json inside a tar.gz '
                                 '(persadmin_tool -c install layout)')

    v = sub.add_parser('validate', help='validate an existing document')
    v.add_argument('json_file', type=Path)

    args = ap.parse_args()
    if args.cmd == 'validate':
        doc = json.loads(args.json_file.read_text())
        errs = validate(doc)
        if errs:
            for e in errs:
                print(f'ERROR: {e}', file=sys.stderr)
            return 1
        n = len(doc.get('resources', {}))
        print(f'OK: {args.json_file} ({n} resources)')
        return 0

    resources = {}
    for spec in args.resource:
        rid, _, hexdata = spec.partition('=')
        if not rid or not hexdata:
            raise SystemExit(f'bad --resource {spec!r}, want ID=HEX')
        resources[rid] = bytes.fromhex(hexdata)
    doc = build(args.app, args.version, resources, Path(args.out))
    print(f'wrote {args.out} ({len(resources)} resources, '
          f'config_appl={args.app!r})')
    if args.tar:
        with tarfile.open(args.tar, 'w:gz') as tf:
            tf.add(args.out, arcname=f'{args.app}.json')
        print(f'wrote {args.tar}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
