#!/usr/bin/env python3
"""Physical quick-switch button bar for the NAC WHD lane (host input surface).

Real Peugeot NAC cars have a row of physical buttons under the screen (HOME,
AC/climate, Navigation, Phone, Media, Settings, Drive, Apps). This is a separate
HOST window that emulates those buttons. It is an external input surface: it
never draws into the emulated 1920x720 frame. Every resulting screen still comes
from the shipped OS:

  HOME   the stock HOME input command (0x20) through the shipped ClientBroker:
         sltForceInputNotification(HMIInternalApplication, 32) ->
         HMIMaster::forceInputNotification -> CommandManager::triggerCommand ->
         CCarouselHandler::sltInputCommandReceived -> requestShow(HMI_2115).
         This is the vehicle's own button path; the 320 px sidebars have no
         HOME control on this firmware, so a (120,150) click is not HOME.
  AC     the shipped ClimateApplication's own domain show method,
         com.ovip.hmi.ClimateHMIService /OClimateHMIService
         sltShowClimateScreen(int32:0). No lane starts that app yet, so the
         button honestly reports the missing service instead of faking a screen.
  tiles  the existing real tile launcher: nac-tile-apps.sh start <tile>
         (NAV, PHONE, MEDIA, SETTINGS, DRIVE, APPS).

Two channels, both host-side files in the run directory (no guest UI):

  <run-dir>/extra.cmd                 existing single-slot console mailbox ->
                                      guest `nac-home-bar.sh`; ack-paced so no
                                      press is lost.
  <run-dir>/home-bar/control.jsonl    stream focus -> the lane viewer
                                      viewer (tools/run_visible_emu.py).
  <run-dir>/home-bar/ack.jsonl        viewer acknowledgements (host -> here).
  <run-dir>/home-bar/viewer.json      viewer heartbeat ("attached?").

Launch it next to the lane:

    ./run-real.sh --home-bar
    python3 tools/home_bar.py --run-dir /tmp/nac-visible-XXXX
    python3 tools/home_bar.py --no-gui --press HOME,AC --seconds 5

The pure state machines (button plan, guest queue, click queue, run-dir
discovery) are covered by tests/test_home_bar.py without QEMU.
"""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass, field
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time

from log_window import FileTailer

# Stock WHD geometry (content-zone hit tests use it; HOME itself is the stock
# input command, not a screen point).
WHD_W, WHD_H = 1920, 720
# Legacy click point. Kept only so lab tools that still click a sidebar pixel
# can import it; it is NOT a HOME control on this firmware.
HOME_CLICK = (120, 150)

BUTTONS = ("HOME", "AC", "NAV", "PHONE", "MEDIA", "SETTINGS", "DRIVE", "APPS")
TILE_BUTTONS = {
    "NAV": "nav",
    "PHONE": "phone",
    "MEDIA": "media",
    "SETTINGS": "settings",
    "DRIVE": "drive",
    "APPS": "apps",
}
# Stream the viewer should focus while the real app starts (the HMI carousel
# stays composed until that stream has a frame, exactly like a carousel click).
STREAM_FOR_BUTTON = {button: tile for button, tile in TILE_BUTTONS.items()}

GUEST_SCRIPT = "/tmp/nac/nac-home-bar.sh"
ACK_RE = re.compile(r"NAC_HOME_BAR_ACK seq=(\d+) token=([0-9a-f]+)")
# The lane's own boot marker (tools/bench_boot.py waits for it too). The
# automatic AC probe waits for it: until the guest lane is up, the console
# mailbox would type `chroot /mnt/root ...` before the rootfs is available and
# the probe would burn its retries for nothing.
BOOT_READY_MARKER = "NAC_RT_COMBINED_CAROUSEL_READY"
AC_STATE_MARKERS = (
    ("NAC_HOME_BAR_AGENT_MISSING",
     "guest agent missing (rebuild the payload: ./run-real.sh --build)"),
    ("NAC_HOME_BAR_AC_STATUS owner=yes", "available: ClimateHMIService owner present"),
    ("NAC_HOME_BAR_AC_STATUS owner=no", "unavailable: no ClimateHMIService owner"),
    ("NAC_HOME_BAR_AC_SHOW_END",
     "show call sent to the shipped app (no climate stream in this lane)"),
    ("NAC_HOME_BAR_AC_UNAVAILABLE", "unavailable: no ClimateHMIService owner"),
    ("NAC_HOME_BAR_AC_LAUNCH_TIMEOUT", "launch started, service never came up"),
    ("NAC_HOME_BAR_AC_LAUNCH_SKIPPED", "launch skipped (no shipped binary)"),
    ("NAC_HOME_BAR_AC_LAUNCH", "shipped app launched (no climate stream)"),
    ("NAC_HOME_BAR_AC_SHOW_BEGIN", "show call in flight"),
)


# --------------------------------------------------------------------------
# button plan (pure)
# --------------------------------------------------------------------------

