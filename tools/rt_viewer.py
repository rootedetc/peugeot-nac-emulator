#!/usr/bin/env python3
"""Show localhost NACF RGB24 frames in Tk and send NACI mouse events back.

Use /usr/bin/python3 on macOS if the default Python lacks tkinter.

Single-port legacy mode (``ViewerServer(port=5555)`` / ``--port 5555``) behaves
byte-for-byte like the original one-listener viewer: ``latest_frame`` is the
most recent raw frame, ``queue_input``/``queue_click_burst`` send to that one
guest unchanged. Multi-stream mode (``ViewerServer(ports=[5555,5556,5557])``)
accepts one guest per port, composites them into one 1920x720 WHD frame, and
routes WHD-space clicks to the correct stream. See notes/VIEWER-MULTISTREAM.md.
"""

import argparse
from collections import deque
from dataclasses import dataclass
from functools import cached_property
import io
import json
import os
from pathlib import Path
import re
import socket
import struct
import sys
import tempfile
import threading
import time
import zlib

from nac_multistream import (
    CLICK_TRANSFORMS,
    VIEW_MODES,
    WHD_HEIGHT,
    WHD_WIDTH,
    compose,
    default_stream_name,
    env_click_transform,
    env_name_map,
    env_ports,
    env_view_mode,
    expand_port_range,
    parse_name_map,
    parse_ports,
    transform_click_x,
    zone_for_x,
)


HOST = "127.0.0.1"
FRAME_HEADER = struct.Struct("<4sIIII")  # magic, sequence, width, height, RGB24 bytes
INPUT_PACKET = struct.Struct("<4sBII")   # magic, 0=move/1=press/2=release, x, y
# Host-internal record: the AppKit window sends view-local pointer coordinates
# plus the geometry it is displaying. The transport maps them to guest pixels
# with input_coords.map_pointer (deterministic, letterbox-aware) and only then
# emits the NACI record the guest understands. Never sent to a guest.
VIEW_INPUT_PACKET = struct.Struct("<4sBIIIIII")  # NACV, kind, x, y, view w/h, frame w/h
MAX_DIMENSION = 4096
MAX_FRAME_BYTES = 24 * 1024 * 1024
READ_SIZE = 64 * 1024
MAX_READS_PER_POLL = 96
MAX_QUEUED_INPUT = 256
POLL_MS = 15
# Instant-boot parked-capture release (see nac_stream_bridge.c
# park_window_step): the bridge unparks when one byte 0x01 arrives on its probe
# listener. The host sends exactly that byte and nothing else -- it is a
# liveness handshake, never guest input.
PARK_RELEASE_BYTE = b"\x01"

# Ordinary cold-boot reconnect policy (no savevm involved). The shipped
# bridge pings NACP once a second on its live stream, so a connection that has
# been silent for several seconds while a newer TCP connection waits is not
# the guest's current socket (a close() with unread input, a guest restart or
# an orphaned slirp peer can leave the old fd half-open with no FIN). A
# newcomer only becomes a takeover candidate after it has sent a protocol
# record (a complete NACF frame or a NACP ping), so an unrelated local connect
# can never steal the rendered stream. Both knobs are evidence-calibrated and
# can be overridden: NAC_RT_STALE_STREAM_S=0 disables takeover.
DEFAULT_STALE_STREAM_S = 10.0
DEFAULT_PENDING_STREAM_S = 2.0
MAX_ACCEPTS_PER_POLL = 8

# In-band control records (nac_stream_bridge.c, "in-band release over the
# stream channel"). The guest writes these on the SAME socket as the frames;
# the host writes a CLI record back on that socket. They are the only channel
# that survives a -loadvm (the restored UART is dead), so park/release state is
# read out of them instead of out of the guest console.
PING_MAGIC = b"NACP"          # guest -> host: magic + u32 LE pid, 1 Hz
PING_SIZE = 8
CLI_MAGIC = b"NACR"           # host -> guest: magic + action; answer is a NACR
CLI_SIZE = 5
CLI_ANSWER_SIZE = 14          # magic, action, parked, park_wanted, listen,
                              # own_connects, attempts, releases, watch,
                              # tcp_state, reserved
CLI_ATTEMPT, CLI_RELEASE, CLI_DIRECT, CLI_STATUS = 1, 2, 3, 4
# State bytes of a NACR answer: parked 0 = not parked, 1 = parked (ATTEMPT) or
# parked (STATUS); 2 = status only and not parked.
CONTROL_SIZES = {PING_MAGIC: PING_SIZE, CLI_MAGIC: CLI_ANSWER_SIZE}
CLI_ACTIONS = {CLI_ATTEMPT: "attempt", CLI_RELEASE: "release",
               CLI_DIRECT: "direct", CLI_STATUS: "status"}
TCP_STATES = {1: "ESTABLISHED", 2: "SYN_SENT", 6: "TIME_WAIT", 7: "CLOSE",
              8: "CLOSE_WAIT", 9: "LAST_ACK", 10: "LISTEN", 11: "CLOSING",
              12: "NEW_SYN_RECV"}


def parse_cli_answer(raw):
    """Decode one NACR answer into a plain dict (evidence-ready)."""
    if len(raw) < CLI_ANSWER_SIZE or raw[:4] != CLI_MAGIC:
        return {"raw": raw.hex(), "valid": False}
    action = raw[4]
    parked = raw[5]
    wanted, listen = raw[6], raw[7]
    own, attempts, releases, watch = raw[8], raw[9], raw[10], raw[11]
    state = raw[12]
    return {
        "valid": True, "action": action,
        "action_name": CLI_ACTIONS.get(action, "unknown"),
        "parked": parked, "park_wanted": bool(wanted),
        "listen_bound": bool(listen),
        "own_connects": own, "attempts": attempts, "releases": releases,
        "release_watch": watch,
        "tcp_state": None if state == 0xFF else state,
        "tcp_state_name": TCP_STATES.get(state, f"unknown({state})"),
    }


def _seconds_setting(explicit, env_name, default):
    """Resolve a non-negative seconds setting: explicit arg, env, default."""
    if explicit is not None:
        value = float(explicit)
        if value < 0:
            raise ValueError(f"{env_name} (or the explicit value) must be >= 0")
        return value
    raw = os.environ.get(env_name)
    if raw is None or not str(raw).strip():
        return default
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return default
    return value if value >= 0 else default


@dataclass(frozen=True)
class Frame:
    sequence: int
    width: int
    height: int
    pixels: bytes

    @cached_property
    def black(self):
        return self.pixels.count(0) == len(self.pixels)

    def ppm(self):
        return b"P6\n%d %d\n255\n" % (self.width, self.height) + self.pixels


