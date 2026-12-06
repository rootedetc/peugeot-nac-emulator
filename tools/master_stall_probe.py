#!/usr/bin/env python3
"""Master-init stall probe (one QEMU boot, opt-in guest evidence).

Root cause probe for the intermittent master stall: on ~half the boots
UIFwkMasterProcess is alive but never owns org.ovip.uifwk. The preserved
master stderr (commit 2f4ec8b, m23 fast vs m24 stalled) shows the identical
D-Bus call sequence up to the master's own registration round; only the fast
boot then continues with `onRequestApplicationDetails`.

The probe wraps the stock master binary (never changes it) with two
LD_PRELOAD observers from emulator-rt/guest-src:

  libNacMasterStallTiming.so  wall-clock ms on every master->D-Bus call and on
                              the profile mock's notifyClient, so the offline
                              diff gains the dimension it was missing.
  libNacMasterStallDump.so    a SIGUSR1 handler in the master itself: every
                              thread of the process dumps pc/lr/sp and its
                              /proc/<tid>/wchan + kernel stack. The guard sends
                              SIGUSR1 one second after the master's own
                              RequestName appears in its log (stalled) or at the
                              attempt-1 verdict (owned).

Alternatives (what to cross-check):

  E  (default)  no observer at all - stock lane, guard markers only.
  A             timing + dump observers (the direct evidence).
  B1            like A, with the structured-clone background work stopped
                (NAC_RT_FAKE_UNITS=0), the lane's other /proc walker.
  B2            like A, start the master after the sidebar stack settled
                (+20 s) so sibling mocks are not mid-initialisation.
  C             like A, with the ProfileManagement stub that delivers a
                notifyClient for the client id it actually registered (the
                stock plugin can drop a notify that races its registerMe).

Nothing is faked: the dump and the timings are read-only observations, and C
only answers the plugin's own registration with the plugin's own client id.

Usage (always inside the QEMU gate):

    sh tools/qemu_gate.sh /usr/bin/python3 tools/master_stall_probe.py \
        --alternative A --evidence evidence/master-stall-2026-11-29/probe-a

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EMU = ROOT / "emulator-rt"
GUEST = EMU / "guest"
BASE = EMU / "images" / "rt.cpio.gz"
ZIG = ROOT / "tools" / "zig" / "zig"
FWROOT = (ROOT / "firmware" / "w4-44.07.33.32" / "unpacked" / "rootfs-nand"
          / "ubifs-root")

sys.path.insert(0, str(ROOT / "tools"))
import prepare_rt  # noqa: E402

ALTERNATIVES = ("E", "A", "B1", "B2", "C", "F")

# hmi-start.sh prints NAC_MASTER_WAIT, then signals SIGUSR1, sleeps 1 s and
# copies the master stderr. Stopping on the verdict line itself killed QEMU
# before the dump block could be flushed (and before the retry evidence, when
# attempt 1 stalled). After a verdict keep polling this long for MS_DUMP_END;
# a dump that never arrives still stops at the grace limit and is reported as
# missing, never as a pass.
DUMP_GRACE_S = 30.0
# After the verdict the probe asks the guest shell to cat the dump file and the
# master log (extra.cmd). Wait this long for the fetch marker; the extra.cmd
# path is the same one qemu_rt3 already paces into the guest.
FETCH_WAIT_S = 45.0
FETCH_COMMAND = ("cat /tmp/nac-master-dump.log 2>/dev/null; "
                 "cat /tmp/nac-hmi-master.log 2>/dev/null; "
                 "echo NAC_DUMP_FETCH_END")

# Only observers that are safe to preload into the REAL master. The profile
# mock timing variant (nac_profile_mock_timing.c) is a whole stub with a
# constructor that owns com.ovip.afw.ProfileManagement and loops forever; as a
# master preload it wedges the guard's own helpers (probe-a1, 2026-12-04:
# "grep: symbol lookup error" / empty NAC_MASTER_PID). It is deliberately not
# part of this list; the master/vehicle timing story only needs the master
# observer below.
TIMING_OBSERVERS = ("/tmp/nac/libNacMasterStallTiming.so",)
DUMP_OBSERVER = "/tmp/nac/libNacMasterStallDump.so"
FAULT_OBSERVER = "/tmp/nac/libNacMasterFault.so"


def zig_cc(directory: Path, source_text: str, name: str, *, shared: bool,
           libs=()) -> Path:
    src = directory / (name + ".c")
    src.write_text(source_text)
    obj = directory / (name + ".o")
    out = directory / (name + (".so" if shared else ""))
    subprocess.run([str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
                    "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
                    "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
                    *(["-fPIC"] if shared else []), "-c", "-o", str(obj),
                    str(src)], check=True)
    mode = (["-shared", "--hash-style=both"] if shared
            else ["--entry", "_start", "--dynamic-linker", "/lib/ld-linux-armhf.so.3",
                  "--image-base", "0x10000"])
    subprocess.run([str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", *mode,
                    "--allow-shlib-undefined", "-o", str(out), str(obj),
                    *[str(p) for p in libs]], check=True)
    return out


def observability(directory: Path, *, timing: bool, dump: bool,
                  fault: bool = False) -> dict:
    """.so files for the initrd and the env/argv knobs that activate them."""
    files, env = {}, {}
    preload = []
    if timing:
        files["libNacMasterStallTiming.so"] = zig_cc(
            directory,
            (EMU / "guest-src" / "nac_master_stall_timing.c").read_text(),
            "nac_master_stall_timing", shared=True).read_bytes()
        preload = list(TIMING_OBSERVERS)
    if fault:
        files["libNacMasterFault.so"] = zig_cc(
            directory,
            (EMU / "guest-src" / "nac_master_fault.c").read_text(),
            "nac_master_fault", shared=True).read_bytes()
        preload.append(FAULT_OBSERVER)
        env["NAC_MASTER_FAULT"] = "1"
        # The one-line fault marker goes to the master's stderr; stream it.
        if "NAC_RT_HMI_TAIL" not in os.environ:
            env["NAC_RT_HMI_TAIL"] = "1"
    if dump:
        files["libNacMasterStallDump.so"] = zig_cc(
            directory,
            (EMU / "guest-src" / "nac_master_stall_dump.c").read_text(),
            "nac_master_stall_dump", shared=True).read_bytes()
        preload.append(DUMP_OBSERVER)
        env["NAC_MASTER_DUMP_ON_STALL"] = "1"
        # A stalled master may be gone before the 60 s verdict (probe-a2:
        # lived=0, dump skipped). Signal early, while it is still alive; the
        # observer is bounded to 3 dumps. A caller-set value wins.
        env.setdefault("NAC_MASTER_DUMP_EARLY_SECS", "1")
        # The dump also goes to /tmp/nac-master-dump.log because the emulated
        # UART drops a multi-line burst (probe-a4: only MS_DUMP_END survived).
        # The probe cats that file after the verdict instead of relying on the
        # master-log tail, so HMI_TAIL stays at the lane default (0).
    if preload:
        # The guard appends this to the master's own LD_PRELOAD only.
        env["NAC_MASTER_PRELOAD"] = ":".join(preload)
    return {"files": files, "env": env}


def patch_launcher(launcher: str, alt: str) -> str:
    """Guest-side insertions that only this probe asks for."""
    if alt == "B2":
        anchor = "    elif [ \"${NAC_MASTER_GUARD:-1}\" = \"1\" ]; then\n"
        if anchor not in launcher:
            raise SystemExit("hmi-start.sh master branch changed; update the patch")
        launcher = launcher.replace(
            anchor,
            anchor + "        echo NAC_MASTER_SETTLE wait=20\n        sleep 20\n", 1)
    return launcher


# Which host port the lane will forward. The gate assigns NAC_QEMU_SLOT=1..3 and
# every 55xx port shifts by 100*(slot-1), i.e. 5555 / 5655 / 5755. The rule now
# lives in one place (tools/qemu_slots.py, fleet port map 2026-11-29) so the
# probe cannot drift from the other lanes; a caller-set NAC_RT_PORT /
# NAC_RT_HMI_PORT / NAC_RT_STREAM_PARK_PORT still wins, and without a slot or an
# explicit port the probe refuses rather than guess (probe-a2, 2026-11-29).
def _slots_module():
    sys.path.insert(0, str(ROOT / "tools"))
    import qemu_slots  # noqa: PLC0415 - lazily, so --help never needs it
    return qemu_slots


def lane_slot() -> int | None:
    raw = os.environ.get("NAC_QEMU_SLOT") or ""
    if raw.isdigit() and 1 <= int(raw) <= 9:
        return int(raw)
    return None


def lane_stream_port() -> int | None:
    for key in ("NAC_RT_STREAM_PARK_PORT", "NAC_RT_PORT", "NAC_RT_HMI_PORT"):
        value = os.environ.get(key)
        if value and value.isdigit() and 0 < int(value) <= 65535:
            return int(value)
    slot = lane_slot()
    if slot is not None:
        return _slots_module().slot_ports(slot)[0]
    return None

LANE_ENV = {
    "NAC_RT_W": "1920", "NAC_RT_H": "720",
    "NAC_RT_COMPOSE": "1", "NAC_RT_STATUSBAR_SHOW": "1",
    "NAC_RT_CAROUSEL_TEST": "1", "NAC_RT_CAROUSEL_KEEP_OPEN": "1",
    "NAC_RT_SUPPRESS_ONOFF": "1", "NAC_RT_PEUGEOT_WELCOME": "1",
    "NAC_RT_TRACE_HMI": "1", "NAC_RT_SCREEN_DEBUG": "1",
    "NAC_RT_DBUS_TRACE": "1", "NAC_RT_AEC_DEBUG": "1",
    "NAC_RT_GROUP_PLUGINS": "internal",
    "NAC_RT_HMI_TAIL": "0", "NAC_RT_DLT": "0",
    "NAC_RT_SEED_RCT": "1",
    # the master drains its registration round through NSM: drive it
    "NAC_RT_NSM_DRIVE": "1",
    # ProfileManagement stub ON (same timing as the observed stall);
    # alternative C reorders its notifyClient against its own registerMe.
    "NAC_RT_PROFILE_MOCK": "1",
}
# Pin the stream port for this boot. With a slot from the gate it is
# 5555+100*(slot-1); a caller-set port wins. Without either, refuse rather than
# guess a port a sibling lane may already hold (probe-a2, 2026-11-29).


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--alternative", default="E", choices=ALTERNATIVES)
    ap.add_argument("--evidence", type=Path, default=None)
    ap.add_argument("--timeout", type=float, default=900.0,
                    help="seconds before this probe stops the boot (default 900)")
    ap.add_argument("--harness-only", action="store_true",
                    help="prove the console handshake and stop as soon as the guest "
                         "entry is confirmed (a short, cheap boot; no verdict expected)")
    args = ap.parse_args(argv)

    alt = args.alternative
    evidence = args.evidence or (ROOT / "evidence" / "master-stall-2026-11-29"
                                 / ("probe-" + alt.lower()))
    # A run's directory is never reused: a re-used path is how a stale
    # console.log from an aborted attempt gets read as this run's evidence.
    if evidence.exists() and any(evidence.iterdir()):
        raise SystemExit(f"probe: evidence dir {evidence} already has files; "
                         f"use a new --evidence path for a new run")
    evidence.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("NAC_RT_SMP", "4")

    env = dict(os.environ)
    for key, value in LANE_ENV.items():
        env.setdefault(key, value)
    if alt == "B1":
        env["NAC_RT_FAKE_UNITS"] = "0"

    with tempfile.TemporaryDirectory(prefix="nac-mstall-") as tmp:
        tmpdir = Path(tmp)
        entries = {}
        if alt == "F":
            obs = observability(tmpdir, timing=False, dump=False, fault=True)
            entries.update(obs["files"])
            env.update(obs["env"])
        elif alt != "E":
            obs = observability(tmpdir, timing=True, dump=True)
            entries.update(obs["files"])
            env.update(obs["env"])
        if alt == "C":
            # ProfileManagement stub: registers the client, then notifies it
            # (AFTER_REG), instead of notifying on a fixed tick from startup.
            source = (EMU / "guest-src" / "nac_profile_mock.c").read_text()
            source = source.replace(
                "        if (have_client && notified == 0 && ticks >= 15) {",
                "        int after_reg = 0;\n"
                "        {\n"
                "            const char *v = getenv(\"NAC_PROFILE_MOCK_AFTER_REG\");\n"
                "            after_reg = (v && v[0] && v[0] != '0') ? 1 : 0;\n"
                "        }\n"
                "        if (have_client && after_reg && notified == 0 && ticks >= 8) {\n"
                "            send_notify(conn, 1, user);\n"
                "            fprintf(stderr, \"NAC_MOCK_PROFILE_NOTIFY op=1 after_reg client=%s\\n\",\n"
                "                    client_id);\n"
                "            notified = 1;\n"
                "        } else if (have_client && after_reg && notified == 1 && ticks >= 30) {\n"
                "            send_notify(conn, 2, user);\n"
                "            fprintf(stderr, \"NAC_MOCK_PROFILE_NOTIFY op=2 after_reg client=%s\\n\",\n"
                "                    client_id);\n"
                "            notified = 2;\n"
                "        } else if (have_client && !after_reg && notified == 0 && ticks >= 15) {", 1)
            if "NAC_PROFILE_MOCK_AFTER_REG" not in source:
                raise SystemExit("profile mock source changed; update the C patch")
            entries["libNacProfileMock.so"] = zig_cc(
                tmpdir, source, "nac_profile_mock_after_reg", shared=True,
                libs=(FWROOT / "usr/lib/libdbus-1.so.3",
                      FWROOT / "lib/libc.so.6")).read_bytes()
            env.setdefault("NAC_PROFILE_MOCK_AFTER_REG", "1")
        launcher = patch_launcher((GUEST / "hmi-start.sh").read_text(), alt)
        entries["hmi-start.sh"] = launcher.encode()

        initrd = tmpdir / "rt.cpio.gz"
        with initrd.open("wb") as out, BASE.open("rb") as src:
            while True:
                chunk = src.read(1 << 20)
                if not chunk:
                    break
                out.write(chunk)
            out.write(b"\0" * (-out.tell() % 4))
            for ino, (name, data) in enumerate(entries.items(), 300000):
                out.write(prepare_rt.record("nac/" + name, data,
                                            mode=stat.S_IFREG | 0o755, inode=ino))
            out.write(prepare_rt.record("TRAILER!!!", mode=0))

        real_qemu = os.environ.get("NAC_QEMU") or "qemu-system-arm"
        wrapper = tmpdir / "qemu"
        wrapper.write_text(
            f"#!{sys.executable}\nimport os, sys\n"
            f"args = sys.argv[1:]\n"
            f"if '-initrd' in args:\n"
            f"    i = args.index('-initrd') + 1\n"
            f"    if args[i] == {str(BASE)!r}:\n"
            f"        args[i] = {str(initrd)!r}\n"
            f"os.execvp({real_qemu!r}, [{real_qemu!r}, *args])\n")
        wrapper.chmod(0o755)
        env["NAC_QEMU"] = str(wrapper)

        console = evidence / "console.log"
        # --run-dir is a PRIVATE scratch directory for this boot (qmp.sock,
        # extra.cmd, console.log, qemu-stderr.log, ...); the readable console
        # of record is the evidence file above.
        # It MUST already exist and MUST NOT contain console.log:
        #  - qemu_rt3.py sets the child QEMU's TMPDIR to this directory, and
        #    QEMU aborts with ENOENT before its own console file is created
        #    when the directory is missing (probe-a2, 2026-11-29);
        #  - qemu_rt3.py opens console.log with "xb" (never clobber), so a
        #    pre-created console.log aborts the lane before QEMU starts
        #    (probe-a, 2026-11-29).
        run_dir = tmpdir / "run"
        if run_dir.exists():
            raise SystemExit(f"probe: {run_dir} already exists; refusing to reuse a run dir")
        run_dir.mkdir()
        print(f"master-stall-probe alternative={alt} evidence={evidence}", flush=True)
        started = time.monotonic()
        port = lane_stream_port()
        if port is None:
            raise SystemExit(
                "probe: no stream port: run under the multi-slot gate "
                "(NAC_QEMU_SLOTS=3 -> NAC_QEMU_SLOT) or set NAC_RT_PORT explicitly")
        env.setdefault("NAC_RT_PORT", str(port))
        errlog = run_dir / "qemu-stderr.log"
        print(f"master-stall-probe slot={lane_slot()} stream_port={port}", flush=True)
        if not port_free(port):
            _finish(console, evidence, alt, "", note=f"port {port} already in use",
                    guest_console=run_dir / "console.log")
            raise SystemExit(f"probe: stream port {port} is already in use by another lane; "
                             f"set NAC_RT_PORT to a free one")
        lane_log = evidence / "lane-stdout.log"
        want_dump = alt not in ("E", "F")
        verdict_at = None
        fetch_at = None
        with lane_log.open("wb") as log:
            child = subprocess.Popen(
                [sys.executable, str(ROOT / "tools/qemu_rt3.py"),
                 "--console-commands", "--run-dir", str(run_dir)],
                cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=log,
                stderr=subprocess.STDOUT, start_new_session=True)
            text = ""
            try:
                while time.monotonic() - started < args.timeout:
                    if child.poll() is not None:
                        # A lane that dies in its first seconds never reached a
                        # guest marker; keep QEMU's own error line as evidence.
                        early = _read_text(run_dir / "console.log") + _read_text(console)
                        if (time.monotonic() - started) < 90 and "NAC_" not in early:
                            _quote_qemu_error(errlog, evidence)
                        break
                    # The console of record is qemu_rt3's own run log (the
                    # evidence file only receives qemu_rt3's startup lines),
                    # then the evidence copy for diagnostics.
                    text = (_read_text(run_dir / "console.log") + _read_text(console)
                            + _read_text(lane_log))
                    # Stop only on a VERDICT. These strings also occur in the
                    # guest's own source/log echoes, so the earlier bare match
                    # cut probe-a3 off ~2 min into a healthy boot.
                    if (args.harness_only and
                            "guest confirmed the entry (NAC_ROOTFS_OK)" in text):
                        print("probe: HARNESS_CONFIRMED guest entry proved by qemu_rt3",
                              flush=True)
                        break
                    if verdict_at is None and re.search(
                            r"NAC_MASTER_WAIT owned=[01] wait=\d+s attempt="
                            r"|NAC_MASTER_START_FAILED attempts=", text):
                        verdict_at = time.monotonic()
                    if verdict_at is not None:
                        # Give the SIGUSR1 dump time to land in its file. The
                        # dump alternatives then fetch the file (and the master
                        # log) through extra.cmd instead of trusting the UART.
                        if (not want_dump or "MS_DUMP_END" in text
                                or time.monotonic() - verdict_at >= DUMP_GRACE_S):
                            if want_dump and fetch_at is None:
                                try:
                                    (run_dir / "extra.cmd").write_text(
                                        FETCH_COMMAND + "\n")
                                except OSError as exc:
                                    print(f"probe: fetch command write failed: {exc}",
                                          flush=True)
                                    break
                                fetch_at = time.monotonic()
                                print("probe: asked the guest for the dump + master log",
                                      flush=True)
                                continue
                            if (not want_dump or "NAC_DUMP_FETCH_END" in text
                                    or (fetch_at is not None
                                        and time.monotonic() - fetch_at >= FETCH_WAIT_S)):
                                break
                    time.sleep(3)
            finally:
                _stop(child)
        lane_text = ""
        try:
            lane_text = lane_log.read_text(errors="replace")
        except OSError:
            pass
        print(f"probe: qemu_rt3 lane output ({len(lane_text)} bytes) -> {lane_log}",
              flush=True)
        for line in lane_text.splitlines()[-12:]:
            print("  lane: " + line, flush=True)
        _finish(console, evidence, alt, text, guest_console=run_dir / "console.log")
    return 0


def port_free(port: int) -> bool:
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("", port))
        return True
    except OSError:
        return False
    finally:
        sock.close()


def _read_text(path: Path) -> str:
    """Console read that tolerates a file that does not exist yet."""
    try:
        return path.read_text(errors="replace")
    except OSError:
        return ""


def _quote_qemu_error(errlog: Path, evidence: Path) -> None:
    """Copy QEMU's own stderr into the evidence dir (an aborted lane has one)."""
    try:
        text = errlog.read_text(errors="replace")
    except OSError:
        return
    if text.strip():
        (evidence / "qemu-stderr.log").write_text(text)


