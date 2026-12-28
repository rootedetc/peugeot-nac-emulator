#!/usr/bin/env python3
"""Gated Slot-5 witness for the native-stock Phone/Connectivity mocks.

Boots the real stock OS headless with the opt-in connectivity overlay
(NAC_STOCK_CONNECTIVITY_MOCKS=1) and the stock CarPlay service + DIPO PCL seed
(NAC_FULLOS_CARPLAY_UNIT=1, NAC_FULLOS_CARPLAY_S3=1, NAC_FULLOS_CARPLAY_DIPO=1),
then reads only the guest's own console markers:

  * the shipped PhoneApplication / ovip-sys-conn-phone-app.service and the mock
    PhonePlugin_BT provider (TelephonyService aggregate via the real parent);
  * the shipped InternetApplication / ovip-sys-conn-internet-app.service and
    the typed WIFI.MgrService mock (real GetStatus call);
  * the shipped CarPlayApplication / ovip-sys-conn-carplayapplication.service
    and its com.ovip.carplay.CarPlayQtService owner;
  * NAC_FULLOS_FAILED_COUNT (the hardware-only stock units are masked by the
    overlay's documented virtualization boundary; no app unit is masked).

The launcher defaults this lane to the ECSPI1 VUC peer for the stock UserOn
input. NAC_NATIVE_VUC_SYNC=0 remains available for a control run.

Run only through the gate:

  NAC_ASSETS=/path/to/psa-nac-emulation \
  NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 sh tools/qemu_gate.sh \
    python3 tools/native_connectivity_witness.py --out /tmp/nac-conn-witness

The run uses snapshot=on, stops QEMU with QMP quit after the report, verifies
the rootfs SHA-256 before/after and leaves no QEMU process behind. It never
writes firmware or NAND and never claims a vehicle result.
vehicle_tested=false, installable=false, installability_verified=false.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import stock_full_boot as stock  # noqa: E402

IMAGE = ROOT / "emulator-rt/images/rt-stock-full.cpio.gz"
ROOTFS_REL = "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"

PHONE_UNIT = "ovip-sys-conn-phone-app.service"
INTERNET_UNIT = "ovip-sys-conn-internet-app.service"
CARPLAY_UNIT = "ovip-sys-conn-carplayapplication.service"
MOCK_PHONE_UNIT = "nac-mock-phone.service"
MOCK_WIFI_UNIT = "nac-mock-wifi.service"

REQUIRED_NAMES = (
    "com.contiautomotive.PhonePlugin_BT",
    "com.contiautomotive.TelephonyService",
    "com.ovip.hmi.PhoneService",
    "com.contiautomotive.WIFI.MgrService",
    "net.connman",
    "com.ovip.hmi.internet.InternetDataService",
    "com.ovip.carplay.CarPlayQtService",
)
REQUIRED_ACTIVE_UNITS = (
    PHONE_UNIT,
    INTERNET_UNIT,
    CARPLAY_UNIT,
    MOCK_PHONE_UNIT,
    MOCK_WIFI_UNIT,
)
CRASH_RE = re.compile(r"^NAC_FULLOS_CRASH_REPORT file=(\S+)")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def resolve_assets(env=None) -> Path:
    env = os.environ if env is None else env
    value = env.get("NAC_ASSETS")
    if value:
        return Path(value).resolve()
    return ROOT


def analyse(text: str, *, drive_required: bool = False,
            carplay_owner_required: bool = False) -> dict:
    """Pure console parser (used by the witness and offline tests)."""
    names: dict[str, str] = {}
    units: dict[str, dict[str, str]] = {}
    failed: list[str] = []
    failed_count = None
    lines = []
    crashes = []
    carplay_owner = {
        "main_pid": None,
        "owner_pid": None,
        "match": None,
        "mapped": None,
        "iface": None,
    }
    dipo_pcl = {
        "ok": False,
        "app": None,
        "state": None,
        "seed_lines": [],
    }
    device_list_transitions: list[str] = []
    transport_selection: list[str] = []
    markers = {
        "phone_name_owned": False,
        "phone_mode": None,
        "phone_calls": 0,
        "phone_replies": 0,
        "phone_set_activation": False,
        "wifi_name_owned": False,
        "wifi_calls": 0,
        "wifi_replies": 0,
        "wifi_get_status": False,
        "wifi_reown_done": False,
        "connectivity_probe": False,
        "connectivity_telephony_call": False,
        "connectivity_wifi_call": False,
        "connectivity_names": {},
    }
    for raw in text.splitlines():
        s = raw.strip()
        if CRASH_RE.match(s):
            crashes.append(s)
        if s.startswith("NAC_FULLOS_NAME "):
            kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
            if "name" in kv:
                names[kv["name"]] = kv.get("owner", "0")
        elif s.startswith("NAC_FULLOS_UNIT "):
            kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
            if "unit" in kv:
                units[kv["unit"]] = kv
        elif s.startswith("NAC_FULLOS_FAILED "):
            kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
            if "unit" in kv:
                failed.append(kv["unit"])
        elif s.startswith("NAC_FULLOS_FAILED_COUNT "):
            kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
            try:
                failed_count = int(kv.get("n", "?"))
            except ValueError:
                failed_count = None
        elif s.startswith("NAC_PHONE_MOCK_NAME_OWNED "):
            markers["phone_name_owned"] = True
        elif s.startswith("NAC_PHONE_MOCK_MODE "):
            kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
            markers["phone_mode"] = kv.get("mode")
        elif s.startswith("NAC_PHONE_MOCK_CALL "):
            markers["phone_calls"] += 1
        elif s.startswith("NAC_PHONE_MOCK_REPLY "):
            markers["phone_replies"] += 1
        elif s.startswith("NAC_PHONE_MOCK_SET_ACTIVATION "):
            markers["phone_set_activation"] = True
        elif s.startswith("NAC_WIFI_MOCK_NAME_OWNED "):
            markers["wifi_name_owned"] = True
        elif s.startswith("NAC_WIFI_MOCK_CALL "):
            markers["wifi_calls"] += 1
            if "member=GetStatus" in s:
                markers["wifi_get_status"] = True
        elif s.startswith("NAC_WIFI_MOCK_REPLY "):
            markers["wifi_replies"] += 1
        elif s == "NAC_MOCK_WIFI_REOWN=done":
            markers["wifi_reown_done"] = True
        elif s == "NAC_CONNECTIVITY_BEGIN":
            markers["connectivity_probe"] = True
        elif s.startswith("NAC_CONNECTIVITY_TELEPHONY_CALL "):
            markers["connectivity_telephony_call"] = True
        elif s.startswith("NAC_CONNECTIVITY_WIFI_CALL "):
            markers["connectivity_wifi_call"] = True
        elif s.startswith("NAC_CONNECTIVITY_NAME "):
            kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
            if "name" in kv:
                markers["connectivity_names"][kv["name"]] = kv.get("owner", "0")
        elif s.startswith(("CPS3_OWNER ", "NAC_CARPLAY_OWNER ", "CPS3_PID ")):
            kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
            if "main" in kv:
                carplay_owner["main_pid"] = kv["main"]
            if "owner_pid" in kv:
                carplay_owner["owner_pid"] = kv["owner_pid"]
            elif "owner" in kv:
                carplay_owner["owner_pid"] = kv["owner"]
            if "match" in kv:
                carplay_owner["match"] = (kv["match"] == "1")
            elif carplay_owner["main_pid"] and carplay_owner["owner_pid"]:
                carplay_owner["match"] = (
                    carplay_owner["main_pid"] == carplay_owner["owner_pid"]
                    and carplay_owner["owner_pid"] != "0"
                )
            if "mapped" in kv:
                carplay_owner["mapped"] = (kv["mapped"] == "1")
            if "iface" in kv:
                carplay_owner["iface"] = kv["iface"]
        elif s.startswith(("CPS3_DEVICE_LIST ", "NAC_CARPLAY_DEVICE_LIST ")):
            device_list_transitions.append(s)
        elif s.startswith(("CPS3_TRANSPORT ", "NAC_CARPLAY_TRANSPORT ")):
            transport_selection.append(s)
        elif s.startswith(("NAC_CARPLAY_DIPO_", "CPS3_DIPO_")):
            if len(dipo_pcl["seed_lines"]) < 20:
                dipo_pcl["seed_lines"].append(s)
            if s.startswith("NAC_CARPLAY_DIPO_DONE "):
                kv = dict(tok.split("=", 1) for tok in s.split()[1:] if "=" in tok)
                dipo_pcl["app"] = kv.get("app")
                dipo_pcl["state"] = kv.get("state")
        if s.startswith(("NAC_PHONE_MOCK_", "NAC_WIFI_MOCK_", "NAC_MOCK_WIFI",
                         "NAC_MOCK_PHONE", "NAC_CONNECTIVITY_", "CPS3_",
                         "NAC_CARPLAY_DIPO_",
                         "NAC_FULLOS_FAILED", "NAC_FULLOS_NAME",
                         "NAC_FULLOS_UNIT")):
            lines.append(s)

    markers["dipo_readback"] = bool(re.search(
        r"^NAC_CARPLAY_DIPO_DONE ok=1 ", text, re.MULTILINE))
    dipo_pcl["ok"] = markers["dipo_readback"]
    drive = re.search(
        r"^NAC_CONNECTIVITY_DRIVE .* match=([01])\s*$", text, re.MULTILINE)
    markers["drive_owner_match"] = (drive[1] == "1") if drive else None
    problems = []
    if not markers["dipo_readback"]:
        problems.append("CarPlay DIPO fixture did not pass PCL readback")
    if carplay_owner_required and not carplay_owner["match"]:
        problems.append(
            "CarPlayQtService owner PID was not sampled"
            if carplay_owner["match"] is None
            else "CarPlayQtService owner PID did not match the shipped unit")
    if drive_required and not markers["drive_owner_match"]:
        problems.append("DriveService owner PID was not sampled" if drive is None
                        else "DriveService owner PID did not match the shipped unit")
    if "NAC_FULLOS_REPORT_DONE" not in text:
        problems.append("report not finished (NAC_FULLOS_REPORT_DONE missing)")
    if failed_count is None:
        problems.append("NAC_FULLOS_FAILED_COUNT missing")
    elif failed_count != 0 or failed:
        problems.append(f"failed units: count={failed_count} units={failed}")
    for name in REQUIRED_NAMES:
        if name not in names:
            problems.append(f"D-Bus ownership was not sampled: {name}")
        elif names[name] != "1":
            problems.append(f"D-Bus name not owned: {name}={names[name]}")
    for unit in REQUIRED_ACTIVE_UNITS:
        row = units.get(unit, {})
        if row.get("active") != "active":
            problems.append(
                f"unit not active: {unit} active={row.get('active')} "
                f"sub={row.get('sub')}")
    if not markers["phone_name_owned"]:
        problems.append("mock PhonePlugin_BT never owned its name")
    if markers["phone_mode"] != "paired":
        problems.append(f"phone mock mode={markers['phone_mode']!r}, expected paired")
    if markers["phone_calls"] == 0 or markers["phone_replies"] == 0:
        problems.append("mock phone plugin answered no TelephonyService call")
    if not markers["wifi_name_owned"]:
        problems.append("mock WIFI.MgrService never owned its name")
    if markers["wifi_calls"] == 0 or markers["wifi_replies"] == 0:
        problems.append("mock WIFI.MgrService answered no app call")
    if not markers["wifi_get_status"]:
        problems.append("Internet app never issued WIFI.MgrService.GetStatus")
    if not markers["wifi_reown_done"]:
        problems.append("WiFi mock re-own transition did not complete")
    if not markers["connectivity_probe"]:
        problems.append("connectivity probe block absent from report")
    if crashes:
        problems.append(f"stock crash report present: {len(crashes)}")

    carplay_baseline = {
        "carplay_service_owner": names.get("com.ovip.carplay.CarPlayQtService"),
        "owner": carplay_owner,
        "dipo_pcl": dipo_pcl,
        "service_ownership": {
            "com.ovip.hmi.internet.InternetDataService": names.get(
                "com.ovip.hmi.internet.InternetDataService"),
            "com.contiautomotive.WIFI.MgrService": names.get(
                "com.contiautomotive.WIFI.MgrService"),
            "com.contiautomotive.TelephonyService": names.get(
                "com.contiautomotive.TelephonyService"),
            "com.contiautomotive.PhonePlugin_BT": names.get(
                "com.contiautomotive.PhonePlugin_BT"),
            "com.ovip.carplay.CarPlayQtService": names.get(
                "com.ovip.carplay.CarPlayQtService"),
        },
        "device_list_transitions": device_list_transitions,
        "transport_selection": transport_selection,
    }

    return {
        "names": names,
        "units": units,
        "failed_units": failed,
        "failed_count": failed_count,
        "markers": markers,
        "carplay_baseline": carplay_baseline,
        "crashes": crashes,
        "lines": lines[-200:],
        "problems": problems,
        "pass": not problems,
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
    }


def _qmp_command(sock_path: Path, command: dict, timeout=15.0) -> dict:
    conn = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    conn.settimeout(timeout)
    conn.connect(str(sock_path))
    fh = conn.makefile("rwb")
    try:
        fh.readline()  # greeting
        fh.write(b'{"execute":"qmp_capabilities"}\n')
        fh.flush()
        while True:
            msg = json.loads(fh.readline())
            if "return" in msg or "error" in msg:
                break
        fh.write(json.dumps(command).encode() + b"\n")
        fh.flush()
        while True:
            line = fh.readline()
            if not line:
                return {"error": {"desc": "eof"}}
            msg = json.loads(line)
            if "return" in msg or "error" in msg:
                return msg
    finally:
        try:
            fh.close()
        except OSError:
            pass
        conn.close()


def _qmp_quit(sock_path: Path) -> bool:
    try:
        reply = _qmp_command(sock_path, {"execute": "quit"})
        return "error" not in reply
    except OSError:
        return False


def _own_qemu_alive(qmp_path: Path) -> bool:
    marker = str(qmp_path)
    try:
        out = subprocess.run(["ps", "-eo", "pid,args"], capture_output=True,
                             text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return False
    for line in out.stdout.splitlines():
        if "qemu-system-arm" in line and marker in line:
            return True
    return False


def build_base_image(assets: Path, out_dir: Path, env=None) -> subprocess.CompletedProcess:
    build_env = dict(os.environ if env is None else env)
    build_env.update({
        "NAC_ASSETS": str(assets),
        "NAC_FULLOS_CARPLAY_UNIT": "1",
        "NAC_FULLOS_CARPLAY_S3": "1",
        "NAC_FULLOS_CARPLAY_DIPO": "1",
    })
    proc = subprocess.run(
        [sys.executable, str(ROOT / "tools/stock_full_boot.py"),
         "--with-display"],
        cwd=str(ROOT), env=build_env, capture_output=True, text=True,
        timeout=900)
    (out_dir / "build.log").write_text(proc.stdout + proc.stderr)
    return proc


def run_live(out: Path, assets: Path, timeout: int, skip_build: bool,
             hmi_apps: str, carplay_owner_required: bool = False) -> dict:
    if os.environ.get("NAC_QEMU_GATE_HELD") != "1":
        raise SystemExit(
            "native_connectivity_witness: run through tools/qemu_gate.sh "
            "(NAC_QEMU_GATE_HELD=1 is required)")
    rootfs = assets / ROOTFS_REL
    if not rootfs.is_file():
        raise SystemExit(f"native_connectivity_witness: missing {rootfs}")
    before = sha256(rootfs)
    out.mkdir(parents=True, exist_ok=True)
    (out / "rootfs-before.txt").write_text(before + "\n")

    if not skip_build:
        build = build_base_image(assets, out)
        if build.returncode != 0:
            raise SystemExit(
                "native_connectivity_witness: stock_full_boot failed "
                f"(rc={build.returncode}); see {out / 'build.log'}")
    image = IMAGE
    if not image.is_file():
        raise SystemExit(f"native_connectivity_witness: missing {image}; "
                         "rebuild tools/stock_full_boot.py --with-display")

    qmp = out / "qmp.sock"
    try:
        qmp.unlink()
    except OSError:
        pass
    env = dict(os.environ)
    env.update({
        "NAC_ASSETS": str(assets),
        "NAC_STOCK_INITRD": str(image),
        "NAC_STOCK_CONNECTIVITY_MOCKS": "1",
        "NAC_STOCK_VCAR": "1",
        "NAC_STOCK_HMI_APPS": hmi_apps,
        "NAC_STOCK_VUC_PERSIST": "1",
        "NAC_NATIVE_QMP": str(qmp),
        "NAC_RT_STREAM_PARK": "0",
    })
    console = out / "console.log"
    launcher = [str(ROOT / "run-native-qemu.sh"), "--stock-ui", "--headless"]
    (out / "launcher.log").write_text(" ".join(launcher) + "\n")
    with console.open("wb") as log:
        proc = subprocess.Popen(launcher, cwd=str(ROOT), env=env,
                                stdin=subprocess.DEVNULL, stdout=log,
                                stderr=subprocess.STDOUT,
                                start_new_session=True)
        t0 = time.monotonic()
        report_done = False
        try:
            while time.monotonic() - t0 < timeout:
                if proc.poll() is not None:
                    break
                if console.exists():
                    text = console.read_text(errors="replace")
                    if "NAC_FULLOS_REPORT_DONE" in text:
                        report_done = True
                        break
                time.sleep(1.0)
            # Let the report's final lines flush, then stop QEMU through QMP.
            time.sleep(2.0)
            if proc.poll() is None:
                if not _qmp_quit(qmp):
                    try:
                        os.killpg(proc.pid, signal.SIGTERM)
                    except OSError:
                        pass
                try:
                    proc.wait(timeout=45)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except OSError:
                        pass
                    proc.wait(timeout=15)
        finally:
            if proc.poll() is None:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except OSError:
                    pass
                proc.wait(timeout=15)
    after = sha256(rootfs)
    (out / "rootfs-after.txt").write_text(after + "\n")
    text = console.read_text(errors="replace") if console.exists() else ""
    result = analyse(text, drive_required=hmi_apps == "1",
                     carplay_owner_required=carplay_owner_required)
    result.update({
        "report_done": report_done,
        "boot_rc": proc.returncode,
        "rootfs_sha_before": before,
        "rootfs_sha_after": after,
        "rootfs_sha_match": before == after,
        "own_qemu_alive": _own_qemu_alive(qmp),
        "elapsed_s": round(time.monotonic() - t0, 2),
        "gate_slot": os.environ.get("NAC_QEMU_SLOT"),
        "hmi_apps": hmi_apps,
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
    })
    result["pass"] = bool(
        result["pass"] and report_done and result["rootfs_sha_match"]
        and not result["own_qemu_alive"])
    if not result["rootfs_sha_match"]:
        result["problems"].append("rootfs SHA-256 changed during boot")
    if result["own_qemu_alive"]:
        result["problems"].append("QEMU for this run is still alive")
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--timeout", type=int, default=1800)
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument("--hmi-apps", choices=("0", "1"), default="0")
    parser.add_argument("--require-carplay-owner", action="store_true",
                        help="fail if CarPlayQtService owner PID is missing or mismatched")
    parser.add_argument("--from-console", type=Path,
                        help="offline: analyse an existing console log")
    args = parser.parse_args(argv)
    out = args.out.resolve()
    if args.from_console:
        out.mkdir(parents=True, exist_ok=True)
        result = analyse(
            args.from_console.read_text(errors="replace"),
            carplay_owner_required=args.require_carplay_owner,
        )
        (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps(result, indent=2))
        return 0 if result["pass"] else 1
    result = run_live(out, resolve_assets(), args.timeout, args.skip_build,
                      args.hmi_apps,
                      carplay_owner_required=args.require_carplay_owner)
    (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
    compact = {k: result[k] for k in (
        "pass", "failed_count", "problems", "rootfs_sha_match",
        "own_qemu_alive", "elapsed_s", "gate_slot")}
    compact["names"] = result["names"]
    compact["markers"] = result["markers"]
    compact["carplay_baseline"] = result["carplay_baseline"]
    print(json.dumps(compact, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
