"""Offline stock witness PNG audit. Never grants input or pointer attribution."""
import argparse
import json
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageChops

IDLE = [f'{phase}-{i}' for phase in ('pre', 'control') for i in range(1, 4)]
POST = [f'post-{i}' for i in range(1, 4)]
WINDOW = IDLE + ['probe-1'] + POST


def delta(a, b):
    r, g, blue = ImageChops.difference(a, b).split()
    return a.width * a.height - ImageChops.lighter(
        ImageChops.lighter(r, g), blue).histogram()[0]


def analyze(images, xy):
    # The witness serializes boot diagnostics last, despite capturing them first.
    boot = sorted(tag for tag in images if tag.startswith('diag-'))
    if not boot or boot != [f'diag-{i:02d}' for i in range(1, len(boot) + 1)]:
        raise ValueError('missing or discontinuous boot diagnostics')
    if set(images) != set(boot + WINDOW):
        raise ValueError('incomplete or unexpected input sequence')
    probe = images['probe-1']
    if any(images[tag].size != probe.size for tag in WINDOW) or any(
            im.mode != 'RGB' for im in images.values()):
        raise ValueError('incomparable images')
    if any(type(n) is not int or not 0 <= n < limit for n, limit in zip(xy, probe.size)):
        raise ValueError('invalid click coordinates')
    black = [tag for tag in boot + WINDOW if images[tag].getbbox() is None]
    repeats = [tag for tag in boot if images[tag].size == probe.size
               and delta(images[tag], probe) == 0]
    idle = max(delta(images[a], images[b]) for a, b in combinations(IDLE, 2))
    move = delta(images['control-3'], probe)
    post = [delta(probe, images[tag]) for tag in POST]
    pixels = {tag: images[tag].getpixel(xy) for tag in ('pre-1', 'control-3', 'probe-1')}
    reasons = []
    if black:
        reasons.append('black-samples')
    if repeats:
        reasons.append('probe-repeats-boot')
    if not any(pixels['probe-1']):
        reasons.append('target-black-before-click')
    if min(post) <= max(20000, 3 * max(idle, move)):
        reasons.append('insufficient-sustained-change')
    return dict(input_verdict='no-claim', pointer_verdict='no-claim',
                black_samples=black, probe_matches=repeats, target_rgb=pixels,
                idle_max_px=idle, move_px=move, post_vs_probe_px=post,
                flags=reasons)


def audit(directory):
    data = json.loads((directory / 'result.json').read_text())
    if data['finalized'] is not True or data['input']['qmp_errors'] != []:
        raise ValueError('unfinished witness or QMP errors')
    images = {}
    for frame in data['frames']:
        tag = frame['tag']
        if tag in images or tag not in WINDOW + [f'diag-{i:02d}' for i in range(1, 13)]:
            raise ValueError('duplicate or unknown frame')
        with Image.open(directory / (tag + '.png')) as im:
            if (im.format != 'PNG' or im.size != (frame['w'], frame['h'])
                    or (tag in WINDOW and im.size != (1920, 720))):
                raise ValueError('unexpected scanout format')
            images[tag] = im.copy()
    target = data['click_target']
    return analyze(images, (target['x'], target['y']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    try:
        result = audit(parser.parse_args().directory)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(f'no-claim: {exc}')
    print(json.dumps(result, indent=2))
