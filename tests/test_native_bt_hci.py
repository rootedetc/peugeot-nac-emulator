"""Offline tests for the virtual CSR BlueCore HCI boundary (tools/native_bt_hci.py).

No QEMU, no guest, no assets: the BCSP framing, the HCI command responder, the
socket peer and the launcher wiring are all exercised in-process or through
`run-native-qemu.sh --print-config` (which never boots).
"""
import os
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import native_bt_hci as nb  # noqa: E402

LAUNCHER = ROOT / 'run-native-qemu.sh'


class FramingTest(unittest.TestCase):
    def test_crc_is_ccitt_fox_style(self):
        # CRC-16-CCITT (init 0xFFFF, poly 0x1021) of "123456789" is 0x29B1.
        self.assertEqual(nb.crc16_ccitt(b'123456789'), 0x29B1)

    def test_escape_round_trip_including_delimiters(self):
        raw = bytes((0xC0, 0xDB, 0x00, 0xFF, 0xC0, 0xDB))
        self.assertEqual(nb.bcsp_unescape(nb.bcsp_escape(raw)), raw)

    def test_frame_round_trip_and_escaping(self):
        payload = bytes((0xC0, 0x01, 0xDB, 0x02))
        framed = nb.bcsp_frame(nb.BCSP_CH_HCI, payload)
        self.assertEqual(framed[0], nb.BCSP_DELIM)
        self.assertEqual(framed[-1], nb.BCSP_DELIM)
        # The payload's 0xC0/0xDB must not appear unescaped in the body.
        body = framed[1:-1]
        self.assertIn(nb.BCSP_ESCAPE, body)
        ch, ptype, got = nb.BcspParser().feed(framed)[0]
        self.assertEqual((ch, ptype, got), (nb.BCSP_CH_HCI, 0, payload))

    def test_parser_rejects_bad_crc(self):
        framed = bytearray(nb.bcsp_frame(nb.BCSP_CH_HCI, b'\x03\x0c\x00'))
        framed[-3] ^= 0xFF                      # corrupt the CRC bytes
        parser = nb.BcspParser()
        self.assertEqual(parser.feed(bytes(framed)), [])
        self.assertEqual(parser.bad_crc, 1)

    def test_parser_handles_fragmentation_and_long_lengths(self):
        payload = bytes(range(256)) * 1          # 300 bytes: two header bytes
        framed = nb.bcsp_frame(nb.BCSP_CH_HCI, payload + b'x' * 44)
        parser = nb.BcspParser()
        out = []
        for i in range(0, len(framed), 7):
            out.extend(parser.feed(framed[i:i + 7]))
        self.assertEqual(out, [(1, 0, payload + b'x' * 44)])

    def test_bare_delimiters_are_syncs_not_frames(self):
        parser = nb.BcspParser()
        self.assertEqual(parser.feed(b'\xc0\xc0\xc0\xc0'), [])
        self.assertEqual(parser.syncs, 2)
        self.assertEqual(parser.bad_crc, 0)


