#!/usr/bin/env python3
"""Host-side liveness for the instant-boot lane, independent of guest output.

Why this module exists (2026-11-29, create-5 / resume-* incident): every
instant-boot verdict used to rest on guest-side evidence only — a console
marker or a frame that the guest's stream bridge produced. Two ways that
lies:

* **QEMU dies**: the viewer's ``poll_child()`` was consulted only *after*
  ``step()``, so an interior ``return None`` (waiting for a first frame, a
  parked capture, an interaction stage) could keep the witness polling a dead
  QEMU for up to ``--deadline`` — create-5's wrapper stayed alive for ~25 min
  after its QEMU was gone and wrote no verdict.
* **Guest is silent after loadvm**: zero-byte console and no frame is
  ``no-claim``, not a failure of the machine. Nothing could tell "QEMU is
  paused / CPU is not running" from "QEMU is healthy and the guest app is
  stuck" because only guest bytes were observed.

So the lane needs a *host-side* probe that never reads the guest:

1. **QMP** (``query-status`` / ``query-cpus-fast``) — is the VM running, has
   QEMU exited, is the QMP socket gone, is it answering within our budget?
2. **Host frame/stream probe** — has the viewer's own listener accepted a
   connection and how many bytes/frames have arrived (``rt_viewer`` counters,
   already host-side)? A bound, listening stream that never receives a byte is
   "guest silent"; a stream whose listener is gone is "harness dead".
3. **Process liveness** — is the QEMU process alive and which pid, so the
   verdict can name it and the portable gate can be released.

Nothing here starts, stops or inspects QEMU internals beyond QMP queries, and
nothing draws or fabricates a frame. The output is a plain dict that goes
verbatim into the run's evidence JSON (``host_liveness``), plus short
one-line samples for the progress heartbeat.

Vehicle: ``vehicle_tested=false``, ``installable=false``.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import time
from pathlib import Path

# Verdicts (never a guess, always one of these strings).
ALIVE = 'alive'            # QMP answered, VM running (or QEMU alive pre-QMP)
EXITED = 'exited'          # the QEMU child is gone (reaped) or its pid is gone
QMP_SILENT = 'qmp-silent'  # process alive, QMP socket missing/unresponsive past budget
PAUSED = 'paused'          # QMP answered: VM is not running (paused/stopped/suspended)
UNKNOWN = 'unknown'        # no child handle and no QMP path (should not happen)

# QMP probes must never be the reason a run hangs: a healthy QEMU answers in
# milliseconds; the socket timeout is the hard bound.
QMP_TIMEOUT_S = 3.0
# An `alive` verdict is only trusted for this long; after that a silent QMP is
# reported as QMP_SILENT (a wedged QEMU must not look healthy forever).
QMP_STALE_S = 5.0
# The witness starts asking QMP this many seconds after the spawn (the socket
# appears in milliseconds, but a slow overlay open must not be mistaken for a
# wedged QEMU). The command bush stays live throughout for a stateless run.
DEFAULT_RAISE_AFTER = float(os.environ.get('IB_LIVENESS_QMP_AFTER_S', '20'))


def _pid_alive(pid) -> bool | None:
    """True/False for a host pid; None when it cannot be decided."""
    if not pid:
        return None
    try:
        os.kill(int(pid), 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except (OSError, ValueError, TypeError):
        return None


def _proc_alive(proc) -> bool | None:
    """True/False for a ``subprocess.Popen`` handle (poll() reaps zombies)."""
    if proc is None:
        return None
    try:
        return proc.poll() is None
    except (OSError, ValueError):
        return None


def qmp_query(qmp_path: Path | str | None, *, timeout: float = QMP_TIMEOUT_S) -> dict:
    """One self-contained QMP round trip: status + cpus. Never raises.

    Returns ``{'ok': bool, 'reachable': bool, 'status': ..., 'running': ...,
    'cpus': [...], 'error': ...}``. A socket that does not exist, a connect
    refusal, a silent QEMU and a malformed reply are all reported as data —
    the caller decides what they mean for the verdict.
    """
    out: dict = {'ok': False, 'reachable': False, 'path': str(qmp_path or '')}
    if not qmp_path:
        out['error'] = 'no qmp path'
        return out
    path = Path(qmp_path)
    if not path.exists():
        out['error'] = 'qmp socket missing'
        return out
    t0 = time.monotonic()
    sock = None
    try:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        sock.connect(str(path))
        buf = b''

        def read_message():
            nonlocal buf
            deadline = time.monotonic() + timeout
            while b'\n' not in buf:
                if time.monotonic() > deadline:
                    raise TimeoutError('qmp: no complete message in budget')
                chunk = sock.recv(65536)
                if not chunk:
                    raise ConnectionError('qmp: socket closed by QEMU')
                buf += chunk
            line, _, rest = buf.partition(b'\n')
            buf = rest
            return json.loads(line.decode('utf-8', 'replace'))

        greeting = read_message()
        out['reachable'] = True
        out['greeting'] = sorted(greeting.keys()) if isinstance(greeting, dict) else None

        def command(execute):
            sock.sendall(json.dumps({'execute': execute}).encode() + b'\n')
            while True:
                message = read_message()
                if 'event' in message:
                    continue
                if 'error' in message:
                    raise RuntimeError(str(message['error']))
                return message.get('return')

        command('qmp_capabilities')
        status = command('query-status') or {}
        out['status'] = status.get('status')
        out['running'] = bool(status.get('running'))
        try:
            cpus = command('query-cpus-fast') or []
            out['cpus'] = [{'cpu-index': c.get('cpu-index'),
                            'thread-id': c.get('thread-id'),
                            'qom-path': c.get('qom-path')} for c in cpus
                           if isinstance(c, dict)]
        except (RuntimeError, TimeoutError, ConnectionError, OSError, ValueError) as exc:
            out['cpus_error'] = f'{type(exc).__name__}: {exc}'
        out['ok'] = True
    except (OSError, ConnectionError, TimeoutError, ValueError) as exc:
        out['error'] = f'{type(exc).__name__}: {exc}'
    except RuntimeError as exc:
        out['error'] = str(exc)
    finally:
        if sock is not None:
            try:
                sock.close()
            except OSError:
                pass
        out['seconds'] = round(time.monotonic() - t0, 3)
    return out


def frame_probe(server) -> dict | None:
    """Host-side view of the viewer's streams (no guest bytes needed).

    ``listening`` — the harness still owns its listeners; ``accepted`` — the
    number of connections ever accepted per stream; ``connected`` — a live
    socket per stream; ``frames``/``bytes`` — what actually arrived. All of it
    is ``rt_viewer`` state, i.e. host-side truth. Returns None without a
    server (cold modes never construct one).
    """
    if server is None:
        return None
    try:
        streams = list(getattr(server, 'streams', []) or [])
        ports = getattr(server, 'stream_ports', {}) or {}
        frames = getattr(server, 'stream_frames', {}) or {}
        detail = {}
        accepted_total = 0
        connected_total = 0
        port_ok = False
        for name in streams:
            st = server._streams.get(name)  # one-process tool: same object
            if st is None:
                continue
            accepted = int(getattr(st, 'generation', 0) or 0)
            accepted_total += accepted
            connected = getattr(st, 'conn', None) is not None
            connected_total += int(connected)
            listener = getattr(st, 'listener', None)
            frame = frames.get(name)
            detail[name] = {
                'port': ports.get(name),
                'listening': listener is not None,
                'accepted_connections': accepted,
                'connected': connected,
                'frames_on_connection': int(getattr(st, 'frames', 0) or 0),
                'total_frames': int(getattr(st, 'total_frames', 0) or 0),
                'latest_frame': None if frame is None else {
                    'sequence': frame.sequence, 'width': frame.width,
                    'height': frame.height, 'nonblack': _nonblack(frame)},
                'disconnect_reason': str(getattr(st, 'disconnect_reason', None) or ''),
            }
        port_ok = bool(streams and all(d['listening'] for d in detail.values()))
        return {
            'listening': port_ok,
            'streams': len(streams),
            'accepted_connections': accepted_total,
            'connected': connected_total,
            'frames_total': sum(d['total_frames'] for d in detail.values()),
            'detail': detail,
        }
    except Exception as exc:  # noqa: BLE001 - a probe must never break a run
        return {'error': f'{type(exc).__name__}: {exc}'}


def _nonblack(frame) -> int:
    try:
        return len(frame.pixels) - frame.pixels.count(0)
    except Exception:  # noqa: BLE001
        return 0


class LivenessMonitor:
    """Sample QMP + the viewer's host-side counters on a fixed cadence.

    ``sample()`` is cheap enough for the witness poll loop (QMP is only
    dialled every ``interval`` seconds, never per 50 ms tick). The returned
    dict is JSON-safe and is what ``host_liveness`` carries in the evidence.
    """

    def __init__(self, run_dir: Path | str | None, proc=None, *, interval=5.0,
                 qmp_timeout=QMP_TIMEOUT_S, raise_after=None):
        self.run_dir = Path(run_dir) if run_dir else None
        self.proc = proc
        self.interval = float(interval)
        self.qmp_timeout = float(qmp_timeout)
        # Budget: after this many seconds without QMP, re-ask QMP on every
        # sample instead of on the poll interval, so a QEMU that answers late
        # is recognised at once. ``None`` (default) = no QMP at all: the
        # witness only samples the child (it asks QMP itself at save/load).
        self.raise_after = raise_after
        self._last_anchor: float | None = None
        self.t0 = time.monotonic()
        self.samples: list[dict] = []
        self.last_qmp: dict = {}
        self.last_qmp_at: float | None = None
        self.last_qmp_reachable: bool | None = None
        self.first_frame_at: float | None = None
        self.first_frame_seq: int | None = None
        # Set by the first verdict that is not ALIVE/UNKNOWN: the witness uses
        # it to finish at once instead of polling until --deadline.
        self.terminal: str | None = None
        self.terminal_at: float | None = None
        self.terminal_detail: dict | None = None

    # -- internals ---------------------------------------------------------

    def _qmp_path(self):
        return (self.run_dir / 'qmp.sock') if self.run_dir else None

    def _refresh_qmp(self, now: float, *, force: bool = False) -> dict:
        """One QMP round trip per ``interval`` (plus the first sample).

        ``force`` (the witness' own pace, see ``qmp_due``) re-asks regardless
        of the interval. Returns the result. ``raise_after`` only gates the
        *count* of round trips: a silent QEMU costs one socket timeout each,
        so the witness never asks before the machine can answer.
        """
        if self.raise_after is None and not force:
            return {'skipped': 'no QMP for this monitor'}
        queried_at = time.monotonic()
        result = qmp_query(self._qmp_path(), timeout=self.qmp_timeout)
        self.last_qmp = result
        self.last_qmp_at = queried_at
        self.last_qmp_reachable = bool(result.get('reachable'))
        return result

    def _verdict(self, now: float, frame: dict | None) -> tuple[str, dict]:
        detail: dict = {}
        proc_state = _proc_alive(self.proc)
        pid = None
        try:
            pid = self.proc.pid if self.proc is not None else None
        except (AttributeError, ValueError):
            pid = None
        detail['qemu_pid'] = pid
        detail['qemu_process_alive'] = proc_state
        qmp = self.last_qmp or {}
        detail['qmp_reachable'] = bool(qmp.get('reachable'))
        detail['qmp_ok'] = bool(qmp.get('ok'))
        detail['qmp_status'] = qmp.get('status')
        if qmp.get('error'):
            detail['qmp_error'] = qmp['error']
        # 1. The child we spawned is the only authority on "QEMU died".
        if proc_state is False:
            rc = None
            try:
                rc = self.proc.returncode
            except (AttributeError, ValueError):
                rc = None
            detail['qemu_exit_code'] = rc
            return EXITED, detail
        if proc_state is None:
            # No handle (cold modes create QEMU inside run_visible_emu before
            # our spy sees it): fall back to QMP + pid of the socket owner.
            if pid is None and qmp.get('reachable'):
                pid = _unix_socket_peer_pid(self._qmp_path())
                detail['qemu_pid'] = pid
            if pid is not None and _pid_alive(pid) is False:
                detail['qemu_exit_code'] = None
                return EXITED, detail
        # 2. QMP answered: trust it (a paused VM is healthy, just not running).
        if qmp.get('ok'):
            if qmp.get('running'):
                detail['frames_observed'] = self.first_frame_seq
                return ALIVE, detail
            return PAUSED, detail
        # 3. Process alive but QMP silent (unreachable or never asked): a
        #    wedged QEMU must not look healthy forever. The grace runs from
        #    the spawn (this monitor's t0), so a healthy boot is never killed
        #    by one early poll before its socket exists.
        if now - self.t0 > QMP_STALE_S:
            detail['qmp_never_answered_s'] = round(now - self.t0, 1)
            return QMP_SILENT, detail
        return UNKNOWN, detail

    def qmp_due(self, now: float | None = None) -> bool:
        """True when this monitor's QMP round trip is owed now.

        The witness admits a round trip at most once per ``interval`` and
        only after ``raise_after`` seconds of QEMU time; the poll loop (50 ms)
        calls ``sample()`` far more often than that, so the throttle lives
        here, not in the caller's tick rate.
        """
        if self.raise_after is None:
            return False
        now = time.monotonic() if now is None else now
        if self.last_qmp_at is None:
            return now - self.t0 >= self.raise_after
        return (now - self.last_qmp_at >= self.interval)

    # -- public ------------------------------------------------------------

    def attach(self, proc) -> None:
        """Bind the QEMU child handle as soon as the launcher spawns it."""
        if proc is not None:
            self.proc = proc

    def anchor(self) -> None:
        """Start this monitor's clock with the QEMU launch (t=0 at the spawn).

        The QMP grace and ``raise_after`` are relative to the QEMU's own birth,
        never to when the process object was first touched.
        """
        self.t0 = time.monotonic()

    def sample(self, server=None, *, ask: bool = False) -> dict:
        """One liveness sample; ``ask=True`` forces a fresh QMP round trip."""
        now = time.monotonic()
        if ask or self.qmp_due(now) or self.last_qmp_at is None:
            self._refresh_qmp(now)
        frame = frame_probe(server)
        verdict, detail = self._verdict(now, frame)
        if server is not None and not detail.get('frames_observed'):
            detail['frames_observed'] = None
        sample = {
            't': round(now - self.t0, 2),
            'verdict': verdict,
            **detail,
            'streams': None if frame is None else {
                k: frame.get(k) for k in
                ('listening', 'accepted_connections', 'connected', 'frames_total')},
        }
        if frame is not None and frame.get('frames_total') and self.first_frame_at is None:
            self.first_frame_at = sample['t']
            self.first_frame_seq = frame['frames_total']
        if verdict not in (ALIVE, UNKNOWN) and self.terminal is None:
            self.terminal = verdict
            self.terminal_at = sample['t']
            self.terminal_detail = sample
        self.samples.append(sample)
        if len(self.samples) > 400:
            del self.samples[:-200]  # bounded: a long run keeps the recent tail
        return sample

    @property
    def dead(self) -> bool:
        """True when liveness proved the QEMU is gone (EXITED or QMP_SILENT)."""
        return self.terminal in (EXITED, QMP_SILENT)

    def summary(self, server=None) -> dict:
        """Evidence block: first/last samples, the frame probe and the verdict."""
        if not self.samples:
            # A verdict recorded before any sample() call (the witness can
            # check liveness from inside finish()) is still evidence.
            if self.terminal is not None:
                return {'verdict': self.terminal, 'terminal_verdict': self.terminal,
                        'terminal_at_s': self.terminal_at,
                        'qemu_pid': self.terminal_detail.get('qemu_pid')
                        if self.terminal_detail else None,
                        'qemu_process_alive': self.terminal_detail.get('qemu_process_alive')
                        if self.terminal_detail else None,
                        'qemu_exit_code': self.terminal_detail.get('qemu_exit_code')
                        if self.terminal_detail else None,
                        'samples': [], 'sample_count': 0,
                        'independent_of_guest': True,
                        'note': 'terminal verdict recorded without a sample'}
            frame = frame_probe(server) if server is not None else None
            last = self.samples[-1] if self.samples else None
            return {'verdict': UNKNOWN, 'terminal_verdict': None,
                    'qemu_pid': None, 'samples': [], 'sample_count': 0,
                    'streams': frame, 'independent_of_guest': True}
        frame = frame_probe(server) if server is not None else None
        last = self.samples[-1] if self.samples else None
        return {
            'verdict': (last or {}).get('verdict', UNKNOWN),
            'terminal_verdict': self.terminal,
            'terminal_at_s': self.terminal_at,
            'qemu_pid': (last or {}).get('qemu_pid'),
            'qemu_process_alive': (last or {}).get('qemu_process_alive'),
            'qemu_exit_code': (last or {}).get('qemu_exit_code'),
            'qmp_reachable': (last or {}).get('qmp_reachable'),
            'qmp_status': (last or {}).get('qmp_status'),
            'qmp_last': self.last_qmp,
            'first_frame_at_s': self.first_frame_at,
            'first_frame_total': self.first_frame_seq,
            'streams': frame,
            'samples': self.samples[-12:],
            'sample_count': len(self.samples),
            'independent_of_guest': True,
            'note': ('host-side only: QMP query-status + the viewer listener '
                     'counters; no guest byte, marker or frame is required'),
        }


def _unix_socket_peer_pid(path) -> int | None:
    """Best-effort owner of a unix socket on macOS/Linux; None when unknown.

    Used only when the witness has no ``Popen`` handle for QEMU (the launcher
    owns it). ``lsof`` names whoever holds *some* unix socket; the owner is
    accepted only if its command line is a qemu-system binary.
    """
    if not path:
        return None
    try:
        listing = subprocess.run(['lsof', '-t', '-U'], capture_output=True,
                                 text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return None
    for line in listing.split()[:50]:
        if not line.isdigit():
            continue
        pid = int(line)
        try:
            cmd = subprocess.run(['ps', '-o', 'command=', '-p', str(pid)],
                                 capture_output=True, text=True, timeout=5).stdout
        except (OSError, subprocess.SubprocessError):
            continue
        if 'qemu-system' in cmd:
            return pid
    return None
