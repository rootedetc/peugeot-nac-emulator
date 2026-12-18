#!/usr/bin/env python3
"""Instant-boot lane: QEMU savevm/loadvm snapshots of the combined NAC lane.

The native cold boot under TCG is ~65-80 s and no knob beat that (see
notes/boot-2026-11-28.md), so this lane implements the owner's <30 s path as a
REAL QEMU suspend/resume. No frame, boot stage or marker is faked; the firmware
base image is never written (sha256 recorded before/after every run that
touches storage).

Modes (one QEMU at a time; this tool takes tools/qemu_gate.sh itself and
records gate/port waits separately from the measured times):

  cold    combined lane on the stock snapshot=on base (reference timing).
  create  combined lane on a persistent qcow2 overlay whose backing file is the
          read-only firmware rootfs-sd.img (backing files are opened read-only
          by QEMU, so the base is never written; guest writes and the internal
          snapshot land in the overlay). Waits for NAC_RT_COMBINED_CAROUSEL_READY
          plus a real non-black HMI frame, then QMP human-monitor-command
          "savevm <tag>", validates the tag has nonzero VM state via
          "info snapshots", writes the pinned launch manifest next to the
          overlay, and stops.
  smoke   SAME-PROCESS feasibility test (design review 7b015b5 step 1): cold
          boot on the stock snapshot=on graph, savevm, host restore barrier
          (all viewer sockets dropped, held frames cleared, router reset),
          then loadvm in the SAME QEMU process. Measures load-request -> fresh
          post-restore carousel frame -> input-ready, proves a real tile click
          + real app frame, then the stock HOME input command 0x20 through the
          guest broker with a counted guest requestShow proof, then loads once
          more after the interaction to catch rollback contamination.
  resume  fresh process on the same overlay with -loadvm <tag> (cross-process
          restore). Verifies the pinned manifest first (qemu version, SMP, RAM,
          tablet, base/initrd digests, backing chain, tag present) and refuses
          any mismatch. Measures QEMU start -> first real carousel frame ->
          input-ready, then the same tile + 0x20 HOME proof (never a click:
          (120,150) is the notification/settings area on 44.07).
  check   no QEMU: verify the manifest + snapshot tag only (used by
          run-real.sh --resume before the interactive boot).
  export-profile  print the pinned lane profile as KEY=VALUE shell lines, so
          run-real.sh --resume/--snapshot and this tool cannot drift apart.

Snapshot files live in emulator-rt/images/ (gitignored), never in firmware/.
Evidence: evidence/instant-boot-2026-11-28/instant-<mode>-<label>.json + PNGs.
vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import signal
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import bench_boot  # noqa: E402  (acquire_gate / release_gate / host_snapshot)
import instant_liveness  # noqa: E402  (host-side LivenessMonitor, QMP+frame probe)
import nac_tile_router  # noqa: E402
import qemu_rt3  # noqa: E402  (ROOTFS_SD, RT, IMG, disk_overlay, loadvm_tag)
import qemu_slots  # noqa: E402  (slot-derived ports; one source of truth)
import run_visible_emu  # noqa: E402
from nac_tile_router import whd_center  # noqa: E402
from qmp_client import QmpClient, QmpError, connect as qmp_connect  # noqa: E402

DEFAULT_OVERLAY = ROOT / 'emulator-rt/images/nac-instant.qcow2'
DEFAULT_TAG = 'nacready'
SMOKE_TAG = 'smoke'
DEFAULT_EVIDENCE = ROOT / 'evidence/instant-boot-2026-11-28'
CAROUSEL_MARKER = 'NAC_RT_COMBINED_CAROUSEL_READY'
# HOME is the stock vehicle input command 0x20, delivered through the guest
# mailbox: ClientBroker sltForceInputNotification(V:s:HMIInternalApplication,
# i:32). The guest broker must answer REPLY ok and the HMI must then run its own
# requestShow(HMI_2115/MenuPopup_GeneralMenuLogic). No screen click is involved:
# (120,150) is the notification/settings icon area, not a HOME control.
HOME_CMD = 'sh /tmp/nac/nac-home-cmd.sh 32'
HOME_CMD_SENT = 'NAC_TILE_HOME_CMD sent=1'
HOME_CMD_FAILED = 'NAC_TILE_HOME_CMD sent=0'
HOME_SHOW_MARKER = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
HOME_GUEST_MARKER = 'NAC_TILE_HOME_GUEST'   # host-router HOME, not used (no click)
HOME_WAIT_S = 45.0          # SIX_HOME_WAIT=40 in the apps lane
APP_FRAME_WAIT_S = 180.0    # app start under TCG/SMP=4 (apps lane allows 240 s)
# Stream parking (capture barrier, review 7b015b5): the bridge closes its
# socket while /tmp/nac/stream-park exists and reconnects + re-sends the cached
# frame when the host removes it after the restore.
PARK_FILE = '/tmp/nac/stream-park'
PARK_MARKER = 'NAC_RT_STREAM_PARKED'
UNPARK_MARKER = 'NAC_RT_STREAM_UNPARKED'
# Post-restore release of a parked capture (2026-11-29): the restored UART
# delivers nothing, so the bridge also listens on its own probe port while
# parked and unparks on one byte 0x01, and (opt-in) releases itself after
# NAC_RT_STREAM_PARK_AUTO_S seconds. The probes below drive both alternates.
PARK_RELEASE_MARKER = 'NAC_RT_STREAM_PARK_RELEASE'
PARK_UNPARK_PROBE = 'NAC_RT_STREAM_UNPARKED reason=probe'
PARK_UNPARK_TIMER = 'NAC_RT_STREAM_UNPARKED reason=timer'
PARK_AUTO_DEFAULT_S = 60          # bridge default when it is parked and unset
PARK_RELEASE_DEADLINE_S = 25.0    # accept a probe->timer gap up to this
PARK_WAIT_S = 20.0
PROGRESS_HEARTBEAT_S = 10.0       # in-progress JSON refresh interval
# Post-restore probe pacing. The guest's listener is only up once its park
# window runs again after the restore, so the probe MUST be repeated: one
# attempt at t=0 is always refused (resume-1, 2026-11-29).
RELEASE_PROBE_SPACING_S = 0.5
RELEASE_PROBE_RESEND_S = 2.0     # re-send an ACCEPTED probe until the release is proven
RELEASE_PROBE_BUDGET_S = 30.0
CONSOLE_UNPARK_RESEND_S = 10.0   # re-deliver the mailbox unpark until proven
FRAME_NONBLACK_MIN = 10000       # carousel frame has far more nonblack pixels
APP_NONBLACK_MIN = 8000          # six_tile_witness media threshold
RESTORE_BUDGET_S = 5.0           # review: <=5 s to a current-generation input-ready carousel
# Fleet slot policy (brief 2026-11-29): up to three concurrent QEMUs, slot N
# shifts every 55xx port by 100*(N-1). Every number comes from the ONE map,
# tools/qemu_slots.py -- an explicit IB_PORTS wins there, then the gate's
# NAC_QEMU_SLOT, then the lane's NAC_QEMU_SLOT_PREF, then slot 1.
STREAM_KEYS = ('hmi', 'media', 'nav', 'settings', 'phone', 'apps', 'drive')


def slot_number() -> int:
    """1..3; the resolver's 0 ("legacy") means slot 1."""
    return qemu_slots.resolve_slot() or 1


def port_base() -> int:
    return qemu_slots.port_for('hmi', slot_number())


def lane_ports() -> list[int]:
    return qemu_slots.slot_ports(slot_number())


def stream_names() -> str:
    return qemu_slots.stream_names(slot_number())


def park_probe_port_now() -> int:
    """Probe port for this slot: inside the slot block, never the next slot."""
    return qemu_slots.probe_port(slot_number())


# ONE pinned launch profile for capture, headless resume and visible resume
# (review 7b015b5 fix 1: run-real.sh --resume/--snapshot import exactly this
# via `--mode export-profile`; interactive resume is validated against the
# manifest written at capture time).
def _pinned_smp() -> str:
    raw = str(os.environ.get('NAC_RT_SMP', '4')).strip()
    return raw if raw in ('1', '2', '3', '4') else '4'


PINNED_PROFILE = {
    'NAC_RT_W': '1920', 'NAC_RT_H': '720',
    # SMP is pinned PER RUN: the fleet's parallel window (three concurrent
    # QEMUs) asks for NAC_RT_SMP=1, and the capture + its resumes must agree.
    # Whatever this resolves to is recorded in the manifest and re-checked.
    'NAC_RT_SMP': _pinned_smp(), 'NAC_RT_MEM': '1G', 'NAC_RT_NO_TABLET': '1',
    'NAC_RT_AEC_DEBUG': '1',
    'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
    'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
    'NAC_RT_PEUGEOT_WELCOME': '1', 'NAC_RT_SUPPRESS_ONOFF': '1',
    'NAC_RT_PAYLOAD_MENU': '0', 'NAC_RT_NAVIGATE': '0', 'NAC_RT_WHDSHELL': '0',
    'NAC_RT_SIDEBAR_SETTINGS_APP': '0', 'NAC_RT_APPS': 'auto',
    'NAC_RT_DBUS_TRACE': '0', 'NAC_RT_DLT': '0',
    # The bridge's park markers (NAC_RT_STREAM_PARKED/UNPARKED/PARK_LISTEN/
    # PARK_RELEASE) go to the guest-local HMI log while HMI_TAIL=0, so a
    # post-restore diagnosis cannot see whether the listener ever bound or
    # whether the probe byte arrived (resume-1, 2026-11-29: guest alive, 27
    # stream generations, no frame, and no way to tell why). Opt in with
    # NAC_INSTANT_HMI_TAIL=1: it is part of the pinned profile, so the capture
    # and its resumes must agree, and the console then carries the markers.
    'NAC_RT_HMI_TAIL': '1' if os.environ.get('NAC_INSTANT_HMI_TAIL') == '1' else '0',
    'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1', 'NAC_RT_DBUS_WATCH': '1',
    # data/control fixtures the shipped apps need (six_tile_witness lane)
    'NAC_RT_SEED_RCT': '1', 'NAC_W1_ONCE': '1',
    'NAC_RT_TILE_LUC_SET_APP': '1', 'NAC_RT_APP_SERVICES': '1',
    'NAC_W1_BROKER_HOOK': '1', 'NAC_TILE_MAX_APPS': '2',
    # apps-lane launcher prerequisites (notes/apps-2026-11-28.md): the tile
    # launcher only arms after a stock sltMainScreenActive reply=ok, which
    # needs the HMI LUC seed, the fake RCT units and the systemd shim.
    'NAC_RT_SEED_HMI_LUC': '1', 'NAC_RT_FAKE_UNITS': '1',
    'NAC_RT_SYSTEMD_SHIM': '1',
    # Capture barrier: ON again, now with a release that does not depend on
    # guest input. A parked capture holds no live TCP fd (so an idle HMI can
    # never restore onto a dead slirp peer: the create-3 create-4 flake), and
    # after -loadvm the bridge is released by (1) the serial-ACK probe: one
    # byte 0x01 on its own probe port (NAC_RT_STREAM_PARK_PORT, default stream
    # port + 100; host side ViewerServer.probe_stream_release), or (2) its
    # bridge-internal timer NAC_RT_STREAM_PARK_AUTO_S (0 here: the probe owns
    # the normal path, the timer is measured by its own run). 60 was the
    # bridge default; the harness sets the knob explicitly so a capture is
    # self-documenting and the manifest records it.
    'NAC_RT_STREAM_PARK': '1',
    'NAC_RT_STREAM_PARK_AUTO_S': '0',
}

STATE: dict = {}


# ---------------------------------------------------------------- evidence ---
def json_safe(value):
    """Recursively convert a value into something json.dumps() accepts.

    The witness keeps a Python ``set`` of HMI stream generations. One such set
    inside ``phases`` made json.dumps() raise at the very end of a run, so the
    evidence JSON was silently lost (smoke-1, 2026-11-28). Every evidence field
    now passes through here: sets/frozensets become sorted lists, Paths become
    strings, bytes become hex, and non-finite floats become None.
    """
    if value is None or isinstance(value, (bool, int, str)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted((json_safe(v) for v in value), key=repr)
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (bytes, bytearray)):
        return value.hex()
    return str(value)


def _liveness_kind(mode: str, no_click: bool) -> dict:
    """What this run could have proved if it had reached its last stage.

    Recorded on every evidence JSON so a missing verdict is never read as a
    capability: a timing-only resume (``--no-click``) can never open a tile and
    a cold reference run never saves a snapshot, regardless of liveness.
    """
    return {
        'kind': 'timing-only' if (mode == 'resume' and no_click) else mode,
        'interaction_required': mode in ('resume', 'smoke') and not no_click,
        'snapshot_written': mode in ('create', 'smoke'),
        'guest_output_required_for_verdict': False,
        'host_side': 'QMP query-status + viewer listener counters (instant_liveness)',
    }


def _safe_liveness_summary() -> dict | None:
    lv = STATE.get('liveness')
    if lv is None:
        return None
    try:
        return lv.summary(None)
    except Exception as exc:  # noqa: BLE001 - the fallback JSON must exist
        return {'error': f'{type(exc).__name__}: {exc}'}


def _spy_owns_monitor(argv) -> bool:
    """True when a spied Popen may own the liveness monitor (W88 fix).

    Only the lane launcher (the qemu_rt3.py child) and a real QEMU boot may
    re-base STATE['liveness'] / STATE['t_qemu']. Probes -- `qemu-system-arm
    --version` from bench_boot.host_snapshot() (spawned by every
    write_progress heartbeat), pgrep, prepare_rt -- exit in ~0.1 s and used to
    make the monitor declare a false 'qemu-died' (w88-smoke-1, 2026-12-18:
    QMP still answered "running" while the probe's monitor reported EXITED).
    """
    argv = [str(a) for a in argv]
    joined = ' '.join(argv)
    if any('qemu_rt3.py' in a for a in argv):
        return True
    return bool(argv) and 'qemu-system' in argv[0] and '--version' not in joined


