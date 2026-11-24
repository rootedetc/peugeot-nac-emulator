#!/usr/bin/env python3
"""Run the existing W1 witness with a private diagnostic initrd overlay."""
import argparse
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import tempfile

import prepare_rt

ROOT = Path(__file__).resolve().parents[1]
GUEST = ROOT / "emulator-rt/guest"
BASE = ROOT / "emulator-rt/images/rt.cpio.gz"


def build(directory, source_name="nac_ptrace", shared=False, extra_libs=()):
    zig = ROOT / "tools/zig/zig"
    lib = prepare_rt.FW / "unpacked/rootfs-nand/ubifs-root/lib"
    source = ROOT / "emulator-rt/guest-src" / (source_name + ".c")
    obj = directory / (source_name + ".o")
    binary = directory / (source_name + (".so" if shared else ""))
    subprocess.run([zig, "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
                    "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
                    "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
                    "-Wall", "-Wextra", "-fno-builtin", *(["-fPIC"] if shared else []),
                    "-c", "-o", obj, source], check=True)
    mode = ["-shared", "--hash-style=both"] if shared else [
        "--entry", "_start", "--dynamic-linker", "/lib/ld-linux-armhf.so.3",
        "--image-base", "0x10000"]
    subprocess.run([zig, "ld.lld", "-m", "armelf_linux_eabi", *mode,
                    "--allow-shlib-undefined", "-o", binary, obj, lib / "libc-2.18.so",
                    *([lib / "libdl-2.18.so"] if shared else []), *extra_libs], check=True)
    return binary


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise RuntimeError(f"Expected one launcher anchor: {old!r}")
    return text.replace(old, new)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=("settings", "drive", "carousel"))
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--build-only", type=Path, metavar="DIR")
    args = parser.parse_args()
    if args.build_only:
        args.build_only.mkdir(parents=True, exist_ok=True)
        print(build(args.build_only.resolve()))
        return 0

    evidence = (args.evidence or ROOT / "evidence" / f"sol-{args.target}").resolve()
    real_qemu = (os.environ.get("NAC_QEMU") or shutil.which("qemu-system-arm")
                 or "/opt/homebrew/bin/qemu-system-arm")
    with tempfile.TemporaryDirectory(prefix="nac-ptrace-") as tmp:
        directory = Path(tmp)
        binary = build(directory)
        launcher = (GUEST / "rt-start.sh").read_text()
        launcher = replace_once(launcher, '"$app_path" -platform minimalegl\n',
                                'NAC_PTRACE_STOP_ON_CRASH=1 NAC_PTRACE_MAPS=1 '
                                '/tmp/nac/nac_ptrace "$app_path" -platform minimalegl\n')
        entries = {"rt-start.sh": launcher.encode(), "nac_ptrace": binary.read_bytes()}
        if args.target == "carousel":
            trace = build(directory, "nac_qsf_trace", shared=True)
            dbus = build(directory, "nac_dbus_call", shared=True,
                         extra_libs=(prepare_rt.FW / "unpacked/rootfs-nand/ubifs-root"
                                     / "usr/lib/libdbus-1.so.3",))
            launcher = replace_once(launcher,
                'LD_PRELOAD=/tmp/nac/libNacStreamBridge.so \\\n'
                '            /usr/bin/ovip/HMIInternalApplication/HMIInternalApplication -platform minimalegl \\\n',
                'LD_PRELOAD=/tmp/nac/nac_qsf_trace.so:/tmp/nac/libNacStreamBridge.so \\\n'
                '            NAC_PTRACE_MAPS=1 /tmp/nac/nac_ptrace '
                '/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication -platform minimalegl \\\n')
            launcher = replace_once(launcher, "                    echo NAC_RT_COMBINED_CAROUSEL_READY",
                "                    grep -E 'NAC_SOL_QSF|IInternalApp interface|ISettings interface' "
                "/tmp/nac-combined-hmi.log | tail -50\n"
                "                    for p in $(cat /proc/$hmi_pid/task/$hmi_pid/children); do\n"
                "                        grep -E 'HmiAfwkService|Qt5ServiceFramework' /proc/$p/maps | "
                "sort -u\n"
                "                    done\n"
                "                    echo NAC_RT_COMBINED_CAROUSEL_READY")
            entries["rt-start.sh"] = launcher.encode()
            entries["nac_qsf_trace.so"] = trace.read_bytes()
            entries["libNacDbusCall.so"] = dbus.read_bytes()
            entries["sol-broker-probe.enabled"] = b""
            entries["services.d/16-sol-broker-probe.sh"] = (
                GUEST / "services.d/16-sol-broker-probe.sh").read_bytes()
        initrd = directory / "rt.cpio.gz"
        # Linux initramfs supports a sequence of compressed and raw newc archives.
        with initrd.open("wb") as out, BASE.open("rb") as src:
            shutil.copyfileobj(src, out)
            out.write(b"\0" * (-out.tell() % 4))
            for ino, (name, data) in enumerate(entries.items(), 100000):
                out.write(prepare_rt.record("nac/" + name, data,
                                            mode=stat.S_IFREG | 0o755, inode=ino))
            out.write(prepare_rt.record("TRAILER!!!", mode=0))
        qemu = directory / "qemu"
        qemu.write_text(f"""#!{sys.executable}
import os, sys
args = sys.argv[1:]
if '-initrd' in args:
    i = args.index('-initrd') + 1
    if args[i] == {str(BASE)!r}:
        args[i] = {str(initrd)!r}
os.execvp({real_qemu!r}, [{real_qemu!r}, *args])
""")
        qemu.chmod(0o755)
        env = dict(os.environ, NAC_QEMU=str(qemu), NAC_RT_DLT="0", NAC_RT_HMI_TAIL="0",
                   W1_EVIDENCE=str(evidence))
        env.setdefault("NAC_RT_LOGGER", "1")
        if args.target == "carousel":
            env.update(W1_MODE="combined", W1_TILE="settings", W1_NO_APP="1")
        else:
            env.update(W1_MODE="app", W1_TILE=args.target, W1_DIAG_AT="3", W1_END_AT="14")
        print(f"Waiting for QEMU gate: target={args.target} evidence={evidence}", flush=True)
        with subprocess.Popen(["sh", ROOT / "tools/qemu_gate.sh", sys.executable,
                               ROOT / "tools/w1_app_lab.py"], cwd=ROOT, env=env,
                              start_new_session=True) as child:
            def stop(signum, _frame):
                os.killpg(child.pid, signal.SIGTERM)

            old = {sig: signal.signal(sig, stop) for sig in (signal.SIGTERM, signal.SIGINT)}
            try:
                return child.wait()
            finally:
                for sig, handler in old.items():
                    signal.signal(sig, handler)


if __name__ == "__main__":
    raise SystemExit(main())
