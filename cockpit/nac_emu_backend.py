# SPDX-License-Identifier: GPL-3.0-or-later
"""Host-side adapter for an already running native NAC QEMU instance."""
import json
import socket
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
import native_vuc_rtp
if __package__:
    from .can_bridge import CanBridge, frame_packet, set_ignition, SocketTransport
else:
    from can_bridge import CanBridge, frame_packet, set_ignition, SocketTransport


class Backend:
    def __init__(self, qmp=None, home=None, queue=None, timeout=1.0, can_send=None,
                 can_socket=None, tx_capture=None):
        self.qmp, self.home_path, self.queue_path = qmp, home, queue
        self.tx_capture = tx_capture
        self.timeout = timeout
        self._pressed = False
        if can_send is not None and can_socket is not None:
            raise ValueError("choose one CAN transport")
        self.can_socket = can_socket
        self.vuc_bridge = (native_vuc_rtp.VucBridge(queue, tx_capture)
                           if queue is not None or tx_capture is not None else None)
        self.transport = SocketTransport(can_socket) if can_socket is not None else None
        direct_queue = False
        if self.transport:
            can_send = self.transport.send
        elif can_send is None and queue is not None:
            # The VUC inject queue has no READY/CATALOGUE handshake: it is a
            # one-way sink for host->guest frames and guest TX comes back from
            # the optional capture file.
            can_send = self.vuc_bridge.send_packet
            direct_queue = True
        self.can = CanBridge(send=can_send, on_frame=self._from_guest)
        if direct_queue:
            self.can.ready = True
        self.bus = None
        self.text_server = None

    def listen_can(self, *, path=None, port=None):
        if not self.queue_path or self.transport or self.text_server:
            raise ValueError("CAN text listener needs a dedicated injection queue")
        self.text_server = native_vuc_rtp.CanTextServer(self.vuc_bridge, path=path, port=port)

    def attach_bus(self, bus):
        """Connect the simulated bus to a packet transport (or the demo sink)."""
        self.bus = bus
        bus.shared_key_channel = True  # Both logical devices use native channel 5.
        self.can.on_ready = bus.resend
        bus.frame.connect(self._from_bus)

    def _from_bus(self, direction, can_id, data):
        if self.text_server and direction == 'rx':
            self.text_server.publish(direction, can_id, data)
        if direction == 'rx':
            self.can.enqueue(can_id, data)

    def _from_guest(self, can_id, data):
        if self.text_server:
            self.text_server.publish("tx", can_id, data)
        if self.bus is None:
            return
        self.bus.from_nac(can_id, data)
        self.bus.sim.vehicle.on_tx(can_id, data)
        if can_id == 0x364 and len(data) == 8:
            self.bus.sim.frame_364(data)

    def receive_can(self, packet):
        self.can.receive(packet)

    def flush_can(self):
        if self.transport:
            self.transport.poll(self.can)
        else:
            self.can.flush()
        if self.vuc_bridge is not None:
            for can_id, data in self.vuc_bridge.poll_tx():
                self.can.receive(frame_packet(can_id, data))

        if self.text_server:
            self.text_server.poll()

    def close(self):
        if self.text_server:
            self.text_server.close()
            self.text_server = None
        if self.can_socket is not None:
            self.can_socket.close()
            self.can_socket = None
            self.transport = None

    def ignition(self, state):
        if self.bus is None:
            raise RuntimeError('No simulated bus attached')
        set_ignition(self.bus.sim.vehicle, state)

    def command(self, execute, arguments=None):
        if not self.qmp:
            raise RuntimeError('No QMP socket configured')
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sock:
            sock.settimeout(self.timeout)
            sock.connect(str(self.qmp))
            with sock.makefile('rwb') as stream:
                greeting = json.loads(stream.readline())
                if 'QMP' not in greeting:
                    raise RuntimeError('Invalid QMP greeting')
                for command in ({'execute': 'qmp_capabilities'},
                                {'execute': execute, 'arguments': arguments or {}}):
                    stream.write(json.dumps(command).encode() + b'\n')
                    stream.flush()
                    while True:
                        line = stream.readline()
                        if not line:
                            raise RuntimeError('QMP disconnected')
                        reply = json.loads(line)
                        if 'error' in reply:
                            raise RuntimeError(str(reply['error']))
                        if 'return' in reply:
                            break
                return reply['return']

    def screenshot(self):
        with tempfile.TemporaryDirectory(prefix='nac-cockpit-') as directory:
            path = Path(directory) / 'screen.ppm'
            self.command('screendump', {'filename': str(path)})
            return path.read_bytes()

    def pointer(self, x, y, down, width=1920, height=720):
        def axis(value, size):
            return max(0, min(32767, round(value * 32767 / max(1, size - 1))))
        events = [{'type': 'abs', 'data': {'axis': 'x', 'value': axis(x, width)}},
                  {'type': 'abs', 'data': {'axis': 'y', 'value': axis(y, height)}}]
        if bool(down) != self._pressed:
            events.append({'type': 'btn', 'data': {'button': 'left', 'down': bool(down)}})
        self.command('input-send-event', {'events': events})
        self._pressed = bool(down)

    def home(self):
        if not self.home_path:
            raise RuntimeError('No HOME counter configured')
        native_vuc_rtp.increment_home_counter(self.home_path)

    def key(self, line):
        if not self.queue_path:
            raise RuntimeError('No VUC injection queue configured')
        self.vuc_bridge.queue.send(native_vuc_rtp.key_command(line))
