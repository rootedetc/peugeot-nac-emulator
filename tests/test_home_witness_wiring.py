#!/usr/bin/env python3
"""Wiring tests for the home_witness stage machine inside six_tile_witness.

`tests/test_home_witness.py` pins the *verdict*. This file pins the *driver*:
the stage-3 baseline, the stage-4 single dispatch and the step-C proof, run
against a fake viewer with no QEMU and no guest. A green verdict with poor
wiring (two dispatches, no staging, a stale frame) would still be a false
claim, so the wiring is tested separately.
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import home_witness as HW  # noqa: E402
import six_tile_witness as W  # noqa: E402


# --------------------------------------------------------------------------
# fakes (test-only; the shipped module owns no test doubles)
# --------------------------------------------------------------------------
class Frame:
    def __init__(self, nonblack_px=200000, width=1920, height=720, seq=1):
        px = bytearray(width * height * 3)
        for i in range(min(nonblack_px, width * height)):
            px[i * 3:i * 3 + 3] = b'\x20\x20\x20'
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


class FakeServer:
    def __init__(self, frame_t=None, nonblack=200000):
        self.frame = Frame(nonblack)
        self.state = StreamState(self.frame, frame_t or time.monotonic())
        self._streams = {'hmi': self.state}
        self.latest_frame = self.frame
        self.focus = 'hmi'

    def set_focus(self, name):
        self.focus = name
        return name

    def save_png(self, path):
        Path(path).write_bytes(b'\x89PNG\r\n\x1a\nfake')

    def refresh(self, frame_t=None, nonblack=None):
        if nonblack is not None:
            self.frame = Frame(nonblack)
            self.latest_frame = self.frame
        self.state.latest = self.frame
        self.state.frame_t = self.state.last_rx = frame_t or time.monotonic()


def emit(token, tag, payload, *, speak=True):
    """The records a guest would print for one block."""
    s = f'{HW.MARK} {token} BEGIN {tag}\n'
    if speak:
        s += f'{HW.MARK} {token} SPEAK {tag}\n'
    for line in payload:
        s += f'{HW.MARK} {token} PAYLOAD {tag} {line}\n'
    return s + f'{HW.MARK} {token} END {tag}\n'


def dispatch_payload(**over):
    vals = {
        'inject_count': '1',
        'spec': 'NAC_TILE_HOME_CMD_SPEC|dest=org.ovip.uifwk|path=/Public/Broker|'
                'method=sltForceInputNotification|client=HMIInternalApplication|'
                'command=36',
        'cmd': 'NAC_TILE_HOME_CMD|sent=1|command=36|'
               'client=HMIInternalApplication|reply=ok',
        'vuc': '',
        'missing': '',
    }
    vals.update(over)
    return [f'{k}={v}' for k, v in vals.items()]


def verify_payload(show=2, injects=1, crash=0, sigs=0, probe=0):
    return [f'show_count={show}', f'hmi_log_crash={crash}',
            f'hmi_log_sigs={sigs}', f'master_injects={injects}',
            f'probe_markers={probe}']


# The console tail recorded at the B10 exception (`/tmp/w5/b8-d1`,
# console-exception-end.log:906-909, trimmed to the last complete block): the
# token-paired BASELINE block, with no SIX_HMI_BASE_COUNT marker anywhere.
RECORDED_B10_CONSOLE = (
    'HOMEZ 4e3f6f7d BEGIN BASELINE\n'
    'HOMEZ 4e3f6f7d SPEAK BASELINE\n'
    'HOMEZ 4e3f6f7d PAYLOAD BASELINE show_count=1\n'
    'HOMEZ 4e3f6f7d END BASELINE\n')


class Harness(unittest.TestCase):
    """Drive W.witness()'s internals: the pieces stage 3/4 call."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='hw-wire6-'))
        self.ev = self.tmp / 'ev'
        self.ev.mkdir()
        self._ev = W.EV
        W.EV = self.ev
        self._sent = []
        self.server = FakeServer()

    def tearDown(self):
        W.EV = self._ev

    def send(self, text):
        self._sent.append(text)

    def driver(self, console_text):
        """The stage-3/4 home_witness logic, with `console` and `send` stubbed."""
        return _Driver(console_text, self.send, self.server)


