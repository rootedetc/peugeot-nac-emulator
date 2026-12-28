#!/usr/bin/env python3
"""Gated on-demand ECSPI1 VUC HOME + carousel + tile tap probe.

NAC_PROBE_HOME_DWELL=1 records the untouched popup via the interactive HOME counter.
NAC_PROBE_COCOA=1 exercises the interactive launcher with a visible window.
With apps enabled, NAC_PROBE_SETTINGS_ONLY=1 isolates the gear and HOME
without changing profiles. NAC_PROBE_CLIMATE_FIRST=1 plus a positive
NAC_PROBE_CLIMATE_TIMEOUT_S isolates Climate instead. NAC_PROBE_COMBINED=1
takes precedence with apps enabled and tries Climate, A/C, HOME, Settings,
HOME. NAC_PROBE_COMBINED=settings-first reverses the app order. Set
NAC_MOCK_VEHICLE_OBSERVE=1 with VCAR for sensor changes.
The combined witness enables the GAL2D completion marker by default.

Offline prerequisites are resolved once, before the boot, exactly the way
run-native-qemu.sh resolves them: the asset root is NAC_ASSETS, else this
checkout when it carries firmware/, else $HOME/Documents/peugeot, and the QEMU
binary is NAC_VUC_QEMU, else the dedicated VUC build destination, else the
ordinary seven-patch install (tools/build_qemu_native.sh installs every patch,
including tools/patches/qemu-vuc-sync.patch, at $HOME/nac-qemu-native). A
missing asset or binary fails here with the path and the override/builder, so a
run never spends a boot on a prerequisite the host cannot satisfy. The gate,
the snapshot identity check and the HOME-trace pin digests are unchanged.
"""
from __future__ import annotations

import hashlib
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
from native_vuc_whd import ARCHIVE as WHD_ARCHIVE
import firmware_assets

ROOT = Path(__file__).resolve().parents[1]
# Asset paths are relative to the asset root run-native-qemu.sh resolves.
ROOTFS_IMAGE = Path('firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img')
ROOTFS_MIN_BYTES = 900 * 1024 * 1024  # tools/check_assets.py REQUIRED entry
STOCK_INITRD = Path('emulator-rt/images/rt-stock-full.cpio.gz')
WHD_MIN_BYTES = 100 * 1024 * 1024  # tools/check_assets.py REQUIRED entry
# run-native-qemu.sh precedence for NAC_NATIVE_VUC_SYNC=1: the dedicated VUC
# destination it names first, then the ordinary unified install. A real
# binary that lacks nac-gal2d is skipped while GAL2D is on (the default):
# the DTB still enumerates /dev/uio0, but MAGIC never appears and libGAL
# reports mmio-absent for every eligible blit.
QEMU_INSTALLS = ('nac-qemu-native-vuc/qemu-system-arm',
                 'nac-qemu-native/qemu-system-arm')
GAL2D_MARKER = b'nac-gal2d'
# Unit-test stand-ins are a few bytes; real qemu-system-arm builds are tens of MiB.
QEMU_STUB_MAX_BYTES = 1_000_000
REQUIRED_ASSETS = (
    (ROOTFS_IMAGE, ROOTFS_MIN_BYTES, 'boot SD rootfs, mounted snapshot=on'),
    (STOCK_INITRD, 1, 'stock initramfs the launcher appends to'),
    (WHD_ARCHIVE, WHD_MIN_BYTES,
     'Pixel_hd carousel/sidebar art staged by native_vuc_whd when '
     'NAC_NATIVE_VUC_SYNC=1'),
)


def _home(environ) -> Path:
    """$HOME as the launcher will see it (the child inherits this env)."""
    value = environ.get('HOME')
    return Path(value) if value else Path.home()


def resolve_assets(environ=None, root=None) -> Path:
    """Asset root for one run, resolved exactly like run-native-qemu.sh."""
    env = os.environ if environ is None else environ
    root = ROOT if root is None else Path(root)
    if env.get('NAC_ASSETS'):
        return Path(env['NAC_ASSETS']).absolute()
    if (root / 'firmware').is_dir():
        return root
    return _home(env) / 'Documents/peugeot'


def qemu_candidates(environ=None) -> list[Path]:
    """QEMU binaries the lane may run, in run-native-qemu.sh precedence."""
    env = os.environ if environ is None else environ
    explicit = env.get('NAC_VUC_QEMU')
    if explicit:
        # A deliberate override is honoured or rejected, never second-guessed.
        return [Path(explicit).absolute()]
    home = _home(env)
    return [home / relative for relative in QEMU_INSTALLS]


def gal2d_required(environ=None) -> bool:
    """GAL2D is on unless the caller explicitly opted out with NAC_GAL2D=0."""
    env = os.environ if environ is None else environ
    return env.get('NAC_GAL2D', '1') != '0'


def qemu_has_gal2d(path: Path) -> bool:
    """True for a unit-test stub or a real QEMU that carries nac-gal2d."""
    try:
        size = path.stat().st_size
    except OSError:
        return False
    if size < QEMU_STUB_MAX_BYTES:
        return True
    try:
        return GAL2D_MARKER in path.read_bytes()
    except OSError:
        return False