class ControllerTest(unittest.TestCase):
    def setUp(self):
        self.ctrl = nb.VirtualCsrController()

    def _complete(self, opcode):
        events = self.ctrl.handle_hci(struct.pack('<HB', opcode, 0))
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0][0], nb.EVT_CMD_COMPLETE)
        # [evt, plen, ncmd, opcode_lo, opcode_hi, status, ...]
        self.assertEqual(events[0][1], len(events[0]) - 2)
        self.assertEqual(events[0][3] | (events[0][4] << 8), opcode)
        return events[0]

    def test_reset_returns_command_complete(self):
        evt = self._complete(0x0C03)
        self.assertEqual(evt[5], 0x00)          # status success
        self.assertEqual(self.ctrl.reset_count, 1)

    def test_read_local_version_reports_csr(self):
        evt = self._complete(0x1001)
        status, hci_ver, hci_rev, lmp_ver, manuf, lmp_sub = struct.unpack(
            '<BBH B H H', bytes(evt[5:]))
        self.assertEqual(status, 0)
        self.assertEqual((hci_ver, hci_rev, lmp_ver), (0x06, 0x00, 0x06))
        self.assertEqual(manuf, nb.CSR_MANUFACTURER)
        self.assertEqual(manuf, 0x000A)          # Cambridge Silicon Radio
        self.assertEqual(lmp_sub, nb.LMP_SUBVERSION)

    def test_read_bd_addr_returns_the_controller_address(self):
        evt = self._complete(0x1009)
        self.assertEqual(evt[5], 0)
        self.assertEqual(bytes(evt[6:12]), nb.DEFAULT_BD_ADDR[::-1])

    def test_read_buffer_size_and_name(self):
        evt = self._complete(0x1005)
        status, acl_mtu, sco_mtu, acl_pkts, sco_pkts = struct.unpack(
            '<BHBHH', bytes(evt[5:]))
        self.assertEqual(status, 0)
        self.assertEqual((acl_mtu, sco_mtu, acl_pkts, sco_pkts), (1021, 0, 8, 0))
        name_evt = self._complete(0x0C14)
        self.assertEqual(bytes(name_evt[6:6 + 6]), b'nac-em')

    def test_no_command_produces_hardware_error(self):
        """HCI_EV_HARDWARE_ERROR sets BT_FAULT_CONTROLLER_FAILURE in BCHS."""
        opcodes = [0x0C03, 0x1001, 0x1002, 0x1003, 0x1005, 0x1009, 0x0C14,
                   0x0C52, 0x0C1A, 0x0C24, 0x0401, 0x0405, 0x0428, 0xFC8F,
                   0xFF00, 0x0000]
        for opcode in opcodes:
            for evt in self.ctrl.handle_hci(struct.pack('<HB', opcode, 0)):
                self.assertNotEqual(evt[0], nb.EVT_HARDWARE_ERROR,
                                    'opcode %#06x produced a hardware error' % opcode)

    def test_unknown_opcode_gets_status_not_silence(self):
        events = self.ctrl.handle_hci(struct.pack('<HB', 0xFC8F, 0))
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0][0], nb.EVT_CMD_STATUS)
        # [evt, plen, status, ncmd, opcode_lo, opcode_hi]
        self.assertEqual(events[0][2], 0x00)
        self.assertEqual(events[0][4] | (events[0][5] << 8), 0xFC8F)

    def test_short_garbage_is_ignored(self):
        self.assertEqual(self.ctrl.handle_hci(b'\x01'), [])


