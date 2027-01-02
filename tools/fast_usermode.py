"""Offline preflight and host VM launcher for the experimental Wave 4 lane."""
import argparse
import filecmp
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


UNPACKED = Path("firmware/w4-44.07.33.32/unpacked")
UI_TREE = Path("ui/media/datastore/ui")
WELCOME = Path("HMIApplications/UIFramework/UIFwkApplications/HMIInternalApplication/qml/WelcomeScreen")


def resolve_ui(stock):
    if os.getenv("NAC_FAST_UI"):
        return Path(os.environ["NAC_FAST_UI"]).expanduser().resolve()
    ui = stock.parent.parent / UI_TREE
    # Prepared launcher assets can omit the separate UI extraction.
    # Never substitute a different build or hide a partial local tree.
    if not ui.exists():
        fallback = Path.home() / "Documents/peugeot" / UNPACKED
        try:
            if filecmp.cmp(stock / HMI, fallback / "rootfs-nand/ubifs-root" / HMI,
                           shallow=False):
                return fallback / UI_TREE
        except OSError:
            pass
    return ui


FAST_BASE_FILES = ("kernel", "initrd", "runtime/qemu-arm")


def _fast_base_complete(base: Path) -> bool:
    """True when kernel, initrd and runtime/qemu-arm are non-empty readable files."""
    for rel in FAST_BASE_FILES:
        path = base / rel
        try:
            if not (path.is_file() and path.stat().st_size > 0
                    and os.access(path, os.R_OK)):
                return False
        except OSError:
            return False
    return True


def resolve_fast_base(assets_dir: Path) -> Path:
    """Locate the fast-usermode bundle, in priority order."""
    override = os.getenv("NAC_FAST_USERMODE_DIR")
    if override and override.strip():
        # Explicit overrides always win, even when incomplete: never silently
        # fall back to another directory.
        return Path(override).expanduser().resolve()
    repo = ROOT / "work/fast-usermode"
    if _fast_base_complete(repo):
        return repo.resolve()
    adjacent = Path(assets_dir) / "fast-usermode"
    if _fast_base_complete(adjacent):
        return adjacent.resolve()
    if platform.system() == "Darwin":
        user = Path.home() / "Library/Application Support/psa-nac-emulator/fast-usermode"
    else:
        data_home = os.getenv("XDG_DATA_HOME") or (Path.home() / ".local/share")
        user = Path(data_home) / "psa-nac-emulator/fast-usermode"
    if _fast_base_complete(user):
        return user.resolve()
    # Deterministic fallback so probe error messages name a clear path.
    return repo.resolve()


def probe():
    system = platform.system()
    machine = platform.machine().lower()
    arch = {"arm64": "aarch64", "amd64": "x86_64"}.get(machine, machine)
    accel, available = acceleration(system, arch)
    assets = ROOT if (ROOT / "firmware").is_dir() else Path.home() / "Documents/peugeot"
    assets_root = Path(os.getenv("NAC_ASSETS", assets)).expanduser()
    base = resolve_fast_base(assets_root)
    stock = assets_root / UNPACKED / "rootfs-nand/ubifs-root"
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
    ui = resolve_ui(stock)
    check("stock_ui", (ui / WELCOME).is_dir() and (ui / "HMIResources").is_dir(),
          "Set NAC_FAST_UI to the extracted Wave 4 media/datastore/ui directory", ui)
    missing = [c["name"] for c in checks if not c["ok"]]
    return dict(arch="fast-usermode", ready=not missing, host_os=system,
                host_arch=arch, accel=accel, accel_available=available,
                display_note="Software framebuffer via VNC. No OpenGL/virgl acceleration on macOS HVF.",
                checks=checks, missing=missing, build_hint=HINT)


def _parse_vnc_port(args):
    if getattr(args, "vnc_port", None) is not None:
        port = args.vnc_port
        if not (5900 <= port <= 65535):
            raise ValueError(f"--vnc-port must be 5900-65535 (got {port})")
        return port
    raw = os.getenv("NAC_FAST_VNC") or os.getenv("NAC_NATIVE_VNC") or ""
    raw = raw.strip()
    if not raw:
        return None
    if not raw.startswith("127.0.0.1:"):
        raise ValueError(f"VNC override must be loopback 127.0.0.1:<port> (got {raw})")
    port_str = raw.split(":", 1)[1]
    if not port_str.isdigit() or (len(port_str) > 1 and port_str.startswith("0")):
        raise ValueError(f"VNC port is malformed: {raw}")
    port = int(port_str)
    if not (5900 <= port <= 65535):
        raise ValueError(f"VNC port must be 5900-65535 (got {port})")
    return port


def _find_keymap_dir(qemu_path):
    qemu_dir = Path(qemu_path).resolve().parent
    candidates = [
        qemu_dir / "share/qemu",
        qemu_dir.parent / "share/qemu",
        Path("/opt/homebrew/share/qemu"),
        Path("/usr/local/share/qemu"),
        Path("/usr/share/qemu"),
    ]
    for cand in candidates:
        if (cand / "keymaps/en-us").is_file():
            return str(cand)
    return None


def command(report, args):
    paths = {c["name"]: c["path"] for c in report["checks"]}
    arm = report["host_arch"] == "aarch64"
    console = "ttyAMA0" if arm else "ttyS0"
    cmd = [paths["host_qemu"], "-snapshot", "-machine", "virt" if arm else "q35",
           "-accel", report["accel"], "-cpu", "host", "-m", args.mem,
           "-nic", "none", "-kernel", paths["kernel"], "-initrd", paths["initrd"],
           "-append", f"vt.global_cursor_default=0 console={console} rdinit=/init -- /runtime/qemu-arm -L /stock /stock/{HMI}",
           "-serial", "stdio", "-monitor", "none", "-vga", "none",
           "-device", "virtio-gpu-pci,xres=1920,yres=720", "-display", "none"]
    vnc_port = _parse_vnc_port(args)
    if vnc_port is not None:
        cmd += ["-vnc", f"127.0.0.1:{vnc_port - 5900}"]
        km_dir = _find_keymap_dir(paths["host_qemu"])
        if km_dir:
            cmd += ["-L", km_dir]
    elif not args.headless:
        cmd += ["-vnc", "127.0.0.1:0"]
    if report["accel"] == "hvf":
        cmd += ["-audiodev", "coreaudio,id=sound", "-device", "virtio-sound-pci,audiodev=sound"]
    for tag, directory in (("stock", paths["stock_rootfs"]),
                           ("runtime", str(Path(paths["qemu_arm"]).parent)),
                           ("ui", paths["stock_ui"])):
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
    run.add_argument("--vnc-port", type=int, default=None)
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
    try:
        cmd = command(report, args)
    except ValueError as exc:
        print(f"fast-usermode: {exc}", file=sys.stderr)
        return 2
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
