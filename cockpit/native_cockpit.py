#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Cockpit connected to native QEMU, or a simulated standalone dashboard."""
import argparse
import socket
import tempfile
import time
from pathlib import Path
from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QImage
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QMainWindow, QPushButton, QVBoxLayout, QWidget, QDockWidget
from cockpit import Screen, STYLE
from bus import Bus
from local_packets import local_socket
from front_panel import FrontPanel
import panels
from carplay_panel import CarPlayPanel, CarPlaySession
import signals
from cirocco import Cirocco
from nac_emu_backend import Backend


class Source:
    def __init__(self, backend, status):
        self.backend, self.status = backend, status
        self.picture = None
        self.last = 0

    def stale(self):
        return None if not self.last or time.monotonic() - self.last < 3 else int(time.monotonic() - self.last)

    def pointer(self, x, y, down):
        if self.backend.qmp:
            try:
                self.backend.pointer(x, y, down)
            except (OSError, RuntimeError, ValueError) as exc:
                self.status.setText(str(exc))

    def refresh(self):
        if not self.backend.qmp:
            return
        try:
            image = QImage.fromData(self.backend.screenshot())
            if image.isNull():
                raise ValueError('Invalid QMP screen image')
            self.picture, self.last = image, time.monotonic()
            self.status.setText('Connected to QMP')
        except (OSError, RuntimeError, ValueError) as exc:
            self.status.setText('QMP: ' + str(exc))


class Window(QMainWindow):
    def __init__(self, backend, run, host="127.0.0.1", port=7000):
        super().__init__()
        self.backend = backend
        self.setWindowTitle('NAC cockpit')
        self.setStyleSheet(STYLE)
        self.bus = Bus(run)
        backend.attach_bus(self.bus)
        self.bus.key_sink = self.send_key if backend.queue_path else None
        self.bus.key_reason = 'No VUC injection queue configured'
        self.status = QLabel('Demo mode: simulated vehicle; no QEMU connected')
        self.source = Source(backend, self.status)
        self.screen = Screen(self.source)
        self.screen.idle_text = 'Demo mode — connect QMP to view the NAC'
        panel = FrontPanel(self.bus)
        self.panel = panel
        cluster = Cirocco()
        self.cluster = cluster
        self.bus.frame.connect(cluster.on_frame)
        self.bus.state.connect(cluster.on_state)
        cluster.emit_frame.connect(self.bus.send_cluster)
        cluster.on_state(self.bus.vehicle)
        central = QWidget()
        layout = QVBoxLayout(central)
        row = QHBoxLayout()
        row.addWidget(self.status)
        home = QPushButton('HOME')
        home.setEnabled(bool(backend.home_path))
        home.clicked.connect(self.home)
        row.addWidget(home)
        layout.addLayout(row)
        layout.addWidget(panel.top)
        layout.addWidget(self.screen, 2)
        layout.addWidget(panel.bottom)
        layout.addWidget(cluster, 1)
        self.setCentralWidget(central)
        self.bus_panel = panels.BusPanel(self.bus, signals.Table(), Path(run) / 'recordings')
        bus_dock = QDockWidget('Bus (simulation)', self)
        bus_dock.setWidget(self.bus_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, bus_dock)
        vehicle_dock = QDockWidget('Vehicle (simulation)', self)
        vehicle_dock.setWidget(panels.VehiclePanel(self.bus))
        self.addDockWidget(Qt.RightDockWidgetArea, vehicle_dock)
        self.tabifyDockWidget(bus_dock, vehicle_dock)
        self.carplay = CarPlayPanel(CarPlaySession(run, host, port))
        dock = QDockWidget("CarPlay", self)
        dock.setWidget(self.carplay)
        self.addDockWidget(Qt.RightDockWidgetArea, dock)
        self.tabifyDockWidget(vehicle_dock, dock)
        self.can_timer = QTimer(self, interval=10, timeout=self.poll_can)
        self.can_timer.start()
        self.timer = QTimer(self, interval=1000, timeout=self.refresh)
        self.timer.start()
        self.refresh()

    def poll_can(self):
        try:
            self.backend.flush_can()
        except (OSError, ValueError) as exc:
            self.can_timer.stop()
            self.status.setText("CAN: " + str(exc))

    def refresh(self):
        self.source.refresh()
        self.screen.update()

    def send_key(self, line):
        try:
            self.backend.key(line)
        except (OSError, RuntimeError, ValueError) as exc:
            self.status.setText(str(exc))

    def home(self):
        try:
            self.backend.home()
        except (OSError, RuntimeError, ValueError) as exc:
            self.status.setText(str(exc))

    def closeEvent(self, event):
        self.timer.stop()
        self.can_timer.stop()
        self.carplay.shutdown()
        self.bus_panel.set_recording(False)
        self.bus.close()
        self.backend.close()
        event.accept()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--qmp', help='QMP Unix socket of a running emulator')
    parser.add_argument('--home', help='NAC_VUC_HOME path printed by the launcher')
    parser.add_argument('--queue', help='NAC_VUC_INJECT path printed by the launcher')
    parser.add_argument('--tx-capture',
                        help='NAC_VUC_TX_CAPTURE path printed by the launcher (guest->host CAN)')
    parser.add_argument('--carplay-host', default='127.0.0.1')
    parser.add_argument('--carplay-port', type=int, default=7000)
    transport = parser.add_mutually_exclusive_group()
    transport.add_argument('--can-tcp', type=int, metavar='PORT', help='Framed VuC CAN peer on 127.0.0.1')
    transport.add_argument('--can-socket', help='Unix VuC CAN peer (framed stream on Darwin)')
    transport.add_argument('--can-listen', help='Serve a local text can.sock with --queue')
    transport.add_argument('--can-listen-tcp', type=int, help='Serve CAN text on loopback with --queue')
    args = parser.parse_args()
    listen = args.can_listen is not None or args.can_listen_tcp is not None
    if listen and not args.queue:
        parser.error('CAN listener requires --queue')
    can_socket = None
    if args.can_tcp is not None:
        can_socket = socket.create_connection(('127.0.0.1', args.can_tcp))
    elif args.can_socket:
        can_socket = local_socket()
        try:
            can_socket.connect(args.can_socket)
        except OSError:
            can_socket.close()
            raise
    app = QApplication([])
    with tempfile.TemporaryDirectory(prefix='nac-cockpit-run-') as run:
        backend = Backend(args.qmp, args.home, args.queue, tx_capture=args.tx_capture, can_socket=can_socket)
        if listen:
            backend.listen_can(path=args.can_listen, port=args.can_listen_tcp)
        win = Window(backend, Path(run), args.carplay_host, args.carplay_port)
        win.resize(1400, 1000)
        win.show()
        return app.exec()


if __name__ == '__main__':
    raise SystemExit(main())
