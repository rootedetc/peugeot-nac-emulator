"""Run from this evidence directory with the default-window and strict raw
run directories as arguments. Adapted from the W84 analyze.py / W83
compare.py: per-frame lit panels and independent RGB differences, plus the
per-call damage/destination pairing from the gal trace lines."""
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
    assert result['gate']['slot'] == '5'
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
        rect = ' '.join(str(int(v, 16)) for v in damage[i:i + 4])
        regions[rect] = regions.get(rect, 0) + 1
    page1 = sum(n for rect, n in regions.items() if int(rect.split()[1]) >= 720)
    summary = {k: result[k] for k in ('pass', 'gate', 'vehicle_tested', 'installable',
                                     'installability_verified', 'cleanup', 'wall_s')}
    summary.update(
        rendering_verdict=result['rendering']['verdict'],
        input_verdict=result['input']['verdict'],
        qmp_errors=result['input']['qmp_errors'],
        damage_ltrb=regions, bounded_page1=page1,
        bounded_page0=sum(regions.values()) - page1,
        base_before=before, base_after=after, snapshot_on=True,
        console_sha256=sha(console),
        result_sha256=sha((w / 'result.json').read_bytes()),
        shim_sha256=re.search(rb'NAC_GAL_SOFT2D_BUILD .*?sha256=(\w+)', console)[1].decode(),
        mt_events=[[kind.decode(), int(n), int(x), int(y)]
                   for kind, n, x, y in events],
        rgb_diff_pixels=diffs,
        bounded=console.count(b'gal: filter damage bounded'),
        invalid=console.count(b'gal: filter damage invalid view'),
        home_signals=console.count(b'NAC_HOME_BUS_SIGNAL '))
    return summary


def calls(root, label, writer):
    console = (root / 'witness/console.log').read_bytes()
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


with open('frames.csv', 'w') as f, open('filters.csv', 'w') as g:
    frames = csv.writer(f, lineterminator='\n')
    frames.writerow('run frame cur_before cur_after left centre right centre_rgb_sha256 png_sha256'.split())
    filters = csv.writer(g, lineterminator='\n')
    filters.writerow('run call bottom_byte left top right bottom x0 y0 x1 y1'.split())
    result = {}
    for label, src in zip(('window', 'strict'), sys.argv[1:], strict=True):
        root = Path(src)
        summary = rows(root, label, frames)
        summary['calls'] = calls(root, label, filters)
        result[label] = summary
assert result['window']['shim_sha256'] == result['strict']['shim_sha256']
assert result['window']['base_after'] == result['strict']['base_before']
Path('comparison.json').write_text(json.dumps(result, indent=2) + '\n')
for label, s in result.items():
    print(label, 'pass=', s['pass'], 'bounded=', s['bounded'],
          '(page0', s['bounded_page0'], 'page1', s['bounded_page1'], ')',
          'invalid=', s['invalid'], 'home=', s['home_signals'],
          'input=', s['input_verdict'], 'rendering=', s['rendering_verdict'])
    print(' diffs vs control-3:', s['rgb_diff_pixels']['control-3'])
