#!/usr/bin/env python3
"""In-band release records: NACP pings and NACR CLI records/answers (2026-12-01).

Context (B7 / notes/STATUS-2026-11-29.md): after `-loadvm` the guest UART is
dead (resume-1: 0 console bytes in 8 min), so every guest-side park/release
marker is unobservable. The fix is to make the park observable over the stream
channel itself: the bridge pings the host (NACP + pid) and answers a CLI record
(NACR) with its own park state. These tests pin the wire format on both sides
and prove a frame can never be confused with a control record (and vice versa).
No QEMU, no firmware: real localhost sockets and the real parser.
"""
import select
import socket
import time
import struct
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import rt_viewer  # noqa: E402
from rt_viewer import CLI_ANSWER_SIZE, Frame, FrameParser, FRAME_HEADER  # noqa: E402


def frame(seq=1, w=2, h=2, fill=b'\x11\x22\x33'):
    pixels = fill * (w * h)
    return FRAME_HEADER.pack(b'NACF', seq, w, h, len(pixels)) + pixels


def ping(pid=4242):
    return b'NACP' + struct.pack('<I', pid)


def answer(action=rt_viewer.CLI_ATTEMPT, parked=1, wanted=1, listen=1, own=1,
           attempts=1, releases=0, watch=1, tcp=1):
    return b'NACR' + bytes((action, parked, wanted, listen, own,
                            attempts, releases, watch, tcp, 0))


class ParserControlRecordsTest(unittest.TestCase):
    def test_ping_is_counted_and_never_frame(self):
        p = FrameParser()
        count, newest = p.feed(ping(777))
        self.assertEqual((count, newest), (0, None))
        self.assertEqual(p.pings, 1)
        self.assertEqual(p.pids, {777})
        self.assertIsNotNone(p.last_ping)

    def test_frame_between_pings_is_kept(self):
        p = FrameParser()
        # one read: ping, frame, ping. The second ping must SURVIVE: a record
        # after a frame is the normal post-restore shape (cached frame, then
        # the release answer), so swallowing it would lose the release proof.
        payload = ping(777) + frame(seq=5) + ping(778)
        count, newest = p.feed(payload)
        self.assertEqual(count, 1)
        self.assertEqual(newest.sequence, 5)
        self.assertEqual(p.pids, {777, 778})

    def test_fragmented_ping_and_answer_survive_byte_by_byte(self):
        p = FrameParser()
        blob = ping(9) + answer() + frame(seq=2)
        newest = None
        for i in range(len(blob)):
            c, f = p.feed(blob[i:i + 1])
            if f is not None:
                newest = f
        self.assertEqual(p.pings, 1)
        self.assertEqual(len(p.cli_answers), 1)
        self.assertIsNotNone(newest)
        self.assertEqual(newest.sequence, 2)

    def test_cli_answer_decodes_state(self):
        got = rt_viewer.parse_cli_answer(answer(parked=1, own=3, tcp=8))
        self.assertTrue(got['valid'])
        self.assertEqual(got['action_name'], 'attempt')
        self.assertEqual(got['parked'], 1)
        self.assertTrue(got['listen_bound'])
        self.assertEqual(got['own_connects'], 3)
        self.assertEqual(got['tcp_state_name'], 'CLOSE_WAIT')

    def test_release_answer_is_recorded_in_stream_order(self):
        p = FrameParser()
        p.feed(answer(rt_viewer.CLI_RELEASE, parked=0, releases=1))
        p.feed(answer(rt_viewer.CLI_DIRECT, releases=1, watch=0))
        self.assertEqual([a['action_name'] for a in p.cli_answers],
                         ['release', 'direct'])
        self.assertEqual(p.cli_answers[0]['releases'], 1)

    def test_guest_wire_constants_match(self):
        """The C side and this parser must agree byte for byte."""
        src = (ROOT / 'emulator-rt/guest-src/nac_stream_bridge.c').read_text()
        self.assertIn('#define STREAM_CLI_ATTEMPT 1', src)
        self.assertIn('#define STREAM_CLI_RELEASE 2', src)
        self.assertIn('#define STREAM_CLI_DIRECT 3', src)
        self.assertIn('#define STREAM_CLI_STATUS 4', src)
        self.assertIn('#define STREAM_CLI_MAGIC "NACR"', src)
        self.assertIn("p[0] = 'N'; p[1] = 'A'; p[2] = 'C'; p[3] = 'P';", src)
        # the answer is magic + action + 9 state bytes (14 in total)
        self.assertEqual(CLI_ANSWER_SIZE, 4 + 10)
        body = src.split("out[n++] = 'N'; out[n++] = 'A'; out[n++] = 'C'; out[n++] = 'R';",
                         1)[1].split('if (s < 0)', 1)[0]
        # action + 5 state bytes + tcp state + reserved (the 4-byte magic is
        # already written above)
        self.assertEqual(body.count('out[n++]'), CLI_ANSWER_SIZE - 4, body)
        self.assertEqual(CLI_ANSWER_SIZE, 14)