class _Driver:
    """A faithful copy of the stage-3/4 home_witness branch (single tile).

    `hw_ready` is the REAL function (it only reads the console + sends); the
    fake only replaces the console text and the send sink.
    """

    def __init__(self, console_text, send, server, run_dir=None):
        self.console_text = console_text
        self.send_cmd = send
        self.server = server
        self.run_dir = run_dir
        self.st = {'hw_dispatch_n': 0}

    def console(self):
        return self.console_text

    def stage3(self, tile, now):
        st = self.st
        if 'hw_token' not in st:
            st['hw_token'] = HW.new_token()
            st['hw_retried'] = set()
        import tempfile
        from pathlib import Path as _P
        run_dir = self.run_dir or tempfile.mkdtemp(prefix='drv-')
        _P(run_dir, 'console.log').write_text(self.console_text)
        old = W.STATE.get('run_dir')
        W.STATE['run_dir'] = run_dir
        try:
            ready = W.hw_ready(st, now, self.send_cmd, tile)
        finally:
            W.STATE['run_dir'] = old
        if not ready:
            return 'wait'
        if 'hw_base_sent' not in st:
            self.send_cmd(HW.baseline_command(st['hw_token']))
            st['hw_base_sent'] = now
            return 'wait'
        base = HW.blocks(HW.parse_records(self.console(), st['hw_token']),
                         HW.BASELINE)
        if len(base) < 1 and now - st['hw_base_sent'] < 1:
            return 'wait'
        st['home_show_baseline'] = W.hw_count(base)
        st['hmi_base'] = st['home_show_baseline']
        st['hmi_base_ok'] = st['home_show_baseline'] is not None
        st['hmi_base_sent'] = now
        # the real loop then falls through to the legacy SIX_HMI_BASE_COUNT
        # step (B10 lived there); mirror it instead of hiding it.
        if not W.legacy_hmi_base(st, self.console(), now, self.send_cmd):
            return 'wait'
        return 'dispatch'

    def stage4_dispatch(self, tile, now):
        st = self.st
        if 'hw_disp_sent' not in st:
            HW.assert_single_dispatch(st.get('hw_dispatch_n', 0), tile)
            self.send_cmd(HW.dispatch_command(st['hw_token'], '36'))
            st['hw_dispatch_n'] += 1
            st['hw_disp_sent'] = now
            return 'wait'
        disp = HW.blocks(HW.parse_records(self.console(), st['hw_token']),
                         HW.DISPATCH)
        if not disp and now - st['hw_disp_sent'] < 1:
            return 'wait'
        ack = HW._injector_ack(HW.values(disp[0])) if disp else {}
        st['cmd_ok'] = bool(ack.get('sent') == '1' and ack.get('reply') == 'ok')
        return 'verify'

    def stage4_verify(self, tile, now):
        st = self.st
        if 'hw_ver_sent' not in st:
            self.send_cmd(HW.verify_command(st['hw_token']))
            st['hw_ver_sent'] = now
            return 'wait'
        ver = HW.blocks(HW.parse_records(self.console(), st['hw_token']),
                        HW.VERIFY)
        frame = W.hmi_frame_stats(self.server)
        disp_t = st.get('hw_disp_sent')
        fresh = bool(frame.get('frame_t') is not None and disp_t is not None
                     and frame['frame_t'] >= disp_t)
        shows = W.hw_count(ver)
        shown = (shows is not None and st.get('home_show_baseline') is not None
                 and shows - st['home_show_baseline'] >= 1)
        # 2026-12-09 drive race: the block is delivered line by line; a verdict
        # taken on show_count alone reads a torn block. Wait for its END.
        verify_done = HW.verify_complete(self.console(), st['hw_token'])
        if (now - st['hw_ver_sent'] < 1 and not (verify_done and shown and fresh
                                                 and frame['nonblack']
                                                 >= W.home_threshold(tile))):
            return 'wait'
        # the verdict reads the console as it is NOW (never the wait snapshot)
        v = HW.prove_home(
            text=self.console(), token=st['hw_token'], tile=tile,
            dispatch_index=st.get('hw_dispatch_n', 0),
            frame_t=frame.get('frame_t'), dispatch_t=disp_t,
            nonblack=frame.get('nonblack') or 0,
            home_threshold=W.home_threshold(tile),
            carousel_nonblack=frame.get('carousel'),
            crash_since_dispatch=W.hw_crash_since(disp_t, self.console()),
            open_ok=True)
        W.hw_write(tile, v)
        return v


