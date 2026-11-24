#!/usr/bin/env python3
"""Print the first N instructions of named functions from an objdump -d dump.
Usage: viv_prologue.py ASMFILE N name1 [name2 ...]
"""
import sys, re
asm, n = sys.argv[1], int(sys.argv[2])
names = sys.argv[3:]
lines = open(asm, errors='replace').read().splitlines()
lbl = re.compile(r'^\s*([0-9a-f]+)\s+<([^>]+)>:\s*$')
want = set(names)
cur=None; count=0
for ln in lines:
    m=lbl.match(ln)
    if m:
        cur = m.group(2) if m.group(2) in want else None
        if cur:
            print('\n===== <%s> @ 0x%s =====' % (cur, m.group(1)))
            count=0
        continue
    if cur and count < n:
        print('  '+ln.rstrip())
        count+=1
