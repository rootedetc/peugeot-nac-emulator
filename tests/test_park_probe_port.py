#!/usr/bin/env python3
"""The park-probe port must follow the lane's OWN slot, never a neighbour's.

home-fleet m25 (2026-11-29): the hostfwd default was stream+100 computed from a
hardcoded 5555, so slot 1 asked QEMU for 5655 while slot 2's running guest
already held 5655. QEMU died inside the NIC setup ("Could not set up host
forwarding rule") after the console was open, burning the whole boot.
"""
import importlib
import os
import socket
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import qemu_rt3  # noqa: E402


class ParkProbePortTest(unittest.TestCase):
    def setUp(self):
        self._saved = {k: os.environ.get(k) for k in (
            'NAC_QEMU_SLOT', 'NAC_RT_PORT', 'NAC_RT_HMI_PORT',
            'NAC_RT_STREAM_PARK_PORT', 'NAC_QEMU_ARGV_DRY')}
        for k in self._saved:
            os.environ.pop(k, None)
        # these tests exercise the LIVE check, so the dry-run bypass must be off
        os.environ.pop('NAC_QEMU_ARGV_DRY', None)

    def tearDown(self):
        for k, v in self._saved.items():
            os.environ.pop(k, None)
            if v is not None:
                os.environ[k] = v

    def test_single_lane_uses_the_shared_offset(self):
        os.environ['NAC_RT_HMI_PORT'] = '5555'
        self.assertEqual(qemu_rt3.park_probe_port_default(),
                         5555 + qemu_rt3.PARK_PROBE_OFFSET)

    def test_probe_is_slot_safe_because_the_offset_is_below_100(self):
        """PARK_PROBE_OFFSET must stay below a lane's 100-wide block."""
        self.assertLess(qemu_rt3.PARK_PROBE_OFFSET, 100)
        self.assertGreater(qemu_rt3.PARK_PROBE_OFFSET, 7,
                           'must clear the 7 stream/tile ports of the block')

    def test_each_slot_probes_inside_its_own_hundred(self):
        cases = (('1', '5555', 5605), ('2', '5655', 5705), ('3', '5755', 5805))
        for slot, stream, want in cases:
            os.environ['NAC_QEMU_SLOT'] = slot
            os.environ['NAC_RT_HMI_PORT'] = stream
            self.assertEqual(qemu_rt3.park_probe_port_default(), want, slot)

    def test_no_slot_can_collide_with_another_slots_stream_ports(self):
        streams = {'1': 5555, '2': 5655, '3': 5755}
        probes = {}
        for slot, stream in streams.items():
            os.environ['NAC_QEMU_SLOT'] = slot
            os.environ['NAC_RT_HMI_PORT'] = str(stream)
            probes[slot] = qemu_rt3.park_probe_port_default()
        for slot, probe in probes.items():
            self.assertNotIn(probe, streams.values(),
                             f'slot {slot} probe {probe} hits a stream port')
        self.assertEqual(len(set(probes.values())), 3)

    def test_explicit_override_still_wins(self):
        os.environ['NAC_RT_STREAM_PARK_PORT'] = '5999'
        os.environ['NAC_RT_HMI_PORT'] = '5555'
        self.assertEqual(qemu_rt3.park_probe_port_default(), 5999)


class TakenPortFailsBeforeBootTest(unittest.TestCase):
    def test_wildcard_listener_is_detected(self):
        """m28: QEMU binds the hostfwd on the WILDCARD address, so a listener
        on *:p must be detected - a 127.0.0.1-only probe missed it and QEMU then
        died with "Could not set up host forwarding rule 'tcp::5605-...'." """
        holder = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        holder.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        holder.bind(('0.0.0.0', 0))
        holder.listen(1)
        port = holder.getsockname()[1]
        os.environ.pop('NAC_QEMU_ARGV_DRY', None)
        os.environ['NAC_RT_STREAM_PARK_PORT'] = str(port)
        os.environ['NAC_QEMU_SLOT'] = '1'
        try:
            with self.assertRaises(SystemExit):
                qemu_rt3.add_park_probe_hostfwd(['-nic', 'user,model=imx.enet'])
        finally:
            holder.close()
            os.environ.pop('NAC_QEMU_SLOT', None)
            os.environ.pop('NAC_RT_STREAM_PARK_PORT', None)

    def test_bound_probe_port_is_refused_with_the_slot_named(self):
        """A taken port must abort before QEMU exists, not mid-NIC-setup."""
        holder = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        holder.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        holder.bind(('0.0.0.0', 0))
        holder.listen(1)
        port = holder.getsockname()[1]
        saved = os.environ.get('NAC_RT_STREAM_PARK_PORT')
        os.environ.pop('NAC_QEMU_ARGV_DRY', None)
        os.environ['NAC_RT_STREAM_PARK_PORT'] = str(port)
        os.environ['NAC_QEMU_SLOT'] = '1'
        try:
            argv = ['-nic', 'user,model=imx.enet']
            with self.assertRaises(SystemExit) as ctx:
                qemu_rt3.add_park_probe_hostfwd(argv)
            msg = str(ctx.exception)
            self.assertIn(str(port), msg)
            self.assertIn('NAC_QEMU_SLOT', msg)
            self.assertIn('already taken', msg)
            # the argv must be untouched on refusal
            self.assertEqual(argv, ['-nic', 'user,model=imx.enet'])
        finally:
            holder.close()
            os.environ.pop('NAC_QEMU_SLOT', None)
            os.environ.pop('NAC_RT_STREAM_PARK_PORT', None)
            if saved is not None:
                os.environ['NAC_RT_STREAM_PARK_PORT'] = saved


if __name__ == '__main__':
    unittest.main()
