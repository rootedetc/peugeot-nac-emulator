"""Offline tests for the SWL session entry mechanism (tools/swl_validate_session.py).

No QEMU. A simulated console timeline drives the SAME code the gated session
runs (`Console`, `type_entry`, `_wait_pattern`, `_wait_any`), so the entry
handshake can be exercised deterministically.

Regression for driver-A retry1/retry2 (2026-12-07). Both runs exited 5 with no
`ACCEPT row=` line, i.e. P2 stayed no-claim. The board first blamed the entry
*write*; the consoles show two separate defects:

  1. `no_initramfs_prompt` (run1/retry): the code waited for "/ # ", which this
     lane never prints -- qemu_rt3.boot() adds `rdinit=/bin/sh` (qemu_rt3.py:999)
     for the diagnostic lane, and swl_validate_session.py calls qemu_rt3.qemu_argv
     raw, so the firmware initramfs runs its own /init -> earlyaudio -> systemd.
  2. `no_end_marker` (retry2): the "blind" fallback ran AFTER the 180 s prompt
     wait plus a 15 s sleep, so the line went out ~195 s host into a systemd
     console; the guest window is kernel ts 2.08 s (Unpacking) -> 5.13 s
     (switch_root). The console shows only `NAC_SWL_C` arriving.

The tests below pin the contract that fixes it: type on the boot mark, in
echo-paced chunks, and treat a closed window / stalled echo / missing END
marker as a hard no-claim instead of a guess.
"""
import sys
import threading
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import swl_validate_session as S  # noqa: E402

PROMPT = b'\r\n/ # '
ENTRY = S.build_entry()
END_LINE = b'\r\nNAC_SWL_ENTRY_END helper_rc=0 mount_ro=1\r\n'


class SimGuest:
    """A guest tty with a controllable initramfs window.

    The window is measured in BYTES the writer has sent (deterministic, no wall
    clock): the guest executes complete lines sent while `bytes_sent <=
    close_after_bytes`, which models the earlyaudio switch_root closing the
    window mid-line. Outside the window the console is "systemd": printable
    bytes still echo, but the shell never executes a line.

    `echo` False models a UART whose input path stopped consuming;
    `close_after_bytes` models the switch_root; `marker` is what the shell
    prints after running the entry (None models a helper that stays silent).
    """

    def __init__(self, echo=True, close_after_bytes=None, marker=END_LINE):
        self.console = S.Console()
        self.stdin = self
        self.echo = echo
        self.close_after_bytes = close_after_bytes
        self.marker = marker
        self.window_open = True
        self.line = b''
        self.lines = []            # complete lines the SHELL executed
        self.systemd_lines = []    # complete lines that went to systemd
        self.bytes_sent = 0

    # -- process-ish surface -------------------------------------------------
    def poll(self):
        return None

    def flush(self):
        pass

    def write(self, data):
        for byte in data:
            self._feed(byte)

    # -- guest model ---------------------------------------------------------
    def _feed(self, byte):
        self.bytes_sent += 1
        if self.close_after_bytes is not None and \
                self.bytes_sent > self.close_after_bytes:
            self.window_open = False
        if not self.echo:
            return                     # nothing is echoed, nothing executes
        if byte == 0x0A:               # newline: execute (only inside window)
            line, self.line = self.line, b''
            self.console.feed(b'\r\n')
            if self.window_open:
                if line:
                    self.lines.append(line)
                # The initramfs shell is busybox sh on a PIPE: it prints NO
                # "/ # " prompt before input. It runs the line, and the entry's
                # own markers are the only evidence (this lane's contract).
                if b'swl-probe.sh' in line and self.marker:
                    self.console.feed(self.marker)
            else:
                if line:
                    self.systemd_lines.append(line)
            return
        self.line += bytes((byte,))
        self.console.feed(bytes((byte,)))


class SimProcess(SimGuest):
    """SimGuest exposed as the `proc` the entry code writes to.

    `open_after` bytes of entry payload are swallowed BEFORE the window opens,
    to model the initramfs not being ready yet (the bytes are lost, exactly as
    a real UART would lose them).
    """

    def __init__(self, open_after=0, **kw):
        super().__init__(**kw)
        self.open_after = open_after
        self.seen = 0

    def write(self, data):
        for byte in data:
            self.seen += 1
            if self.seen <= self.open_after:
                continue            # before the mark: the UART eats it
            self._feed(byte)