def resolve_vuc_qemu(environ=None) -> Path:
    """Resolve the VUC-capable QEMU binary or fail fast with the build hint.

    The lane needs the ECSPI1 VUC peer clock, which the unified nine-patch
    build already carries, so the ordinary install is a supported default. An
    explicit NAC_VUC_QEMU is used when it exists and rejected when it does not;
    it is never silently replaced by a different binary. While GAL2D is on, a
    real binary without nac-gal2d is skipped (automatic selection) or rejected
    (explicit override): mapping the UIO node of a QEMU that never realized
    the MMIO device leaves MAGIC absent and every eligible blit on mmio-absent.
    """
    env = os.environ if environ is None else environ
    candidates = qemu_candidates(env)
    skipped_no_gal2d = []
    require_gal2d = gal2d_required(env)
    explicit = env.get('NAC_VUC_QEMU')
    for candidate in candidates:
        if candidate.is_file() and candidate.stat().st_size > 0:
            if not os.access(candidate, os.X_OK):
                raise SystemExit(
                    f'QEMU binary is not executable: {candidate}\n'
                    '  hint     : chmod +x it, or set NAC_VUC_QEMU '
                    'to another build')
            if require_gal2d and not qemu_has_gal2d(candidate):
                skipped_no_gal2d.append(candidate)
                if explicit:
                    raise SystemExit(
                        f'NAC_VUC_QEMU={candidate} lacks nac-gal2d\n'
                        '  hint     : GAL2D needs the nine-patch unified QEMU '
                        'at $HOME/nac-qemu-native/qemu-system-arm '
                        '(sh tools/build_qemu_native.sh), or set NAC_GAL2D=0')
                continue
            return candidate
    head = (f'NAC_VUC_QEMU={explicit} is not a usable QEMU binary'
            if explicit else
            'No VUC-synced QEMU build found for the native stock HOME lane')
    tried = ' | '.join(str(candidate) for candidate in candidates)
    extra = ''
    if skipped_no_gal2d:
        skipped = ' | '.join(str(candidate) for candidate in skipped_no_gal2d)
        extra = (f'\n  skipped  : {skipped} (no nac-gal2d; GAL2D would stay '
                 'mmio-absent)')
        head = ('No GAL2D-capable VUC QEMU build found for the native stock '
                'HOME lane')
    raise SystemExit(
        f'{head}\n'
        f'  tried    : {tried}{extra}\n'
        '  hint     : build the unified nine-patch QEMU with\n'
        '               sh tools/build_qemu_native.sh\n'
        '             (dedicated VUC destination:\n'
        '               QEMU_DEST=$HOME/nac-qemu-native-vuc sh '
        'tools/build_qemu_native.sh)\n'
        '             or set NAC_VUC_QEMU to an existing build')


def launcher_command(root=None, *, cocoa=False) -> list[str]:
    """The gated stock lane command, independent of the caller's cwd."""
    root = ROOT if root is None else Path(root)
    launcher = root / 'run-native-qemu.sh'
    if not launcher.is_file():
        raise SystemExit(
            f'Missing native stock HOME prerequisite: {launcher}\n'
            '  hint     : run the probe from a checkout of this repo '
            '(git pull --rebase)')
    return ['sh', str(launcher)] + ([] if cocoa else ['--stock-os'])


def _asset_error(path: Path, assets: Path, minimum: int, note: str) -> SystemExit:
    target = assets / path
    if target.is_file():
        state = f'{target.stat().st_size} B, expected at least {minimum} B'
    elif target.exists():
        state = f'{target} is not a regular file'
    else:
        state = f'{target} is missing'
    return SystemExit(
        f'Missing native stock HOME prerequisite: {path.name} ({note})\n'
        f'  looked   : {target}\n'
        f'  state    : {state}\n'
        '  hint     : restore it under the W4 asset tree (see ASSETS.md) and set\n'
        '             NAC_ASSETS=<checkout> when the populated tree lives '
        'elsewhere;\n'
        '             python3 tools/check_assets.py lists every missing asset')


def has_whd_fallback_assets(assets: Path) -> bool:
    """True when committed Pixel/Pixel_hd assets can replace the HD archive.

    Mirrors tools/native_vuc_whd.py's fallback: the genuine carousel and
    sidebar PNGs must be present under the resolved asset root.
    """
    amb = assets / 'emulator-rt/guest/assets/pixel-ambiance'
    whd = assets / 'emulator-rt/guest/assets/pixel-whd'
    return ((amb / 'FOND_Utilitaires.png').is_file()
            and (amb / 'COMMON_Apps.png').is_file()
            and (whd / 'FOND_trame_whd.png').is_file())


def whd_carousel_ready(console_text: str) -> bool:
    """Carousel art readiness: 27 HD icons, or the 18-icon committed fallback."""
    match = re.search(r'NAC_WHD_CAROUSEL icons=(\d+)', console_text)
    return bool(match and int(match.group(1)) >= 18)


def preflight(environ=None, root=None) -> dict:
    """Resolve and verify everything this lane opens, before any boot.

    Returns {'assets', 'qemu', 'launcher'}. Strict provenance is untouched:
    the HOME trace plugin still fails closed on a QEMU/header digest mismatch in
    tools/native_home_trace.py, and the gate is still taken before this check.
    """
    env = os.environ if environ is None else environ
    launcher = launcher_command(root, cocoa=env.get("NAC_PROBE_COCOA") == "1")
    if env.get("NAC_PROBE_HOME_DWELL") == "1" and env.get("NAC_PROBE_COCOA") != "1":
        launcher = launcher[:-1] + ["--stock-ui", "--headless"]
    assets = resolve_assets(env, root)
    initrd_override = env.get('NAC_STOCK_INITRD')
    for path, minimum, note in REQUIRED_ASSETS:
        if path == STOCK_INITRD and initrd_override:
            path = Path(initrd_override).absolute()
            note += '; selected by NAC_STOCK_INITRD'
        target = assets / path
        if not target.is_file() or target.stat().st_size < minimum:
            if path == WHD_ARCHIVE and has_whd_fallback_assets(assets):
                continue
            raise _asset_error(path, assets, minimum, note)
    return {'assets': assets, 'qemu': resolve_vuc_qemu(env), 'launcher': launcher}


def sha256(path: Path) -> str:
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def _iter_pixels(im: Image.Image):
    fn = getattr(im, "get_flattened_data", None)
    return fn() if callable(fn) else im.getdata()


def diff_pixels(p1: Path, p2: Path, box=None) -> int:
    with Image.open(p1) as i1, Image.open(p2) as i2:
        if i1.size != i2.size:
            return -1
        d = ImageChops.difference(i1.convert("RGB"), i2.convert("RGB"))
        if box is not None:
            d = d.crop(box)
        # count non-zero pixels
        return sum(1 for px in _iter_pixels(d) if px != (0, 0, 0))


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
        return sum(1 for r, g, b in _iter_pixels(c) if r > threshold or g > threshold or b > threshold)


# Drive paints its tab bar ("Driving functions / Vehicle settings") before the
# list body. Those labels sit in the bottom of the centre crop and can clear
# the centre-bright floor while the body is still black (W24 04-drive-app.png:
# body=0, tabs=15181). Body brightness is the unfinished-paint veto.
CENTER_BODY_BOX = (460, 60, 1460, 600)
MIN_CENTER_BODY_BRIGHT = 4000


def center_body_bright_pixels(png_path: Path, threshold: int = 40) -> int:
    with Image.open(png_path) as im:
        c = im.convert("RGB").crop(CENTER_BODY_BOX)
        return sum(1 for r, g, b in _iter_pixels(c) if r > threshold or g > threshold or b > threshold)


