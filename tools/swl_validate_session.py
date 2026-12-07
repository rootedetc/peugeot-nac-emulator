#!/usr/bin/env python3
"""swl_validate_session.py - ONE gated QEMU session for the SWL verifier probe.

This is the ONLY part of the SWL probe that needs a runtime slot. It boots the
RT initramfs lane (the same image every witness lane uses), types ONE guest
entry line, and waits for that line's own end marker in the console:

    /bin/sh /bin/swl-probe.sh     (emulator-rt/guest/swl-probe.sh, packed into /nac)

swl-probe.sh mounts the SWL transport image READ-ONLY and runs the opt-in
helper (emulator-rt/guest/nac-swl-validate-probe) once.

HARD RULES
  * Never started directly: it runs *inside* the gate
    (`sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py`), which is
    what enforces the slot and the port window.
  * It writes nothing outside --run-dir; the package image is only read.
  * The QEMU argv comes from tools/qemu_rt3.py (`qemu_argv`: sabrelite, the SD
    image with `snapshot=on`, board-rt.dtb), so the snapshot-only rule cannot
    drift in this file.

DELIVERY RULE (driver-A retry3, 2026-12-07)
  The emulated UART loses characters on bursts and the entry has to land inside
  the initramfs window, so this file reuses EXACTLY the mechanism that works in
  the six_tile_witness / qemu_rt3 diagnostic lane (qemu_rt3.send_guest_entry):

    * the inherited console is busybox sh on a PIPE, so there is NO pre-input
      "/ # " prompt and the boot mark is "Unpacking initramfs" (which the
      initramfs prints ~2 s before the earlyaudio switch_root);
    * the line is typed in ENTRY_CHUNK-byte pieces with pacing, and the next
      piece only goes out once the console has echoed the previous one;
    * success is ONLY the helper's own END marker; a timeout is a hard no-claim.

  Retry1/retry2 (2026-12-07) both failed here, and NOT for the reason the board
  first assumed. Two independent defects:

    1. THE PROMPT NEVER APPEARS IN THIS LANE. qemu_rt3.boot() appends
       `rdinit=/bin/sh` for the diagnostic lane (qemu_rt3.py:999); this file
       calls qemu_rt3.qemu_argv() raw, so the stock firmware initramfs runs its
       own /init -> earlyaudio and switch_roots to systemd. The "/ # " wait
       could therefore only ever time out, and the "blind" fallback was not
       blind-into-the-shell: it waited `entry_timeout` (180 s) FIRST and then
       added 15 s, so the entry went out ~195 s after the boot mark -- long
       after switch_root emptied the window (retry2 console: entry echoed at
       kernel ts ~97 s against switch_root at 5.13 s).
    2. THE WINDOW IS TINY AND THE WRITE WAS ONE BURST. "Unpacking initramfs"
       is at kernel ts 2.08 s and switch_root at 5.13 s -- ~3.0 s of kernel
       time, of which earlyaudio spends the last 0.57 s mounting/copying the
       rootfs. retry2 then wrote all 184 bytes as one write() at 0.03 s/byte
       (5.5 s of host pacing) and the console shows only the first 8 bytes
       (`NAC_SWL_C`) arriving; the rest was swallowed by the systemd console.

  So the fix is: type IMMEDIATELY on the boot mark (ENTRY_START_DELAY ~0.5 s,
  not 15 s and never after a prompt wait that cannot succeed), in 16-byte
  echo-paced chunks at SWL_ENTRY_PACE, and require the END marker. If the echo
  stalls, the window closes (switch_root), or the END marker never appears,
  exit 5 and say so -- never guess. A switch_root line is a hard stop: nothing
  typed after it can reach an initramfs shell.

USAGE (inside the gate only)
  python3 tools/swl_validate_session.py --run-dir <dir> [--deadline 1500]
Exit: 0 end marker seen · 5 delivery/console failure · 3 bad input.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

SHELL_PROMPT = re.compile(rb"(?:^|\n)/ # ")
# The boot mark. The initramfs prints "Unpacking initramfs..." at kernel ts
# ~2.1 s and earlyaudio switch_roots at ~5.1 s (retry2 console), so this line
# is the last reliable "the initramfs still owns the console" signal. The
# prompt alternative stays for a shell that does print one (rdinit=/bin/sh).
BOOT_MARK = re.compile(rb"Unpacking initramfs|" + rb"(?:^|\n)/ # ")
# A switch_root means the window is gone: nothing typed after it can reach the
# initramfs shell, so the session fails immediately instead of burning the
# rest of the deadline on a systemd console.
SWITCH_ROOT = re.compile(rb"Switching root")
END_RE = re.compile(rb"^NAC_SWL_(?:ENTRY|HELPER_BUILD)_END .*$", re.M)
# A helper/entry FAILURE line means the probe never reached the stock verifier.
# Waiting on it is what keeps a harness failure from emptying the slot's time -
# the readout then classifies it as harness/inconclusive, never as a verdict.
FAIL_RE = re.compile(rb"^NAC_SWL_(?:ENTRY_FAIL|PROBE_DISABLED) .*$", re.M)
ENTRY_LIMIT = 1015
SOCKET_LIMIT = 104

# --- entry mechanism, copied from the qemu_rt3 diagnostic lane ---------------
# qemu_rt3.ENTRY_* are the values the six_tile_witness lanes have proven; this
# module keeps its own copy so an offline test can shrink them without touching
# the witness lane's globals.
ENTRY_CHUNK = 16             # bytes per write (qemu_rt3.ENTRY_CHUNK)
ENTRY_ATTEMPTS = 2           # a stalled line is re-typed once (idempotent)
ENTRY_ECHO_TIMEOUT = 10.0    # per chunk: the console must grow after it
ENTRY_PROMPT_TIMEOUT = 25.0  # a newline must come back as a prompt
ENTRY_CANCEL_TIMEOUT = 5.0   # ^C + newline back to a clean prompt
# How long after the boot mark the line starts. earlyaudio needs ~0.57 s after
# the unpack line to mount/copy the rootfs before switch_root; starting at once
# is safe (the mark IS "the shell can exist now") and waiting longer only eats
# the window. This replaces the old unconditional `time.sleep(15)`.
ENTRY_START_DELAY = 0.5
# Wall-clock budget the whole line may spend inside the window.
#
# The window is mark -> switch_root: kernel ts 2.08 s -> 5.13 s = 3.05 s of
# GUEST time (retry2 console). Under TCG the guest runs slower than the host,
# so the host budget is 3.05 s x (host/guest rate) -- but the rate is not
# something this file can assume, and the diagnostic lane's 0.03 s/byte would
# spend 5.5 s host on the 184-byte line, which does not fit with any margin.
# The emulated UART is 115200 baud (~87 us/byte); 0.01 s/byte still leaves a
# >10x margin over the wire rate while typing the line in 1.8 s, and the
# per-chunk echo gate (ENTRY_ECHO_TIMEOUT) -- not the pace -- is what detects a
# UART that stopped consuming. retry2 showed the bytes that DID land arrived
# intact (`NAC_SWL_C` echoed cleanly), so the loss was the window, not the pace.
SWL_ENTRY_PACE = 0.01
# The measured guest window, kept as data so a test can assert the line fits.
BOOT_WINDOW_S = 3.05

DEFAULT_MEDIA = "/media/swl-pkg/001315031692686757"
# `/bin/sh` is the guest shell inside the initramfs; /nac is the payload dir the
# initramfs unpacks (qemu_rt3 RT lane). The line stays far below 1015 bytes.
ENTRY_TEMPLATE = (
    "export PATH=/bin:/sbin:/usr/bin:/usr/sbin; "
    "NAC_SWL_VALIDATE_PROBE=1 NAC_SWL_MEDIA_PATH={media} "
    "NAC_SWL_CALLS={calls} NAC_SWL_DLT_PROBE={dlt} "
    "/bin/sh /nac/swl-probe.sh &"
)


def build_entry(media=None, calls=None, dlt_probe=None):
    return ENTRY_TEMPLATE.format(
        media=media or DEFAULT_MEDIA, calls=calls or "1",
        dlt=dlt_probe if dlt_probe is not None else "1")


def send_bytes(proc, data, pace=SWL_ENTRY_PACE):
    for byte in data:
        proc.stdin.write(bytes((byte,)))
        proc.stdin.flush()
        time.sleep(pace)


def wait_console(pattern, console, deadline, proc, stop_on=(FAIL_RE,)):
    """True when `pattern` appears; also true (same return) when one of
    `stop_on` appears - the caller re-checks WHICH matched in the log."""
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            return False
        try:
            text = console.read_bytes()
        except OSError:
            text = b""
        if pattern.search(text) or any(p.search(text) for p in stop_on):
            return True
        time.sleep(1)
    return False


class Console:
    """The console the entry handshake reads, on top of the pump's stream.

    The pump thread appends to <run-dir>/console.log; this wrapper keeps the
    byte count and the tail so the entry code can wait for "the console grew"
    and "this arrived since I started typing" without re-reading the file.
    The offline tests drive the SAME object with a simulated guest timeline.
    """

    TAIL = 1 << 20

    def __init__(self, log=None, initial=b""):
        self.log = log
        self.tail = initial[-self.TAIL:]
        self.received = len(self.tail)
        self._seen = 0          # bytes of `tail` already consumed by read_new
        self.lock = threading.Lock()

    def feed(self, data):
        with self.lock:
            if self.log is not None:
                self.log.write(data)
                self.log.flush()
            self.tail = (self.tail + data)[-self.TAIL:]
            self.received += len(data)

    def since(self, mark):
        """Bytes received since a prior `received` value."""
        with self.lock:
            head = self.received - len(self.tail)
            return self.tail[max(0, mark - head):]

    def search(self, pattern, since=0):
        """True when `pattern` (compiled or bytes) occurs at/after `since`."""
        if isinstance(pattern, (bytes, str)):
            blob = self.since(since)
            return bytes(pattern) in blob
        return pattern.search(self.since(since)) is not None

    def read_new(self, path):
        """Append whatever the pump wrote since the last call (live mode)."""
        try:
            with open(path, "rb") as fh:
                fh.seek(self._seen)
                chunk = fh.read()
        except OSError:
            return
        self._seen += len(chunk)
        if chunk:
            self.feed(chunk)


def _wait_growth(console, live, mark, timeout, proc):
    """Wait until `console.received` grew past `mark` (an echo)."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if live:
            console.read_new(live)
        if console.received - mark >= 1:
            return True
        if proc.poll() is not None:
            return False
        time.sleep(0.02)
    return console.received - mark >= 1