def run_entry(guest, payload=ENTRY.encode('ascii')):
    """Drive S.type_entry against the simulated guest (no pacing, no sleeps)."""
    saved = (S.ENTRY_ECHO_TIMEOUT, S.ENTRY_PROMPT_TIMEOUT,
             S.ENTRY_CANCEL_TIMEOUT, S.SWL_ENTRY_PACE)
    S.ENTRY_ECHO_TIMEOUT = 0.2
    S.ENTRY_PROMPT_TIMEOUT = 0.2
    S.ENTRY_CANCEL_TIMEOUT = 0.1
    S.SWL_ENTRY_PACE = 0
    try:
        return S.type_entry(guest, payload, guest.console, None)
    finally:
        (S.ENTRY_ECHO_TIMEOUT, S.ENTRY_PROMPT_TIMEOUT,
         S.ENTRY_CANCEL_TIMEOUT, S.SWL_ENTRY_PACE) = saved


class EntryLandsInsideTheWindow(unittest.TestCase):
    def test_fast_earlyaudio_line_lands_and_end_marker_is_seen(self):
        """Fast guest: the whole line fits before switch_root."""
        guest = SimProcess(close_after_bytes=len(ENTRY) + 64)
        self.assertTrue(run_entry(guest))
        self.assertEqual(len(guest.lines), 1, 'the entry ran exactly once')
        self.assertIn(b'/nac/swl-probe.sh', guest.lines[0])
        self.assertEqual(guest.systemd_lines, [],
                         'nothing may leak into the systemd console')
        self.assertIn(b'NAC_SWL_ENTRY_END', guest.console.tail)

    def test_slow_guest_still_accepts_the_chunk_paced_line(self):
        """A guest that is merely slow (no switch_root) still gets the line."""
        guest = SimProcess()
        self.assertTrue(run_entry(guest))
        self.assertEqual(len(guest.lines), 1)

    def test_line_is_typed_in_chunks_not_one_burst(self):
        """Each write must be <= ENTRY_CHUNK bytes (the qemu_rt3 contract)."""
        sizes = []

        class Recorder(SimProcess):
            def write(self, data):
                sizes.append(len(data))
                super(Recorder, self).write(data)

        guest = Recorder()
        self.assertTrue(run_entry(guest))
        self.assertTrue(all(0 < n <= S.ENTRY_CHUNK for n in sizes),
                        'every write must be a chunk: %r' % sorted(set(sizes)))
        self.assertGreater(len(sizes), 10, 'the line must really be chunked')