def write_progress(stage: str, extra: dict | None = None) -> None:
    """Persist WHERE the run is, so a killed run still leaves its stage.

    create-5 (2026-11-29) was SIGKILLed at the 25-minute wrapper deadline while
    the guest entry line was still being typed; SIGKILL cannot be caught, the
    SIGTERM recorder never ran, and the evidence file (written only at exit)
    did not exist at all -- the laner could see a console but not a stage. This
    writes the same evidence path early and again whenever the stage changes or
    every HEARTBEAT_S, and never overwrites a finished run's JSON.
    """
    if STATE.get('finished'):
        return
    path = STATE.get('evidence_path')
    if path is None:
        return
    now = time.monotonic()
    last = STATE.get('_progress_at')
    if extra is None and last is not None and now - last < PROGRESS_HEARTBEAT_S:
        if stage == STATE.get('_progress_stage'):
            return
    STATE['_progress_at'] = now
    STATE['_progress_stage'] = stage
    con = console()
    # Cached per run: host_snapshot() spawns `qemu --version` and the old
    # per-heartbeat call both wasted a process spawn every heartbeat and
    # (through the Popen spy) re-bound the liveness monitor to that
    # short-lived probe -- the w88-smoke-1 false 'qemu-died'.
    host = STATE.get('_host_snapshot')
    if host is None:
        host = STATE['_host_snapshot'] = bench_boot.host_snapshot()
    data = {
        'mode': STATE.get('mode'), 'label': STATE.get('label'),
        'tag': STATE.get('tag'), 'overlay': str(STATE.get('overlay') or ''),
        'loadvm': os.environ.get('NAC_RT_LOADVM'),
        'reason': 'in-progress', 'stage': stage,
        'elapsed_s': (round(now - STATE['t_qemu'], 2)
                      if STATE.get('t_qemu') else None),
        'run_dir': STATE.get('run_dir'),
        'gate_wait_seconds': round(STATE.get('gate_wait', 0.0), 1),
        'gate_owner': (f"wrapper(qemu_gate.sh) pid {STATE['gate_nested'].get('pid')}"
                       if STATE.get('gate_nested') else 'in-process'),
        'port_wait_seconds': round(STATE.get('port_wait', 0.0), 1),
        'console_bytes': len(con),
        'console_tail': con[-2000:],
        'env': bench_boot.env_snapshot(os.environ),
        'host': host,
        'vehicle_tested': False, 'installable': False,
        'note': 'in-progress: this run had not finished when the JSON was last '
                'written; a later write replaces it',
        'written': time.strftime('%Y-%m-%dT%H:%M:%S'),
    }
    if extra:
        data.update(extra)
    write_evidence(Path(path), data)


def write_evidence(path: Path, data: dict) -> str | None:
    """Write one evidence JSON; never raises, returns an error string or None.

    Called on every exit path (normal finish, witness exception, the
    launcher's uncaught fallback and the portable gate keeper) so a run can
    never end without its evidence file. Every write carries the same
    envelope: the honesty flags and the liveness kind of the run, so no
    consumer can read a silent/failed run as a capability.
    """
    data = dict(data)
    data.setdefault('vehicle_tested', False)
    data.setdefault('installable', False)
    data.setdefault('finished', time.strftime('%Y-%m-%dT%H:%M:%S'))
    if 'liveness' not in data:
        mode = data.get('mode')
        data['liveness'] = _liveness_kind(str(mode or ''), bool(data.get('no_click')))
    data.setdefault('host_liveness', _safe_liveness_summary())
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(json_safe(data), indent=2, allow_nan=False) + '\n')
        return None
    except (OSError, TypeError, ValueError) as exc:
        err = f'{type(exc).__name__}: {exc}'
        print(f'instant: evidence write failed for {path}: {err}', file=sys.stderr, flush=True)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({
                'mode': json_safe(data.get('mode')),
                'label': json_safe(data.get('label')),
                'reason': json_safe(data.get('reason')),
                'evidence_write_error': err,
            }, indent=2) + '\n')
        except (OSError, TypeError, ValueError):
            pass
        return err


# ---------------------------------------------------------------- overlay ---
def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 22), b''):
            h.update(chunk)
    return h.hexdigest()


def ensure_overlay(overlay: Path, *, create: bool) -> None:
    """Create the qcow2 overlay over the read-only base if missing.

    qemu-img opens the backing file read-only, so the firmware image is never
    written; all guest writes (and the internal savevm snapshot) land in the
    overlay. The overlay lives under emulator-rt/images/ (gitignored).
    """
    if overlay.exists():
        return
    if not create:
        raise SystemExit(f'{overlay} does not exist; create it with:\n'
                         f'  python3 tools/instant_boot.py --mode create\n'
                         f'(or: qemu-img create -f qcow2 -b {qemu_rt3.ROOTFS_SD} '
                         f'-F raw {overlay})')
    overlay.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['qemu-img', 'create', '-f', 'qcow2', '-b', str(qemu_rt3.ROOTFS_SD),
                    '-F', 'raw', str(overlay)], check=True)
    info = subprocess.run(['qemu-img', 'info', '--backing-chain', str(overlay)],
                          capture_output=True, text=True, check=True).stdout
    if str(qemu_rt3.ROOTFS_SD) not in info:
        raise SystemExit(f'overlay {overlay} is not backed by {qemu_rt3.ROOTFS_SD}:\n{info}')


def snapshot_list(overlay: Path) -> str:
    out = subprocess.run(['qemu-img', 'snapshot', '-l', str(overlay)],
                         capture_output=True, text=True)
    return out.stdout + out.stderr


def snapshot_present(overlay: Path, tag: str) -> bool:
    return bool(re.search(rf'\b{re.escape(tag)}\b', snapshot_list(overlay)))


# --------------------------------------------------------------- manifest ---
def qemu_version_line() -> str:
    out = subprocess.run(['qemu-system-arm', '--version'],
                         capture_output=True, text=True, check=True).stdout
    return out.splitlines()[0].strip()


def manifest_path(overlay: Path) -> Path:
    return overlay.parent / (overlay.stem + '.manifest.json')


def build_manifest(overlay: Path, tag: str) -> dict:
    """The one launch manifest every instant-boot run must match (fix 1)."""
    initrd = qemu_rt3.RT / 'rt.cpio.gz'
    return {
        'schema': 1,
        'tag': tag,
        'created': time.strftime('%Y-%m-%dT%H:%M:%S'),
        'qemu': qemu_version_line(),
        'machine': 'sabrelite',
        'accel': 'tcg,thread=multi',
        'smp': os.environ.get('NAC_RT_SMP', '1'),
        'mem': os.environ.get('NAC_RT_MEM', '1G'),
        'tablet': os.environ.get('NAC_RT_NO_TABLET') != '1',
        'rootfs_base': str(qemu_rt3.ROOTFS_SD),
        'rootfs_base_sha256': sha256_of(qemu_rt3.ROOTFS_SD),
        'overlay': str(overlay),
        'kernel': str(qemu_rt3.IMG / 'zImage'),
        'kernel_sha256': sha256_of(qemu_rt3.IMG / 'zImage'),
        'dtb': str(qemu_rt3.IMG / 'board-rt.dtb'),
        'dtb_sha256': sha256_of(qemu_rt3.IMG / 'board-rt.dtb'),
        'initrd': str(initrd),
        'initrd_sha256': sha256_of(initrd),
        'slot': slot_number(),
        'ports': ','.join(str(p) for p in lane_ports()),
        'stream_names': stream_names(),
        'probe_port': park_probe_port_now(),
        'profile': dict(PINNED_PROFILE),
    }


def verify_manifest(overlay: Path, tag: str) -> tuple[dict, list]:
    """Check the current launch against the captured manifest.

    Returns (manifest, failures). A non-empty failures list means the restore
    must be refused (review: reject version/topology/hash mismatch before load).
    """
    mp = manifest_path(overlay)
    failures: list[str] = []
    if not mp.is_file():
        return {}, [f'no manifest at {mp}; re-create the snapshot '
                    f'(python3 tools/instant_boot.py --mode create --label <name>)']
    manifest = json.loads(mp.read_text())
    if manifest.get('tag') != tag:
        failures.append(f'manifest tag {manifest.get("tag")!r} != requested {tag!r}')
    if manifest.get('qemu') != qemu_version_line():
        failures.append(f'qemu version changed: {manifest.get("qemu")!r} -> {qemu_version_line()!r}')
    # topology is pinned by PINNED_PROFILE (lane_env forces it), so the manifest
    # must equal the pinned profile; ambient env drift is reported separately
    pinned_smp = PINNED_PROFILE['NAC_RT_SMP']
    pinned_mem = PINNED_PROFILE['NAC_RT_MEM']
    pinned_tablet = PINNED_PROFILE['NAC_RT_NO_TABLET'] != '1'
    if str(manifest.get('smp')) != pinned_smp:
        failures.append(f'smp: manifest {manifest.get("smp")!r} != pinned {pinned_smp!r} '
                        f'(re-run with NAC_RT_SMP={manifest.get("smp")!r}: the captured '
                        f'VM was saved with that CPU count)')
    if str(manifest.get('mem')) != pinned_mem:
        failures.append(f'mem: manifest {manifest.get("mem")!r} != pinned {pinned_mem!r}')
    if bool(manifest.get('tablet')) != pinned_tablet:
        failures.append(f'tablet: manifest {manifest.get("tablet")} != pinned {pinned_tablet}')
    for k, v in (manifest.get('profile') or {}).items():
        if PINNED_PROFILE.get(k) != v:
            failures.append(f'profile {k}: manifest {v!r} != pinned {PINNED_PROFILE.get(k)!r}')
    # Fleet slot policy: the capture and the resume must be on the same slot,
    # because the same ports and the same park probe port are baked into it.
    if manifest.get('slot') != slot_number():
        failures.append(f"slot: capture {manifest.get('slot')!r} != this run "
                        f"{slot_number()!r} (pin the capture's slot with "
                        f"NAC_QEMU_SLOT_PREF={manifest.get('slot')!r})")
    if manifest.get('probe_port') not in (None, park_probe_port_now()):
        failures.append(f"probe_port: capture {manifest.get('probe_port')!r} != "
                        f"this slot's {park_probe_port_now()!r}")
    base_sha = sha256_of(qemu_rt3.ROOTFS_SD)
    if manifest.get('rootfs_base_sha256') != base_sha:
        failures.append('rootfs-sd.img sha256 changed since capture')
    initrd = qemu_rt3.RT / 'rt.cpio.gz'
    if manifest.get('initrd_sha256') != sha256_of(initrd):
        failures.append('rt.cpio.gz sha256 changed since capture (rebuild changed the runtime)')
    info = subprocess.run(['qemu-img', 'info', '--backing-chain', str(overlay)],
                          capture_output=True, text=True).stdout
    if str(qemu_rt3.ROOTFS_SD) not in info:
        failures.append(f'overlay {overlay} is no longer backed by {qemu_rt3.ROOTFS_SD}')
    if not snapshot_present(overlay, tag):
        failures.append(f'overlay has no snapshot tag {tag!r}:\n{snapshot_list(overlay)}')
    return manifest, failures


# ------------------------------------------------------------------- env ----
def lane_env(mode: str, overlay: Path | None, tag: str) -> dict:
    """run-real.sh combined-lane env + the ONE pinned profile; snapshot knobs per mode."""
    env = dict(os.environ)
    for key in ('NAC_RT_DISK_OVERLAY', 'NAC_RT_LOADVM'):
        env.pop(key, None)
    for key, value in PINNED_PROFILE.items():
        env[key] = value  # pinned, not setdefault: ambient drift must not happen
    # Slot-derived ports, pinned the same way: the capture records them in the
    # manifest and a resume on another slot is refused (topology, not luck).
    env['NAC_RT_PORT'] = str(port_base())
    env['NAC_RT_HMI_PORT'] = str(port_base())
    env['NAC_RT_STREAM_PARK_PORT'] = str(park_probe_port_now())
    env['NAC_QEMU_SLOT'] = str(slot_number())
    if mode in ('create', 'resume') and overlay is not None:
        env['NAC_RT_DISK_OVERLAY'] = str(overlay)
    if mode == 'resume':
        env['NAC_RT_LOADVM'] = tag
    return env


# Bare guest knobs the instant-boot lane may carry. The guest reads them as
# BARE names (hmi-start.sh compares ${NAC_PROFILE_DET:-0}; the profile stub
# getenv()s the same spelling) and qemu_rt3 forwards them verbatim by exact
# name (pinned by tests/test_b8_det_forwarding.py). They are NOT NAC_RT_*
# names, so the lane_env -> os.environ filter in main() must name them
# explicitly: a bare knob dropped there is measured "off" in the guest (the
# run7/8 and B15 inert-knob class). Opt-in only: unset keeps the guest
# default (0), and bench_boot.env_snapshot records them in the evidence.
BARE_LANE_PASSTHROUGH = ('NAC_PROFILE_DET', 'NAC_PROFILE_MOCK_OP1_TICKS',
                         'NAC_PROFILE_MOCK_OP2_TICKS')


def lane_env_forwarded_keys(env):
    """The lane_env entries main() may push into os.environ for the launch.

    NAC_RT_* plus the gate hold plus the explicit bare guest knobs above.
    Anything else (generic host environment) stays out of the launch env.
    """
    return {k: v for k, v in env.items()
            if k.startswith('NAC_RT_') or k == 'NAC_QEMU_GATE_HELD'
            or k in BARE_LANE_PASSTHROUGH}