def button_action(button: str) -> dict:
    """The real stock path one physical button must drive.

    ``kind`` is ``click`` (host NACI click through the lane viewer) or ``guest``
    (a command executed by the guest agent through the console mailbox).
    """
    button = str(button).upper()
    if button == "HOME":
        return {"kind": "guest", "action": "home", "stream": "hmi",
                "why": "stock ClientBroker sltForceInputNotification(0x20 HOME)"}
    if button == "AC":
        return {"kind": "guest", "action": "climate", "stream": None,
                "why": "shipped ClimateApplication sltShowClimateScreen(0)"}
    if button not in TILE_BUTTONS:
        raise ValueError("unknown button %r (known: %s)" % (button, ", ".join(BUTTONS)))
    tile = TILE_BUTTONS[button]
    return {"kind": "guest", "action": "tile:" + tile, "stream": tile,
            "why": "nac-tile-apps.sh start " + tile}


def guest_command(button: str, seq: int, token: str) -> str | None:
    """The exact console-mailbox line for one press (None for host-only buttons).

    The trailing echo runs immediately after the launcher is backgrounded, so
    it is the delivery acknowledgement the host queue waits for before sending
    the next press. The token makes a stale ack from an earlier session
    impossible to confuse with this one. The file test reports a stale guest
    payload (the agent is packed by prepare_rt.py) instead of failing silently.
    """
    action = button_action(button)
    if action["kind"] != "guest":
        return None
    if action["action"] == "climate":
        body = "climate"
        log = "/tmp/nac-home-bar.log"
    elif action["action"] == "home":
        body = "home"
        log = "/tmp/nac-home-cmd.log"
    else:
        tile = TILE_BUTTONS[str(button).upper()]
        body = "tile " + tile
        log = "/tmp/nac-tile-apps.log"
    return ("if [ -f %(agent)s ]; then sh %(agent)s %(body)s 2>&1 | "
            "/bin/busybox tee -a %(log)s & else echo "
            "NAC_HOME_BAR_AGENT_MISSING path=%(agent)s; fi; "
            "echo NAC_HOME_BAR_ACK seq=%(seq)d token=%(token)s button=%(button)s"
            % {"agent": GUEST_SCRIPT, "body": body, "log": log,
               "seq": seq, "token": token, "button": str(button).upper()})


def probe_command(seq: int, token: str) -> str:
    """Read-only AC probe through the same mailbox (no app started)."""
    return ("if [ -f %(agent)s ]; then sh %(agent)s climate-status; else echo "
            "NAC_HOME_BAR_AGENT_MISSING path=%(agent)s; fi; "
            "echo NAC_HOME_BAR_ACK seq=%(seq)d token=%(token)s button=AC_PROBE"
            % {"agent": GUEST_SCRIPT, "seq": seq, "token": token})