class WindowClosesEarly(unittest.TestCase):
    def test_switch_root_mid_line_is_a_hard_fail_not_a_guess(self):
        """The retry2 shape: the window closes while the line is being typed."""
        guest = SimProcess(close_after_bytes=32, marker=None)
        self.assertFalse(run_entry(guest))
        self.assertEqual(guest.lines, [], 'no shell ever executed the line')
        self.assertTrue(guest.systemd_lines,
                        'the tail really did reach the systemd console')
        self.assertNotIn(b'NAC_SWL_ENTRY_END', guest.console.tail)

    def test_missing_boot_mark_fails_without_typing(self):
        """No 'Unpacking initramfs': the session must not type at all."""
        console = S.Console()
        console.feed(b'[    0.000000] Booting Linux on physical CPU 0x0\r\n'
                     b'[    9.209947] systemd[1]: systemd 204 running in system mode.\r\n')

        class P:
            def poll(self):
                return None

        found = S._wait_pattern(console, None, S.BOOT_MARK, 0, 0.2, P())
        self.assertFalse(found)

    def test_switch_root_without_mark_is_named(self):
        """A console that shows switch_root but no mark is 'window missed'."""
        console = S.Console()
        console.feed(b'[    5.133947] [early Audio] Switching root (init:/sbin/init)\r\n')
        self.assertFalse(S._wait_pattern(console, None, S.BOOT_MARK, 0, 0.1,
                                         type('P', (), {'poll': lambda s: None})()))
        self.assertTrue(console.search(S.SWITCH_ROOT))

    def test_no_end_marker_within_deadline_is_no_claim(self):
        """Line executed, helper silent: END wait must time out, not guess."""
        console = S.Console()
        console.feed(b'NAC_SWL_ENTRY_BEGIN probe=1 media=/m\r\n')
        found = S._wait_any(console, None, (S.END_RE, S.FAIL_RE), 0, 0.2,
                            type('P', (), {'poll': lambda s: None})())
        self.assertFalse(found)
        self.assertIsNone(S.END_RE.search(console.tail))

    def test_fail_line_stops_the_end_wait_and_is_not_an_end(self):
        console = S.Console()
        console.feed(b'NAC_SWL_ENTRY_FAIL reason=transport_not_read_only\r\n')
        S._wait_any(console, None, (S.END_RE, S.FAIL_RE), 0, 0.2,
                    type('P', (), {'poll': lambda s: None})())
        self.assertTrue(console.search(S.FAIL_RE))
        self.assertIsNone(S.END_RE.search(console.tail))

    def test_stale_end_line_before_the_boot_mark_never_counts(self):
        """An END echoed before this run typed must not be a pass.

        The pass test is scoped to the boot mark (`console.since(mark_entry)`),
        so a left-over/earlier END line in the tail cannot fake success.
        """
        console = S.Console()
        console.feed(b'NAC_SWL_ENTRY_END helper_rc=0 mount_ro=1\r\n')   # stale
        mark_entry = console.received
        console.feed(b'[    2.081925] Unpacking initramfs...\r\n')
        console.feed(b'[    5.133947] [early Audio] Switching root\r\n')
        self.assertIsNone(S.END_RE.search(console.since(mark_entry)),
                          'the stale END line must be outside the judged window')
        self.assertIsNotNone(S.END_RE.search(console.since(0)),
                             'it really is still in the tail')


class DeliveryBudget(unittest.TestCase):
    """The line must fit the serial buffer AND the measured initramfs window.

    Both numbers come from the retry2 console, not from taste:
      * the shell input buffer is ~1015 bytes (qemu_rt3.ENTRY_LINE_LIMIT);
      * 'Unpacking initramfs' is at kernel ts 2.08 s and '[early Audio]
        Switching root' at 5.13 s -> 3.05 s of guest time.
    """

    def test_entry_line_fits_the_serial_buffer(self):
        self.assertLessEqual(len(ENTRY), S.ENTRY_LIMIT)

    def test_entry_fits_the_guest_window_at_the_chosen_pace(self):
        cost = len(ENTRY) * S.SWL_ENTRY_PACE + S.ENTRY_START_DELAY
        self.assertLess(cost, S.BOOT_WINDOW_S,
                        'the 184-byte line costs %.2fs at %.3fs/byte; the guest '
                        'window is only %.2fs' % (cost, S.SWL_ENTRY_PACE,
                                                  S.BOOT_WINDOW_S))

    def test_diagnostic_lane_pace_would_not_fit(self):
        """Pin why SWL_ENTRY_PACE differs from qemu_rt3's 0.03 s/byte."""
        cost = len(ENTRY) * 0.03 + S.ENTRY_START_DELAY
        self.assertGreater(cost, S.BOOT_WINDOW_S,
                           'the witness-lane 0.03s/byte pace must be shown to '
                           'overrun the window, or this knob is unjustified')

    def test_start_delay_is_not_the_old_fifteen_seconds(self):
        self.assertLess(S.ENTRY_START_DELAY, 2.0,
                        'the 15 s sleep after the mark is the retry2 bug')


class ChunkedWritesNeverBurst(unittest.TestCase):
    """Regression guard on the writer itself, at the real pace."""

    def test_send_bytes_emits_one_byte_at_a_time(self):
        written = []

        class Sink:
            class stdin:
                @staticmethod
                def write(b):
                    written.append(b)
                flush = staticmethod(lambda: None)

        S.send_bytes(Sink(), b'abcdef', pace=0)
        self.assertEqual(written, [b'a', b'b', b'c', b'd', b'e', b'f'])


if __name__ == '__main__':
    unittest.main()