# ------------------------------------------------------ in-band release -----
# Why this exists (2026-12-01, B7): the restored UART delivers nothing and the
# guest-side park markers go to an HMI log tailed only onto that UART, so a
# resume could not tell "park latched" from "release fired" (resume-1/2 on the
# sandbox: probe accepted on attempt 2, 0 console bytes, no frame).
# Order of transports after -loadvm, each recorded with its exact timing:
#   1. CLI ATTEMPT on the stream socket (claim A): the bridge says whether the
#      park is latched and its probe listener bound. Silence or a refusal here
#      means the carrier/socket is not usable (that is the resume-1 signature).
#   2. CLI RELEASE, only when 1 answered: releases the park with no guest input.
#   3. probe port 0x01 (the old path) only when 1 did NOT answer, so a release
#      can still come from a guest whose stream socket is gone.
#   4. CLI DIRECT (attribution only): "did my release start the input thread
#      that would have run it". A resuming guest answers even though the
#      pre-load input thread is long gone; a live guest answers only after the
#      bridge started it. This is how a rewound-fd / dead-listener result is
#      told apart from a real release.
# B8 boot lottery (2026-12-01): on this host roughly every second boot never
# sees org.ovip.uifwk, so no carousel, and the attempt yields nothing (f3
# create-1: console frozen at 28,931 bytes for 20 min after guest entry). A
# stalled attempt is a no-claim, never a result; the retry is labelled and
# lands in its own evidence file (instant-<mode>-<label>-attempt2.json).
STALL_S = float(os.environ.get('IB_STALL_S', '420'))   # no carousel by then = stall
BOOT_RETRIES = int(os.environ.get('IB_BOOT_RETRIES', '2'))
RELEASE_ORDER_START_S = 0.5      # first CLI attempt (QEMU restoring)
RELEASE_ORDER_SPACING_S = 2.0    # one CLI exchange per connection, paced
RELEASE_ORDER_BUDGET_S = 20.0    # CLI ATTEMPT budget before the probe fallback
PROBE_FALLBACK_S = 3.0           # probe only after this long without an answer
DIRECT_FOLLOWUP_S = 6.0          # CLI DIRECT after a timer release


def advance_diag_release(info: dict, server, now: float) -> None:
    """Drive the in-band release policy once per witness poll (never blocks)."""
    if not diag_enabled() or info.get('released'):
        return
    t_qemu = STATE.get('t_qemu', now)
    ev = info.setdefault('inband', {
        'enabled': True, 'order': 'cli-attempt -> cli-release (else probe -> timer)',
        'attempts': [], 'releases': [], 'direct': [],
    })
    t0 = info.get('t_start_inband', t_qemu)
    if not ev.get('link_before_restore'):
        ev['link_before_restore'] = getattr(server, 'link_state', lambda n: {})('hmi')
        print(f'INSTANT release: stream liveness at restore {ev["link_before_restore"]}',
              flush=True)

    def record(kind, entry):
        ev[kind].append(entry)

    # ----- attempt: is the park latched on the stream channel at all? ------
    if not ev.get('attempt_done'):
        if now - t0 >= RELEASE_ORDER_START_S and (
                not ev['attempts'] or
                time.monotonic() - ev.get('t_last_attempt', 0.0) >= RELEASE_ORDER_SPACING_S):
            if now - t0 > RELEASE_ORDER_BUDGET_S:
                ev['attempt_done'] = True
                ev['attempt_exhausted'] = True
                print(f'INSTANT release: CLI ATTEMPT never answered in '
                      f'{RELEASE_ORDER_BUDGET_S:.0f}s -> carrier is dead, falling '
                      f'back to the probe port', flush=True)
            else:
                ev['t_last_attempt'] = time.monotonic()
                ans = server.cli_send('hmi', 1)
                entry = {'t_s': round(now - t_qemu, 3), 'sent': ans.get('sent'),
                         'answered': ans.get('answered'),
                         'answer': ans.get('answer'), 'error': ans.get('error')}
                record('attempts', entry)
                if ans.get('answered'):
                    ev['attempt_done'] = True
                    info['claim_carrier'] = 'stream-carrier-alive'
                    print(f'INSTANT release: CLAIM-A carrier alive, CLI answered at '
                          f'{entry["t_s"]:.2f}s parked={entry["answer"].get("parked")} '
                          f'listen={entry["answer"].get("listen_bound")} '
                          f'own={entry["answer"].get("own_connects")} '
                          f'tcp={entry["answer"].get("tcp_state_name")}', flush=True)
                elif ans.get('error') == 'not connected':
                    # No stream socket at all in this fresh process: the
                    # restore is complete, just nobody connected yet.
                    if now - t0 > RELEASE_ORDER_BUDGET_S:
                        ev['attempt_done'] = True
                        ev['attempt_exhausted'] = True
                        info['claim_carrier'] = 'no-stream-socket'
                        print('INSTANT release: no guest stream socket in '
                              f'{RELEASE_ORDER_BUDGET_S:.0f}s after -loadvm', flush=True)
                elif entry['sent']:
                    # A connection exists but no NACR came back: the bridge is
                    # not serving this socket (an ACK-only restored connection
                    # refuses the probe answer exactly like a NAT/filter).
                    ev['conn_without_answer'] = ev.get('conn_without_answer', 0) + 1
                    info.setdefault('unanswered_connections', []).append(entry)

    # ----- release: in-band first (answered attempt), else the probe --------
    answered = [a for a in ev['attempts'] if a.get('answered')]
    if answered and not ev.get('release_done'):
        ans = answered[-1]['answer'] or {}
        if ans.get('parked') in (0, None) and not ans.get('park_wanted'):
            ev['release_done'] = True
            ev['release_mode'] = 'none-needed'
            info['mode'] = 'cache-or-direct'
            print('INSTANT release: bridge reports NOT PARKED (cli) at '
                  f'{answered[-1]["t_s"]:.2f}s', flush=True)
        elif time.monotonic() - ev.get('t_last_release', 0.0) >= RELEASE_ORDER_SPACING_S:
            ev['t_last_release'] = time.monotonic()
            r = server.cli_send('hmi', 2)
            entry = {'t_s': round(now - t_qemu, 3), 'sent': r.get('sent'),
                     'answered': r.get('answered'), 'answer': r.get('answer'),
                     'error': r.get('error')}
            record('releases', entry)
            if r.get('answered'):
                ev['release_done'] = True
                ev['release_mode'] = 'cli-inband'
                info['mode'] = 'cli-inband'
                info['cli_release_at_s'] = entry['t_s']
                print(f'INSTANT release: CLI RELEASE answered at {entry["t_s"]:.2f}s '
                      f'releases={entry["answer"].get("releases")} '
                      f'parked={entry["answer"].get("parked")} -> waiting for the '
                      f'fresh frame', flush=True)
                ev['t_direct_after'] = now
            elif len(ev['releases']) >= 3:
                ev['release_done'] = True
                ev['release_mode'] = 'cli-unanswered'
                info['unanswered_release'] = True
                print('INSTANT release: CLI RELEASE sent 3x with no answer: '
                      'the socket accepts writes but nothing reads them', flush=True)
    # ----- carrier readback: the sidecar socket, sampled while waiting ------
    sampling = (ev['attempts'] and not ev.get('attempt_done')) or \
               (ev.get('attempt_exhausted') and not info.get('probe', {}).get('sent'))
    if sampling and now - ev.get('t_last_sample', -1e9) >= SIDECAR_SAMPLE_S:
        ev['t_last_sample'] = now
        ev.setdefault('sidecar', []).append(sidecar_sample(server))
    # ----- probe fallback (attempt exhausted, or a release went unanswered) --
    probe_done = info.get('probe', {}).get('sent')
    if (ev.get('attempt_exhausted') or info.get('unanswered_release')) and not probe_done:
        if not answered:
            info['claim_carrier'] = info.get('claim_carrier') or 'stream-silent'
        if now - t0 > PROBE_FALLBACK_S:
            release_parked(info, server)   # the existing, recorded probe path
    # ----- DIRECT: attribution of the release that fired --------------------
    if ev.get('release_mode') in ('cli-inband', 'none-needed') and ev.get('t_direct_after') \
            and now - ev['t_direct_after'] >= DIRECT_FOLLOWUP_S and not ev.get('direct_done'):
        ev['direct_done'] = True
        d = server.cli_send('hmi', 3)
        record('direct', {'t_s': round(now - t_qemu, 3), 'sent': d.get('sent'),
                          'answered': d.get('answered'), 'answer': d.get('answer'),
                          'error': d.get('error')})
        if d.get('answered'):
            ev['direct_answer'] = d.get('answer')


# -------------------------------------------------------------- witness -----
def queue_guest_command(command: str, run_dir=None) -> Path:
    """Write one command into the guest mailbox (qemu_rt3 delivers it).

    The mailbox is the bounded host->guest control path that does NOT use the
    stream socket: `_watch_extra` types the line on the serial console.
    """
    d = run_dir if run_dir is not None else STATE.get('run_dir')
    if not d:
        raise OSError('no run directory yet; the guest mailbox is not available')
    path = Path(d) / 'extra.cmd'
    path.write_text(command + '\n')
    return path


def requeue_console_unpark(info: dict, out=None) -> None:
    """Re-deliver the console unpark command (Wave 3I).

    _watch_extra (tools/qemu_rt3.py) types a mailbox command only when
    extra.cmd CHANGES, so a command typed while the guest was frozen is never
    re-delivered (Wave 3I runs 1-2: the unpark was queued at loadvm, the guest
    never executed, no echo ever appeared). Re-queue `rm -f /tmp/nac/stream-park`
    with a retry-counter comment every CONSOLE_UNPARK_RESEND_S until the release
    is proven; the command is idempotent, so re-typing it on a live guest is
    harmless. Callers must gate this on the Interaction's wait_input stage so a
    re-queue can never clobber a pending HOME command in the same mailbox file.
    """
    out = out or sys.stdout
    if info.get('released') or info.get('gave_up'):
        return
    now = time.monotonic()
    if now - info.get('t_console_resent', info.get('t_start', now)) < CONSOLE_UNPARK_RESEND_S:
        return
    retries = info.get('console_retries', 0) + 1
    info['console_retries'] = retries
    info['t_console_resent'] = now
    try:
        queue_guest_command(f'rm -f {PARK_FILE} # unpark retry {retries}')
        print(f'INSTANT unpark: console command re-queued (retry {retries})',
              file=out, flush=True)
    except (OSError, TypeError) as exc:
        info['console_requeue_error'] = f'{type(exc).__name__}: {exc}'


def park_enabled() -> bool:
    """The capture barrier only runs when the bridge latch is pinned on.

    With NAC_RT_STREAM_PARK != '1' the bridge never parks (no ack can ever
    arrive BY DESIGN), so the driver must skip the park stage entirely and
    record a deliberate skip marker instead of a park-failed.
    """
    return os.environ.get('NAC_RT_STREAM_PARK') == '1'


def park_request(out=None) -> dict:
    """Start the capture barrier: queue the park command (non-blocking).

    The bridge's own NAC_RT_STREAM_PARKED marker lands in the guest-local HMI
    log (hmi-start.sh redirects the HMI's stderr there; NAC_RT_HMI_TAIL=0 keeps
    it off the UART), so the console can never confirm the park. The honest
    host-side acknowledgement is the effect: the HMI connection DROPS (EOF at
    the viewer) — which the WITNESS LOOP must observe, i.e. the park wait has
    to stay inside the poll loop and never block it (a blocking 20 s wait never
    ran server.poll(), so the EOF was invisible and smoke-5/6 reported
    park-failed while the bridge may have been parked all along).
    """
    out = out or sys.stdout
    info: dict = {'requested': True, 'command': f'touch {PARK_FILE}',
                  'parked': False, 'seconds': 0.0,
                  'ack': 'hmi-socket-dropped', 't_request': time.monotonic()}
    try:
        queue_guest_command(f'touch {PARK_FILE}')
    except (OSError, TypeError) as exc:
        info['error'] = f'{type(exc).__name__}: {exc}'
        print(f'INSTANT park: mailbox error {info["error"]}', file=out, flush=True)
    return info


def park_poll(info: dict, server) -> str | None:
    """Advance the park stage once per poll(); 'parked'/'failed'/None."""
    if info.get('parked'):
        return 'parked'
    hmi = hmi_stream(server)
    if hmi is not None and getattr(hmi, 'conn', None) is None:
        info['parked'] = True
        info['seconds'] = round(time.monotonic() - info['t_request'], 2)
        print(f'INSTANT park: parked=True dt={info["seconds"]:.2f}s '
              f'ack=hmi-socket-dropped', flush=True)
        return 'parked'
    waited = time.monotonic() - info['t_request']
    if waited > PARK_WAIT_S:
        info['error'] = (f'hmi stream still connected {PARK_WAIT_S:.0f}s after the '
                         f'touch command (bridge latch not confirmed)')
        print(f'INSTANT park: parked=False dt={waited:.2f}s {info["error"]}',
              flush=True)
        return 'failed'
    return None


def unpark_stream(out=None) -> dict:
    """Release the capture barrier after a restore (guest reconnects itself).

    This is the CONSOLE path. It is kept because a parked guest that does read
    its console must be releasable that way too, but it is never the only
    attempt: `release_parked` runs it alongside the input-independent probe.
    """
    out = out or sys.stdout
    info: dict = {'command': f'rm -f {PARK_FILE}', 'sent': False}
    try:
        queue_guest_command(f'rm -f {PARK_FILE}')
        info['sent'] = True
    except (OSError, TypeError) as exc:
        info['error'] = f'{type(exc).__name__}: {exc}'
    print(f'INSTANT unpark: sent={info["sent"]} {info.get("error") or ""}'.rstrip(),
          file=out, flush=True)
    return info


def park_probe_port(server) -> int | None:
    """The bridge's probe port for this viewer's HMI stream.

    The bridge listens on macOS's slirp NSAppKitVirtualNetworkGateway address
    (the guest's 10.0.2.15) on port stream+50, or on NAC_RT_STREAM_PARK_PORT
    when the capture set it. Derived from the stream the viewer actually
    bound, never from a constant, so a lane on non-default ports still works.
    """
    port = getattr(server, 'stream_port', lambda name: None)('hmi')
    if not port:
        return None
    override = os.environ.get('NAC_RT_STREAM_PARK_PORT')
    if override not in (None, '', '0'):
        try:
            candidate = int(override)
        except ValueError:
            candidate = 0
        if 0 < candidate <= 65535:
            return candidate
    candidate = int(port) + qemu_rt3.PARK_PROBE_OFFSET
    return candidate if candidate <= 65535 else None


def diag_enabled() -> bool:
    """In-band release CLI (NAC_INSTANT_RELEASE_DIAG=1, 2026-12-01).

    Makes the park observable over the stream channel itself: the host sends a
    NACR record on the live HMI socket and reads the bridge's own state back
    (parked/park_wanted/listener bound/own connects/TCP state) instead of a
    guest console that is dead after -loadvm. Without the knob the host
    behaves exactly as before (probe port only).
    """
    return os.environ.get('NAC_INSTANT_RELEASE_DIAG') == '1'