# 2x3 WHD carousel tile centres on the 1920x720 panel, and the dark
# inter-column gutter between those tiles. List screens such as Drive
# ("Driving functions / Vehicle settings") light all six tile crops with
# row labels, but they also paint text and rules through this gutter.
CAROUSEL_TILE_CENTRES = ((565, 120), (565, 360), (565, 600),
                         (1355, 120), (1355, 360), (1355, 600))
CAROUSEL_COLUMN_GUTTER = (900, 80, 1020, 640)
CAROUSEL_GUTTER_BRIGHT = 30


def _carousel_column_gutter_dark(im: Image.Image) -> bool:
    gutter = im.convert("RGB").crop(CAROUSEL_COLUMN_GUTTER)
    return not any(
        r > CAROUSEL_GUTTER_BRIGHT
        or g > CAROUSEL_GUTTER_BRIGHT
        or b > CAROUSEL_GUTTER_BRIGHT
        for r, g, b in _iter_pixels(gutter)
    )


def has_six_carousel_tiles(png_path: Path) -> bool:
    with Image.open(png_path) as im:
        if im.size != (1920, 720):
            return False
        tiles_lit = all(
            max(im.crop((x - 115, y - 106, x + 115, y + 106)).getextrema()[0]) > 140
            for x, y in CAROUSEL_TILE_CENTRES
        )
        return tiles_lit and _carousel_column_gutter_dark(im)


def has_module_loading_panel(path: Path) -> bool:
    # On stock WHD the blue dialog frame and text alone can clear the
    # brightness threshold. Check the header divider and sparse body locally
    # so changing sidebars and the pre-HOME image cannot affect the veto.
    with Image.open(path) as im:
        if im.size != (1920, 720):
            return False
        divider = im.crop((480, 150, 1440, 158)).convert("RGB")
        if not any(sum(r < 80 and g > 90 and b > 160
                       for r, g, b in _iter_pixels(divider.crop((0, y, 960, y + 1))))
                   >= 900 for y in range(divider.height)):
            return False
        body = im.crop((480, 165, 1440, 640)).convert("L")
        return sum(body.histogram()[:32]) > 0.95 * body.width * body.height


def frame_state(png_path: Path) -> dict:
    """Bundle the cheap per-frame classifications a step record can carry.

    ``center_bright`` counts centre-crop pixels with a channel above the
    threshold (40); zero means no pixel exceeded it, not that the frame is
    all black.  Keeping the count next to the frame of a step lets a later
    reader compare the app's base screen with the polled frame without
    reopening the PNGs.
    """
    return {
        "center_bright": center_bright_pixels(png_path),
        "six_tiles": has_six_carousel_tiles(png_path),
        "loading_panel": has_module_loading_panel(png_path),
    }


def centre_threshold_state(before: dict, after: dict) -> str:
    """Describe the centre's above-threshold state in two captured frames.

    ``before`` is the frame captured before the carousel was opened and
    ``after`` the frame polled after the tap.  This is descriptive only: it
    says which frames had no centre pixel above the brightness threshold and
    makes no claim about what the tap, input delivery or the app did.

    Returns ``"unknown"`` when either frame's ``center_bright`` metric is
    missing, ``"above-threshold-after"`` when the polled frame has any
    above-threshold centre pixel, ``"below-threshold-after"`` when only the
    polled frame is below the threshold, and ``"below-threshold-both"`` when
    both frames are.
    """
    before_bright = before.get("center_bright")
    after_bright = after.get("center_bright")
    if before_bright is None or after_bright is None:
        return "unknown"
    if after_bright > 0:
        return "above-threshold-after"
    if before_bright > 0:
        return "below-threshold-after"
    return "below-threshold-both"


def is_foreground_frame(
    frame_path: Path,
    before_loading_path: Path,
    carousel_path: Path,
    *,
    min_diff_before: int = 25000,
    min_diff_carousel: int = 20000,
    min_center_bright: int = 15000,
    min_center_body_bright: int = MIN_CENTER_BODY_BRIGHT,
) -> tuple[bool, dict]:
    diff_before = diff_pixels(before_loading_path, frame_path)
    diff_carousel = diff_pixels(carousel_path, frame_path)
    bright = center_bright_pixels(frame_path)
    body = center_body_bright_pixels(frame_path)
    six_tiles = has_six_carousel_tiles(frame_path)
    loading = has_module_loading_panel(frame_path)
    ok = (
        not loading
        and not six_tiles
        and diff_before >= min_diff_before
        and diff_carousel >= min_diff_carousel
        and bright >= min_center_bright
        and body >= min_center_body_bright
    )
    return ok, {
        "six_tiles": six_tiles,
        "loading_panel": loading,
        "diff_vs_before": diff_before,
        "diff_vs_carousel": diff_carousel,
        "center_bright": bright,
        "center_body_bright": body,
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
    wait_past_stable_ui: bool = False,
    min_center_bright: int = 15000,
    require_stable_app: bool = False,
) -> dict:
    t0 = time.monotonic()
    prev_png = out_png.with_name(out_png.stem + ".prev.png")
    have_prev = False
    previous_fg = False
    settled = False
    settle_kind = None
    timeline: list[dict] = []
    last_metrics: dict = {}
    polls = 0
    try:
        while True:
            time.sleep(interval_s)
            polls += 1
            capture_png(qmp, out_png)
            is_fg, metrics = is_foreground_frame(
                out_png, before_loading_path, carousel_path,
                min_center_bright=min_center_bright)
            diff_prev = diff_pixels(prev_png, out_png) if have_prev else -1
            stable = have_prev and 0 <= diff_prev <= stable_diff_max
            # A dim but genuine UI response (the
            # notification list) can sit below the strict foreground
            # brightness/difference thresholds. It is still progress when the
            # carousel is gone and the frame differs from the pre-HOME screen,
            # so record it as stable_ui instead of polling to the timeout.
            ui_progress = (
                stable
                and not metrics["loading_panel"]
                and not metrics["six_tiles"]
                and metrics["center_bright"] > 0
                and metrics["diff_vs_carousel"] >= 20000
                and metrics["diff_vs_before"] >= 5000
            )
            metrics["diff_vs_prev"] = diff_prev
            metrics["poll"] = polls
            metrics["elapsed_s"] = round(time.monotonic() - t0, 2)
            if len(timeline) < 120:
                timeline.append({k: metrics[k] for k in (
                    "poll", "elapsed_s", "six_tiles", "loading_panel", "diff_vs_before",
                    "diff_vs_carousel", "center_bright", "center_body_bright",
                    "diff_vs_prev") if k in metrics})
            last_metrics = metrics
            deadline_reached = time.monotonic() - t0 >= timeout_s
            # A small first paint can cross the brightness floor while
            # remaining within stable_diff_max of an empty body.
            if require_stable_app:
                ready = is_fg and previous_fg
            else:
                ready = is_fg or (ui_progress and
                                  (not wait_past_stable_ui or deadline_reached))
            previous_fg = is_fg
            if stable and ready:
                settled = True
                settle_kind = "app" if is_fg else "stable_ui"
                break
            out_png.replace(prev_png)
            have_prev = True
            if deadline_reached:
                # Restore the last captured frame to out_png
                prev_png.replace(out_png)
                have_prev = False
                break
    finally:
        prev_png.unlink(missing_ok=True)
    return {"settled": settled, "settle_kind": settle_kind,
            "timeline": timeline, **last_metrics}


