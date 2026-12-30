# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless controller for bounded CarPlay probes against an existing endpoint."""
import subprocess
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"


class CarPlaySession:
    """Plug runs two probes. Neither launches a guest or pairs a phone."""
    def __init__(self, run, host="127.0.0.1", port=7000, spawn=subprocess.Popen, clock=time.monotonic):
        self.logs = (("RTSP", Path(run) / "rtsp.log"), ("Wireless", Path(run) / "wireless.log"))
        self.commands = (
            [sys.executable, "-u", str(TOOLS / "carplay_rtsp_client.py"), "--host", host, "--port", str(port)],
            [sys.executable, "-u", str(TOOLS / "carplay-wireless-harness/host_probe.py"),
             "--guest", host, "--airplay-port", str(port)],
        )
        self.spawn, self.clock = spawn, clock
        self.children = []
        self.state, self.message = "absent", ""
        self.restart_pending = False

    def plug(self):
        if self.children:
            return
        self.state, self.message = "running", ""
        try:
            for command, (_, path) in zip(self.commands, self.logs):
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("ab") as out:
                    out.write(b"\n--- probe ---\n")
                    out.flush()
                    self.children.append(self.spawn(command, stdout=out, stderr=subprocess.STDOUT,
                                                    stdin=subprocess.DEVNULL))
        except OSError as exc:
            self.close()
            self.state, self.message = "error", str(exc)

    def unplug(self):
        self.restart_pending = False
        if not self.children:
            self.state, self.message = "absent", ""
            return
        self.state, self.deadline = "stopping", self.clock() + 2
        for child in self.children:
            if child.poll() is None:
                child.terminate()

    def restart(self):
        self.unplug()
        if self.children:
            self.restart_pending = True
        else:
            self.plug()

    def poll(self):
        if not self.children:
            return
        codes = [p.poll() for p in self.children]
        if None in codes:
            if self.state == "stopping" and self.clock() >= self.deadline:
                for p in self.children:
                    if p.poll() is None:
                        p.kill()
            return
        self.children.clear()
        if self.state == "stopping":
            restart = self.restart_pending
            self.unplug()
            if restart:
                self.plug()
        else:
            self.state = "error" if any(codes) else "finished"
            self.message = f"RTSP exit {codes[0]}, wireless exit {codes[1]}. See logs for handshake results."

    def close(self):
        self.unplug()
        for child in self.children:
            try:
                child.wait(timeout=1)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
        self.children.clear()
        self.state = "absent"


# Keep the controller available on hosts without Qt.
try:
    from PySide6.QtWidgets import QWidget
except ModuleNotFoundError:
    QWidget = object


class CarPlayPanel(QWidget):
    """Run the host tools on demand and follow both logs independently."""
    def __init__(self, session):
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QVBoxLayout
        from panels import LogView, button, note, row

        super().__init__()
        self.session = session
        layout = QVBoxLayout(self)
        layout.addWidget(note("Plug runs RTSP and wireless probes against the existing endpoint. "
                              "A completed probe does not establish phone pairing."))
        self.status = note("")
        layout.addWidget(self.status)
        self.plug = button("Plug", session.plug)
        self.unplug = button("Unplug", session.unplug)
        self.restart = button("Restart", session.restart)
        layout.addLayout(row(self.plug, self.unplug, self.restart))
        self.logs = LogView(session.logs, combined=True)
        layout.addWidget(self.logs)
        self.timer = QTimer(self, interval=150, timeout=self.refresh)
        self.timer.start()
        self.refresh()

    def refresh(self):
        self.session.poll()
        state = self.session.state
        self.status.setText(f"{state.capitalize()}  {self.session.message}")
        self.plug.setEnabled(state not in ("running", "stopping"))
        self.unplug.setEnabled(state == "running")
        self.restart.setEnabled(state != "stopping")

    def shutdown(self):
        self.timer.stop()
        self.logs.timer.stop()
        self.logs.close_files()
        self.session.close()
