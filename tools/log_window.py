#!/usr/bin/env python3
"""Live log window for a running NAC QEMU lane (Tk; no synthetic content).

Sources
-------
``<run-dir>/console.log``      the guest serial console (always available)
``/tmp/nac-combined-hmi.log``  the shipped HMI's own stderr
``/tmp/nac-tile-apps/*.log``   each on-demand real app's log
``/tmp/nac-dbus-watch.log``    the passive D-Bus watcher (NAC_RT_DBUS_WATCH=1)

The guest files are not visible to the host.  With ``NAC_RT_VERBOSE=1`` the
guest script ``verbose-log-mirror.sh`` tags every line of those files into the
serial console; this window tails ``console.log`` and demultiplexes the tags
into one tab per source.  Nothing is invented: a tab stays empty (with a hint
that verbose logging is off) when its source produced no lines.

Launch it with::

    ./run-real.sh --logs

or against an existing run::

    python3 tools/log_window.py --run-dir /tmp/nac-visible-XXXX

Colors: error lines red, warnings amber, NAC_RT_/NAC_MOCK_/NAC_TILE_ markers
green, the source prefix blue.  Every tab has a filter box; Pause freezes the
view without losing lines (the reader keeps buffering in memory).

The tailer/multiplexer classes are pure Python and covered by
``tests/test_log_tailer.py`` (synthetic files, no QEMU).
"""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass, field
import os
from pathlib import Path
import re
import sys
import time

TAG_RE = re.compile(r"^\[\[([A-Za-z0-9_.:-]+)\]\] ?(.*)$", re.S)
ERROR_RE = re.compile(
    r"(?i)(\berror\b|\bfatal\b|critical|segmentation|\bsigsegv\b|sigabrt|"
    r"\bfail(?:ed|ure)?\b|rc=(?:1[0-9]{2}|[2-9][0-9])|traceback|abort)")
WARN_RE = re.compile(r"(?i)(\bwarn(?:ing)?\b|\bdeprecated\b|\btimeout\b|not available)")
MARKER_RE = re.compile(r"(NAC_RT_|NAC_MOCK_|NAC_TILE_|NAC_HMI_|NAC_DBUS_|"
                       r"\[\[|\bREADY\b|\bPASS\b|\bOK\b)")

DEFAULT_SOURCES = (
    # (tab, guest tag prefixes, host file when it is a host source)
    ("HMI", ("HMI",), "/tmp/nac-combined-hmi.log"),
    ("Tiles", ("TILE:", "TILES"), None),
    ("D-Bus", ("DBUS",), "/tmp/nac-dbus-watch.log"),
    ("Master", ("MASTER",), None),
    ("AFW", ("AFW",), None),
    ("DLT", ("DLT",), None),
)


@dataclass
class ParsedLine:
    raw: str
    tag: str | None
    body: str

    @classmethod
    def parse(cls, raw: str) -> "ParsedLine":
        match = TAG_RE.match(raw)
        if not match:
            return cls(raw=raw, tag=None, body=raw)
        return cls(raw=raw, tag=match.group(1), body=match.group(2))


def _tag_matches(tag: str | None, prefixes) -> bool:
    if tag is None:
        return False
    return any(tag == prefix or (prefix.endswith(":") and tag.startswith(prefix))
               for prefix in prefixes)


class LogMultiplexer:
    """Route console lines to named buffers plus the raw console buffer."""

    def __init__(self, sources=DEFAULT_SOURCES, max_lines: int = 6000):
        self.sources = tuple(sources)
        self.max_lines = max_lines
        self.console: deque[str] = deque(maxlen=max_lines)
        self.buffers: dict[str, deque[str]] = {
            name: deque(maxlen=max_lines) for name, _prefixes, _path in self.sources}
        self.counts: dict[str, int] = {name: 0 for name in self.buffers}
        self.console_count = 0

    def feed(self, line: str) -> ParsedLine:
        line = line.rstrip("\r\n")
        parsed = ParsedLine.parse(line)
        self.console.append(line)
        self.console_count += 1
        for name, prefixes, _path in self.sources:
            if _tag_matches(parsed.tag, prefixes):
                self.buffers[name].append(parsed.body)
                self.counts[name] += 1
        return parsed

    def lines(self, name: str) -> list[str]:
        if name == "Console":
            return list(self.console)
        return list(self.buffers.get(name, ()))