def sidecar_sample(server, name='hmi') -> dict:
    """One non-blocking readback of stream liveness via the sidecar socket.

    The carrier can die under loadvm even though the host process is alive and
    the listener is bound (no FIN ever arrives). Connecting to the guest-side
    bridge is the most direct evidence that the carrier works right now; a
    refusal means it does not. Read-only: connect + close, nothing sent.
    """
    port = getattr(server, 'stream_port', lambda n: None)(name) if server else None
    probe_port = park_probe_port(server) if server else None
    out = {'t': round(time.monotonic() - STATE.get('t_qemu', time.monotonic()), 3),
           'stream_port': port, 'probe_port': probe_port, 'stream': None, 'probe': None}
    for key, p in (('stream', port), ('probe', probe_port)):
        if not p:
            continue
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.3)
        try:
            sock.connect(('127.0.0.1', int(p)))
            out[key] = 'accepted'
        except OSError as exc:
            out[key] = type(exc).__name__
        finally:
            try:
                sock.close()
            except OSError:
                pass
    return out


def park_auto_seconds() -> int:
    """Release-timer budget as the CAPTURE set it (0 = timer disabled)."""
    raw = os.environ.get('NAC_RT_STREAM_PARK_AUTO_S')
    if raw in (None, '', '-1'):
        return PARK_AUTO_DEFAULT_S
    try:
        return max(0, int(raw))
    except ValueError:
        return PARK_AUTO_DEFAULT_S


def release_ports(server) -> str:
    """Host->guest release transports of the current viewer (evidence only)."""
    ports = getattr(server, 'stream_ports', {}) or {}
    return (f'console(none: restored UART), probe={park_probe_port(server)}, '
            f'slirp-forward={{tcp::{park_probe_port(server)}-:10.0.2.15:{park_probe_port(server)}}} '
            f'streams={ports}')


def release_cmd(server) -> str:
    """The exact guest-booted command that opens the probe transport.

    A guest-booted viewer (`./run-real.sh --resume`) owns the slirp, so it adds
    the hostfwd that lets the guest reach the probe port after a restore. With
    NAC_RT_LOADVM set it also pre-enables the guest bridge park so the resumed
    guest can be put into a parked window and released by the probe at all.
    """
    # run-real.sh --resume adds exactly this forward itself (NAC_QEMU_EXTRA,
    # plain-argument grammar of qemu_rt3.qemu_extra_args) and pre-enables the
    # guest park; the port is shown here for the record.
    #
    # With no server yet (the `or` branch) the port comes from the slot, not a
    # constant: 5655 is the slot-1 probe AND slot 2's HMI port, so a hardcoded
    # value would point a slot-2 lane at its own HMI listener.
    port = park_probe_port(server) or qemu_slots.probe_port(
        qemu_slots.resolve_slot())
    return (f"NAC_RT_STREAM_PARK_PORT={port} ./run-real.sh --resume "
            f"(forward host tcp::{port} -> guest 10.0.2.15:{port}, view-only)")


def release_parked(info: dict, server, out=None) -> str | None:
    """Advance the post-restore release once per poll; non-blocking.

    Order of attempts (all honest, all recorded):
      1. the console unpark command (sent at restore start, kept for the case
         where the restored UART does work);
      2. the serial-ACK probe: one byte 0x01 on the bridge's probe port, sent
         once as soon as the probe port answers (a connection at all proves
         the parked bridge is alive; it only LISTENS while parked);
      3. acceptance is guest-side and transport-independent: the first fresh
         HMI frame from the bridge's reconnect path (the caller checks that).
    Returns None while pending, or 'released'/'failed'.
    """
    out = out or sys.stdout
    if info is None:
        info = {}
    if info.get('released'):
        return 'released'
    now = time.monotonic()
    info.setdefault('t_start', now)
    if not info.get('probe'):
        port = park_probe_port(server)
        info['probe_port'] = port
        info['probe'] = server.probe_stream_release(port, label='serial-ack')
        p = info['probe']
        print(f'INSTANT release: probe port={port} sent={p.get("sent")} '
              f'{p.get("error") or ""}'.rstrip(), file=out, flush=True)
        info['t_last_probe'] = now      # pacing starts at the first attempt
        info['probe_attempts'] = 1
        if p.get('sent'):
            info['t_probe_sent'] = round(now - info['t_start'], 3)
        else:
            info['probe_first_error'] = p.get('error')
            info['t_first_probe_s'] = round(now - info['t_start'], 3)
    if info['probe'].get('sent'):
        # "sent" proves only the host-side connect+send (see
        # ViewerServer.probe_stream_release): a guest that is frozen at
        # delivery time swallows the byte, and the old code then NEVER re-sent
        # it (Wave 3I runs 1-2: probe accepted at loadvm+0.055 s while the
        # vCPU was frozen, probe_attempts stayed 1, no release ever fired).
        # Re-send paced until the caller proves the release with a fresh frame
        # (await_release_update sets info['released']) or the budget ends.
        if (not info.get('released') and not info.get('gave_up')
                and now - info['t_start'] < RELEASE_PROBE_BUDGET_S
                and now - info.get('t_probe_resent', info.get('t_last_probe', now))
                >= RELEASE_PROBE_RESEND_S):
            port = info.get('probe_port') or park_probe_port(server)
            info['probe_port'] = port
            result = server.probe_stream_release(port, timeout=0.5,
                                                 label='serial-ack-resend')
            info['probe_attempts'] = info.get('probe_attempts', 1) + 1
            info['probe_last'] = result
            info['t_probe_resent'] = now
            info['t_last_probe'] = now
            if result.get('sent'):
                info['probe'] = result
                info['t_probe_sent'] = round(now - info['t_start'], 3)
            print(f'INSTANT release: probe re-sent attempt '
                  f'{info["probe_attempts"]} sent={result.get("sent")} '
                  f't={now - info["t_start"]:.1f}s', file=out, flush=True)
        return None
    # The probe was refused. This is EXPECTED for a moment after a restore: the
    # bridge's listener lives inside the guest and is only bound once its park
    # window runs again (a restored fd is re-opened, and the guest has to
    # resume first). resume-1 (2026-11-29 22:0x) showed the consequence of
    # getting this wrong: the probe went out ONCE at t=0, was refused, and the
    # "retry" counter below only counted without re-sending, so the parked
    # bridge was never released while the guest stayed alive (27 HMI
    # generations, still no frame -- the bridge had the park latched and
    # send_frame_packet() refuses to send while parked).
    # So: really re-probe, paced, until the deadline. A refusal costs one
    # connect() and is recorded honestly; a success means the guest got 0x01.
    if info.get('gave_up'):
        return 'failed'
    spacing = RELEASE_PROBE_SPACING_S
    budget = RELEASE_PROBE_BUDGET_S
    attempts = info.setdefault('probe_attempts', 1)
    last = info.get('t_last_probe', 0.0)
    if now - info['t_start'] < budget and (now - last) >= spacing:
        port = info.get('probe_port') or park_probe_port(server)
        info['probe_port'] = port
        info['t_last_probe'] = now
        result = server.probe_stream_release(port, timeout=0.5, label='serial-ack-retry')
        attempts += 1
        info['probe_attempts'] = attempts
        info['probe_last'] = result
        if result.get('sent'):
            info['t_probe_sent'] = round(now - info['t_start'], 3)
            info['probe'] = result
            print(f'INSTANT release: probe ACCEPTED on attempt {attempts} '
                  f't={info["t_probe_sent"]}s (guest listener is up)', file=out, flush=True)
            return None
        info['probe_error_last'] = result.get('error')
        if attempts <= 3 or attempts % 10 == 0:
            print(f'INSTANT release: probe attempt {attempts} refused at '
                  f't={now - info["t_start"]:.1f}s', file=out, flush=True)
        return None
    if now - info['t_start'] >= budget:
        info['gave_up'] = True
        info['error'] = (f'probe port never accepted in {budget:.0f}s '
                         f'({info.get("probe_attempts")} attempts): '
                         f'{info.get("probe_error_last") or info["probe"].get("error")}')
        info['probe_gave_up_s'] = round(now - info['t_start'], 2)
        print(f'INSTANT release: GAVE UP {info["error"]}', file=out, flush=True)
        return 'failed'
    return None


def await_release_update(info: dict, server, *, fresh_frame_at: float | None,
                         out=None) -> str | None:
    """Recompute the release verdict after a poll; 'released' once, else None.

    An accepted fresh post-restore HMI frame is the release proof, and the
    release mode is taken from the bridge's own markers: probe, timer (the
    bridge timer fired because the probe byte never arrived in time) or the
    cache path (the bridge re-sent its cached frame with no release marker).
    """
    out = out or sys.stdout
    if info is None or fresh_frame_at is None or info.get('released'):
        return None
    release = park_release_markers()
    info['released'] = True
    info['fresh_frame_at_s'] = round(fresh_frame_at, 3)
    info['bridge_markers'] = release
    inband = info.get('inband') or {}
    if inband.get('release_mode') in ('cli-inband', 'none-needed'):
        # The in-band CLI answer IS the bridge's own words (it cannot be read
        # off a dead console), so it wins over an absent console marker.
        info['mode'] = inband['release_mode']
        info['claim_carrier'] = info.get('claim_carrier') or 'stream-carrier-alive'
    elif release['timer'] and not release['probe']:
        info['mode'] = 'timer'
    elif release['probe']:
        info['mode'] = 'probe'
    else:
        info['mode'] = 'cache-or-direct'
    if inband.get('first_frame_after_release_s') is None and inband.get('cli_release_at_s'):
        inband['first_frame_after_release_s'] = round(
            fresh_frame_at - inband['cli_release_at_s'], 3)
    info['note'] = ('fresh frame accepted; bridge marker lines are guest-local '
                    '(HMI stderr log) and may be absent from the console')
    print(f'INSTANT release: released mode={info["mode"]} '
          f't={info["fresh_frame_at_s"]:.2f}s', file=out, flush=True)
    return 'released'


def _stage_of(mode: str, st: dict, release: dict | None = None) -> str:
    """Short, honest name of the state-machine stage for the progress JSON."""
    if st.get('done'):
        return 'done'
    if st.get('t_first_frame') is None:
        return 'boot-wait-first-frame'
    if mode == 'create':
        if st.get('savevm') is None:
            return 'create-wait-settled' if st.get('t_carousel_marker') is None else 'create-ready-to-save'
        return 'create-saved'
    if mode == 'resume':
        if release and release.get('parked_capture') and not release.get('released'):
            return 'resume-release-pending'
        if st.get('t_input_ready_s') is None:
            return 'resume-wait-input-ready'
        return 'resume-interaction'
    if mode == 'smoke':
        return 'smoke-loadvm' if st.get('savevm') is not None and st.get('loadvm') is None else 'smoke'
    return 'boot'


def _console_ack_evidence() -> dict | None:
    """qemu_rt3's console-ack record for this run, if it wrote one."""
    d = STATE.get('run_dir')
    if not d:
        return None
    try:
        return json.loads((Path(d) / 'console-ack.json').read_text())
    except (OSError, ValueError):
        return None


def _release_claim(result: dict) -> str:
    """One-line verdict on the release mechanism, honest about what was seen."""
    rel = result.get('stream_release') or {}
    frame = rel.get('fresh_frame_after_load_s')
    if frame is None and result.get('qemu_start_to_first_frame_s') is not None:
        frame = result['qemu_start_to_first_frame_s']
    mode = rel.get('mode') or 'unreleased'
    budget = 'within-5s' if result.get('within_5s_budget') else 'over-5s-or-untimed'
    carrier = rel.get('claim_carrier')
    inband = rel.get('inband') or {}
    if frame is None:
        # No fresh frame: say WHICH link failed, so a repeat run is not guesswork.
        detail = ''
        if rel.get('requested'):
            unanswered = inband.get('conn_without_answer') or 0
            if unanswered:
                detail = (f' ({unanswered} stream connections accepted writes but '
                          f'answered no CLI record)')
            elif carrier == 'stream-carrier-alive' or inband.get('attempt_done'):
                answered = [a for a in inband.get('attempts') or [] if a.get('answered')]
                parked = (answered[-1]['answer'] or {}).get('parked') if answered else None
                if inband.get('release_mode') == 'cli-inband':
                    detail = (f' (release over the stream ANSWERED at '
                              f'{inband.get("cli_release_at_s")}s; no fresh frame followed)')
                elif parked:
                    detail = ' (bridge reports the park still latched on a live stream)'
                else:
                    detail = ' (stream alive, release answered, frame never arrived)'
            else:
                if carrier == 'no-stream-socket':
                    detail = ' (no guest stream socket after the restore)'
                else:
                    detail = ' (the stream channel stayed silent)'
        return f'{mode}: fresh frame at none s{detail}, {budget}'
    return (f'{mode}: fresh frame at {frame} s, {budget}')


def park_release_markers() -> dict:
    """Bridge release markers visible ON THE CONSOLE of this run (may be none).

    The HMI's stderr is redirected to the guest-local /tmp/nac-hmi-*.log
    (NAC_RT_HMI_TAIL=0), so absence here is not evidence of absence; the
    driver treats a missing marker as UNKNOWN and says so.
    """
    con = console()
    return {
        'release': con.count(PARK_RELEASE_MARKER),
        'probe': con.count(PARK_UNPARK_PROBE),
        'timer': con.count(PARK_UNPARK_TIMER),
        'parked': con.count(PARK_MARKER),
        # console markers are meaningless after -loadvm (dead UART); say so
        'console_visible': bool(con),
    }


def console() -> str:
    d = STATE.get('run_dir')
    try:
        return (Path(d) / 'console.log').read_text(errors='replace') if d else ''
    except OSError:
        return ''


def nonblack(frame) -> int:
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def console_block(text: str, start: str, end: str) -> str:
    if start not in text:
        return ''
    return text.rsplit(start, 1)[-1].split(end, 1)[0]


def click(server, x: int, y: int) -> bool:
    ok = True
    for kind in (0, 1, 2):
        ok = server.queue_input(kind, x, y) and ok
        time.sleep(0.06)
    return ok


def hmi_stream(server):
    return getattr(server, '_streams', {}).get('hmi')