# Stock exceptionh.sh markers on the guest console. HMIInternalApplication is
# the shipped HMI binary; the console can echo one occurrence twice (kernel
# timestamped line then unprefixed line), so adjacent identical markers are
# deduplicated. The marker PID is recorded as emitted; process identity across
# the boot is not inferred from it.
_REPORT_DONE_LINE = re.compile(r"^\s*NAC_FULLOS_REPORT_DONE\s*$")
_HMI_OCCURRED = re.compile(
    r"^(?:\[[^\]]*\]\s*)?Exception: Occurred for PID (?P<pid>\d+) "
    r"\((?P<command>.+)\)\s*$")
_HMI_WD_TRIGGER = re.compile(
    r"^(?:\[[^\]]*\]\s*)?Exception: Starting "
    r"wd_trigger@(?P<service_pid>\d+)\.service for PID: (?P<pid>\d+)\s*$")
_HMI_PATH_COMPONENT = re.compile(
    r"(?:^|/)HMIInternalApplication(?:[-/]|$)")


def hmi_crash_accounting(console_text: str) -> dict:
    """Account for stock HMI exception markers through the end of one run.

    Scans the complete captured console text, not just up to the witness's
    readiness check, so exceptions emitted after NAC_FULLOS_REPORT_DONE are
    still recorded. Only the stock exceptionh.sh occurrence and wd_trigger
    markers for HMIInternalApplication are matched. Marker PIDs are reported
    verbatim without claiming PID continuity with the launched HMI process.
    Pass raw console bytes decoded without newline translation so reported
    line numbers match the captured console file.
    """
    # Split only on newlines to keep console line numbers stable: guest
    # progress output also contains bare carriage returns.
    lines = console_text.split("\n")
    report_done_line = next(
        (line_no for line_no, raw in enumerate(lines, 1)
         if _REPORT_DONE_LINE.match(raw.rstrip("\r"))), None)
    raw_markers = []
    last_key = None
    last_marker_line = None
    for line_no, raw in enumerate(lines, 1):
        raw = raw.rstrip("\r")
        occurred = _HMI_OCCURRED.match(raw)
        trigger = None if occurred else _HMI_WD_TRIGGER.match(raw)
        if occurred:
            marker = {
                "kind": "occurred",
                "line": line_no,
                "pid": int(occurred.group("pid")),
                "command": occurred.group("command"),
            }
            key = (marker["kind"], marker["pid"], marker["command"])
        elif trigger:
            marker = {
                "kind": "wd_trigger",
                "line": line_no,
                "pid": int(trigger.group("pid")),
                "service": f"wd_trigger@{trigger.group('service_pid')}.service",
            }
            key = (marker["kind"], marker["pid"], marker["service"])
        else:
            continue
        if key == last_key and last_marker_line == line_no - 1:
            last_marker_line = line_no
            continue
        last_key = key
        last_marker_line = line_no
        marker["after_report_done"] = (
            None if report_done_line is None else line_no > report_done_line)
        raw_markers.append(marker)

    occurrences = [
        m for m in raw_markers
        if m["kind"] == "occurred"
        and _HMI_PATH_COMPONENT.search(m["command"])
    ]
    hmi_pids = {m["pid"] for m in occurrences}
    triggers = [
        m for m in raw_markers
        if m["kind"] == "wd_trigger" and m["pid"] in hmi_pids
    ]
    markers = sorted(occurrences + triggers, key=lambda m: m["line"])
    post_report = [m for m in markers if m["after_report_done"] is True]
    return {
        "scope": "console_through_end_of_run",
        "report_done_found": report_done_line is not None,
        "report_done_line": report_done_line,
        "markers": markers,
        "post_report_markers": post_report,
        "post_report_hmi_exception_observed": (
            None if report_done_line is None else any(
                m["kind"] == "occurred" for m in post_report)),
        "post_report_hmi_wd_trigger_observed": (
            None if report_done_line is None else any(
                m["kind"] == "wd_trigger" for m in post_report)),
        "pid_continuity": "unmeasured",
    }


def settings_seed_readback(console_text: str) -> bool:
    """Verify all profile bytes read back within the shipped PCL namespace."""
    app = "ovip-sys-hmi-settings"
    fixture = firmware_assets.require(
        "emulator-rt/guest/assets/pcl-settings-userprofile.txt")
    expected = dict(line.split() for line in fixture.read_text().splitlines()
                    if line and not line.startswith("#"))
    active = False
    reads = {}
    for line in console_text.splitlines():
        if line.startswith("NAC_PCL_SEED_INIT "):
            active = line == f"NAC_PCL_SEED_INIT app={app} rc=0"
            reads.clear()
        elif active:
            match = re.fullmatch(r"NAC_PCL_SEED_READ key=(\S+) len=(\d+) hex=([0-9a-f]+)", line)
            if match:
                key, length, value = match.groups()
                if key in expected and len(value) == 2 * int(length):
                    reads[key] = value
            if line.startswith("NAC_PCL_SEED_DONE "):
                if line == f"NAC_PCL_SEED_DONE app={app} ok={len(expected)} fail=0" and reads == expected:
                    return True
                active = False
    return False