class CliOverRealSocketTest(unittest.TestCase):
    """ViewerServer.cli_send against a fake guest (real loopback sockets)."""

    def setUp(self):
        # named ports: the combined-lane env may otherwise pick the slot range
        self.server = rt_viewer.ViewerServer(ports=[0], names=['hmi'])
        self.port = self.server.stream_port('hmi')
        self.guest = socket.create_connection(('127.0.0.1', self.port), timeout=2)
        # accept like the witness does: poll() until the listener has accepted
        deadline = time.monotonic() + 2.0
        while self.server._streams['hmi'].conn is None and time.monotonic() < deadline:
            self.server.poll()
            time.sleep(0.01)
        self.assertIsNotNone(self.server._streams['hmi'].conn, 'guest not accepted')
        self.seen = []

    def tearDown(self):
        self.guest.close()
        self.server.close()

    def _answerer(self, reply):
        def run():
            self.guest.settimeout(3)
            data = b''
            while len(data) < 6:
                chunk = self.guest.recv(6 - len(data))
                if not chunk:
                    return
                data += chunk
            self.seen.append(data)
            self.guest.sendall(reply + frame(seq=42))
        t = threading.Thread(target=run, daemon=True)
        t.start()
        return t

    def test_cli_release_round_trip(self):
        t = self._answerer(answer(rt_viewer.CLI_RELEASE, parked=0, releases=1))
        info = self.server.cli_send('hmi', rt_viewer.CLI_RELEASE, timeout_s=2.0)
        t.join(3)
        # 6 bytes: magic + action + pad. The guest consumes six per record
        # (see nac_stream_bridge.c input_thread); a 5-byte record is never
        # parsed, which is why no CLI ever answered before 2026-12-06.
        self.assertEqual(self.seen, [b'NACR\x02\x00'])
        self.assertTrue(info['sent'])
        self.assertTrue(info['answered'], info)
        self.assertEqual(info['answer']['action_name'], 'release')
        self.assertEqual(info['answer']['releases'], 1)
        # The frame the guest co-sent on the same socket is still a frame: no
        # byte of the control record may be consumed as frame data. cli_send
        # already fed the name of the same stream through the server parser,
        # so the frame must have been recorded by that very pass.
        st = self.server._streams['hmi']
        self.assertEqual(st.parser.cli_answers[-1]['action_name'], 'release')
        latest = self.server.stream_frames.get('hmi') or st.latest
        self.assertIsNotNone(latest, 'the co-sent frame was not parsed')
        self.assertEqual(latest.sequence, 42)

    def test_unanswered_cli_is_not_a_pass(self):
        """A connection that accepts writes but answers nothing (the sandbox
        resume signature) must report answered=False, never a release."""
        t = threading.Thread(target=lambda: (self.guest.settimeout(3),
                                             self.guest.recv(16)), daemon=True)
        t.start()
        info = self.server.cli_send('hmi', rt_viewer.CLI_ATTEMPT, timeout_s=0.6)
        t.join(3)
        self.assertTrue(info['sent'])
        self.assertFalse(info['answered'])
        self.assertNotIn('answer', info)

    def test_cli_without_connection_reports_not_connected(self):
        self.guest.close()
        deadline = time.monotonic() + 2.0
        while self.server.link_state('hmi')['connected'] and time.monotonic() < deadline:
            self.server.poll()   # sees EOF -> disconnect
            time.sleep(0.01)
        info = self.server.cli_send('hmi', rt_viewer.CLI_ATTEMPT, timeout_s=0.2)
        self.assertFalse(info['sent'])
        self.assertEqual(info['error'], 'not connected')

    def _settle(self, data, want_pings):
        """Send, then poll until the server's non-blocking recv sees it.

        poll() reads what is available; a loopback write is not guaranteed to
        be visible in the very first read, so the test polls like the witness
        does instead of asserting on one non-deterministic pass.
        """
        self.guest.sendall(data)
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline:
            self.server.poll()
            if self.server.link_state('hmi').get('pings', 0) >= want_pings:
                return
            time.sleep(0.01)

    def test_link_state_tracks_pings(self):
        self._settle(ping(31337) + ping(31337), 2)
        state = self.server.link_state('hmi')
        self.assertTrue(state['connected'])
        self.assertEqual(state['pings'], 2)
        self.assertEqual(state['pids'], [31337])
        self.assertLess(state['last_ping_age_s'], 5)