def parse_info_snapshots(text: str, tag: str) -> dict | None:
    """Parse HMP `info snapshots` for one tag: VM_SIZE must be nonzero.

    A bare QMP 'return' or an existing tag alone is NOT accepted as a saved
    state (review fix 3): the line must carry a real VM state size.
    """
    for line in text.splitlines():
        if 'TAG' in line or not re.search(rf'\b{re.escape(tag)}\b', line):
            continue
        m = re.search(r'(\d+)\s+(KiB|MiB|GiB)\b', line)
        if not m:
            continue
        size = int(m.group(1)) * {'KiB': 1024, 'MiB': 1024 ** 2, 'GiB': 1024 ** 3}[m.group(2)]
        clock = re.search(r'\d{4}:\d{2}:\d{2}\.\d+', line)
        return {'tag': tag, 'vm_state_bytes': size,
                'vm_clock': clock.group(0) if clock else None, 'line': line.strip()}
    return None


def qmp_session(run_dir: Path, fn, timeout=600.0):
    with qmp_connect(run_dir / 'qmp.sock', timeout=timeout, retries=80) as qmp:
        return fn(qmp)


def do_savevm(run_dir: Path, tag: str) -> dict:
    """QMP human-monitor-command savevm, validated with info snapshots/query-status."""
    out: dict = {'tag': tag}
    t0 = time.monotonic()

    def run(qmp: QmpClient):
        out['savevm_return'] = qmp.human_monitor(f'savevm {tag}')
        out['info_snapshots'] = qmp.human_monitor('info snapshots')
        out['parsed'] = parse_info_snapshots(out['info_snapshots'], tag)
        try:
            out['query_status'] = qmp.command('query-status')
        except QmpError as exc:
            out['query_status_error'] = str(exc)
        return out

    try:
        qmp_session(run_dir, run)
        out['valid'] = bool(out.get('parsed') and out['parsed']['vm_state_bytes'] > 0)
    except QmpError as exc:
        out['savevm_error'] = str(exc)
        out['savevm_error_raw'] = exc.error
        out['valid'] = False
    except (OSError, ConnectionError, TimeoutError) as exc:
        out['savevm_error'] = f'{type(exc).__name__}: {exc}'
        out['valid'] = False
    out['savevm_seconds'] = round(time.monotonic() - t0, 2)
    return out


def _parse_pc(text: str) -> str | None:
    """Extract the PC from HMP `info registers` output.

    ARM prints the program counter as R15 (some versions as PC=), x86 as RIP=.
    Accept all three spellings.
    """
    for pat in (r'\bPC=([0-9a-fA-F]{8})\b', r'\bR15=([0-9a-fA-F]{8})\b',
                r'\bRIP=([0-9a-fA-F]{16})\b'):
        m = re.search(pat, text or '')
        if m:
            return m.group(1)
    return None


def sample_guest_pc(run_dir=None) -> dict:
    """Read-only post-loadvm liveness diagnostic (Wave 3I): HMP `info registers`
    + `info cpus` via QMP.

    Answers "is the restored guest actually executing?" independently of every
    stream/UART theory: two samples with the same PC mean the vCPU did not
    resume after loadvm; an advancing PC means the guest runs and any silence
    is transport-only. Never mutates guest state.
    """
    d = Path(run_dir or STATE.get('run_dir') or '.')
    try:
        def run(qmp: QmpClient):
            text = qmp.human_monitor('info registers') or ''
            cpus = qmp.human_monitor('info cpus') or ''
            return {'pc': _parse_pc(text),
                    'registers': text.strip()[:600],
                    'cpus': cpus.strip()[:200]}
        return qmp_session(d, run, timeout=15.0)
    except Exception as exc:  # noqa: BLE001 - diagnostic must never kill the run
        return {'error': f'{type(exc).__name__}: {exc}'}


def send_cont(run_dir=None) -> dict:
    """QMP `cont`: resume a VM that loadvm left stopped (Wave 3I).

    Standard post-loadvm recovery step and a no-op on an already-running VM;
    sent at most once per load, only when two PC samples show a frozen vCPU.
    Recorded verbatim in the evidence -- if the PC advances afterwards, the
    root cause was the runstate, not the stream/UART transport.
    """
    d = Path(run_dir or STATE.get('run_dir') or '.')
    try:
        def run(qmp: QmpClient):
            return {'cont_return': qmp.command('cont')}
        return qmp_session(d, run, timeout=15.0)
    except Exception as exc:  # noqa: BLE001 - diagnostic must never kill the run
        return {'error': f'{type(exc).__name__}: {exc}'}


def do_loadvm(run_dir: Path, tag: str) -> dict:
    """QMP human-monitor-command loadvm (same process); exact text preserved."""
    out: dict = {'tag': tag}
    t0 = time.monotonic()

    def run(qmp: QmpClient):
        out['loadvm_return'] = qmp.human_monitor(f'loadvm {tag}')
        try:
            out['query_status_after'] = qmp.command('query-status')
        except QmpError as exc:
            out['query_status_error'] = str(exc)
        out['info_snapshots_after'] = qmp.human_monitor('info snapshots')
        return out

    try:
        qmp_session(run_dir, run, timeout=120.0)
    except QmpError as exc:
        out['loadvm_error'] = str(exc)
        out['loadvm_error_raw'] = exc.error
    except (OSError, ConnectionError, TimeoutError) as exc:
        out['loadvm_error'] = f'{type(exc).__name__}: {exc}'
    out['loadvm_seconds'] = round(time.monotonic() - t0, 2)
    return out


def wait_for_ports(ports, timeout=5400.0, interval=15.0):
    """Block until all lane ports are bindable (parallel lanes share a base).

    Returns the wait seconds. The tile router and the guest nac-tile-apps.sh
    derive their ports from the same slot window (tools/qemu_slots.py), so
    `ports` must be that window and never another slot's.
    """
    import socket as _socket
    start = time.monotonic()
    announced = 0.0
    while True:
        busy = []
        for port in ports:
            s = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
            try:
                s.bind(('127.0.0.1', port))
            except OSError:
                busy.append(port)
            finally:
                s.close()
        if not busy:
            return time.monotonic() - start
        waited = time.monotonic() - start
        if waited - announced >= 60:
            announced = waited
            print(f'instant: waiting for lane ports {busy} to be released; '
                  f'{waited:.0f}s so far', flush=True)
        if waited > timeout:
            raise SystemExit(f'lane ports {busy} still busy after {timeout:.0f}s')
        time.sleep(interval)


class Interaction:
    """Shared tile-click + stock HOME proof for resume and smoke modes.

    The restore is proven interactive by a real Media-tile click through the
    real NACI path: the shipped app stream must produce new non-black pixels
    and the guest must log the router/launch markers.

    HOME is the stock vehicle input command 0x20, never a screen click:
    `sh /tmp/nac/nac-home-cmd.sh 32` goes through the guest mailbox, the guest
    ClientBroker must answer `reply=ok`, and the HMI must then run a NEW counted
    `requestShow(HMI_2115/MenuPopup_GeneralMenuLogic)`. (120,150) is the
    notification/settings icon area on 44.07, so the old click+requestShow
    verdict was fail-open and is gone. Host focus is recorded, never required.

    Non-blocking throughout (review fix 3): every wait is a state checked once
    per poll() iteration; nothing sleeps inside the loop that owns server.poll().
    """

    def __init__(self, server, tile: str, epoch: int, base_rel):
        self.server = server
        self.tile = tile
        self.epoch = epoch            # HMI stream generation at the restore barrier
        self.base_rel = base_rel      # monotonic() origin for post-restore times
        self.stage = 'wait_input'
        self.click: dict = {}
        self.home: dict = {}
        self.input_ready_at: float | None = None
        self.input_deadline = 90.0

    def rel(self) -> float:
        return time.monotonic() - self.base_rel

    def step(self, st: dict) -> str | None:
        """Advance one stage; returns a verdict ('ok'/'fail') or None."""
        server = self.server
        con = console()
        frames = server.stream_frames
        c, h = self.click, self.home
        if self.stage == 'wait_input':
            x, y = whd_center(self.tile)
            if self.input_ready_at is None:
                hmi = hmi_stream(server)
                fresh = (hmi is not None and hmi.generation > self.epoch
                         and hmi.frame_generation == hmi.generation)
                if fresh and server.can_queue(x, y):
                    self.input_ready_at = self.rel()
                    st['t_input_ready_s'] = round(self.input_ready_at, 3)
                    print(f'INSTANT input-ready at t={self.input_ready_at:.2f}s '
                          f'(gen={hmi.generation} epoch={self.epoch})', flush=True)
                elif self.rel() > self.input_deadline:
                    st['input_ready_timeout'] = True
                    return 'fail'
                return None
            ok = click(server, x, y)
            c['queued'] = bool(ok)
            c['at'] = [x, y]
            c['t_s'] = round(self.rel(), 2)
            print(f'INSTANT tile click {self.tile} at ({x},{y}) queued={ok} '
                  f't={self.rel():.2f}s', flush=True)
            self.stage = 'app_frame'
            return None
        if self.stage == 'app_frame':
            f = frames.get(self.tile)
            px = nonblack(f)
            if px:
                c['app_pixels'] = max(c.get('app_pixels', 0), px)
            if f is not None and px >= APP_NONBLACK_MIN:
                c['t_app_frame'] = round(self.rel(), 2)
                c['app_pixels'] = px
                c['app_seq'] = f.sequence
                c['app_sha256'] = hashlib.sha256(f.pixels).hexdigest()
                c['app_stream_gen'] = getattr(server._streams.get(self.tile), 'generation', None)
                c['router_queued'] = f'NAC_TILE_ROUTER_QUEUED tile={self.tile}' in con
                c['app_launched'] = f'NAC_TILE_APP_LAUNCH tile={self.tile}' in con
                c['open'] = bool(px >= APP_NONBLACK_MIN
                                 and c['router_queued'] and c['app_launched'])
                print(f'INSTANT app frame tile={self.tile} px={px} t={self.rel():.2f}s '
                      f'open={c["open"]}', flush=True)
                self.stage = 'home_cmd'
                return None
            if self.rel() > self.input_ready_at + APP_FRAME_WAIT_S:
                return 'fail'
            return None
        if self.stage == 'home_cmd':
            # Stock HOME input command 0x20 via the guest mailbox. No click.
            h['base_shows'] = con.count(HOME_SHOW_MARKER)
            h['base_sent_marker'] = con.count(HOME_CMD_SENT)
            h['base_failed_marker'] = con.count(HOME_CMD_FAILED)
            h['command'] = HOME_CMD
            h['attempted'] = True
            h['focus'] = server.focus
            try:
                queue_guest_command(HOME_CMD)
                h['queued'] = True
            except (OSError, TypeError) as exc:
                h['queued'] = False
                h['proof'] = 'none'
                h['pass'] = False
                h['error'] = f'{type(exc).__name__}: {exc}'
            h['t_s'] = round(self.rel(), 2)
            h['sent_at'] = self.rel()
            print(f'INSTANT HOME 0x20 cmd queued={h.get("queued")} '
                  f'focus={server.focus} t={self.rel():.2f}s', flush=True)
            self.stage = 'home_proof'
            return None if h.get('queued') else 'fail'
        if self.stage == 'home_proof':
            shows = con.count(HOME_SHOW_MARKER)
            sent = con.count(HOME_CMD_SENT) > h['base_sent_marker']
            failed = con.count(HOME_CMD_FAILED) > h['base_failed_marker']
            h['cmd_reply_ok'] = sent
            h['shows_after'] = shows
            h['shows_delta'] = shows - h['base_shows']
            h['focus_after'] = server.focus
            if h.get('proof') is None:
                if sent and shows > h['base_shows']:
                    h['proof'] = 'guest-hmi-carousel-show'
                elif failed:
                    h['proof'] = 'none'
                    h['error'] = 'guest broker reply not ok'
                elif self.rel() - h['sent_at'] > HOME_WAIT_S:
                    h['proof'] = 'none'
                    h['error'] = 'no new counted requestShow after the 0x20 command'
            if h.get('proof') is not None:
                h['pass'] = h['proof'] == 'guest-hmi-carousel-show'
                c['open'] = bool(c.get('app_pixels', 0) >= APP_NONBLACK_MIN
                                 and c.get('router_queued') and c.get('app_launched'))
                print(f'INSTANT home 0x20 proof={h["proof"]} pass={h["pass"]} '
                      f'open={c["open"]} error={h.get("error")}', flush=True)
                return 'ok' if (c['open'] and h['pass']) else 'fail'
            return None
        if self.stage == 'done':
            return 'ok'
        return 'fail'


