#!/usr/bin/env python3
"""Classify env names against tools/qemu_rt3.py's real forwarding structure.

qemu_rt3.main() builds the guest environment from two explicit name tuples:

  * a NAC_RT_-prefixed tuple:  key = 'NAC_RT_' + name
  * a verbatim tuple:          assignments[name] = os.environ[name]

A name that is in neither never reaches the guest -- no matter how often it
appears as a substring in the file.  DIAG_ENV_PREFIXES only classifies names
that are already forwarded (it routes them to the short `export` preamble);
it never adds a name.

This tool parses the source with ast, separates the two tuples structurally
and classifies the names given on the command line:

    python3 tools/env_forwarding_audit.py NAC_RT_EXT_TEMP_AVAIL \
        NAC_MOCK_EXT_TEMP_RAW NAC_RT_MASTER_OWN_WAIT_SECS
    python3 tools/env_forwarding_audit.py --json NAME ...

Exit: 0 always (it is an audit, not a gate); the caller greps the labels.
"""
import argparse
import ast
import json
from pathlib import Path

QEMU_RT3 = Path(__file__).resolve().parent / 'qemu_rt3.py'

FORWARDED_PREFIXED = 'forwarded:prefixed'
FORWARDED_VERBATIM = 'forwarded:verbatim'
HOST_ONLY = 'host-only'


def forward_lists(path=QEMU_RT3):
    """(prefixed, verbatim) name lists, separated structurally.

    Only loops writing assignments[...] forward values. Validation loops
    can read the same keys without forwarding them. A loop belongs to the prefixed list when its body
    concatenates the literal 'NAC_RT_' with `name`; every other string tuple
    loop in main() is the verbatim list.
    """
    tree = ast.parse(Path(path).read_text())
    main = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == 'main')
    prefixed, verbatim = [], []
    for node in ast.walk(main):
        if not isinstance(node, ast.For) or not isinstance(node.iter, ast.Tuple):
            continue
        names = [e.value for e in node.iter.elts
                 if isinstance(e, ast.Constant) and isinstance(e.value, str)]
        if not names:
            continue
        if not any(isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Store)
                   and isinstance(n.value, ast.Name) and n.value.id == 'assignments'
                   for n in ast.walk(node)):
            continue
        body = ast.dump(ast.Module(body=node.body, type_ignores=[]))
        (prefixed if "'NAC_RT_'" in body else verbatim).extend(names)
    return prefixed, verbatim


def diag_prefixes(path=QEMU_RT3):
    """DIAG_ENV_PREFIXES as a tuple (classification only, never a forward)."""
    tree = ast.parse(Path(path).read_text())
    for node in tree.body:
        if (isinstance(node, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == 'DIAG_ENV_PREFIXES'
                        for t in node.targets)
                and isinstance(node.value, ast.Tuple)):
            return tuple(e.value for e in node.value.elts
                         if isinstance(e, ast.Constant))
    raise SystemExit('DIAG_ENV_PREFIXES not found in ' + str(path))


def classify(name, prefixed, verbatim):
    if name.startswith('NAC_RT_') and name[len('NAC_RT_'):] in prefixed:
        return FORWARDED_PREFIXED
    if name in verbatim:
        return FORWARDED_VERBATIM
    return HOST_ONLY


def audit(names, path=QEMU_RT3):
    prefixed, verbatim = forward_lists(path)
    return {n: classify(n, prefixed, verbatim) for n in names}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='+')
    ap.add_argument('--json', action='store_true')
    ap.add_argument('--qemu-rt3', default=str(QEMU_RT3))
    args = ap.parse_args(argv)
    result = audit(args.names, args.qemu_rt3)
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        prefixes = diag_prefixes(args.qemu_rt3)
        for name in args.names:
            diag = ' diag-preamble' if name.startswith(prefixes) else ''
            print(f'{result[name]:20s} {name}{diag}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
