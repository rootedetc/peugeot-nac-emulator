#!/usr/bin/env python3
"""Gated native all-apps round-trip witness for run-native-qemu.sh.

Gate-only live tool. Dry-run and --list-tiles inspect the plan without QEMU:

    python3 tools/native_all_apps_witness.py --list-tiles
    python3 tools/native_all_apps_witness.py --dry-run --tiles media,climate
    python3 tools/native_all_apps_witness.py --dry-run --layer-trace

    NAC_ASSETS=<populated checkout> NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> \\
        sh tools/qemu_gate.sh \\
        python3 tools/native_all_apps_witness.py --out /tmp/nac-all-apps \\
            --usb-mp3 emulator-rt/guest/assets/media-jukebox
    # Optional black-centre diagnosis: --layer-trace forwards NAC_GAL2D_LAYER_TRACE=1.

The live lane boots the native systemd stock-UI launcher headless on macOS and
Linux, opens the shipped six-tile carousel with a real VUC HOME trigger, then
taps each requested tile and returns HOME. A tile passes only when the
foreground capture is a genuine non-black, non-loading app frame and the HOME
return is a counted carousel show (home-trace.local filter accepted, counted
show_call, six-tile heuristic). Exit 0 requires every requested tile to pass
open + counted HOME, an unchanged rootfs SHA-256, and verified descendant
cleanup.

Honesty: vehicle_tested=false, installable=false, installability_verified=false.
No host-drawn UI, no fake renders, no firmware/QML/binary edits.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image  # noqa: E402
from compositor_pick import analyze_log  # noqa: E402
from native_p0_witness import (  # noqa: E402
    Qmp,
    atomic_write_json,
    build_spawn_env,
    inspect_rootfs_drive,
    qemu_descendants,
    sha256,
    verify_run_cleanup,
)
from native_vuc_rtp import trigger_vuc_home  # noqa: E402
from w91_carousel_probe import (  # noqa: E402
    MIN_CENTER_BODY_BRIGHT,
    REQUIRED_ASSETS,
    ROOT,
    ROOTFS_IMAGE,
    STOCK_INITRD,
    WHD_ARCHIVE,
    _asset_error,
    capture_png,
    center_bright_pixels,
    center_body_bright_pixels,
    count_trace_events,
    diff_pixels,
    frame_state,
    has_module_loading_panel,
    has_six_carousel_tiles,
    has_whd_fallback_assets,
    hmi_crash_accounting,
    is_foreground_frame,
    poll_for_carousel,
    poll_for_foreground,
    read_home_trace,
    resolve_assets,
    resolve_vuc_qemu,
    tap_point,
    wait_for_registration,
    whd_carousel_ready,
)

# Verified native WHD carousel / gear coordinates from tools/w91_carousel_probe.py
# live captures (1920x720). Settings is the right-bar gear, not a carousel tile.
TILES = {
    "media": {
        "xy": (565, 120),
        "kind": "carousel",
        "commands": ("MediaApplication", "MediaApp"),
    },
    "climate": {
        "xy": (565, 600),
        "kind": "carousel",
        "commands": ("ClimateHMI", "ClimateApplication", "ClimateApp"),
    },
    "navigation": {
        "xy": (565, 360),
        "kind": "carousel",
        "commands": ("NavigationApp", "NavKitApp", "NavigationApplication"),
    },
    "drive": {
        "xy": (1355, 600),
        "kind": "carousel",
        "commands": ("DriveApplication", "DriveApp"),
    },
    "phone": {
        "xy": (1355, 120),
        "kind": "carousel",
        "commands": ("PhoneApplication", "PhoneApp"),
    },
    "apps": {
        "xy": (1355, 360),
        "kind": "carousel",
        "commands": ("InternetApplication", "InternetApp"),
    },
    "settings": {
        "xy": (1810, 142),
        "kind": "gear",
        "commands": ("SettingsApp", "SettingsApplication"),
    },
}
CAROUSEL_TILES = ("media", "climate", "navigation", "drive", "phone", "apps")
ALL_TILE_NAMES = CAROUSEL_TILES + ("settings",)
TILE_ALIASES = {
    "nav": "navigation",
    "vehicle": "drive",
    "driving": "drive",
    "applications": "apps",
    "internet": "apps",
    "music": "media",
    "settings_gear": "settings",
    "gear": "settings",
}

# Phone's shipped dark-theme screen measured 11,670 centre-bright pixels in
# W22b; a black centre is 0. 8,000 keeps black screens fail-closed while
# accepting that genuine lit Phone UI.
MIN_CENTER_BRIGHT = 8000
MIN_DIFF_BEFORE = 25000
MIN_DIFF_CAROUSEL = 20000
MIN_HOME_DIFF_VS_APP = 20000
# W22b media scored open=true on the previous Drive frame (diff=0). A capture
# that is nearly identical to the immediately preceding tile's app frame is a
# stale screen, never a new open.
MIN_DIFF_PREVIOUS_APP = 10000
# Stock MenuPopup_GeneralMenuLogic auto-closes after 7000 ms. A sidebar gear
# tap issued while that modal still holds focus is swallowed (RWHD unfocused).
STOCK_CAROUSEL_AUTO_CLOSE_S = 7.0
SIDEBAR_CAROUSEL_CLOSE_TIMEOUT_S = 15.0
FAILED_COUNT_RE = re.compile(r"NAC_FULLOS_FAILED_COUNT n=(\d+)")
DISPMGR_BUS_RE = re.compile(
    r"NAC_DISPMGR_BUS name=(?P<name>\S+) owner=(?P<owner>\S+)")
# WHD 1920x720 sidebars occupy the outer 320 px columns. The ambiance
# gradient lives below the status-line strip (y>=80) and above the bottom
# chrome (y<640). S8 blue-gradient captures score ~81k/88k left/right;
# S10 solid-black-sidebar copy=238 captures score ~0.5k/2.3k from leftover
# slider ticks only.
SIDEBAR_LEFT_ZONE = (0, 80, 320, 640)
SIDEBAR_RIGHT_ZONE = (1600, 80, 1920, 640)
SIDEBAR_BLUE_MIN_B = 30
# Diagnostic only: never a pass/fail gate. S8 totals sit near 169k; S10
# totals sit near 2.8k. 20k is well above leftover icon/slider blue and
# well below a genuine ambiance gradient.
SIDEBAR_AMBIANCE_MIN_PX = 20000
GAL2D_OK = "NAC_GAL2D_BLIT status=ok"
GAL2D_STATS_RE = re.compile(
    r"NAC_GAL2D_STATS hit=(\d+) copy=(\d+) blend=(\d+) sw=(\d+) "
    r"premult=(\d+) format-conv=(\d+) scale=(\d+) overlap=(\d+) "
    r"gva-miss=(\d+) status-err=(\d+) dst-miss=(\d+) mmio-absent=(\d+) "
    r"mmio-cache-skip=(\d+)"
    r"(?: format-copy=(?P<format_copy>\d+)"
    r" format-composite=(?P<format_composite>\d+))?")
# Host flags the live witness must hand unchanged to run-native-qemu.sh.
LAUNCHER_PASSTHROUGH = (
    "NAC_GAL2D",
    "NAC_GAL2D_STATS",
    "NAC_GAL2D_WITNESS",
    "NAC_GAL2D_LAYER_TRACE",
    "NAC_WAYLAND_SERVER_TRACE",
    "NAC_WLEGL_TRACE",
    "NAC_STOCK_VCAR",
    "NAC_STOCK_CONNECTIVITY_MOCKS",
    "NAC_STOCK_RADIO_MOCK",
    "NAC_STOCK_HMI_APPS",
    "NAC_STOCK_GAL2D_WITNESS",
)
_EXCEPTION_OCCURRED = re.compile(
    r"^(?:\[[^\]]*\]\s*)?Exception: Occurred for PID (?P<pid>\d+) "
    r"\((?P<command>.+)\)\s*$")
_EXCEPTION_WD = re.compile(
    r"^(?:\[[^\]]*\]\s*)?Exception: Starting "
    r"wd_trigger@(?P<service_pid>\d+)\.service for PID: (?P<pid>\d+)\s*$")
GATE_SLOT_RE = re.compile(r"^[0-9]+$")

HONESTY = {
    "vehicle_tested": False,
    "installable": False,
    "installability_verified": False,
}


def gate_slot(env=None) -> str:
    """Return the held QEMU slot. Live runs fail closed outside the gate."""
    env = os.environ if env is None else env
    slot = env.get("NAC_QEMU_SLOT", "")
    if (env.get("NAC_QEMU_GATE_HELD") != "1"
            or not GATE_SLOT_RE.match(str(slot))
            or int(slot) < 1):
        raise SystemExit(
            "qemu gate slot required (run through tools/qemu_gate.sh; "
            "NAC_QEMU_GATE_HELD=1 is mandatory)")
    return str(slot)


def canonical_tile(name: str) -> str:
    key = str(name).strip().lower()
    if not key:
        raise ValueError("empty tile name")
    key = TILE_ALIASES.get(key, key)
    if key not in TILES:
        raise ValueError(
            f"unknown tile {name!r}; expected one of "
            + ", ".join(ALL_TILE_NAMES))
    return key


def parse_tiles(spec) -> tuple[str, ...]:
    """Resolve --tiles into an ordered unique tuple of canonical names.

    ``all`` is the six shipped carousel tiles. ``all-with-settings`` adds the
    right-bar gear. A comma-separated subset may include ``settings``.
    """
    if spec is None or spec == "" or spec == "all":
        return CAROUSEL_TILES
    if spec in ("all-with-settings", "all+settings"):
        return ALL_TILE_NAMES
    names = []
    seen = set()
    for raw in str(spec).split(","):
        token = raw.strip()
        if not token:
            continue
        if token == "all":
            chosen = CAROUSEL_TILES
        elif token in ("all-with-settings", "all+settings"):
            chosen = ALL_TILE_NAMES
        else:
            chosen = (canonical_tile(token),)
        for name in chosen:
            if name not in seen:
                names.append(name)
                seen.add(name)
    if not names:
        raise ValueError("tile selection is empty")
    return tuple(names)


def tile_catalog() -> list[dict]:
    rows = []
    for name in ALL_TILE_NAMES:
        info = TILES[name]
        rows.append({
            "name": name,
            "kind": info["kind"],
            "xy": list(info["xy"]),
            "commands": list(info["commands"]),
        })
    return rows


def resolve_usb_mp3(usb_mp3) -> Path:
    """Resolve --usb-mp3 to an existing file or directory."""
    path = Path(usb_mp3).expanduser()
    if not path.is_absolute():
        path = Path.cwd() / path
    path = path.absolute()
    if not path.exists():
        raise SystemExit(f"--usb-mp3 path not found: {path}")
    return path


def launcher_command(root=None, *, nav_map=None, usb_mp3=None) -> list[str]:
    """Headless native stock-UI launcher; identical on macOS and Linux."""
    root = ROOT if root is None else Path(root)
    launcher = root / "run-native-qemu.sh"
    if not launcher.is_file():
        raise SystemExit(f"Missing native launcher: {launcher}")
    cmd = ["sh", str(launcher), "--stock-ui", "--headless"]
    if nav_map is not None:
        cmd.extend(["--nav-map", str(Path(nav_map).absolute())])
    if usb_mp3 is not None:
        cmd.extend(["--usb-mp3", str(resolve_usb_mp3(usb_mp3))])
    return cmd


def preflight(environ=None, root=None, *, nav_map=None, usb_mp3=None) -> dict:
    """Resolve assets, QEMU and launcher before any boot."""
    env = os.environ if environ is None else environ
    root = ROOT if root is None else Path(root)
    assets = resolve_assets(env, root)
    initrd_override = env.get("NAC_STOCK_INITRD")
    for path, minimum, note in REQUIRED_ASSETS:
        if path == STOCK_INITRD and initrd_override:
            path = Path(initrd_override).absolute()
            note += "; selected by NAC_STOCK_INITRD"
        target = assets / path
        if not target.is_file() or target.stat().st_size < minimum:
            if path == WHD_ARCHIVE and has_whd_fallback_assets(assets):
                continue
            raise _asset_error(path, assets, minimum, note)
    nav_info = None
    if nav_map is not None:
        nav_path = Path(nav_map).absolute()
        if not nav_path.is_file() or nav_path.stat().st_size < 1:
            raise SystemExit(f"--nav-map is not a readable image file: {nav_path}")
        nav_info = {"path": str(nav_path), "sha256_before": sha256(nav_path)}
    usb_mp3_path = resolve_usb_mp3(usb_mp3) if usb_mp3 is not None else None
    return {
        "assets": assets,
        "qemu": resolve_vuc_qemu(env),
        "launcher": launcher_command(root, nav_map=nav_map, usb_mp3=usb_mp3_path),
        "nav_map": nav_info,
        "usb_mp3": str(usb_mp3_path) if usb_mp3_path is not None else None,
    }


def build_witness_env(base_env, sock: Path, trace: Path, trig: Path, persist: Path,
                      *, assets: Path, qemu: Path) -> dict[str, str]:
    """Env for the gated --stock-ui --headless launcher (pure)."""
    env = build_spawn_env(base_env, sock)
    env["NAC_ASSETS"] = str(Path(assets).absolute())
    env["NAC_VUC_QEMU"] = str(Path(qemu).absolute())
    env["NAC_QEMU"] = env["NAC_VUC_QEMU"]
    env["NAC_NATIVE_DISPLAY"] = "none"
    env["NAC_NATIVE_VUC_SYNC"] = "1"
    env["NAC_STOCK_HMI_APPS"] = "1"
    env["NAC_STOCK_HOME_PLUGIN"] = "1"
    env["NAC_STOCK_HOME_TRACE"] = "1"
    env["NAC_HOME_TRACE_CAROUSEL_ROUND_TRIPS"] = "1"
    env["NAC_HOME_PLUGIN_OUT"] = str(trace)
    env["NAC_VUC_HOME_TRIGGER_PATH"] = str(trig)
    env["NAC_VUC_PERSIST_DIR"] = str(persist)
    env.setdefault("NAC_STOCK_VUC_AUDIO_OFFLINE", "1")
    env.setdefault("NAC_STOCK_VCAR", "1")
    env.setdefault("NAC_GAL2D", "1")
    env.setdefault("NAC_GAL2D_STATS", "1")
    env.setdefault("NAC_GAL2D_WITNESS", "1")
    env.setdefault("NAC_RT_STREAM_PARK", "0")
    env.setdefault("NAC_TCG_WAYLAND_GRACE", "1")
    # HOME-trace plugin is pinned to SMP=4; keep the live lane on that value
    # unless the caller already chose an SMP.
    env.setdefault("NAC_RT_SMP", "4")
    for key in LAUNCHER_PASSTHROUGH:
        if key in base_env:
            env[key] = base_env[key]
    # Overlay packing historically keyed off NAC_STOCK_GAL2D_WITNESS; the
    # public witness flag is NAC_GAL2D_WITNESS. Either one arms the guest.
    if env.get("NAC_GAL2D_WITNESS") == "1" or env.get("NAC_STOCK_GAL2D_WITNESS") == "1":
        env["NAC_GAL2D_WITNESS"] = "1"
        env["NAC_STOCK_GAL2D_WITNESS"] = "1"
    if env.get("NAC_STOCK_INITRD"):
        env["NAC_STOCK_INITRD"] = str(Path(env["NAC_STOCK_INITRD"]).absolute())
    return env


def classify_open_frame(frame_path: Path, before_path: Path, carousel_path: Path,
                       previous_app_path: Path | None = None) -> dict:
    """Fail-closed foreground classification using the w91 pixel helpers."""
    ok, metrics = is_foreground_frame(
        frame_path, before_path, carousel_path,
        min_diff_before=MIN_DIFF_BEFORE,
        min_diff_carousel=MIN_DIFF_CAROUSEL,
        min_center_bright=MIN_CENTER_BRIGHT,
        min_center_body_bright=MIN_CENTER_BODY_BRIGHT,
    )
    reasons = []
    if metrics.get("loading_panel"):
        reasons.append("loading_panel")
    if metrics.get("six_tiles"):
        reasons.append("carousel_still_visible")
    if int(metrics.get("center_bright") or 0) < MIN_CENTER_BRIGHT:
        reasons.append("black_or_dim_centre")
    if int(metrics.get("center_body_bright") or 0) < MIN_CENTER_BODY_BRIGHT:
        reasons.append("empty_centre_body")
    if int(metrics.get("diff_vs_before") or 0) < MIN_DIFF_BEFORE:
        reasons.append("insufficient_diff_vs_before")
    if int(metrics.get("diff_vs_carousel") or 0) < MIN_DIFF_CAROUSEL:
        reasons.append("insufficient_diff_vs_carousel")
    diff_vs_previous_app = None
    if previous_app_path is not None:
        diff_vs_previous_app = diff_pixels(previous_app_path, frame_path)
        if int(diff_vs_previous_app) < MIN_DIFF_PREVIOUS_APP:
            reasons.append("same_as_previous_app")
    return {
        "open": bool(ok) and not reasons,
        "reasons": reasons,
        **metrics,
        "center_bright": metrics.get("center_bright", center_bright_pixels(frame_path)),
        "loading_panel": metrics.get("loading_panel", has_module_loading_panel(frame_path)),
        "six_tiles": metrics.get("six_tiles", has_six_carousel_tiles(frame_path)),
        "diff_vs_previous_app": diff_vs_previous_app,
        **measure_sidebar_blue(frame_path),
    }


def annotate_foreground(open_info, fg, console, offset, tap_xy):
    """Report tap-to-capture history, never infer a synchronized layer stack.

    GAL2D samples sparse RGB occupancy. The EGL hook observes attach before
    forwarding, so src_nz=0 alone cannot establish wl_surface.commit order.
    """
    if not fg["settled"] or fg["settle_kind"] != "app":
        open_info["open"] = False
        open_info["reasons"].append("foreground_unsettled")
    black_polls = [m["poll"] for m in fg["timeline"]
                   if m["center_bright"] < MIN_CENTER_BRIGHT
                   or m["center_body_bright"] < MIN_CENTER_BODY_BRIGHT]
    if not black_polls and not {"black_or_dim_centre", "empty_centre_body"}.intersection(
            open_info["reasons"]):
        return
    diagnosis = {"black_polls": black_polls, "console_start_byte": offset,
                 "scope": "tap_to_final_capture", "z_is_trace_order": True}
    open_info["compositor"] = diagnosis
    try:
        with console.open("rb") as log:
            log.seek(offset)
            lines = log.read().decode(errors="replace").splitlines()
            diagnosis["console_end_byte"] = log.tell()
        diagnosis.update(analyze_log(lines, points=[(960, 360), tap_xy]))
        if not diagnosis["layers"]:
            diagnosis["layer_evidence"] = "unavailable"
            diagnosis["points"] = []
    except (OSError, ValueError) as exc:
        diagnosis["error"] = str(exc)


def counted_home_ok(trace: dict | None, six_tiles: bool,
                    diff_vs_app: int | None = None) -> tuple[bool, list[str]]:
    """HOME return requires filter accepted, counted show_call, six tiles."""
    reasons = []
    trace = trace or {}
    sequences = trace.get("observed_home_sequences") or []
    if len(sequences) != 1:
        reasons.append("missing_counted_home_sequence")
    if trace.get("filter_accepted") is not True:
        reasons.append("home_filter_not_accepted")
    if int(trace.get("carousel_show_calls") or 0) < 1:
        reasons.append("missing_counted_show_call")
    if six_tiles is not True:
        reasons.append("six_tile_heuristic_failed")
    if diff_vs_app is not None and int(diff_vs_app) < MIN_HOME_DIFF_VS_APP:
        reasons.append("home_unchanged_from_app")
    return (not reasons), reasons


def tile_round_trip_ok(open_info: dict, home_info: dict) -> tuple[bool, list[str]]:
    reasons = []
    if not open_info.get("open"):
        reasons.extend(open_info.get("reasons") or ["open_failed"])
    home_ok, home_reasons = counted_home_ok(
        home_info.get("trace"), home_info.get("six_tiles_heuristic") is True,
        home_info.get("diff_vs_app"))
    if not home_ok:
        reasons.extend(home_reasons)
    return (not reasons), reasons


def carousel_ready_for_tap(png_path: Path) -> bool:
    """True when the pretap capture is still the six-tile carousel.

    The stock MenuPopup auto-closes after 7000 ms. A later tile tap against a
    closed carousel hits whatever screen replaced it, which is how W17 stayed
    on Drive after a false HOME heuristic and how a slow pretap can miss.
    """
    try:
        return has_six_carousel_tiles(png_path)
    except (OSError, ValueError):
        return False


def sidebar_ready_for_tap(png_path: Path) -> bool:
    """True when the modal carousel popup is closed so a sidebar tap can land.

    Settings is the right-bar gear at (1810, 142), not a carousel tile. While
    MenuPopup_GeneralMenuLogic is open it holds modal focus and RWHD is
    unfocused, so the gear tap is swallowed. The gear lives on the always-
    visible right sidebar and must be tapped only after the popup closes.
    """
    try:
        with Image.open(png_path) as im:
            if im.size != (1920, 720):
                return False
            im.load()
        return not has_six_carousel_tiles(png_path)
    except (OSError, ValueError):
        return False


def pretap_action_for_tile(kind: str, png_path: Path) -> str:
    """Decide how to prepare the pretap frame for a carousel tile or sidebar gear.

    Carousel tiles need the six-tile popup open (re-HOME if it timed out).
    Sidebar controls such as Settings need that popup closed and must not
    re-open it, because the gear requires RWHD focus.
    """
    if kind == "carousel":
        return "tap" if carousel_ready_for_tap(png_path) else "rehome"
    if kind == "gear":
        return "tap" if sidebar_ready_for_tap(png_path) else "wait_close"
    return "tap"


def poll_for_carousel_close(
    qmp: Qmp,
    out_png: Path,
    *,
    timeout_s: float = SIDEBAR_CAROUSEL_CLOSE_TIMEOUT_S,
    interval_s: float = 0.5,
) -> tuple[bool, float]:
    """Wait until the six-tile modal carousel popup has closed.

    Does not fire HOME. Re-opening the popup would steal RWHD focus again
    and swallow the subsequent sidebar gear tap.
    """
    t0 = time.monotonic()
    while True:
        time.sleep(interval_s)
        capture_png(qmp, out_png)
        if sidebar_ready_for_tap(out_png):
            return True, round(time.monotonic() - t0, 2)
        if time.monotonic() - t0 >= timeout_s:
            return False, round(time.monotonic() - t0, 2)


def poll_for_home_return(
    qmp: Qmp,
    out_png: Path,
    app_png: Path,
    *,
    timeout_s: float = 25.0,
    interval_s: float = 0.5,
) -> tuple[bool, float]:
    """Wait until HOME shows the carousel and the frame left the open app.

    A six-tile heuristic match is not enough: Drive's list screen previously
    tripped that check, so a capture that is still the open app
    (``diff_pixels(app_frame, candidate) < 20000``) cannot satisfy HOME.
    """
    t0 = time.monotonic()
    while True:
        time.sleep(interval_s)
        capture_png(qmp, out_png)
        six = has_six_carousel_tiles(out_png)
        delta = diff_pixels(app_png, out_png)
        if six and delta >= MIN_HOME_DIFF_VS_APP:
            return True, round(time.monotonic() - t0, 2)
        if time.monotonic() - t0 >= timeout_s:
            return False, round(time.monotonic() - t0, 2)


def parse_failed_count(console_text: str):
    matches = FAILED_COUNT_RE.findall(console_text or "")
    if not matches:
        return None
    return int(matches[-1])


def gal2d_blit_ok(console_text: str) -> bool:
    """True when the guest emitted the blit marker or hardware stats prove it.

    W27 reached ``NAC_GAL2D_STATS hit=512 sw=0 mmio-absent=0`` without the
    one-shot ``NAC_GAL2D_BLIT status=ok`` line because the witness flag was
    unset. Stats with at least one hardware hit and no missing MMIO are
    honest offload evidence; a silent or mmio-absent sample is not.
    """
    text = console_text or ""
    if GAL2D_OK in text.splitlines():
        return True
    stats = parse_gal2d_stats(text)
    if not stats:
        return False
    return int(stats.get("hit") or 0) > 0 and int(stats.get("mmio_absent") or 0) == 0


def dlt_dump_busy(console_text: str) -> bool:
    """True while home-watch has begun a DLT convert that has not ended."""
    text = console_text or ""
    return text.count("NAC_HOME_DLT_BEGIN") > text.count("NAC_HOME_DLT_END")


def wait_for_dlt_idle(console: Path, timeout_s: float = 45.0) -> dict:
    """Wait until the guest DLT decoder is idle before firing HOME.

    The stock carousel popup auto-closes after 7000 ms. A convert that
    overlaps HOME can leave ZoneManagement showing the popup while the
    framebuffer stays on the open app until that timer hides it.
    """
    t0 = time.monotonic()
    while True:
        busy = dlt_dump_busy(_console_text(console))
        waited = round(time.monotonic() - t0, 2)
        if not busy:
            return {"idle": True, "wait_s": waited}
        if time.monotonic() - t0 >= timeout_s:
            return {"idle": False, "wait_s": waited}
        time.sleep(0.4)


def parse_gal2d_stats(console_text: str) -> dict | None:
    """Return the last NAC_GAL2D_STATS sample, or None if the guest was silent."""
    last = None
    for match in GAL2D_STATS_RE.finditer(console_text or ""):
        last = {
            "hit": int(match.group(1)),
            "copy": int(match.group(2)),
            "blend": int(match.group(3)),
            "sw": int(match.group(4)),
            "premult": int(match.group(5)),
            "format_conv": int(match.group(6)),
            "scale": int(match.group(7)),
            "overlap": int(match.group(8)),
            "gva_miss": int(match.group(9)),
            "status_err": int(match.group(10)),
            "dst_miss": int(match.group(11)),
            "mmio_absent": int(match.group(12)),
            "mmio_cache_skip": int(match.group(13)),
            "line": match.group(0),
        }
        last.update({key: int(value) for key, value in match.groupdict().items()
                     if value is not None})
    return last


def gal2d_stats_record(console_text: str) -> dict | None:
    """Self-diagnosing GAL2D counters for summary.json.

    Always exposes hit/copy/blend/sw/format_composite when a sample exists.
    Extra counters from parse_gal2d_stats are preserved.
    """
    stats = parse_gal2d_stats(console_text)
    if not stats:
        return None
    record = dict(stats)
    for key in ("hit", "copy", "blend", "sw", "format_composite"):
        record.setdefault(key, None)
    return record


def parse_dispmgr_bus_sequence(console_text: str, *, early_samples: int = 2) -> dict:
    """Ordered NAC_DISPMGR_BUS owner samples from the guest console.

    dispmgr-watch.sh emits four names per sample. The first samples are the
    early owner sequence a later reader needs to tell a DisplayManager-owned
    boot (S8) from a sensor-first boot (S10) without reopening the log.
    """
    events = []
    for raw in (console_text or "").splitlines():
        match = DISPMGR_BUS_RE.search(raw.strip())
        if not match:
            continue
        events.append({
            "name": match.group("name"),
            "owner": match.group("owner"),
        })
    samples = [events[i:i + 4] for i in range(0, len(events), 4)]
    first = samples[0] if samples else []
    return {
        "events": events,
        "samples": samples,
        "early": samples[: max(0, int(early_samples))],
        "first_owners": {row["name"]: row["owner"] for row in first},
        "sample_count": len(samples),
    }


def _is_ambiance_blue(r: int, g: int, b: int) -> bool:
    """True for WHD sidebar ambiance blue: blue-dominant and not near-black."""
    return b >= SIDEBAR_BLUE_MIN_B and b > r and b > g


def _count_zone_blue(im: Image.Image, box: tuple[int, int, int, int]) -> int:
    crop = im.crop(box)
    count = 0
    pixels = crop.get_flattened_data() if hasattr(crop, "get_flattened_data") else crop.getdata()
    for r, g, b in pixels:
        if _is_ambiance_blue(r, g, b):
            count += 1
    return count


def measure_sidebar_blue(png_path: Path) -> dict:
    """Count ambiance-blue pixels in the left/right sidebar gradient zones.

    Diagnostic only: the open/HOME pass gates stay unchanged. A genuine S8
    blue-gradient capture scores tens of thousands of pixels per side; the
    S10 solid-black-sidebar copy=238 anomaly scores only leftover slider
    ticks.
    """
    empty = {
        "sidebar_blue_px": {"left": 0, "right": 0, "total": 0},
        "sidebar_ambiance": "unreadable",
        "sidebar_zones": {
            "left": list(SIDEBAR_LEFT_ZONE),
            "right": list(SIDEBAR_RIGHT_ZONE),
        },
    }
    try:
        with Image.open(png_path) as im:
            rgb = im.convert("RGB")
            if rgb.size != (1920, 720):
                empty["sidebar_ambiance"] = "wrong_size"
                empty["sidebar_size"] = list(rgb.size)
                return empty
            left = _count_zone_blue(rgb, SIDEBAR_LEFT_ZONE)
            right = _count_zone_blue(rgb, SIDEBAR_RIGHT_ZONE)
    except (OSError, ValueError):
        return empty
    total = left + right
    return {
        "sidebar_blue_px": {"left": left, "right": right, "total": total},
        "sidebar_ambiance": (
            "blue_gradient" if total >= SIDEBAR_AMBIANCE_MIN_PX
            else "solid_black_or_sparse"
        ),
        "sidebar_zones": {
            "left": list(SIDEBAR_LEFT_ZONE),
            "right": list(SIDEBAR_RIGHT_ZONE),
        },
    }


def capture_diagnostics(png_path: Path) -> dict:
    """Cheap per-capture metrics recorded in summary.json. Never a pass gate."""
    try:
        state = frame_state(png_path)
    except (OSError, ValueError):
        state = {}
    try:
        state.update(measure_sidebar_blue(png_path))
    except (OSError, ValueError) as exc:
        state["sidebar_blue_px"] = None
        state["sidebar_blue_error"] = repr(exc)
    return state


def apply_layer_trace(env: dict, enabled: bool) -> dict:
    """Convenience: --layer-trace forwards NAC_GAL2D_LAYER_TRACE=1."""
    if enabled:
        env["NAC_GAL2D_LAYER_TRACE"] = "1"
    return env


def classify_app_command(command: str) -> str | None:
    text = command or ""
    if "HMIInternalApplication" in text:
        return "hmi"
    for name, info in TILES.items():
        if any(token in text for token in info["commands"]):
            return name
    return None


def app_exception_accounting(console_text: str) -> dict:
    """Count stock exceptionh.sh markers for HMI and each shipped app."""
    lines = (console_text or "").split("\n")
    markers = []
    last_key = None
    last_line = None
    for line_no, raw in enumerate(lines, 1):
        raw = raw.rstrip("\r")
        occurred = _EXCEPTION_OCCURRED.match(raw)
        trigger = None if occurred else _EXCEPTION_WD.match(raw)
        if occurred:
            command = occurred.group("command")
            marker = {
                "kind": "occurred",
                "line": line_no,
                "pid": int(occurred.group("pid")),
                "command": command,
                "app": classify_app_command(command),
            }
            key = (marker["kind"], marker["pid"], marker["command"])
        elif trigger:
            marker = {
                "kind": "wd_trigger",
                "line": line_no,
                "pid": int(trigger.group("pid")),
                "service": f"wd_trigger@{trigger.group('service_pid')}.service",
                "app": None,
            }
            key = (marker["kind"], marker["pid"], marker["service"])
        else:
            continue
        if key == last_key and last_line == line_no - 1:
            last_line = line_no
            continue
        last_key = key
        last_line = line_no
        markers.append(marker)

    occurred_by_pid = {
        m["pid"]: m["app"] for m in markers if m["kind"] == "occurred"
    }
    for marker in markers:
        if marker["kind"] == "wd_trigger":
            marker["app"] = occurred_by_pid.get(marker["pid"])

    per_app = {name: {"occurred": 0, "wd_trigger": 0, "markers": []}
               for name in list(ALL_TILE_NAMES) + ["hmi", "other"]}
    for marker in markers:
        bucket = marker["app"] if marker["app"] in per_app else "other"
        per_app[bucket][marker["kind"]] += 1
        per_app[bucket]["markers"].append(marker)
    return {
        "markers": markers,
        "per_app": per_app,
        "hmi": hmi_crash_accounting(console_text or ""),
        "occurred_count": sum(1 for m in markers if m["kind"] == "occurred"),
        "wd_trigger_count": sum(1 for m in markers if m["kind"] == "wd_trigger"),
    }


def evaluate_tile_record(record: dict) -> dict:
    """Re-evaluate one recorded tile round-trip; never invents a pass."""
    open_info = record.get("open") or {}
    home_info = record.get("home") or {}
    ok, reasons = tile_round_trip_ok(open_info, home_info)
    verdict = dict(record)
    verdict["pass"] = ok
    verdict["reasons"] = reasons
    verdict["open_ok"] = bool(open_info.get("open"))
    verdict["home_ok"] = counted_home_ok(
        home_info.get("trace"), home_info.get("six_tiles_heuristic") is True,
        home_info.get("diff_vs_app"))[0]
    return verdict


def overall_verdict(requested, tile_records, *, sha_match, cleanup_ok,
                    nav_sha_match=True) -> dict:
    """Strict pass: every requested tile, unchanged hashes, cleanup."""
    requested = tuple(requested)
    evaluated = [evaluate_tile_record(row) for row in tile_records]
    by_name = {row.get("name"): row for row in evaluated}
    missing = [name for name in requested if name not in by_name]
    failed = [name for name in requested
              if name in by_name and not by_name[name]["pass"]]
    extra = [row.get("name") for row in evaluated if row.get("name") not in requested]
    reasons = []
    if missing:
        reasons.append("missing_tile_records:" + ",".join(missing))
    if failed:
        reasons.append("failed_tiles:" + ",".join(failed))
    if extra:
        reasons.append("unexpected_tile_records:" + ",".join(str(x) for x in extra))
    if sha_match is not True:
        reasons.append("rootfs_sha_mismatch")
    if nav_sha_match is not True:
        reasons.append("nav_map_sha_mismatch")
    if cleanup_ok is not True:
        reasons.append("cleanup_not_verified")
    passed = not reasons and len(evaluated) == len(requested)
    return {
        "pass": passed,
        "requested": list(requested),
        "tiles": evaluated,
        "missing": missing,
        "failed": failed,
        "reasons": reasons,
        "sha_match": sha_match is True,
        "nav_sha_match": nav_sha_match is True,
        "cleanup_ok": cleanup_ok is True,
    }


def dry_run_plan(*, tiles, nav_map=None, usb_mp3=None, root=None,
                 layer_trace=False) -> dict:
    requested = parse_tiles(tiles)
    launcher_root = ROOT if root is None else Path(root)
    if (launcher_root / "run-native-qemu.sh").is_file():
        launcher = launcher_command(root, nav_map=nav_map, usb_mp3=usb_mp3)
    else:
        launcher = ["sh", "run-native-qemu.sh", "--stock-ui", "--headless"]
        if nav_map is not None:
            launcher.extend(["--nav-map", str(Path(nav_map).absolute())])
        if usb_mp3 is not None:
            launcher.extend(["--usb-mp3", str(resolve_usb_mp3(usb_mp3))])
    plan = {
        "mode": "dry-run",
        "launcher": launcher,
        "tiles": [
            {"name": name, "xy": list(TILES[name]["xy"]), "kind": TILES[name]["kind"]}
            for name in requested
        ],
        "pass_criteria": [
            "every requested tile opens a genuine non-black, non-loading foreground",
            "every requested tile returns HOME with filter accepted, counted show_call, and six-tile heuristic",
            "a tile capture nearly identical to the previous tile's app frame is rejected",
            "rootfs SHA-256 unchanged",
            "optional --nav-map SHA-256 unchanged",
            "verified no QEMU descendants after cleanup",
        ],
        "reused_helpers": [
            "w91_carousel_probe.has_module_loading_panel",
            "w91_carousel_probe.center_bright_pixels",
            "w91_carousel_probe.diff_pixels",
            "w91_carousel_probe.has_six_carousel_tiles",
            "w91_carousel_probe.is_foreground_frame",
            "native_p0_witness.Qmp/build_click/inspect_rootfs_drive/verify_run_cleanup",
        ],
        "diagnostics": [
            "sidebar_blue_px left/right gradient zones on every capture",
            "gal2d_stats hit/copy/blend/sw/format_composite",
            "early NAC_DISPMGR_BUS owner sequence",
        ],
        "layer_trace": bool(layer_trace),
        **HONESTY,
    }
    if nav_map is not None:
        plan["nav_map"] = str(Path(nav_map).absolute())
    if usb_mp3 is not None:
        plan["usb_mp3"] = str(resolve_usb_mp3(usb_mp3))
    return plan


def _console_text(path: Path) -> str:
    try:
        return path.read_bytes().decode("utf-8", errors="replace")
    except OSError:
        return ""


def _ready(console_text: str, trace_text: str) -> str | None:
    if not (whd_carousel_ready(console_text) and "NAC_FULLOS_REPORT_DONE" in console_text):
        return None
    if (("LcAppMger_UserOn" in console_text and "carousel event=runup" in trace_text)
            or "carousel event=user_on" in trace_text):
        return ("whd+useron+runup+report_done"
                if "carousel event=runup" in trace_text
                else "whd+useron_trace+report_done")
    return None


def _stop_launcher(proc) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        pass
    try:
        proc.wait(25)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            pass
        proc.wait()


def run_live(args, env=None) -> dict:
    """Boot through the held gate and witness the requested tiles."""
    env = os.environ if env is None else env
    slot = gate_slot(env)
    requested = parse_tiles(args.tiles)
    plan = preflight(env, nav_map=args.nav_map, usb_mp3=getattr(args, "usb_mp3", None))
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    assets = plan["assets"]
    rootfs = assets / ROOTFS_IMAGE
    trace = out / "home-trace.local"
    console = out / "console.log"
    result = {
        "mode": "native-all-apps",
        "gate_slot": slot,
        "requested_tiles": list(requested),
        "assets": str(assets),
        "qemu": str(plan["qemu"]),
        "qemu_sha256": sha256(plan["qemu"]),
        "rootfs": str(rootfs),
        "before": sha256(rootfs),
        "nav_map": plan["nav_map"],
        "usb_mp3": plan.get("usb_mp3"),
        "steps": [],
        "tiles": [],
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
        with tempfile.TemporaryDirectory(dir="/tmp", prefix=f"nac-all-apps-slot{slot}-") as tmp:
            tmp_p = Path(tmp)
            sock = tmp_p / "monitor"
            trig = tmp_p / "vuc-home.trigger"
            persist = tmp_p / "vuc-persist"
            persist.mkdir()
            child_env = build_witness_env(
                env, sock, trace, trig, persist,
                assets=assets, qemu=plan["qemu"])
            apply_layer_trace(child_env, bool(getattr(args, "layer_trace", False)))
            result["layer_trace"] = child_env.get("NAC_GAL2D_LAYER_TRACE") == "1"
            with console.open("wb") as log:
                proc = subprocess.Popen(
                    plan["launcher"],
                    env=child_env,
                    stdin=subprocess.DEVNULL,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
            deadline = t0 + float(args.ready_timeout)
            ready_reason = None
            while proc.poll() is None and time.monotonic() < deadline:
                ready_reason = _ready(_console_text(console),
                                      trace.read_text(errors="replace") if trace.exists() else "")
                if ready_reason:
                    break
                time.sleep(0.5)
            if not ready_reason:
                raise RuntimeError("Timed out waiting for readiness")
            result["ready_at_s"] = round(time.monotonic() - t0, 2)
            result["ready_reason"] = ready_reason
            ready_console = _console_text(console)
            result["gal2d_stats"] = gal2d_stats_record(ready_console)
            result["dispmgr_bus"] = parse_dispmgr_bus_sequence(ready_console)
            atomic_write_json(out / "summary.json", result)
            time.sleep(5.0)
            registration = wait_for_registration(trace)
            result["registration_before_home"] = registration
            if not registration.get("ready"):
                raise RuntimeError("Carousel HOME registration was not retained by the Master")

            descendants = qemu_descendants(proc.pid)
            if len(descendants) != 1:
                raise RuntimeError(f"expected one qemu-system-arm descendant, got {descendants!r}")
            pid, argv = descendants[0]
            observed = {"pid": pid}
            result["pid"] = pid
            result["drive"] = inspect_rootfs_drive(argv, rootfs)
            if not result["drive"].get("verified"):
                raise RuntimeError("Snapshot identity not verified")

            qmp = Qmp(sock)
            before_png = out / "01-before-home.png"
            capture_png(qmp, before_png)
            result["steps"].append({
                "name": "before_home",
                "png": before_png.name,
                "t_s": round(time.monotonic() - t0, 2),
                **capture_diagnostics(before_png),
            })

            carousel_png = out / "02-carousel.png"
            home_seq = 0
            carousel_ok = False
            last_trace = {}
            for attempt in range(1, 4):
                if attempt > 1:
                    reg = wait_for_registration(trace, timeout_s=60.0)
                    result.setdefault("registration_before_retry", []).append(
                        {"attempt": attempt, **reg})
                    if not reg.get("ready"):
                        break
                home_seq = attempt
                dlt_idle = wait_for_dlt_idle(console)
                offset = len(read_home_trace(trace))
                trigger_vuc_home(trig, home_seq)
                carousel_ok, wait_s = poll_for_carousel(
                    qmp, carousel_png, timeout_s=float(args.home_timeout), interval_s=0.5)
                last_trace = count_trace_events(trace, offset)
                result["steps"].append({
                    "name": f"home_open_{attempt}",
                    "seq": home_seq,
                    "png": carousel_png.name,
                    "wait_s": wait_s,
                    "six_tiles_heuristic": carousel_ok,
                    "trace": last_trace,
                    "dlt_idle": dlt_idle,
                    "t_s": round(time.monotonic() - t0, 2),
                    **capture_diagnostics(carousel_png),
                })
                if carousel_ok:
                    break
                time.sleep(3.0)
            open_home_ok, open_home_reasons = counted_home_ok(last_trace, carousel_ok)
            result["carousel_home"] = {
                "ok": open_home_ok,
                "reasons": open_home_reasons,
                "png": carousel_png.name,
                "trace": last_trace,
                **capture_diagnostics(carousel_png),
            }
            if not open_home_ok:
                raise RuntimeError("Initial counted HOME carousel was not observed")

            current_carousel = carousel_png
            continue_on_fail = bool(getattr(args, "continue_on_fail", False))
            previous_app_png = None
            for index, name in enumerate(requested, 1):
              try:
                info = TILES[name]
                tx, ty = info["xy"]
                # Compare the open against the frame immediately before this
                # tap. The boot capture (01-before-home.png) is often already
                # Settings, so a Settings-first gear tap would otherwise score
                # Settings-vs-Settings and fail insufficient_diff_vs_before.
                pretap_png = out / f"{index + 2:02d}-{name}-pretap.png"
                capture_png(qmp, pretap_png)
                pretap_diag = capture_diagnostics(pretap_png)
                pretap_rehome = None
                pretap_wait_close = None
                pretap_action = pretap_action_for_tile(info["kind"], pretap_png)
                if pretap_action == "wait_close":
                    # Modal carousel still holds focus after the previous HOME.
                    # Wait for the stock 7000 ms auto-close; do not re-HOME.
                    closed, wait_s = poll_for_carousel_close(
                        qmp, pretap_png,
                        timeout_s=SIDEBAR_CAROUSEL_CLOSE_TIMEOUT_S,
                        interval_s=0.5)
                    pretap_wait_close = {
                        "ok": closed,
                        "wait_s": wait_s,
                        "six_tiles_after": carousel_ready_for_tap(pretap_png),
                    }
                    pretap_diag = capture_diagnostics(pretap_png)
                    if not closed:
                        if not continue_on_fail:
                            raise RuntimeError(
                                f"{name} pretap carousel stayed open; "
                                "sidebar gear tap needs RWHD focus")
                        record = evaluate_tile_record({
                            "name": name,
                            "tap_xy": [tx, ty],
                            "pretap_png": pretap_png.name,
                            "open_png": None,
                            "home_png": None,
                            "open_s": None,
                            "home_s": None,
                            "open": {
                                "open": False,
                                "reasons": ["pretap_carousel_still_open"],
                            },
                            "home": {
                                "seq": home_seq,
                                "six_tiles_heuristic": False,
                                "trace": {},
                                "diff_vs_app": 0,
                            },
                            "foreground_poll": None,
                            "pretap_rehome": pretap_rehome,
                            "pretap_wait_close": pretap_wait_close,
                            "pretap": pretap_diag,
                        })
                        result["tiles"].append(record)
                        result["steps"].append(record)
                        result["stop_reason"] = f"tile_failed:{name}"
                        atomic_write_json(out / "summary.json", result)
                        continue
                    pretap_diag = capture_diagnostics(pretap_png)
                elif pretap_action == "rehome":
                    # Stock carousel popup timed out; reopen it before tapping.
                    pretap_rehome = {"attempts": []}
                    carousel_ok = False
                    wait_s = 0.0
                    for _rehome in range(3):
                        home_seq += 1
                        dlt_idle = wait_for_dlt_idle(console)
                        trigger_vuc_home(trig, home_seq)
                        carousel_ok, wait_s = poll_for_carousel(
                            qmp, pretap_png, timeout_s=float(args.home_timeout),
                            interval_s=0.5)
                        pretap_rehome["attempts"].append({
                            "seq": home_seq,
                            "ok": carousel_ok,
                            "wait_s": wait_s,
                            "dlt_idle": dlt_idle,
                        })
                        pretap_rehome.update({
                            "seq": home_seq,
                            "ok": carousel_ok,
                            "wait_s": wait_s,
                        })
                        if carousel_ok:
                            break
                    if not carousel_ok:
                        if not continue_on_fail:
                            raise RuntimeError(
                                f"{name} pretap carousel was gone and HOME did not restore it")
                        pretap_diag = capture_diagnostics(pretap_png)
                        record = evaluate_tile_record({
                            "name": name,
                            "tap_xy": [tx, ty],
                            "pretap_png": pretap_png.name,
                            "open_png": None,
                            "home_png": None,
                            "open_s": None,
                            "home_s": None,
                            "open": {
                                "open": False,
                                "reasons": ["pretap_carousel_was_gone"],
                            },
                            "home": {
                                "seq": home_seq,
                                "six_tiles_heuristic": False,
                                "trace": {},
                                "diff_vs_app": 0,
                            },
                            "foreground_poll": None,
                            "pretap_rehome": pretap_rehome,
                            "pretap": pretap_diag,
                        })
                        result["tiles"].append(record)
                        result["steps"].append(record)
                        result["stop_reason"] = f"tile_failed:{name}"
                        atomic_write_json(out / "summary.json", result)
                        continue
                    pretap_diag = capture_diagnostics(pretap_png)
                app_png = out / f"{index + 2:02d}-{name}-app.png"
                # Use the exact frame validated by the poll, including after
                # re-HOME. Never tap on an unchecked replacement capture.
                if pretap_action_for_tile(info["kind"], pretap_png) != "tap":
                    raise RuntimeError(f"{name} invalid final pretap frame")
                console_offset = console.stat().st_size
                tap_t0 = time.monotonic()
                tap_point(qmp, tx, ty)
                fg = poll_for_foreground(
                    qmp, app_png, pretap_png, pretap_png,
                    timeout_s=float(args.open_timeout),
                    interval_s=2.0,
                    require_stable_app=True,
                    min_center_bright=MIN_CENTER_BRIGHT,
                )
                # Pixel helpers are the pass gate: loading, black centre, or a
                # remaining carousel never count as an open, including a
                # stable_ui settle that never reached a genuine app frame.
                open_info = classify_open_frame(
                    app_png, pretap_png, pretap_png,
                    previous_app_path=previous_app_png)
                open_s = round(time.monotonic() - tap_t0, 2)
                annotate_foreground(open_info, fg, console, console_offset, (tx, ty))
                previous_app_png = app_png

                home_png = out / f"{index + 2:02d}-{name}-home.png"
                home_attempts = []
                home_ok_heuristic = False
                home_wait = 0.0
                home_trace = {}
                for _home_try in range(2):
                    home_seq += 1
                    dlt_idle = wait_for_dlt_idle(console)
                    offset = len(read_home_trace(trace))
                    trigger_vuc_home(trig, home_seq)
                    home_ok_heuristic, home_wait = poll_for_home_return(
                        qmp, home_png, app_png,
                        timeout_s=float(args.home_timeout), interval_s=0.5)
                    home_trace = count_trace_events(trace, offset)
                    home_attempts.append({
                        "seq": home_seq,
                        "wait_s": home_wait,
                        "six_tiles_heuristic": home_ok_heuristic,
                        "trace": home_trace,
                        "dlt_idle": dlt_idle,
                    })
                    if home_ok_heuristic:
                        break
                home_info = {
                    "seq": home_seq,
                    "png": home_png.name,
                    "wait_s": home_wait,
                    "six_tiles_heuristic": home_ok_heuristic,
                    "trace": home_trace,
                    "diff_vs_app": diff_pixels(app_png, home_png),
                    "attempts": home_attempts,
                    **capture_diagnostics(home_png),
                }
                record = evaluate_tile_record({
                    "name": name,
                    "tap_xy": [tx, ty],
                    "pretap_png": pretap_png.name,
                    "open_png": app_png.name,
                    "home_png": home_png.name,
                    "open_s": open_s,
                    "home_s": home_wait,
                    "open": open_info,
                    "home": home_info,
                    "foreground_poll": fg,
                    "pretap_rehome": pretap_rehome,
                    "pretap_wait_close": pretap_wait_close,
                    "pretap": pretap_diag,
                })
                result["tiles"].append(record)
                result["steps"].append(record)
                atomic_write_json(out / "summary.json", result)
                if home_ok_heuristic:
                    current_carousel = home_png
                if not record["pass"]:
                    result["stop_reason"] = f"tile_failed:{name}"
                    if not continue_on_fail:
                        break
              except Exception as tile_exc:
                if not continue_on_fail:
                    raise
                result.setdefault("tile_errors", []).append({
                    "name": name,
                    "error": repr(tile_exc),
                })
                result["stop_reason"] = f"tile_failed:{name}"
                if not any(row.get("name") == name for row in result["tiles"]):
                    result["tiles"].append(evaluate_tile_record({
                        "name": name,
                        "open": {"open": False, "reasons": ["tile_runtime_error"]},
                        "home": {
                            "six_tiles_heuristic": False,
                            "trace": {},
                            "diff_vs_app": 0,
                        },
                    }))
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
        if plan.get("nav_map"):
            nav_path = Path(plan["nav_map"]["path"])
            after = sha256(nav_path) if nav_path.is_file() else None
            result["nav_map"] = {
                **plan["nav_map"],
                "sha256_after": after,
                "sha_match": plan["nav_map"]["sha256_before"] == after,
            }
        if proc is not None and sock is not None:
            result["cleanup"] = verify_run_cleanup(proc, sock, observed)
        else:
            result["cleanup"] = {"verified_no_descendants": proc is None}
        console_text = _console_text(console)
        result["failed_count"] = parse_failed_count(console_text)
        result["gal2d_blit_ok"] = gal2d_blit_ok(console_text)
        result["gal2d_stats"] = gal2d_stats_record(console_text)
        result["dispmgr_bus"] = parse_dispmgr_bus_sequence(console_text)
        result["exceptions"] = app_exception_accounting(console_text)
        if proc is not None and proc.poll() is not None and result.get("error"):
            result["qemu_launcher_rc"] = proc.returncode
        nav_match = True
        if result.get("nav_map"):
            nav_match = result["nav_map"].get("sha_match") is True
        verdict = overall_verdict(
            requested, result.get("tiles") or [],
            sha_match=result.get("sha_match") is True,
            cleanup_ok=bool(result.get("cleanup", {}).get("verified_no_descendants")),
            nav_sha_match=nav_match,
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
    parser.add_argument("--tiles", default="all",
                        help="all | all-with-settings | comma-separated tile names")
    parser.add_argument("--nav-map", help="optional owner Navigation map image")
    parser.add_argument("--usb-mp3",
                        help="optional USB audio file or directory forwarded to "
                             "run-native-qemu.sh so Media can index real tracks")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the plan without starting QEMU")
    parser.add_argument("--list-tiles", action="store_true",
                        help="print the tile catalog and exit")
    parser.add_argument("--ready-timeout", type=float, default=900.0)
    parser.add_argument("--open-timeout", type=float, default=120.0)
    parser.add_argument("--home-timeout", type=float, default=25.0)
    parser.add_argument("--continue-on-fail", action="store_true", default=False,
                        help="keep tapping remaining tiles after a failure; "
                             "exit remains non-zero if any tile fails")
    parser.add_argument("--layer-trace", action="store_true", default=False,
                        help="forward NAC_GAL2D_LAYER_TRACE=1 to the launcher "
                             "for opt-in GAL2D layer traces")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.list_tiles:
        print(json.dumps({
            "tiles": tile_catalog(),
            "carousel_tiles": list(CAROUSEL_TILES),
            "default_selection": list(CAROUSEL_TILES),
            **HONESTY,
        }, indent=2))
        return 0
    try:
        requested = parse_tiles(args.tiles)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    if args.dry_run:
        print(json.dumps(dry_run_plan(
            tiles=args.tiles, nav_map=args.nav_map, usb_mp3=args.usb_mp3,
            layer_trace=bool(args.layer_trace)), indent=2))
        return 0
    if not args.out:
        raise SystemExit("--out is required for a live gated run")
    # Live path: refuse before any launcher/QEMU spawn.
    gate_slot()
    live_env = dict(os.environ)
    apply_layer_trace(live_env, bool(args.layer_trace))
    result = run_live(args, env=live_env)
    print(json.dumps(result, indent=2))
    return 0 if result.get("pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
