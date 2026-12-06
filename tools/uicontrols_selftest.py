#!/usr/bin/env python3
"""Offline check of the two acceptance rules this lane has to satisfy (no QEMU).

The gated witnesses decide their verdicts in pure functions:

  * `screen_tour_witness.summary_verdict` — a tour run counts only when every
    captured screen is the requested QML route, the raw frame is the real
    1920x720 guest frame, and HOME was observed by the guest (counted
    `requestShow` above the pre-command baseline), never by host focus.
  * `home_bar_witness.home_chain` / `verdict` — where the stock HOME ladder
    stopped (broker_entry -> ... -> emit_words), labelled with the exact
    shipped callout, and a pass only with the counted show + broker reply=ok.

This script feeds them a PASS summary and NO-CLAIM summaries and asserts the
rules fail closed, so a later runtime run cannot be misread. It builds the
frames in memory (no capture of any real screen is involved).

    python3 tools/uicontrols_selftest.py
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import home_bar_witness as hbw  # noqa: E402
import screen_tour_witness as stw  # noqa: E402
from rt_viewer import Frame  # noqa: E402

MEDIA = 'HMIApplications/Media/qml/MediaHMILib/MEDIA_0001SkinLogic.qml'
CAROUSEL = ('HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/'
            'qml/Carousel/MenuPopup_GeneralMenuLogic.qml')
GL_LOG = '\n'.join((
    'NAC_RT_BRIDGE_LOADED',
    'NAC_HMI_TRACE requestShow name=MENU_0002SkinLogic.qml id=0x7e1',
    'NAC_HMI_TRACE requestShow name=MEDIA_0001SkinLogic.qml id=0x7e2',
    'NAC_TOUR_GL_FRAME seq=77',
))
HOME_LADDER = '\n'.join((
    'NAC_HOME_TRACE loaded=1 pid=42',
    'NAC_HOME_TRACE broker_entry self=0x1 cid=0x2 cmd=32 real=1',
    'NAC_HOME_TRACE force_input self=0x1 cmd=32 real=1',
    'NAC_HOME_TRACE hks_enable self=0x1 cm=0x9 real=1 after=1',
    'NAC_HOME_TRACE trigger_keyboard self=0x9 cmd=32 real=1',
    'NAC_HOME_TRACE trigger_command self=0x9 bytes=00000020 hks=1 real=1',
    'NAC_HOME_TRACE trigger_filters self=0x9 cmd=32 flag=0 real=1',
    'NAC_HOME_TRACE filter_ret cmd=32 flag=0 ret=1',
    'NAC_HOME_TRACE emit_words out=20000000 in=24000000',
))


def media_frame(sequence=77, accent=True):
    """A synthetic 1920x720 'media' frame: enough nonblack pixels (>= 8000)."""
    row = bytes((200, 120, 40) if accent else (90, 90, 90)) * 1920
    pixels = row * 11 + bytes(1920 * 3) * (720 - 11)
    return Frame(sequence=sequence, width=1920, height=720, pixels=pixels)


def tour_path():
    manifest = json.loads((ROOT / 'tools/screen_tour_manifest.json').read_text())
    return stw.route(manifest, MEDIA)


def tour_summary(**over):
    row, _entry = tour_path()[-1]
    detail = {'home': True, 'home_queued': True,
              'home_proof': 'guest-hmi-carousel-show'}
    summary = {'pass': True, 'drawn_page': False,
               'screen_tour': {'captured': [{'screen': customer(row)}],
                               'error': None},
               'detail': {'media': detail}}
    summary.update(over)
    return summary


def customer(row):
    return row['qml'] if isinstance(row, dict) else row


def check_tour():
    path = tour_path()
    problems = []
    ok, reason = stw.summary_verdict(tour_summary(), path)
    if not (ok and reason is None):
        problems.append('honest PASS summary rejected: %s' % reason)

    # The frame rule, against the real MEDIA_0001 row from the manifest.
    row, _entry = path[-1]
    threshold = 8000
    good = media_frame()
    err = stw.frame_error(row=row, frame=good, previous=None, stream='media',
                          log=GL_LOG, threshold=threshold, queued=True)
    if err:
        problems.append('honest tour frame rejected: %s' % err)
    bad = [
        ('no NACI', dict(queued=False)),
        ('wrong stream', dict(stream='apps')),
        ('black frame', dict(frame=Frame(1, 1920, 720, bytes(1920 * 720 * 3)))),
        ('wrong QML in log', dict(log=GL_LOG.replace(
            'name=MEDIA_0001SkinLogic.qml', 'name=MEDIA_0002SkinLogic.qml'))),
        ('no GL seq after show', dict(log='\n'.join(
            line for line in GL_LOG.splitlines()
            if not line.startswith('NAC_TOUR_GL_FRAME')))),
        ('host failure in log', dict(log=GL_LOG + '\nNAC_TILE_APP_EXIT\n')),
        # A same-frame baseline is only stale for a LATER step: the first step
        # of a tile route starts from its own open frame.
        ('stale frame', dict(previous=good, frame=media_frame(sequence=77),
                             previous_step=True)),
        ('empty frame', dict(frame=Frame(1, 1920, 720, bytes(16)))),
    ]
    for name, override in bad:
        kwargs = dict(row=row, frame=good, previous=None, stream='media',
                      log=GL_LOG, threshold=threshold, queued=True)
        kwargs.update(override)
        try:
            error = stw.frame_error(**kwargs)
        except Exception as exc:  # noqa: BLE001 - a crash must not read as a pass
            error = repr(exc)
        if not error:
            problems.append('frame rule accepted %r' % name)

    # ... and the tile's own open frame IS the first step's honest parent.
    err = stw.frame_error(row=row, frame=good, previous=good, stream='media',
                          log=GL_LOG, threshold=threshold, queued=True,
                          previous_step=False)
    if err:
        problems.append('first-step open frame rejected: %s' % err)

    # The HOME half of a tour summary must be guest-observed.
    for name, over in (
            ('host focus only', {'detail': {'media': {'home': True,
                                                      'home_queued': True,
                                                      'home_proof': 'host-focus-only'}}}),
            ('HOME not queued', {'detail': {'media': {'home': True,
                                                      'home_queued': False,
                                                      'home_proof': 'guest-hmi-carousel-show'}}}),
            ('run did not pass', {'pass': False}),
            ('drawn page', {'drawn_page': True})):
        ok, _ = stw.summary_verdict(tour_summary(**over), path)
        if ok:
            problems.append('tour summary accepted %r' % name)
    return problems


def chain_problems():
    problems = []
    chain = hbw.home_chain(HOME_LADDER)
    if not chain['complete'] or chain['guard_drop']:
        problems.append('complete ladder not recognised')
    if chain['hks_after'] != '1':
        problems.append('stock HK enable byte not read back')
    # The discriminator the brief asks for: the command stopped before the
    # filters (hks byte 0 -> the shipped 'HKs disabled because of event guard').
    stopped = HOME_LADDER.split('NAC_HOME_TRACE trigger_keyboard')[0].replace(
        'after=1', 'after=0') + 'qWarning: HKs disabled because of event guard.\n'
    chain = hbw.home_chain(stopped)
    if chain['complete']:
        problems.append('an incomplete ladder was reported complete')
    if not chain['guard_drop']:
        problems.append('the guard drop callout was not recorded')
    if chain['stages']['trigger_filters'] or chain['stages']['filter_ret']:
        problems.append('filters counted although they never ran')
    # No log at all: nothing may be claimed.
    empty = hbw.home_chain('')
    if empty['complete'] or empty['stages'][next(iter(empty['stages']))]:
        problems.append('empty log produced a chain')
    return problems


def barrier_problems():
    """HOME is not accepted while it is still blocked (no counted show)."""
    problems = []
    blocked = hbw.verdict(tile='media', boot=True, tile_ack=True, tile_frame=True,
                          tile_focus=True, home_ack=True, home_focus_hmi=True,
                          guest_home_show=False, home_attempted=True,
                          home_reply_ok=True)
    if blocked['pass'] or 'guest_home_show' not in blocked['missing']:
        problems.append('HOME accepted without a counted carousel show')
    if blocked['home_proof'] != 'host-focus-only':
        problems.append('a focus-only HOME was not labelled as such')
    good = hbw.verdict(tile='media', boot=True, tile_ack=True, tile_frame=True,
                       tile_focus=True, home_ack=True, home_focus_hmi=True,
                       guest_home_show=True, home_attempted=True,
                       home_reply_ok=True)
    if not good['pass'] or good['home_proof'] != 'guest-hmi-carousel-show':
        problems.append('a fully proved HOME run was not a pass')
    broker_fail = hbw.verdict(tile='media', boot=True, tile_ack=True,
                              tile_frame=True, tile_focus=True, home_ack=True,
                              home_focus_hmi=True, guest_home_show=True,
                              home_attempted=True, home_reply_ok=False)
    if broker_fail['pass']:
        problems.append('a failed broker reply was accepted')
    return problems


def main() -> int:
    problems = (check_tour() + chain_problems() + barrier_problems())
    for problem in problems:
        print('FAIL ' + problem)
    if problems:
        return 1
    print('uicontrols selftest: tour rule, HOME chain and HOME barrier are '
          'fail-closed; PASS + NO-CLAIM cases behave as documented')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