def combined_witness(steps: list[dict], console_text: str, crashes: dict) -> dict:
    """Summarize the two app captures and three counted HOME transitions."""
    captures = {step["name"]: step for step in steps}
    foreground = {
        "settings": any(step.get("tap_label") in ("settings", "settings_gear")
                        and step.get("settle_kind") == "app" for step in steps),
        "climate": any(step.get("tap_label") == "climate"
                       and step.get("settle_kind") == "app" for step in steps),
    }
    homes = {}
    for name in ("after_home_1", "after_home_return", "home_after_settings", "home_after_climate"):
        if name not in captures:
            continue
        step = captures[name]
        trace = step.get("trace", {})
        homes[name] = (
            step.get("six_tiles_heuristic") is True
            and trace.get("observed_home_sequences") == [step["seq"]]
            and trace.get("filter_accepted") is True
            and trace.get("carousel_show_calls") == 1
            and trace.get("carousel_return_paths") == 1
        )
    return {
        "foreground_frames": foreground,
        "counted_home": homes,
        "round_trips_observed": all(foreground.values()) and len(homes) == 3 and all(homes.values()),
        "hmi_exception_count": sum(m["kind"] == "occurred" for m in crashes["markers"]),
        "settings_seed_readback": settings_seed_readback(console_text),
        "gal2d_blit_completed": "NAC_GAL2D_BLIT status=ok" in console_text.splitlines(),
    }


RETAIN_HMI_EXCEPTION_ENV = "NAC_PROBE_RETAIN_HMI_EXCEPTION_S"
RETAIN_HMI_EXCEPTION_MAX_S = 150.0


def retain_hmi_exception_seconds(environ=None) -> float:
    """Opt-in retention window; 0 (unset/invalid/negative) disables it."""
    environ = os.environ if environ is None else environ
    try:
        value = float(environ.get(RETAIN_HMI_EXCEPTION_ENV, "0") or 0)
    except ValueError:
        return 0.0
    if not value > 0:  # also rejects NaN
        return 0.0
    return min(value, RETAIN_HMI_EXCEPTION_MAX_S)


def retain_console_after_hmi_exception(
        console: Path, proc, window_s: float, *, clock=time.monotonic,
        sleep=time.sleep, interval_s: float = 1.0) -> dict:
    """Keep the guest running up to window_s after an HMI exception marker.

    Diagnostic only: never raises, returns immediately when disabled, no
    exception was seen, or the launcher already exited. Normal cleanup still
    runs afterwards. The wait is bounded by window_s (<= 150 s).
    """
    info = {"requested_s": window_s, "triggered": False, "waited_s": 0.0}
    if window_s <= 0:
        return info
    try:
        text = console.read_bytes().decode("utf-8", errors="replace")
        acct = hmi_crash_accounting(text)
        if not any(m["kind"] == "occurred" for m in acct["markers"]):
            return info
        info["triggered"] = True
        start = clock()
        while proc.poll() is None and clock() - start < window_s:
            sleep(min(interval_s, max(window_s - (clock() - start), 0)))
        info["waited_s"] = round(clock() - start, 2)
        info["launcher_exited_during_wait"] = proc.poll() is not None
    except Exception as exc:  # diagnostics must not disturb cleanup
        info["error"] = repr(exc)
    return info


def read_home_trace(trace_path: Path) -> bytes:
    try:
        return trace_path.read_bytes()
    except FileNotFoundError:
        return b""


def count_trace_events(trace_path: Path, offset: int) -> dict:
    """Summarize records added during one trigger's observation window."""
    text = read_home_trace(trace_path)
    window = text[offset:].decode(errors="replace").splitlines()
    homes = [int(match[1]) for line in window
             if (match := re.fullmatch(r"home seq=(\d+) pid=\d+ tid=\d+ fd=\d+ count=5", line))]
    seq = homes[0] if len(homes) == 1 else None
    verdict = next((line for line in window
                    if line in (f"filter seq={seq} accepted=0", f"filter seq={seq} accepted=1")), None)
    return {
        "observed_home_sequences": homes,
        "filter_accepted": None if verdict is None else verdict.endswith("=1"),
        "carousel_show_calls": sum(line.startswith("carousel event=show_call ") for line in window),
        "carousel_return_paths": sum(line.startswith("carousel event=return_path ") for line in window),
    }


REG_RECORD = re.compile(r"reg ([0-9]{1,2}) ([012]) ([a-z0-9]+)")


def registration_state(trace_path: Path) -> dict:
    """Summarize the observer's numeric carousel registration prefix.

    The stock Master filters HOME against the rows registered there. Firing
    HOME before both rows are retained can result in a stock veto.
    """
    text = trace_path.read_text(errors="replace") if trace_path.exists() else ""
    rows: dict[int, list[str]] = {}
    for line in text.splitlines():
        match = REG_RECORD.fullmatch(line)
        if match and match[2] in ("1", "2"):
            rows.setdefault(int(match[2]), []).append(match[3])
    kinds = sorted(rows)
    return {
        "coverage": ("gap" if "reg-gap" in text else
                     "complete" if kinds == [1, 2] else
                     "partial" if kinds else "none"),
        "request": [k for k in kinds if rows[k][:1] == ["request"]],
        "outbound": [k for k in kinds if "outbound" in rows[k]],
        "broker": [k for k in kinds if "broker" in rows[k]],
        "appended": [k for k in kinds if "appended" in rows[k]],
        "retained": [k for k in kinds if rows[k][-1] == "appended"],
    }


def wait_for_registration(
    trace_path: Path,
    *,
    timeout_s: float = 90.0,
    interval_s: float = 1.0,
) -> dict:
    """Wait until the Master retains both numeric rows or the trace has a gap.

    A gap means the observer cannot attribute a single carousel sequence;
    waiting longer cannot fix that, so return at once and let the caller
    record the prerequisite failure instead of firing a blind HOME.
    """
    t0 = time.monotonic()
    while True:
        state = registration_state(trace_path)
        state["ready"] = state["coverage"] == "complete" and state["retained"] == [1, 2]
        if state["coverage"] == "gap" or state["ready"]:
            state["waited_s"] = round(time.monotonic() - t0, 2)
            return state
        if time.monotonic() - t0 >= timeout_s:
            state["waited_s"] = round(time.monotonic() - t0, 2)
            return state
        time.sleep(interval_s)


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
    # The virtual board has no VUC audio TX peer: report ENODEV from the
    # adapter's encoder write so the stock AudioSystemAdapter stays responsive
    # and the HMI's synchronous AudioConfig call cannot block until DistriDog
    # kills it. The unified --stock-os overlay needs this explicitly.
    "NAC_STOCK_VUC_AUDIO_OFFLINE": "1",
}


