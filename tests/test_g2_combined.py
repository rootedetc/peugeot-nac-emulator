#!/usr/bin/env python3
"""Offline tests for tools/g2_combined.py — no QEMU, no guest, no firmware.

The G2 combined witness is the gate that turns "the tile opened" and "HOME
came back" into one claim per tile. Every way it can be fooled is pinned here
against synthetic consoles and PNGs:

  * green: a real frame + one dispatch + delta 1 + a fresh carousel is the
    ONLY pass, and it writes {open, home, evidence} with exit 0;
  * console artefacts: an echoed command, a torn record line, a second
    dispatch, a crash inside the HOME window, a stale (pre-dispatch) carousel
    frame, a zero delta — each is red with its own named reason;
  * open artefacts: below-threshold pixels, no bridge/GL marker, capture skip,
    a frame from another stream, a truncated PNG, a missing sha256;
  * the all-six summary: PASS only when all six have both fields green; nav is
    separate and can neither mask nor be masked; a missing or self-inconsistent
    tile is not green;
  * the per-tile report refuses a long evidence dir (QMP socket limit) before
    any boot.

The guest records are produced by the same shapes ``home_witness`` parses (the
formats are imported, not re-typed where it matters).
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
import zlib
import struct
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import g2_combined as G  # noqa: E402
import home_witness as H  # noqa: E402

TOK = 'c0ffee77'
TILE = 'apps'

# The imported witness caches its selection and creates its evidence directory.
# Keep its initial configuration temporary without leaking environment changes.
_evidence = tempfile.TemporaryDirectory(prefix='g2-import-')
with patch.dict(os.environ, SIX_TILES=TILE, SIX_EVIDENCE=_evidence.name):
    import six_tile_witness as SIX  # noqa: E402


# --------------------------------------------------------------------------
# synthetic guest records (the shapes home_witness prints/parses)
# --------------------------------------------------------------------------
def baseline_text(token=TOK, count=1, *, speak=True, end=True):
    s = f'{H.MARK} {token} BEGIN BASELINE\n'
    if speak:
        s += f'{H.MARK} {token} SPEAK BASELINE\n'
    s += f'{H.MARK} {token} PAYLOAD BASELINE show_count={count}\n'
    if end:
        s += f'{H.MARK} {token} END BASELINE\n'
    return s


def dispatch_text(token=TOK, *, sent='1', cmd='36', reply='ok', end=True,
                  inject_count=1):
    s = f'{H.MARK} {token} BEGIN DISPATCH\n'
    s += f'{H.MARK} {token} SPEAK DISPATCH\n'
    s += f'{H.MARK} {token} PAYLOAD DISPATCH inject_count={inject_count}\n'
    s += (f'{H.MARK} {token} PAYLOAD DISPATCH spec=NAC_TILE_HOME_CMD_SPEC|'
          f'dest=org.ovip.uifwk|path=/Public/Broker|'
          f'method=sltForceInputNotification|command={cmd}\n')
    s += (f'{H.MARK} {token} PAYLOAD DISPATCH cmd=NAC_TILE_HOME_CMD|sent={sent}|'
          f'command={cmd}|client=HMIInternalApplication|reply={reply}\n')
    if end:
        s += f'{H.MARK} {token} END DISPATCH\n'
    return s


def verify_text(token=TOK, *, show=2, injects=1, crash=0, sigs=0, probe=0):
    s = f'{H.MARK} {token} BEGIN VERIFY\n'
    s += f'{H.MARK} {token} SPEAK VERIFY\n'
    for key, val in (('show_count', show), ('hmi_log_crash', crash),
                     ('hmi_log_sigs', sigs), ('master_injects', injects),
                     ('probe_markers', probe)):
        s += f'{H.MARK} {token} PAYLOAD VERIFY {key}={val}\n'
    return s + f'{H.MARK} {token} END VERIFY\n'


def torn_verify_text(token=TOK, show=2):
    """The VERIFY block as the 2026-12-09 drive witness snapshot read it:
    BEGIN/SPEAK/show_count/hmi_log_crash/hmi_log_sigs, then nothing yet."""
    return (f'{H.MARK} {token} BEGIN VERIFY\n'
            f'{H.MARK} {token} SPEAK VERIFY\n'
            f'{H.MARK} {token} PAYLOAD VERIFY show_count={show}\n'
            f'{H.MARK} {token} PAYLOAD VERIFY hmi_log_crash=0\n'
            f'{H.MARK} {token} PAYLOAD VERIFY hmi_log_sigs=0\n')


GREEN_CONSOLE = (baseline_text() + dispatch_text() + verify_text())


# --------------------------------------------------------------------------
# fakes: a stream frame, a server, and a frame writer
# --------------------------------------------------------------------------
class Frame:
    def __init__(self, nonblack_px=200000, width=1920, height=720, seq=1):
        px = bytearray(width * height * 3)
        n = min(nonblack_px, width * height)
        for i in range(n):
            px[i * 3:i * 3 + 3] = b'\x30\x30\x30'
        self.width, self.height = width, height
        self.pixels = bytes(px)
        self.sequence = seq

    def ppm(self):
        return b'P6\n%d %d\n255\n' % (self.width, self.height) + self.pixels


class StreamState:
    def __init__(self, frame, frame_t):
        self.latest = frame
        self.frame_t = frame_t
        self.last_rx = frame_t
        self.connection_frames = 10


class FakeServer:
    def __init__(self, frame_t, nonblack=200000, composite=None):
        self.hmi = Frame(nonblack)
        self.state = StreamState(self.hmi, frame_t)
        self._streams = {'hmi': self.state}
        self.latest_frame = composite if composite is not None else self.hmi
        self.focus = TILE
        self.frames = {TILE: Frame(nonblack, seq=7)}

    @property
    def stream_frames(self):
        return dict(self.frames)

    def set_focus(self, name):
        self.focus = name
        return name

    def save_png(self, path):
        Path(path).write_bytes(png_bytes(1920, 720))

    def queue_input(self, kind, x, y):
        return True

    def can_queue(self, x, y):
        return True

    def deliver(self, n=1):
        """The HMI stream delivered `n` more frames after the dispatch."""
        self.state.connection_frames += n


def png_bytes(width=1920, height=720, colour=b'\x30\x30\x30'):
    rows = bytearray()
    for _ in range(height):
        rows.append(0)
        rows += colour * width

    def chunk(t, b):
        return (struct.pack('>I', len(b)) + t + b
                + struct.pack('>I', zlib.crc32(t + b) & 0xFFFFFFFF))
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(bytes(rows), 6))
            + chunk(b'IEND', b''))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(self.enterContext(tempfile.TemporaryDirectory(prefix='g2t-')))
        self.ev = self.tmp / 'ev'
        self.ev.mkdir()
        self.run_dir = self.tmp / 'run'
        self.run_dir.mkdir()
        self.enterContext(patch.dict(os.environ, SIX_TILES=TILE,
                                    SIX_EVIDENCE=str(self.ev), G2_APP_WAIT='300'))
        # the staged-helper marker is a CONSOLE marker: six_tile_witness.hw_ready
        # matches it in the string the caller passes as `console` (this
        # fixture's) AND records the fact in six_tile_witness.STATE
        self.w = G.G2Witness(tile=TILE, ev=self.ev)
        self.w.run_dir = str(self.run_dir)
        (self.run_dir / 'console.log').write_text('')
        import six_tile_witness as SIX  # noqa: PLC0415
        self.enterContext(patch.dict(SIX.STATE))
        SIX.STATE['run_dir'] = str(self.run_dir)

    # -- console -----------------------------------------------------------
    def set_console(self, text):
        (self.run_dir / 'console.log').write_text(text)
        return text

    def console_path(self, text):
        (self.run_dir / 'console.log').write_text(text)

    def run_home(self, *, server, start_t=100.0, console_for,
                 max_ticks=80):
        """Drive stage 3 with a console built from what has been SENT so far.

        ``console_for(sent_list)`` returns the console text that the guest
        would have produced for those commands — artefacts included. The clock
        advances 1 s per tick, so the dispatch time is the tick it happened on.
        """
        st = {'stage': 3, 't0': 0.0}
        # six_tile_witness.hw_ready keeps its own retry bookkeeping in a dict;
        # a fresh one per run keeps runs independent (and a stale 'gave up'
        # marker from another run from leaking in)
        import six_tile_witness as SIX  # noqa: PLC0415
        SIX.STATE.pop('_hw', None)
        now = 1000.0
        for _ in range(max_ticks):
            now += 1.0
            # the fixture console is also six_tile_witness's console dir
            self.console_path(console_for(list(self.w.sent)))
            if st.get('hw_disp_sent') and not st.get('g2_delivered'):
                # the HMI answers the stock command with its own new carousel
                # frame; a server that cannot do that stays stale (red)
                if getattr(server, 'honest_carousel', True):
                    server.deliver()
                    server.state.frame_t = now     # the frame arrives NOW
                st['g2_delivered'] = True
            before = len(self.w.sent)
            rc = self.w.step_home(now, st, self.console_text(), {})
            if rc is not None:
                return rc
            if len(self.w.sent) > before or st.get('hw_stage_ok'):
                self.console_path(console_for(list(self.w.sent)))
            if now > 1000.0 + float(os.environ.get('G2_TICK_GUARD', '400')):
                # a stage that never converges is a bug, not an evidence gap
                raise AssertionError(
                    'stage did not converge after %d ticks; stage state=%r'
                    % (max_ticks, {k: v for k, v in st.items()
                                   if k != 'hw_retried'}))
        return None

    def console_text(self):
        try:
            return (self.run_dir / 'console.log').read_text()
        except OSError:
            return ''

    def report(self):
        return json.loads((self.ev / G.REPORT_NAME).read_text())

    def written_open_png(self):
        png = self.ev / '01-apps-open.png'
        png.write_bytes(png_bytes())
        return {'png': str(png), 'ppm': str(png.with_suffix('.ppm')),
                'sha256': 'ab' * 32, 'w': 1920, 'h': 720, 'stream': TILE}


# --------------------------------------------------------------------------
def honest_console(sent, *, token=None, dispatch=None, verify=None,
                   baseline=None, extra=''):
    """A console that shows exactly what the guest did for the commands sent.

    ``token`` is the run token (the records must carry it: another run's token
    is ignored by design, which is what makes the pairing artefact-free).
    """
    tok = token or TOK
    text = 'HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n'
    baseline_sent = ["BEGIN 'BASELINE'" in c for c in sent]
    if any(baseline_sent):
        text += baseline if baseline is not None else baseline_text(token=tok)
    if any('nac-home-inject.sh' in c for c in sent) or any(
            'BEGIN \'DISPATCH\'' in c for c in sent):
        # the dispatch record is the second `mk` block that went out
        # (echoed command lines are never records)
        text += dispatch if dispatch is not None else dispatch_text(token=tok)
    if any('VERIFY' in c for c in sent):
        text += verify if verify is not None else verify_text(token=tok)
    return text + extra


class GreenPath(Base):
    def green_console(self, sent, token=None):
        """The console as it looks after this tick's command executed."""
        return honest_console(sent, token=token or self.w.hw_token)

    def test_green_is_the_only_pass(self):
        disp_t = 100.0
        server = FakeServer(frame_t=disp_t + 5, nonblack=180000)
        self.w.server = server
        # the tile frame was captured (OPEN) before HOME
        self.w.open_ready = True
        self.w.open_report_row = {'open': True, 'reasons': []}
        self.w.open_info = self.written_open_png()
        rc = self.run_home(server=server, console_for=self.green_console)
        self.assertEqual(rc, 0, self.report())
        rep = self.report()
        self.assertTrue(rep['open'])
        self.assertTrue(rep['home'])
        self.assertTrue(rep['g2_pass'])
        self.assertEqual(rep['verdict'], 'pass')
        self.assertEqual(rep['vehicle_tested'], False)
        self.assertEqual(rep['installable'], False)
        self.assertEqual(rep['evidence']['open_png_sha256'],
                         self.w.open_info['sha256'])
        self.assertTrue(rep['evidence']['open_png_checked'])
        self.assertTrue(rep['evidence']['home_png_checked'])
        # exactly one stock dispatch went out
        self.assertEqual(self.w.hw_dispatch_n, 1)
        dispatches = [c for c in self.w.sent if 'nac-home-inject.sh' in c]
        self.assertEqual(len(dispatches), 1)

    def red(self, console_for, *, frame_t=105.0, nonblack=180000):
        server = FakeServer(frame_t=frame_t, nonblack=nonblack)
        server.honest_carousel = False          # a still that never refreshes
        self.w.server = server
        self.w.open_ready = True
        self.w.open_report_row = {'open': True, 'reasons': []}
        self.w.open_info = self.written_open_png()
        w = self.w
        # the records must carry THIS run's token (the fixture token is a
        # placeholder until the witness mints its own)
        rc = self.run_home(
            server=server, max_ticks=420,
            console_for=lambda sent, _c=console_for: _c(sent, token=w.hw_token))
        self.assertIsNotNone(rc, 'the HOME stage must reach a verdict')
        rep = self.report()
        self.assertFalse(rep['home'], rep)
        self.assertFalse(rep['g2_pass'])
        return rep


