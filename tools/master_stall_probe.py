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

ALTERNATIVES = ("E", "A", "B1", "B2", "C")

TIMING_OBSERVERS = (
    "/tmp/nac/libNacMasterStallTiming.so",
    "/tmp/nac/libNacProfileMockTiming.so",
)
DUMP_OBSERVER = "/tmp/nac/libNacMasterStallDump.so"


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


def observability(directory: Path, *, timing: bool, dump: bool) -> dict:
    """.so files for the initrd and the env/argv knobs that activate them."""
    files, env = {}, {}
    preload = []
    if timing:
        files["libNacMasterStallTiming.so"] = zig_cc(
            directory,
            (EMU / "guest-src" / "nac_master_stall_timing.c").read_text(),
            "nac_master_stall_timing", shared=True).read_bytes()
        files["libNacProfileMockTiming.so"] = zig_cc(
            directory,
            (EMU / "guest-src" / "nac_profile_mock_timing.c").read_text(),
            "nac_profile_mock_timing", shared=True).read_bytes()
        preload = list(TIMING_OBSERVERS)
    if dump:
        files["libNacMasterStallDump.so"] = zig_cc(
            directory,
            (EMU / "guest-src" / "nac_master_stall_dump.c").read_text(),
            "nac_master_stall_dump", shared=True).read_bytes()
        preload.append(DUMP_OBSERVER)
        env["NAC_MASTER_DUMP_ON_STALL"] = "1"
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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--alternative", default="E", choices=ALTERNATIVES)
    ap.add_argument("--evidence", type=Path, default=None)
    ap.add_argument("--timeout", type=float, default=900.0,
                    help="seconds before this probe stops the boot (default 900)")
    args = ap.parse_args(argv)

    alt = args.alternative
    evidence = args.evidence or (ROOT / "evidence" / "master-stall-2026-11-29"
                                 / ("probe-" + alt.lower()))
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
        if alt != "E":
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
        run_dir = tmpdir / "run"
        # qemu_rt3.py creates the run directory itself and its console file
        # with mode "xb" (never clobber a previous run): pre-creating either
        # aborts the lane before QEMU starts (probe-a, 2026-11-29).
        if run_dir.exists():
            raise SystemExit(f"probe: {run_dir} already exists; refusing to reuse a run dir")
        print(f"master-stall-probe alternative={alt} evidence={evidence}", flush=True)
        started = time.monotonic()
        with console.open("wb") as log:
            child = subprocess.Popen(
                [sys.executable, str(ROOT / "tools/qemu_rt3.py"),
                 "--console-commands", "--run-dir", str(run_dir)],
                cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=log,
                stderr=subprocess.STDOUT, start_new_session=True)
            text = ""
            try:
                while time.monotonic() - started < args.timeout:
                    if child.poll() is not None:
                        break
                    try:
                        text = console.read_text(errors="replace")
                    except OSError:
                        text = ""
                    if re.search(r"NAC_MASTER_START_FAILED|NAC_MASTER_WAIT owned=1"
                                 r"|NAC_MASTER_STALL_POINT", text):
                        break
                    time.sleep(3)
            finally:
                _stop(child)
        _finish(console, evidence, alt, text)
    return 0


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


def _finish(console: Path, evidence: Path, alt: str, text: str = "") -> None:
    if console.exists():
        text = console.read_text(errors="replace")
    waits = re.findall(r"NAC_MASTER_WAIT owned=(\d) wait=(\d+)s attempt=(\d)", text)
    report = {
        "alternative": alt,
        "master_wait": [{"owned": int(o), "wait_s": int(w), "attempt": int(a)}
                        for o, w, a in waits],
        "master_owned_attempt1": (waits[0][0] == "1") if waits else None,
        "stall_point": (re.findall(r"NAC_MASTER_STALL_POINT .*", text) or [None])[-1],
        "post_requestname": "method=onRequestApplicationDetails" in text,
        "dump_markers": (re.findall(r"MS_DUMP_BEGIN|MS_DUMP_END", text)),
        "tasks": re.findall(
            r"MS_DUMP_BEGIN pid=\d+ sig=\d+ n=\d+ pc=0x[0-9a-f]+ lr=0x[0-9a-f]+"
            r" sp=0x[0-9a-f]+|MS_DUMP_WCHAN .*", text),
        "vehicle_tested": False,
        "installable": False,
        "finished": time.strftime("%Y-%m-%dT%H:%M:%S"),
    }
    (evidence / "probe.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