def witness(server, binary, *, scale, snapshot_path, poll_child, **_ignored):
    """Headless viewer loop + instant-boot state machine (replaces the UI)."""
    del binary, scale, snapshot_path
    mode = STATE['mode']
    label = STATE['label']
    tag = STATE['tag']
    ev = STATE['evidence']
    deadline = STATE['deadline']
    t_qemu = STATE['t_qemu']
    # Global WALL-CLOCK deadline (the slept-host guard): on macOS
    # time.monotonic() does not advance while the host sleeps, so a
    # monotonic-only deadline can hang a run for as long as the host
    # slept. time.time() keeps running through host sleep.
    t_wall_start = time.time()
    wall_deadline_s = float(os.environ.get('IB_WALL_DEADLINE_S', '3600'))
    st = {
        't_first_frame': None, 't_carousel_marker': None,
        'savevm': None, 'loadvm': None, 'restore_epoch': None,
        'restore_server_epoch': None, 'park': None, 'unpark': None,
        't_load_request_s': None, 't_load_return_s': None,
        't_first_frame_after_load_s': None, 't_input_ready_s': None,
        'reload': None, 'interaction': None,
        'hmi_generations': set(), 'reconnect_markers': {},
        'done': False,
    }
    release: dict = {'requested': park_enabled(), 'parked_capture': park_enabled(),
                     'console': None, 'probe': None}
    if mode == 'resume':
        if park_enabled():
            # Fresh process on a PARKED capture: the console command is queued
            # (harmless if unread) AND the input-independent probe is attempted
            # as soon as the bridge's probe port listens. Both mechanisms are
            # recorded; the verdict comes from a fresh frame, never a send.
            release['console'] = unpark_stream()
            release['t_start'] = time.monotonic()
            # the in-band policy is timed from here, in the same clock as rel()
            release['t_start_inband'] = rel()
        else:
            # Live-fd capture (park pinned off): no release needed, the
            # bridge's ~3 s dead-peer detection reconnects on its own.
            release.update({'parked_capture': False,
                            'reason': 'NAC_RT_STREAM_PARK!=1 (live-fd capture)'})
            release['console'] = unpark_stream()
        st['unpark'] = release['console']
    inter: Interaction | None = None

    def rel() -> float:
        return time.monotonic() - t_qemu

    def finish(reason: str) -> int:
        nonlocal server
        st['done'] = True
        STATE['finished'] = True   # stop progress heartbeats overwriting the result
        result: dict = {}
        try:
            if inter is not None:
                st['interaction'] = {'click': inter.click, 'home': inter.home,
                                     'input_ready_at': inter.input_ready_at}
            result = {
                'mode': mode, 'label': label, 'tag': tag,
                'attempt': STATE.get('attempt', 1),
                'overlay': str(STATE.get('overlay') or ''),
                'loadvm': os.environ.get('NAC_RT_LOADVM'),
                'reason': reason,
                't_first_carousel_frame_s': st['t_first_frame'],
                't_carousel_marker_s': st['t_carousel_marker'],
                'phases': {k: v for k, v in st.items() if k != 'done'},
                'manifest_verified': STATE.get('manifest_verified'),
                'env': bench_boot.env_snapshot(os.environ),
                'host': bench_boot.host_snapshot(),
                'gate_wait_seconds': round(STATE['gate_wait'], 1),
                'port_wait_seconds': round(STATE.get('port_wait', 0.0), 1),
                'evidence': str(ev),
                'vehicle_tested': False, 'installable': False,
                'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
            }
            if st.get('t_load_return_s') is not None and st.get('t_input_ready_s') is not None:
                result['load_to_input_ready_s'] = round(st['t_input_ready_s']
                                                        - st['t_load_return_s'], 3)
                result['within_5s_budget'] = bool(result['load_to_input_ready_s'] <= RESTORE_BUDGET_S)
            if mode == 'resume' and st.get('t_first_frame') is not None:
                result['qemu_start_to_first_frame_s'] = st['t_first_frame']
                result['qemu_start_to_input_ready_s'] = st.get('t_input_ready_s')
            # HOME is the stock 0x20 vehicle input command, never a click:
            # report the injector reply and the counted requestShow delta.
            click = (st.get('interaction') or {}).get('click') or {}
            home = (st.get('interaction') or {}).get('home') or {}
            result['home_attempted'] = bool(home.get('attempted', False))
            result['home_proof'] = home.get('proof', 'none')
            result['home_pass'] = bool(home.get('pass', False))
            result['home_control'] = home.get('control', 'stock-0x20')
            result['home_command'] = home.get('command')
            result['home_reply_ok'] = bool(home.get('cmd_reply_ok', False))
            result['home_shows_delta'] = home.get('shows_delta')
            if mode in ('resume', 'smoke'):
                tile_open = bool(click.get('open') and click.get('queued'))
                result['tile_interaction_pass'] = tile_open
                result['full_interaction_pass'] = bool(tile_open and result['home_pass'])
                result['claim'] = ('tile-open+input-ready; HOME unproven'
                                   if tile_open and not result['home_pass']
                                   else ('tile+HOME' if result['full_interaction_pass']
                                         else 'no tile proof'))
            if STATE.get('base_sha256'):
                result['rootfs_base_sha256_before'] = STATE['base_sha256']
                result['rootfs_base_sha256_after'] = STATE.get('base_sha256_after')
                result['rootfs_base_untouched'] = (
                    STATE['base_sha256'] == STATE.get('base_sha256_after'))
            if STATE.get('manifest') is not None:
                result['manifest'] = STATE['manifest']
            if st.get('park') is not None:
                result['stream_park'] = st['park']
            if st.get('unpark') is not None:
                result['stream_unpark'] = st['unpark']
            if mode in ('resume', 'create', 'smoke'):
                result['stream_release'] = dict(
                    release,
                    release_ports=release_ports(server),
                    release_cmd=release_cmd(server),
                    fresh_frame_after_load_s=st.get('t_first_frame_after_load_s'),
                    input_ready_s=st.get('t_input_ready_s'),
                    qemu_start_to_first_frame_s=st.get('t_first_frame'),
                    qemu_start_to_input_ready_s=st.get('t_input_ready_s'),
                    auto_seconds_env=park_auto_seconds(),
                    console_ack=_console_ack_evidence())
                if state_claim := _release_claim(result):
                    result['release_claim'] = state_claim
            if mode == 'create' and STATE.get('snapshots_after') is not None:
                result['qemu_img_snapshot_l'] = STATE['snapshots_after']
            if STATE.get('sigterm'):
                result['sigterm'] = STATE['sigterm']
            if STATE.get('sigint'):
                result['sigint'] = STATE['sigint']
            result['liveness'] = _liveness_kind(mode, bool(STATE.get('no_click')))
            # Host-side liveness (2026-12-06 union): the run's own verdict about
            # the machine, independent of every guest byte or marker above. A
            # run that ends in qemu-died says so here with the pid, exit code and
            # the last QMP status it saw.
            if STATE.get('liveness') is not None:
                try:
                    result['host_liveness'] = STATE['liveness'].summary(server)
                except Exception as exc:  # noqa: BLE001 - never lose the JSON
                    result['host_liveness'] = {'error': f'{type(exc).__name__}: {exc}'}
            write_evidence(ev / f'instant-{mode}-{label}.json', result)
        except Exception as exc:  # noqa: BLE001 - evidence must survive a build error
            print(f'INSTANT witness result build failed: {exc!r}', flush=True)
            result = {'mode': mode, 'label': label, 'tag': tag, 'reason': reason,
                      'evidence_build_error': f'{type(exc).__name__}: {exc}'}
            if STATE.get('sigterm'):
                result['sigterm'] = STATE['sigterm']
            if STATE.get('sigint'):
                result['sigint'] = STATE['sigint']
            result['liveness'] = _liveness_kind(mode, bool(STATE.get('no_click')))
            if STATE.get('liveness') is not None:
                try:
                    result['host_liveness'] = STATE['liveness'].summary(server)
                except Exception as exc2:  # noqa: BLE001 - never lose the JSON
                    result['host_liveness'] = {'error': f'{type(exc2).__name__}: {exc2}'}
            write_evidence(ev / f'instant-{mode}-{label}.json', result)
        finally:
            # never let the console line be the only surviving artifact
            print('INSTANT DONE ' + json.dumps(
                json_safe({k: result.get(k) for k in ('mode', 'label', 'reason',
                                                      't_first_carousel_frame_s',
                                                      't_carousel_marker_s',
                                                      'load_to_input_ready_s',
                                                      'within_5s_budget', 'phases')}),
                sort_keys=True)[:2000], flush=True)
        return 0 if reason == 'ok' else 1

    def step() -> int | None:
        nonlocal inter
        now = rel()
        con = console()
        frames = server.stream_frames
        hmi = hmi_stream(server)
        if hmi is not None:
            st['hmi_generations'].add(hmi.generation)
        if st['t_first_frame'] is None:
            f = frames.get('hmi')
            if f is not None and f.width == 1920 and f.height == 720 and nonblack(f) >= FRAME_NONBLACK_MIN:
                st['t_first_frame'] = round(now, 2)
                try:
                    server.save_png(ev / f'{label}-carousel.png')
                except OSError as exc:
                    print(f'instant: carousel png failed: {exc}', file=sys.stderr, flush=True)
                print(f'INSTANT {mode} first carousel frame t={now:.2f}s '
                      f'nonblack={nonblack(f)} seq={f.sequence}', flush=True)
        if st['t_carousel_marker'] is None and CAROUSEL_MARKER in con:
            st['t_carousel_marker'] = round(now, 2)
            print(f'INSTANT {mode} {CAROUSEL_MARKER} t={now:.2f}s', flush=True)
        for marker in ('NAC_RT_STREAM_CONNECTED', 'NAC_RT_STREAM_LOST'):
            st['reconnect_markers'][marker] = con.count(marker)

        if st['t_carousel_marker'] is None and now > STALL_S and STATE.get('retryable', True):
            # The B8 stall: the boot produced no carousel, so no park/save/
            # load of this attempt can mean anything. Stop cheaply instead of
            # burning the deadline; main() may retry under a NEW label.
            print(f'INSTANT {mode}: no carousel marker after {now:.0f}s '
                  f'(IB_STALL_S={STALL_S:.0f}) -> boot-stalled', flush=True)
            return finish('boot-stalled')
        if mode == 'cold':
            if st['t_first_frame'] is not None and st['t_carousel_marker'] is not None:
                return finish('ok')
        elif mode == 'create':
            if (st['t_first_frame'] is not None and st['t_carousel_marker'] is not None
                    and st['savevm'] is None):
                if now - st['t_first_frame'] < 3.0:
                    return None  # let the stream settle before saving state
                if park_enabled():
                    # capture barrier (review 7b015b5): park the guest stream so
                    # the snapshot has no live TCP fd; resume releases the park.
                    # Same non-blocking stage as smoke.
                    if st['park'] is None:
                        st['park'] = park_request()
                        return None
                    verdict = park_poll(st['park'], server)
                    if verdict is None:
                        return None
                    if verdict == 'failed':
                        return finish('park-failed')
                else:
                    # deliberate skip (profile pins NAC_RT_STREAM_PARK=0): the
                    # snapshot holds a LIVE stream fd; the resume recovers via
                    # the bridge's ~3 s dead-peer detection.
                    if st['park'] is None:
                        st['park'] = {'requested': False, 'skipped': True,
                                      'reason': 'NAC_RT_STREAM_PARK=0 (live-fd capture)',
                                      'parked': False}
                        print('INSTANT park: SKIPPED (NAC_RT_STREAM_PARK=0) '
                              '— live-fd capture, resume uses the ~3 s '
                              'dead-peer recovery', flush=True)
                print(f'INSTANT create: savevm {tag} at t={now:.2f}s', flush=True)
                st['savevm'] = do_savevm(Path(STATE['run_dir']), tag)
                STATE['manifest'] = build_manifest(STATE['overlay'], tag)
                manifest_path(STATE['overlay']).write_text(
                    json.dumps(STATE['manifest'], indent=2) + '\n')
                print(f'INSTANT create savevm valid={st["savevm"].get("valid")} '
                      f'parsed={st["savevm"].get("parsed")}', flush=True)
                return finish('ok' if st['savevm'].get('valid') else 'savevm-invalid')
        elif mode == 'resume':
            if release.get('parked_capture') and not st['done']:
                advance_diag_release(release, server, now)
            if st['t_first_frame'] is None:
                # A parked capture restores SILENT: before anything reaches the
                # viewer, release the bridge. The probe leg does not need guest
                # input at all (the halted guest can even be released by the
                # bridge timer); both are driven here, once per poll.
                if release.get('parked_capture'):
                    await_release_update(release, server, fresh_frame_at=None)
                    release_parked(release, server)
                return None
            if release.get('parked_capture'):
                await_release_update(release, server,
                                     fresh_frame_at=now - t_qemu)
            if STATE.get('no_click'):
                # timing-only result (review: --no-click is never an
                # interaction claim): first frame + current-generation input
                # readiness, no click sent.
                if st['t_input_ready_s'] is None:
                    x, y = whd_center(STATE['tile'])
                    hmi2 = hmi_stream(server)
                    if (hmi2 is not None and hmi2.frame_generation == hmi2.generation
                            and server.can_queue(x, y)):
                        st['t_input_ready_s'] = round(now, 3)
                        print(f'INSTANT resume input-ready (no-click) t={now:.2f}s', flush=True)
                        return finish('ok-timing-only')
                return None
            if inter is None:
                inter = Interaction(server, STATE['tile'], epoch=0,
                                    base_rel=STATE['t_qemu'])
            verdict = inter.step(st)
            if verdict is not None:
                try:
                    server.save_png(ev / f'{label}-app.png')
                    server.dump_stream_frames(ev / f'{label}-streams')
                except OSError:
                    pass
                return finish('ok' if verdict == 'ok' else 'interaction-incomplete')
        elif mode == 'smoke':
            if st['savevm'] is None:
                if st['t_first_frame'] is not None and st['t_carousel_marker'] is not None:
                    if now - st['t_first_frame'] < 3.0:
                        return None
                    if park_enabled():
                        # capture barrier: no live TCP fd in the saved VM state.
                        # Non-blocking stage (smoke-6 lesson): the drop is observed
                        # by the poll loop, never by a blocking wait.
                        if st['park'] is None:
                            st['park'] = park_request()
                            return None
                        verdict = park_poll(st['park'], server)
                        if verdict is None:
                            return None
                        if verdict == 'failed':
                            return finish('park-failed')
                    else:
                        # deliberate skip (profile pins NAC_RT_STREAM_PARK=0):
                        # the snapshot holds a LIVE stream fd; the resume
                        # recovers via the bridge's ~3 s dead-peer detection.
                        if st['park'] is None:
                            st['park'] = {'requested': False, 'skipped': True,
                                          'reason': 'NAC_RT_STREAM_PARK=0 (live-fd capture)',
                                          'parked': False}
                            print('INSTANT park: SKIPPED (NAC_RT_STREAM_PARK=0) '
                                  '— live-fd capture, resume uses the ~3 s '
                                  'dead-peer recovery', flush=True)
                    print(f'INSTANT smoke: savevm {tag} at t={now:.2f}s', flush=True)
                    st['savevm'] = do_savevm(Path(STATE['run_dir']), tag)
                    print(f'INSTANT smoke savevm valid={st["savevm"].get("valid")}', flush=True)
                    if not st['savevm'].get('valid'):
                        return finish('savevm-invalid')
                return None
            if st['loadvm'] is None:
                # host restore barrier: drop every guest socket, clear held
                # frames and the router, then load in the SAME QEMU process.
                st['restore_server_epoch'] = server.drop_all_streams('instant smoke loadvm')
                for router in STATE.get('routers', ()):
                    router.reset()
                # Freshness baseline for the HMI stream: its own accept counter
                # (server.generation also counts other streams and the barrier
                # bump, which is why smoke-2 compared 36 against 0..6).
                st['restore_epoch'] = server.stream_generation('hmi')
                t_load = time.monotonic()
                st['t_load_request_s'] = 0.0  # clock starts at the load request
                st['loadvm'] = do_loadvm(Path(STATE['run_dir']), tag)
                st['t_load_return_s'] = round(time.monotonic() - t_load, 3)
                st['loadvm']['t_request_from_qemu_s'] = round(t_load - t_qemu, 3)
                st['loadvm']['t_return_from_qemu_s'] = round(time.monotonic() - t_qemu, 3)
                print(f'INSTANT smoke loadvm return={st["loadvm"].get("loadvm_return")!r} '
                      f'err={st["loadvm"].get("loadvm_error")} '
                      f'dt={st["t_load_return_s"]:.2f}s (load-relative)', flush=True)
                # release the capture barrier through the guest mailbox (not the
                # stream): the restored bridge reconnects itself and re-sends the
                # cached real frame, which is what proves the restore live.
                st['unpark'] = unpark_stream()
                # The console unpark is only ONE release transport and it depends
                # on the restored UART (documented dead after -loadvm, B7). The
                # input-independent transports (probe port 0x01, in-band CLI when
                # NAC_INSTANT_RELEASE_DIAG=1) are driven every poll below while
                # the interaction waits -- exactly like resume mode does.
                release['console'] = st['unpark']
                release['t_start'] = time.monotonic()
                release['t_start_inband'] = rel()
                inter = Interaction(server, STATE['tile'], epoch=st['restore_epoch'],
                                    base_rel=t_load)
                # rebase the post-load clock onto the load request (review: start
                # the clock at the load request for the same-process test)
                return None
            # post-load: first fresh frame on a post-epoch HMI connection
            if (st['t_first_frame_after_load_s'] is None and inter is not None
                    and hmi is not None and hmi.generation > st['restore_epoch']
                    and hmi.frame_generation == hmi.generation):
                f = frames.get('hmi')
                if f is not None and nonblack(f) >= FRAME_NONBLACK_MIN:
                    st['t_first_frame_after_load_s'] = round(inter.rel(), 3)
                    try:
                        server.save_png(ev / f'{label}-after-load.png')
                    except OSError:
                        pass
                    print(f'INSTANT smoke first fresh frame after load t={inter.rel():.2f}s '
                          f'gen={hmi.generation} seq={f.sequence}', flush=True)
                    if release.get('parked_capture'):
                        # a fresh post-restore frame IS the release proof
                        await_release_update(release, server,
                                             fresh_frame_at=inter.rel())
            if inter is not None:
                verdict = inter.step(st)
                if verdict is None:
                    # The interaction is still waiting (input-ready / app frame
                    # / HOME proof). The run must NOT end on this poll -- the
                    # 146319e1 refactor moved the final finish() into a
                    # trailing `if inter is not None:` block that ran EVERY
                    # poll, so the W90 w90-det-smoke run ended one poll (~50 ms)
                    # after loadvm with t_first_frame_after_load_s=null and
                    # reconnect markers=0 while the bridge was still reconnecting.
                    # Keep polling and drive the input-independent release
                    # transports every poll instead (probe port 0x01; in-band
                    # CLI when NAC_INSTANT_RELEASE_DIAG=1).
                    if release.get('parked_capture'):
                        advance_diag_release(release, server, now)
                        release_parked(release, server)
                        # Re-deliver the console unpark too -- but ONLY while
                        # still waiting for input-ready: once the interaction
                        # advances past wait_input the mailbox may carry the
                        # HOME command and a re-queue must never clobber it.
                        if inter.stage == 'wait_input':
                            requeue_console_unpark(release)
                    # Wave 3I diagnostic: is the restored guest executing at
                    # all? Read-only PC samples post-load (>=2 s, >=5 s, >=9 s).
                    # A frozen PC means loadvm never resumed the vCPU -- every
                    # stream/UART release theory is then moot; an advancing PC
                    # means the guest runs and the silence is transport-only.
                    # If two samples agree, try the standard recovery step once:
                    # QMP `cont` (loadvm can leave the runstate stopped), then
                    # the >=9 s sample shows whether the PC advances.
                    if st['loadvm'] is not None:
                        samples = st['loadvm'].setdefault('pc_samples', [])
                        t_rel = inter.rel()
                        dues = (2.0, 5.0, 9.0)
                        if len(samples) < len(dues) and t_rel >= dues[len(samples)]:
                            s = dict(sample_guest_pc(), t_s=round(t_rel, 2))
                            if (len(samples) >= 1 and s.get('pc') is not None
                                    and samples[-1].get('pc') == s.get('pc')
                                    and not st['loadvm'].get('cont_sent')):
                                st['loadvm']['cont_sent'] = send_cont()
                                s['cont_sent_after_this_sample'] = True
                                print(f'INSTANT smoke: PC frozen at '
                                      f'{s.get("pc")} across samples -> QMP cont '
                                      f'{st["loadvm"]["cont_sent"]}', flush=True)
                            samples.append(s)
                            print(f'INSTANT smoke pc sample t={t_rel:.1f}s '
                                  f'pc={s.get("pc")} cpus={s.get("cpus")!r}',
                                  flush=True)
                    return None
                if st['reload'] is None and verdict == 'ok':
                    # Tile proof done (HOME is not attempted: fail-closed).
                    st['interaction'] = {'click': inter.click, 'home': inter.home,
                                         'input_ready_at': inter.input_ready_at}
                    try:
                        server.save_png(ev / f'{label}-app.png')
                        server.dump_stream_frames(ev / f'{label}-streams')
                    except OSError:
                        pass
                    # second load AFTER the app interaction: rollback must
                    # return to the captured carousel, not the app state.
                    # No interaction is re-run after the reload, so the
                    # fresh-frame check is not contaminated by a new click.
                    st['restore_server_epoch'] = server.drop_all_streams('instant smoke reload')
                    for router in STATE.get('routers', ()):
                        router.reset()
                    st['restore_epoch'] = server.stream_generation('hmi')
                    t_reload = time.monotonic()
                    st['reload'] = {'t_request_s': round(t_reload - t_qemu, 3)}
                    st['reload'].update(do_loadvm(Path(STATE['run_dir']), tag))
                    st['reload']['t_return_s'] = round(time.monotonic() - t_qemu, 3)
                    st['reload']['interaction'] = 'not re-run (rollback check only)'
                    # The second loadvm rewinds the guest onto the PARKED
                    # snapshot (the marker file exists again in the restored
                    # state), so the release must be driven again: a fresh
                    # release state plus one more console unpark attempt.
                    rrel = {'requested': park_enabled(),
                            'parked_capture': park_enabled(),
                            'console': None, 'probe': None}
                    if rrel['parked_capture']:
                        rrel['console'] = unpark_stream()
                        rrel['t_start'] = time.monotonic()
                        rrel['t_start_inband'] = rel()
                    st['reload']['unpark'] = rrel['console']
                    st['reload']['release'] = rrel
                    inter = None
                    return None
                if st['reload'] is not None:
                    return finish('reload-failed')
                # A real verdict with no reload pending: the final word.
                try:
                    server.save_png(ev / f'{label}-app.png')
                    server.dump_stream_frames(ev / f'{label}-streams')
                except OSError:
                    pass
                within = (st.get('t_input_ready_s') is not None
                          and st.get('t_load_return_s') is not None
                          and st['t_input_ready_s'] - st['t_load_return_s'] <= RESTORE_BUDGET_S)
                return finish('ok' if (verdict == 'ok' and within) else 'interaction-incomplete')
            if inter is None and st.get('reload') is not None:
                # post-reload: a fresh post-epoch connection must carry the real
                # carousel again (rollback, not the app state left behind).
                # The restored guest is parked again, so keep driving the
                # release transports while waiting for the fresh frame.
                rrel = st['reload'].get('release')
                if rrel is not None and rrel.get('parked_capture'):
                    advance_diag_release(rrel, server, now)
                    release_parked(rrel, server)
                    requeue_console_unpark(rrel)
                if (hmi is not None and hmi.generation > st['restore_epoch']
                        and hmi.frame_generation == hmi.generation
                        and frames.get('hmi') is not None
                        and nonblack(frames.get('hmi')) >= FRAME_NONBLACK_MIN):
                    st['reload']['fresh_carousel_after_reload'] = True
                    st['reload']['t_s'] = round(now - st['reload']['t_request_s'], 3)
                    try:
                        server.save_png(ev / f'{label}-after-reload.png')
                    except OSError:
                        pass
                    if rrel is not None and rrel.get('parked_capture'):
                        await_release_update(rrel, server,
                                             fresh_frame_at=now - st['reload']['t_request_s'])
                    return finish('ok' if st['reload'].get('fresh_carousel_after_reload')
                                  else 'reload-failed')
                if now - st['reload']['t_request_s'] > 60:
                    return finish('reload-failed')
                return None
            return None
        if now > deadline:
            return finish('timeout')
        if time.time() - t_wall_start > wall_deadline_s:
            # Global WALL-CLOCK deadline (the slept-host guard): on macOS
            # time.monotonic() does not advance while the host sleeps, so a
            # monotonic-only deadline can hang a run for as long as the host
            # slept. time.time() keeps running through host sleep.
            return finish('wall-clock-deadline')
        return None

    try:
        while True:
            # HOST-SIDE LIVENESS FIRST (2026-12-06 union): a dead QEMU must end
            # the run in one tick with a verdict, never after --deadline.
            # step() has many interior `return None` waits (first frame, parked
            # capture, interaction stages); checking the child only after
            # step() let create-5 poll a dead QEMU for ~25 min and write no
            # evidence.
            lv = STATE.get('liveness')
            # sample() throttles its own QMP round trip (LivenessMonitor.qmp_due);
            # the child-handle check runs every tick.
            sample = lv.sample(server) if lv is not None else None
            if sample is not None and lv.dead:
                print(f'INSTANT liveness: QEMU {lv.terminal} at t={sample["t"]:.1f}s '
                      f'pid={sample.get("qemu_pid")} rc={sample.get("qemu_exit_code")} '
                      f'qmp={sample.get("qmp_status") or sample.get("qmp_error")}',
                      flush=True)
                return finish('qemu-died')
            server.poll()
            result = step()
            if result is None:
                write_progress(_stage_of(mode, st, release))
            if result is not None:
                return result
            if poll_child is not None and poll_child() is not None:
                if STATE.get('liveness') is not None:
                    STATE['liveness'].sample(server)
                return finish('guest-exited')
            time.sleep(0.05)
    except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
        print(f'INSTANT witness exception: {exc!r}', flush=True)
        return finish('exception')
    except (SystemExit, KeyboardInterrupt) as exc:
        # qemu_rt3/run_visible_emu turn SIGTERM/SIGINT into SystemExit/
        # KeyboardInterrupt. Those are not Exception, so an operator or a
        # deadline stop used to leave only the in-progress heartbeat behind
        # (resume-1, 2026-11-29). Record a real, honest verdict instead: the
        # run was stopped by a signal, at this stage, before any result.
        print(f'INSTANT witness stopped by signal: {exc!r}', flush=True)
        return finish('terminated')