class ProbeListenerCliTest(unittest.TestCase):
    """probe_cli_send against a fake parked bridge (real loopback sockets).

    A parked capture has no stream fd, so the probe listener is the only control
    socket that exists before a release. It must carry the same NACP/Ping and
    NACR records, and a missing answer is never a pass.
    """

    def _serve_once(self, reply_parked=1, action=None, with_ping=True,
                    with_answer=True):
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(('127.0.0.1', 0))
        srv.listen(1)
        port = srv.getsockname()[1]
        seen = {}

        def run():
            try:
                conn, _ = srv.accept()
                conn.settimeout(3)
                if with_ping:
                    conn.sendall(ping(5150))
                data = b''
                while len(data) < 6:
                    chunk = conn.recv(6 - len(data))
                    if not chunk:
                        break
                    data += chunk
                seen['record'] = data
                if with_answer and len(data) >= 5:
                    conn.sendall(answer(action if action is not None else data[4],
                                       parked=reply_parked))
                conn.close()
            finally:
                srv.close()

        t = threading.Thread(target=run, daemon=True)
        t.start()
        return port, t, seen

    def test_probe_attempt_round_trip_names_the_park(self):
        server = rt_viewer.ViewerServer(ports=[0], names=['hmi'])
        try:
            port, t, seen = self._serve_once(reply_parked=1)
            info = server.probe_cli_send(port, rt_viewer.CLI_ATTEMPT, timeout_s=2.0)
            t.join(3)
            self.assertEqual(seen['record'], b'NACR\x01\x00')
            self.assertTrue(info['answered'], info)
            self.assertEqual(info['transport'], 'probe-listener')
            self.assertEqual(info['ping_pid'], 5150)
            self.assertEqual(info['answer']['parked'], 1)
            self.assertTrue(info['answer']['listen_bound'])
        finally:
            server.close()

    def test_probe_release_answer_is_a_pass_but_silence_is_not(self):
        server = rt_viewer.ViewerServer(ports=[0], names=['hmi'])
        try:
            port, t, _ = self._serve_once(reply_parked=0, action=rt_viewer.CLI_RELEASE)
            info = server.probe_cli_send(port, rt_viewer.CLI_RELEASE, timeout_s=2.0)
            t.join(3)
            self.assertTrue(info['answered'], info)
            self.assertEqual(info['answer']['action_name'], 'release')
            self.assertEqual(info['answer']['parked'], 0)

            port2, t2, _ = self._serve_once(with_answer=False)
            silent = server.probe_cli_send(port2, rt_viewer.CLI_ATTEMPT, timeout_s=0.3)
            t2.join(3)
            self.assertTrue(silent['sent'])
            self.assertFalse(silent['answered'])
            self.assertTrue('no NACR answer' in silent['error']
                            or 'eof' in silent['error'], silent)
        finally:
            server.close()

    def test_probe_refused_reports_the_connection_error(self):
        server = rt_viewer.ViewerServer(ports=[0], names=['hmi'])
        try:
            # bind and close: nothing listens there any more
            probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            probe.bind(('127.0.0.1', 0))
            port = probe.getsockname()[1]
            probe.close()
            info = server.probe_cli_send(port, rt_viewer.CLI_ATTEMPT, timeout_s=0.3)
            self.assertFalse(info['sent'])
            self.assertFalse(info['answered'])
            self.assertIn('Error', info['error'])
        finally:
            server.close()