def build_probe_env(base_env, sock: Path, trace: Path, trig: Path, persist: Path,
                    *, assets: Path | None = None,
                    qemu: Path | None = None) -> dict[str, str]:
    """Env for the gated launcher (pure): explicit values win, else resolve."""
    env = build_spawn_env(base_env, sock)
    if base_env.get("NAC_PROBE_COCOA") == "1":
        env["NAC_NATIVE_DISPLAY"] = "cocoa"
        env.setdefault("NAC_STOCK_HMI_APPS", "1")
        env.setdefault("NAC_STOCK_HOME_PLUGIN", "1")
        env.setdefault("NAC_STOCK_HOME_TRACE", "1")
    else:
        for k, v in UNIFIED_7OVERLAY_ENV.items():
            env.setdefault(k, v)
    assets = Path(assets) if assets is not None else resolve_assets(env)
    qemu_bin = Path(qemu) if qemu is not None else resolve_vuc_qemu(env)
    # Export the one asset root the preflight verified, so the launcher opens the
    # same tree instead of re-deriving it from its own cwd.
    env["NAC_ASSETS"] = str(assets.absolute())
    if env.get("NAC_STOCK_INITRD"):
        env["NAC_STOCK_INITRD"] = str(Path(env["NAC_STOCK_INITRD"]).absolute())
    env["NAC_VUC_QEMU"] = str(qemu_bin.absolute())
    env["NAC_QEMU"] = env["NAC_VUC_QEMU"]
    env["NAC_HOME_TRACE_CAROUSEL_ROUND_TRIPS"] = "1"
    if env.get("NAC_PROBE_COMBINED") in ("1", "settings-first"):
        env.setdefault("NAC_STOCK_GAL2D_WITNESS", "1")
    env["NAC_HOME_PLUGIN_OUT"] = str(trace)
    env["NAC_VUC_HOME_TRIGGER_PATH"] = str(trig)
    env["NAC_VUC_PERSIST_DIR"] = str(persist)
    return env


AC_LABEL_BOX = (745, 650, 855, 696)


def climate_controls_visible(path):
    """Guard the tablet tap with the AUTO and OPTIONS/A/C/OFF regions."""
    with Image.open(path) as image:
        if image.size != (1920, 720):
            return False
        gray = image.convert("L")
        return (all(gray.crop((x-55, 650, x+55, 696)).getextrema()[1] > 170
                    for x in (480, 800, 1320))
                and gray.crop((890, 275, 1030, 330)).getextrema()[1] > 90
                and gray.crop((930, 650, 1040, 696)).getextrema()[1] < 60)


def probe_ac(qmp, p_fg, out, result, t0):
    visible = climate_controls_visible(p_fg)
    step = {"name": "climate_ac", "controls_visible": visible,
            "t_s": round(time.monotonic() - t0, 2)}
    result["steps"].append(step)
    if visible:
        step["console_offset"] = (out / "console.log").stat().st_size
        tap_point(qmp, 800, 675)
        time.sleep(8)
        after_ac = out / "03b-after-ac.png"
        capture_png(qmp, after_ac)
        step.update(tap_xy=[800, 675], png=after_ac.name,
                    diff=diff_pixels(p_fg, after_ac),
                    ac_label_box=list(AC_LABEL_BOX),
                    ac_label_diff=diff_pixels(p_fg, after_ac, AC_LABEL_BOX),
                    console_end=(out / "console.log").stat().st_size)
        # Allow a full post-tap offline DLT sweep before the final HOME.
        time.sleep(35)


def tile_mode(env, hmi_apps, climate_timeout):
    if hmi_apps and env.get("NAC_PROBE_COMBINED") == "settings-first":
        return "settings-first"
    if hmi_apps and env.get("NAC_PROBE_COMBINED") == "1":
        return "combined"
    if climate_timeout > 0 and (not hmi_apps or env.get("NAC_PROBE_CLIMATE_FIRST") == "1"):
        return "climate"
    if not hmi_apps:
        return "notification"
    return "settings" if env.get("NAC_PROBE_SETTINGS_ONLY") == "1" else "full"


def gate_slot(env=None) -> str:
    """Return the held QEMU slot. Any gated slot is valid, not just slot 1."""
    env = os.environ if env is None else env
    slot = env.get("NAC_QEMU_SLOT", "")
    if env.get("NAC_QEMU_GATE_HELD") != "1" or not slot.isdigit() or int(slot) < 1:
        raise SystemExit("qemu gate slot required")
    return slot