# ------------------------------------------------------------------ main ----
def export_profile(overlay: Path | None, tag: str | None, resume: bool) -> int:
    env = lane_env('resume' if resume else 'create', overlay, tag or DEFAULT_TAG)
    for key in ('NAC_RT_DISK_OVERLAY', 'NAC_RT_LOADVM'):
        if key in env:
            print(f'{key}={env[key]}')
    for key, value in PINNED_PROFILE.items():
        print(f'{key}={value}')
    return 0


def install_sigterm_recorder() -> None:
    """Record an external SIGTERM in STATE before the default exit.

    smoke-4 (2026-11-28) was killed by a cross-lane SIGTERM at 430 s and the
    fallback JSON could only say 'witness-did-not-write-evidence'; the kill
    itself was invisible. qemu_rt3/run_visible_emu replace SIGTERM with a
    SystemExit, so install ours LAST (it runs first) and chain to whatever was
    installed before.
    """
    previous = signal.getsignal(signal.SIGTERM)

    def interrupt(signum, _frame):
        STATE['sigterm'] = {'at': time.strftime('%Y-%m-%dT%H:%M:%S'),
                            'elapsed_s': round(time.monotonic()
                                               - STATE.get('t_qemu', time.monotonic()), 1)}
        print(f'INSTANT SIGTERM received {STATE["sigterm"]}', file=sys.stderr, flush=True)
        if callable(previous) and previous not in (signal.SIG_IGN, signal.SIG_DFL):
            previous(signum, _frame)

    signal.signal(signal.SIGTERM, interrupt)


