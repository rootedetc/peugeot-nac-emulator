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
        self.vars = {}           # exported assignments (see _execute)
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
            # Minimal shell semantics for the two command shapes the handshake
            # sends: `export A=v B=v` and `echo TOKEN="${A}"`. Enough to prove
            # the export-confirmation probe, without pretending to be a shell.
            self._execute(line)
            self.log.feed(PROMPT)
            self.armed = True
            if self.marker and b'enter-guest.sh' in line:
                self.log.feed(MARKER)
            return
        self.line += bytes((byte,))
        self.log.feed(bytes((byte,)))

    def _execute(self, line):
        import re as _re
        text = line.decode('utf-8', 'replace')
        m = _re.match(r'^export (.+)$', text.strip())
        if m:
            # Assignments split outside of the fake `set -e` semantics; a
            # swallowed *head* shows up as a fragment that does not match.
            for item in m.group(1).split():
                if '=' in item:
                    key, _, value = item.partition('=')
                    self.vars[key] = value
            return
        m = _re.match(r'^echo\s+(\w+)="\$\{(\w+)\}"$', text.strip())
        if m:
            token, name = m.group(1), m.group(2)
            # busybox ash prints the expansion WITHOUT our quotes (measured:
            # run4 console shows `NAC_DIAG_EXPORT_OK_<NAME>=1`, not `="1"`).
            # Model the real bytes, not the command's quoting.
            self.log.feed(f'\r\n{token}={self.vars.get(name, "")}\r\n'.encode())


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

    def test_fast_entry_requires_combined_opt_in(self):
        from unittest.mock import patch
        qemu_rt3.ENTRY_PACE = 0.03
        for mode, fast, expected in [('combined', '1', 0.005),
                                     ('combined', '0', 0.03), ('app', '1', 0.03)]:
            con = FakeConsole()
            args = dict(self.ASSIGNMENTS, NAC_RT_MODE=mode, NAC_RT_FAST_BOOT=fast)
            with patch.object(qemu_rt3.time, 'sleep') as sleep:
                self.assertTrue(qemu_rt3.send_guest_entry(con, args, con.log))
                sleep.assert_any_call(expected)
                self.assertEqual(len(con.lines), 1)
                if expected == 0.03:
                    self.assertFalse(any(c.args == (0.005,) for c in sleep.call_args_list))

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


class TestPreambleExportIsConfirmedInTheGuest(unittest.TestCase):
    """Regression for data-2026-12-01/f3-media-run3.

    The gate sent one preamble line

        export NAC_TILE_MMS_MODE=mock NAC_RT_DLT=0 NAC_RT_TILE_LUC_SET_APP=1

    and the guest shell executed only its tail: the console shows
    `xport NAC_RT_DLT=0 NAC_RT_TILE_LUC_SET_APP=1`. Kernel USB enumeration
    logging had eaten the head, so NAC_TILE_MMS_MODE was never exported, the
    Media provider hook read `mode=off`, and the lane's whole provider attempt
    was silently void — while the handshake happily reported
    "guest confirmed the entry (NAC_ROOTFS_OK)".

    The old check only required the console to GROW between chunks, and kernel
    log lines satisfy that. These tests pin the stronger contract: the export
    must be confirmed inside the guest, or the attempt is not accepted.
    """

    ASSIGNMENTS = {'NAC_TILE_MMS_MODE': 'mock', 'NAC_GUEST_ENTRY': 'rt-start.sh',
                   'NAC_RT_W': '1920'}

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

    def test_export_is_verified_in_the_guest(self):
        con = FakeConsole()
        ok = qemu_rt3.send_guest_entry(con, self.ASSIGNMENTS, con.log)
        self.assertTrue(ok)
        self.assertEqual(con.vars.get('NAC_TILE_MMS_MODE'), 'mock',
                         'the export must have executed in the guest')
        self.assertTrue(any(b'NAC_DIAG_EXPORT_OK_NAC_TILE_MMS_MODE' in l
                            for l in con.lines),
                        'the confirmation probe must have run')

    def test_swallowed_preamble_head_is_not_reported_as_success(self):
        # Model the real failure: the preamble's leading bytes vanish while a
        # prompt still comes back, so the line "arrives" without its export.
        con = FakeConsole()
        original = con._execute

        def execute(line):
            if line.startswith(b'export NAC_TILE_MMS_MODE'):
                line = line[len(b'export NAC_TILE_MMS_MODE=mock '):] or b'true'
            original(line)

        con._execute = execute
        ok = qemu_rt3.send_guest_entry(con, self.ASSIGNMENTS, con.log)
        self.assertFalse(ok, 'a preamble that did not execute must not pass')
        self.assertIsNone(con.vars.get('NAC_TILE_MMS_MODE'),
                          'the export really did not take effect')

    def test_unquoted_shell_output_is_accepted(self):
        """busybox ash drops our quotes: `TOKEN=1`, not `TOKEN="1"`.

        data-2026-12-01/f3-media-run4 measured exactly that on the console. A
        checker that insisted on the quoted form rejected a SUCCESSFUL export
        and failed the whole boot, so the unquoted shape is pinned here."""
        con = FakeConsole()
        ok = qemu_rt3.send_guest_entry(con, self.ASSIGNMENTS, con.log)
        self.assertTrue(ok)
        log = con.log.tail_text()
        self.assertIn(b'NAC_DIAG_EXPORT_OK_NAC_TILE_MMS_MODE=mock', log)
        self.assertNotIn(b'NAC_DIAG_EXPORT_OK_NAC_TILE_MMS_MODE="mock"', log)

    def test_swallowed_HEAD_of_a_multi_name_line_is_caught(self):
        """data-2026-12-01/f3-media-run5: the false pass that mattered.

        The gate sends one export line with three names and the FIRST one is
        the Media mode:

            export NAC_TILE_MMS_MODE=mock NAC_RT_DLT=0 NAC_RT_TILE_LUC_SET_APP=1

        The head was swallowed again. Because the old check only asked the guest
        about the LAST name, it printed and verified
        NAC_DIAG_EXPORT_OK_NAC_RT_TILE_LUC_SET_APP=1 and the boot was accepted -
        while NAC_TILE_MMS_MODE had never been exported and the provider still
        measured mode=off. Checking every name is what makes the head visible.
        """
        assignments = {'NAC_TILE_MMS_MODE': 'mock', 'NAC_RT_DLT': '0',
                       'NAC_RT_TILE_LUC_SET_APP': '1',
                       'NAC_GUEST_ENTRY': 'rt-start.sh'}
        con = FakeConsole()
        original = con._execute
        swallowed = []

        def execute(line):
            if line.startswith(b'export NAC_TILE_MMS_MODE'):
                swallowed.append(line)
                line = b'export NAC_RT_DLT=0 NAC_RT_TILE_LUC_SET_APP=1'
            original(line)

        con._execute = execute
        ok = qemu_rt3.send_guest_entry(con, assignments, con.log)
        self.assertTrue(swallowed, 'the head must really have been swallowed')
        self.assertFalse(ok, 'a head-less export must not be accepted')
        self.assertIsNone(con.vars.get('NAC_TILE_MMS_MODE'))


if __name__ == '__main__':
    unittest.main()