def main():
    if len(sys.argv) != 2:
        raise SystemExit('usage: tools/w91_carousel_probe.py OUTDIR '
                         '(run it inside the QEMU gate)')
    slot = gate_slot()
    # Fail fast on a prerequisite the host cannot satisfy (asset root, VUC QEMU,
    # launcher) before creating evidence directories or starting a boot.
    plan = preflight()
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    assets = plan["assets"]
    root = assets / ROOTFS_IMAGE
    trace = out / "home-trace.local"
    console = out / "console.log"
    result = {
        "before": sha256(root),
        "gate_slot": slot,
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

        env = build_probe_env(os.environ, sock, trace, trig, persist,
                              assets=assets, qemu=plan["qemu"])

        with console.open("wb") as log:
            proc = subprocess.Popen(
                plan["launcher"],
                env=env,
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
            try:
                t0 = time.monotonic()
                # A full stock app set boots far slower under TCG than the
                # default 320 s window; callers may widen it without editing.
                deadline = t0 + float(os.environ.get("NAC_PROBE_READY_TIMEOUT_S", "320"))
                ready_reason = None
                while proc.poll() is None and time.monotonic() < deadline:
                    ctext = console.read_text(errors="replace") if console.exists() else ""
                    ttext = trace.read_text(errors="replace") if trace.exists() else ""
                    if (
                        whd_carousel_ready(ctext)
                        and "NAC_FULLOS_REPORT_DONE" in ctext
                        and (
                            ("LcAppMger_UserOn" in ctext and "carousel event=runup" in ttext)
                            or "carousel event=user_on" in ttext
                        )
                    ):
                        ready_reason = (
                            "whd+useron+runup+report_done"
                            if "carousel event=runup" in ttext
                            else "whd+useron_trace+report_done"
                        )
                        break
                    time.sleep(0.5)
                if not ready_reason:
                    raise RuntimeError("Timed out waiting for readiness")
                result["ready_at_s"] = round(time.monotonic() - t0, 2)
                result["ready_reason"] = ready_reason

                # Give UIFwkMasterProcess a short settle so all 6 rows finish registering
                time.sleep(5.0)

                # The stock Master filters HOME against its registered input
                # rows. Require the Master to retain both rows before HOME.
                registration = wait_for_registration(trace)
                result["registration_before_home"] = registration
                if not registration["ready"]:
                    raise RuntimeError("Carousel HOME registration was not retained by the Master")

                (pid, argv), = qemu_descendants(proc.pid)
                result["pid"] = pid
                result["drive"] = inspect_rootfs_drive(argv, root)
                if not result["drive"]["verified"]:
                    raise RuntimeError("Snapshot identity not verified")

                qmp = Qmp(sock)
                p_before = out / "01-before-home-trigger.png"
                capture_png(qmp, p_before)
                before_state = frame_state(p_before)
                result["steps"].append({"name": "before_home", "png": p_before.name,
                                        "t_s": round(time.monotonic() - t0, 2),
                                        **before_state})

                hmi_apps = env.get("NAC_STOCK_HMI_APPS") in ("1", "all")
                climate_timeout = float(os.environ.get("NAC_PROBE_CLIMATE_TIMEOUT_S", "0"))

                # Fire on-demand hardware ECSPI1 VUC HOME (up to 3 attempts when
                # all stock HMI apps are starting concurrently under TCG).
                p_carousel = out / "02-after-home-carousel.png"
                home_seq = 0
                carousel_ok = False
                carousel_wait_s = 0.0
                for attempt in range(1, 4):
                    # The stock Master drops a client's input rows when that
                    # client exits (an HMI restart). Never fire a blind HOME
                    # against an emptied registry: wait for both numeric rows
                    # to be retained again, and stop if they do not return.
                    if attempt > 1:
                        reg = wait_for_registration(trace, timeout_s=60.0)
                        result.setdefault("registration_before_retry", []).append(
                            {"attempt": attempt, **reg})
                        if not reg["ready"]:
                            break
                    home_seq = attempt
                    trace_offset = len(read_home_trace(trace))
                    if env.get("NAC_PROBE_HOME_DWELL") == "1":
                        if attempt == 1:
                            trig.write_text("0\n")
                        subprocess.run([sys.executable, str(ROOT / "tools/native_vuc_rtp.py"),
                                        "--home-counter", str(trig), "home"], check=True)
                    else:
                        trigger_vuc_home(trig, home_seq)
                    trigger_step = {"name": f"trigger_home_{attempt}", "seq": home_seq,
                                    "t_s": round(time.monotonic() - t0, 2)}
                    result["steps"].append(trigger_step)
                    carousel_ok, wait_s = poll_for_carousel(qmp, p_carousel, timeout_s=20.0, interval_s=0.5)
                    trigger_step["trace"] = count_trace_events(trace, trace_offset)
                    carousel_wait_s = round(carousel_wait_s + wait_s, 2)
                    if carousel_ok:
                        break
                    time.sleep(3.0)
                diff1 = diff_pixels(p_before, p_carousel)
                result["steps"].append({
                    "name": "after_home_1",
                    "seq": home_seq,
                    "png": p_carousel.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    "wait_s": carousel_wait_s,
                    "six_tiles_heuristic": carousel_ok,
                    "diff_vs_before": diff1,
                    "trace": count_trace_events(trace, trace_offset),
                })

                if not carousel_ok:
                    result["stop_reason"] = "carousel-not-observed"
                    qmp.close()
                    return

                if env.get("NAC_PROBE_HOME_DWELL") == "1":
                    shown = time.monotonic()
                    for second in (1, 3, 5, 7, 9, 12, 16, 24):
                        time.sleep(max(0, shown + second - time.monotonic()))
                        frame = out / f"dwell-{second:02d}.png"
                        capture_png(qmp, frame)
                        result["steps"].append(dict(name="dwell", png=frame.name,
                            elapsed=round(time.monotonic()-shown, 2),
                            tiles=has_six_carousel_tiles(frame)))
                    qmp.close()
                    return

                first_label, first_xy = (
                    ("settings_gear", [1810, 142])
                    if hmi_apps
                    else ("notification_panel", [110, 142])
                )
                mode = tile_mode(env, hmi_apps, climate_timeout)
                direct_climate = mode in ("climate", "combined")
                if mode == "combined":
                    climate_timeout = climate_timeout or 120.0
                if direct_climate:
                    first_label, first_xy = "climate", [565, 600]

                # Use longer observation windows for the isolated app probes.
                first_timeout = 120.0 if mode in ("settings", "settings-first") else 45.0
                p_fg = out / ("02-settings-app.png" if hmi_apps and not direct_climate else "03-after-tile-foreground.png")
                tap_point(qmp, first_xy[0], first_xy[1])
                fg_info = poll_for_foreground(
                    qmp,
                    p_fg,
                    p_before,
                    p_carousel,
                    timeout_s=climate_timeout if direct_climate else first_timeout,
                    interval_s=2.0,
                    wait_past_stable_ui=direct_climate or mode == "settings-first",
                )
                result["steps"].append({
                    "name": "after_tile_foreground",
                    "tap_label": first_label,
                    "tap_xy": first_xy,
                    "png": p_fg.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    # Observed threshold states of the pre-HOME frame and the
                    # polled frame. Descriptive only: a below-threshold centre
                    # in both does not attribute a cause to the tap.
                    "centre_threshold_state": centre_threshold_state(before_state, fg_info),
                    **fg_info,
                })

                if mode == "combined":
                    probe_ac(qmp, p_fg, out, result, t0)

                # Interactive in-app tap test in Settings (e.g. Profile 2 tab at 960, 675)
                if mode == "full":
                    p_inapp = out / "02b-settings-interactive.png"
                    tap_point(qmp, 960, 675)
                    time.sleep(3.0)
                    capture_png(qmp, p_inapp)
                    result["steps"].append({
                        "name": "settings_interactive_tap",
                        "tap_label": "profile_2_tab",
                        "tap_xy": [960, 675],
                        "png": p_inapp.name,
                        "t_s": round(time.monotonic() - t0, 2),
                        "diff_vs_settings": diff_pixels(p_fg, p_inapp),
                    })

                # Fire on-demand hardware ECSPI1 VUC HOME #2 to return to the 6-tile carousel
                home_seq += 1
                trace_offset = len(read_home_trace(trace))
                trigger_vuc_home(trig, home_seq)
                trigger_step = {"name": "trigger_home_return", "seq": home_seq,
                                "t_s": round(time.monotonic() - t0, 2)}
                result["steps"].append(trigger_step)

                p_ret = out / ("03-carousel-seq2.png" if hmi_apps else "04-after-home-return-carousel.png")
                ret_ok, ret_wait_s = poll_for_carousel(qmp, p_ret, timeout_s=20.0, interval_s=0.5)
                trigger_step["trace"] = count_trace_events(trace, trace_offset)
                if not ret_ok:
                    home_seq += 1
                    trace_offset = len(read_home_trace(trace))
                    trigger_vuc_home(trig, home_seq)
                    result["steps"].append({"name": "retry_home_return", "seq": home_seq,
                                            "t_s": round(time.monotonic() - t0, 2)})
                    ret_ok, extra_wait = poll_for_carousel(qmp, p_ret, timeout_s=20.0, interval_s=0.5)
                    ret_wait_s = round(ret_wait_s + extra_wait, 2)
                diff3 = diff_pixels(p_fg, p_ret)
                diff3_vs_car = diff_pixels(p_carousel, p_ret)
                result["steps"].append({
                    "name": "after_home_return",
                    "seq": home_seq,
                    "png": p_ret.name,
                    "t_s": round(time.monotonic() - t0, 2),
                    "wait_s": ret_wait_s,
                    "six_tiles_heuristic": ret_ok,
                    "diff_vs_foreground": diff3,
                    "diff_vs_carousel": diff3_vs_car,
                    "trace": count_trace_events(trace, trace_offset),
                })

                # If returned to the 6-tile carousel, test tapping stock app tiles
                if ret_ok and mode in ("full", "combined", "settings-first"):
                    tile_targets = (
                        ("climate", 565, 600, "04-climate-app.png"),
                        ("media", 565, 120, "05-media-app.png"),
                        ("vehicle", 1355, 600, "06-vehicle-app.png"),
                        ("phone", 1355, 120, "07-phone-app.png"),
                        ("applications", 1355, 360, "08-applications-app.png"),
                        ("navigation", 565, 360, "09-navigation-app.png"),
                    )
                    if mode == "combined":
                        tile_targets = (("settings", 1810, 142, "04-settings-app.png"),)
                    elif mode == "settings-first":
                        tile_targets = tile_targets[:1]
                    cur_carousel = p_ret
                    for label, tx, ty, fname in tile_targets:
                        p_app = out / fname
                        tap_point(qmp, tx, ty)
                        time.sleep(3.0)
                        capture_png(qmp, p_app)
                        dismissed = not has_six_carousel_tiles(p_app) or diff_pixels(cur_carousel, p_app) > 5000
                        app_timeout = 20.0 if dismissed else 4.0
                        if mode == "settings-first":
                            app_timeout = climate_timeout or 120.0
                        elif mode == "combined":
                            app_timeout = 120.0
                        app_info = poll_for_foreground(
                            qmp,
                            p_app,
                            p_before,
                            cur_carousel,
                            timeout_s=app_timeout,
                            wait_past_stable_ui=mode != "full",
                            interval_s=2.0,
                        )
                        result["steps"].append({
                            "name": f"tile_{label}",
                            "tap_label": label,
                            "tap_xy": [tx, ty],
                            "dismissed_carousel": dismissed,
                            "png": p_app.name,
                            "t_s": round(time.monotonic() - t0, 2),
                            **app_info,
                        })
                        if mode == "settings-first":
                            probe_ac(qmp, p_app, out, result, t0)
                        # Return to carousel via hardware VUC HOME
                        home_seq += 1
                        trace_offset = len(read_home_trace(trace))
                        trigger_vuc_home(trig, home_seq)
                        p_back = out / f"carousel-after-{label}.png"
                        back_ok, back_wait_s = poll_for_carousel(qmp, p_back, timeout_s=20.0, interval_s=0.5)
                        result["steps"].append({
                            "name": f"home_after_{label}",
                            "seq": home_seq,
                            "png": p_back.name,
                            "t_s": round(time.monotonic() - t0, 2),
                            "wait_s": back_wait_s,
                            "six_tiles_heuristic": back_ok,
                            "trace": count_trace_events(trace, trace_offset),
                        })
                        if not back_ok:
                            break
                        cur_carousel = p_back
                elif ret_ok and mode == "notification":
                    p_tile2 = out / "05-after-second-tile.png"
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
                    # Counted HOME return after the second tile, so the witness
                    # closes a full tap -> app/loading -> carousel round trip.
                    home_seq += 1
                    trace_offset = len(read_home_trace(trace))
                    trigger_vuc_home(trig, home_seq)
                    p_back2 = out / f"carousel-after-{tile2_label or 'tile2'}.png"
                    back2_ok, back2_wait_s = poll_for_carousel(
                        qmp, p_back2, timeout_s=20.0, interval_s=0.5)
                    result["steps"].append({
                        "name": f"home_after_{tile2_label or 'tile2'}",
                        "seq": home_seq,
                        "png": p_back2.name,
                        "t_s": round(time.monotonic() - t0, 2),
                        "wait_s": back2_wait_s,
                        "six_tiles_heuristic": back2_ok,
                        "trace": count_trace_events(trace, trace_offset),
                    })
                qmp.close()
            finally:
                result["hmi_exception_retention"] = retain_console_after_hmi_exception(
                    console, proc, retain_hmi_exception_seconds())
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
                # Scan after the launcher has exited so a post-report HMI
                # exception through the end of the run is not missed.
                console_text = (
                    console.read_bytes().decode("utf-8", errors="replace")
                    if console.exists() else "")
                result["hmi_crash_accounting"] = hmi_crash_accounting(console_text)
                if env.get("NAC_PROBE_COMBINED") in ("1", "settings-first"):
                    result["combined_witness"] = combined_witness(
                        result["steps"], console_text, result["hmi_crash_accounting"])
                (out / "summary.json").write_text(json.dumps(result, indent=2) + "\n")
                print(json.dumps(result, indent=2))
                if not result["sha_match"] or not result["cleanup"]["verified_no_descendants"]:
                    raise RuntimeError("Integrity or cleanup failure")


if __name__ == "__main__":
    main()