class Wiring(Harness):
    def test_green_path_writes_one_artifact_per_tile(self):
        now = 1000.0
        d = self.driver('HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n')
        token = d.st.setdefault('hw_token', HW.new_token())
        d.console_text += emit(token, HW.BASELINE, ['show_count=1'])
        self.assertEqual(d.stage3('apps', now), 'wait')      # sends the block
        self.assertEqual(d.stage3('apps', now + 0.5), 'dispatch')
        self.assertEqual(d.stage4_dispatch('apps', now + 1), 'wait')
        d.console_text += emit(token, HW.DISPATCH, dispatch_payload())
        self.assertEqual(d.stage4_dispatch('apps', now + 2), 'verify')
        # the HMI performs its own requestShow and renders a fresh carousel
        self.server.refresh(frame_t=now + 3, nonblack=180000)
        d.console_text += emit(token, HW.VERIFY, verify_payload(show=2))
        self.assertEqual(d.stage4_verify('apps', now + 4), 'wait')  # sends
        v = d.stage4_verify('apps', now + 5)
        self.assertIsInstance(v, dict, v)
        self.assertTrue(v['home'], v['fail_closed'])
        self.assertEqual(v['show_delta'], 1)
        files = sorted(p.name for p in self.ev.iterdir())
        self.assertIn('01-apps-home.json', files)
        self.assertIn('home-verdicts.json', files)

    def test_two_tiles_accumulate_and_the_second_dispatch_is_refused(self):
        now = 1000.0
        d = self.driver('HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n')
        token = d.st.setdefault('hw_token', HW.new_token())
        d.console_text += emit(token, HW.BASELINE, ['show_count=1'])
        d.stage3('apps', now)
        d.stage3('apps', now + 0.5)
        d.stage4_dispatch('apps', now + 1)
        d.console_text += emit(token, HW.DISPATCH, dispatch_payload())
        d.stage4_dispatch('apps', now + 2)
        self.server.refresh(frame_t=now + 3, nonblack=180000)
        d.console_text += emit(token, HW.VERIFY, verify_payload(show=2))
        d.stage4_verify('apps', now + 4)                     # sends the block
        v = d.stage4_verify('apps', now + 5)
        self.assertIsInstance(v, dict, v)
        self.assertTrue(v['home'], v['fail_closed'])
        # a second tile: the counter is monotonic, so a dispatch here is refused
        with self.assertRaises(RuntimeError):
            HW.assert_single_dispatch(d.st['hw_dispatch_n'], 'media')

    def test_stale_frame_cannot_pass(self):
        now = 1000.0
        d = self.driver('HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n')
        d.stage3('apps', now)
        token = d.st['hw_token']
        d.console_text += emit(token, HW.BASELINE, ['show_count=1'])
        d.stage4_dispatch('apps', now + 100)
        d.console_text += emit(token, HW.DISPATCH, dispatch_payload())
        # the frame was delivered BEFORE the dispatch (frame_t < dispatch_t)
        self.server.refresh(frame_t=now + 50, nonblack=180000)
        d.console_text += emit(token, HW.VERIFY, verify_payload(show=2))
        d.stage4_verify('apps', now + 102)                  # sends the block
        v = d.stage4_verify('apps', now + 103)
        self.assertFalse(v['home'])
        self.assertTrue(any('no HMI frame newer' in r for r in v['fail_closed']))

    def test_double_dispatch_in_console_fails(self):
        now = 1000.0
        d = self.driver('HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n')
        d.stage3('apps', now)
        token = d.st['hw_token']
        d.console_text += emit(token, HW.BASELINE, ['show_count=1'])
        d.stage4_dispatch('apps', now + 1)
        d.console_text += emit(token, HW.DISPATCH, dispatch_payload())
        d.console_text += emit(token, HW.DISPATCH, dispatch_payload(inject_count='2'))
        d.stage4_dispatch('apps', now + 2)
        self.server.refresh(frame_t=now + 3, nonblack=180000)
        d.console_text += emit(token, HW.VERIFY, verify_payload(show=2, injects=2))
        d.stage4_verify('apps', now + 4)                    # sends the block
        v = d.stage4_verify('apps', now + 5)
        self.assertFalse(v['home'])
        self.assertIn('dispatch blocks=2 (must be 1)', v['fail_closed'])


    def test_torn_verify_at_snapshot_waits_for_end(self):
        """2026-12-09 drive: show_count alone must not end the wait."""
        now = 1000.0
        d = self.driver('HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n')
        d.stage3('apps', now)                     # sends the baseline block
        token = d.st['hw_token']
        d.console_text += emit(token, HW.BASELINE, ['show_count=1'])
        self.assertEqual(d.stage3('apps', now + 0.5), 'dispatch')
        d.stage4_dispatch('apps', now + 1)
        d.console_text += emit(token, HW.DISPATCH, dispatch_payload())
        d.stage4_dispatch('apps', now + 2)
        self.server.refresh(frame_t=now + 3, nonblack=180000)
        block = emit(token, HW.VERIFY, verify_payload(show=2))
        torn = block.rsplit(f'{HW.MARK} {token} END VERIFY', 1)[0]
        self.assertNotEqual(torn, block)          # the fixture really is torn
        d.console_text += torn
        self.assertEqual(d.stage4_verify('apps', now + 4), 'wait')  # sends
        # counted + rendered + fresh, but the block has no END yet: still wait
        # (inside the model's 1 s bound, so only completeness can explain it)
        self.assertEqual(d.stage4_verify('apps', now + 4.5), 'wait')
        d.console_text += f'{HW.MARK} {token} END VERIFY\n'
        v = d.stage4_verify('apps', now + 4.6)
        self.assertIsInstance(v, dict, v)
        self.assertTrue(v['home'], v['fail_closed'])