def _stop(child: subprocess.Popen) -> None:
    if child.poll() is not None:
        return
    try:
        os.killpg(child.pid, signal.SIGTERM)
    except OSError:
        child.terminate()
    try:
        child.wait(timeout=120)
    except subprocess.TimeoutExpired:
        os.killpg(child.pid, signal.SIGKILL)
        child.wait()


def _finish(console: Path, evidence: Path, alt: str, text: str = "",
            note: str | None = None, guest_console: Path | None = None) -> None:
    """Write probe.json; keep the guest console as the evidence of record.

    The probe only ever saw qemu_rt3's startup lines on `console`, so a run
    that booted produced no markers in evidence at all (probe-a3/a4). The
    guest console inside the private run dir is copied here when present.
    """
    if guest_console is not None and guest_console.exists():
        try:
            import shutil as _shutil
            _shutil.copyfile(guest_console, evidence / "guest-console.log")
        except OSError:
            pass
    lane = _read_text(evidence / "lane-stdout.log")
    text = _read_text(console) + text + lane
    if guest_console is not None:
        text += _read_text(guest_console)
    waits = re.findall(r"NAC_MASTER_WAIT owned=(\d) wait=(\d+)s attempt=(\d)", text)
    report = {
        "alternative": alt,
        "slot": lane_slot(),
        "stream_port": lane_stream_port(),
        "master_wait": [{"owned": int(o), "wait_s": int(w), "attempt": int(a)}
                        for o, w, a in waits],
        "master_owned_attempt1": (waits[0][0] == "1") if waits else None,
        "stall_point": (re.findall(r"NAC_MASTER_STALL_POINT .*", text) or [None])[-1],
        "post_requestname": "method=onRequestApplicationDetails" in text,
        "requestname_seen": "method=RequestName" in text,
        "dump_markers": (re.findall(r"MS_DUMP_BEGIN|MS_DUMP_END", text)),
        "dump_ready": "NAC_MASTER_DUMP_READY" in text,
        "fetch_done": "NAC_DUMP_FETCH_END" in text,
        "dump_one": re.findall(r"MS_DUMP_ONE .*", text)[-4:],
        "threads": re.findall(r"MS_DUMP_THREAD .*", text)[-40:],
        "maps": re.findall(
            r"NAC_MASTER_MAPS?(?:_(?:BEGIN|END|GONE))? .*", text)[-60:],
        "master_preload": re.findall(r"NAC_MASTER_PRELOAD path=.*", text)[-3:],
        "svc_wait": (re.findall(r"NAC_MASTER_SVC_WAIT .*", text) or [None])[-1],
        "mock_owner": re.findall(
            r"NAC_MASTER_MOCK_(?:OWNER|DEAD|RESTART|RESTART_FAILED) .*", text),
        "crash_lines": re.findall(r"NAC_RT_CRASH(?:_LR)? .*", text),
        "fault_lines": re.findall(r"NAC_MASTER_FAULT .*", text),
        "fault_ready": "NAC_MASTER_FAULT_READY" in text,
        "tasks": re.findall(
            r"MS_DUMP_BEGIN pid=\d+ sig=\d+ n=\d+ pc=0x[0-9a-f]+ lr=0x[0-9a-f]+"
            r" sp=0x[0-9a-f]+|MS_DUMP_WCHAN .*", text),
        "harness_confirmed": ("guest confirmed the entry (NAC_ROOTFS_OK)" in text),
        "qemu_broken_pipe": "[Errno 32] Broken pipe" in text,
        "vehicle_tested": False,
        "installable": False,
        "finished": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    if note:
        report["note"] = note
    dump_lines = re.findall(r"MS_DUMP_[A-Z]+(?: .*)?", text)
    if dump_lines:
        (evidence / "master-dump.log").write_text("\n".join(dump_lines) + "\n")
    (evidence / "probe.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