def map_point(x: int, y: int, frame_w: int, frame_h: int) -> tuple[int, int]:
    """Scale a 1920x720 WHD point onto the frame actually on screen."""
    if frame_w <= 0 or frame_h <= 0:
        return int(x), int(y)
    return (min(frame_w - 1, int(x) * frame_w // WHD_W),
            min(frame_h - 1, int(y) * frame_h // WHD_H))


def write_mailbox(run_dir: Path, command: str) -> Path:
    """Atomically publish one command to the existing extra.cmd mailbox."""
    run_dir = Path(run_dir)
    target = run_dir / "extra.cmd"
    staged = run_dir / ("extra.cmd.new.home-bar.%d" % os.getpid())
    staged.write_text(command.rstrip("\n") + "\n")
    os.replace(staged, target)
    return target


def _atomic_json(path: Path, payload: dict) -> None:
    path = Path(path)
    staged = path.with_name(path.name + ".new.%d" % os.getpid())
    staged.write_text(json.dumps(payload, sort_keys=True) + "\n")
    os.replace(staged, path)


def _parse_json(line: str) -> dict | None:
    line = line.strip()
    if not line:
        return None
    try:
        record = json.loads(line)
    except ValueError:
        return None
    return record if isinstance(record, dict) else None


# --------------------------------------------------------------------------
# run-directory discovery
# --------------------------------------------------------------------------

def run_dir_candidates(roots=None) -> list[Path]:
    roots = list(roots or (Path("/tmp"), Path(tempfile.gettempdir())))
    found, seen = [], set()
    for root in roots:
        try:
            entries = sorted(Path(root).glob("nac-*"))
        except OSError:
            continue
        for path in entries:
            name = path.name
            if not (name.startswith("nac-visible-") or name.startswith("nac-logs-")):
                continue
            if not path.is_dir():
                continue
            try:
                key = str(path.resolve())
            except OSError:
                key = str(path)
            if key in seen:
                continue
            seen.add(key)
            found.append(path)
    return found


def lane_score(path: Path) -> float:
    """Newest activity timestamp of a candidate lane directory (0 = dead)."""
    score = 0.0
    for name in ("console.log", "extra.cmd", "qmp.sock", "qemu-stderr.log"):
        try:
            score = max(score, (Path(path) / name).stat().st_mtime)
        except OSError:
            pass
    return score


def lane_is_live(path: Path, *, stale_seconds: float = 600.0,
                 now: float | None = None) -> bool:
    now = time.time() if now is None else now
    if (Path(path) / "qmp.sock").exists():
        return True
    try:
        age = now - (Path(path) / "console.log").stat().st_mtime
    except OSError:
        return False
    return age <= stale_seconds


def discover_run_dir(*, stale_seconds: float = 600.0, roots=None,
                     now: float | None = None) -> Path | None:
    """Newest live /tmp/nac-visible-* (or --logs nac-logs-*) lane directory."""
    now = time.time() if now is None else now
    lanes = []
    for path in run_dir_candidates(roots):
        if not any((path / n).exists() for n in ("console.log", "extra.cmd")):
            continue
        lanes.append((lane_is_live(path, stale_seconds=stale_seconds, now=now),
                      lane_score(path), path))
    if not lanes:
        return None
    live = [row for row in lanes if row[0]]
    pool = live or lanes
    pool.sort(key=lambda row: (row[1], str(row[2])), reverse=True)
    return pool[0][2]


# --------------------------------------------------------------------------
# guest queue: ack-paced console mailbox (single slot, no lost presses)
# --------------------------------------------------------------------------

@dataclass
class GuestItem:
    button: str
    probe: bool = False
    seqs: list = field(default_factory=list)
    attempts: int = 0
    sent_at: float = 0.0
    done: bool = False
    ok: bool = False
    error: str = ""


class GuestQueue:
    """Deliver button presses to the guest one acks at a time.

    ``extra.cmd`` is a single-slot mailbox: qemu_rt3.py reads the file when its
    mtime changes (1 s poll), so two writes inside one poll window lose the
    first. This queue keeps its own FIFO and writes the next command only after
    the guest echoed ``NAC_HOME_BAR_ACK seq=... token=...`` for the previous
    one, so repeated clicks are delivered in order and never dropped.
    """

    def __init__(self, run_dir, *, token=None, ack_timeout=25.0, retries=2,
                 max_depth=32, log=None):
        self.run_dir = Path(run_dir)
        self.token = token or ("%06x" % (os.getpid() & 0xFFFFFF))
        self.ack_timeout = float(ack_timeout)
        self.retries = int(retries)
        self.max_depth = int(max_depth)
        self.queue: deque[GuestItem] = deque()
        self.current: GuestItem | None = None
        self.history: deque[GuestItem] = deque(maxlen=50)
        self.seq = 0
        self.last_ack_at: float | None = None
        self.last_result = ""
        self.rejected = 0
        self.ac_state = "unknown"
        self.home_state = "unknown"
        self.markers: deque[str] = deque(maxlen=40)
        self.log = log or (lambda *a: None)

    # -- public ------------------------------------------------------------
    def press(self, button, now: float | None = None) -> bool:
        return self._enqueue(GuestItem(button=str(button).upper()), now)

    def probe_ac(self, now: float | None = None) -> bool:
        return self._enqueue(GuestItem(button="AC_PROBE", probe=True), now)

    def tick(self, now: float, lines=None) -> None:
        for line in lines or ():
            self._consume(line, now)
        while True:
            item = self.current
            if item is not None:
                if now - item.sent_at < self.ack_timeout:
                    return
                if item.attempts <= self.retries:
                    self._write(item, now)
                    return
                self._complete(item, False, "no_ack")
                continue
            if not self.queue:
                return
            self.current = self.queue.popleft()
            self._write(self.current, now)
            return

    def depth(self) -> int:
        return len(self.queue) + (1 if self.current else 0)

    # -- internals ---------------------------------------------------------
    def _enqueue(self, item: GuestItem, now: float | None) -> bool:
        now = time.monotonic() if now is None else now
        if self.depth() >= self.max_depth:
            self.rejected += 1
            self.log("HOME_BAR_QUEUE_FULL button=%s depth=%d" % (item.button, self.depth()))
            return False
        self.queue.append(item)
        self.tick(now)
        return True

    def _write(self, item: GuestItem, now: float) -> None:
        self.seq += 1
        item.attempts += 1
        item.sent_at = now
        item.seqs.append(self.seq)
        command = (probe_command(self.seq, self.token) if item.probe
                   else guest_command(item.button, self.seq, self.token))
        if command is None:
            # No guest action exists for this button.
            self._complete(item, False, "host_only_button")
            return
        try:
            write_mailbox(self.run_dir, command)
        except OSError as exc:
            self._complete(item, False, "mailbox_write: %s" % exc)
            return
        self.log("HOME_BAR_SEND button=%s seq=%d attempt=%d token=%s"
                 % (item.button, self.seq, item.attempts, self.token))

    def _complete(self, item: GuestItem, ok: bool, error: str = "") -> None:
        item.done, item.ok, item.error = True, ok, error
        self.history.appendleft(item)
        if self.current is item:
            self.current = None
        if ok:
            self.last_result = item.button
        else:
            self.log("HOME_BAR_PRESS_FAILED button=%s reason=%s" % (item.button, error))

    def _consume(self, line: str, now: float) -> None:
        # The stock HOME injector reports its real D-Bus return in the console;
        # surface it in the bar's status instead of claiming the press worked.
        if "NAC_TILE_HOME_CMD" in line:
            text = line.strip()
            if "sent=1" in text and "reply=ok" in text:
                self.home_state = "delivered (stock ClientBroker reply=ok)"
            elif "sent=0" in text:
                self.home_state = "FAILED " + text
            elif "MISSING" in text:
                self.home_state = "FAILED guest injector missing"
            return
        match = ACK_RE.search(line)
        if match:
            seq, token = int(match.group(1)), match.group(2)
            if (token == self.token and self.current is not None
                    and seq in self.current.seqs):
                self.last_ack_at = now
                self._complete(self.current, True)
            return
        if "NAC_HOME_BAR_" not in line:
            return
        text = line.strip()
        self.markers.appendleft(text)
        for marker, state in AC_STATE_MARKERS:
            if text.startswith(marker):
                self.ac_state = state
                break


# --------------------------------------------------------------------------
# control channel (button window <-> lane viewer)
# --------------------------------------------------------------------------

class ControlChannel:
    """Append-only JSONL control/ack files plus a viewer heartbeat file."""

    def __init__(self, run_dir):
        self.run_dir = Path(run_dir)
        self.dir = self.run_dir / "home-bar"
        self.control = self.dir / "control.jsonl"
        self.ack = self.dir / "ack.jsonl"
        self.heartbeat = self.dir / "viewer.json"

    def open(self) -> "ControlChannel":
        self.dir.mkdir(parents=True, exist_ok=True)
        return self

    def send(self, record: dict) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        with self.control.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    def ack_message(self, record: dict) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        with self.ack.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, sort_keys=True) + "\n")

    def heartbeat_now(self, payload: dict) -> None:
        self.dir.mkdir(parents=True, exist_ok=True)
        _atomic_json(self.heartbeat, payload)

    def read_heartbeat(self) -> dict | None:
        try:
            record = json.loads(self.heartbeat.read_text())
        except (OSError, ValueError):
            return None
        return record if isinstance(record, dict) else None


class ClickQueue:
    """HOME clicks and focus requests for the lane viewer (ack-tracked)."""

    def __init__(self, channel: ControlChannel, token: str, *, next_seq=None,
                 ack_timeout=8.0, retries=2, log=None):
        self.channel = channel
        self.token = token
        self.next_seq = next_seq or self._default_seq
        self._seq = 0
        self.ack_timeout = float(ack_timeout)
        self.retries = int(retries)
        self.log = log or (lambda *a: None)
        self.pending: dict[int, dict] = {}
        self.history: deque[dict] = deque(maxlen=50)
        self.last_click: dict | None = None

    def _default_seq(self) -> int:
        self._seq += 1
        return self._seq

    def send_click(self, seq: int, button: str, x: int, y: int, now: float) -> None:
        record = {"op": "click", "seq": seq, "token": self.token,
                  "button": button, "x": int(x), "y": int(y)}
        self.channel.send(record)
        self._track(record, now)

    def send_focus(self, seq: int, button: str, stream: str, now: float) -> None:
        record = {"op": "focus", "seq": seq, "token": self.token,
                  "button": button, "stream": stream}
        self.channel.send(record)
        self._track(record, now)

    def _track(self, record: dict, now: float) -> None:
        entry = {"record": record, "attempts": 1, "sent_at": now,
                 "seqs": [record["seq"]], "op": record["op"]}
        self.pending[record["seq"]] = entry

    def tick(self, now: float, lines=None) -> None:
        for line in lines or ():
            record = _parse_json(line)
            if not record or record.get("token") != self.token:
                continue
            entry = self.pending.get(record.get("seq"))
            if entry is None:
                continue
            for seq in list(entry["seqs"]):
                self.pending.pop(seq, None)
            entry["ack"] = record
            if entry["op"] == "click":
                self.last_click = {
                    "button": entry["record"]["button"],
                    "queued": bool(record.get("queued")),
                    "focus": record.get("focus"),
                    "error": record.get("error", ""),
                    "at": now}
                if not record.get("queued"):
                    self.log("HOME_BAR_CLICK_REJECTED button=%s error=%s"
                             % (entry["record"]["button"], record.get("error", "")))
            self.history.appendleft(entry)
        # Focus requests are advisory; expire them silently. Clicks retry.
        for entry in list({id(e): e for e in self.pending.values()}.values()):
            if now - entry["sent_at"] <= self.ack_timeout:
                continue
            if entry["op"] != "click":
                for seq in list(entry["seqs"]):
                    self.pending.pop(seq, None)
                continue
            if entry["attempts"] <= self.retries:
                self._resend(entry, now)
                continue
            for seq in list(entry["seqs"]):
                self.pending.pop(seq, None)
            self.last_click = {"button": entry["record"]["button"],
                               "queued": False, "focus": None,
                               "error": "viewer_did_not_ack", "at": now}
            self.log("HOME_BAR_CLICK_FAILED button=%s reason=viewer_did_not_ack"
                     % entry["record"]["button"])

    def _resend(self, entry: dict, now: float) -> None:
        record = dict(entry["record"], seq=self.next_seq())
        self.channel.send(record)
        entry["record"] = record
        entry["attempts"] += 1
        entry["sent_at"] = now
        entry["seqs"].append(record["seq"])
        self.pending[record["seq"]] = entry

    def depth(self) -> int:
        return len(self.pending)


class HomeBarHost:
    """Lane-viewer end: inject HOME clicks into NACI and apply stream focus.

    Called from the viewer's own loop (Tk pump or native AppKit loop), i.e. on
    the same thread as real mouse input, so the tile router sees the injected
    press/release exactly like a human click.
    """

    def __init__(self, run_dir, server, *, log=print, clock=time.monotonic,
                 click_gap=0.06, retry_gap=0.1, retry_seconds=10.0,
                 max_restarts=2):
        self.channel = ControlChannel(run_dir).open()
        self.server = server
        self.log = log
        self.clock = clock
        self.click_gap = float(click_gap)
        self.retry_gap = float(retry_gap)
        self.retry_seconds = float(retry_seconds)
        self.max_restarts = int(max_restarts)
        self._tail = FileTailer(self.channel.control, from_start=True)
        self._actions: deque[dict] = deque()
        self._current: dict | None = None
        self._heartbeat_at = 0.0
        self._closed = False
        self.stats = {"clicks": 0, "clicks_failed": 0, "focus": 0}
        self._heartbeat(clock(), force=True)

    # -- loop hook ---------------------------------------------------------
    def on_tick(self) -> None:
        if self._closed:
            return
        now = self.clock()
        self._heartbeat(now)
        for line in self._tail.read_new():
            record = _parse_json(line)
            if record is not None:
                self._actions.append(record)
        if self._current is None and self._actions:
            self._current = self._begin(self._actions.popleft(), now)
        action = self._current
        if action is None or now < action["next_at"]:
            return
        self._step(action, now)

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            payload = self._heartbeat_payload()
            payload["stopped"] = True
            self.channel.heartbeat_now(payload)
        except OSError:
            pass

    # -- actions -----------------------------------------------------------
    def _begin(self, record: dict, now: float) -> dict | None:
        op = record.get("op")
        if op == "focus":
            stream = record.get("stream")
            try:
                focus = self.server.set_focus(stream)
            except (KeyError, ValueError) as exc:
                self._ack(record, False, "focus: %s" % exc, now)
                return None
            self.stats["focus"] += 1
            self._ack(record, True, "", now, focus=focus, stream=stream)
            self.log("HOME_BAR_FOCUS stream=%s focus=%s" % (stream, focus))
            return None
        if op == "click":
            return {"record": record, "phase": "press", "attempts": 0,
                    "restarts": 0, "generation": None,
                    "next_at": now, "deadline": now + self.retry_seconds}
        self.log("HOME_BAR_CONTROL_UNKNOWN op=%r" % (op,))
        return None

    def _step(self, action: dict, now: float) -> None:
        record = action["record"]
        frame = getattr(self.server, "latest_frame", None)
        fw = getattr(frame, "width", WHD_W) if frame is not None else WHD_W
        fh = getattr(frame, "height", WHD_H) if frame is not None else WHD_H
        fx, fy = map_point(record.get("x", HOME_CLICK[0]),
                           record.get("y", HOME_CLICK[1]), fw, fh)
        event = 1 if action["phase"] == "press" else 2
        if (action["phase"] == "release"
                and getattr(self.server, "generation", 0) != action["generation"]):
            # The stream reconnected between press and release: a release on a
            # new connection would never pair with the press. Restart the click.
            if action["restarts"] >= self.max_restarts:
                self._fail(action, "stream_reconnected_mid_click", now)
                return
            action["restarts"] += 1
            action["phase"] = "press"
            action["attempts"] = 0
            action["next_at"] = now + self.retry_gap
            return
        try:
            ok = self.server.queue_input(event, fx, fy, 1)
        except (KeyError, ValueError, OSError) as exc:
            self._fail(action, "queue_input: %s" % exc, now)
            return
        if not ok:
            action["attempts"] += 1
            if now > action["deadline"]:
                self._fail(action, "not_queued", now)
            else:
                action["next_at"] = now + self.retry_gap
            return
        if action["phase"] == "press":
            action["generation"] = getattr(self.server, "generation", 0)
            action["phase"] = "release"
            action["attempts"] = 0
            action["next_at"] = now + self.click_gap
            return
        self.stats["clicks"] += 1
        self._ack(record, True, "", now, focus=getattr(self.server, "focus", None))
        self.log("HOME_BAR_CLICK button=%s at=%d,%d focus=%s"
                 % (record.get("button"), fx, fy, getattr(self.server, "focus", None)))
        self._current = None

    def _fail(self, action: dict, error: str, now: float) -> None:
        self.stats["clicks_failed"] += 1
        self._ack(action["record"], False, error, now)
        self.log("HOME_BAR_CLICK_FAILED button=%s reason=%s"
                 % (action["record"].get("button"), error))
        self._current = None

    def _ack(self, record: dict, queued: bool, error: str, now: float, **extra) -> None:
        ack = {"op": record.get("op"), "seq": record.get("seq"),
               "token": record.get("token"), "queued": bool(queued),
               "button": record.get("button"), "t": time.time()}
        if error:
            ack["error"] = error
        ack.update({k: v for k, v in extra.items() if v is not None})
        try:
            self.channel.ack_message(ack)
        except OSError:
            pass

    # -- heartbeat ---------------------------------------------------------
    def _heartbeat_payload(self) -> dict:
        return {"pid": os.getpid(), "t": time.time(),
                "run_dir": str(self.channel.run_dir),
                "streams": list(getattr(self.server, "streams", ()) or ()),
                "focus": getattr(self.server, "focus", None),
                "stats": dict(self.stats)}

    def _heartbeat(self, now: float, force: bool = False) -> None:
        if not force and now - self._heartbeat_at < 1.0:
            return
        self._heartbeat_at = now
        try:
            self.channel.heartbeat_now(self._heartbeat_payload())
        except OSError:
            pass


# --------------------------------------------------------------------------
# window-side state (no Tk; covered by tests)
# --------------------------------------------------------------------------

class BarState:
    """Button presses, the two queues and the text shown in the window."""

    def __init__(self, run_dir, *, token=None, ack_timeout=25.0,
                 click_timeout=8.0, retries=2, log=None):
        self.log = log or (lambda *a: None)
        self.token = token or ("%06x" % ((os.getpid() ^ int(time.time())) & 0xFFFFFF))
        self.events: deque[str] = deque(maxlen=200)
        self.event_count = 0
        self.seq = 0
        self._attach(Path(run_dir))
        self.guest = GuestQueue(self.run_dir, token=self.token,
                                ack_timeout=ack_timeout, retries=retries,
                                log=self._event)
        self.click = ClickQueue(self.channel, self.token, next_seq=self._next_seq,
                                ack_timeout=click_timeout, retries=retries,
                                log=self._event)
        self.probed_ac = False

    def _attach(self, run_dir: Path) -> None:
        self.run_dir = Path(run_dir)
        self.channel = ControlChannel(self.run_dir).open()
        self._console = FileTailer(self.run_dir / "console.log", from_start=True)
        self._acks = FileTailer(self.channel.ack, from_start=True)

    def retarget(self, run_dir) -> None:
        self._attach(Path(run_dir))
        self.guest.run_dir = self.run_dir
        self.click.channel = self.channel
        self.probed_ac = False
        self._event("HOME_BAR_RETARGET run_dir=%s" % self.run_dir)

    def _next_seq(self) -> int:
        self.seq += 1
        return self.seq

    def _event(self, message: str) -> None:
        self.events.appendleft(message)
        self.event_count += 1
        self.log(message)

    def press(self, button, now: float | None = None) -> dict:
        now = time.monotonic() if now is None else now
        button = str(button).upper()
        action = button_action(button)
        self._event("HOME_BAR_PRESS button=%s via=%s" % (button, action["why"]))
        if action["stream"]:
            self.click.send_focus(self._next_seq(), button, action["stream"], now)
        if action["kind"] == "click":
            self.click.send_click(self._next_seq(), button,
                                  action["x"], action["y"], now)
        else:
            self.guest.press(button, now)
        return action

    def probe_ac(self, now: float | None = None, *, force: bool = False) -> None:
        now = time.monotonic() if now is None else now
        if self.probed_ac and not force:
            return
        self.probed_ac = True
        self.guest.probe_ac(now)

    def tick(self, now: float, console_lines=None, ack_lines=None) -> None:
        if console_lines is None:
            console_lines = self._console.read_new()
        if ack_lines is None:
            ack_lines = self._acks.read_new()
        if (not self.probed_ac and console_lines
                and any(BOOT_READY_MARKER in line for line in console_lines)):
            self.probe_ac(now)
        self.guest.tick(now, console_lines)
        self.click.tick(now, ack_lines)

    # -- status text -------------------------------------------------------
    def viewer_status(self, now_wall: float | None = None) -> tuple[str, bool]:
        now_wall = time.time() if now_wall is None else now_wall
        beat = self.channel.read_heartbeat()
        if not beat:
            return ("viewer: not attached (no heartbeat; HOME needs the lane "
                    "viewer - start with ./run-real.sh --home-bar)"), False
        if beat.get("stopped"):
            return "viewer: stopped", False
        age = now_wall - float(beat.get("t") or 0)
        if age > 5:
            return ("viewer: stale heartbeat %.0fs (lane stopped?)" % age), False
        return ("viewer: attached pid=%s streams=%s focus=%s"
                % (beat.get("pid"), ",".join(beat.get("streams") or []) or "-",
                   beat.get("focus") or "hmi")), True

    def lane_status(self, now_wall: float | None = None) -> str:
        now_wall = time.time() if now_wall is None else now_wall
        try:
            stat = (self.run_dir / "console.log").stat()
            return ("lane: %s  console=%d B  updated=%.0fs ago"
                    % (self.run_dir, stat.st_size, now_wall - stat.st_mtime))
        except OSError:
            return "lane: %s  console=missing" % self.run_dir

    def guest_status(self, now_wall: float | None = None) -> str:
        now_wall = time.time() if now_wall is None else now_wall
        parts = ["guest: depth=%d" % self.guest.depth()]
        if self.guest.current is not None:
            parts.append("sending=%s attempt=%d"
                         % (self.guest.current.button, self.guest.current.attempts))
        if self.guest.last_result:
            parts.append("last=%s" % self.guest.last_result)
        if self.guest.rejected:
            parts.append("rejected=%d" % self.guest.rejected)
        return "  ".join(parts)

    def click_status(self) -> str:
        if self.guest.home_state != "unknown":
            return "HOME: " + self.guest.home_state
        click = self.click.last_click
        if not click:
            return "HOME: not pressed yet"
        if click["queued"]:
            return "HOME: delivered (focus=%s)" % (click.get("focus") or "hmi")
        return "HOME: NOT delivered (%s)" % (click.get("error") or "rejected")

    def ac_status(self) -> str:
        if self.guest.ac_state == "unknown":
            return "AC: not probed"
        return "AC: " + self.guest.ac_state

    def status_lines(self) -> list[str]:
        return [self.lane_status(), self.viewer_status()[0],
                self.guest_status(), self.click_status(), self.ac_status()]


# --------------------------------------------------------------------------
# Tk window
# --------------------------------------------------------------------------

def _build_gui(run_dir: Path, *, state: BarState | None = None,
               parent_exit: bool = True) -> int:
    try:
        import tkinter as tk
    except ImportError:  # pragma: no cover - host dependent
        print("home_bar: tkinter is unavailable; use /usr/bin/python3 on macOS",
              file=sys.stderr)
        return 2

    root = tk.Tk()
    root.title("NAC physical controls - %s" % Path(run_dir).name)
    root.configure(bg="#0d1117")
    parent_pid = os.getppid()
    state = state or BarState(run_dir)
    status_vars = [tk.StringVar(value="") for _ in range(5)]

    head = tk.Frame(root, bg="#0d1117")
    head.pack(side=tk.TOP, fill=tk.X, padx=10, pady=(10, 2))
    tk.Label(head, text="Physical quick-switch buttons", bg="#0d1117",
             fg="#e6edf3", font=("Helvetica", 14, "bold")).pack(side=tk.LEFT)
    for var in status_vars:
        tk.Label(root, textvariable=var, bg="#0d1117", fg="#8b949e",
                 anchor="w", justify="left").pack(side=tk.TOP, fill=tk.X, padx=10)

    bar = tk.Frame(root, bg="#0d1117")
    bar.pack(side=tk.TOP, fill=tk.X, padx=8, pady=8)

    log = tk.Text(root, height=12, bg="#010409", fg="#c9d1d9",
                  insertbackground="#c9d1d9", font=("Menlo", 10), wrap="none",
                  state="disabled")
    log.tag_configure("marker", foreground="#7ee787")
    log.tag_configure("error", foreground="#ff6b6b")
    seen = {"events": 0}

    def refresh() -> None:
        for var, text in zip(status_vars, state.status_lines()):
            var.set(text)
        total = len(state.events)
        fresh = max(0, min(total, state.event_count - seen["events"]))
        if fresh:
            for line in reversed(list(state.events)[:fresh]):
                tag = "error" if ("FAILED" in line or "REJECTED" in line) else "marker"
                log.configure(state="normal")
                log.insert("end", line + "\n", tag)
            excess = int(log.index("end-1c").split(".")[0]) - 400
            if excess > 0:
                log.delete("1.0", "%d.0" % (excess + 1))
            log.see("end")
            log.configure(state="disabled")
        seen["events"] = state.event_count

    def press(name: str) -> None:
        try:
            state.press(name)
        except ValueError as exc:
            state._event("HOME_BAR_BUTTON_UNKNOWN %s" % exc)
        refresh()

    for index, name in enumerate(BUTTONS):
        tk.Button(bar, text=name, width=10, height=2,
                  bg="#21262d", fg="#e6edf3", activebackground="#30363d",
                  activeforeground="#ffffff", relief="raised", bd=1,
                  command=lambda n=name: press(n)).grid(row=0, column=index, padx=3)
        root.bind(str(index + 1), lambda _e, n=name: press(n))
    root.bind("<Home>", lambda _e: press("HOME"))

    tk.Label(root, bg="#0d1117", fg="#6e7681", anchor="w", justify="left",
             text=("Host input surface only: no pixels are drawn into the "
                   "emulated frame. Keys 1-8 press the buttons; Home key = HOME. "
                   "HOME drives the stock WHD sidebar control.")).pack(
        side=tk.TOP, fill=tk.X, padx=10)

    log.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=8, pady=6)
    actions = tk.Frame(root, bg="#0d1117")
    actions.pack(side=tk.TOP, fill=tk.X, padx=8, pady=(0, 8))

    def retarget() -> None:
        target = discover_run_dir()
        if target is None:
            state._event("HOME_BAR_RETARGET_FAILED no_live_lane")
        else:
            state.retarget(target)
        refresh()

    tk.Button(actions, text="Probe AC", width=10,
              command=lambda: (state.probe_ac(force=True), refresh())
              ).pack(side=tk.LEFT)
    tk.Button(actions, text="Retarget", width=10,
              command=retarget).pack(side=tk.LEFT, padx=6)
    tk.Button(actions, text="Close", width=10,
              command=root.destroy).pack(side=tk.RIGHT)

    def poll() -> None:
        if parent_exit and os.getppid() != parent_pid:
            root.destroy()
            return
        try:
            state.tick(time.monotonic())
        except (OSError, ValueError):
            pass
        refresh()
        root.after(100, poll)

    refresh()
    root.after(100, poll)
    root.mainloop()
    return 0


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------