def install_ctrlc_recorder() -> None:
    """SIGINT (Ctrl-C, the interactive resume) is recorded like SIGTERM.

    run_visible_emu turns SIGTERM into KeyboardInterrupt; a real Ctrl-C is a
    KeyboardInterrupt that never passes through the SIGTERM recorder, so
    without this the kill reason would be missing from the JSON even though
    the teardown itself ran. Chaining hands the interrupt to the default
    handler afterwards.
    """
    previous = signal.getsignal(signal.SIGINT)

    def interrupt(signum, frame):
        STATE['sigint'] = {'at': time.strftime('%Y-%m-%dT%H:%M:%S'),
                           'elapsed_s': round(time.monotonic()
                                              - STATE.get('t_qemu', time.monotonic()), 1)}
        print(f'INSTANT SIGINT received {STATE["sigint"]}', file=sys.stderr, flush=True)
        if callable(previous) and previous not in (signal.SIG_IGN, signal.SIG_DFL):
            previous(signum, frame)
        elif previous == signal.SIG_DFL:
            raise KeyboardInterrupt

    signal.signal(signal.SIGINT, interrupt)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--mode', choices=('cold', 'create', 'resume', 'smoke', 'check',
                                       'export-profile'), required=True)
    ap.add_argument('--label', default='run', help='run label; JSON at evidence/instant-boot-*/instant-<mode>-<label>.json')
    ap.add_argument('--tag', default=None, help='internal snapshot tag (default nacready, smoke for --mode smoke)')
    ap.add_argument('--overlay', type=Path, default=DEFAULT_OVERLAY,
                    help='qcow2 overlay over the read-only rootfs-sd.img (default %(default)s)')
    ap.add_argument('--evidence', type=Path, default=DEFAULT_EVIDENCE)
    ap.add_argument('--deadline', type=float, default=float(os.environ.get('IB_DEADLINE', '1500')))
    ap.add_argument('--tile', default='media', choices=('media', 'phone', 'settings', 'drive', 'apps', 'nav'))
    ap.add_argument('--no-click', action='store_true', help='resume: timing-only result, skip the tile click proof')
    args = ap.parse_args()
    install_sigterm_recorder()
    install_ctrlc_recorder()
    tag = args.tag or (SMOKE_TAG if args.mode == 'smoke' else DEFAULT_TAG)
    if not qemu_rt3.SNAPSHOT_TAG.fullmatch(tag):
        ap.error(f'--tag must match {qemu_rt3.SNAPSHOT_TAG.pattern}')

    overlay = args.overlay if args.overlay.is_absolute() else ROOT / args.overlay
    ev = args.evidence if args.evidence.is_absolute() else ROOT / args.evidence

    if args.mode == 'export-profile':
        return export_profile(overlay, tag, resume='NAC_RT_LOADVM' in os.environ)
    if args.mode == 'check':
        manifest, failures = verify_manifest(overlay, tag)
        if failures:
            for f in failures:
                print(f'manifest check FAILED: {f}', file=sys.stderr)
            return 1
        print(f'manifest OK: tag {tag!r} on {overlay} '
              f'(base {manifest.get("rootfs_base_sha256", "")[:12]}…, smp={manifest.get("smp")}, '
              f'mem={manifest.get("mem")}, tablet={manifest.get("tablet")})')
        return 0

    ev.mkdir(parents=True, exist_ok=True)
    # Labelled boot retry (B8 lottery, 2026-12-01): a stalled attempt writes its
    # own no-claim JSON and the retry gets a NEW label, so nothing is merged and
    # no claim can come from a boot that never saw the master.
    attempt = 1
    label = args.label
    while True:
        STATE['attempt'] = attempt
        rc = run_once(ap, args, overlay, tag, ev, label)
        reason = _last_reason(ev, args.mode, label)
        if reason != 'boot-stalled' or attempt > BOOT_RETRIES:
            if attempt > 1:
                print(f'INSTANT boot retry finished after {attempt} attempt(s); '
                      f'last reason={reason}', flush=True)
            return rc
        attempt += 1
        label = f'{args.label}-attempt{attempt}'
        print(f'INSTANT BOOT_RETRY reason=boot-stalled attempt={attempt} '
              f'label={label} first={args.label}', flush=True)


def _last_reason(ev: Path, mode: str, label: str) -> str | None:
    try:
        return json.loads((ev / f'instant-{mode}-{label}.json').read_text()).get('reason')
    except (OSError, ValueError):
        return None


def run_once(ap, args, overlay: Path, tag: str, ev: Path, label: str) -> int:
    """ONE attempt: gate, QEMU, witness, evidence. Returns the process code."""
    args = argparse.Namespace(**{**vars(args), 'label': label})
    # A QEMU lane must not inherit another attempt's run dir (the mailbox of
    # the stalled attempt is gone); `spy` sets this one fresh at spawn.
    STATE.pop('run_dir', None)
    STATE.pop('sigterm', None)
    STATE.pop('sigint', None)
    STATE.pop('liveness', None)
    STATE.pop('uncaught', None)
    STATE.pop('_host_snapshot', None)
    if args.mode == 'create':
        ensure_overlay(overlay, create=True)
    if args.mode == 'resume':
        ensure_overlay(overlay, create=False)
        manifest, failures = verify_manifest(overlay, tag)
        if failures:
            for f in failures:
                print(f'manifest check FAILED: {f}', file=sys.stderr)
            return 1
        STATE['manifest_verified'] = {'ok': True, 'tag': tag, 'overlay': str(overlay)}

    # Wait for THIS slot's window to be free before taking the QEMU gate
    # (otherwise the ViewerServer bind fails). The window comes from
    # qemu_slots, so a slot-2/3 lane waits on its own ports and never on
    # another slot's.
    port_wait = wait_for_ports(lane_ports(),
                               timeout=float(os.environ.get('IB_PORT_WAIT', '5400')))
    gate, gate_wait = bench_boot.acquire_gate()
    # Announce this lane's listeners to the gate before any QEMU exists: on
    # exit (including the keeper's kill) qemu_gate.sh records the release, so
    # a slot's ports are never left bound by a run that is already over.
    # Bare port rows: the gate records them but signals no pid.
    if os.environ.get('NAC_QEMU_GATE_HELD') == '1' and not os.environ.get('NAC_QEMU_LANE_PORTS'):
        os.environ['NAC_QEMU_LANE_PORTS'] = ' '.join(str(p) for p in lane_ports())
    base_sha = sha256_of(qemu_rt3.ROOTFS_SD) if args.mode in ('create', 'smoke') else None
    STATE.update(mode=args.mode, label=args.label, tag=tag, overlay=overlay,
                 evidence=ev, deadline=args.deadline, no_click=args.no_click,
                 tile=args.tile, gate_wait=gate_wait, base_sha256=base_sha,
                 port_wait=port_wait, routers=[],
                 evidence_path=str(ev / f'instant-{args.mode}-{args.label}.json'),
                 gate_nested=dict(bench_boot.NESTED_GATE.get('reused') or {}))
    # A run must leave its stage behind even if it is killed while still
    # booting (create-5: SIGKILL at the caller's deadline, no JSON at all).
    write_progress('starting')
    env = lane_env(args.mode, overlay if args.mode in ('create', 'resume') else None, tag)
    env['NAC_QEMU_GATE_HELD'] = '1'
    os.environ.update(lane_env_forwarded_keys(env))
    if args.mode in ('cold', 'smoke'):
        os.environ.pop('NAC_RT_DISK_OVERLAY', None)
        os.environ.pop('NAC_RT_LOADVM', None)

    real_popen = run_visible_emu.subprocess.Popen
    # Snapshot every launcher hook we replace below: `run_once` is called once
    # per attempt and the hooks are process-global. Without a restore, attempt
    # 2 would wrap attempt 1's spy (and any direct witness() test that follows
    # would inherit a spy whose closure rebinds STATE['liveness'] to an empty
    # monitor mid-run, hiding the real verdict).
    saved_hooks = {
        'Popen': real_popen,
        'build_native_viewer': run_visible_emu.build_native_viewer,
        'run_native_viewer': getattr(run_visible_emu, 'run_native_viewer', None),
        'run_headless_viewer': getattr(run_visible_emu, 'run_headless_viewer', None),
    }
    STATE['liveness'] = None

    def spy(cmd, *a, **k):
        try:
            STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
        except (ValueError, TypeError):
            pass
        # W88 fix (2026-12-18, w88-smoke-1 false 'qemu-died'): the spy used to
        # re-base the liveness monitor onto EVERY in-process Popen. The witness
        # heartbeat (write_progress -> bench_boot.host_snapshot) spawns
        # `qemu-system-arm --version`, a ~0.1 s probe that exits rc=0; the
        # monitor attached to it declared EXITED while QMP still answered
        # "running", so a healthy boot was torn down as 'qemu-died' and
        # STATE['t_qemu'] was reset by the probe, corrupting every relative
        # timestamp. Only spawns that own the monitor may touch
        # STATE['liveness'] / STATE['t_qemu'] (see _spy_owns_monitor).
        if not _spy_owns_monitor(cmd if isinstance(cmd, (list, tuple)) else [cmd]):
            return real_popen(cmd, *a, **k)
        # Re-base one monitor per launch onto the process we are about to
        # start (the run_dir exists only now, and smoke/loadvm boots spawn
        # QEMU through this same path).
        lv = instant_liveness.LivenessMonitor(
            STATE.get('run_dir'), interval=float(os.environ.get('IB_LIVENESS_S', '5')),
            raise_after=instant_liveness.DEFAULT_RAISE_AFTER)
        STATE['liveness'] = lv
        STATE['t_qemu'] = time.monotonic()
        lv.anchor()
        proc = real_popen(cmd, *a, **k)
        # Hand the QEMU child to the monitor the moment it exists: from here a
        # death is detected in <= one poll tick, whatever stage we are in.
        lv.attach(proc)
        return proc

    # capture the TileRouter instances created inside run_visible_emu.main()
    real_router_cls = nac_tile_router.TileRouter

    class CapturingRouter(real_router_cls):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            STATE['routers'].append(self)

    nac_tile_router.TileRouter = CapturingRouter
    run_visible_emu.build_native_viewer = lambda *a, **k: 'instant-headless'
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    sys.argv = (['instant-boot', '--mode', 'combined', '--skip-build',
                 '--console-commands', '--tile-router']
                + qemu_slots.lane_args(
                    slot_number(),
                    explicit_ports=os.environ.get('IB_PORTS'),
                    explicit_names=stream_names())
                + ['--scale', '1'])
    if sys.platform != 'darwin':
        sys.argv.append('--headless')
    evidence_path = ev / f'instant-{args.mode}-{args.label}.json'
    STATE['rc'] = None
    rc = None
    try:
        rc = run_visible_emu.main()
        STATE['rc'] = rc
    except BaseException as exc:
        # Runaway safety net: a BaseException that escaped the witness (a
        # SystemExit from deep inside the launcher, a stray KeyboardInterrupt)
        # still leaves the verdict in the JSON and a console copy. SIGKILL is
        # uncatchable by design; qemu_gate.sh's portable keeper covers that one
        # from outside (reason=gate-keeper in the keeper's verdict file).
        STATE['uncaught'] = {'type': type(exc).__name__, 'repr': repr(exc)[:2000],
                            'at': time.strftime('%Y-%m-%dT%H:%M:%S')}
        print(f'INSTANT uncaught {type(exc).__name__}: {exc!r}', file=sys.stderr, flush=True)
        # SystemExit carries its own status; everything else is a kill (the
        # witness records the signal, then the KeyboardInterrupt arrives here)
        # and the run reports failure instead of re-raising: the catchable path
        # is the one that must still write the verdict and the console copy.
        if isinstance(exc, SystemExit) and isinstance(exc.code, int):
            rc = exc.code
        else:
            # Killed (SIGINT/SIGTERM) or a launcher SystemExit(0) with a
            # witness-internal failure: the run never reached a verdict of its
            # own, so it must not report success either.
            rc = 1
        STATE['rc'] = rc
    finally:
        nac_tile_router.TileRouter = real_router_cls
        run_visible_emu.subprocess.Popen = saved_hooks['Popen']
        run_visible_emu.build_native_viewer = saved_hooks['build_native_viewer']
        if saved_hooks['run_native_viewer'] is not None:
            run_visible_emu.run_native_viewer = saved_hooks['run_native_viewer']
        if saved_hooks['run_headless_viewer'] is not None:
            run_visible_emu.run_headless_viewer = saved_hooks['run_headless_viewer']
        if args.mode in ('create', 'smoke') and base_sha is not None:
            STATE['base_sha256_after'] = sha256_of(qemu_rt3.ROOTFS_SD)
            if args.mode == 'create':
                STATE['snapshots_after'] = snapshot_list(overlay)
            # the JSON is written by the witness; patch the extra fields in now
            if evidence_path.exists():
                try:
                    data = json.loads(evidence_path.read_text())
                except (OSError, ValueError):
                    data = {}
                data['rootfs_base_sha256_before'] = base_sha
                data['rootfs_base_sha256_after'] = STATE['base_sha256_after']
                data['rootfs_base_untouched'] = base_sha == STATE['base_sha256_after']
                if args.mode == 'create':
                    data['qemu_img_snapshot_l'] = STATE['snapshots_after']
                if STATE.get('uncaught'):
                    data['uncaught'] = STATE['uncaught']
                write_evidence(evidence_path, data)
        run_dir = STATE.get('run_dir')
        if run_dir:
            try:
                shutil.copy(Path(run_dir) / 'console.log',
                            ev / f'instant-{args.mode}-{args.label}-console.log')
            except OSError:
                pass
        # Every exit path (including a witness crash before finish()) leaves a
        # JSON behind: the run's configuration and the failure it reached.
        # A run that was stopped (signal, deadline) can leave only the
        # in-progress heartbeat: upgrade it so the JSON says terminated, keeps
        # the exact stage and records the signal, instead of looking like a run
        # that never started.
        if evidence_path.exists():
            try:
                data = json.loads(evidence_path.read_text())
            except (OSError, ValueError):
                data = None
            if isinstance(data, dict) and data.get('reason') == 'in-progress':
                if STATE.get('uncaught'):
                    # the launcher raised before the witness could write a
                    # result: name the exception instead of a generic stop
                    data['reason'] = 'uncaught-' + STATE['uncaught']['type']
                    data['uncaught'] = STATE['uncaught']
                else:
                    data['reason'] = 'terminated-before-result'
                data['terminated_stage'] = data.get('stage')
                data['sigterm'] = STATE.get('sigterm')
                data['sigint'] = STATE.get('sigint')
                data['host_liveness'] = _safe_liveness_summary()
                data['note'] = ('the run was stopped before it produced a result; '
                                'stage is the last one it reached')
                write_evidence(evidence_path, data)
        if not evidence_path.exists():
            write_evidence(evidence_path, {
                'mode': args.mode, 'label': args.label, 'tag': tag,
                'reason': ('uncaught-' + STATE['uncaught']['type'])
                          if STATE.get('uncaught') else 'witness-did-not-write-evidence',
                'overlay': str(overlay),
                'liveness': _liveness_kind(args.mode, args.no_click),
                'loadvm': os.environ.get('NAC_RT_LOADVM'),
                'run_dir': run_dir,
                'env': bench_boot.env_snapshot(os.environ),
                'host': bench_boot.host_snapshot(),
                'gate_wait_seconds': round(STATE.get('gate_wait', 0.0), 1),
                'port_wait_seconds': round(STATE.get('port_wait', 0.0), 1),
                'host_liveness': _safe_liveness_summary(),
                'uncaught': STATE.get('uncaught'),
                'rootfs_base_sha256_before': base_sha,
                'rootfs_base_sha256_after': STATE.get('base_sha256_after'),
                'rootfs_base_untouched': (base_sha == STATE.get('base_sha256_after')),
                'vehicle_tested': False, 'installable': False,
                'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
            })
        bench_boot.release_gate(gate)
    return rc if isinstance(rc, int) else 1


if __name__ == '__main__':
    raise SystemExit(main())