class NoFramePath(Harness):
    """B14: the APP TIMEOUT path must never read a token that was never issued.

    Recorded evidence: L7-B rerun 2026-12-09 (branch `zeron/w5-fu-l7`,
    `8b723ba1`), both boots ended `APP TIMEOUT pixels=0` and then
    `SIX witness exception: KeyError('hw_token')` - stage 3 never ran, so
    `st['hw_token']` did not exist when stage 4 read it.
    """

    def setUp(self):
        super().setUp()
        self.run_dir = Path(tempfile.mkdtemp(prefix='noframe-'))
        (self.run_dir / 'console.log').write_text('')
        self._rd = W.STATE.get('run_dir')
        W.STATE['run_dir'] = str(self.run_dir)

    def tearDown(self):
        W.STATE['run_dir'] = self._rd
        super().tearDown()

    def _st(self):
        rec = {'attempted': True, 'clicked': True, 'open': False,
               'home': False, 'pixels': 0, 'threshold': 2000, 'queued': True,
               'launched': True, 'connected': True, 'connected_frame': False,
               'retries': 1, 'home_queued': False, 'home_focus': None,
               'home_seen': False, 'home_guest': False, 'home_proof': 'none',
               'bridge_loaded': True, 'gl_swap': False, 'capture_skip': False,
               'frame': None, 'attempt_errors': [], 'app_log': '',
               'errors': []}
        return {'idx': 0, 'stage': 4, 't0': 0.0, 'tiles': {'apps': rec},
                'hw_dispatch_n': 0}, rec

    def test_no_frame_path_records_no_claim_without_a_token(self):
        st, rec = self._st()
        v = W.no_frame_home_guard(st, rec, 'apps', self.server, 1000.0)
        self.assertIsInstance(v, dict)
        self.assertNotIn('hw_token', st)          # never invented
        self.assertFalse(v['home'])
        self.assertIsNone(v['token'])
        self.assertFalse(rec['home'])
        self.assertFalse(rec['open'])
        self.assertEqual(rec['home_verdict'], v)
        self.assertTrue(st['app_timeout'])
        self.assertEqual(st['stage'], 5)          # next tile, not a crash
        self.assertEqual(st['idx'], 1)
        # the only guest command is the tile kill: no BASELINE/DISPATCH/VERIFY
        cmd = (self.run_dir / 'extra.cmd').read_text()
        self.assertIn('nac-tile-apps.sh kill apps', cmd)
        self.assertNotIn('HOMEZ', cmd)
        self.assertNotIn('home-inject', cmd)
        acc = json.loads((self.ev / 'home-verdicts.json').read_text())
        self.assertIn('apps', acc)
        self.assertIsNone(acc['apps']['token'])
        self.assertTrue((self.ev / '01-apps-noframe.png').exists())

    def test_guard_leaves_a_staged_dispatch_alone(self):
        st, rec = self._st()
        st['hw_disp_sent'] = 999.0
        st['hw_token'] = 'abcd1234'
        self.assertIsNone(
            W.no_frame_home_guard(st, rec, 'apps', self.server, 1000.0))
        self.assertEqual(st['stage'], 4)
        self.assertFalse((self.run_dir / 'extra.cmd').exists())

    def test_final_tag_names_the_app_timeout(self):
        self.assertEqual(W.final_tag({'app_timeout': True}, False),
                         'app-timeout')
        self.assertEqual(W.final_tag({'app_timeout': True}, True), 'final')
        self.assertEqual(W.final_tag({}, False), 'final')