class FrameParser:
    """Recover complete packets from fragmented or concatenated reads.

    Three record types share the socket (guest -> host):
    ``NACF`` a real RGB24 frame (unchanged), ``NACP`` the bridge's session
    liveness ping (magic + u32 LE pid, every second, so a restored-into guest
    process is identifiable and a dead link is provable), and ``NACR`` the
    bridge's in-band answer to a CLI record. Pings/answers are recorded for
    evidence and never mistaken for frames.
    """

    def __init__(self):
        self.buffer = bytearray()
        self.pings = 0
        self.pids = set()
        self.cli_answers = []
        self.last_ping = None     # (monotonic, pid)
        self.unparsed = 0         # bytes dropped as unrecognised junk

    def feed(self, data):
        """Return the number of complete packets and only the newest frame."""
        buf = self.buffer
        buf.extend(data)
        start = count = 0
        newest = None
        while True:
            # Control records (ping / CLI answer) are small and occur BETWEEN
            # frames, never inside one, so they are scanned for; when one lies
            # ahead of the next NACF, everything before it is junk to drop.
            control = None
            for tag, size in CONTROL_SIZES.items():
                at = buf.find(tag, start)
                if at >= 0 and (control is None or at < control[0]):
                    control = (at, size)
            magic = buf.find(b"NACF", start)
            if control is not None and (magic < 0 or control[0] < magic):
                at, size = control
                if len(buf) - at < size:
                    # partial control record: drop what precedes it, wait
                    if at > start:
                        self.unparsed += at - start
                        start = at
                    break
                if at > start:
                    self.unparsed += at - start
                self._record(buf[at:at + 4], bytes(buf[at:at + size]))
                start = at + size
                continue
            if magic < 0:
                # Keep a possible partial marker (up to 3 bytes of it can be at
                # the buffer end); other junk cannot start a packet.
                keep = max(start, len(buf) - 3)
                if keep > start:
                    self.unparsed += keep - start
                    start = keep
                break
            start = magic
            if len(buf) - start < FRAME_HEADER.size:
                break
            _, seq, width, height, size = FRAME_HEADER.unpack_from(buf, start)
            if not (0 < width <= MAX_DIMENSION and 0 < height <= MAX_DIMENSION
                    and size == width * height * 3 and size <= MAX_FRAME_BYTES):
                start += 1
                continue
            body = start + FRAME_HEADER.size
            end = body + size
            if len(buf) < end:
                break
            newest = Frame(seq, width, height, bytes(memoryview(buf)[body:end]))
            count += 1
            start = end
        del buf[:start]
        return count, newest

    def _record(self, tag, raw):
        """Keep one control record (never a frame)."""
        tag = bytes(tag)
        if tag == b"NACP":
            pid = struct.unpack("<I", raw[4:8])[0]
            self.pings += 1
            self.pids.add(pid)
            self.last_ping = (time.monotonic(), pid)
        elif tag == b"NACR":
            self.cli_answers.append(parse_cli_answer(raw))

    @property
    def partial_frame(self):
        """Bytes of an incomplete, valid NACF frame held at the buffer start.

        Disconnect evidence only: a partial *control* record or plain junk is
        not a torn frame and must not be counted as one. Returns 0 unless the
        buffer contains (after junk) a complete header declaring a legal frame
        whose body is still short -- exactly the shape ``feed`` waits on.
        """
        buf = self.buffer
        at = buf.find(b"NACF")
        if at < 0:
            return 0
        if len(buf) - at < FRAME_HEADER.size:
            return len(buf) - at
        _, _seq, width, height, size = FRAME_HEADER.unpack_from(buf, at)
        if (0 < width <= MAX_DIMENSION and 0 < height <= MAX_DIMENSION
                and size == width * height * 3 and size <= MAX_FRAME_BYTES):
            return len(buf) - at
        return 0


class InputQueue:
    """Send 13-byte records without interleaving or losing partial writes."""

    def __init__(self):
        self.pending = deque()
        self.offset = 0

    def push(self, event, x, y):
        packet = INPUT_PACKET.pack(b"NACI", event, x, y)
        # Collapse consecutive unsent moves, never buttons or a partially sent move.
        if (event == 0 and self.pending and self.pending[-1][4] == 0
                and (len(self.pending) > 1 or self.offset == 0)):
            self.pending[-1] = packet
        elif len(self.pending) < MAX_QUEUED_INPUT:
            self.pending.append(packet)
        elif event != 0:
            return False
        return True

    def flush(self, conn):
        # A short write may be followed by EAGAIN; keep the offset across polls.
        for _ in range(MAX_QUEUED_INPUT):
            if not self.pending:
                break
            packet = self.pending[0]
            try:
                sent = conn.send(packet[self.offset:])
            except BlockingIOError:
                break
            if not sent:
                raise ConnectionError("socket closed while sending input")
            self.offset += sent
            if self.offset == len(packet):
                self.pending.popleft()
                self.offset = 0


def map_input(x, y, width, height, scale):
    """Map a subsampled pixel to its source pixel, clamping off-canvas drags."""
    return (max(0, min(width - 1, x * scale)),
            max(0, min(height - 1, y * scale)))


@dataclass
class _Stream:
    """One listening port and its (at most one) live guest connection."""

    name: str
    port: int
    listener: socket.socket
    conn: object = None
    parser: object = None
    input: object = None
    generation: int = 0
    frame_generation: int = 0
    frames: int = 0            # frames on the current connection
    total_frames: int = 0      # frames across all connections
    disconnect_reason: object = None
    enabled: bool = True
    latest: object = None      # most recent raw Frame (held across disconnects)
    # Connection bookkeeping for the cold-boot reconnect policy. ``last_rx`` is
    # the monotonic time of the last byte on the CURRENT connection (set on
    # accept, so a silent-but-open fd ages from its accept); ``rx_bytes`` counts
    # bytes on it, so "accepted but never spoke" is distinguishable from "spoke
    # and went quiet".
    adopted_at: float = 0.0
    last_rx: float = 0.0
    # Monotonic time at which ``latest`` was DELIVERED as a complete frame
    # (not merely "bytes arrived": the bridge also sends a 1 Hz NACP ping, so
    # last_rx alone cannot order a frame against an event). The HOME witness
    # uses this to refuse a stale carousel still.
    frame_t: float = 0.0
    rx_bytes: int = 0
    torn_frames: int = 0       # partial frames discarded at disconnect/replace
    partial_bytes: int = 0     # bytes of those discarded partial frames
    accept_error: object = None
    replaced: int = 0          # stale incumbents replaced by a verified newcomer
    # A newer TCP connection accepted while ``conn`` is still held. It is
    # drained immediately (so the guest's 3 s send timeout cannot fire), but it
    # only replaces the incumbent under the policy in _resolve_pending().
    pending: object = None
    pending_parser: object = None
    pending_at: float = 0.0
    pending_last_rx: float = 0.0
    pending_valid: bool = False
    pending_frames: int = 0
    pending_rx: int = 0
    pending_latest: object = None

    @property
    def connected(self):
        return self.conn is not None