def parse_args(argv=None):
    ap = argparse.ArgumentParser(
        description="Host physical quick-switch button bar for the NAC lane "
                    "(external input surface; never draws into the frame).",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--run-dir", type=Path,
                    help="lane run directory (default: newest live "
                         "/tmp/nac-visible-* / nac-logs-*)")
    ap.add_argument("--list", action="store_true",
                    help="list candidate lane directories and exit")
    ap.add_argument("--no-gui", action="store_true",
                    help="text mode: print status, no window")
    ap.add_argument("--press", default="",
                    help="comma-separated buttons to press once at start (text mode)")
    ap.add_argument("--seconds", type=float, default=0,
                    help="text mode: stop after N seconds (0 = until Ctrl-C)")
    ap.add_argument("--no-exit-with-parent", action="store_true",
                    help="keep the window open when the launching shell exits")
    ap.add_argument("--stale-seconds", type=float, default=600.0,
                    help="a lane without console activity for N s is not 'live'")
    return ap.parse_args(argv)


def _dump_mode(run_dir: Path, presses, seconds: float) -> int:
    state = BarState(run_dir)
    for button in presses:
        try:
            state.press(button.strip().upper())
        except ValueError as exc:
            print("home_bar: %s" % exc, file=sys.stderr)
            return 2
    deadline = time.monotonic() + seconds if seconds > 0 else None
    printed = 0
    try:
        while True:
            state.tick(time.monotonic())
            for line in state.status_lines():
                print(line, flush=True)
            for line in reversed(list(state.events)[: state.event_count - printed]):
                print("  " + line, flush=True)
            printed = state.event_count
            if deadline is not None and time.monotonic() >= deadline:
                return 0
            time.sleep(0.5)
    except KeyboardInterrupt:
        return 130


def main(argv=None) -> int:
    args = parse_args(argv)
    if args.list:
        for path in run_dir_candidates():
            print("%s live=%s score=%.0f"
                  % (path, lane_is_live(path, stale_seconds=args.stale_seconds),
                     lane_score(path)))
        return 0
    run_dir = args.run_dir
    if run_dir is None:
        run_dir = discover_run_dir(stale_seconds=args.stale_seconds)
        if run_dir is None:
            print("home_bar: no lane directory found; start ./run-real.sh --home-bar "
                  "or pass --run-dir", file=sys.stderr)
            return 2
        print("home_bar: attached to %s" % run_dir, flush=True)
    run_dir = Path(run_dir)
    if not run_dir.is_dir():
        print("home_bar: %s is not a directory" % run_dir, file=sys.stderr)
        return 2
    presses = [b for b in (args.press or "").split(",") if b.strip()]
    if args.no_gui:
        return _dump_mode(run_dir, presses, args.seconds)
    try:
        return _build_gui(run_dir, parent_exit=not args.no_exit_with_parent)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
