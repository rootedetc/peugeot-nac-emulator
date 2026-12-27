"""Prepare DIR once, save DIR from another terminal at HOME, then run DIR repeatedly.

Resume restores RAM. Changes to initrd hooks need a fresh prepare and save.
"""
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
SNAPSHOT = [sys.executable, "tools/native_snapshot.py"]
LIBS = {"NAC_VLOW_STUB": "libNacVLowStub.so",
        "NAC_GYRO_SLEEP": "libNacGyroSleep.so",
        "NAC_ERG_DEFAULTS": "libNacErgDefaults.so"}
KEYS = "gal2d audio_live audio_device nav_map usb_mp3 radio_mock connectivity_mocks gal_layer_alpha mem smp".split()


def overrides(slot):
    assets = ROOT if (ROOT / "firmware").is_dir() else Path.home() / "Documents/peugeot"
    assets = ROOT / (os.getenv("NAC_ASSETS") or assets)
    env = {"NAC_QEMU_SLOTS": "10", "NAC_QEMU_SLOT_PREF": str(slot)}
    for flag, name in LIBS.items():
        for base in (ROOT, assets):
            lib = base / "emulator-rt/guest" / name
            if lib.is_file() and lib.stat().st_size:
                env[flag] = "1"
                break
    return env


def topology_flags(values):
    return [arg for key in KEYS if values.get(key) is not None
            for arg in ("--" + key.replace("_", "-"), str(values[key]))]


def resolve(args, env):
    command = ["./run-native-qemu.sh", "--full", "--light-no-nav",
               "--savevm" if args.action == "prepare" else "--loadvm", str(args.directory)]
    if args.headless:
        command.append("--headless")
    if args.scale:
        command.extend(["--scale", str(args.scale)])
    if args.guest_hook:
        command.extend(["--guest-hook", str(args.guest_hook)])
        if args.action == "run":
            print("Resume restores RAM. New guest hooks require a fresh prepare and save.", file=sys.stderr)
    while True:
        probe = subprocess.run(command + ["--print-config"], cwd=ROOT, env=env,
                               capture_output=True, text=True)
        if not probe.returncode:
            return command, probe.stdout
        if "--light-no-nav" not in command or "cold boot (no snapshots)" not in probe.stderr:
            raise ValueError(probe.stderr.strip() or "launcher config failed")
        print("Launcher restricts --light-no-nav to cold boots. Using --full.", file=sys.stderr)
        command.remove("--light-no-nav")


def capabilities():
    host = platform.system()
    print("Host:", "macOS" if host == "Darwin" else host)
    if host != "Linux":
        print("Optional qemu-arm + bwrap user mode unavailable (Linux only)")
    else:
        for tool in ("qemu-arm", "bwrap"):
            print(tool, shutil.which(tool) or "missing")


def status(directory, config, env):
    line = next((s for s in config.splitlines() if s.startswith("NAC_NATIVE_CONFIG ")), "")
    fields = dict(word.split("=", 1) for word in line.split() if "=" in word)
    fields["gal_layer_alpha"] = env.get("NAC_STOCK_GAL_LAYER_ALPHA") or "0"
    if not fields.keys() >= set(KEYS):
        raise ValueError("Incomplete launcher topology")
    result = subprocess.run(SNAPSHOT + ["inspect", str(directory), "--json"] +
                            topology_flags(fields), cwd=ROOT, env=env, text=True, stdout=subprocess.PIPE)
    report = json.loads(result.stdout)
    disks = report["disks"]
    ready = (not result.returncode and report["compatible"] and report["state"] == "saved"
             and disks["root_saved"] and (fields.get("vuc_persist") != "1" or disks["vuc_saved"])
             and report["saved"].get("qemu_sha256") and report["saved"].get("topology"))
    print(directory, "metadata matches" if ready else "missing, incomplete or incompatible")
    for item in report["warnings"] + report["mismatches"]:
        print(item)
    return 0 if ready else 2


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    for name in ("prepare", "save", "run", "status"):
        sub = actions.add_parser(name)
        sub.add_argument("directory", type=Path)
        if name != "status":
            sub.add_argument("--dry-run", action="store_true")
        if name != "save":
            sub.add_argument("--slot", type=int, choices=range(1, 11), default=1)
            sub.add_argument("--headless", action="store_true")
            sub.add_argument("--scale", type=int)
            sub.add_argument("--guest-hook", type=Path)
    args = parser.parse_args(argv)
    args.directory = args.directory.absolute()
    extra = {}
    try:
        if args.action == "save":
            command = SNAPSHOT + ["save", str(args.directory / "qmp")]
            # mark_saved replaces the manifest. Preserve the boot's actual flags.
            manifest = args.directory / "snapshot.json"
            if manifest.exists():
                saved = json.loads(manifest.read_text())
                command.extend(topology_flags(saved.get("topology") or {}))
                if saved.get("qemu"):
                    command.extend(["--qemu", saved["qemu"]])
        else:
            if args.action == "status":
                capabilities()
            if args.scale is not None and args.scale < 1:
                parser.error("--scale must be positive")
            if args.guest_hook:
                args.guest_hook = args.guest_hook.absolute()
            extra = overrides(args.slot)
            env = dict(os.environ, **extra)
            launcher, config = resolve(args, env)
            if args.action == "status":
                return status(args.directory, config, env)
            command = ["sh", "tools/qemu_gate.sh"] + launcher
        print(shlex.join([f"{k}={v}" for k, v in extra.items()] + command), flush=True)
        if args.dry_run:
            return 0
        return subprocess.run(command, cwd=ROOT, env=dict(os.environ, **extra)).returncode
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"fast_mode: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
