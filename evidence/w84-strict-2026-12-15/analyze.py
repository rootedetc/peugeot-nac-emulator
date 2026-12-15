"""Run from this evidence directory with strict and mode-1 raw dirs as arguments."""
import csv
import json
from pathlib import Path
import re
import runpy
import sys

w83 = runpy.run_path(str(Path(__file__).resolve().parents[1] /
                         'w83-filter-damage-2026-12-15/compare.py'))


def calls(root, label, writer):
    console = (root/'witness/console.log').read_bytes()
    # Group by destination quartet, consuming each damage event at most once.
    damage = []
    dst = []
    index = 0
    for m in re.finditer(rb'gal: (damage [xy][01]|  dst-rect-\w+)=0x([0-9a-f]+)', console):
        name, value = m.groups()
        if name.startswith(b'damage'):
            damage.append(int(value, 16))
            continue
        dst.append(int(value, 16))
        if name.endswith(b'bottom'):
            assert len(dst) == 4 and len(damage) in (0, 4)
            index += 1
            writer.writerow([label, index, m.start(), *dst, *damage] if damage else
                            [label, index, m.start(), *dst, '', '', '', ''])
            damage, dst = [], []
    assert not damage and not dst
    return index


with open('frames.csv','w') as f, open('filters.csv','w') as g:
    frames = csv.writer(f, lineterminator='\n')
    frames.writerow('run frame cur_before cur_after left centre right centre_rgb_sha256 png_sha256'.split())
    filters = csv.writer(g, lineterminator='\n')
    filters.writerow('run call bottom_byte left top right bottom x0 y0 x1 y1'.split())
    result = {}
    for label, src in zip(('strict', 'mode1'), sys.argv[1:], strict=True):
        root = Path(src)
        summary = w83['rows'](root, label, frames)
        summary['calls'] = calls(root, label, filters)
        assert not (root/'builds').read_bytes()
        assert (root/'released').exists()
        assert b'rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on' in (root/'argv').read_bytes()
        summary['exit'] = int((root/'exit').read_text())
        result[label] = summary
assert result['strict']['base_after'] == result['mode1']['base_before']
assert result['strict']['shim_sha256'] == result['mode1']['shim_sha256']
Path('comparison.json').write_text(json.dumps(result, indent=2)+'\n')
