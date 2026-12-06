#!/usr/bin/env python3
"""Offline reconnect/state-cleanup regressions for the cold-boot stream receiver.

Scope: the ordinary cold-boot shipped-UI lane (``tools/rt_viewer.py``), not the
instant-boot/savevm lane. No QEMU, no guest build, no firmware: real loopback
sockets and the real NACF/NACP wire records the shipped bridge emits.

The shipped bridge (``emulator-rt/guest-src/nac_stream_bridge.c``) pings NACP
once a second on its live socket and, when a send/receive fails, closes the
socket and dials again. The receiver must therefore:

* never let a half-open incumbent (no FIN arrives) block the guest's retry --
  a newer connection that speaks NACF/NACP may take over a silent stream;
* never let an unrelated local connect (or a partial header) displace a live
  stream, and never send input to a socket other than the displayed stream's;
* never present a partial NACF record as a frame, never mix it with the next
  connection, and keep torn-record evidence for the run log;
* survive transient accept errors and clear a parked waiter at the restore
  barrier, so one failed handshake cannot end the viewer.
"""
import socket
import struct
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from rt_viewer import (  # noqa: E402
    FRAME_HEADER, INPUT_PACKET, MAX_FRAME_BYTES, FrameParser, ViewerServer,
)


def build_frame(seq, width=2, height=2, fill=b'\x01\x02\x03'):
    """One well-formed NACF packet plus the exact RGB24 payload it carries."""
    pixels = fill * (width * height)
    return FRAME_HEADER.pack(b'NACF', seq, width, height, len(pixels)) + pixels, pixels


def ping(pid=4242):
    return b'NACP' + struct.pack('<I', pid)


def connect(server):
    return socket.create_connection(('127.0.0.1', server.port), timeout=2)