class FileTailer:
    """Incremental, newline-safe tail of a file that may not exist yet."""

    def __init__(self, path: str | Path, from_start: bool = True,
                 encoding: str = "utf-8", max_chunk: int = 1 << 20):
        self.path = Path(path)
        self.from_start = from_start
        self.encoding = encoding
        self.max_chunk = max_chunk
        self._offset = 0
        self._initialised = False
        self._partial = ""
        self.truncations = 0

    def _init_offset(self, size: int) -> None:
        if self._initialised:
            return
        self._initialised = True
        self._offset = 0 if self.from_start else size

    def read_new(self) -> list[str]:
        """Return complete new lines appended since the last call."""
        try:
            size = self.path.stat().st_size
        except FileNotFoundError:
            return []
        self._init_offset(size)
        if size < self._offset:
            # Rotated or truncated: restart from the beginning, keep the
            # lexically partial line (if any) as a prefix.
            self.truncations += 1
            self._offset = 0
        if size == self._offset:
            return []
        try:
            with self.path.open("rb") as handle:
                handle.seek(self._offset)
                chunk = handle.read(min(size - self._offset, self.max_chunk))
        except OSError:
            return []
        self._offset += len(chunk)
        text = self._partial + chunk.decode(self.encoding, errors="replace")
        parts = text.split("\n")
        self._partial = parts.pop()
        return [part.rstrip("\r") for part in parts]


@dataclass
class LogWindowState:
    paused: bool = False
    follow: bool = True
    filters: dict[str, str] = field(default_factory=dict)


LEVEL_COLOURS = {"error": "#ff6b6b", "warn": "#ffb454",
                 "marker": "#7ee787", "tag": "#79c0ff", "plain": "#d0d7de"}


def line_tags(line: str) -> list[str]:
    tags = []
    if ERROR_RE.search(line):
        tags.append("error")
    elif WARN_RE.search(line):
        tags.append("warn")
    elif MARKER_RE.search(line):
        tags.append("marker")
    return tags


def _build_gui(run_dir: Path, console: Path, from_start: bool) -> int:
    try:
        import tkinter as tk
        from tkinter import ttk, scrolledtext, filedialog
    except ImportError:  # pragma: no cover - host dependent
        print("log_window: tkinter is unavailable; use /usr/bin/python3 on macOS",
              file=sys.stderr)
        return 2

    root = tk.Tk()
    root.title("NAC logs — %s" % run_dir)
    root.geometry("1280x760")
    root.configure(bg="#0d1117")

    state = LogWindowState()
    mux = LogMultiplexer()
    tailer = FileTailer(console, from_start=from_start)
    parent_pid = os.getppid()
    tagged_sources = ("HMI", "Tiles", "D-Bus")

    toolbar = tk.Frame(root, bg="#161b22")
    toolbar.pack(side=tk.TOP, fill=tk.X)
    pause_btn = tk.Button(toolbar, text="Pause", width=8)
    pause_btn.pack(side=tk.LEFT, padx=4, pady=4)
    follow_var = tk.BooleanVar(value=True)
    tk.Checkbutton(toolbar, text="Follow", variable=follow_var,
                   bg="#161b22", fg="#d0d7de", selectcolor="#0d1117",
                   activebackground="#161b22", activeforeground="#ffffff",
                   command=lambda: setattr(state, "follow", follow_var.get())
                   ).pack(side=tk.LEFT, padx=4)
    clear_btn = tk.Button(toolbar, text="Clear", width=8)
    clear_btn.pack(side=tk.LEFT, padx=4)
    status_var = tk.StringVar(value="waiting for %s" % console)
    tk.Label(toolbar, textvariable=status_var, bg="#161b22", fg="#8b949e",
             anchor="w").pack(side=tk.LEFT, padx=8, fill=tk.X, expand=True)
    open_btn = tk.Button(toolbar, text="Open run dir", width=12,
                         command=lambda: _open_dir(run_dir, filedialog))
    open_btn.pack(side=tk.RIGHT, padx=4)

    notebook = ttk.Notebook(root)
    notebook.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
    tab_names = ["Console"] + [name for name, _p, _f in DEFAULT_SOURCES]
    views: dict[str, scrolledtext.ScrolledText] = {}
    filter_vars: dict[str, tk.StringVar] = {}
    rendered: dict[str, int] = {name: 0 for name in tab_names}
    last_filters: dict[str, str] = {name: "" for name in tab_names}

    for name in tab_names:
        frame = tk.Frame(notebook, bg="#0d1117")
        notebook.add(frame, text=name)
        bar = tk.Frame(frame, bg="#161b22")
        bar.pack(side=tk.TOP, fill=tk.X)
        var = tk.StringVar()
        filter_vars[name] = var
        tk.Label(bar, text="Filter:", bg="#161b22", fg="#8b949e").pack(side=tk.LEFT, padx=4)
        entry = tk.Entry(bar, textvariable=var, bg="#0d1117", fg="#d0d7de",
                         insertbackground="#d0d7de")
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=4, pady=2)
        text = scrolledtext.ScrolledText(
            frame, bg="#0d1117", fg="#d0d7de", insertbackground="#d0d7de",
            font=("Menlo", 11), wrap="none", state="disabled")
        text.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        for level, colour in LEVEL_COLOURS.items():
            text.tag_configure(level, foreground=colour)
        text.tag_configure("tag", foreground=LEVEL_COLOURS["tag"])
        views[name] = text

    def set_paused() -> None:
        state.paused = not state.paused
        pause_btn.configure(text="Resume" if state.paused else "Pause")

    pause_btn.configure(command=set_paused)

    def clear_views() -> None:
        mux.console.clear()
        for buffer in mux.buffers.values():
            buffer.clear()
        for name, text in views.items():
            text.configure(state="normal")
            text.delete("1.0", "end")
            text.configure(state="disabled")
            rendered[name] = 0
        status_var.set("cleared; still following %s" % console)

    clear_btn.configure(command=clear_views)

    def refresh_tab(name: str, lines: list[str]) -> None:
        text = views[name]
        needle = filter_vars[name].get().strip()
        filter_changed = last_filters[name] != needle
        if filter_changed:
            last_filters[name] = needle
            rendered[name] = 0
        start = rendered[name]
        if needle:
            # A filter needs the whole visible buffer, not only the new tail.
            if not filter_changed and rendered[name] == len(lines):
                return
            start = 0
        new = lines[start:]
        if needle:
            lowered = needle.lower()
            new = [line for line in new if lowered in line.lower()]
        if not new:
            rendered[name] = len(lines)
            return
        text.configure(state="normal")
        if start == 0:
            text.delete("1.0", "end")
        for line in new:
            parsed = ParsedLine.parse(line)
            if name == "Console" and parsed.tag:
                text.insert("end", f"[[{parsed.tag}]] ", "tag")
            kind = line_tags(parsed.body)
            text.insert("end", parsed.body + "\n", *(kind or ["plain"]))
        # Keep the widget bounded even on a long verbose run.
        excess = int(text.index("end-1c").split(".")[0]) - 8000
        if excess > 0:
            text.delete("1.0", f"{excess + 1}.0")
        text.configure(state="disabled")
        if state.follow:
            text.see("end")
        rendered[name] = len(lines)

    def poll() -> None:
        if os.getppid() != parent_pid:
            root.destroy()
            return
        state.follow = follow_var.get()
        new_lines = tailer.read_new()
        for line in new_lines:
            mux.feed(line)
        if not state.paused:
            active = notebook.tab(notebook.select(), "text") if notebook.tabs() else "Console"
            for name in tab_names:
                refresh_tab(name, mux.lines(name))
            try:
                size = console.stat().st_size
                extra = ""
                if tailer.truncations:
                    extra = f"  truncations={tailer.truncations}"
                if mux.console_count and not any(mux.counts.get(name)
                                                 for name in tagged_sources):
                    extra += ("  tags=0 (guest mirror off: run with --logs or "
                              "NAC_RT_VERBOSE=1)")
                status_var.set(f"{console}  {size} bytes  lines={mux.console_count}"
                               f"  tab={active}{extra}")
            except OSError:
                status_var.set(f"waiting for {console}")
        root.after(200, poll)

    if not console.exists():
        status_var.set(f"waiting for {console} (start the run first)")
    root.after(200, poll)
    root.mainloop()
    return 0


