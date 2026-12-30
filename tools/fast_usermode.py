"""Offline preflight and host VM launcher for the experimental Wave 4 lane."""
import argparse
import json
import os
from pathlib import Path
import platform
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
HMI = "usr/bin/ovip/HMIInternalApplication/HMIInternalApplication"
HINT = "./tools/build_fast_usermode.sh"


def acceleration(system, arch):
    if system == "Darwin" and arch == "aarch64":
        try:
            supported = subprocess.check_output(
                ["sysctl", "-n", "kern.hv_support"], text=True,
                stderr=subprocess.DEVNULL).strip() == "1"
        except (OSError, subprocess.CalledProcessError):
            supported = False
        return "hvf", supported
    if system == "Linux" and arch in ("aarch64", "x86_64"):
        return "kvm", os.access("/dev/kvm", os.R_OK | os.W_OK)
    return "none", False


def probe():
    system = platform.system()
    machine = platform.machine().lower()
    arch = {"arm64": "aarch64", "amd64": "x86_64"}.get(machine, machine)
    accel, available = acceleration(system, arch)
    base = Path(os.getenv("NAC_FAST_USERMODE_DIR", ROOT / "work/fast-usermode")).resolve()
    assets = ROOT if (ROOT / "firmware").is_dir() else Path.home() / "Documents/peugeot"
    stock = Path(os.getenv("NAC_ASSETS", assets)) / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
    stock = Path(os.getenv("NAC_FAST_ROOTFS", stock)).resolve()
    binary = os.getenv("NAC_FAST_QEMU", "qemu-system-" + arch)
    qemu = shutil.which(binary)
    checks = []

    def check(name, ok, detail, path=""):
        checks.append(dict(name=name, ok=bool(ok), detail=detail, path=str(path)))

    check("acceleration", available, f"{system}/{machine} requires Apple Silicon HVF or Linux KVM",
          "/dev/kvm" if accel == "kvm" else "")
    check("host_qemu", qemu, "Executable host system emulator", qemu or binary)
    for name, path, detail in (
        ("kernel", base / "kernel", "External Linux 6.6 Image or bzImage"),
        ("initrd", base / "initrd", "Host Linux initramfs with NAC harness"),
        ("qemu_arm", base / "runtime/qemu-arm", "Patched static Linux ARM user emulator"),
        ("stock_hmi", stock / HMI, "Wave 4 44.07.33.32 HMI"),
    ):
        try:
            ok = path.is_file() and path.stat().st_size > 0 and os.access(path, os.R_OK)
        except OSError:
            ok = False
        check(name, ok, detail, path)
    check("stock_rootfs", stock.is_dir(), "Read-only Wave 4 root", stock)
    missing = [c["name"] for c in checks if not c["ok"]]
    return dict(arch="fast-usermode", ready=not missing, host_os=system,
                host_arch=arch, accel=accel, accel_available=available,
                display_note="Software framebuffer via VNC. No OpenGL/virgl acceleration on macOS HVF.",
                checks=checks, missing=missing, build_hint=HINT)


def command(report, args):
    paths = {c["name"]: c["path"] for c in report["checks"]}
    arm = report["host_arch"] == "aarch64"
    console = "ttyAMA0" if arm else "ttyS0"
    cmd = [paths["host_qemu"], "-machine", "virt" if arm else "q35",
           "-accel", report["accel"], "-cpu", "host", "-m", args.mem,
           "-nic", "none", "-kernel", paths["kernel"], "-initrd", paths["initrd"],
           "-append", f"console={console} rdinit=/init -- /runtime/qemu-arm -L /stock /stock/{HMI}",
           "-serial", "stdio", "-monitor", "none", "-vga", "none",
           "-device", "virtio-gpu-pci,xres=1920,yres=720", "-display", "none"]
    if not args.headless:
        cmd += ["-vnc", "127.0.0.1:0"]
    if report["accel"] == "hvf":
        cmd += ["-audiodev", "coreaudio,id=sound", "-device", "virtio-sound-pci,audiodev=sound"]
    for tag, directory in (("stock", paths["stock_rootfs"]),
                           ("runtime", str(Path(paths["qemu_arm"]).parent))):
        escaped = directory.replace(",", ",,")
        cmd += ["-virtfs", f"local,path={escaped},mount_tag={tag},security_model=none,readonly=on"]
    return cmd


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--json", action="store_true")
    run = parser.add_subparsers(dest="action").add_parser("run", allow_abbrev=False)
    run.add_argument("--dry-run", action="store_true")
    run.add_argument("--headless", action="store_true")
    run.add_argument("--mem", default="2G")
    args = parser.parse_args()
    if args.probe == bool(args.action) or (args.json and not args.probe):
        parser.error("choose --probe [--json] or run [options]")
    report = probe()
    if args.json:
        print(json.dumps(report))
        return 0
    if args.probe or not report["ready"]:
        stream = sys.stdout if args.probe else sys.stderr
        print("fast-usermode:", "ready" if report["ready"] else "missing prerequisites", file=stream)
        for c in report["checks"]:
            if args.probe or not c["ok"]:
                print("OK" if c["ok"] else "MISSING", c["name"], c["detail"], c["path"], file=stream)
        print(report["display_note"], "\nBuild:", HINT, file=stream)
        return 0 if args.probe else 1
    cmd = command(report, args)
    if args.dry_run:
        print(shlex.join(cmd))
        return 0
    try:
        os.execv(cmd[0], cmd)
    except OSError as exc:
        print(exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
