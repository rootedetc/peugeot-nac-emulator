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

DELIVERY RULE
  The emulated UART loses characters on bursts. The entry line is therefore
  written one byte at a time (ENTRY_PACE = the 0.03 s qemu_rt3.send_bytes uses)
  and the run counts as delivered only when the console shows the helper's own
  end marker afterwards. A silent console is a delivery FAILURE, never a pass.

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
# 2026-12-07 lead: busybox sh on a pipe prints no pre-input prompt, and the
# earlyaudio initramfs switches root seconds after unpacking -- so waiting
# for the prompt alone types the entry into the WRONG console (systemd).
# Match the unpack line too and type shortly after it.
BOOT_MARK = re.compile(rb"Unpacking initramfs|" + rb"(?:^|\n)/ # ")
END_RE = re.compile(rb"^NAC_SWL_(?:ENTRY|HELPER_BUILD)_END .*$", re.M)
ROOTFS_OK = re.compile(rb"NAC_ROOTFS_OK")
# A helper/entry FAILURE line means the probe never reached the stock verifier.
# Waiting on it is what keeps a harness failure from emptying the slot's time -
# the readout then classifies it as harness/inconclusive, never as a verdict.
FAIL_RE = re.compile(rb"^NAC_SWL_(?:ENTRY_FAIL|PROBE_DISABLED) .*$", re.M)
ENTRY_PACE = 0.03
ENTRY_LIMIT = 1015
SOCKET_LIMIT = 104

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


def send_bytes(proc, data, pace=ENTRY_PACE):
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
                    help="seconds to wait for the initramfs shell prompt/unpack")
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
    console = run_dir / "console.log"

    qemu = (os.environ.get("NAC_QEMU") or shutil.which("qemu-system-arm")
            or "/opt/homebrew/bin/qemu-system-arm")
    argv = qemu_rt3.qemu_argv(qemu, run_dir, qemu_rt3.RT / "rt.cpio.gz",
                              qemu_rt3.IMG / "board-rt.dtb", serial="stdio")
    print("SWL_SESSION_BEGIN run_dir=%s deadline=%d entry_bytes=%d"
          % (run_dir, args.deadline, len(line)), flush=True)
    print("SWL_SESSION_ARGV " + " ".join(argv), flush=True)

    errlog = run_dir / "qemu-stderr.log"
    t0 = time.monotonic()
    proc = subprocess.Popen(argv, cwd=qemu_rt3.FW, env=dict(os.environ, TMPDIR=str(run_dir)),
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=errlog.open("wb"), start_new_session=True)
    streamed = {"bytes": 0}

    def pump():
        with console.open("wb") as out:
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
        if not wait_console(BOOT_MARK, console, t0 + args.entry_timeout, proc):
            # 2026-12-07 lead fix (driver-A run1 was no_initramfs_prompt): the
            # RT initramfs shell is busybox sh on a PIPE -- it does not print
            # an interactive "/ # " prompt before receiving input, so waiting
            # for the prompt never fires (qemu_rt3's own diagnostic lane types
            # the entry blind instead). Fall back to typing the entry blind
            # after the prompt wait expires; the entry is idempotent
            # (swl-probe.sh re-checks the mount) and the END marker still
            # decides the verdict.
            time.sleep(15)  # let the initramfs shell come up after unpack
            print("SWL_SESSION_PROMPT absent; typing entry blind "
                  "(busybox sh on a pipe shows no pre-input prompt)", flush=True)
            send_bytes(proc, (line + "\n").encode("ascii"))
            print("SWL_SESSION_ENTRY_TYPED_BLIND bytes=%d" % len(line), flush=True)
            wait_console(ROOTFS_OK, console,
                         min(time.monotonic() + 240, t0 + args.deadline), proc)
            if wait_console(END_RE, console, t0 + args.deadline, proc):
                blk = console.read_bytes()
                if END_RE.search(blk):
                    rc, why = 0, "end_marker_blind_entry"
                else:
                    rc, why = 5, "helper_or_entry_failure"
            else:
                why = "no_end_marker_blind_entry"
        else:
            time.sleep(15)
            print("SWL_SESSION_PROMPT seen", flush=True)
            send_bytes(proc, (line + "\n").encode("ascii"))
            print("SWL_SESSION_ENTRY_TYPED bytes=%d" % len(line), flush=True)
            wait_console(ROOTFS_OK, console, min(time.monotonic() + 240, t0 + args.deadline),
                         proc)
            if wait_console(END_RE, console, t0 + args.deadline, proc):
                blk = console.read_bytes()
                if END_RE.search(blk):
                    rc, why = 0, "end_marker"
                else:
                    rc, why = 5, "helper_or_entry_failure"
            else:
                why = "no_end_marker"
        if rc != 0 and wait_console(SHELL_PROMPT, console, time.monotonic() + 30, proc):
            # ONE bounded retry: the entry is idempotent (swl-probe.sh re-checks
            # the mount before calling the helper).
            print("SWL_SESSION_RETRY entry re-typed once", flush=True)
            send_bytes(proc, (line + "\n").encode("ascii"))
            if wait_console(END_RE, console, t0 + args.deadline, proc):
                rc, why = 0, "end_marker_retry"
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