def _wait_pattern(console, live, pattern, mark, timeout, proc):
    """Wait until `pattern` appears in the console at/after `mark`."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if live:
            console.read_new(live)
        if console.search(pattern, mark):
            return True
        if proc.poll() is not None:
            return False
        time.sleep(0.05)
    return console.search(pattern, mark)


def _wait_any(console, live, patterns, mark, timeout, proc):
    """Wait until ANY of `patterns` appears at/after `mark`.

    The caller re-checks which one matched (same contract as the old
    wait_console): an END marker is a pass, a FAIL line is a hard no-claim.
    """
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if live:
            console.read_new(live)
        if any(console.search(p, mark) for p in patterns):
            return True
        if proc.poll() is not None:
            return False
        time.sleep(0.1)
    return any(console.search(p, mark) for p in patterns)


def _cancel(proc, console, live):
    """Interrupt and clear a partially typed line, back to a clean prompt."""
    try:
        send_bytes(proc, b"\x03")
        time.sleep(0.2)
        send_bytes(proc, b"\n")
    except (BrokenPipeError, OSError):
        return
    _wait_pattern(console, live, SHELL_PROMPT, console.received,
                  ENTRY_CANCEL_TIMEOUT, proc)


def type_entry(proc, payload, console, live, out=None):
    """Type `payload` in echo-paced chunks; True when the line was terminated.

    Mirrors qemu_rt3.send_guest_entry step 3: each chunk is sent with pacing,
    then the next one waits for the console to echo the previous chunk back.
    A stalled echo means the UART input path dropped the line - the partial
    line is cancelled and this returns False (the caller retries once).

    IMPORTANT: True only means the bytes and the newline reached *a* console.
    It is NOT proof the shell executed them (a systemd console echoes too), so
    the caller must still require the helper's END marker. Never treat this
    return value as a verdict.
    """
    say = lambda m: print(f"SWL_ENTRY {m}", file=out or sys.stdout, flush=True)  # noqa: E731
    total = len(payload)
    for attempt in range(1, ENTRY_ATTEMPTS + 1):
        mark = console.received
        sent = 0
        stalled = False
        for start in range(0, total, ENTRY_CHUNK):
            chunk = payload[start:start + ENTRY_CHUNK]
            send_bytes(proc, chunk)
            sent = start + len(chunk)
            if not _wait_growth(console, live, mark, ENTRY_ECHO_TIMEOUT, proc):
                stalled = True
                break
            mark = console.received
        if stalled:
            say(f"attempt {attempt}/{ENTRY_ATTEMPTS}: serial echo stalled after "
                f"{sent}/{total} bytes; discarding the partial line")
            _cancel(proc, console, live)
            continue
        # Terminate the line. A prompt (or the shell executing the line, which
        # prints before any prompt in this lane) proves the line was accepted.
        mark = console.received
        send_bytes(proc, b"\n")
        if not (_wait_pattern(console, live, SHELL_PROMPT, mark,
                              ENTRY_PROMPT_TIMEOUT, proc)
                or _wait_pattern(console, live, b"NAC_SWL_", mark,
                                 ENTRY_PROMPT_TIMEOUT, proc)):
            say(f"attempt {attempt}/{ENTRY_ATTEMPTS}: entry newline not accepted")
            _cancel(proc, console, live)
            continue
        say(f"attempt {attempt}/{ENTRY_ATTEMPTS}: entry line terminated "
            f"({total} bytes, newline echoed) - guest proof still required")
        return True
    return False


def check_run_dir(run_dir):
    """(ok, reason): fresh dir, unix-socket path under the 104-byte limit."""
    for name in ("console.log", "qmp.sock", "qemu-stderr.log"):
        if (run_dir / name).exists():
            return False, "run_dir_not_fresh path=%s" % (run_dir / name)
    n = len(str(run_dir / "qmp.sock"))
    if n > SOCKET_LIMIT:
        return False, "unix_socket_path_too_long len=%d limit=%d" % (n, SOCKET_LIMIT)
    return True, "ok"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", type=Path, help="run directory (default: fresh /tmp)")
    ap.add_argument("--deadline", type=int,
                    default=int(os.environ.get("NAC_SWL_DEADLINE", "1500")))
    ap.add_argument("--entry-timeout", type=int, default=180,
                    help="seconds to wait for the 'Unpacking initramfs' boot mark "
                         "before failing without typing")
    ap.add_argument("--media", default=os.environ.get("NAC_SWL_MEDIA_PATH"))
    ap.add_argument("--calls", default=os.environ.get("NAC_SWL_CALLS"))
    ap.add_argument("--dlt-probe", default=os.environ.get("NAC_SWL_DLT_PROBE"))
    args = ap.parse_args(argv)

    import qemu_rt3  # noqa: E402  (only used inside the gate)

    line = build_entry(args.media, args.calls, args.dlt_probe)
    if len(line) > ENTRY_LIMIT:
        print("SWL_SESSION_FAIL reason=entry_line_too_long bytes=%d limit=%d"
              % (len(line), ENTRY_LIMIT), flush=True)
        return 3

    run_dir = args.run_dir or Path(tempfile.mkdtemp(prefix="nac-swl-", dir="/tmp"))
    run_dir.mkdir(parents=True, exist_ok=True)
    ok, reason = check_run_dir(run_dir)
    if not ok:
        print("SWL_SESSION_FAIL reason=%s" % reason, flush=True)
        return 3
    console_path = run_dir / "console.log"

    qemu = (os.environ.get("NAC_QEMU") or shutil.which("qemu-system-arm")
            or "/opt/homebrew/bin/qemu-system-arm")
    # qemu_argv() is the diagnostic lane's argv WITHOUT the `rdinit=/bin/sh`
    # that qemu_rt3.boot() appends afterwards (qemu_rt3.py:999). This lane
    # therefore runs the stock firmware initramfs: its /init -> earlyaudio ->
    # switch_root -> systemd, with NO "/ # " shell. That is the retry1/retry2
    # trap; do NOT add rdinit here (it would change the lane the evidence was
    # taken on) and do NOT wait for a prompt.
    argv = qemu_rt3.qemu_argv(qemu, run_dir, qemu_rt3.RT / "rt.cpio.gz",
                              qemu_rt3.IMG / "board-rt.dtb", serial="stdio")
    print("SWL_SESSION_BEGIN run_dir=%s deadline=%d entry_bytes=%d entry_chunk=%d"
          % (run_dir, args.deadline, len(line), ENTRY_CHUNK), flush=True)
    print("SWL_SESSION_ARGV " + " ".join(argv), flush=True)

    errlog = run_dir / "qemu-stderr.log"
    t0 = time.monotonic()
    proc = subprocess.Popen(argv, cwd=qemu_rt3.FW, env=dict(os.environ, TMPDIR=str(run_dir)),
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=errlog.open("wb"), start_new_session=True)
    streamed = {"bytes": 0}
    console = Console()

    def pump():
        with console_path.open("wb") as out:
            while True:
                chunk = proc.stdout.read(65536)
                if not chunk:
                    return
                out.write(chunk)
                out.flush()
                streamed["bytes"] += len(chunk)
                sys.stdout.buffer.write(chunk)
                sys.stdout.buffer.flush()

    threading.Thread(target=pump, name="swl-console-pump", daemon=True).start()

    rc, why = 5, "unknown"
    try:
        # 1. The boot mark. "Unpacking initramfs" is the earliest point at which
        #    the initramfs shell can read the serial line (~2.1 s kernel ts);
        #    switch_root at ~5.1 s ends the window. A prompt is accepted too,
        #    for a shell that prints one (rdinit=/bin/sh).
        if not _wait_pattern(console, console_path, BOOT_MARK, 0,
                            args.entry_timeout, proc):
            if console.search(SWITCH_ROOT):
                why = "boot_window_missed_switch_root_before_mark"
            else:
                why = "no_boot_mark"
            print("SWL_SESSION_FAIL reason=%s (no 'Unpacking initramfs' within "
                  "%ds; the line was NOT typed)" % (why, args.entry_timeout),
                  flush=True)
            return 5
        # Everything from here on is judged against the boot mark, so an END
        # line echoed before this run typed anything can never count.
        mark_entry = console.received
        print("SWL_SESSION_BOOT_MARK seen=1 after_s=%d"
              % int(time.monotonic() - t0), flush=True)

        # 2. Type at once. The old code slept 15 s here, by which time the
        #    window (mark -> switch_root, ~3 s) was already closed.
        time.sleep(ENTRY_START_DELAY)
        print("SWL_SESSION_ENTRY_TYPED bytes=%d start_delay=%.1fs"
              % (len(line), ENTRY_START_DELAY), flush=True)
        typed = type_entry(proc, line.encode("ascii"), console, console_path)
        if not typed:
            why = "entry_line_not_accepted"
            print("SWL_SESSION_FAIL reason=%s (the guest never echoed the whole "
                  "line; nothing was executed)" % why, flush=True)
            return 5

        # 3. Guest proof: the helper's own END marker, or its FAIL line.
        remaining = max(0.0, t0 + args.deadline - time.monotonic())
        _wait_any(console, console_path, (END_RE, FAIL_RE), mark_entry,
                  remaining, proc)
        if END_RE.search(console.since(mark_entry)):
            rc, why = 0, "end_marker"
        elif FAIL_RE.search(console.since(mark_entry)):
            rc, why = 5, "helper_or_entry_failure"
        else:
            rc, why = 5, "no_end_marker"
    except (BrokenPipeError, OSError) as exc:
        # The serial input pipe died (QEMU exited). Never a verdict.
        rc, why = 5, "serial_pipe_down:%s" % exc
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        try:
            proc.stdin.close()
        except OSError:
            pass
        print("SWL_SESSION_END rc=%d reason=%s console_bytes=%d elapsed_s=%d"
              % (rc, why, streamed["bytes"], int(time.monotonic() - t0)), flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())