class NoFrameRunTag(Harness):
    """End-to-end stage machine on a no-frame boot: tag=app-timeout, no crash.

    Drives the REAL ``W.witness()`` step with a fake ``HEADLESS_LOOP`` and a
    fake clock; the scripted guest answers only the preflight probes. The apps
    tile never delivers a frame, so before the B14 fix stage 4 read
    ``st['hw_token']`` and the run ended ``tag=exception``.
    """

    ENV = {'SIX_TILE_RETRIES': '0', 'SIX_DUMP_WAIT': '0',
           'SIX_DUMP_RETRY_WAIT': '0'}

    def setUp(self):
        super().setUp()
        self.run_dir = Path(tempfile.mkdtemp(prefix='noframe-run-'))
        self.console_path = self.run_dir / 'console.log'
        self.console_path.write_text(
            'NAC_RT_COMBINED_CAROUSEL_READY\n'
            'NAC_TILE_ROUTER_QUEUED tile=apps\n'
            'NAC_TILE_APP_LAUNCH tile=apps pid=42\n')
        self._rd = W.STATE.get('run_dir')
        W.STATE['run_dir'] = str(self.run_dir)
        self._saved = {k: getattr(W, k) for k in
                       ('SELECTED', 'SETTLE', 'APP_WAIT', 'DEADLINE',
                        'STALL', 'HEADLESS_LOOP')}
        W.SELECTED = ('apps',)
        W.SETTLE = 0.0
        W.APP_WAIT = 0.0
        W.DEADLINE = 1e9
        W.STALL = 1e9
        self.clock = [1000.0]
        self._mono = W.time.monotonic
        W.time.monotonic = lambda: self.clock[0]
        self._env = {k: os.environ.get(k) for k in self.ENV}
        os.environ.update(self.ENV)
        self.server.stream_frames = {'hmi': self.server.frame, 'apps': None}
        self.server.queue_input = lambda kind, x, y: True
        self.cmds = []

    def tearDown(self):
        W.time.monotonic = self._mono
        for k, val in self._saved.items():
            setattr(W, k, val)
        for k, val in self._env.items():
            if val is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = val
        W.STATE['run_dir'] = self._rd
        super().tearDown()

    def _guest(self):
        """Answer whatever the witness just put in the single-slot mailbox."""
        p = self.run_dir / 'extra.cmd'
        if not p.exists():
            return
        cmd = p.read_text()
        p.unlink()
        self.cmds.append(cmd)
        con = self.console_path.read_text()
        if 'PRE_PROBE_BEGIN' in cmd:
            con += 'PRE_MASTER_STATE=OWNED\n'
        elif 'SIX_PREFLIGHT_BEGIN' in cmd:
            con += ('SIX_PREFLIGHT_BEGIN\nPRE_MASTER_OWNED=boolean true\n'
                    'PRE_MASTER_PID=1253\nSIX_PREFLIGHT_END\n')
        self.console_path.write_text(con)

    def test_no_frame_boot_ends_app_timeout_without_exception(self):
        def loop(server, binary, *, scale, snapshot_path, poll_child):
            for _ in range(200):
                self.clock[0] += 10.0
                rc = poll_child()
                self._guest()
                if rc is not None:
                    return rc
            raise AssertionError('witness never finished')

        W.HEADLESS_LOOP = loop
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = W.witness(self.server, None, scale=1, snapshot_path=None,
                           poll_child=lambda: None)
        out = buf.getvalue()
        self.assertEqual(rc, 1, out)
        self.assertNotIn('SIX witness exception', out)
        self.assertIn('home=False home_proof=fail-closed', out)
        s = json.loads((self.ev / 'summary.json').read_text())
        self.assertEqual(s['tag'], 'app-timeout')
        self.assertTrue(s['no_claim'])
        self.assertFalse(s['pass'])
        hw = s['home_witness']
        self.assertIsNone(hw['token'])
        self.assertEqual(hw['witness_dispatches_total'], 0)
        self.assertEqual(hw['tiles']['apps']['verdict'], 'no-claim')
        self.assertFalse(hw['tiles']['apps']['home'])
        joined = '\n'.join(self.cmds)
        self.assertNotIn('HOMEZ', joined)
        self.assertNotIn('nac-home-inject', joined)
        self.assertTrue((self.ev / 'console-app-timeout-end.log').exists())


