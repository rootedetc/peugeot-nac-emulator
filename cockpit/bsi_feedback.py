# SPDX-License-Identifier: GPL-3.0-or-later
"""Headless feedback loop using DrumSlayer's 508 II Car and Vehicle models.

For a connected TCP or Unix socket, call BsiFeedback(sock=sock).poll() on
each tick of the host loop (retain the instance). For a packet callback,
feed receive(packet) and call flush() regularly. READY starts cyclic output.
"""
import time
from pathlib import Path

if __package__:
    from .can_bridge import CanBridge, SocketTransport, set_ignition
    from .car.bsi import BUTTONS, Car
    from .car.vehicle import Vehicle, load_profile
else:
    from can_bridge import CanBridge, SocketTransport, set_ignition
    from car.bsi import BUTTONS, Car
    from car.vehicle import Vehicle, load_profile

PROFILE = Path(__file__).with_name('car') / 'profile.txt'


class BsiFeedback(CanBridge):
    def __init__(self, send=None, *, sock=None, clock=time.monotonic, wall=time.time):
        if sock is not None and send is not None:
            raise ValueError('choose one CAN transport')
        self.transport = SocketTransport(sock) if sock is not None else None
        super().__init__(self.transport.send if self.transport else send,
                         self.on_tx, self._snapshot, clock)
        self.vehicle = Vehicle(load_profile((PROFILE,)), clock=wall)
        self.car = Car()
        self.buttons = bytes(8)
        self._update()

    def _snapshot(self):
        self.buttons = bytes(8)
        self.vehicle.seen.clear()
        self.vehicle.resend()

    def _update(self):
        for can_id, data in self.car.frames(self.vehicle.frames):
            if data != self.vehicle.frames[can_id]:
                self.vehicle.set_frame(can_id, data)

    def ignition(self, state):
        set_ignition(self.vehicle, state)

    def command(self, key, value=None):
        """Set a climate control or the exterior temperature ('ext')."""
        self.car.command(key, value)
        self._update()

    def on_tx(self, can_id, data):
        if len(data) != 8:
            return
        self.vehicle.on_tx(can_id, data)
        if can_id == 0x364:
            for button, (index, mask) in BUTTONS.items():
                if data[index] & mask and not self.buttons[index] & mask:
                    self.car.press(button)
            self.buttons = bytes(data)
            self._update()

    def flush(self):
        if self.ready:
            for can_id, data in self.vehicle.due(self.clock()):
                # A stalled reader needs the current state, not stale heartbeats.
                self.pending.pop(can_id, None)
                self.enqueue(can_id, data)
        super().flush()

    def poll(self):
        if self.transport:
            self.transport.poll(self)
        else:
            self.flush()
