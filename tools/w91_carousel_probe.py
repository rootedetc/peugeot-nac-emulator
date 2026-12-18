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

sys.path.insert(0, str(Path(__file__).resolve().parent))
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


def center_bright_pixels(png_path: Path, threshold: int = 40) -> int:
    with Image.open(png_path) as im:
        c = im.convert("RGB").crop((460, 60, 1460, 660))
        return sum(1 for r, g, b in c.getdata() if r > threshold or g > threshold or b > threshold)


def has_six_carousel_tiles(png_path: Path) -> bool:
    with Image.open(png_path) as im:
        if im.size != (1920, 720):
            return False
        return all(
            max(im.crop((x - 115, y - 106, x + 115, y + 106)).getextrema()[0]) > 140
            for x in (565, 1355)
            for y in (120, 360, 600)
        )


def is_foreground_frame(
    frame_path: Path,
    before_loading_path: Path,
    carousel_path: Path,
    *,
    min_diff_before: int = 25000,
    min_diff_carousel: int = 20000,
    min_center_bright: int = 15000,
) -> tuple[bool, dict]:
    diff_before = diff_pixels(before_loading_path, frame_path)
    diff_carousel = diff_pixels(carousel_path, frame_path)
    bright = center_bright_pixels(frame_path)
    six_tiles = has_six_carousel_tiles(frame_path)
    ok = (
        not six_tiles
        and diff_before >= min_diff_before
        and diff_carousel >= min_diff_carousel
        and bright >= min_center_bright
    )
    return ok, {
        "six_tiles": six_tiles,
        "diff_vs_before": diff_before,
        "diff_vs_carousel": diff_carousel,
        "center_bright": bright,
    }


def poll_for_carousel(
    qmp: Qmp,
    out_png: Path,
    *,
    timeout_s: float = 25.0,
    interval_s: float = 0.5,
) -> tuple[bool, float]:
    t0 = time.monotonic()
    while True:
        time.sleep(interval_s)
        capture_png(qmp, out_png)
        if has_six_carousel_tiles(out_png):
            return True, round(time.monotonic() - t0, 2)
        if time.monotonic() - t0 >= timeout_s:
            return False, round(time.monotonic() - t0, 2)


def poll_for_foreground(
    qmp: Qmp,
    out_png: Path,
    before_loading_path: Path,
    carousel_path: Path,
    *,
    timeout_s: float = 60.0,
    interval_s: float = 2.0,
    stable_diff_max: int = 5000,
) -> dict:
    t0 = time.monotonic()
    prev_png = out_png.with_name(out_png.stem + ".prev.png")
    have_prev = False
    settled = False
    last_metrics: dict = {}
    polls = 0
    try:
        while True:
            time.sleep(interval_s)
            polls += 1
            capture_png(qmp, out_png)
            is_fg, metrics = is_foreground_frame(out_png, before_loading_path, carousel_path)
            diff_prev = diff_pixels(prev_png, out_png) if have_prev else -1
            metrics["diff_vs_prev"] = diff_prev
            metrics["poll"] = polls
            metrics["elapsed_s"] = round(time.monotonic() - t0, 2)
            last_metrics = metrics
            if is_fg and have_prev and 0 <= diff_prev <= stable_diff_max:
                settled = True
                break
            out_png.replace(prev_png)
            have_prev = True
            if time.monotonic() - t0 >= timeout_s:
                # Restore the last captured frame to out_png
                prev_png.replace(out_png)
                have_prev = False
                break
    finally:
        prev_png.unlink(missing_ok=True)
    return {"settled": settled, **last_metrics}


def count_trace_events(trace_path: Path, seq: int) -> dict:
    text = trace_path.read_text(errors="replace") if trace_path.exists() else ""
    return {
        "begin_seq": f"begin seq={seq}" in text,
        "carousel_show_calls": text.count("carousel event=show_call"),
        "carousel_return_paths": text.count("carousel event=return_path"),
    }


def tap_point(qmp: Qmp, x: int, y: int) -> None:
    for events in build_click(x, y, 1920, 720):
        rep = qmp.send(events)
        if "error" in rep:
            raise RuntimeError(f"QMP tap failed: {rep}")
        time.sleep(0.1)


UNIFIED_7OVERLAY_ENV = {
    "NAC_NATIVE_VUC_SYNC": "1",
    "NAC_STOCK_VUC_PERSIST": "1",
    "NAC_STOCK_GAL_SHIM": "1",
    "NAC_STOCK_GALCORE_STUB": "1",
    "NAC_STOCK_LVDS": "1",
    "NAC_STOCK_INPUT": "1",
    "NAC_STOCK_MT_TOUCH": "1",
    "NAC_STOCK_HOME_PLUGIN": "1",
    "NAC_STOCK_HOME_TRACE": "1",
    "NAC_STOCK_AUDIO_NULL": "1",
}


