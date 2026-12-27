#!/usr/bin/env python3
"""Gated native Radio Presets/List/SOURCES + optional USB Media walk.

Gate-only live tool. Dry-run inspects the plan without QEMU:

    python3 tools/native_radio_media_walk.py --dry-run

    NAC_ASSETS=<populated checkout> NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \\
        sh tools/qemu_gate.sh \\
        python3 tools/native_radio_media_walk.py --out /tmp/nac-radio-media-walk \\
            --usb-mp3 emulator-rt/guest/assets/media-jukebox

The live lane boots run-native-qemu.sh --stock-ui --headless with the radio
mock, opens the shipped six-tile carousel through the counted VUC HOME helpers
from tools/native_all_apps_witness.py and tools/w91_carousel_probe.py, taps
Music, verifies a genuine FM Radio foreground, then taps Presets and List.
RADIO_0013 is a full-screen station list with no SOURCES tab, so the walk
leaves List before tapping SOURCES. USB is tapped only after AUDIO_0009
opens. HOME uses the same counted helpers; a custom HOME loop is not used.

This walk is diagnostic only. Focus candidates guide later taps, but delayed
DLT snapshots cannot establish tap causality. Presets and USB selection lack
verified signals. The walk cannot pass until those limitations are resolved.

Honesty: vehicle_tested=false, installable=false, installability_verified=false.
No host-drawn UI, no fake renders, no firmware/QML/binary edits.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from native_all_apps_witness import (  # noqa: E402
    HONESTY,
    MIN_CENTER_BRIGHT,
    _console_text,
    _ready,
    _stop_launcher,
    build_witness_env,
    carousel_ready_for_tap,
    classify_open_frame,
    counted_home_ok,
    gate_slot,
    parse_failed_count,
    parse_gal2d_stats,
    poll_for_home_return,
    preflight,
    wait_for_dlt_idle,
)
from native_p0_witness import (  # noqa: E402
    Qmp,
    atomic_write_json,
    inspect_rootfs_drive,
    qemu_descendants,
    sha256,
    verify_run_cleanup,
)
from native_vuc_rtp import trigger_vuc_home  # noqa: E402
from w91_carousel_probe import (  # noqa: E402
    ROOT,
    ROOTFS_IMAGE,
    capture_png,
    count_trace_events,
    diff_pixels,
    frame_state,
    has_six_carousel_tiles,
    poll_for_carousel,
    poll_for_foreground,
    read_home_trace,
    tap_point,
    wait_for_registration,
)

MUSIC_XY = (565, 120)
PRESETS_XY = (1001, 671)
LIST_XY = (1265, 671)
SOURCES_XY = (1488, 668)
# AUDIO_0009 SmartGrid (AudioApiLowerLayerOvip::buildListOfSources sets
# radio, bluetooth, usb1, ipod, aux available=true -> 5..7 visible buttons,
# so SmartGrid puts Radio [0], Bluetooth [1], USB [2] in upperRow centered on
# the 1280x720 WHD centre x=[320,1600], dpiPx=1.5x, button width=270,
# spacing=30 -> USB spans [1125,1395] for 5-6 items and [975,1245] for 7).
USB_XY = (1200, 270)
# RADIO_0013 ListScreen: Slot 2 04-radio-list.png selected F.INTER row.
# Delegate click calls RadioApi.closeRadioStationListScreen(). Back arrow is
# not visible on that first list frame; Slot 2 05 later showed it at (376, 43).
LIST_LEAVE_XY = (700, 175)
LIST_BACK_XY = (376, 43)
RADIO_TAPS = (
    ("presets", PRESETS_XY, "03-radio-presets.png"),
    ("list", LIST_XY, "04-radio-list.png"),
    ("sources", SOURCES_XY, "05-radio-sources.png"),
)
STEP_SCREENS = {
    "music": "RADIO_0001SkinLogic.qml",
    "presets": "RADIO_0001SkinLogic.qml",
    "list": "RADIO_0013SkinLogic.qml",
    "leave_list": "RADIO_0001SkinLogic.qml",
    "sources": "AUDIO_0009SkinLogic.qml",
    "usb": "MEDIA_0001SkinLogic.qml",
}
MIN_CHROME_DIFF = 4000
DLT_RE = re.compile(
    r"^NAC_HOME_DLT \w+\s+\d+\s+\d+/\d+/\d+\s+[\d:.]+\s+(\d+)\s+")
RESULT_RE = re.compile(
    r"requestShow\(result=\s*(\w+)\s*\)\] for screen:\s+(\w+\.qml)")
FOCUS_RE = re.compile(
    r"sgnFocusChanged\(context=.*?focus=\s*(TRUE|FALSE)\s*\)\] Found Screen:\s+(\w+\.qml)")
# The console has no synchronized guest clock sample at QMP tap time.
# Later snapshots can still contain previously unseen pre-tap records.
NO_BOUNDARY = "missing_guest_tap_boundary"


def diagnostic_candidate(row: dict, step: str) -> bool:
    """Permit further diagnostic taps without upgrading any verdict."""
    allowed = {NO_BOUNDARY}
    if step == "presets":
        # A tab change may leave the same screen focused without a new show.
        allowed.update({"missing_presets_selection", "missing_dlt_screen_identity",
                        "insufficient_diff_vs_previous"})
    return set(row["reasons"]) <= allowed


def default_usb_mp3(root=None) -> Path | None:
    root = ROOT if root is None else Path(root)
    path = root / "emulator-rt/guest/assets/media-jukebox"
    return path if path.exists() else None


def radio_app_active(console_text: str) -> bool:
    text = console_text or ""
    if "NAC_FULLOS_RADIO_APP prop=ActiveState value=active" in text:
        return True
    return (
        "NAC_FULLOS_RADIO_APP unit=ovip-sys-radio-app.service" in text
        and "ActiveState=active" in text
    )


def radio_app_crashed(console_text: str) -> bool:
    text = console_text or ""
    return (
        "RadioApp" in text
        and ("signal 11" in text or "SEGV" in text or "status=11" in text)
        and "Exception: Occurred" in text
    )


def fm_preset_seeded(console_text: str) -> bool:
    text = console_text or ""
    return "NAC_MOCK_RADIO_PRESETS" in text and "F.INTER" in text and "87800" in text


def classify_radio_open(frame_path: Path, pretap_path: Path, carousel_path: Path,
                        console_text: str, *, before=None) -> dict:
    info = classify_open_frame(frame_path, pretap_path, carousel_path)
    reasons = list(info.get("reasons") or [])
    if not fm_preset_seeded(console_text):
        reasons.append("missing_fm_preset_seed")
    if not radio_app_active(console_text):
        reasons.append("radio_app_not_active")
    if radio_app_crashed(console_text):
        reasons.append("radio_app_crash")
    info["reasons"] = reasons
    info["open"] = bool(info.get("open")) and not reasons
    info["fm_preset_seeded"] = fm_preset_seeded(console_text)
    info["radio_app_active"] = radio_app_active(console_text)
    identity = classify_screen_identity(console_text, STEP_SCREENS["music"], before=before)
    info["screen"] = identity
    if not identity.get("ok"):
        info["reasons"] = list(info.get("reasons") or []) + identity["reasons"]
        info["open"] = False
    return info


def dlt_records(console_text: str, before: str | None = None) -> list[str]:
    """Order snapshots by ECU uptime, ignoring re-numbered and delayed replays."""
    if before is not None and not console_text.startswith(before):
        return []
    floor = max((int(m[1]) for line in (before or "").splitlines()
                 if (m := DLT_RE.match(line))), default=-1)
    if before is not None and floor < 0:
        return []
    records = {}
    for line in console_text[len(before or ""):].splitlines():
        if m := DLT_RE.match(line):
            tick = int(m[1])
            if tick > floor:
                records[tick, line[m.end():]] = line
        elif before is None and line.startswith("NAC_HOME_DLT "):
            records[-1, line] = line
    return [records[key] for key in sorted(records, key=lambda key: key[0])]


def foreground(records: list[str]) -> str | None:
    latest = None
    for line in records:
        if m := RESULT_RE.search(line):
            latest = m[2] if m[1] == "SR_SHOWN_FOCUSED" else None
        elif m := FOCUS_RE.search(line):
            if m[1] == "TRUE":
                latest = m[2]
            elif latest == m[2]:
                latest = None
        elif "sgnFocusChanged(" in line and "FALSE" in line:
            latest = None
    return latest


def latest_hmi_screen(console_text: str) -> str | None:
    return foreground(dlt_records(console_text))


def classify_screen_identity(console_text: str, expected: str, *,
                             before: str | None = None, step: str = "") -> dict:
    records = dlt_records(console_text, before)
    latest = foreground(records)
    reasons = []
    if not any(RESULT_RE.search(line) or "sgnFocusChanged(" in line for line in records):
        reasons.append("missing_dlt_screen_identity")
    elif latest != expected:
        reasons.append("unexpected_screen_identity")
        if latest == "RADIO_0013SkinLogic.qml" and expected != latest:
            reasons.append("station_list_still_open")
    if before is not None:
        reasons.append(NO_BOUNDARY)
    if step in ("presets", "usb"):
        # No verified selection signal exists in the captured guest logs.
        reasons.append(f"missing_{step}_selection")
    return {
        "ok": not reasons,
        "reasons": reasons,
        "candidate": latest == expected,
        "expected": expected,
        "latest": latest,
    }


def wait_for_screen(console: Path, expected: str, timeout_s: float, *,
                    before: str, step: str) -> dict:
    deadline = time.monotonic() + float(timeout_s)
    last = classify_screen_identity(_console_text(console), expected, before=before, step=step)
    while time.monotonic() < deadline:
        wait_for_dlt_idle(console, timeout_s=min(45.0, max(1.0, deadline - time.monotonic())))
        last = classify_screen_identity(_console_text(console), expected, before=before, step=step)
        if last["candidate"] or step == "presets":
            last["wait_s"] = round(float(timeout_s) - max(0.0, deadline - time.monotonic()), 2)
            return last
        time.sleep(1.0)
    last["wait_s"] = float(timeout_s)
    return last


def classify_chrome_frame(frame_path: Path, previous_path: Path,
                          console_text: str, expected_screen: str | None = None, *,
                          before=None, step="") -> dict:
    state = frame_state(frame_path)
    reasons = []
    bright = int(state.get("center_bright") or 0)
    if bright < MIN_CENTER_BRIGHT:
        reasons.append("black_or_dim_centre")
    if state.get("loading_panel"):
        reasons.append("loading_panel")
    if state.get("six_tiles"):
        reasons.append("carousel_still_visible")
    delta = diff_pixels(previous_path, frame_path)
    if int(delta) < MIN_CHROME_DIFF:
        reasons.append("insufficient_diff_vs_previous")
    if not radio_app_active(console_text):
        reasons.append("radio_app_not_active")
    if radio_app_crashed(console_text):
        reasons.append("radio_app_crash")
    identity = None
    if expected_screen:
        identity = classify_screen_identity(console_text, expected_screen, before=before, step=step)
        reasons.extend(identity.get("reasons") or [])
    return {
        "ok": not reasons,
        "reasons": reasons,
        "diff_vs_previous": delta,
        "screen": identity,
        **state,
    }


def walk_verdict(*, radio_open: dict, chrome: list[dict], home: dict,
                 sha_match: bool, cleanup_ok: bool, usb: dict | None,
                 require_usb: bool) -> dict:
    reasons = [NO_BOUNDARY]
    if not radio_open.get("open"):
        reasons.append("radio_open_failed")
        reasons.extend(radio_open.get("reasons") or [])
    for row in chrome:
        if not row.get("ok"):
            reasons.append(f"{row.get('name')}_failed")
            reasons.extend(row.get("reasons") or [])
    home_ok, home_reasons = counted_home_ok(
        home.get("trace"), home.get("six_tiles_heuristic") is True,
        home.get("diff_vs_app"))
    if not home_ok:
        reasons.extend(home_reasons)
    if sha_match is not True:
        reasons.append("rootfs_sha_mismatch")
    if cleanup_ok is not True:
        reasons.append("cleanup_not_verified")
    # Generic Media focus, USB availability and pixel changes cannot prove USB.
    if require_usb:
        reasons.append("usb_media_not_opened")
    return {
        "pass": not reasons,
        "reasons": reasons,
        "home_ok": home_ok,
        "usb_opened": False,
        **HONESTY,
    }


def walk_launcher_command(base_launcher: list[str], *,
                          audio_live: bool = False) -> list[str]:
    cmd = list(base_launcher)
    if audio_live and "--audio-live" not in cmd:
        cmd.append("--audio-live")
    return cmd


def build_walk_env(base_env, sock: Path, trace: Path, trig: Path, persist: Path,
                   *, assets: Path, qemu: Path,
                   wlegl_trace: bool = False) -> dict[str, str]:
    child_env = build_witness_env(
        base_env, sock, trace, trig, persist,
        assets=assets, qemu=qemu)
    child_env["NAC_STOCK_RADIO_MOCK"] = base_env.get("NAC_STOCK_RADIO_MOCK", "1")
    child_env.setdefault("NAC_STOCK_CONNECTIVITY_MOCKS", "1")
    if wlegl_trace:
        child_env["NAC_WLEGL_TRACE"] = "1"
    elif "NAC_WLEGL_TRACE" in base_env:
        child_env["NAC_WLEGL_TRACE"] = base_env["NAC_WLEGL_TRACE"]
    return child_env


def parse_audio_usb_markers(console_text: str) -> dict[str, str | None]:
    text = console_text or ""
    lines = text.splitlines()

    def last_match(needle: str) -> str | None:
        found = None
        for line in lines:
            if needle in line:
                found = line.strip()
        return found

    return {
        "native_audio_prepare": last_match("NAC_NATIVE_AUDIO_PREPARE"),
        "native_audio_ready": last_match("NAC_NATIVE_AUDIO_READY"),
        "usb_media_ready": last_match("NAC_USB_MEDIA_READY"),
        "usb_media_db": last_match("NAC_USB_MEDIA_DB"),
        "mms_index_rows": last_match("NAC_MMS_INDEX_ROWS"),
        "usb_audio_available": last_match("available source - usb_audio"),
    }


def dry_run_plan(*, usb_mp3=None, require_usb=False, audio_live=False,
                 wlegl_trace=None, env=None, root=None) -> dict:
    env = os.environ if env is None else env
    launcher_root = ROOT if root is None else Path(root)
    usb = usb_mp3
    if usb is None:
        usb = default_usb_mp3(launcher_root)
    if (launcher_root / "run-native-qemu.sh").is_file():
        from native_all_apps_witness import launcher_command
        launcher = launcher_command(launcher_root, usb_mp3=usb)
    else:
        launcher = ["sh", "run-native-qemu.sh", "--stock-ui", "--headless"]
        if usb is not None:
            launcher.extend(["--usb-mp3", str(Path(usb).absolute())])
    launcher = walk_launcher_command(launcher, audio_live=bool(audio_live))
    wlegl_env = "1" if wlegl_trace else env.get("NAC_WLEGL_TRACE")
    return {
        "mode": "dry-run",
        "launcher": launcher,
        "taps": {
            "music": list(MUSIC_XY),
            "presets": list(PRESETS_XY),
            "list": list(LIST_XY),
            "leave_list": list(LIST_LEAVE_XY),
            "list_back": list(LIST_BACK_XY),
            "sources": list(SOURCES_XY),
            "usb_candidate": list(USB_XY),
        },
        "usb_mp3": str(Path(usb).absolute()) if usb is not None else None,
        "require_usb": bool(require_usb),
        "audio_live": bool(audio_live),
        "wlegl_trace": wlegl_env,
        "pass_criteria": [
            "diagnostic only: guest tap clock boundary and selection proof unavailable",
            "counted HOME opens the six-tile carousel",
            "Music opens a genuine non-black Radio foreground with F.INTER 87.80 seed",
            "Presets selection unverified; List opens RADIO_0013; List is left before SOURCES",
            "SOURCES opens AUDIO_0009; USB is tapped only after that screen identity",
            "USB Media browse is optional unless --require-usb, which requires focused MEDIA_0001 with USB selected",
            "HOME return is filter accepted, counted show_call, six-tile heuristic",
            "rootfs SHA-256 unchanged",
            "verified no QEMU descendants after cleanup",
        ],
        "reused_helpers": [
            "native_all_apps_witness.counted_home_ok",
            "native_all_apps_witness.classify_open_frame",
            "native_all_apps_witness.poll_for_home_return",
            "native_all_apps_witness.wait_for_dlt_idle",
            "native_all_apps_witness.preflight/build_witness_env/gate_slot",
            "w91_carousel_probe.wait_for_registration",
            "w91_carousel_probe.poll_for_carousel",
            "w91_carousel_probe.poll_for_foreground",
            "w91_carousel_probe.tap_point/capture_png",
            "native_vuc_rtp.trigger_vuc_home",
        ],
        **HONESTY,
    }


def open_counted_home(qmp, trace: Path, trig: Path, console: Path,
                      carousel_png: Path, home_timeout: float) -> dict:
    home_seq = 0
    carousel_ok = False
    last_trace = {}
    attempts = []
    for attempt in range(1, 4):
        if attempt > 1:
            reg = wait_for_registration(trace, timeout_s=60.0)
            attempts.append({"attempt": attempt, "registration_before_retry": reg})
            if not reg.get("ready"):
                break
        home_seq = attempt
        dlt_idle = wait_for_dlt_idle(console)
        offset = len(read_home_trace(trace))
        trigger_vuc_home(trig, home_seq)
        carousel_ok, wait_s = poll_for_carousel(
            qmp, carousel_png, timeout_s=home_timeout, interval_s=0.5)
        last_trace = count_trace_events(trace, offset)
        rec = {
            "attempt": attempt,
            "seq": home_seq,
            "wait_s": wait_s,
            "six_tiles_heuristic": carousel_ok,
            "trace": last_trace,
            "dlt_idle": dlt_idle,
        }
        if carousel_png.exists():
            rec.update(frame_state(carousel_png))
        attempts.append(rec)
        if carousel_ok:
            break
        time.sleep(3.0)
    ok, reasons = counted_home_ok(last_trace, carousel_ok)
    return {
        "ok": ok,
        "reasons": reasons,
        "six_tiles_heuristic": carousel_ok,
        "seq": home_seq,
        "trace": last_trace,
        "attempts": attempts,
        "png": carousel_png.name,
    }


def return_counted_home(qmp, trace: Path, trig: Path, console: Path,
                        home_png: Path, app_png: Path, home_seq: int,
                        home_timeout: float) -> tuple[dict, int]:
    attempts = []
    home_ok_heuristic = False
    home_wait = 0.0
    home_trace = {}
    for _home_try in range(2):
        home_seq += 1
        dlt_idle = wait_for_dlt_idle(console)
        offset = len(read_home_trace(trace))
        trigger_vuc_home(trig, home_seq)
        home_ok_heuristic, home_wait = poll_for_home_return(
            qmp, home_png, app_png, timeout_s=home_timeout, interval_s=0.5)
        home_trace = count_trace_events(trace, offset)
        attempts.append({
            "seq": home_seq,
            "wait_s": home_wait,
            "six_tiles_heuristic": home_ok_heuristic,
            "trace": home_trace,
            "dlt_idle": dlt_idle,
        })
        if home_ok_heuristic:
            break
    info = {
        "seq": home_seq,
        "png": home_png.name,
        "wait_s": home_wait,
        "six_tiles_heuristic": home_ok_heuristic,
        "trace": home_trace,
        "diff_vs_app": diff_pixels(app_png, home_png) if home_png.exists() else 0,
        "attempts": attempts,
    }
    return info, home_seq


def wait_for_sock(sock: Path, proc, timeout_s: float = 30.0) -> None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"launcher exited before QMP rc={proc.returncode}")
        if sock.exists():
            return
        time.sleep(0.2)
    raise RuntimeError("QMP socket did not appear")


def run_live(args, env=None) -> dict:
    env = os.environ if env is None else env
    slot = gate_slot(env)
    usb_mp3 = args.usb_mp3
    if usb_mp3 is None:
        found = default_usb_mp3()
        usb_mp3 = str(found) if found is not None else None
    plan = preflight(env, usb_mp3=usb_mp3)
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    assets = plan["assets"]
    rootfs = assets / ROOTFS_IMAGE
    trace = out / "home-trace.local"
    console = out / "console.log"
    launcher = walk_launcher_command(
        plan["launcher"], audio_live=bool(getattr(args, "audio_live", False)))
    wlegl_flag = bool(getattr(args, "wlegl_trace", False))
    result = {
        "mode": "native-radio-media-walk",
        "gate_slot": slot,
        "assets": str(assets),
        "qemu": str(plan["qemu"]),
        "qemu_sha256": sha256(plan["qemu"]),
        "rootfs": str(rootfs),
        "before": sha256(rootfs),
        "usb_mp3": plan.get("usb_mp3"),
        "audio_live": bool(getattr(args, "audio_live", False)),
        "wlegl_trace": "1" if wlegl_flag else env.get("NAC_WLEGL_TRACE"),
        "launcher": launcher,
        "taps": dry_run_plan(
            usb_mp3=usb_mp3, require_usb=args.require_usb,
            audio_live=bool(getattr(args, "audio_live", False)),
            wlegl_trace=wlegl_flag, env=env)["taps"],
        "steps": [],
        "chrome": [],
        **HONESTY,
        "pass": False,
        "finalized": False,
    }
    atomic_write_json(out / "summary.json", result)

    proc = None
    qmp = None
    sock = None
    observed = None
    t0 = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(dir="/tmp", prefix=f"nac-radio-media-slot{slot}-") as tmp:
            tmp_p = Path(tmp)
            sock = tmp_p / "monitor"
            trig = tmp_p / "vuc-home.trigger"
            persist = tmp_p / "vuc-persist"
            persist.mkdir()
            child_env = build_walk_env(
                env, sock, trace, trig, persist,
                assets=assets, qemu=plan["qemu"],
                wlegl_trace=wlegl_flag)
            with console.open("wb") as log:
                proc = subprocess.Popen(
                    launcher,
                    env=child_env,
                    stdin=subprocess.DEVNULL,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
            deadline = t0 + float(args.ready_timeout)
            ready_reason = None
            while proc.poll() is None and time.monotonic() < deadline:
                ready_reason = _ready(
                    _console_text(console),
                    trace.read_text(errors="replace") if trace.exists() else "")
                if ready_reason:
                    break
                time.sleep(0.5)
            if not ready_reason:
                raise RuntimeError("Timed out waiting for readiness")
            result["ready_at_s"] = round(time.monotonic() - t0, 2)
            result["ready_reason"] = ready_reason
            time.sleep(5.0)
            registration = wait_for_registration(trace)
            result["registration_before_home"] = registration
            if not registration.get("ready"):
                raise RuntimeError("Carousel HOME registration was not retained by the Master")

            wait_for_sock(sock, proc)
            descendants = qemu_descendants(proc.pid)
            if len(descendants) != 1:
                raise RuntimeError(f"expected one qemu-system-arm descendant, got {descendants!r}")
            pid, argv = descendants[0]
            observed = {"pid": pid}
            result["pid"] = pid
            result["drive"] = inspect_rootfs_drive(argv, rootfs)
            if not result["drive"].get("verified"):
                raise RuntimeError("Snapshot identity not verified")
            if "snapshot=on" not in argv:
                raise RuntimeError("QEMU argv missing snapshot=on")

            qmp = Qmp(sock)
            before_png = out / "01-before-home.png"
            capture_png(qmp, before_png)
            result["steps"].append({
                "name": "before_home",
                "png": before_png.name,
                "t_s": round(time.monotonic() - t0, 2),
                **frame_state(before_png),
            })

            carousel_png = out / "02-carousel.png"
            home = open_counted_home(
                qmp, trace, trig, console, carousel_png, float(args.home_timeout))
            result["carousel_home"] = home
            result["steps"].append({"name": "home_open", **home})
            if not home.get("ok") or not carousel_ready_for_tap(carousel_png):
                raise RuntimeError("Initial counted HOME carousel was not observed")

            pretap_png = out / "02-music-pretap.png"
            capture_png(qmp, pretap_png)
            if not carousel_ready_for_tap(pretap_png):
                raise RuntimeError("carousel closed before Music tap")
            before = _console_text(console)
            tap_point(qmp, *MUSIC_XY)
            radio_png = out / "02-radio-fm.png"
            fg = poll_for_foreground(
                qmp, radio_png, pretap_png, carousel_png,
                timeout_s=float(args.open_timeout),
                interval_s=2.0,
                wait_past_stable_ui=True,
                min_center_bright=MIN_CENTER_BRIGHT,
            )
            wait_for_screen(console, STEP_SCREENS["music"], float(args.open_timeout), before=before, step="music")
            capture_png(qmp, radio_png)
            radio_open = classify_radio_open(
                radio_png, pretap_png, carousel_png, _console_text(console), before=before)
            result["radio_open"] = radio_open
            result["steps"].append({
                "name": "music",
                "xy": list(MUSIC_XY),
                "png": radio_png.name,
                "foreground_poll": fg,
                "open": radio_open,
            })
            atomic_write_json(out / "summary.json", result)
            if not diagnostic_candidate(radio_open, "music") or not radio_open["screen"]["candidate"]:
                raise RuntimeError("Music tap did not open a genuine FM Radio foreground")

            previous = radio_png
            chrome_rows = []
            sources_png = None

            def run_chrome_tap(name, xy, png_name, expected_screen):
                nonlocal previous
                before = _console_text(console)
                tap_point(qmp, *xy)
                png = out / png_name
                poll_for_foreground(
                    qmp, png, previous, carousel_png,
                    timeout_s=float(args.open_timeout),
                    interval_s=1.0,
                    wait_past_stable_ui=True,
                    min_center_bright=MIN_CENTER_BRIGHT,
                )
                wait_for_screen(console, expected_screen, float(args.open_timeout), before=before, step=name)
                capture_png(qmp, png)
                row = classify_chrome_frame(
                    png, previous, _console_text(console), expected_screen, before=before, step=name)
                row.update({"name": name, "xy": list(xy), "png": png.name})
                chrome_rows.append(row)
                result["chrome"] = chrome_rows
                result["steps"].append(row)
                atomic_write_json(out / "summary.json", result)
                if not diagnostic_candidate(row, name):
                    raise RuntimeError(f"{name} tap failed closed: {row.get('reasons')}")
                previous = png
                return png

            run_chrome_tap("presets", PRESETS_XY, "03-radio-presets.png",
                           STEP_SCREENS["presets"])
            run_chrome_tap("list", LIST_XY, "04-radio-list.png",
                           STEP_SCREENS["list"])
            leave_png = None
            before = _console_text(console)
            tap_point(qmp, *LIST_BACK_XY)
            leave_png = out / "04b-radio-list-back.png"
            poll_for_foreground(
                qmp, leave_png, previous, carousel_png,
                timeout_s=float(args.open_timeout),
                interval_s=1.0,
                wait_past_stable_ui=True,
                min_center_bright=MIN_CENTER_BRIGHT,
            )
            leave_identity = wait_for_screen(
                console, STEP_SCREENS["leave_list"], 20.0, before=before, step="leave_list")
            if not leave_identity["candidate"]:
                before = _console_text(console)
                tap_point(qmp, *LIST_LEAVE_XY)
                poll_for_foreground(
                    qmp, leave_png, previous, carousel_png,
                    timeout_s=float(args.open_timeout),
                    interval_s=1.0,
                    wait_past_stable_ui=True,
                    min_center_bright=MIN_CENTER_BRIGHT,
                )
                leave_identity = wait_for_screen(
                    console, STEP_SCREENS["leave_list"], float(args.open_timeout), before=before, step="leave_list")
            capture_png(qmp, leave_png)
            leave_row = classify_chrome_frame(
                leave_png, previous, _console_text(console),
                STEP_SCREENS["leave_list"], before=before, step="leave_list")
            leave_row.update({
                "name": "leave_list",
                "xy": list(LIST_BACK_XY),
                "fallback_xy": list(LIST_LEAVE_XY),
                "png": leave_png.name,
                "identity_wait": leave_identity,
            })
            chrome_rows.append(leave_row)
            result["chrome"] = chrome_rows
            result["steps"].append(leave_row)
            atomic_write_json(out / "summary.json", result)
            if not diagnostic_candidate(leave_row, "leave_list"):
                raise RuntimeError(
                    f"leave_list failed closed: {leave_row.get('reasons')}")
            previous = leave_png

            sources_png = run_chrome_tap(
                "sources", SOURCES_XY, "05-radio-sources.png",
                STEP_SCREENS["sources"])

            usb_info = {"attempted": False, "opened": False, "visible": False}
            if sources_png is not None:
                usb_info["attempted"] = True
                before = _console_text(console)
                tap_point(qmp, *USB_XY)
                usb_png = out / "06-usb-media.png"
                poll_for_foreground(
                    qmp, usb_png, sources_png, carousel_png,
                    timeout_s=float(args.open_timeout),
                    interval_s=1.0,
                    wait_past_stable_ui=True,
                    min_center_bright=MIN_CENTER_BRIGHT,
                )
                usb_identity = wait_for_screen(
                    console, STEP_SCREENS["usb"], float(args.open_timeout), before=before, step="usb")
                capture_png(qmp, usb_png)
                usb_state = frame_state(usb_png)
                usb_delta = diff_pixels(sources_png, usb_png)
                usb_info.update({
                    "png": usb_png.name,
                    "diff_vs_sources": usb_delta,
                    "screen": usb_identity,
                    **usb_state,
                    "mms_index_rows": next(
                        (line.strip() for line in _console_text(console).splitlines()
                         if "NAC_MMS_INDEX_ROWS" in line),
                        None),
                })
                result["steps"].append({"name": "usb", "xy": list(USB_XY), **usb_info})
                previous = usb_png
            result["usb"] = usb_info

            home_png = out / "07-home.png"
            home_info, _seq = return_counted_home(
                qmp, trace, trig, console, home_png, previous,
                int(home.get("seq") or 1), float(args.home_timeout))
            result["home_return"] = home_info
            result["steps"].append({"name": "home_return", **home_info})
            qmp.close()
            qmp = None
    except Exception as exc:
        result["error"] = repr(exc)
        result["pass"] = False
    finally:
        if qmp is not None:
            qmp.close()
        _stop_launcher(proc)
        result["after"] = sha256(rootfs) if rootfs.is_file() else None
        result["sha_match"] = result.get("before") == result.get("after")
        if proc is not None and sock is not None:
            result["cleanup"] = verify_run_cleanup(proc, sock, observed)
        else:
            result["cleanup"] = {"verified_no_descendants": proc is None}
        console_text = _console_text(console)
        result["failed_count"] = parse_failed_count(console_text)
        result["gal2d_stats"] = parse_gal2d_stats(console_text)
        result["radio_app_active"] = radio_app_active(console_text)
        result["fm_preset_seeded"] = fm_preset_seeded(console_text)
        result["audio_usb_markers"] = parse_audio_usb_markers(console_text)
        verdict = walk_verdict(
            radio_open=result.get("radio_open") or {},
            chrome=result.get("chrome") or [],
            home=result.get("home_return") or {},
            sha_match=result.get("sha_match") is True,
            cleanup_ok=bool(result.get("cleanup", {}).get("verified_no_descendants")),
            usb=result.get("usb"),
            require_usb=bool(args.require_usb),
        )
        result["verdict"] = verdict
        result["pass"] = bool(verdict["pass"] and not result.get("error"))
        result["finalized"] = True
        result.update(HONESTY)
        atomic_write_json(out / "summary.json", result)
    return result


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", help="evidence output directory (required for a live run)")
    parser.add_argument("--usb-mp3",
                        help="USB/jukebox tree forwarded to run-native-qemu.sh")
    parser.add_argument("--require-usb", action="store_true",
                        help="fail closed unless the USB tap opens Media")
    parser.add_argument("--audio-live", action="store_true",
                        help="forward --audio-live to run-native-qemu.sh (USB-HS ALSA 5:0)")
    parser.add_argument("--wlegl-trace", action="store_true",
                        help="set NAC_WLEGL_TRACE=1 in the launcher environment")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the plan without starting QEMU")
    parser.add_argument("--ready-timeout", type=float, default=900.0)
    parser.add_argument("--open-timeout", type=float, default=120.0)
    parser.add_argument("--home-timeout", type=float, default=25.0)
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.dry_run:
        print(json.dumps(dry_run_plan(
            usb_mp3=args.usb_mp3, require_usb=args.require_usb,
            audio_live=args.audio_live, wlegl_trace=args.wlegl_trace), indent=2))
        return 0
    if not args.out:
        raise SystemExit("--out is required for a live gated run")
    gate_slot()
    result = run_live(args)
    print(json.dumps(result, indent=2))
    return 0 if result.get("pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