class ProbeGuestSourceTest(unittest.TestCase):
    """The C side must keep the probe listener on the same wire protocol."""

    def setUp(self):
        self.src = (ROOT / 'emulator-rt/guest-src/nac_stream_bridge.c').read_text()

    def test_probe_listener_answers_nacr(self):
        self.assertIn('static int park_probe_control(int conn)', self.src)
        self.assertIn('transport=listen', self.src)
        # the answer is built by the SAME function as the frame socket's
        self.assertIn('make_cli_answer(action, stream_link_state(), out)', self.src)
        self.assertIn('cli_apply_release(3)', self.src)

    def test_probe_accepts_the_six_byte_record(self):
        # the record length must match the host's CLI_SIZE (6), not the old 5
        self.assertIn('if (n >= 6) break;', self.src)

    def test_release_consumes_the_marker(self):
        # a probe/timer release must unlink the capture marker, otherwise the
        # restore loop re-parks on the next iteration and never streams again
        branch = self.src.split('if (park_window_step(t_park_ms)) {', 1)[1]
        branch = branch.split('if (stream_park_release_reason == 0)', 1)[0]
        self.assertIn('unlink(stream_park_path);', branch)


class ReverseControlSourceTest(unittest.TestCase):
    """The reverse control channel must stay wired end to end (2026-12-06)."""

    def test_guest_dials_the_control_channel(self):
        src = (ROOT / 'emulator-rt/guest-src/nac_stream_bridge.c').read_text()
        self.assertIn('NAC_RT_STREAM_CTL_CONNECTED', src)
        self.assertIn('static int stream_ctl_step(void)', src)
        self.assertIn('transport=ctl', src)
        # a parked capture's socket is closed and re-dialled, never trusted
        self.assertIn('NAC_RT_STREAM_CTL_LOST', src)

    def test_rt_start_forwards_the_ctl_env_to_the_hmi(self):
        src = (ROOT / 'emulator-rt/guest/rt-start.sh').read_text()
        self.assertIn('NAC_RT_STREAM_CTL=${NAC_RT_STREAM_CTL:-}', src)

    def test_launcher_forwards_and_preamble_splits_the_ctl_env(self):
        src = (ROOT / 'tools/qemu_rt3.py').read_text()
        self.assertIn("'STREAM_CTL'", src)
        self.assertIn("'NAC_RT_STREAM_CTL',", src)

    def test_control_port_is_inside_the_slot_block(self):
        import qemu_slots
        for slot in (1, 2, 3):
            ctl = qemu_slots.control_port(slot)
            self.assertEqual(ctl, qemu_slots.port_for('hmi', slot) + 51)
            self.assertNotIn(ctl, qemu_slots.slot_ports(slot))
            self.assertNotEqual(ctl, qemu_slots.probe_port(slot))
            # never in the next slot's stream window
            self.assertLess(ctl, qemu_slots.port_for('hmi', slot) + 100)


class ReleaseClaimTextTest(unittest.TestCase):
    """_release_claim must name WHAT failed, never just 'unreleased'."""

    def setUp(self):
        sys.path.insert(0, str(ROOT / 'tools'))
        import instant_boot
        self.ib = instant_boot

    def test_no_frame_with_dead_stream_names_the_listener(self):
        claim = self.ib._release_claim({
            'stream_release': {
                'requested': True, 'mode': 'unreleased',
                'inband': {'attempt_done': True, 'conn_without_answer': 2},
            },
            'within_5s_budget': False,
        })
        self.assertIn('fresh frame at none', claim)
        self.assertIn('2 stream connections accepted writes', claim)

    def test_no_frame_with_no_stream_socket(self):
        claim = self.ib._release_claim({'stream_release': {
            'requested': True, 'mode': 'unreleased',
            'claim_carrier': 'no-stream-socket'}})
        self.assertIn('no guest stream socket', claim)

    def test_release_answered_still_no_frame_is_stated(self):
        claim = self.ib._release_claim({'stream_release': {
            'requested': True, 'mode': 'cli-inband',
            'inband': {'attempt_done': True, 'release_mode': 'cli-inband',
                       'cli_release_at_s': 1.25,
                       'attempts': [{'answered': True, 'answer': {'parked': 1}}]}}})
        self.assertIn('release over the stream ANSWERED at 1.25s', claim)

    def test_frame_present_keeps_the_plain_form(self):
        claim = self.ib._release_claim({'stream_release': {
            'mode': 'cli-inband', 'fresh_frame_after_load_s': 0.84},
            'within_5s_budget': True})
        self.assertEqual(claim, 'cli-inband: fresh frame at 0.84 s, within-5s')


if __name__ == '__main__':
    unittest.main()
