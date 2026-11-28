"""Offline tests for the initramfs guest-entry handshake (tools/qemu_rt3.py).

No QEMU: a fake console simulates the guest tty (echo + prompt + markers) so the
handshake can be exercised deterministically.

Regression for the smoke-1 stall (2026-11-28): the ~1 kB entry line used to be
typed as one burst and the guest stopped consuming it at "/ # export P"; the
line never completed and the guest sat idle forever. The handshake now types in
echo-paced chunks, requires a prompt after the newline, and retries a line that
did not land, confirming success only with a guest-side marker.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_rt3  # noqa: E402

PROMPT = b'\r\n/ # '
MARKER = b'\r\nNAC_ROOTFS_OK\r\n'


class FakeConsole:
    """A tiny guest tty: echoes printable bytes, answers newlines with a prompt.

    `drop` bytes (after the first prompt) are swallowed without an echo — a
    stalled UART input path; ^C clears the partial line and recovers. `deaf`
    models a console that never consumes anything.
    """

    def __init__(self, drop=0, marker=True, deaf=False):
        self.log = qemu_rt3.SerialLog()
        self.drop = drop
        self.marker = marker
        self.deaf = deaf
        self.armed = False
        self.line = b''
        self.lines = []          # complete lines the shell received
        self.stdin = self

    # -- process-ish surface used by send_guest_entry ------------------------
    def poll(self):
        return None

    def write(self, data):
        for byte in data:
            self._feed(byte)

    def flush(self):
        pass

    def _feed(self, byte):
        if self.deaf:
            return
        if byte == 0x03:                       # ^C: discard the partial line
            self.line = b''
            self.drop = 0
            self.log.feed(PROMPT)
            return
        if self.drop and self.armed:
            self.drop -= 1
            return
        if byte == 0x0A:                       # newline: execute
            line, self.line = self.line, b''
            self.log.feed(b'\r\n')
            if line:
                self.lines.append(line)
            self.log.feed(PROMPT)
            self.armed = True
            if self.marker and b'enter-guest.sh' in line:
                self.log.feed(MARKER)
            return
        self.line += bytes((byte,))
        self.log.feed(bytes((byte,)))


class TestGuestEntryHandshake(unittest.TestCase):
    ASSIGNMENTS = {'NAC_GUEST_ENTRY': 'rt-start.sh',
                   'NAC_RT_W': '1920', 'NAC_RT_H': '720'}

    def setUp(self):
        self.saved = (qemu_rt3.ENTRY_PACE, qemu_rt3.ENTRY_CHUNK,
                      qemu_rt3.ENTRY_ECHO_TIMEOUT, qemu_rt3.ENTRY_PROMPT_TIMEOUT,
                      qemu_rt3.ENTRY_MARKER_TIMEOUT, qemu_rt3.ENTRY_CANCEL_TIMEOUT)
        qemu_rt3.ENTRY_PACE = 0
        qemu_rt3.ENTRY_CHUNK = 8
        qemu_rt3.ENTRY_ECHO_TIMEOUT = 0.2
        qemu_rt3.ENTRY_PROMPT_TIMEOUT = 0.5
        qemu_rt3.ENTRY_MARKER_TIMEOUT = 0.5
        qemu_rt3.ENTRY_CANCEL_TIMEOUT = 0.2

    def tearDown(self):
        (qemu_rt3.ENTRY_PACE, qemu_rt3.ENTRY_CHUNK, qemu_rt3.ENTRY_ECHO_TIMEOUT,
         qemu_rt3.ENTRY_PROMPT_TIMEOUT, qemu_rt3.ENTRY_MARKER_TIMEOUT,
         qemu_rt3.ENTRY_CANCEL_TIMEOUT) = self.saved

    def test_entry_lands_once_and_is_confirmed_by_marker(self):
        con = FakeConsole()
        ok = qemu_rt3.send_guest_entry(con, self.ASSIGNMENTS, con.log)
        self.assertTrue(ok)
        self.assertEqual(con.lines, [b'export PATH=/bin:/sbin:/usr/bin:/usr/sbin; '
                                     b'[ -c /dev/null ] || /bin/mount -t devtmpfs '
                                     b'devtmpfs /dev; NAC_GUEST_ENTRY=rt-start.sh '
                                     b'NAC_RT_W=1920 NAC_RT_H=720 '
                                     b'/bin/sh /nac/enter-guest.sh &'])
        # typed exactly once, so the guest cannot get a duplicate entry
        self.assertEqual(len(con.lines), 1)

    def test_stalled_uart_is_retried_without_duplicating_the_entry(self):
        # The first 24 bytes after the prompt never reach the guest (the
        # smoke-1 failure); ^C clears the line and the second attempt lands.
        con = FakeConsole(drop=24)
        ok = qemu_rt3.send_guest_entry(con, self.ASSIGNMENTS, con.log)
        self.assertTrue(ok, 'the retry must recover a stalled first attempt')
        self.assertEqual(len(con.lines), 1, 'only one complete entry line may run')
        self.assertIn(b'enter-guest.sh', con.lines[0])

    def test_hopeless_stall_returns_false_instead_of_continuing(self):
        con = FakeConsole(deaf=True)
        self.assertFalse(qemu_rt3.send_guest_entry(con, self.ASSIGNMENTS, con.log))
        self.assertEqual(con.lines, [])

    def test_completed_line_without_marker_is_not_retyped(self):
        con = FakeConsole(marker=False)
        self.assertFalse(qemu_rt3.send_guest_entry(con, self.ASSIGNMENTS, con.log))
        self.assertEqual(len(con.lines), 1,
                         'a complete line must never be typed twice')


if __name__ == '__main__':
    unittest.main()