class SilentPngServer(FakeServer):
    """rt_viewer.save_png with no composited frame: writes nothing, no error."""

    def save_png(self, path):
        return None


class ExplodingPngServer(FakeServer):
    def save_png(self, path):
        raise OSError('no space left on device')


class HomePngEvidence(Base):
    """A green HOME proof must come with the carousel PNG it claims."""

    def green_console(self, sent):
        return honest_console(sent, token=self.w.hw_token)

    def run_case(self, server):
        self.w.server = server
        # the tile frame was captured (OPEN) before HOME
        self.w.open_ready = True
        self.w.open_report_row = {'open': True, 'reasons': []}
        self.w.open_info = self.written_open_png()
        rc = self.run_home(server=server, console_for=self.green_console)
        self.assertIsNotNone(rc, 'the HOME stage must reach a verdict')
        self.assertEqual(rc, 1)
        rep = self.report()
        self.assertFalse(rep['home'], rep)
        self.assertFalse(rep['g2_pass'])
        self.assertFalse(rep['evidence']['home_png_checked'])
        self.assertIn('missing-carousel-png (rejected)', rep['home_proof'])
        self.assertTrue(any('HOME carousel screenshot' in r
                            for r in rep['home_reasons']), rep['home_reasons'])
        return rep

    def test_silent_save_is_not_a_home_pass(self):
        self.run_case(SilentPngServer(frame_t=105.0, nonblack=180000))

    def test_existing_png_is_refused_kept_and_not_evidence(self):
        stale = self.ev / '01-apps-home.png'
        original = png_bytes()
        stale.write_bytes(original)
        # a server that WOULD write: the refusal, not a silent save, must keep
        # the earlier evidence intact
        rep = self.run_case(FakeServer(frame_t=105.0, nonblack=180000))
        self.assertEqual(stale.read_bytes(), original,
                         'earlier evidence must stay byte-for-byte intact')
        self.assertTrue(any('already exists' in r and 'fresh evidence dir' in r
                            for r in rep['home_reasons']),
                        rep['home_reasons'])

    def test_save_exception_is_not_a_home_pass(self):
        rep = self.run_case(ExplodingPngServer(frame_t=105.0, nonblack=180000))
        self.assertTrue(any('not saved' in r for r in rep['home_reasons']),
                        rep['home_reasons'])