class ViewerServer:
    """Synchronously reserve listeners; drive all I/O with nonblocking poll().

    The launcher may start its guests as soon as construction returns. The
    object is safe to use from one thread at a time (normally the Tk main
    thread); a re-entrant lock now also serialises concurrent poll/queue calls.

    Legacy single-port mode
    -----------------------
    ``ViewerServer(port=5555)`` (or ``--port 5555``) creates one listener named
    ``hmi``. All the original attributes (``latest_frame``, ``frames``,
    ``connection_frames``, ``generation``, ``connected``, ``status()``,
    ``queue_input``, ``queue_click_burst``, ``port``) keep their exact old
    meaning and the compositor is an identity pass, so a 5x3 synthetic frame
    stays 5x3. WHD zone routing is **off** in this mode.

    Multi-stream mode
    -----------------
    ``ViewerServer(ports=[5555,5556,5557])`` / ``port_range=(5555,5557)`` /
    ``NAC_RT_STREAM_PORTS`` creates one listener per port. ``latest_frame`` is
    the composited 1920x720 WHD frame; raw frames are in ``stream_frames``.

    Reconnect policy (ordinary cold boot)
    -------------------------------------
    The shipped bridge redials after a failed send, so a newer TCP connection
    is always accepted and drained even while an incumbent fd is still held
    (a half-open peer can otherwise wedge the stream). It only replaces the
    incumbent after sending a NACF/NACP record and only when the incumbent has
    been silent for ``stale_after_s`` seconds (default 10 s; the live bridge
    pings once a second) or has never sent a byte. ``stale_after_s=0`` keeps
    the legacy "incumbent wins until EOF" behaviour. Input is only ever sent
    to the connection that supplied the displayed frame.
    """

    def __init__(self, port=5555, *, ports=None, port_range=None, names=None,
                 view_mode=None, click_transform=None,
                 stale_after_s=None, pending_grace_s=None):
        if ports is None and port_range is None:
            ports = env_ports()
        if ports is None and port_range is not None:
            ports = expand_port_range(port_range)
        if ports is None:
            ports = [port]
        port_list = [int(p) for p in ports]
        for p in port_list:
            if not 0 <= p <= 65535:
                raise ValueError("port must be in 0..65535")
        if not port_list:
            raise ValueError("at least one port is required")
        # Port 0 means "let the OS pick a free port"; several 0s are fine (each
        # listener gets its own ephemeral port). Concrete duplicates are not.
        concrete = [p for p in port_list if p != 0]
        if len(set(concrete)) != len(concrete):
            raise ValueError("duplicate ports are not allowed")

        self._multi = len(port_list) > 1
        self.view_mode = view_mode or env_view_mode()
        if self.view_mode not in VIEW_MODES:
            raise ValueError("view_mode must be one of %s" % (VIEW_MODES,))
        self.click_transform = click_transform or env_click_transform()
        if self.click_transform not in CLICK_TRANSFORMS:
            raise ValueError("click_transform must be one of %s" % (CLICK_TRANSFORMS,))
        # 0 disables stale takeover (the legacy "one connection at a time,
        # wait for EOF" behaviour); a positive value is seconds of silence.
        self.stale_after_s = _seconds_setting(
            stale_after_s, "NAC_RT_STALE_STREAM_S", DEFAULT_STALE_STREAM_S)
        self.pending_grace_s = _seconds_setting(
            pending_grace_s, "NAC_RT_PENDING_STREAM_S", DEFAULT_PENDING_STREAM_S)

        name_map = dict(env_name_map())
        index_names = {}
        explicit_names = False
        if names is not None:
            if isinstance(names, dict):
                name_map.update({int(k): v for k, v in names.items()})
            else:
                # A list/tuple aligned with the ports list (index-based, so it
                # also works when several ports are the ephemeral 0).
                if len(names) != len(port_list):
                    raise ValueError("names list must match the number of ports")
                index_names = {i: n for i, n in enumerate(names)}
        explicit_names = bool(index_names or name_map)

        self._lock = threading.RLock()
        self._streams = {}
        self._by_port = {}
        listeners = []
        try:
            for index, p in enumerate(port_list):
                listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                listeners.append(listener)
                try:
                    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    listener.bind((HOST, p))
                    listener.listen(4)
                    listener.setblocking(False)
                except BaseException:
                    raise
                bound = listener.getsockname()[1]
                if index in index_names:
                    name = index_names[index]
                elif self._multi:
                    name = name_map.get(bound) or name_map.get(p) or default_stream_name(bound, index)
                else:
                    name = name_map.get(bound) or name_map.get(p) or "hmi"
                if name in self._streams:
                    raise ValueError("duplicate stream name %r" % name)
                st = _Stream(name=name, port=bound, listener=listener)
                self._streams[name] = st
                self._by_port[bound] = st
        except BaseException:
            for listener in listeners:
                listener.close()
            raise

        # With no explicit name map, guarantee a sidebar source: promote the
        # first listener to "hmi" if the port convention did not already.
        if self._multi and "hmi" not in self._streams and not explicit_names:
            first = next(iter(self._streams.values()))
            old_name = first.name
            first.name = "hmi"
            self._streams = {"hmi" if n == old_name else n: st
                             for n, st in self._streams.items()}

        self._order = list(self._streams.values())
        self._primary = self._order[0]
        self._hmi = self._streams.get("hmi") or self._primary
        self.port = self._primary.port
        self.focus = None
        self.composited_frame = None
        self.latest_frame = None
        self._composite_sig = None
        self._composite_seq = 0

        # Legacy scalar view of the primary stream (kept as plain attributes so
        # status()/queue_* and every existing witness see the old values).
        self._generation = 0
        self.generation = 0
        self.frame_generation = 0
        self.frames = 0
        self.connection_frames = 0
        self.disconnect_reason = None

    # -- construction introspection -----------------------------------------

    @property
    def multi(self):
        return self._multi

    @property
    def streams(self):
        return [st.name for st in self._order]

    @property
    def stream_ports(self):
        return {st.name: st.port for st in self._order}

    @property
    def stream_frames(self):
        """``name -> latest raw Frame`` (``None`` until that stream sends)."""
        return {name: st.latest for name, st in self._streams.items()}

    @property
    def connected(self):
        if self._multi:
            return any(st.conn is not None for st in self._order)
        return self._primary.conn is not None

    # Legacy private aliases (some older harnesses peek at these).
    @property
    def _conn(self):
        return self._primary.conn

    @property
    def _parser(self):
        return self._primary.parser

    @property
    def _input(self):
        return self._primary.input

    # -- lifecycle ----------------------------------------------------------

    def _accept(self, st):
        """Drain this poll's waiters; only the newest connection is kept.

        The old code refused to accept at all while ``st.conn`` was set. A
        cold-boot guest that closes and redials (its NACF send failed, or its
        HMI restarted) can then queue behind an incumbent whose FIN never
        arrives -- a half-open slirp peer, or a close() with unread input that
        became an RST the host has not read yet. The guest's cached 4.1 MB
        frame would block into its 3 s SO_SNDTIMEO and every retry would fail
        the same way. Accepting the waiter fixes that, and keeping only the
        newest one avoids adopting an older dead retry as the live stream.

        Transient accept errors (ECONNABORTED, EMFILE, ...) are recorded on the
        stream, never raised: one rejected handshake must not end the viewer.
        """
        newest = None
        for _ in range(MAX_ACCEPTS_PER_POLL):
            try:
                conn, _ = st.listener.accept()
            except BlockingIOError:
                break
            except OSError as exc:
                st.accept_error = f"{type(exc).__name__}: {exc}"
                break
            try:
                conn.setblocking(False)
            except OSError as exc:
                st.accept_error = f"{type(exc).__name__}: {exc}"
                try:
                    conn.close()
                except OSError:
                    pass
                continue
            if newest is not None:
                try:
                    newest.close()
                except OSError:
                    pass
            newest = conn
        if newest is None:
            return
        st.accept_error = None
        if st.conn is None:
            # No incumbent: the newest waiter is the stream, exactly like the
            # old accept path (and generation bumps once).
            if st.pending is not None:
                self._drop_pending(st, "superseded by a newer connection")
            self._adopt(st, newest)
        else:
            self._park_pending(st, newest)

    def _adopt(self, st, conn, *, parser=None, frames=0, latest=None,
               rx_bytes=0, last_rx=None):
        """Make ``conn`` the live connection and reset per-connection state."""
        now = time.monotonic()
        st.conn = conn
        st.parser = parser if parser is not None else FrameParser()
        st.input = InputQueue()
        st.generation += 1
        self._generation += 1
        st.frames = frames
        st.adopted_at = now
        st.last_rx = last_rx or now
        st.rx_bytes = rx_bytes
        st.disconnect_reason = None
        if latest is not None:
            # This frame arrived on the connection that now owns the stream, so
            # it is fresh for the frame_generation == generation guard.
            st.latest = latest
            st.frame_generation = st.generation
            st.frame_t = now
        # Deliberately NOT resetting st.frame_generation when there is no
        # frame: queue_input must keep refusing until this new connection
        # actually streams one (the original freshness guard).

    def _park_pending(self, st, conn):
        """Hold a newer waiter without displacing the incumbent yet."""
        if st.pending is not None:
            self._drop_pending(st, "superseded by a newer connection")
        now = time.monotonic()
        st.pending = conn
        st.pending_parser = FrameParser()
        st.pending_at = st.pending_last_rx = now
        st.pending_valid = False
        st.pending_frames = 0
        st.pending_rx = 0
        st.pending_latest = None

    def _drop_pending(self, st, reason):
        """Close and forget the parked waiter (never touches the incumbent)."""
        conn = st.pending
        st.pending = st.pending_parser = None
        st.pending_valid = False
        st.pending_frames = 0
        st.pending_rx = 0
        st.pending_latest = None
        if conn is not None:
            try:
                conn.close()
            except OSError:
                pass
        return conn is not None

    def _promote_pending(self, st, *, take_over=False):
        """Replace the connection with the verified newer one.

        ``take_over`` is True only when a silent-but-open incumbent is being
        displaced; a promotion after EOF is the ordinary accept path and is
        not counted in ``st.replaced``.
        """
        conn = st.pending
        if conn is None:
            return False
        parser = st.pending_parser
        frames = st.pending_frames
        latest = st.pending_latest
        rx_bytes = st.pending_rx
        last_rx = st.pending_last_rx
        old = st.conn
        if old is not None:
            self._note_torn(st)
            try:
                old.close()
            except OSError:
                pass
        st.pending = st.pending_parser = None
        st.pending_valid = False
        st.pending_frames = 0
        st.pending_rx = 0
        st.pending_latest = None
        self._adopt(st, conn, parser=parser, frames=frames, latest=latest,
                    rx_bytes=rx_bytes, last_rx=last_rx)
        st.total_frames += frames
        if take_over:
            st.replaced += 1
        return True

    @staticmethod
    def _note_torn(st):
        """Record a partial frame that cannot be completed (evidence only)."""
        parser = st.parser
        if parser is not None:
            torn = parser.partial_frame
            if torn:
                st.torn_frames += 1
                st.partial_bytes += torn

    def _disconnect_stream(self, st, reason):
        self._note_torn(st)
        st.disconnect_reason = reason
        conn, st.conn = st.conn, None
        st.parser = st.input = None
        st.last_rx = 0.0
        st.rx_bytes = 0
        if conn is not None:
            try:
                conn.close()
            except OSError:
                pass

    def _disconnect(self, reason, stream=None):
        """Legacy one-arg form disconnects every stream (and parked waiters)."""
        if stream is None:
            for st in self._order:
                self._disconnect_stream(st, reason)
                self._drop_pending(st, reason)
        else:
            self._disconnect_stream(stream, reason)
            self._drop_pending(stream, reason)

    def drop_all_streams(self, reason):
        """Restore barrier for in-process loadvm (instant-boot smoke test).

        Closes every guest socket (including a parked newer waiter) and clears
        all held raw frames, so a stale frame or a pre-barrier connection can
        never be presented as a fresh post-load stream: only connections
        accepted after this call bump the generation, and queue_input keeps
        refusing until such a connection actually streams a frame. Returns the
        new epoch (server generation).
        """
        with self._lock:
            for st in self._order:
                self._disconnect_stream(st, reason)
                self._drop_pending(st, reason)
                st.latest = None
                st.frame_generation = 0
            # The barrier epoch is the generation BEFORE the bump: the first
            # connection accepted after the barrier lands on epoch+1, so the
            # smoke interaction's strict `generation > epoch` fresh-check
            # accepts exactly the first post-barrier frame.
            epoch = self.generation
            self._generation += 1
            self.generation = self._generation
            self.focus = None
            self._composite_sig = None
            self._rebuild_composite()
            return epoch

    def stream_generation(self, name):
        """Per-stream accept counter (increments on every new connection).

        This is the freshness baseline for a same-process restore: record it
        after the barrier and require a LARGER value later. It is deliberately
        not `self.generation`, which counts every stream's accepts and the
        barrier bump, so comparing the two is apples-to-oranges (smoke-2:
        epoch=36 vs hmi generations 0..6 -> input-ready could never fire).
        """
        with self._lock:
            st = self._streams.get(name)
            return st.generation if st is not None else 0

    def close(self):
        with self._lock:
            # _disconnect already drops parked waiters for the all-streams form;
            # keep the explicit listener close best-effort so a double close or
            # a dead fd never masks the shutdown.
            self._disconnect("listener closed")
            for st in self._order:
                try:
                    st.listener.close()
                except OSError:
                    pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # -- focus / enable -----------------------------------------------------

    def set_focus(self, name):
        """Focus an app stream (``None`` clears focus -> centre falls back to hmi).

        Unknown names are accepted but behave like no focus (safe for harnesses
        that name a stream before it connects). Returns the new focus value.
        """
        with self._lock:
            self.focus = name
            self._composite_sig = None  # force an immediate rebuild
            self._rebuild_composite()
            return self.focus

    def set_stream_enabled(self, name, enabled):
        """Enable/disable a stream's contribution to the composite and input.

        Disabled streams still accept/parse frames (so the guest socket never
        backs up) and stay visible in ``stream_frames`` for evidence, but are
        not composited and do not receive clicks. Returns False for unknown
        names.
        """
        with self._lock:
            st = self._streams.get(name)
            if st is None:
                return False
            st.enabled = bool(enabled)
            self._composite_sig = None
            self._rebuild_composite()
            return True

    def _focus_stream(self):
        if not self.focus:
            return None
        st = self._streams.get(self.focus)
        if st is None or st is self._hmi or not st.enabled or st.latest is None:
            return None
        return st

    # -- I/O ----------------------------------------------------------------

    def poll(self):
        """Accept guests, drain a bounded amount of data, flush input, composite.

        One stream's disconnect/error is isolated: the other listeners stay
        bound and their held frames stay available. A newer connection parked
        while the incumbent still looks open is drained here too (so the
        guest's cached frame never blocks into its send timeout) and may
        replace a silent incumbent in :meth:`_resolve_pending`.
        """
        with self._lock:
            changed = False
            for st in self._order:
                self._accept(st)
            for st in self._order:
                if st.pending is not None:
                    self._drain_pending(st)
            for st in self._order:
                if st.conn is None:
                    continue
                if st.input is not None:
                    try:
                        st.input.flush(st.conn)
                    except OSError:
                        # Never resume after an interrupted packet, but do not
                        # leave input permanently dead either: force a clean
                        # reconnect that rebuilds the queue.
                        self._input_fault(st, 'input flush error; reconnecting')
            for st in self._order:
                if st.conn is None:
                    continue
                count, frame, got, eof, error = self._drain(st.conn, st.parser)
                if got:
                    st.last_rx = time.monotonic()
                    st.rx_bytes += got
                if count:
                    st.frames += count
                    st.total_frames += count
                    st.latest = frame
                    st.frame_generation = st.generation
                    st.frame_t = time.monotonic()
                    changed = True
                if eof:
                    self._disconnect_stream(st, "guest disconnected")
                elif error is not None:
                    self._disconnect_stream(st, f"socket error: {error}")
            if self._resolve_pending():
                changed = True
            self._sync_legacy()
            if changed or self._composite_sig is None:
                self._composite_sig = None
                self._rebuild_composite()

    def _drain(self, conn, parser):
        """Read up to MAX_READS_PER_POLL chunks from one socket.

        Returns ``(frames, newest, bytes_read, eof, error)``. A short read is
        normal; only a zero-byte read is EOF. The parser owns any partial
        record across calls, so a frame split over many reads is completed
        without ever being exposed torn.
        """
        count = 0
        newest = None
        total = 0
        for _ in range(MAX_READS_PER_POLL):
            try:
                data = conn.recv(READ_SIZE)
            except BlockingIOError:
                return count, newest, total, False, None
            except OSError as exc:
                return count, newest, total, False, exc
            if not data:
                return count, newest, total, True, None
            total += len(data)
            found, frame = parser.feed(data)
            if found:
                count += found
                newest = frame
        return count, newest, total, False, None

    def _drain_pending(self, st):
        """Keep a parked newcomer drained and collect takeover evidence."""
        count, frame, got, eof, error = self._drain(st.pending, st.pending_parser)
        now = time.monotonic()
        if got:
            st.pending_last_rx = now
            st.pending_rx += got
        if count:
            st.pending_frames += count
            st.pending_latest = frame
            st.pending_valid = True
        parser = st.pending_parser
        if parser is not None and (parser.pings or parser.cli_answers):
            # A NACP ping (1 Hz from the real bridge) already proves the peer
            # speaks this protocol even before its first frame completes.
            st.pending_valid = True
        if eof:
            self._drop_pending(st, "guest disconnected before takeover")
        elif error is not None:
            self._drop_pending(st, f"socket error before takeover: {error}")

    def _resolve_pending(self):
        """Promote or drop a parked newcomer; return True if a stream changed.

        Promotion is deliberately conservative: the incumbent must have gone
        silent for ``stale_after_s`` (the live bridge pings every second) or
        have never sent a single byte while the newcomer sat waiting, and the
        newcomer must have produced protocol evidence. A live incumbent always
        keeps the stream -- input stays bound to the connection that supplied
        the displayed frame.
        """
        changed = False
        now = time.monotonic()
        for st in self._order:
            if st.pending is None:
                continue
            if st.conn is None:
                # The incumbent is already gone (EOF/error in this poll): the
                # parked connection is the only candidate, adopt it now.
                changed |= self._promote_pending(st)
                continue
            silent = now - (st.last_rx or st.adopted_at or st.pending_at)
            # The incumbent proved it is alive AFTER this waiter arrived.
            incumbent_alive = st.last_rx >= st.pending_at
            # Accepted but never spoke a single byte (not even a NACP ping): it
            # cannot be the live shipped bridge, so a verified waiter may take
            # over without waiting for the full stale window.
            unused = st.rx_bytes == 0 and (now - st.adopted_at) >= self.pending_grace_s
            waiter_quiet = now - max(st.pending_at, st.pending_last_rx) >= self.pending_grace_s
            if st.pending_valid and (
                    unused or (self.stale_after_s > 0 and silent >= self.stale_after_s)):
                changed |= self._promote_pending(st, take_over=True)
            elif self.stale_after_s > 0 and incumbent_alive and (
                    waiter_quiet or now - st.pending_at >= max(
                        self.stale_after_s, self.pending_grace_s)):
                # A live incumbent keeps the stream; the extra socket is only
                # a duplicate/probe and must not shadow it. Bound its stay so a
                # second live client cannot be drained forever.
                self._drop_pending(st, "live connection kept; newer waiter dropped")
            elif not st.pending_valid and waiter_quiet:
                # Nothing protocol-shaped arrived on the waiter: discard it.
                self._drop_pending(st, "waiter sent no stream record")
            # Otherwise the incumbent is silent and the waiter is still
            # proving itself (a 4.1 MB cached frame can span several polls):
            # keep draining it until it is verified or goes quiet.
        return changed

    def _sync_legacy(self):
        p = self._primary
        self.generation = self._generation
        self.frames = sum(st.total_frames for st in self._order)
        self.connection_frames = p.frames
        self.disconnect_reason = p.disconnect_reason
        self.frame_generation = p.frame_generation if not self._multi else self._generation

    def _rebuild_composite(self):
        """Refresh ``composited_frame`` / ``latest_frame`` deterministically."""
        if not self._multi:
            # Legacy identity composite: the raw frame IS the composited frame.
            self.composited_frame = self._primary.latest
            self.latest_frame = self.composited_frame
            return

        hmi_frame = self._hmi.latest if self._hmi.enabled else None
        app = self._focus_stream()
        app_frame = app.latest if app is not None else None
        sig = (self.view_mode, self.focus,
               tuple((st.name, st.enabled, id(st.latest)) for st in self._order))
        if sig == self._composite_sig and self.composited_frame is not None:
            self.latest_frame = self.composited_frame
            return

        hmi = (hmi_frame.width, hmi_frame.height, hmi_frame.pixels) if hmi_frame else None
        center = (app_frame.width, app_frame.height, app_frame.pixels) if app_frame else None
        result = compose(hmi, center, self.view_mode)
        if result is None:
            self.composited_frame = None
            self.latest_frame = None
            self._composite_sig = sig
            return
        w, h, pixels = result
        self._composite_seq += 1
        frame = Frame(self._composite_seq, w, h, pixels)
        self.composited_frame = frame
        self.latest_frame = frame
        self._composite_sig = sig

    # -- click routing ------------------------------------------------------

    def _route(self, fx, fy):
        """WHD frame-space (fx,fy) -> (stream, x, y) in that stream's space.

        Legacy single-port mode is a pure identity route (no WHD zones, no
        transform) -- this is what keeps every existing witness working.
        """
        if not self._multi:
            return self._primary, fx, fy
        zone = zone_for_x(fx)
        if zone in ("left", "right"):
            # Sidebars belong to hmi; coordinates are already in hmi space.
            return self._hmi, fx, fy
        app = self._focus_stream()
        if app is None or not app.enabled or app.latest is None:
            # No focused app: centre also belongs to hmi, unchanged.
            return self._hmi, fx, fy
        ax = transform_click_x(fx, self.click_transform)
        return app, ax, fy

    def _frame_dims(self):
        f = self.latest_frame
        return (f.width, f.height) if f is not None else (WHD_WIDTH, WHD_HEIGHT)

    def _stream_for_name(self, name):
        st = self._streams.get(name)
        if st is None:
            raise KeyError("unknown stream %r (streams: %r)" % (name, self.streams))
        return st

    def _input_fault(self, st, reason):
        """Recover from a failed NACI send instead of bricking host input.

        A send error is transient (the guest is busy launching an app, or the
        socket buffer is momentarily full). The previous behaviour nulled
        ``st.input`` and left the connection open, so nothing ever rebuilt the
        queue: every later click was rejected and a HOME press could never
        reach the guest -- exactly the apps-tile `queued=False focus=apps`
        signature in the B2 runs. Drop the interrupted packet and force a clean
        reconnect instead; the guest's input thread re-connects and re-sends
        its cached frame, which rebuilds the queue.
        """
        st.input = None
        self._disconnect_stream(st, reason)

    def can_queue(self, x, y, scale=1):
        """True when queue_input(x, y) would currently be accepted.

        Lets a witness wait for a healing stream (host dropped an idle guest
        socket; the guest reconnects and re-sends its cached frame, which
        takes seconds under TCG) instead of firing a click that gets
        rejected.
        """
        with self._lock:
            fw, fh = self._frame_dims()
            fx, fy = map_input(x, y, fw, fh, scale)
            st, _rx, _ry = self._route(fx, fy)
            return (st.conn is not None and st.input is not None
                    and st.latest is not None
                    and st.frame_generation == st.generation)

    def queue_input(self, event, x, y, scale=1):
        """Queue one NACI record, routing a WHD-space click to the right stream.

        Legacy single-port: exactly the old behaviour (map_input on the raw
        frame, one stream, unchanged coordinates). Multi-stream: (x,y) is first
        mapped from display space into the composited WHD frame space, routed by
        x-zone, then clamped to the target stream's own frame dimensions.
        """
        with self._lock:
            fw, fh = self._frame_dims()
            fx, fy = map_input(x, y, fw, fh, scale)
            st, rx, ry = self._route(fx, fy)
            if (st.conn is None or st.input is None or st.latest is None
                    or st.frame_generation != st.generation):
                return False
            frame = st.latest
            rx, ry = map_input(rx, ry, frame.width, frame.height, 1)
            if not st.input.push(event, rx, ry):
                self._disconnect_stream(st, "input queue overrun; waiting for reconnect")
                return False
            return True

    def queue_click_burst(self, x, y, gap_ms=35.0):
        """Queue move+press+release for one click, but let each packet out on its
        own poll so the guest's socket thread reads three separate packets.

        Why: the guest reads NACI out of one 16-byte buffer in a loop, so three
        packets that arrive coalesced are all parsed in a single iteration;
        the bridge would then see press+release while its 30 Hz frame pacing
        still holds it ``usleep()``-ing and never process the press -- exactly
        what a real human click (separated by tens of ms) never does. This is a
        host-side transport helper; the guest is untouched.

        Burst counts (3 packets: 0,1,2), press/release ordering, the
        MAX_QUEUED_INPUT guard and the one-packet-per-gap pacing are preserved
        verbatim; only the target stream is now selected by WHD zone routing.
        """
        with self._lock:
            fw, fh = self._frame_dims()
            fx, fy = map_input(x, y, fw, fh, 1)
            st, rx, ry = self._route(fx, fy)
            if (st.conn is None or st.input is None or st.latest is None
                    or st.frame_generation != st.generation):
                return False
            frame = st.latest
            rx, ry = map_input(rx, ry, frame.width, frame.height, 1)
            queue = st.input
            conn = st.conn
            for kind in (0, 1, 2):
                packet = INPUT_PACKET.pack(b'NACI', kind, rx, ry)
                if len(queue.pending) >= MAX_QUEUED_INPUT:
                    return False
                queue.pending.append(packet)
                deadline = time.monotonic() + gap_ms / 1000.0
                while queue.pending and time.monotonic() < deadline:
                    try:
                        queue.flush(conn)
                    except OSError:
                        self._input_fault(st, 'input flush error; reconnecting')
                        return False
                    if queue.pending:
                        time.sleep(0.002)
            return True

    def queue_click_stream(self, name, x, y, *, event=1, scale=1):
        """Queue ONE NACI record directly to a named stream.

        Bypasses WHD zone routing entirely: ``x,y`` are already in that
        stream's own frame space (after the optional display ``scale``). For a
        complete click call it three times with ``event=0,1,2`` or use
        :meth:`queue_click_burst_stream`. Returns False when that stream has no
        live connection / no frame on the current connection.
        """
        with self._lock:
            st = self._stream_for_name(name)
            if (st.conn is None or st.input is None or st.latest is None
                    or st.frame_generation != st.generation or not st.enabled):
                return False
            frame = st.latest
            rx, ry = map_input(x, y, frame.width, frame.height, scale)
            if not st.input.push(event, rx, ry):
                self._disconnect_stream(st, "input queue overrun; waiting for reconnect")
                return False
            return True

    def queue_click_burst_stream(self, name, x, y, gap_ms=35.0):
        """Full move+press+release burst directly to a named stream.

        Coordinates are in that stream's own frame space (no WHD transform).
        Same pacing/ordering guarantees as :meth:`queue_click_burst`.
        """
        with self._lock:
            st = self._stream_for_name(name)
            if (st.conn is None or st.input is None or st.latest is None
                    or st.frame_generation != st.generation or not st.enabled):
                return False
            frame = st.latest
            rx, ry = map_input(x, y, frame.width, frame.height, 1)
            queue = st.input
            conn = st.conn
            for kind in (0, 1, 2):
                packet = INPUT_PACKET.pack(b'NACI', kind, rx, ry)
                if len(queue.pending) >= MAX_QUEUED_INPUT:
                    return False
                queue.pending.append(packet)
                deadline = time.monotonic() + gap_ms / 1000.0
                while queue.pending and time.monotonic() < deadline:
                    try:
                        queue.flush(conn)
                    except OSError:
                        # Same failure handling as queue_click_burst.
                        self._input_fault(st, 'input flush error; reconnecting')
                        return False
                    if queue.pending:
                        time.sleep(0.002)
            return True

    # -- in-band control (park release over the stream, instant boot) --------

    def cli_send(self, name, action, timeout_s=2.0):
        """Write ONE CLI record on a live stream socket and wait for its answer.

        The answer is read through the parser on the server's next poll(), so a
        single-threaded witness never has two readers on the socket. Returns an
        evidence dict; ``answered`` is the only success flag (sending alone is
        never a pass).
        """
        with self._lock:
            st = self._streams.get(name)
            info = {"stream": name, "action": action,
                    "action_name": CLI_ACTIONS.get(action, str(action)),
                    "sent": False, "answered": False}
            if st is None:
                info["error"] = "unknown stream"
                return info
            if st.conn is None or st.parser is None:
                info["error"] = "not connected"
                return info
            before = len(st.parser.cli_answers)
            try:
                st.conn.settimeout(timeout_s)
                try:
                    st.conn.sendall(CLI_MAGIC + bytes((action,)))
                    info["sent"] = True
                    deadline = time.monotonic() + timeout_s
                    while len(st.parser.cli_answers) <= before:
                        if time.monotonic() > deadline:
                            break
                        try:
                            data = st.conn.recv(READ_SIZE)
                        except (BlockingIOError, socket.timeout):
                            continue
                        if not data:
                            info["error"] = "eof while waiting for the answer"
                            self._disconnect_stream(st, "guest disconnected")
                            break
                        # The bridge co-sends its cached real frame with the
                        # answer; feed() returns frames exactly like poll()'s
                        # reader, so account for them here too.
                        count, frame = st.parser.feed(data)
                        if count:
                            st.frames += count
                            st.total_frames += count
                            st.latest = frame
                            st.frame_generation = st.generation
                            info["frames"] = info.get("frames", 0) + count
                    if len(st.parser.cli_answers) > before:
                        info["answered"] = True
                        info["answer"] = dict(st.parser.cli_answers[-1])
                finally:
                    if st.conn is not None:
                        try:
                            # Keep it BLOCKING: a non-blocking socket drops
                            # whatever sendall() buffered if it has not left
                            # yet (seen on loopback: the record vanished), and
                            # poll() only ever calls flush()/recv() here.
                            st.conn.settimeout(None)
                        except OSError:
                            pass
            except OSError as exc:
                info["error"] = f"{type(exc).__name__}: {exc}"
            return info

    def link_state(self, name):
        """Session liveness of one stream: ping count, pid(s), age of the last.

        The reconnect/cleanup fields are host-side truth and safe to record in
        evidence: ``rx_bytes``/``silent_s`` describe the CURRENT connection,
        ``pending`` a newer waiter, ``replaced`` stale incumbents that yielded,
        and ``torn_frames``/``partial_bytes`` partial NACF records discarded at
        disconnect (never presented as frames).
        """
        with self._lock:
            st = self._streams.get(name)
            if st is None:
                return {"stream": name, "connected": False}
            extra = {
                "pending": st.pending is not None,
                "pending_valid": bool(st.pending_valid),
                "replaced": st.replaced,
                "rx_bytes": st.rx_bytes,
                "silent_s": (round(time.monotonic() - st.last_rx, 3)
                             if st.conn is not None and st.last_rx else None),
                "torn_frames": st.torn_frames,
                "partial_bytes": st.partial_bytes,
                "accept_error": st.accept_error,
            }
            if st.parser is None or st.conn is None:
                return {"stream": name, "connected": False, **extra}
            p = st.parser
            return {"stream": name, "connected": True,
                    "pings": p.pings, "pids": sorted(p.pids),
                    "last_ping_age_s": (round(time.monotonic() - p.last_ping[0], 3)
                                        if p.last_ping else None),
                    "last_ping_pid": p.last_ping[1] if p.last_ping else None,
                    "cli_answers": len(p.cli_answers),
                    "unparsed_bytes": p.unparsed, **extra}

    # -- parked-capture release (instant boot) -------------------------------

    def stream_port(self, name):
        """Bound TCP port of one stream's listener (``None`` for unknown names)."""
        with self._lock:
            st = self._streams.get(name)
            return st.port if st is not None else None

    def probe_stream_release(self, port, timeout=2.0, label="park"):
        """Send the ONE release byte to the bridge's probe listener on ``port``.

        The bridge's park window accepts a TCP connection on its own listener
        (``NAC_RT_STREAM_PARK_PORT``, default stream port + 100) and unparks on
        byte 0x01. Nothing else is sent, and nothing is sent to the stream
        listener: this is a liveness handshake, not guest input. Returns a
        plain dict so callers can record it as evidence (``sent`` is strictly
        "connect + send succeeded"; the guest-side effect is the EBUSY probe).
        """
        info = {"port": port, "byte": PARK_RELEASE_BYTE.hex(), "sent": False,
                "label": label, "address": "%s:%s" % (HOST, port)}
        if not port or not 0 < int(port) <= 65535:
            info["error"] = "no probe port configured"
            return info
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        try:
            sock.connect((HOST, int(port)))
            sock.sendall(PARK_RELEASE_BYTE)
            info["sent"] = True
        except OSError as exc:
            info["error"] = "%s: %s" % (type(exc).__name__, exc)
        finally:
            try:
                sock.close()
            except OSError:
                pass
        return info

    # -- status -------------------------------------------------------------

    def status(self):
        if self.connected:
            connection = "Guest connected"
        elif self.generation:
            connection = f"Waiting for reconnect ({self.disconnect_reason})"
        else:
            connection = f"Waiting for guest on {HOST}:{self.port}"
        if self.latest_frame is None:
            return f"{connection} | No frame received"
        frame = self.latest_frame
        held = "Last frame" if not self.connected or not self.connection_frames else "Frame"
        suffix = " | Black frame received" if frame.black else ""
        status = f"{connection} | {held} {frame.sequence}, {frame.width}×{frame.height}{suffix}"
        if self.connected and not self.connection_frames:
            status += " | No frame from this connection yet"
        if self._multi:
            live = ",".join(st.name for st in self._order if st.conn is not None) or "-"
            status += f" | streams={len(self._order)} live=[{live}] focus={self.focus or 'hmi'} mode={self.view_mode}"
        return status

    # -- evidence helpers ---------------------------------------------------

    def save_ppm(self, path):
        """Atomically dump the composited frame as a binary PPM."""
        if self.composited_frame is None:
            print('save_ppm: no composited frame yet; nothing to save', file=sys.stderr)
            return
        save_ppm(self.composited_frame, path)

    def save_png(self, path):
        """Atomically dump the composited frame as a PNG."""
        if self.composited_frame is None:
            print('save_png: no composited frame yet; nothing to save', file=sys.stderr)
            return
        save_png(self.composited_frame, path)

    def dump_stream_frames(self, directory):
        """Evidence capture: one PPM+PNG per raw stream plus the composite.

        Returns a manifest dict keyed by stream name; also writes
        ``manifest.json``. Missing frames are recorded as ``{}`` entries.
        """
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        manifest = {}
        for name, frame in self.stream_frames.items():
            safe = re.sub(r"[^A-Za-z0-9_.-]", "_", name) or "stream"
            entry = {}
            if frame is not None:
                ppm = directory / f"{safe}.ppm"
                png = directory / f"{safe}.png"
                save_ppm(frame, ppm)
                save_png(frame, png)
                entry = {"ppm": str(ppm), "png": str(png),
                         "width": frame.width, "height": frame.height,
                         "sequence": frame.sequence}
            manifest[name] = entry
        if self.composited_frame is not None:
            ppm = directory / "composite.ppm"
            png = directory / "composite.png"
            save_ppm(self.composited_frame, ppm)
            save_png(self.composited_frame, png)
            manifest["_composite"] = {"ppm": str(ppm), "png": str(png),
                                      "width": self.composited_frame.width,
                                      "height": self.composited_frame.height,
                                      "focus": self.focus, "view_mode": self.view_mode}
        (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        return manifest


def _atomic_write(path, data):
    path = Path(path)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as output:
            output.write(data)
        os.replace(temporary, path)
    except BaseException:
        os.unlink(temporary)
        raise


def save_ppm(frame, path):
    """Atomically publish the unscaled source pixels as a binary PPM."""
    _atomic_write(path, b"P6\n%d %d\n255\n" % (frame.width, frame.height) + frame.pixels)


def _png_chunk(kind, payload):
    chunk = kind + payload
    return struct.pack('>I', len(payload)) + chunk + struct.pack('>I', zlib.crc32(chunk) & 0xFFFFFFFF)


def _png_bytes_pure(width, height, rgb):
    """PNG encoder from tools/ppm_to_png.py (pure zlib+struct, no Pillow)."""
    rows = bytearray()
    stride = width * 3
    for y in range(height):
        rows.append(0)  # filter type none
        rows += rgb[y * stride:(y + 1) * stride]
    png = bytearray(b'\x89PNG\r\n\x1a\n')
    png += _png_chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
    png += _png_chunk(b'IDAT', zlib.compress(bytes(rows), 6))
    png += _png_chunk(b'IEND', b'')
    return bytes(png)


def save_png(frame, path):
    """Atomically publish a frame as PNG.

    Uses Pillow when available (fast); otherwise the pure-zlib encoder copied
    from tools/ppm_to_png.py, so /usr/bin/python3 needs no third-party module.
    """
    try:
        from PIL import Image
        buf = io.BytesIO()
        Image.frombytes("RGB", (frame.width, frame.height), frame.pixels).save(buf, format="PNG")
        data = buf.getvalue()
    except ImportError:
        import zlib
        data = _png_bytes_pure(frame.width, frame.height, frame.pixels)
    _atomic_write(path, data)


def run_viewer(server, *, scale=1, on_close=None, snapshot_path=None, poll_child=None,
               on_tick=None, watch=False):
    """Run Tk on the main thread using an already-bound ViewerServer.

    The caller owns the server. poll_child may be a Popen.poll-like callback;
    return its exit code if it exits, otherwise None on window close. on_close
    is called when the UI ends. snapshot_path automatically tracks new frames.
    on_tick is called once per poll on the UI thread (the physical-button bar
    injects its HOME clicks there, so they are ordered with real mouse input).
    """
    if not isinstance(scale, int) or scale < 1:
        raise ValueError("scale must be a positive integer")
    if watch:
        # view-only: the Tk frontend would otherwise forward real presses
        server.queue_input = lambda *a, **k: False
        server.queue_click_burst = lambda *a, **k: False
        server.queue_click_stream = lambda *a, **k: False
        server.queue_click_burst_stream = lambda *a, **k: False
    import tkinter as tk

    root = tk.Tk()
    root.title("NAC real-time emulation (QEMU sabrelite)")
    canvas = tk.Canvas(root, width=480, height=240, bg="black", bd=0, highlightthickness=0)
    canvas.pack(anchor="nw")
    image_item = canvas.create_image(0, 0, anchor="nw")
    status = tk.Label(root, text=server.status(), anchor="w")
    status.pack(fill="x")
    displayed = image = None
    last_render = None
    last_status = None
    snapshot_failed = False
    child_status = None
    child_deadline = None
    pressed = False
    generation = server.generation
    error = None

    def pump():
        nonlocal displayed, image, last_render, last_status, child_status, generation, pressed
        nonlocal snapshot_failed, error, child_deadline
        try:
            if on_tick is not None:
                on_tick()
            server.poll()
            if generation != server.generation or not server.connected:
                generation = server.generation
                pressed = False
            frame = server.latest_frame
            if frame is not None and frame is not last_render:
                last_render = frame
                photo = tk.PhotoImage(data=frame.ppm(), format="PPM")
                image = photo.subsample(scale) if scale > 1 else photo
                if displayed is None or (frame.width, frame.height) != (displayed.width, displayed.height):
                    canvas.configure(width=image.width(), height=image.height())
                canvas.itemconfigure(image_item, image=image)
                displayed = frame
                if snapshot_path is not None and not snapshot_failed:
                    try:
                        save_ppm(frame, snapshot_path)
                    except OSError as exc:
                        snapshot_failed = True
                        print(f"could not save viewer snapshot: {exc}", file=sys.stderr, flush=True)
            text = server.status()
            if text != last_status:
                status.configure(text=text)
                last_status = text
            if poll_child is not None and child_status is None:
                child_status = poll_child()
                if child_status is not None:
                    child_deadline = time.monotonic() + 0.25
            if child_deadline is not None and (not server.connected or time.monotonic() >= child_deadline):
                root.quit()
                return
        except Exception as exc:
            error = exc
            root.quit()
            return
        root.after(POLL_MS, pump)

    def pointer(event, kind):
        nonlocal pressed
        if displayed is None or displayed is not server.latest_frame:
            return
        inside = 0 <= event.x < image.width() and 0 <= event.y < image.height()
        if kind == 1 and inside:
            pressed = server.queue_input(kind, event.x, event.y, scale)
        elif kind == 2 and pressed:
            server.queue_input(kind, event.x, event.y, scale)
            pressed = False
        elif kind == 0 and (inside or pressed):
            server.queue_input(kind, event.x, event.y, scale)

    canvas.bind("<Motion>", lambda event: pointer(event, 0))
    canvas.bind("<ButtonPress-1>", lambda event: pointer(event, 1))
    canvas.bind("<ButtonRelease-1>", lambda event: pointer(event, 2))
    root.protocol("WM_DELETE_WINDOW", root.quit)
    root.after(0, pump)
    try:
        root.mainloop()
    finally:
        root.destroy()
        if on_close is not None:
            on_close()
    if error is not None:
        raise error
    return child_status


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=5555, help="localhost TCP port (0 = choose a free port); single-port legacy alias")
    parser.add_argument("--ports", help="comma/range list of ports for a combined multi-stream run (e.g. 5555,5556,5557 or 5555-5557)")
    parser.add_argument("--port-range", help="inclusive port range (e.g. 5555-5557) or a count N from 5555")
    parser.add_argument("--stream-names", help="port=name map (e.g. '5555=hmi,5556=media,5557=nav')")
    parser.add_argument("--view-mode", choices=VIEW_MODES, default=None, help="composite (default) or replace")
    parser.add_argument("--click-transform", choices=CLICK_TRANSFORMS, default=None, help="subtract320 (default) or none")
    parser.add_argument("--scale", type=int, default=1, help="display subsample factor (2 = half size)")
    parser.add_argument("--snapshot", type=Path, help="write the latest displayed frame as a PPM")
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error("--port must be in 0..65535")
    if args.scale < 1:
        parser.error("--scale must be a positive integer")
    try:
        ports = parse_ports(args.ports) if args.ports else None
        if ports is None and args.port_range:
            ports = expand_port_range(args.port_range)
    except (ValueError, TypeError) as exc:
        parser.error(str(exc))
    try:
        names = parse_name_map(args.stream_names) if args.stream_names else None
    except ValueError as exc:
        parser.error(str(exc))
    kwargs = dict(view_mode=args.view_mode, click_transform=args.click_transform)
    try:
        if ports is not None:
            with ViewerServer(ports=ports, names=names, **kwargs) as server:
                print(f"Listening on {HOST}:{','.join(str(p) for p in server.stream_ports.values())} "
                      f"streams={server.streams} (scale 1:{args.scale}, mode {server.view_mode})", flush=True)
                run_viewer(server, scale=args.scale, snapshot_path=args.snapshot)
        else:
            with ViewerServer(args.port, names=names, **kwargs) as server:
                print(f"Listening on {HOST}:{server.port} (scale 1:{args.scale})", flush=True)
                run_viewer(server, scale=args.scale, snapshot_path=args.snapshot)
    except KeyboardInterrupt:
        return 130
    except Exception as exc:
        print(f"viewer: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
