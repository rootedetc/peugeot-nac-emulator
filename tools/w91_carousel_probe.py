#!/usr/bin/env python3
"""Slot 1 unified 7-overlay on-demand ECSPI1 VUC HOME + carousel + tile tap probe."""
import hashlib
import json
import os
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "tools"))
from PIL import Image, ImageChops
from native_p0_witness import (
    Qmp,
    build_click,
    build_spawn_env,
    inspect_rootfs_drive,
    qemu_descendants,
    verify_run_cleanup,
)
from native_vuc_rtp import trigger_vuc_home


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def diff_pixels(p1: Path, p2: Path) -> int:
    with Image.open(p1) as i1, Image.open(p2) as i2:
        if i1.size != i2.size:
            return -1
        d = ImageChops.difference(i1.convert("RGB"), i2.convert("RGB"))
        # count non-zero pixels
        return sum(1 for px in d.getdata() if px != (0, 0, 0))


def capture_png(qmp: Qmp, out_png: Path) -> tuple[int, int]:
    ppm = out_png.with_suffix(".ppm")
    rep = qmp.screendump(ppm)
    if "error" in rep:
        raise RuntimeError(f"screendump error: {rep}")
    with Image.open(ppm) as im:
        im.save(out_png, compress_level=1)
        size = im.size
    ppm.unlink(missing_ok=True)
    return size


def has_six_carousel_tiles(png_path: Path) -> bool:
    with Image.open(png_path) as im:
        if im.size != (1920, 720):
            return False
        return all(
            max(im.crop((x - 115, y - 106, x + 115, y + 106)).getextrema()[0]) > 140
            for x in (565, 1355)
            for y in (120, 360, 600)
        )


def main():
    if (os.getenv("NAC_QEMU_GATE_HELD"), os.getenv("NAC_QEMU_SLOT")) != ("1", "1"):
        raise SystemExit("Slot 1 gate required")
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    root = Path(os.environ["NAC_ASSETS"]) / "firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img"
    trace = out / "home-trace.local"
    console = out / "console.log"
    result = {
        "before": sha256(root),
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
        "steps": [],
    }
    with tempfile.TemporaryDirectory(dir="/tmp", prefix="w91-slot1-") as tmp:
        tmp_p = Path(tmp)
        sock = tmp_p / "monitor"
        trig = tmp_p / "vuc-home.trigger"
        persist = tmp_p / "vuc-persist"
        persist.mkdir()

        env = build_spawn_env(os.environ, sock)
        env["NAC_HOME_PLUGIN_OUT"] = str(trace)
        env["NAC_VUC_HOME_TRIGGER_PATH"] = str(trig)
        env["NAC_VUC_PERSIST_DIR"] = str(persist)
        env["NAC_VUC_QEMU"] = "/tmp/w91-qemu-vuc-key/bin/qemu-system-arm"

        with console.open("wb") as log:
            proc = subprocess.Popen(
                ["sh", "run-native-qemu.sh", "--stock-os"],
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
            try:
                t0 = time.monotonic()
                deadline = t0 + 260
                ready_reason = None
                while proc.poll() is None and time.monotonic() < deadline:
                    ctext = console.read_text(errors="replace") if console.exists() else ""
                    ttext = trace.read_text(errors="replace") if trace.exists() else ""
                    if (
                        "NAC_WHD_CAROUSEL icons=27" in ctext
                        and "LcAppMger_UserOn" in ctext
                        and "carousel event=runup" in ttext
                        and "NAC_FULLOS_REPORT_DONE" in ctext
                    ):
                        ready_reason = "whd+useron+runup+report_done"
                        break
                    time.sleep(0.5)
                if not ready_reason:
                    raise RuntimeError("Timed out waiting for readiness")
                result["ready_at_s"] = round(time.monotonic() - t0, 2)
                result["ready_reason"] = ready_reason

                # Give UIFwkMasterProcess a short settle so all 6 rows finish registering
                time.sleep(5.0)

                (pid, argv), = qemu_descendants(proc.pid)
                result["pid"] = pid
                result["drive"] = inspect_rootfs_drive(argv, root)
                if not result["drive"]["verified"]:
                    raise RuntimeError("Snapshot identity not verified")

                qmp = Qmp(sock)
                p_before = out / "01-before-home-trigger.png"
                capture_png(qmp, p_before)
                result["steps"].append({"name": "before_home", "png": p_before.name, "t_s": round(time.monotonic() - t0, 2)})

                # Fire on-demand hardware ECSPI1 VUC HOME #1
                trigger_vuc_home(trig, 1)
                result["steps"].append({"name": "trigger_home_1", "t_s": round(time.monotonic() - t0, 2)})

                p_carousel = out / "02-after-home-carousel.png"
                carousel_ok = False
                for i in range(25):
                    time.sleep(0.5)
                    capture_png(qmp, p_carousel)
                    if has_six_carousel_tiles(p_carousel):
                        carousel_ok = True
                        break
                diff1 = diff_pixels(p_before, p_carousel)
                result["steps"].append({
                    "name": "after_home_1",
                    "png": p_carousel.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    "six_tiles_heuristic": carousel_ok,
                    "diff_vs_before": diff1,
                })

                # Tap Applications tile (1355, 360) via real QMP usb-tablet;
                # if unchanged, also tap Settings gear (1810, 142).
                p_tap = out / "03-after-tile-tap.png"
                tapped_xy = None
                diff2 = 0
                for tap_x, tap_y in ((1355, 360), (1810, 142)):
                    for events in build_click(tap_x, tap_y, 1920, 720):
                        rep = qmp.send(events)
                        if "error" in rep:
                            raise RuntimeError(f"QMP tap failed: {rep}")
                        time.sleep(0.1)
                    time.sleep(4.0)
                    capture_png(qmp, p_tap)
                    diff2 = diff_pixels(p_carousel, p_tap)
                    tapped_xy = [tap_x, tap_y]
                    if diff2 > 1000:
                        break
                result["steps"].append({
                    "name": "after_tile_tap",
                    "tap_xy": tapped_xy,
                    "png": p_tap.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    "diff_vs_carousel": diff2,
                })

                # Fire on-demand hardware ECSPI1 VUC HOME #2 to return to carousel
                trigger_vuc_home(trig, 2)
                time.sleep(4.0)
                p_ret = out / "04-after-home-return.png"
                capture_png(qmp, p_ret)
                diff3 = diff_pixels(p_tap, p_ret)
                diff3_vs_car = diff_pixels(p_carousel, p_ret)
                result["steps"].append({
                    "name": "after_home_return",
                    "png": p_ret.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    "six_tiles_heuristic": has_six_carousel_tiles(p_ret),
                    "diff_vs_tap": diff3,
                    "diff_vs_carousel": diff3_vs_car,
                })
                qmp.close()
            finally:
                if proc.poll() is None:
                    os.killpg(proc.pid, signal.SIGTERM)
                    try:
                        proc.wait(25)
                    except subprocess.TimeoutExpired:
                        os.killpg(proc.pid, signal.SIGKILL)
                        proc.wait()
                result["after"] = sha256(root)
                result["sha_match"] = result["before"] == result["after"]
                result["cleanup"] = verify_run_cleanup(proc, sock, result if "pid" in result else None)
                (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps(result, indent=2))
                if not result["sha_match"] or not result["cleanup"]["verified_no_descendants"]:
                    raise RuntimeError("Integrity or cleanup failure")


if __name__ == "__main__":
    main()