class ConsoleArtefacts(GreenPath):
    """The ways a console can look like HOME without the guest having acted."""

    def test_double_dispatch_is_red(self):
        def tour(sent, token):
            return honest_console(sent, token=token,
                                  dispatch=dispatch_text(token=token)
                                  + dispatch_text(token=token))
        rep = self.red(tour)
        self.assertTrue(any('dispatch blocks=2' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_master_double_inject_is_red(self):
        # the injector's own block says it ran twice: still a double dispatch
        def tour(sent, token):
            return honest_console(sent, token=token,
                                  dispatch=dispatch_text(token=token,
                                                         inject_count=2),
                                  verify=verify_text(token=token, injects=2))
        rep = self.red(tour)
        self.assertTrue(any('double dispatch' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_echoed_command_text_is_not_a_record(self):
        def tour(sent, token):
            del token
            # the console only ever carries the ECHO of the commands
            return ('HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n'
                    + '\n'.join(sent) + '\n'
                    + 'NAC_TILE_HOME_CMD sent=1 command=36 '
                      'client=HMIInternalApplication reply=ok\n')
        rep = self.red(tour)
        self.assertTrue(any('blocks=0' in r for r in rep['home_reasons']),
                        rep['home_reasons'])

    def test_torn_record_line_is_red(self):
        def tour(sent, token):
            torn = baseline_text(token=token).replace(
                f'{H.MARK} {token} BEGIN BASELINE',
                f'{H.MARK} {token} BEGI')
            return honest_console(sent, token=token, baseline=torn)
        rep = self.red(tour)
        self.assertTrue(any('baseline blocks=0' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_crash_inside_the_home_window_is_red(self):
        def tour(sent, token):
            return honest_console(
                sent, token=token,
                dispatch=dispatch_text(token=token)
                + 'NAC_RT_CRASH sig=11 pc=0x1\n')
        rep = self.red(tour)
        self.assertTrue(any('NAC_RT_CRASH' in r for r in rep['home_reasons']),
                        rep['home_reasons'])
        self.assertTrue(any('crash line(s) since the dispatch' in r
                            for r in rep['home_reasons'])
                        or any('NAC_RT_CRASH' in r for r in rep['home_reasons']),
                        rep['home_reasons'])

    def test_hmi_log_crash_is_red(self):
        def tour(sent, token):
            return honest_console(sent, token=token,
                                  verify=verify_text(token=token, crash=1))
        rep = self.red(tour)
        self.assertTrue(any('HMI log carries' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_zero_delta_is_red(self):
        def tour(sent, token):
            return honest_console(sent, token=token,
                                  baseline=baseline_text(token=token, count=2),
                                  verify=verify_text(token=token, show=2))
        rep = self.red(tour)
        self.assertTrue(any('no new counted carousel requestShow' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_no_output_reply_is_red(self):
        def tour(sent, token):
            return honest_console(sent, token=token,
                                  dispatch=dispatch_text(token=token,
                                                         reply='no-output'))
        rep = self.red(tour)
        self.assertTrue(any('did not acknowledge' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_stale_carousel_frame_is_red(self):
        # the newest HMI frame predates the dispatch: it cannot be a return
        rep = self.red(self.green_console, frame_t=90.0)
        self.assertTrue(any('no HMI frame newer' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_below_threshold_carousel_is_red(self):
        rep = self.red(self.green_console, nonblack=1000)
        self.assertTrue(any('below HOME threshold' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_a_second_dispatch_is_refused_by_the_witness(self):
        self.w.hw_token = TOK
        self.w.hw_stage_done = True
        self.w.hw_stage_ok = True
        st = {'stage': 3, 't0': 0.0}
        self.console_path(baseline_text(token=self.w.hw_token))
        self.w.step_home(10.0, st, self.console_text(), {})  # baseline cmd
        self.w.step_home(11.0, st, self.console_text(), {})  # dispatch #1
        self.assertEqual(self.w.hw_dispatch_n, 1)
        st.pop('hw_disp_sent')                               # a retry
        with self.assertRaises(RuntimeError):                # = a 2nd press
            self.w._dispatch(st, 12.0)

    def test_waits_for_each_helper_ack_before_sending_baseline(self):
        st = {'stage': 3, 't0': 0.0}
        self.w.step_home(10.0, st, '', {})
        self.assertEqual(self.w.sent, [H.stage_commands()[0]])
        self.w.step_home(11.0, st, '', {})
        self.assertEqual(len(self.w.sent), 1)

        one_ack = self.set_console('HOME_WIT_STAGE_WIT_OK\n')
        self.w.step_home(12.0, st, one_ack, {})
        self.assertEqual(self.w.sent, list(H.stage_commands()))
        self.w.step_home(13.0, st, one_ack, {})
        self.assertEqual(len(self.w.sent), 2)

        both_acks = self.set_console(one_ack + 'HOME_WIT_STAGE_INJ_OK\n')
        self.w.step_home(14.0, st, both_acks, {})
        self.w.step_home(15.0, st, both_acks, {})
        self.assertEqual(self.w.sent[-1], H.baseline_command(self.w.hw_token))

    def test_helpers_that_never_stage_fail_the_tile_closed(self):
        server = FakeServer(frame_t=105.0)
        self.w.server = server
        self.w.open_ready = True
        self.w.open_report_row = {'open': True, 'reasons': []}
        self.w.open_info = self.written_open_png()
        # a guest that never echoes the staging markers (or a baseline)
        rc = self.run_home(server=server, max_ticks=420,
                           console_for=lambda sent: '')
        self.assertIsNotNone(rc, 'the stage must still reach a closed verdict')
        rep = self.report()
        self.assertEqual(rc, 1, rep)
        self.assertFalse(rep['home'])
        self.assertIn('home_witness helpers not staged', rep['home_reasons'])
        # and no stock dispatch was sent without its helpers
        self.assertFalse(any('nac-home-inject.sh' in c for c in self.w.sent))

    def test_reverse_order_discriminator_never_passes(self):
        w = G.G2Witness(tile=TILE, ev=self.ev, reverse_home=True)
        w.run_dir = str(self.run_dir)
        server = FakeServer(frame_t=105.0)
        w.server = server
        w.open_ready = True
        w.open_report_row = {'open': True, 'reasons': []}
        w.open_info = self.written_open_png()

        def console_for(sent, token):
            # the discriminator reads its baseline AFTER the dispatch, so the
            # post-HOME count is the "baseline" and the delta cannot point at
            # the HOME command
            return honest_console(sent, token=token,
                                  baseline=baseline_text(token=token, count=2))

        st = {'stage': 3, 't0': 0.0}
        rc = None
        for i in range(420):
            now = 1000.0 + i
            self.console_path(console_for(list(w.sent), w.hw_token))
            if (getattr(server, 'frames_after_dispatch_only', False)
                    and st.get('hw_disp_sent')
                    and not st.get('g2_delivered')):
                server.deliver()
                server.state.frame_t = now
                st['g2_delivered'] = True
            before = len(w.sent)
            rc = w.step_home(now, st, self.console_text(), {})
            if rc is not None:
                break
            if len(w.sent) > before or st.get('hw_stage_ok'):
                self.console_path(console_for(list(w.sent), w.hw_token))
        self.assertIsNotNone(rc, 'the discriminator run must reach a verdict')
        rep = json.loads((self.ev / G.REPORT_NAME).read_text())
        self.assertFalse(rep['home'], rep)
        self.assertFalse(rep['g2_pass'])
        self.assertTrue(any('reverse-order' in r for r in rep['home_reasons']),
                        rep['home_reasons'])
        self.assertEqual(w.sent[:2], [H.dispatch_command(w.hw_token, '36'),
                                     H.baseline_command(w.hw_token)])


class VerifyReadRace(Base):
    """2026-12-09 drive: the VERIFY block arrives line by line.

    The drive verdict was taken as soon as show_count had arrived (the
    carousel was counted and rendered), so it read a torn block: home=False
    with 'verify block torn' / 'master inject count missing or garbled'
    although the FINAL console contained the complete block. The fix waits
    (bounded) for the block's END and re-reads the console for the verdict.
    """

    def setUp(self):
        super().setUp()
        self.w.open_ready = True
        self.w.open_report_row = {'open': True, 'reasons': []}
        self.w.open_info = self.written_open_png()
        self.server = FakeServer(frame_t=105.0, nonblack=180000)
        self.w.server = self.server

    def console_steps(self, *, injects=1, torn_ticks=4, inject_count=1):
        """console_for(): a torn VERIFY for ``torn_ticks`` calls, then complete."""
        state = {'n': 0}

        def tour(sent, _tok=None):
            tok = self.w.hw_token
            text = honest_console(
                sent, token=tok, verify='',
                dispatch=dispatch_text(token=tok, inject_count=inject_count))
            if any('VERIFY' in c for c in sent):
                state['n'] += 1
                if state['n'] <= torn_ticks:
                    return text + torn_verify_text(tok)
                return text + verify_text(token=tok, injects=injects)
            return text
        return tour

    def test_waits_for_end_verify_and_passes_from_the_final_block(self):
        rc = self.run_home(server=self.server,
                           console_for=self.console_steps())
        self.assertEqual(rc, 0, self.report())
        rep = self.report()
        self.assertTrue(rep['home'], rep['home_reasons'])
        self.assertEqual(rep['home_verdict']['verify']['master_injects_whole_log'], 1)
        self.assertEqual(rep['home_proof'], 'counted-requestShow-1')

    def test_genuinely_torn_final_console_is_no_claim(self):
        def tour(sent, _tok=None):
            tok = self.w.hw_token
            text = honest_console(sent, token=tok, verify='')
            if any('VERIFY' in c for c in sent):
                return text + torn_verify_text(tok)
            return text
        import six_tile_witness as SIX  # noqa: PLC0415
        with patch.object(H, 'HOME_SETTLE', 1), patch.object(SIX, 'HOME_WAIT', 1):
            rc = self.run_home(server=self.server, console_for=tour)
        self.assertEqual(rc, 1, self.report())
        rep = self.report()
        self.assertFalse(rep['home'])
        self.assertTrue(any('verify block torn' in r
                            for r in rep['home_reasons']), rep['home_reasons'])

    def test_complete_final_block_names_its_own_reason_not_the_race(self):
        # Drive-shaped: the final block is complete, but the injector ran twice
        # (inject_count=2). The windowed double-dispatch rule keeps it
        # no-claim; what must disappear is the TORN reason.
        rc = self.run_home(server=self.server,
                           console_for=self.console_steps(injects=2,
                                                          inject_count=2))
        self.assertEqual(rc, 1, self.report())
        rep = self.report()
        self.assertFalse(rep['home'])
        self.assertTrue(any('double dispatch' in r
                            for r in rep['home_reasons']), rep['home_reasons'])
        self.assertFalse(any('verify block torn' in r
                             for r in rep['home_reasons']), rep['home_reasons'])


# --------------------------------------------------------------------------
class OpenGate(Base):
    def frame(self, **over):
        base = {'w': 1920, 'h': 720, 'stream': TILE, 'sha256': 'ab' * 32}
        base.update(over)
        return base

    def test_green(self):
        rep = G.open_report(pixels=9000, threshold=2000, bridge_loaded=True,
                            gl_swap=True, capture_skip=False,
                            frame=self.frame(), tile=TILE)
        self.assertTrue(rep['open'])
        self.assertEqual(rep['reasons'], [])

    def test_below_threshold(self):
        rep = G.open_report(pixels=10, threshold=2000, bridge_loaded=True,
                            gl_swap=True, capture_skip=False,
                            frame=self.frame(), tile=TILE)
        self.assertFalse(rep['open'])
        self.assertTrue(any('below open threshold' in r for r in rep['reasons']))

    def test_no_bridge_marker(self):
        rep = G.open_report(pixels=9000, threshold=2000, bridge_loaded=False,
                            gl_swap=True, capture_skip=False,
                            frame=self.frame(), tile=TILE)
        self.assertFalse(rep['open'])
        self.assertTrue(any('BRIDGE_LOADED' in r for r in rep['reasons']))

    def test_no_gl_swap(self):
        rep = G.open_report(pixels=9000, threshold=2000, bridge_loaded=True,
                            gl_swap=False, capture_skip=False,
                            frame=self.frame(), tile=TILE)
        self.assertFalse(rep['open'])
        self.assertTrue(any('GLDIAG' in r for r in rep['reasons']))

    def test_capture_skip(self):
        rep = G.open_report(pixels=9000, threshold=2000, bridge_loaded=True,
                            gl_swap=True, capture_skip=True,
                            frame=self.frame(), tile=TILE)
        self.assertFalse(rep['open'])
        self.assertTrue(any('CAPTURE_SKIP' in r for r in rep['reasons']))

    def test_foreign_stream(self):
        rep = G.open_report(pixels=9000, threshold=2000, bridge_loaded=True,
                            gl_swap=True, capture_skip=False,
                            frame=self.frame(stream='media'), tile=TILE)
        self.assertFalse(rep['open'])
        self.assertTrue(any('is not this tile' in r for r in rep['reasons']))

    def test_missing_sha256(self):
        rep = G.open_report(pixels=9000, threshold=2000, bridge_loaded=True,
                            gl_swap=True, capture_skip=False,
                            frame=self.frame(sha256=None), tile=TILE)
        self.assertFalse(rep['open'])
        self.assertTrue(any('no sha256' in r for r in rep['reasons']))

    def test_wrong_geometry(self):
        rep = G.open_report(pixels=9000, threshold=2000, bridge_loaded=True,
                            gl_swap=True, capture_skip=False,
                            frame=self.frame(w=800, h=480), tile=TILE)
        self.assertFalse(rep['open'])
        self.assertTrue(any('not 1920x720' in r for r in rep['reasons']))

    def test_png_checks(self):
        png = self.ev / 'x.png'
        png.write_bytes(b'\x89PNG\r\n\x1a\n' + b'x')
        probs = G.png_problems(png, 'ab' * 32)
        self.assertTrue(any('bytes (<' in p for p in probs), probs)
        self.assertEqual(G.png_problems(png, None), ['frame has no sha256'])
        self.assertEqual(G.png_problems(self.ev / 'nope.png', 'ab' * 32),
                         ['PNG %s missing' % (self.ev / 'nope.png')])
        png.write_bytes(png_bytes())
        self.assertEqual(G.png_problems(png, 'ab' * 32), [])
        missing = self.ev / 'nope.png'
        self.assertEqual(G.carousel_png_problems(missing),
                         ['HOME carousel screenshot %s missing' % missing])
        self.assertEqual(G.carousel_png_problems(png), [])

    def test_open_report_captures_the_stream_frame_not_the_composite(self):
        composite = Frame(1)
        server = FakeServer(frame_t=10.0, composite=composite)
        info = G.capture_stream_png(server.stream_frames[TILE], TILE,
                                    self.ev / '01-apps-open.png')
        self.assertIsNotNone(info)
        self.assertEqual(info['stream'], TILE)
        self.assertEqual(info['sha256'],
                         G.hashlib.sha256(server.frames[TILE].pixels).hexdigest())
        self.assertNotEqual(info['sha256'],
                            G.hashlib.sha256(composite.pixels).hexdigest())
        self.assertTrue(Path(info['png']).exists())
        self.assertIsNone(G.capture_stream_png(server.stream_frames.get('phone'), 'phone',
                                               self.ev / 'x.png'))


# --------------------------------------------------------------------------
class ReportShape(Base):
    def row(self, **over):
        row = G.tile_outcome(open_ok=True, open_reasons=[],
                             home_verdict={'home': True, 'home_proof':
                                           'counted-requestShow-1',
                                           'show_delta': 1, 'fail_closed': []},
                             helper_stage_ok=True)
        row.update(over)
        return row

    def test_tile_outcome_stage_failure_is_red(self):
        row = G.tile_outcome(open_ok=True, open_reasons=[],
                             home_verdict={'home': True, 'fail_closed': []},
                             helper_stage_ok=False)
        self.assertFalse(row['home'])
        self.assertIn('home_witness helpers not staged', row['home_reasons'])

    def test_tile_outcome_missing_home_verdict_is_red(self):
        row = G.tile_outcome(open_ok=True, open_reasons=[],
                             home_verdict=None, helper_stage_ok=True)
        self.assertFalse(row['home'])
        self.assertFalse(row['pass'])
        self.assertTrue(any('never ran' in r for r in row['home_reasons']))

    def test_run_report_nav_is_separate(self):
        red = G.tile_outcome(open_ok=False, open_reasons=['no frame'],
                             home_verdict=None, helper_stage_ok=False)
        rep = G.run_report('nav', red)
        self.assertEqual(rep['verdict'], 'separate:nav')
        self.assertFalse(rep['g2_pass'])
        self.assertEqual(G.exit_code(rep), 1)

    def test_exit_codes(self):
        green = G.run_report(TILE, self.row())
        self.assertEqual(G.exit_code(green), 0)
        red = G.run_report(TILE, G.tile_outcome(
            open_ok=False, open_reasons=['x'], home_verdict=None,
            helper_stage_ok=False))
        self.assertEqual(G.exit_code(red), 1)


# --------------------------------------------------------------------------
class AllSix(unittest.TestCase):
    def row(self, open_=True, home=True, verdict=None, g2_pass=None):
        rep = G.run_report('media', {'open': open_, 'home': home,
                                     'open_reasons': [], 'home_reasons': [],
                                     'home_proof': 'counted-requestShow-1',
                                     'show_delta': 1}) if False else None
        return {'open': open_, 'home': home, 'home_proof': 'counted-requestShow-1',
                'show_delta': 1, 'verdict': verdict or ('pass' if open_ and home
                                                        else 'no-claim'),
                'g2_pass': (bool(open_ and home) if g2_pass is None else g2_pass)}

    def full(self, **over):
        rows = {t: self.row() for t in G.TILES}
        rows.update(over)
        return rows

    def test_all_six_green_passes(self):
        s = G.combined_summary(self.full())
        self.assertTrue(s['pass'])
        self.assertEqual(s['separate'], [])

    def test_red_nav_is_reported_separately_and_blocks_pass(self):
        s = G.combined_summary(self.full(nav=self.row(open_=False, home=False,
                                                     verdict='separate:nav')))
        self.assertFalse(s['pass'])
        self.assertEqual(s['separate'], ['nav'])
        self.assertEqual(s['tiles']['nav']['status'], 'separate:nav')

    def test_one_tile_without_home_fails(self):
        s = G.combined_summary(self.full(phone=self.row(home=False)))
        self.assertFalse(s['pass'])
        self.assertEqual(s['tiles']['phone']['status'], 'no-claim')

    def test_one_tile_without_open_fails(self):
        s = G.combined_summary(self.full(drive=self.row(open_=False)))
        self.assertFalse(s['pass'])

    def test_nav_green_counts_as_pass_but_never_masks(self):
        s = G.combined_summary(self.full(nav=self.row()))
        self.assertTrue(s['pass'])
        self.assertEqual(s['tiles']['nav']['status'], 'pass')
        s = G.combined_summary(self.full(nav=self.row(), apps=self.row(home=False)))
        self.assertFalse(s['pass'])

    def test_missing_tile_fails(self):
        rows = self.full()
        rows.pop('settings')
        s = G.combined_summary(rows)
        self.assertFalse(s['pass'])
        self.assertEqual(s['tiles']['settings']['status'], 'missing')

    def test_missing_nav_is_separate_not_a_pass(self):
        rows = self.full()
        rows.pop('nav')
        s = G.combined_summary(rows)
        self.assertFalse(s['pass'])
        self.assertEqual(s['tiles']['nav']['status'], 'separate:nav')

    def test_self_inconsistent_row_is_not_green(self):
        # fields say green but the recorded verdict says otherwise
        s = G.combined_summary(self.full(apps=self.row(verdict='no-claim')))
        self.assertFalse(s['pass'])
        s = G.combined_summary(self.full(apps=self.row(g2_pass=False)))
        self.assertFalse(s['pass'])

    def test_honesty_flags(self):
        s = G.combined_summary(self.full())
        self.assertFalse(s['vehicle_tested'])
        self.assertFalse(s['installable'])


# --------------------------------------------------------------------------
class SummaryCli(unittest.TestCase):
    TOOL = ROOT / 'tools' / 'g2_combined_summary.py'

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='g2s-'))

    def write(self, tile, *, open_=True, home=True, **over):
        d = self.tmp / ('g2-%s' % tile)
        d.mkdir()
        rep = {'tile': tile,
               'verdict': 'separate:nav' if tile == 'nav' and not (open_ and home)
               else ('pass' if open_ and home else 'no-claim'),
               'g2_pass': bool(open_ and home),
               'open': open_, 'home': home,
               'home_proof': 'counted-requestShow-1', 'show_delta': 1,
               'vehicle_tested': False, 'installable': False}
        rep.update(over)
        (d / G.REPORT_NAME).write_text(json.dumps(rep))
        return d

    def run_tool(self, dirs):
        r = subprocess.run([sys.executable, str(self.TOOL)] + [str(d) for d in dirs],
                           capture_output=True, text=True)
        return r

    def test_all_six_pass(self):
        dirs = [self.write(t) for t in G.TILES]
        r = self.run_tool(dirs)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        summary = json.loads(r.stdout.split('G2 ALL ', 1)[1])
        self.assertTrue(summary['pass'])
        self.assertEqual(summary['separate'], [])

    def test_one_red_tile_fails(self):
        dirs = [self.write(t) for t in G.TILES]
        self.write.__func__  # keep flake quiet
        d = self.tmp / 'g2-media'
        (d / G.REPORT_NAME).write_text(json.dumps(
            {'tile': 'media', 'verdict': 'no-claim', 'g2_pass': False,
             'open': True, 'home': False, 'vehicle_tested': False,
             'installable': False}))
        r = self.run_tool(dirs)
        self.assertEqual(r.returncode, 1)

    def test_missing_dir_is_named(self):
        dirs = [self.write(t, open_=(t != 'nav'), home=(t != 'nav'))
                for t in G.TILES if t != 'phone']
        r = self.run_tool(dirs)
        self.assertEqual(r.returncode, 1)
        summary = json.loads(r.stdout.split('G2 ALL ', 1)[1])
        self.assertEqual(summary['tiles']['phone']['status'], 'missing')

    def test_tile_mismatch_is_ignored_with_a_reason(self):
        d = self.write('media')
        (d / G.REPORT_NAME).write_text(json.dumps(
            {'tile': 'phone', 'verdict': 'pass', 'g2_pass': True,
             'open': True, 'home': True, 'vehicle_tested': False,
             'installable': False}))
        r = self.run_tool([d])
        summary = json.loads(r.stdout.split('G2 ALL ', 1)[1])
        self.assertTrue(any('reported twice' in p for p in summary['problems'])
                        or any('missing' in str(summary['tiles'][t])
                               for t in ('media',)), summary)

    def test_no_dirs_usage(self):
        r = self.run_tool([])
        self.assertEqual(r.returncode, 2)


# --------------------------------------------------------------------------
class CliSafety(unittest.TestCase):
    TOOL = ROOT / 'tools' / 'g2_combined.py'

    def test_drive_import_does_not_break_headless_launch(self):
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'tests'))
        env.pop('SIX_TILES', None)
        env.pop('SIX_EVIDENCE', None)
        result = subprocess.run(
            [sys.executable, '-m', 'unittest',
             'test_app_log_finish_tile.FinishTileSelection.test_single_tile_drive_run_targets_drive_not_apps',
             'test_g2_combined.CliSafety.test_headless_launch_runs_the_witness_observer'],
            cwd=ROOT, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_witness_test_imports_do_not_leak_environment(self):
        code = '''\
import importlib, os
before = dict(os.environ)
for name in ('test_app_log_finish_tile', 'test_b23_dup_dump_cmd',
             'test_nav_acceptance', 'test_g2_combined'):
    importlib.import_module(name)
    assert dict(os.environ) == before, name
'''
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'tests'))
        env.pop('SIX_TILES', None)
        env.pop('SIX_EVIDENCE', None)
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env=env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_boot_fixtures_restore_process_hooks(self):
        code = '''\
import io, os, sys, unittest
import test_g2_combined as test
import run_visible_emu, six_tile_witness
env, argv = dict(os.environ), sys.argv
viewer, popen = run_visible_emu.run_headless_viewer, run_visible_emu.subprocess.Popen
state, run_t0 = dict(six_tile_witness.STATE), six_tile_witness.RUN_T0
suite = unittest.TestSuite((
    test.CliSafety('test_headless_launch_runs_the_witness_observer'),
    test.LaneEnv('test_boot_applies_the_lane_env_and_forwards_it'),
))
result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
assert result.wasSuccessful(), (result.errors, result.failures)
assert dict(os.environ) == env
assert sys.argv is argv
assert run_visible_emu.run_headless_viewer is viewer
assert run_visible_emu.subprocess.Popen is popen
assert six_tile_witness.STATE == state
assert six_tile_witness.RUN_T0 is run_t0
'''
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'tests'))
        env.pop('SIX_TILES', None)
        env.pop('SIX_EVIDENCE', None)
        result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env=env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_headless_launch_runs_the_witness_observer(self):
        import headless_witness
        import run_visible_emu
        import six_tile_witness as SIX

        def fake_launch():
            self.assertIn('--headless', sys.argv)
            return run_visible_emu.run_headless_viewer(
                Mock(stream_frames={}), None, scale=1, snapshot_path=None,
                poll_child=lambda: 17)

        def fake_loop(server, binary, **options):
            return options['poll_child']()

        with (tempfile.TemporaryDirectory(prefix='g2-cli-', dir='/tmp') as tmp,
              patch.dict(os.environ, {'G2_SKIP_BOOT': '0'}),
              patch.object(sys, 'argv', sys.argv),
              patch.object(SIX, 'SELECTED', (TILE,)),
              patch.object(SIX, 'RUN_T0', SIX.RUN_T0),
              patch.object(run_visible_emu, 'main', side_effect=fake_launch),
              patch.object(run_visible_emu, 'run_headless_viewer'),
              patch.object(run_visible_emu.subprocess, 'Popen'),
              patch.object(headless_witness, 'run_headless_viewer',
                           side_effect=fake_loop) as loop):
            G.main(['--tile', TILE, '--evidence', tmp])
            loop.assert_called_once()

    def test_long_evidence_dir_is_refused_before_boot(self):
        long_dir = '/' + 'x' * 90 + '/g2'
        r = subprocess.run([sys.executable, str(self.TOOL), '--tile', 'media',
                            '--evidence', long_dir],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn('REFUSED evidence dir', r.stderr)

    def test_skip_boot_claims_nothing(self):
        tmp = tempfile.mkdtemp(prefix='g2c-')
        r = subprocess.run([sys.executable, str(self.TOOL), '--tile', 'media',
                            '--evidence', tmp], capture_output=True, text=True,
                           env=dict(os.environ, G2_SKIP_BOOT='1'))
        self.assertEqual(r.returncode, 2)
        self.assertIn('nothing is claimed', r.stdout)
        self.assertFalse((Path(tmp) / G.REPORT_NAME).exists())

    def test_unknown_tile_is_rejected(self):
        r = subprocess.run([sys.executable, str(self.TOOL), '--tile', 'radio'],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)


class ModulePurity(unittest.TestCase):
    def test_no_qemu_import_at_module_level(self):
        text = (ROOT / 'tools' / 'g2_combined.py').read_text()
        for line in text.splitlines():
            if line.startswith(('import ', 'from ')):
                self.assertNotIn('qemu', line.lower(), line)
                self.assertNotIn('subprocess', line, line)

    def test_reuses_the_home_witness_and_six_tile_rules(self):
        text = (ROOT / 'tools' / 'g2_combined.py').read_text()
        for needle in ('HW.prove_home(', 'HW.assert_single_dispatch(',
                       'HW.baseline_command(', 'HW.dispatch_command(',
                       'HW.verify_command(', 'SIX.hw_crash_since(',
                       'SIX.hmi_frame_stats(', 'SIX.HOME_CMD_CANDIDATES'):
            self.assertIn(needle, text)

    def test_honesty_flags(self):
        text = (ROOT / 'tools' / 'g2_combined.py').read_text()
        self.assertIn('vehicle_tested=false', text)
        self.assertIn('installable=false', text)


# --------------------------------------------------------------------------
# 2026-12-08 wave: the g2 x6 batch died before its own first command
# (`NAC_MOCK_BROKER_GATE_GIVEUP`, sent_commands=0, tag=guest-exit). These
# tests pin the fix: one W1 lane env for EVERY tile, and named fail-closed
# tags for a boot that ended before any command.
# --------------------------------------------------------------------------
class LaneEnv(unittest.TestCase):
    """The rt-start W1 knob set, pinned for EVERY tile."""

    def test_lane_env_is_pinned_on_a_bare_environment(self):
        out = G.lane_env({})
        # the W1 broker hook is the gate input; without it the hook is inert
        self.assertEqual(out['NAC_W1_BROKER_HOOK'], '1')
        # ONCE keeps the background re-registration from resetting the
        # broker descriptor type (15-app-services.sh §106); SECS bounds it.
        self.assertEqual(out['NAC_W1_ONCE'], '1')
        self.assertEqual(out['NAC_W1_BROKER_SECS'], '150')
        # a retried boot / a retried tile is a second dispatch
        self.assertEqual(out['SIX_BOOT_RETRIES'], '0')
        self.assertEqual(out['SIX_TILE_RETRIES'], '0')

    def test_explicit_override_wins_for_the_lane_knobs(self):
        out = G.lane_env({'NAC_W1_BROKER_HOOK': '0',
                          'NAC_W1_BROKER_SECS': '60'})
        self.assertNotIn('NAC_W1_BROKER_HOOK', out)
        self.assertNotIn('NAC_W1_BROKER_SECS', out)
        self.assertEqual(out['NAC_W1_ONCE'], '1')

    def test_retry_knobs_are_pinned_even_when_set_wrong(self):
        out = G.lane_env({'SIX_BOOT_RETRIES': '2', 'SIX_TILE_RETRIES': '1'})
        self.assertEqual(out['SIX_BOOT_RETRIES'], '0')
        self.assertEqual(out['SIX_TILE_RETRIES'], '0')

    def test_boot_applies_the_lane_env_and_forwards_it(self):
        """_boot's pinned set reaches os.environ and qemu_rt3 forwards it."""
        import qemu_rt3  # noqa: PLC0415 - the real forwarder (pure helper)
        import run_visible_emu
        import six_tile_witness as SIX
        seen = {}
        drop = tuple(G.LANE_ENV) + tuple(G.LANE_ENV_PINNED)
        base = {k: v for k, v in os.environ.items() if k not in drop}

        def fake_main():
            seen.update(os.environ)
            raise SystemExit(0)            # a CLI refusal inside the boot

        w = G.G2Witness(tile='media',
                        ev=Path(tempfile.mkdtemp(prefix='g2-ev-')))
        finished = []
        with (patch.dict(os.environ, base, clear=True),
              patch.object(sys, 'argv', sys.argv),
              patch.object(SIX, 'RUN_T0', SIX.RUN_T0),
              patch.object(run_visible_emu, 'run_headless_viewer'),
              patch.object(run_visible_emu.subprocess, 'Popen'),
              patch('run_visible_emu.main', side_effect=fake_main),
              patch.object(G.G2Witness, 'finish',
                           lambda self, tag: finished.append(tag) or 1)):
            G._boot(w, w.ev, lambda *a, **k: None, time.monotonic())
        for key, value in G.LANE_ENV.items():
            self.assertEqual(seen.get(key), value, key)
        for key, value in G.LANE_ENV_PINNED.items():
            self.assertEqual(seen.get(key), value, key)
        # the guest sees every pinned name (entry line or diag preamble)
        forwarded = {k: seen[k] for k in
                     list(G.LANE_ENV) + list(G.LANE_ENV_PINNED)
                     if k in seen}
        pre, inline = qemu_rt3.split_diag_env(forwarded)
        self.assertEqual(len(pre) + len(inline), len(forwarded))
        self.assertEqual(finished, ['boot-refused'])

    def test_no_tile_specific_broker_hook(self):
        """apps is no longer the only tile that arms the W1 hook."""
        text = (ROOT / 'tools' / 'g2_combined.py').read_text()
        self.assertIn('lane = apply_lane_env()', text)
        apps_block = text.split("if w.tile == 'apps':", 1)[1].split('\n', 3)
        self.assertFalse(any("'NAC_W1_BROKER_HOOK'" in line
                             for line in apps_block[:2]), apps_block)


class AppLogTiles(Base):
    """B20: the g2 log dump exports EVERY tile the boot ran, never one."""

    def test_finish_passes_every_tile_it_ran(self):
        self.w.server = FakeServer(frame_t=100.0)
        self.w.tiles_run = ['media', 'apps']
        seen = {}
        with patch.object(self.w.SIX, 'guest_logs_dump',
                          side_effect=lambda *a, **k: seen.update(k) or {}):
            self.w.finish('final')
        self.assertEqual(seen.get('tiles'), ['media', 'apps'])

    def _dump(self, tiles, guest_text=''):
        sent = []
        done = {'v': False}

        def send(cmd):
            sent.append(cmd)
            done['v'] = True

        def console():
            return guest_text + ('SIX_LOGS_DONE\n' if done['v'] else '')

        man = self.w.SIX.guest_logs_dump(
            send, console, self.ev, poll_child=lambda: None, tiles=tiles)
        return sent, man

    def test_logs_mode_sends_the_whole_tile_list(self):
        sent, man = self._dump(['media', 'apps'])
        self.assertEqual(len(sent), 1, sent)
        self.assertIn('SIX_APP_LOG_TILES=media,apps', sent[0])
        self.assertIn('nac-evidence.sh logs apps', sent[0])
        self.assertIn('app_logs', man)

    def test_no_tile_is_sent_as_an_explicit_empty_list(self):
        sent, man = self._dump(
            [], guest_text='SIX_APP_LOG_GROUP group=app matches=0 '
                           'globs=(none) reason=no-tile\n')
        self.assertEqual(len(sent), 1, sent)
        self.assertIn("SIX_APP_LOG_TILES=''", sent[0])
        self.assertIn('nac-evidence.sh logs unknown', sent[0])
        # the guest's no-tile record is carried into the manifest: an explicit
        # absence, never a fabricated file or another tile's log
        self.assertEqual(man['app_logs']['groups']['app']['status'], 'absent')
        self.assertEqual(man['app_logs']['groups']['app']['reason'], 'no-tile')
        self.assertEqual(man['app_logs']['files'], {})


class EarlyExit(unittest.TestCase):
    """A boot that ended before any command names the real reason."""

    def test_giveup_before_any_command_is_tagged_gate_giveup(self):
        con = ('NAC_MOCK_BROKER_GATE master=1 broker=1 hmi=0 attempt=6 '
               'traffic=0\nNAC_MOCK_BROKER_GATE_GIVEUP\n')
        self.assertEqual(G.early_exit_tag(con, 0), 'gate-giveup')

    def test_hmi_exit_before_any_command_is_tagged_guest_exit_hmi(self):
        con = ('NAC_RT_COMBINED_HMI_PID=900\nNAC_RT_COMBINED_EXIT=0\n'
               'NAC_MOCK_BROKER_GATE_GIVEUP\n')
        # the HMI exit is the proximate cause: it is named first
        self.assertEqual(G.early_exit_tag(con, 0), 'guest-exit-hmi')

    def test_no_marker_is_still_a_bare_guest_exit(self):
        self.assertIsNone(G.early_exit_tag('NAC_ROOTFS_OK\n', 0))

    def test_a_staged_run_keeps_its_own_tag(self):
        con = 'NAC_MOCK_BROKER_GATE_GIVEUP\nNAC_RT_COMBINED_EXIT=0\n'
        # helpers were staged / commands sent: neither tag applies any more
        self.assertIsNone(G.early_exit_tag(con, 3))

    def test_staged_run_still_writes_a_report(self):
        tmp = Path(tempfile.mkdtemp(prefix='g2e-'))
        w = G.G2Witness(tile='media', ev=tmp)
        w.sent = ['a', 'b']
        rep = w.write_report(tag=G.early_exit_tag(
            'NAC_MOCK_BROKER_GATE_GIVEUP\n', len(w.sent)) or 'final')
        self.assertEqual(rep['evidence']['tag'], 'final')
        self.assertEqual(rep['evidence']['sent_commands'], 2)
        self.assertFalse(rep['g2_pass'])
        self.assertFalse(rep['vehicle_tested'])
        self.assertFalse(rep['installable'])

    def test_early_exit_report_is_written_with_the_named_tag(self):
        tmp = Path(tempfile.mkdtemp(prefix='g2x-'))
        w = G.G2Witness(tile='nav', ev=tmp)
        w.finished = False
        rep = w.write_report(tag=G.early_exit_tag(
            'NAC_RT_COMBINED_EXIT=0\n', 0) or 'guest-exit')
        self.assertEqual(rep['evidence']['tag'], 'guest-exit-hmi')
        self.assertEqual(rep['evidence']['sent_commands'], 0)
        self.assertFalse(rep['home'])


class BrokerGateMarkers(unittest.TestCase):
    """The helper-staging marker contract is unchanged (fail-closed)."""

    def test_giveup_line_is_not_a_staging_marker(self):
        import six_tile_witness as SIX  # noqa: PLC0415
        # THE 2026-12-08 finding: a healthy boot has both the GIVEUP line and
        # a working witness (evidence/w6-app-lucshow-5). The GIVEUP text must
        # NOT be mistaken for a staging marker, and staging must not look for it.
        for marker in (G.GATE_GIVEUP_MARKER, G.HMI_EXIT_MARKER):
            self.assertNotIn(marker, SIX.hw_stage_marker(0))
            self.assertNotIn(marker, SIX.hw_stage_marker(1))
            self.assertNotIn(marker, ''.join(H.stage_commands()))
            self.assertNotIn(marker, H.baseline_command('deadbeef'))

    def test_staging_markers_are_the_ones_the_guest_prints(self):
        import six_tile_witness as SIX  # noqa: PLC0415
        stages = H.stage_commands()
        self.assertIn('echo ' + SIX.hw_stage_marker(0), stages[0])
        self.assertIn('echo ' + SIX.hw_stage_marker(1), stages[1])


if __name__ == '__main__':
    unittest.main(verbosity=2)
