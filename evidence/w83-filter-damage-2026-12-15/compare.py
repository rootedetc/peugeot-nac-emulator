"""Offline comparison of baseline and candidate witness directories (Pillow)."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

from PIL import Image, ImageChops


def sha(data):
    return hashlib.sha256(data).hexdigest()


def lit(rgb):
    r, g, b = rgb.split()
    return rgb.width * rgb.height - ImageChops.lighter(
        ImageChops.lighter(r, g), b).histogram()[0]


def rows(root, label, writer):
    w = root / 'witness'
    result = json.loads((w / 'result.json').read_text())
    console = (w / 'console.log').read_bytes()
    before, after = [(root / (key + '.sha256')).read_text().split()[0]
                     for key in ('before', 'after')]
    assert before == after and result['qemu_observed']['snapshot_on']
    assert result['cleanup']['verified_no_descendants'] and result['finalized']
    assert result['gate']['slot'] == '3'
    regs = {}
    for line in (root / 'pan.log').read_text().splitlines():
        if '02400050:' in line:
            regs[line.split()[2]] = re.findall('0x[0-9a-f]+', line)[0]
    images = {}
    for p in sorted(w.glob('*.png')):
        im = Image.open(p).convert('RGB')
        if im.size != (1920, 720):
            continue
        panels = [im.crop((x, 0, end, 720))
                  for x, end in [(0, 320), (320, 1600), (1600, 1920)]]
        writer.writerow([label, p.stem, regs.get('before-' + p.stem + '.ppm'),
                         regs.get('after-' + p.stem + '.ppm'), *map(lit, panels),
                         sha(panels[1].tobytes()), sha(p.read_bytes())])
        images[p.stem] = im
    # Compare decoded RGB directly, independently of witness classification.
    diffs = {}
    for ref in ('control-3', 'probe-1'):
        diffs[ref] = {tag: lit(ImageChops.difference(images[ref], im))
                      for tag, im in images.items()
                      if tag.startswith(('pre-', 'control-', 'probe-', 'post-'))}
    events = re.findall(rb'NAC_MT_TOUCH_EMIT (press|release) n=(\d+).*?'
                        rb'mt_x=(\d+) mt_y=(\d+)', console)
    damage = re.findall(rb'gal: damage [xy][01]=0x([a-f0-9]+)', console)
    assert len(damage) == 4 * console.count(b'gal: filter damage bounded')
    regions = {}
    for i in range(0, len(damage), 4):
        rect = ' '.join(str(int(v, 16)) for v in damage[i:i+4])
        regions[rect] = regions.get(rect, 0) + 1
    summary = {k: result[k] for k in ('pass', 'gate', 'vehicle_tested', 'installable',
                                      'installability_verified', 'cleanup', 'wall_s')}
    summary.update(damage_ltrb=regions, base_before=before, base_after=after, snapshot_on=True,
                   console_sha256=sha(console), result_sha256=sha((w/'result.json').read_bytes()),
                   shim_sha256=re.search(rb'NAC_GAL_SOFT2D_BUILD .*?sha256=(\w+)', console)[1].decode(),
                   mt_events=[[kind.decode(), int(n), int(x), int(y)]
                              for kind, n, x, y in events],
                   rgb_diff_pixels=diffs, witness_input=result['input']['verdict'],
                   qmp_errors=result['input']['qmp_errors'],
                   bounded=console.count(b'gal: filter damage bounded'),
                   invalid=console.count(b'gal: filter damage invalid view'),
                   home_signals=console.count(b'NAC_HOME_BUS_SIGNAL '))
    return summary


if __name__ == '__main__':
    with open('frames.csv', 'w') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow('run frame cur_before cur_after left centre right centre_rgb_sha256 png_sha256'.split())
        runs = {label: rows(Path(root), label, writer)
                for label, root in zip(('baseline', 'candidate'), sys.argv[1:])}
    assert runs['baseline']['base_after'] == runs['candidate']['base_before']
    Path('comparison.json').write_text(json.dumps(runs, indent=2) + '\n')