def build_probe_env(base_env, sock: Path, trace: Path, trig: Path, persist: Path) -> dict[str, str]:
    env = build_spawn_env(base_env, sock)
    for k, v in UNIFIED_7OVERLAY_ENV.items():
        env.setdefault(k, v)
    qemu_bin = env.get("NAC_VUC_QEMU") or "/tmp/w91-qemu-vuc-key/bin/qemu-system-arm"
    env["NAC_VUC_QEMU"] = qemu_bin
    env["NAC_QEMU"] = qemu_bin
    env["NAC_HOME_PLUGIN_OUT"] = str(trace)
    env["NAC_VUC_HOME_TRIGGER_PATH"] = str(trig)
    env["NAC_VUC_PERSIST_DIR"] = str(persist)
    return env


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

        env = build_probe_env(os.environ, sock, trace, trig, persist)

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
                deadline = t0 + 320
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
                carousel_ok, carousel_wait_s = poll_for_carousel(qmp, p_carousel, timeout_s=25.0, interval_s=0.5)
                diff1 = diff_pixels(p_before, p_carousel)
                result["steps"].append({
                    "name": "after_home_1",
                    "png": p_carousel.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    "wait_s": carousel_wait_s,
                    "six_tiles_heuristic": carousel_ok,
                    "diff_vs_before": diff1,
                    "trace": count_trace_events(trace, 1),
                })

                hmi_apps = env.get("NAC_STOCK_HMI_APPS") == "1"
                first_label, first_xy = (
                    ("settings_gear", [1810, 142])
                    if hmi_apps
                    else ("notification_panel", [110, 142])
                )

                # Tap first target via real QMP usb-tablet and poll up to 45s
                # until a foreground stock UI settles.
                p_fg = out / ("02-settings-app.png" if hmi_apps else "03-after-tile-foreground.png")
                tap_point(qmp, first_xy[0], first_xy[1])
                fg_info = poll_for_foreground(
                    qmp,
                    p_fg,
                    p_before,
                    p_carousel,
                    timeout_s=45.0,
                    interval_s=2.0,
                )
                result["steps"].append({
                    "name": "after_tile_foreground",
                    "tap_label": first_label,
                    "tap_xy": first_xy,
                    "png": p_fg.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    **fg_info,
                })

                # Fire on-demand hardware ECSPI1 VUC HOME #2 to return to the 6-tile carousel
                trigger_vuc_home(trig, 2)
                result["steps"].append({"name": "trigger_home_2", "t_s": round(time.monotonic() - t0, 2)})

                p_ret = out / ("03-carousel-seq2.png" if hmi_apps else "04-after-home-return-carousel.png")
                ret_ok, ret_wait_s = poll_for_carousel(qmp, p_ret, timeout_s=25.0, interval_s=0.5)
                diff3 = diff_pixels(p_fg, p_ret)
                diff3_vs_car = diff_pixels(p_carousel, p_ret)
                result["steps"].append({
                    "name": "after_home_return",
                    "png": p_ret.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    "wait_s": ret_wait_s,
                    "six_tiles_heuristic": ret_ok,
                    "diff_vs_foreground": diff3,
                    "diff_vs_carousel": diff3_vs_car,
                    "trace": count_trace_events(trace, 2),
                })

                # If returned to the 6-tile carousel, test tapping a second tile
                if ret_ok:
                    p_tile2 = out / ("04-climate-or-media-app.png" if hmi_apps else "05-after-second-tile.png")
                    tile2_label = None
                    tile2_xy = None
                    tile2_dismissed = False
                    for label, tx, ty in (
                        ("climate", 565, 600),
                        ("music", 565, 120),
                        ("applications", 1355, 360),
                    ):
                        tap_point(qmp, tx, ty)
                        time.sleep(3.0)
                        capture_png(qmp, p_tile2)
                        tile2_label = label
                        tile2_xy = [tx, ty]
                        if not has_six_carousel_tiles(p_tile2) or diff_pixels(p_ret, p_tile2) > 5000:
                            tile2_dismissed = True
                            break
                    tile2_info = poll_for_foreground(
                        qmp,
                        p_tile2,
                        p_before,
                        p_ret,
                        timeout_s=45.0 if tile2_dismissed else 6.0,
                        interval_s=2.0,
                    )
                    result["steps"].append({
                        "name": "after_second_tile",
                        "tap_label": tile2_label,
                        "tap_xy": tile2_xy,
                        "dismissed_carousel": tile2_dismissed,
                        "png": p_tile2.name,
                        "t_s": round(time.monotonic() - t0, 2),
                        **tile2_info,
                    })

                    if hmi_apps:
                        trigger_vuc_home(trig, 3)
                        result["steps"].append({"name": "trigger_home_3", "t_s": round(time.monotonic() - t0, 2)})
                        p_ret3 = out / "05-carousel-seq3.png"
                        ret3_ok, ret3_wait_s = poll_for_carousel(qmp, p_ret3, timeout_s=25.0, interval_s=0.5)
                        result["steps"].append({
                            "name": "after_home_return_3",
                            "png": p_ret3.name,
                            "t_s": round(time.monotonic() - t0, 2),
                            "wait_s": ret3_wait_s,
                            "six_tiles_heuristic": ret3_ok,
                            "diff_vs_second_tile": diff_pixels(p_tile2, p_ret3),
                            "diff_vs_carousel": diff_pixels(p_carousel, p_ret3),
                            "trace": count_trace_events(trace, 3),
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
