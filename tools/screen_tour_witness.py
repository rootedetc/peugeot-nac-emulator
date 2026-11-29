#!/usr/bin/env python3
"""Run one opt-in screen route through six_tile_witness and its HOME check."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

from build_screen_tour import MANIFEST, ROOTS
from full_os_witness import ppm_sha256
import uicontrols_ports
from nac_tile_router import whd_center
from nac_multistream import transform_click_x
from rt_viewer import save_png

ROOT = Path(__file__).resolve().parents[1]
READY = 'existing_tile_route'
CALIBRATED = 'reviewed_coordinates'
SHOW = re.compile(r'^NAC_HMI_TRACE requestShow name=(\S+) id=(\S+)$', re.M)
GL = re.compile(r'^NAC_TOUR_GL_FRAME seq=(\d+)$', re.M)
BAD_LOG = re.compile(r'NAC_RT_CAPTURE_SKIP|NAC_PAYLOAD_MENU_ENABLED|NAC_RT_WHDSHELL_REQUEST=1'
                     r'|PORTAL_MENU|NAC_TILE_APP_EXIT|Segmentation fault|Aborted')


def click_in_item(entry, transform):
    """Check WHD input against the reviewed app-local hit rectangle."""
    xy = entry.get('xy')
    rect = entry.get('item_bounds')
    if (entry.get('status') != CALIBRATED or transform != 'subtract320'
            or not isinstance(xy, list) or len(xy) != 2
            or not isinstance(rect, list) or len(rect) != 4
            or any(type(value) is not int for value in xy + rect)):
        return False
    x, y = xy
    left, top, width, height = rect
    local_x = transform_click_x(x, transform)
    return (320 <= x < 1600 and width > 0 and height > 0
            and 0 <= left < left + width <= 1920
            and 0 <= top < top + height <= 720
            and left <= local_x < left + width and top <= y < top + height)


def validate_manifest(manifest):
    if not isinstance(manifest, dict) or manifest.get('schema_version') != 1:
        raise ValueError('unsupported manifest schema')
    rows = manifest.get('screens')
    if not isinstance(rows, dict) or not rows:
        raise ValueError('missing screens')
    skin_total = 0
    for key, row in rows.items():
        path = Path(key)
        if (not isinstance(row, dict) or row.get('qml') != key or path.is_absolute()
                or '..' in path.parts or path.suffix != '.qml'):
            raise ValueError(f'invalid QML path {key!r}')
        if not isinstance(row.get('title'), str) or not row['title'].strip():
            raise ValueError(f'{key}: missing title')
        if type(row.get('skin_logic')) is not bool:
            raise ValueError(f'{key}: missing SkinLogic classification')
        skin_total += row['skin_logic']
        if (not isinstance(row.get('data'), list) or not row['data']
                or not all(isinstance(item, str) and item.strip() for item in row['data'])):
            raise ValueError(f'{key}: missing data dependencies')
        if row.get('scope') not in ('tour', 'adjacent'):
            raise ValueError(f'{key}: unknown scope')
        if row.get('parent') is not None and row['parent'] not in rows:
            raise ValueError(f'{key}: unknown parent')
        if not isinstance(row.get('entries'), list) or not row['entries']:
            raise ValueError(f'{key}: missing entry classification')
        for entry in row['entries']:
            if not isinstance(entry, dict) or not {
                'status', 'kind', 'parent', 'source', 'action', 'target', 'xy'
            } <= entry.keys():
                raise ValueError(f'{key}: invalid entry')
            status, kind, parent, xy = (entry[f] for f in ('status', 'kind', 'parent', 'xy'))
            if parent is not None and (parent not in rows or parent == key):
                raise ValueError(f'{key}: invalid entry parent')
            if kind not in ('tile', 'click', 'service', 'loader', 'startup', 'unresolved'):
                raise ValueError(f'{key}: unknown entry kind')
            if xy is not None and (not isinstance(xy, list) or len(xy) != 2
                                   or any(type(v) is not int for v in xy)
                                   or not (0 <= xy[0] < 1920 and 0 <= xy[1] < 720)):
                raise ValueError(f'{key}: invalid WHD coordinate')
            stream = row.get('stream')
            if status == READY:
                if (kind != 'tile' or stream not in ROOTS or entry['target'] != stream
                        or parent is None or Path(parent).name != 'MenuPopup_GeneralMenuLogic.qml'
                        or xy != list(whd_center(stream))):
                    raise ValueError(f'{key}: invalid existing tile route')
            elif status == CALIBRATED:
                if (kind != 'click' or stream not in ROOTS or parent is None
                        or rows[parent].get('stream') != stream
                        or not entry['target'] or not entry['action']
                        or not entry['source'] or not click_in_item(entry, 'subtract320')):
                    raise ValueError(f'{key}: invalid reviewed app coordinate')
            elif status != 'unproven':
                raise ValueError(f'{key}: unknown entry status')
    if manifest.get('skin_logic_total') != skin_total:
        raise ValueError('SkinLogic denominator mismatch')


def match_screen(rows, needle):
    """Resolve one manifest row by exact path or unique basename."""
    matches = [key for key in rows if needle in (key, Path(key).name)]
    if not matches:
        raise ValueError(f'no screen matches {needle!r}')
    if len(matches) != 1:
        raise ValueError(f'{len(matches)} screens match {needle!r}; use the exact path')
    return matches[0]


def route(manifest, screen):
    """Find a unique runnable path or fail before booting."""
    rows = manifest['screens']
    path = []
    seen = set()
    while screen not in seen:
        seen.add(screen)
        row = rows.get(screen)
        if row is None or row['scope'] != 'tour':
            raise ValueError(f'{screen}: unknown or adjacent screen')
        options = [e for e in row['entries'] if e['status'] in (READY, CALIBRATED)]
        if len(options) != 1:
            raise ValueError(f'{screen}: needs one reviewed NACI entry, found {len(options)}')
        entry = options[0]
        path.append((row, entry))
        if entry['status'] == READY:
            return list(reversed(path))
        screen = entry['parent']
    raise ValueError(f'{screen}: cycle in reviewed routes')


def frame_sha(frame):
    return hashlib.sha256(frame.pixels).hexdigest()


def frame_error(*, row, frame, previous, stream, log, threshold, queued):
    if not queued or stream != row['stream']:
        return 'NACI click rejected or wrong stream'
    if (frame is None or (frame.width, frame.height) != (1920, 720)
            or len(frame.pixels) != 1920 * 720 * 3):
        return 'missing 1920x720 raw frame'
    if previous is not None and (frame.sequence <= previous.sequence or frame.pixels == previous.pixels):
        return 'stale or unchanged frame'
    if BAD_LOG.search(log):
        return 'guest capture or process failure'
    shows = list(SHOW.finditer(log))
    if (not shows or shows[-1][1] != Path(row['qml']).name
            or shows[-1][2] in ('(nil)', '0x0')):
        return 'no current guest requestShow for exact QML filename'
    if str(frame.sequence) not in GL.findall(log, shows[-1].end()):
        return 'no matching post-show guest GL capture sequence'
    if sum(frame.pixels[i:i + 3] != b'\0\0\0' for i in range(0, len(frame.pixels), 3)) < threshold:
        return 'insufficient nonblack pixels'
    return None


def ppm_matches(path, digest, threshold):
    w, h, sha, nonblack = ppm_sha256(path)
    return (w, h, sha) == (1920, 720, digest) and nonblack >= threshold


HOME_PROOFS = ('guest-hmi-carousel-show', 'guest-marker')


def summary_verdict(summary, path):
    """Accept a run only with captured screens and a guest-observed HOME.

    HOME is the stock input command (ClientBroker sltForceInputNotification
    0x20), so the witness must report the guest's reply and a counted
    `requestShow name=MenuPopup_GeneralMenuLogic.qml` above the pre-command
    baseline. `guest-marker` is the alternative; host focus alone is never
    accepted.
    """
    captured = [r['screen'] for r in summary['screen_tour']['captured']]
    if captured != [row['qml'] for row, _ in path] or summary['screen_tour'].get('error'):
        return False, 'captured screens do not match the requested route'
    if summary.get('pass') is not True or summary.get('drawn_page'):
        return False, 'run did not pass or drew an emulator page'
    if not summary.get('detail'):
        return False, 'no tile detail in summary'
    for stream, detail in summary['detail'].items():
        if not (detail.get('home') and detail.get('home_queued')):
            return False, f'{stream}: HOME command not acknowledged by the guest'
        if detail.get('home_proof') not in HOME_PROOFS:
            return False, f'{stream}: HOME not observed by the guest'
    return True, None


class Tour:
    """Drive a linear route inside the already-running tile witness."""
    def __init__(self, path, evidence, threshold, click, send_cmd):
        self.path = path
        self.evidence = evidence
        self.threshold = threshold
        self.click = click
        self.send_cmd = send_cmd
        self.index = 0
        self.results = []
        self.error = None
        self.phase = 'capture'
        self.previous = None
        self.queued = False
        self.request = None
        self.next_request = 0
        self.deadline = None
        self.candidate = None
        self.log_start = 1
        self.log_path = f'/tmp/nac-tile-apps/{path[0][0]["stream"]}.log'

    def tile_click(self, frame, queued):
        self.previous, self.queued = frame, queued

    def poll_log(self, now, console, command):
        if self.request is not None:
            token = f'TOUR_LOG_{self.request}'
            block = re.search(rf'^{token}\n(.*?)^{token}_END$', console, re.M | re.S)
            if block:
                self.request = None
                return block[1]
            if now < self.next_request:
                return None
        self.next_request = now + 2
        self.request = time.monotonic_ns()
        token = f'TOUR_LOG_{self.request}'
        self.send_cmd(f'echo {token}; {command}; echo {token}_END')
        return None

    def step(self, server, now, console):
        """Return True when finished or failed, otherwise let the viewer poll."""
        if self.index == len(self.path) or self.error:
            return True
        if self.deadline is None:
            self.deadline = now + 25
        row, entry = self.path[self.index]
        stream = row['stream']
        frame = server.stream_frames.get(stream)
        if now >= self.deadline or server.focus != stream:
            self.error = getattr(self, 'last_error', None) or 'timeout or app lost focus'
            return True
        if self.phase == 'baseline':
            if not click_in_item(entry, getattr(server, 'click_transform', None)):
                self.error = 'unproven click, incompatible WHD transform or click outside item'
                return True
            count = self.poll_log(now, console, f'wc -l < {self.log_path}')
            if count is None:
                return False
            if not count.strip().isdigit() or frame is None:
                self.error = 'missing guest log baseline or parent frame'
                return True
            self.log_start = int(count.strip()) + 1
            self.previous = frame
            self.queued = self.click(server, *entry['xy'])
            self.phase = 'capture'
            if not self.queued:
                self.error = 'NACI click rejected'
                return True
            return False

        if self.request is None or now >= self.next_request:
            self.candidate = frame
        log = self.poll_log(now, console, f'tail -n +{self.log_start} {self.log_path} | '
                            "grep -aE '^(NAC_HMI_TRACE requestShow|NAC_TOUR_GL_FRAME|"
                            "NAC_RT_CAPTURE_SKIP|NAC_TILE_APP_EXIT)|Segmentation fault|Aborted' | tail -180")
        if log is None:
            return False
        frame = self.candidate
        self.last_error = frame_error(row=row, frame=frame, previous=self.previous,
                                      stream=stream, log=log, threshold=self.threshold,
                                      queued=self.queued)
        if self.last_error:
            return False
        dest = self.evidence / f'{self.index + 1:02d}-{Path(row["qml"]).stem}'
        dest.mkdir()
        ppm = dest / 'screen.ppm'
        ppm.write_bytes(frame.ppm())
        sha = frame_sha(frame)
        if not ppm_matches(ppm, sha, self.threshold):
            self.error = 'saved raw PPM failed dimension, hash or nonblack validation'
            return True
        save_png(frame, dest / 'screen.png')
        (dest / 'guest.log').write_text(log)
        record = {'screen': row['qml'], 'naci_queued': True, 'xy': entry['xy'],
                  'pixel_proof': {'source': 'glReadPixels', 'stream': stream,
                                  'sequence': frame.sequence, 'sha256': sha,
                                  'w': frame.width, 'h': frame.height}}
        (dest / 'screen.json').write_text(json.dumps(record, indent=2) + '\n')
        self.results.append(record)
        self.index += 1
        self.deadline = None
        self.phase = 'baseline'
        return self.index == len(self.path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=ROOT / MANIFEST)
    parser.add_argument('--screen', help='exact QML path from the manifest, or a unique basename')
    parser.add_argument('--evidence', type=Path)
    parser.add_argument('--run', action='store_true', help='explicitly opt in to a guest boot')
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text())
        validate_manifest(manifest)
        if not args.screen and not args.run:
            print(f'{len(manifest["screens"])} rows, {manifest["skin_logic_total"]} SkinLogic files')
            return 0
        path = route(manifest, match_screen(manifest['screens'], args.screen))
        if not args.run:
            print(' -> '.join(row['qml'] for row, _ in path))
            return 0
        if args.evidence is None:
            raise ValueError('--run requires a fresh --evidence directory')
        ev = args.evidence.resolve()
        ev.mkdir(parents=True, exist_ok=False)
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))

    (ev / 'route.json').write_text(json.dumps(path, indent=2) + '\n')
    # Multi-slot gate (owner directive 2026-11-29): the slot's stream ports are
    # shifted by 100*(slot-1); the gate exports NAC_QEMU_SLOT only to THIS
    # process, so pass the choice down explicitly (slot 1 keeps 5555-5561).
    slot = uicontrols_ports.slot_from_env()
    env = dict(os.environ, SIX_TILES=path[0][0]['stream'], SIX_EVIDENCE=str(ev),
               SIX_SCREEN_TOUR=str(ev / 'route.json'), SIX_TILE_RETRIES='0',
               NAC_RT_TRACE_HMI='1', NAC_RT_DBUS_TRACE='0',
               SIX_PORTS=uicontrols_ports.port_range(slot),
               SIX_STREAM_NAMES=uicontrols_ports.stream_names(slot),
               NAC_TILE_PORT_BASE=str(uicontrols_ports.port_base(slot)),
               NAC_RT_HMI_PORT=str(uicontrols_ports.port_base(slot)),
               NAC_RT_APP_PORT_BASE=str(uicontrols_ports.port_base(slot) + 1))
    child = subprocess.run(['sh', str(ROOT / 'tools/qemu_gate.sh'), sys.executable,
                            str(ROOT / 'tools/six_tile_witness.py')], cwd=ROOT, env=env)
    if child.returncode != 0:
        return child.returncode
    try:
        summary = json.loads((ev / 'summary.json').read_text())
        ok, reason = summary_verdict(summary, path)
        if ok:
            return 0
        print(f'screen tour failed: {reason}', file=sys.stderr)
    except (OSError, ValueError, TypeError, KeyError):
        print('screen tour failed: missing or incomplete successful run summary',
              file=sys.stderr)
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
