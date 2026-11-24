#!/usr/bin/env python3
"""Minimal `strings` replacement for files macOS strings can't map.
Usage: pystrings.py FILE [MINLEN]  -> prints printable runs >= MINLEN (default 4)
   pystrings.py -e PATTERN FILE... -> grep-like: print lines containing PATTERN (regex, case-insensitive opt via (?i))
"""
import sys, re

def strings(path, minlen=4):
    data = open(path, 'rb').read()
    out = []
    cur = bytearray()
    for b in data:
        if 32 <= b < 127:
            cur.append(b)
        else:
            if len(cur) >= minlen:
                out.append(cur.decode('ascii', 'replace'))
            cur = bytearray()
    if len(cur) >= minlen:
        out.append(cur.decode('ascii', 'replace'))
    return out

if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == '-e':
        pat = re.compile(args[1], re.IGNORECASE)
        files = args[2:]
        for f in files:
            for s in strings(f):
                if pat.search(s):
                    print(f"{f}: {s}")
    else:
        minlen = 4
        files = args
        if args and args[0].isdigit():
            minlen = int(args[0]); files = args[1:]
        for f in files:
            for s in strings(f, minlen):
                print(s)