def _open_dir(run_dir: Path, filedialog) -> None:  # pragma: no cover - GUI helper
    import subprocess
    if sys.platform == "darwin":
        subprocess.Popen(["open", str(run_dir)])
    else:
        try:
            filedialog.askdirectory(initialdir=str(run_dir))
        except Exception:
            pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Live, tagged log window for a running NAC QEMU lane.",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--run-dir", type=Path,
                    help="run directory containing console.log (tools/run_visible_emu.py)")
    ap.add_argument("--console", type=Path,
                    help="explicit console.log path (overrides --run-dir)")
    ap.add_argument("--from-end", action="store_true",
                    help="show only lines appended after the window starts")
    ap.add_argument("--no-gui", action="store_true",
                    help="print newly parsed lines instead of opening Tk (diagnostics)")
    ap.add_argument("--seconds", type=float, default=0,
                    help="with --no-gui: stop after N seconds (0 = run forever)")
    args = ap.parse_args(argv)

    console = args.console
    run_dir = args.run_dir
    if console is None:
        if run_dir is None:
            ap.error("pass --run-dir or --console")
        console = run_dir / "console.log"
    if run_dir is None:
        run_dir = console.parent
    if args.no_gui:
        return _dump_mode(console, args.from_end, args.seconds)
    return _build_gui(run_dir, console, from_start=not args.from_end)


def _dump_mode(console: Path, from_end: bool, seconds: float) -> int:
    tailer = FileTailer(console, from_start=not from_end)
    mux = LogMultiplexer()
    deadline = time.monotonic() + seconds if seconds > 0 else None
    try:
        while True:
            for line in tailer.read_new():
                parsed = mux.feed(line)
                prefix = f"[{parsed.tag}] " if parsed.tag else ""
                print(prefix + parsed.body, flush=True)
            if deadline is not None and time.monotonic() >= deadline:
                return 0
            time.sleep(0.2)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
