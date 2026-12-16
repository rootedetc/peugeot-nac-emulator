#!/usr/bin/env python3
"""run_harness.py — one gated wireless-CarPlay protocol-harness run.

Orchestrates exactly one boot and stops there:

  1. boot the stock-systemd lane (rt-stock-full.cpio.gz: firmware initramfs +
     stock systemd 204 PID 1) with the opt-in harness unit built in
     (NAC_FULLOS_CARPLAY_HARNESS=1 -> carplay-wireless-harness.service);
  2. the guest unit runs guest-setup.sh: unmask mdnsd, point NME's wifi
     transport at eth0 via /etc/airplay.conf, start mdnsd + oip-pi-dipo
     (conn_DigitalIPodOut -> libNmeCarPlay), report listeners/D-Bus/dipo log;
  3. while QEMU is still live, run host_probe.py against 10.0.2.15:5353 and the
     advertised AirPlay port;
  4. stop QEMU (SIGINT -> stock_full_boot's finally), verify no qemu remains,
     and write summary.json plus the raw markers/probe text under evidence/.

It must be started while holding tools/qemu_gate.sh (run-gated.sh does that),
and it refuses to start if any qemu-system-arm is already running.

Honest scope (written into every summary): proves the shipped *code path* over
emulated ethernet; no radio (no SDIO model), no MFi/iAP2, no H.264, no real
iPhone, vehicle_tested=false, installable=false.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "tools/carplay-wireless-harness"
STOCK_BOOT = ROOT / "tools/stock_full_boot.py"


def qemu_pids():
    try:
        out = subprocess.run(["pgrep", "-x", "qemu-system-arm"],
                             capture_output=True, text=True)
        return [p for p in out.stdout.split() if p.strip()]
    except OSError:
        return []


def gate_pid():
    """Pid of the gate holder, in single-slot or multi-slot mode.

    Multi-slot mode (NAC_QEMU_SLOTS>1) writes sibling directories
    <lock>.slot1..N, so the historic <lock>/pid lookup reports UNKNOWN while a
    slot is genuinely held. Prefer the slot the gate exported.
    """
    lock = Path(os.environ.get("NAC_QEMU_GATE", "/tmp/nac-qemu-gate.lock"))
    candidates = []
    slot = os.environ.get("NAC_QEMU_SLOT")
    if slot:
        candidates.append(Path(f"{lock}.slot{slot}"))
    candidates.append(lock)
    candidates.extend(sorted(lock.parent.glob(f"{lock.name}.slot*")))
    for candidate in candidates:
        try:
            pid = (candidate / "pid").read_text().strip()
        except OSError:
            continue
        if pid:
            return pid
    return None


def read_tail(path, offset):
    try:
        with open(path, "rb") as fh:
            fh.seek(offset)
            data = fh.read()
    except OSError:
        return offset, b""
    return offset + len(data), data


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", type=Path,
                    default=ROOT / "evidence/carplay-wireless-2026-11-28/run-1")
    ap.add_argument("--timeout", type=int, default=1800,
                    help="max wall-clock seconds for the boot (TCG is slow)")
    ap.add_argument("--wait", type=int, default=1200,
                    help="seconds to wait for 'CWH DONE' before probing anyway")
    ap.add_argument("--probe-attempts", type=int, default=3)
    ap.add_argument("--probe-interval", type=float, default=5.0)
    ap.add_argument("--guest", default="10.0.2.15")
    ap.add_argument("--skip-build", action="store_true")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the planned invocation and exit (no QEMU)")
    args = ap.parse_args()

    env = dict(os.environ)
    env.update({
        "NAC_FULLOS_CARPLAY_HARNESS": "1",
        "NAC_FULLOS_QUIET": "1",
        "NAC_RT_QUIET_KERNEL": "1",
        "NAC_RT_SMP": env.get("NAC_RT_SMP", "4"),
        "PYTHONDONTWRITEBYTECODE": "1",
        # /etc is read-only and /etc/airplay.conf is absent, so NME would keep
        # its built-in eth3 transport. The lane opens the firmware SD image
        # with snapshot=on (see qemu-argv.txt), so a guest-side remount rw and
        # the file create land in QEMU's throwaway overlay: no firmware byte is
        # written. The guest script still reports remount_rw=/created= so the
        # evidence says what actually happened.
        "CWH_ALLOW_ROOT_REMOUNT": env.get("CWH_ALLOW_ROOT_REMOUNT", "1"),
    })
    cmd = [sys.executable, "-u", str(STOCK_BOOT),
           "--evidence", str(args.evidence),
           "--timeout", str(args.timeout),
           "--hold", "--no-gate"]
    if args.skip_build:
        cmd.append("--skip-build")

    if args.dry_run:
        print("env:", {k: v for k, v in env.items()
                       if k.startswith(("NAC_", "PYTHON", "CWH_"))})
        print("cmd:", " ".join(cmd))
        return 0

    print(f"gate holder pid: {gate_pid() or 'UNKNOWN (not under tools/qemu_gate.sh?)'}",
          flush=True)
    running = qemu_pids()
    if running:
        print(f"refusing: qemu-system-arm already running (pids {running})", flush=True)
        return 2

    args.evidence.mkdir(parents=True, exist_ok=True)
    (args.evidence / "harness-argv.txt").write_text(" ".join(cmd) + "\n")
    (args.evidence / "harness-env.txt").write_text(
        "\n".join(f"{k}={v}" for k, v in sorted(env.items())
                  if k.startswith(("NAC_", "PYTHON", "CWH_"))) + "\n")

    console = args.evidence / "console.log"
    console.unlink(missing_ok=True)
    child_log = args.evidence / "stock-boot.log"
    with child_log.open("w") as cl:
        child = subprocess.Popen(cmd, cwd=str(ROOT), env=env,
                                 stdout=cl, stderr=subprocess.STDOUT)
    driver_log_path = args.evidence / "driver.log"
    driver_log = driver_log_path.open("w")

    def emit(line):
        # The BOOT replay runs after the finally block closes driver_log; a
        # closed file here killed run-1 before summary.json was written, so
        # reopen in append mode instead of assuming the handle is live.
        print(line, flush=True)
        if driver_log.closed:
            with driver_log_path.open("a") as fh:
                fh.write(line + "\n")
            return
        driver_log.write(line + "\n")
        driver_log.flush()

    markers = []
    ready = done = found = False
    offset = 0
    pending = ""
    stopped = "not-started"
    probe_out, probe_rc = "", None
    slot = os.environ.get("NAC_QEMU_SLOT") or "unassigned"
    # One QEMU slot (owner directive 2026-11-29): record which one this run
    # held so a parallel window can be attributed. This lane binds no 55xx
    # stream port; NAC_RT_STREAM is recorded only if a display run set it.
    (args.evidence / "slot.txt").write_text(
        f"slot={slot}\nslots={os.environ.get('NAC_QEMU_SLOTS', '1')}\n"
        f"slot_pref={os.environ.get('NAC_QEMU_SLOT_PREF', '0')}\n"
        f"rt_stream={os.environ.get('NAC_RT_STREAM', '')}\n"
        f"rt_smp={os.environ.get('NAC_RT_SMP', '')}\n")
    deadline = time.monotonic() + args.wait

    try:
        while time.monotonic() < deadline:
            offset, data = read_tail(console, offset)
            if data:
                pending += data.decode("utf-8", "replace")
                complete = pending.split("\n")
                pending = complete.pop()          # keep the partial tail
                for guest_line in complete:
                    if not guest_line.strip():
                        continue
                    emit("GUEST " + guest_line)
                    marker = guest_line.rstrip("\r")
                    if marker.startswith("CWH "):
                        markers.append(marker)
                    # Older guest images emitted READY unconditionally.
                    if marker == "CWH READY iface=eth0 guestside=1 radio=absent claim=none prerequisites=1":
                        ready = True
                    if marker == "CWH DONE":
                        done = True
            if done:
                stopped = "cwh-done"
                break
            if child.poll() is not None:
                stopped = f"child-exit-{child.returncode}"
                break
            time.sleep(0.5)
        else:
            stopped = "timeout"

        # Probe the live guest (QEMU is still up thanks to --hold).
        if child.poll() is None:
            probe_cmd = [sys.executable, "-u", str(HARNESS / "host_probe.py"),
                         "--guest", args.guest,
                         "--attempts", str(args.probe_attempts),
                         "--interval", str(args.probe_interval)]
            emit("probe: " + " ".join(probe_cmd))
            try:
                probe = subprocess.run(probe_cmd, capture_output=True, text=True,
                                       timeout=max(90, args.probe_attempts * 45))
                probe_out, probe_rc = probe.stdout + probe.stderr, probe.returncode
            except subprocess.TimeoutExpired as exc:
                probe_out, probe_rc = f"probe timeout: {exc}", 124
            (args.evidence / "probe.txt").write_text(probe_out)
            for line in probe_out.splitlines():
                emit("PROBE " + line)
            for line in probe_out.splitlines():
                if line.startswith("RESULT "):
                    try:
                        found = bool(json.loads(line[len("RESULT "):]).get("found"))
                    except ValueError:
                        pass
        else:
            emit("guest not live at probe time; no probe run")
    finally:
        if child.poll() is None:
            # SIGINT reaches stock_full_boot's try/finally, which terminates
            # QEMU and still writes console.txt/markers.json.
            try:
                child.send_signal(signal.SIGINT)
                child.wait(timeout=150)
            except subprocess.TimeoutExpired:
                child.terminate()
                try:
                    child.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
        driver_log.close()

        # Leave no QEMU behind (the gate rule).
        leftover = qemu_pids()
        if leftover:
            print(f"cleaning up leftover qemu-system-arm pids {leftover}", flush=True)
            for pid in leftover:
                for sig in (signal.SIGTERM, signal.SIGKILL):
                    try:
                        os.kill(int(pid), sig)
                        time.sleep(1)
                    except (OSError, ValueError):
                        break

    for line in child_log.read_text(errors="replace").splitlines():
        emit("BOOT " + line)

    (args.evidence / "guest-cwh.txt").write_text("\n".join(markers) + "\n")
    # Guest-side verdict: the wire evidence host_probe cannot reach (slirp has
    # no UDP forwarding). A capture with sent>0 and rcvd>0 is the shipped stack
    # answering its own mDNS; COUNT sent>0 rcvd=0 means the stack sends and
    # mdnsd stays silent; sent=0 is a silent stack.
    capture = {"present": False, "sent": None, "rcvd": None, "syn": None,
               "line": None, "state": "unknown", "exit_code": None,
               "verdict": "no-capture"}
    in_result = False
    count = None
    for line in markers:
        if line == "CWH CAPTURE_RESULT_BEGIN":
            in_result = True
        elif line == "CWH CAPTURE_RESULT_END":
            in_result = False
        elif in_result and line.startswith("CWH COUNT "):
            count = re.fullmatch(
                r"CWH COUNT sent=([0-9]{1,20}) rcvd=([0-9]{1,20}) syn=([0-9]{1,20})(?: .*)?", line)
        elif line.startswith("CWH CAPTURE_STATUS "):
            status = re.fullmatch(r"CWH CAPTURE_STATUS state=(complete|failed) rc=([0-9]{1,3})", line)
            if status:
                capture["state"], exit_code = status.groups()
                capture["exit_code"] = int(exit_code)
            elif line in ("CWH CAPTURE_STATUS state=not-staged", "CWH CAPTURE_STATUS state=not-finished"):
                capture["state"] = line.partition("=")[2]
    if capture["state"] == "failed":
        capture["verdict"] = "capture-failed"
    elif capture["state"] == "complete" and capture["exit_code"] == 0 and count is not None:
        capture["present"] = True
        capture["line"] = count[0]
        capture["sent"], capture["rcvd"], capture["syn"] = map(int, count.groups())
        if capture["sent"] and capture["rcvd"]:
            capture["verdict"] = "stack-sent-and-mdnsd-answered"
        elif capture["sent"]:
            capture["verdict"] = "stack-sent-mdnsd-silent"
        else:
            capture["verdict"] = "stack-silent"

    summary = {
        "lane": "stock-systemd rt-stock-full.cpio.gz (firmware initramfs + systemd 204)",
        "opt_in": "NAC_FULLOS_CARPLAY_HARNESS=1 (carplay-wireless-harness.service)",
        "gate_holder_pid": gate_pid(),
        "qemu_slot": slot,
        "stopped": stopped,
        "guest_ready": ready,
        "guest_done": done,
        "markers": markers,
        "probe_exit": probe_rc,
        "probe_found": found,
        "capture": capture,
        "qemu_left_behind": qemu_pids(),
        "claims": {
            "code_path_only": True,
            "radio": "absent (no SDIO/Wi-Fi model in QEMU sabrelite)",
            "mfi_iap2": "untested",
            "h264_audio": "untested",
            "real_iphone": "none",
            "vehicle_tested": False,
            "installable": False,
        },
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    (args.evidence / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")

    print(f"\nharness stopped={stopped} ready={ready} done={done} "
          f"capture={capture['verdict']} probe_found={found} "
          f"qemu_left={summary['qemu_left_behind']}", flush=True)
    print(f"evidence: {args.evidence}", flush=True)
    if not done:
        return 2
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