def pump(server, predicate, timeout=3.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        server.poll()
        if predicate():
            return True
        time.sleep(0.005)
    return False


def read_naci(sock, timeout=2.0):
    sock.settimeout(timeout)
    data = b''
    while len(data) < INPUT_PACKET.size:
        chunk = sock.recv(INPUT_PACKET.size - len(data))
        if not chunk:
            break
        data += chunk
    return INPUT_PACKET.unpack(data) if len(data) == INPUT_PACKET.size else None


def peer_closed(sock, timeout=2.0):
    """True once the receiver has closed its end (FIN or RST), never a guess."""
    sock.settimeout(timeout)
    try:
        return sock.recv(16) == b''
    except ConnectionResetError:
        return True
    except (BlockingIOError, socket.timeout):
        return False


class ParserPartialRecordTest(unittest.TestCase):
    """FrameParser must hold partial records without inventing frames."""

    def test_control_bytes_inside_a_partial_frame_are_payload(self):
        # The NACP magic appears *inside* RGB24 bytes. Until the declared body
        # is complete the parser must not scan it as a control record.
        payload = ping(7) + b'\x00' * 40
        blob = FRAME_HEADER.pack(b'NACF', 3, 4, 4, len(payload)) + payload
        parser = FrameParser()
        for cut in range(0, len(blob), 7):
            parser.feed(blob[cut:cut + 7])
        self.assertEqual(parser.pings, 0, 'a ping inside a frame body was split out')
        self.assertEqual(parser.pids, set())
        self.assertEqual(parser.partial_frame, 0)
        self.assertFalse(parser.buffer)

    def test_partial_header_is_held_not_rejected(self):
        header = FRAME_HEADER.pack(b'NACF', 4, 2, 2, 12)
        parser = FrameParser()
        self.assertEqual(parser.feed(header[:11]), (0, None))
        self.assertGreater(parser.partial_frame, 0)
        count, newest = parser.feed(header[11:] + b'\x10' * 12)
        self.assertEqual(count, 1)
        self.assertEqual((newest.sequence, newest.width, newest.height), (4, 2, 2))
        self.assertEqual(newest.pixels, b'\x10' * 12)

    def test_partial_frame_and_partial_ping_are_distinguished(self):
        frame_parser = FrameParser()
        frame_parser.feed(FRAME_HEADER.pack(b'NACF', 1, 2, 2, 12) + b'\x01' * 5)
        self.assertGreater(frame_parser.partial_frame, 0)

        ping_parser = FrameParser()
        ping_parser.feed(ping(9)[:6])
        self.assertGreater(len(ping_parser.buffer), 0)
        self.assertEqual(ping_parser.partial_frame, 0,
                         'a partial control record is not a torn frame')

    def test_illegal_declared_size_is_not_a_partial_frame(self):
        parser = FrameParser()
        parser.feed(FRAME_HEADER.pack(b'NACF', 1, 2, 2, 0xFFFFFFFF))
        self.assertEqual(parser.partial_frame, 0)
        self.assertEqual(MAX_FRAME_BYTES, 24 * 1024 * 1024)


class StaleConnectionTest(unittest.TestCase):
    """A silent/half-open incumbent must not wedge the next guest connection."""

    def test_half_open_incumbent_yields_to_a_verified_newcomer(self):
        with ViewerServer(port=0, stale_after_s=0.2, pending_grace_s=5.0) as server:
            first = connect(server)
            first.sendall(build_frame(seq=1, fill=b'\x10\x20\x30')[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            st = server._order[0]
            conn_before, gen_before = st.conn, st.generation
            self.assertTrue(server.can_queue(1, 1))

            # The "guest" redials before the host noticed any FIN (half-open).
            second = connect(server)
            blob, pixels = build_frame(seq=2, width=3, height=1,
                                       fill=b'\xaa\xbb\xcc')
            second.sendall(ping(4242) + blob)

            self.assertTrue(pump(server, lambda: st.replaced == 1),
                            'stale incumbent was never replaced: %s'
                            % server.link_state('hmi'))
            self.assertIsNot(st.conn, conn_before)
            self.assertGreater(st.generation, gen_before)
            self.assertEqual(st.frames, 1)
            self.assertEqual(server.frames, 2, 'total_frames must span connections')
            frame = server.latest_frame
            self.assertEqual((frame.sequence, frame.width, frame.height), (2, 3, 1))
            self.assertEqual(frame.pixels, pixels, 'torn/mixed pixels reached the UI')

            state = server.link_state('hmi')
            self.assertEqual(state['replaced'], 1)
            self.assertEqual(state['pids'], [4242], 'new-connection ping pid expected')
            self.assertFalse(state['pending'])
            self.assertEqual(state['torn_frames'], 0)

            # Input belongs to the connection that supplied the displayed frame.
            self.assertTrue(server.queue_input(1, 1, 0))
            server.poll()
            self.assertEqual(read_naci(second), (b'NACI', 1, 1, 0))
            self.assertTrue(peer_closed(first), 'the stale socket stayed open')

    def test_unverified_waiter_cannot_steal_a_live_stream(self):
        with ViewerServer(port=0, stale_after_s=0.15, pending_grace_s=0.12) as server:
            first = connect(server)
            first.sendall(build_frame(seq=1)[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            st = server._order[0]
            conn_before, gen_before = st.conn, st.generation

            second = connect(server)  # sends nothing: a probe / stray connect
            self.assertTrue(pump(server, lambda: st.pending is not None, timeout=1.0),
                            'the waiter was never accepted')
            self.assertTrue(pump(server, lambda: st.pending is None),
                            'an unverified waiter was kept forever')
            self.assertIs(st.conn, conn_before)
            self.assertEqual(st.generation, gen_before)
            self.assertEqual(st.replaced, 0)
            self.assertEqual(server.latest_frame.sequence, 1)

            self.assertTrue(server.queue_input(1, 0, 0))
            server.poll()
            self.assertEqual(read_naci(first), (b'NACI', 1, 0, 0))
            self.assertTrue(peer_closed(second), 'the dropped waiter stayed open')

    def test_partial_header_on_a_waiter_is_not_takeover_evidence(self):
        with ViewerServer(port=0, stale_after_s=0.15, pending_grace_s=0.12) as server:
            first = connect(server)
            first.sendall(build_frame(seq=1)[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            st = server._order[0]
            conn_before = st.conn

            second = connect(server)
            second.sendall(b'garbage' + FRAME_HEADER.pack(b'NACF', 3, 4, 4, 48)[:9])
            self.assertTrue(pump(server, lambda: st.pending is not None, timeout=1.0))
            self.assertTrue(pump(server, lambda: st.pending is None))
            self.assertIs(st.conn, conn_before)
            self.assertEqual(st.replaced, 0)
            self.assertEqual(server.latest_frame.sequence, 1)
            self.assertTrue(peer_closed(second), 'the dropped waiter stayed open')

    def test_live_pinging_incumbent_keeps_the_stream(self):
        with ViewerServer(port=0, stale_after_s=0.15, pending_grace_s=0.12) as server:
            first = connect(server)
            first.sendall(build_frame(seq=1)[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            st = server._order[0]
            conn_before = st.conn

            second = connect(server)
            second.sendall(ping(77) + build_frame(seq=2)[0])
            self.assertTrue(pump(server, lambda: st.pending is not None, timeout=1.0))

            # The incumbent proves liveness while the waiter is parked.
            for _ in range(8):
                first.sendall(ping(111))
                server.poll()
                time.sleep(0.03)
            self.assertIs(st.conn, conn_before)
            self.assertGreaterEqual(st.parser.pings, 1)
            self.assertEqual(st.replaced, 0)
            self.assertEqual(server.latest_frame.sequence, 1)
            self.assertTrue(pump(server, lambda: st.pending is None),
                            'a second live client was drained forever')

            self.assertTrue(server.queue_input(1, 0, 0))
            server.poll()
            self.assertEqual(read_naci(first), (b'NACI', 1, 0, 0))

    def test_zero_stale_after_keeps_the_legacy_wait_for_eof(self):
        with ViewerServer(port=0, stale_after_s=0.0, pending_grace_s=0.12) as server:
            first = connect(server)
            first.sendall(build_frame(seq=1)[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            st = server._order[0]
            conn_before = st.conn

            second = connect(server)
            second.sendall(ping(5) + build_frame(seq=2)[0])
            self.assertTrue(pump(server, lambda: st.pending is not None, timeout=1.0))
            # No takeover while the incumbent is open: stale takeover is off.
            for _ in range(20):
                server.poll()
                time.sleep(0.01)
            self.assertIs(st.conn, conn_before)
            self.assertEqual(st.replaced, 0)
            self.assertEqual(server.latest_frame.sequence, 1)

            # When the incumbent finally dies, the parked verified connection
            # is adopted without losing the viewer (ordinary accept path).
            first.close()
            self.assertTrue(pump(server, lambda: st.conn is not None
                                 and st.conn is not conn_before
                                 and server.latest_frame is not None
                                 and server.latest_frame.sequence == 2))
            self.assertEqual(st.replaced, 0, 'an EOF adoption is not a stale takeover')
            self.assertTrue(server.can_queue(0, 0))
            self.assertTrue(server.queue_input(1, 0, 0))
            server.poll()
            self.assertEqual(read_naci(second), (b'NACI', 1, 0, 0))


class PartialFrameCleanupTest(unittest.TestCase):
    """A dead connection's partial record never reaches the next stream."""

    def test_partial_frame_on_dead_connection_is_discarded(self):
        with ViewerServer(port=0, stale_after_s=0.5) as server:
            first = connect(server)
            header = FRAME_HEADER.pack(b'NACF', 5, 4, 4, 48)
            first.sendall(header + b'\x07' * 10)
            st = server._order[0]
            self.assertTrue(pump(server, lambda: st.parser is not None
                                 and st.parser.partial_frame > 0))

            first.shutdown(socket.SHUT_WR)
            first.close()
            self.assertTrue(pump(server, lambda: not server.connected))

            self.assertIsNone(server.latest_frame, 'a torn frame reached the viewer')
            self.assertIsNone(st.latest)
            self.assertEqual(st.frames, 0)
            self.assertEqual(server.frames, 0)
            self.assertEqual(st.torn_frames, 1)
            self.assertEqual(st.partial_bytes, FRAME_HEADER.size + 10)
            self.assertFalse(server.can_queue(0, 0))

            # The reconnect starts from a clean parser and shows exactly its
            # own complete frame (no payload/dimension mixing).
            second = connect(server)
            blob, pixels = build_frame(seq=9, width=2, height=2,
                                       fill=b'\x11\x22\x33')
            second.sendall(blob)
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            frame = server.latest_frame
            self.assertEqual((frame.sequence, frame.width, frame.height), (9, 2, 2))
            self.assertEqual(frame.pixels, pixels)
            self.assertEqual(st.torn_frames, 1, 'the old partial must not be recounted')

    def test_partial_ping_on_dead_connection_is_not_a_torn_frame(self):
        with ViewerServer(port=0) as server:
            first = connect(server)
            first.sendall(ping(9)[:6])
            st = server._order[0]
            self.assertTrue(pump(server, lambda: st.parser is not None
                                 and len(st.parser.buffer) >= 6))
            first.shutdown(socket.SHUT_WR)
            first.close()
            self.assertTrue(pump(server, lambda: not server.connected))
            self.assertEqual(st.torn_frames, 0)
            self.assertEqual(st.partial_bytes, 0)

            second = connect(server)
            second.sendall(ping(77) + build_frame(seq=3)[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            state = server.link_state('hmi')
            self.assertEqual(state['pids'], [77], 'the dead partial ping leaked')
            self.assertEqual(state['pings'], 1)
            self.assertEqual(server.latest_frame.sequence, 3)


class AcceptAndBarrierCleanupTest(unittest.TestCase):
    """Transient accept errors and the restore barrier are state-clean."""

    def test_transient_accept_error_does_not_kill_the_viewer(self):
        class AbortingListener:
            def __init__(self):
                self.calls = 0

            def accept(self):
                self.calls += 1
                raise ConnectionAbortedError(103, 'Software caused connection abort')

            def close(self):
                pass

        with ViewerServer(port=0, stale_after_s=0.2) as server:
            st = server._order[0]
            real = st.listener
            aborter = AbortingListener()
            st.listener = aborter
            try:
                server.poll()  # must not raise
                self.assertEqual(aborter.calls, 1)
                self.assertIn('ConnectionAbortedError', st.accept_error or '')
                self.assertIsNone(st.conn)
            finally:
                st.listener = real

            guest = connect(server)
            guest.sendall(build_frame(seq=1)[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None),
                            'the viewer never recovered after the accept error')
            self.assertIsNone(st.accept_error)
            self.assertTrue(server.can_queue(0, 0))

    def test_restore_barrier_drops_a_parked_waiter(self):
        with ViewerServer(port=0, stale_after_s=30.0, pending_grace_s=30.0) as server:
            first = connect(server)
            first.sendall(build_frame(seq=1)[0])
            self.assertTrue(pump(server, lambda: server.latest_frame is not None))
            st = server._order[0]

            second = connect(server)
            second.sendall(ping(8) + build_frame(seq=2)[0])
            self.assertTrue(pump(server, lambda: st.pending is not None, timeout=1.0))
            conn_before = st.conn
            # A parked waiter is not the stream: input still belongs to the
            # displayed connection that supplied latest_frame.
            self.assertTrue(server.can_queue(0, 0))
            self.assertIs(st.conn, conn_before)
            self.assertTrue(server.queue_input(1, 0, 0))
            server.poll()
            self.assertEqual(read_naci(first), (b'NACI', 1, 0, 0))

            epoch = server.drop_all_streams('test barrier')
            self.assertIsNone(st.pending, 'a pre-barrier waiter survived the barrier')
            self.assertIsNone(st.latest)
            self.assertIsNone(server.latest_frame)
            self.assertFalse(server.can_queue(0, 0))
            self.assertGreaterEqual(epoch, 0)
            self.assertTrue(peer_closed(second), 'the pre-barrier waiter stayed open')

            # Only a post-barrier connection can become the fresh stream.
            third = connect(server)
            third.sendall(build_frame(seq=4)[0])
            self.assertTrue(pump(server, lambda: server.generation > epoch
                                 and server.latest_frame is not None))
            self.assertEqual(server.latest_frame.sequence, 4)
            self.assertTrue(server.can_queue(0, 0))


if __name__ == '__main__':
    unittest.main()