class LegacyHmiBaseStep(unittest.TestCase):
    """B10 regression: the legacy SIX_HMI_BASE_COUNT baseline parser.

    The token-paired proof settles its baseline from a record and never
    sends SIX_HMI_BASE_COUNT. The old inline legacy parser ran anyway, saw an
    empty hit list as "fresh" (``hmi_base_prev`` unset -> -1) and indexed
    ``base_hits[-1]``: ``IndexError: list index out of range``.
    """

    def setUp(self):
        self._env = os.environ.get('SIX_HOME_WITNESS')
        os.environ.pop('SIX_HOME_WITNESS', None)

    def tearDown(self):
        if self._env is None:
            os.environ.pop('SIX_HOME_WITNESS', None)
        else:
            os.environ['SIX_HOME_WITNESS'] = self._env

    def test_recorded_b10_console_is_not_parsed_in_witness_mode(self):
        # exactly the state the home_witness baseline branch leaves behind:
        # hmi_base_sent set from the RECORD, hmi_base_prev never set.
        st = {'hw_base_sent': 10.0, 'hmi_base_sent': 11.0,
              'home_show_baseline': 1, 'hmi_base': 1, 'hmi_base_ok': True}
        sent = []
        # before the fix this raised IndexError('list index out of range')
        self.assertTrue(W.legacy_hmi_base(st, RECORDED_B10_CONSOLE, 12.0,
                                          sent.append))
        self.assertEqual(sent, [])
        self.assertTrue(st['hmi_base_ok'])
        self.assertEqual(st['hmi_base'], 1)

    def test_recorded_b10_console_reaches_dispatch_without_indexerror(self):
        d = _Driver(RECORDED_B10_CONSOLE, lambda text: None, FakeServer())
        d.console_text = 'HOME_WIT_STAGE_WIT_OK\nHOME_WIT_STAGE_INJ_OK\n'
        token = d.st.setdefault('hw_token', HW.new_token())
        d.console_text += emit(token, HW.BASELINE, ['show_count=1'])
        self.assertEqual(d.stage3('media', 1000.0), 'wait')      # sends block
        # the second tick used to raise from the legacy parser
        self.assertEqual(d.stage3('media', 1000.5), 'dispatch')
        self.assertTrue(d.st['hmi_base_ok'])
        self.assertEqual(d.st['hmi_base'], 1)

    def test_legacy_mode_without_marker_waits_then_fails_closed(self):
        os.environ['SIX_HOME_WITNESS'] = '0'
        st, sent = {}, []
        self.assertFalse(W.legacy_hmi_base(st, RECORDED_B10_CONSOLE, 10.0,
                                          sent.append))
        self.assertEqual(len(sent), 1)               # the count command went out
        self.assertFalse(W.legacy_hmi_base(st, RECORDED_B10_CONSOLE, 11.0,
                                          sent.append))
        self.assertTrue(W.legacy_hmi_base(st, RECORDED_B10_CONSOLE, 31.0,
                                         sent.append))
        self.assertFalse(st['hmi_base_ok'])          # no baseline: fail closed
        self.assertEqual(st['home_show_baseline'], 0)

    def test_legacy_mode_reads_a_real_marker(self):
        os.environ['SIX_HOME_WITNESS'] = '0'
        st, sent = {}, []
        self.assertFalse(W.legacy_hmi_base(st, '', 10.0, sent.append))
        self.assertTrue(W.legacy_hmi_base(st, 'SIX_HMI_BASE_COUNT=3\n', 11.0,
                                         sent.append))
        self.assertTrue(st['hmi_base_ok'])
        self.assertEqual(st['hmi_base'], 3)
        self.assertEqual(st['home_show_baseline'], 3)