class PeerTest(unittest.TestCase):
    def test_bcsp_boot_handshake_over_the_peer(self):
        peer = nb.BtSerialPeer('/nonexistent')
        sync = peer.feed(b'\xc0\xc0')
        self.assertEqual(sync, [b'\xc0'])        # chip answers the host sync
        out = peer.feed(nb.bcsp_frame(nb.BCSP_CH_HCI, b'\x03\x0c\x00'))
        ch, ptype, evt = nb.BcspParser().feed(out[0])[0]
        self.assertEqual((ch, ptype), (1, 3))    # channel HCI, event packet
        self.assertEqual(evt[0], nb.EVT_CMD_COMPLETE)

    def test_link_control_packets_are_not_echoed_as_events(self):
        peer = nb.BtSerialPeer('/nonexistent')
        self.assertEqual(peer.feed(nb.bcsp_frame(nb.BCSP_CH_LINK, b'\x00\x01')), [])

    def test_h4_fallback_mode(self):
        peer = nb.BtSerialPeer('/nonexistent', use_bcsp=False)
        frame = b'\x01' + struct.pack('<HB', 0x0C03, 0) + b''
        out = peer.feed(frame)
        self.assertTrue(out)
        self.assertEqual(out[0][0], 0x04)
        self.assertEqual(out[0][1], nb.EVT_CMD_COMPLETE)

    def test_socket_peer_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, 'bt.sock')
            server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            server.bind(path)
            server.listen(1)
            peer = nb.BtSerialPeer(path)
            thread = threading.Thread(target=peer.serve_forever, daemon=True)
            thread.start()
            conn, _ = server.accept()
            try:
                conn.sendall(b'\xc0\xc0' + nb.bcsp_frame(nb.BCSP_CH_HCI, b'\x03\x0c\x00'))
                conn.settimeout(5.0)
                parser = nb.BcspParser()
                events = []
                data = b''
                for _ in range(4):
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                    events = [f for f in parser.feed(chunk) if f[2][:1] == b'\x0e']
                    if events:
                        break
                self.assertTrue(data, 'no bytes came back over the socket')
                self.assertTrue(events, data.hex())
                self.assertEqual(peer.ctrl.reset_count, 1)
            finally:
                conn.close()
                server.close()

    def test_describe_wire_documents_the_protocol(self):
        res = subprocess.run([sys.executable, str(ROOT / 'tools/native_bt_hci.py'),
                              '--describe-wire'], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        for token in ('0xC0', 'CRC-16-CCITT', '0x0C03', '0x1001', '0x1009',
                      'BCSP', 'HCI_EV_HARDWARE_ERROR'):
            self.assertIn(token, res.stdout)

    def test_self_test_entry_point(self):
        res = subprocess.run([sys.executable, str(ROOT / 'tools/native_bt_hci.py'),
                              '--self-test'], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('self-test OK', res.stdout)


class BccmdTest(unittest.TestCase):
    """BCSP protocol id 2 = BCCMD: the vendor channel BTSVC uses before
    HCI Reset. Pinned from the CSR_PSKEY_HOSTIO_PROTOCOL_INFO2 name
    (BlueZ tools/csr.c) and from btsvc_main's own CSR_BCCMD_* primitives."""

    def setUp(self):
        self.ctrl = nb.VirtualCsrController()
        self.peer = nb.BtSerialPeer('/nonexistent', self.ctrl)

    def _ask(self, mtype, varid, data=b'', seqno=1):
        req = nb.bccmd_message(mtype, seqno, varid, data)
        out = self.peer.feed(nb.bcsp_frame(nb.BCSP_CH_BCCMD, req))
        self.assertEqual(len(out), 1)
        frames = nb.BcspParser().feed(out[0])
        self.assertEqual(len(frames), 1)
        channel, _ptype, payload = frames[0]
        self.assertEqual(channel, nb.BCSP_CH_BCCMD)
        return nb.bccmd_parse(payload)

    def test_channel_constants_are_the_host_transport_view(self):
        # Same field number, host-transport meaning: 2 = BCCMD, 3 = HQ.
        self.assertEqual(nb.BCSP_CH_BCCMD, 2)
        self.assertEqual(nb.BCSP_CH_HQ, 3)
        self.assertNotEqual(nb.BCSP_CH_BCCMD, nb.BCSP_CH_HCI)

    def test_message_layout_is_type_length_seqno_varid(self):
        msg = nb.bccmd_message(nb.BCCMD_GETREQ, 0x5A, 0x2819)
        self.assertEqual(msg[0], nb.BCCMD_GETREQ)
        self.assertEqual(msg[1] | (msg[2] << 8), 3)      # seqno + varid
        self.assertEqual(msg[3], 0x5A)
        self.assertEqual(msg[4] | (msg[5] << 8), 0x2819)
        self.assertEqual(len(msg), 6)
        resp = nb.bccmd_message(nb.BCCMD_GETRESP, 0x5A, 0x2819, b'\x01\x00',
                                nb.BCCMD_STATUS_OK)
        self.assertEqual(resp[1] | (resp[2] << 8), 5 + 2)  # + status + data
        self.assertEqual(nb.bccmd_parse(resp), (1, 0x5A, 0x2819, 0, b'\x01\x00'))

    def test_parse_rejects_truncated_and_short_bodies(self):
        self.assertIsNone(nb.bccmd_parse(b'\x00\x03\x00'))
        self.assertIsNone(nb.bccmd_parse(b'\x00\x02\x00\x01\x19\x28'))  # len<3
        self.assertIsNone(nb.bccmd_parse(b'\x00\x09\x00\x01\x19\x28'))  # short

    def test_build_id_getreq_is_answered(self):
        parsed = self._ask(nb.BCCMD_GETREQ, nb.VARID_BUILDID)
        self.assertIsNotNone(parsed)
        mtype, seqno, varid, status, data = parsed
        self.assertEqual((mtype, seqno, varid), (nb.BCCMD_GETRESP, 1, nb.VARID_BUILDID))
        self.assertEqual(status, nb.BCCMD_STATUS_OK)
        self.assertEqual(struct.unpack('<H', data)[0], nb.BCCMD_BUILD_ID)

    def test_chip_id_getreqs_are_answered(self):
        for varid, value in ((nb.VARID_CHIPVER, nb.BCCMD_CHIP_VERSION),
                             (nb.VARID_CHIPREV, nb.BCCMD_CHIP_REVISION),
                             (nb.VARID_BC01_STATUS, 0)):
            _mtype, _seq, _v, status, data = self._ask(nb.BCCMD_GETREQ, varid)
            self.assertEqual(status, nb.BCCMD_STATUS_OK)
            self.assertEqual(struct.unpack('<H', data)[0], value)

    def test_ps_read_returns_the_requested_number_of_word_slots(self):
        # key=0x0001, words=0x0002, stores=0x0000 -> 4 bytes of zero data
        _m, _s, _v, status, data = self._ask(
            nb.BCCMD_GETREQ, nb.VARID_PS, b'\x01\x00\x02\x00')
        self.assertEqual(status, nb.BCCMD_STATUS_OK)
        self.assertEqual(len(data), 4 + 4)
        self.assertEqual(data[:4], b'\x01\x00\x02\x00')
        self.assertEqual(data[4:], bytes(4))

    def test_ps_write_is_acked_but_never_stored(self):
        _m, _s, _v, status, data = self._ask(
            nb.BCCMD_SETREQ, nb.VARID_PS, b'\x01\x00\x01\x00\x34\x12')
        self.assertEqual(status, nb.BCCMD_STATUS_OK)
        self.assertEqual(data, b'')            # status-only ACK
        # Recorded for the witness, but there is no store to read back from.
        self.assertEqual(len(self.ctrl.ps_writes), 1)
        self.assertFalse(hasattr(self.ctrl, 'nvm'))

    def test_unknown_varid_gets_the_unknown_varid_status(self):
        # 0x1234 is not in the implemented table: btsvc_main's own "Unknown
        # varid" branch, not a link-layer fault and not silence.
        _m, _s, _v, status, data = self._ask(nb.BCCMD_GETREQ, 0x1234)
        self.assertEqual(status, nb.BCCMD_STATUS_UNKNOWN_VARID)
        self.assertEqual(data, b'')
        self.assertEqual(self.ctrl.bccmd_unknown_varids, [0x1234])

    def test_hci_reset_opcode_is_never_routed_to_bccmd(self):
        # The same protocol id must not carry both protocols: an HCI Reset on
        # id 1 stays HCI and leaves the BCCMD state untouched.
        self.ctrl.bccmd_sequences.clear()
        out = self.peer.feed(nb.bcsp_frame(nb.BCSP_CH_HCI, b'\x03\x0c\x00'))
        self.assertEqual(len(out), 1)
        channel, _ptype, evt = nb.BcspParser().feed(out[0])[0]
        self.assertEqual(channel, nb.BCSP_CH_HCI)
        self.assertEqual(evt[0], nb.EVT_CMD_COMPLETE)
        self.assertEqual(self.ctrl.bccmd_sequences, [])
        self.assertEqual(self.ctrl.reset_count, 1)

    def test_no_bccmd_input_can_raise_a_hardware_error(self):
        garbage = [b'', b'\x00', b'\x02\x03\x00\x01\x00\x00\x00\x00',
                   b'\x00\xff\xff' + bytes(8), bytes(range(32))]
        for payload in garbage:
            out = self.peer.feed(nb.bcsp_frame(nb.BCSP_CH_BCCMD, payload))
            for frame in out:
                _ch, _pt, resp = nb.BcspParser().feed(frame)[0]
                self.assertNotEqual(resp[0], nb.EVT_HARDWARE_ERROR)
        self.assertGreaterEqual(self.ctrl.bccmd_malformed, 2)


class HqTest(unittest.TestCase):
    """BCSP protocol id 3 = HQ: recorded, never answered, never fatal."""

    def test_hq_is_recorded_and_left_unanswered(self):
        ctrl = nb.VirtualCsrController()
        peer = nb.BtSerialPeer('/nonexistent', ctrl)
        payload = b'\x00\x01\x00\x02\xaa\xbb'
        self.assertEqual(peer.feed(nb.bcsp_frame(nb.BCSP_CH_HQ, payload)), [])
        self.assertEqual(ctrl.hq_requests, [payload])

    def test_hq_does_not_consume_hci_or_bccmd_state(self):
        ctrl = nb.VirtualCsrController()
        peer = nb.BtSerialPeer('/nonexistent', ctrl)
        peer.feed(nb.bcsp_frame(nb.BCSP_CH_HQ, bytes(range(16))))
        self.assertEqual(ctrl.seen_opcodes, [])
        self.assertEqual(ctrl.bccmd_sequences, [])

    def test_hq_after_hci_reset_still_answers_hci(self):
        ctrl = nb.VirtualCsrController()
        peer = nb.BtSerialPeer('/nonexistent', ctrl)
        frames = peer.feed(nb.bcsp_frame(nb.BCSP_CH_HCI, b'\x03\x0c\x00'))
        self.assertEqual(len(frames), 1)
        self.assertEqual(peer.feed(nb.bcsp_frame(nb.BCSP_CH_HQ, b'\xff\xff')), [])


class LauncherWiringTest(unittest.TestCase):
    def _config(self, *args, env=None):
        base = dict(os.environ)
        base.pop('NAC_QEMU_GATE_HELD', None)
        base.pop('NAC_NATIVE_BT_HCI', None)
        if env:
            base.update(env)
        return subprocess.run([str(LAUNCHER), *args], env=base,
                              capture_output=True, text=True)

    def test_default_is_inert(self):
        res = self._config('--stock-os', '--print-config')
        self.assertEqual(res.returncode, 0, res.stderr)
        line = [l for l in res.stdout.splitlines() if l.startswith('NAC_NATIVE_CONFIG ')][0]
        self.assertIn('bt_hci=0', line)
        self.assertNotIn('NAC_BT_HCI ', res.stderr)

    def test_knob_resolves_in_the_lane_string(self):
        res = self._config('--stock-os', '--print-config',
                           env={'NAC_NATIVE_BT_HCI': '1'})
        self.assertEqual(res.returncode, 0, res.stderr)
        line = [l for l in res.stdout.splitlines() if l.startswith('NAC_NATIVE_CONFIG ')][0]
        self.assertIn('bt_hci=1', line)

    def test_invalid_or_wrong_lane_is_refused(self):
        res = self._config('--stock-os', '--print-config',
                           env={'NAC_NATIVE_BT_HCI': 'yes'})
        self.assertEqual(res.returncode, 2)
        self.assertIn('must be 0 or 1', res.stderr)
        res = self._config('--print-config', env={'NAC_NATIVE_BT_HCI': '1'})
        self.assertEqual(res.returncode, 2)
        self.assertIn('requires --stock-os', res.stderr)

    def test_argv_adds_exactly_one_chardev_and_one_serial(self):
        script = LAUNCHER.read_text()
        self.assertIn('-chardev socket,id=nacbt,path=$bt_sock,server=on,wait=off', script)
        self.assertIn('-serial chardev:nacbt', script)
        # The BT serial must be appended after the console's `-serial stdio`, so
        # the guest console stays on ttymxc0 and BT lands on the next UART.
        self.assertLess(script.index('-serial stdio'),
                        script.index('$bt_qemu_args'))
        # Inert by default: the variable is empty unless the knob is set.
        self.assertIn('bt_qemu_args=\n', script)
        # The responder is started as a host process and reaped on exit.
        self.assertIn('tools/native_bt_hci.py $bt_args', script)
        self.assertIn('kill "$bt_hci_pid"', script)
        # The stock mask list is untouched: BT is a hardware boundary, not a mask.
        mask = (ROOT / 'emulator-rt/guest/stock-overlay/mask.list').read_text()
        self.assertNotIn('bluetooth', mask)


if __name__ == '__main__':
    unittest.main()