class StageHelpers(Harness):
    def test_hw_ready_waits_then_confirms(self):
        st, sent = {}, []
        self.assertFalse(_ready_with(st, 10.0, sent, ''))
        self.assertEqual(len(sent), 1)
        # the console now carries the first stage marker, not the second
        self.assertFalse(_ready_with(st, 11.0, sent, 'HOME_WIT_STAGE_WIT_OK\n'))
        self.assertEqual(len(sent), 2)
        self.assertTrue(_ready_with(st, 12.0, sent,
                                    'HOME_WIT_STAGE_WIT_OK\n'
                                    'HOME_WIT_STAGE_INJ_OK\n'))
        self.assertTrue(st.get('hw_stage_ok'))

    def test_hw_ready_gives_up_after_one_resend(self):
        st, sent = {}, []
        self.assertFalse(_ready_with(st, 10.0, sent, ''))
        # the re-send goes out on this call (it does not give up yet), then
        # the next timeout is the last word
        self.assertFalse(_ready_with(st, 10.0 + W.HW_STAGE_WAIT + 1, sent, ''))
        self.assertFalse(_ready_with(st, 10.0 + 2 * W.HW_STAGE_WAIT + 2, sent, ''))
        # the third timeout decides: True means "no more waiting", and the
        # failure is recorded so every HOME verdict fails closed
        self.assertTrue(_ready_with(st, 10.0 + 3 * W.HW_STAGE_WAIT + 3, sent, ''))
        self.assertFalse(st.get('hw_stage_ok'))
        self.assertEqual(st.get('hw_stage_failed'), '0')
        # first send + exactly one re-send
        self.assertLessEqual(len(sent), 2)

    def test_hw_count_reads_the_newest_block(self):
        tok = 'abcd1234'
        text = emit(tok, HW.BASELINE, ['show_count=1'])
        text += emit(tok, HW.VERIFY, verify_payload(show=4))
        recs = HW.parse_records(text, tok)
        self.assertEqual(W.hw_count(HW.blocks(recs, HW.VERIFY)), 4)
        self.assertEqual(W.hw_count(HW.blocks(recs, HW.BASELINE)), 1)
        self.assertIsNone(W.hw_count([]))
        self.assertIsNone(W.hw_count(HW.blocks(
            HW.parse_records(emit(tok, HW.VERIFY, ['show_count=x']), tok),
            HW.VERIFY)))

    def test_crash_since_ignores_earlier_tiles(self):
        tok = 'abcd1234'
        text = 'NAC_RT_CRASH sig=11 pc=0x1\n'          # an earlier tile
        text += emit(tok, HW.BASELINE, ['show_count=1'])
        text += emit(tok, HW.DISPATCH, dispatch_payload())
        self.assertEqual(W.hw_crash_since(1.0, text), 0)
        text += 'NAC_RT_CRASH sig=6 pc=0x2\n'          # after this dispatch
        self.assertEqual(W.hw_crash_since(1.0, text), 1)

    def test_frame_stats_reads_the_hmi_stream_not_the_composite(self):
        srv = FakeServer(frame_t=123.0, nonblack=180000)
        srv.latest_frame = Frame(1)            # the composite says something else
        stats = W.hmi_frame_stats(srv)
        self.assertEqual(stats['frame_t'], 123.0)
        self.assertEqual(stats['nonblack'], 180000)
        self.assertIsNotNone(stats['carousel'])

    def test_no_hmi_stream_means_no_frame(self):
        class Bare:
            _streams = {}
            latest_frame = None
        stats = W.hmi_frame_stats(Bare())
        self.assertIsNone(stats['frame_t'])
        self.assertEqual(stats['nonblack'], 0)

    def test_home_witness_off_switch(self):
        old = os.environ.get('SIX_HOME_WITNESS')
        try:
            for v in ('1', '', 'yes'):
                os.environ['SIX_HOME_WITNESS'] = v
                self.assertFalse(W.home_witness_off(), v)
            for v in ('0', 'no', 'false'):
                os.environ['SIX_HOME_WITNESS'] = v
                self.assertTrue(W.home_witness_off(), v)
        finally:
            if old is None:
                os.environ.pop('SIX_HOME_WITNESS', None)
            else:
                os.environ['SIX_HOME_WITNESS'] = old


def _ready_with(st, now, sent, console_text):
    """W.hw_ready with the console text injected (it reads a real run dir)."""
    d = tempfile.mkdtemp(prefix='ready-')
    p = Path(d) / 'console.log'
    p.write_text(console_text)
    old = W.STATE.get('run_dir')
    W.STATE['run_dir'] = d
    try:
        return W.hw_ready(st, now, sent.append, 'apps')
    finally:
        W.STATE['run_dir'] = old


if __name__ == '__main__':
    unittest.main(verbosity=2)


class PerTileDispatch(unittest.TestCase):
    def test_interleaved_duplicate_is_refused_even_with_new_token(self):
        st = {'hw_dispatches': {}}
        sent = []
        for tile in ('media', 'nav'):
            st['hw_token'] = HW.new_token()
            W.dispatch_home_once(st, tile, sent.append)
        st['hw_token'] = HW.new_token()
        with self.assertRaises(RuntimeError):
            W.dispatch_home_once(st, 'media', sent.append)
        self.assertEqual(st['hw_dispatches'], {'media': 1, 'nav': 1})
        self.assertEqual(len(sent), 2)
