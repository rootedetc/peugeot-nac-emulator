#!/usr/bin/env python3
"""Wave-2 launcher: one gated command per lane, one worktree per lane.

Why this module exists
----------------------
The 2026-12-07/08 waves learned two hard facts that make "start six QEMUs" a
planning problem, not a shell one-liner:

* **one QEMU per worktree.** ``tools/qemu_rt3.py`` takes an exclusive
  ``emulator-rt/images/.qemu-rt.lock`` inside its own workspace before booting
  (``tools/qemu_rt3.py:1641``), so two lanes sharing a worktree can never run
  at once - the loser exits before QEMU starts. Parallel lanes need one
  *worktree* each (the g2-w1..w6 copies exist for exactly this), on top of the
  one-*host* concern the gate already handles with slots.
* **the first wave's launch lines were hand-typed.** The g2 x6 batch ran with
  ``NAC_RT_AFW_NATIVE=1`` instead of the rt-start W1 set and every tile died
  before its first command; the B8 batch inherited the same line. A lane plan
  that is *generated* from the lane spec cannot drift from the pin.

What it does (all offline: it starts no QEMU by itself)
-------------------------------------------------------
Given a plan (``b8`` = control x N + shim x N, and/or ``g2`` = one boot per
tile), it

1. **plans the lanes** as pure data: lane name, worktree, branch, slot, run
   dir, memory, and the exact ``K=V … sh tools/qemu_gate.sh <cmd>`` line;
2. **creates the per-lane worktrees** with ``git worktree add -B <branch>
   <path> <base>`` when they are missing (reused, clean ones when they exist);
3. **stages the guest runtime** in each worktree: either a real
   ``NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`` per worktree, or a
   read-only copy of a prebuilt ``emulator-rt/images/rt.cpio.gz`` whose
   SHA-256 is recorded in the plan (``--share-payload``, the default for a
   wave: the image is host-side emulator output, it stays writable only in
   the source worktree, and the reader only reads it);
4. **prints (or writes) the launch list**, one line per lane, plus a stop /
   status / verdict command per lane. Nothing is claimed by printing.

Design rules it keeps
---------------------
* **Gate only.** Every generated command starts with ``sh tools/qemu_gate.sh``
  and ``NAC_QEMU_SLOTS=10``; slots are 1..10 and must be distinct.
* **Slot -> port window** comes from ``tools/qemu_slots.py`` (``100*(n-1)``),
  never from a local copy, so a lane can never land in another lane's window.
* **Short run dirs.** QEMU binds its QMP socket relative to the run dir; a path
  longer than 70 bytes is refused at plan time (the same limit
  ``tools/g2_combined.py`` enforces before it boots).
* **Light guests.** ``NAC_RT_SMP=1``, ``NAC_RT_MEM=512M`` except the heavy
  lanes (phone / nav / settings, each named in ``HEAVY_TILES``) at 1G.
* **Slot bounds.** Ten slots per host (``MAX_SLOT``). B8 A/B (``2*count``) plus
  g2 x6 is twelve lanes at the brief's ``count=3``, so ``--lane all`` is
  refused by the slot check and the two families run as two commands in the
  brief order (B8 first; g2 on the slots it frees).
* **Probe lanes first** (``--lane probe``, 3 boots): staging only, always
  no-claim. They prove the guest image carries what the B8 arms preload
  (``NAC_MASTER_PRELOAD path=`` / the provider's own markers) before six boots
  are spent measuring with knobs that might be inert.
* **B8 A/B exactly as the pin** (``notes/re/b8-master-stall-2026-12-07.md`` §7):
  CONTROL ``NAC_RT_MASTER_GATE=1
  NAC_MASTER_PRELOAD=/tmp/nac/libNacMasterGateProbe.so`` (plus
  ``NAC_MASTER_GUARD=1``: without the guard ``NAC_MASTER_PRELOAD`` is silently
  ignored, §6 trap); SHIM adds ``NAC_RT_PROFILE_PROVIDER_MULTI=1
  NAC_RT_PROFILE_MOCK=0``.
* **g2 tiles** carry the §3 env of ``notes/g2-combined-2026-12-08.md`` plus the
  2026-12-08 fix (``NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1`` on every tile, from
  ``tools/g2_combined.LANE_ENV``).
* **`--dry-run`** prints the full plan and touches nothing (no worktree, no
  payload copy, no file).

Honesty: this module produces *commands*, never verdicts. It starts no QEMU,
writes no evidence, and every plan line it prints is a thing to run, not a
result. ``vehicle_tested=false``, ``installable=false``.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

# QMP socket path limit shared with g2_combined (a run dir under a long temp
# path breaks the boot before it starts: 104-byte unix socket minus the socket
# name QEMU appends).
MAX_RUN_DIR_BYTES = 70
# Gate slots (owner directive 2026-12-06): ten concurrent QEMUs on this host.
MAX_SLOT = 10
DEFAULT_SLOTS = 10
# Heavy tiles: the four apps that need 1 GiB in the documented run plans
# (phone is "the heaviest of the five", settings/apps/drive carry services,
# nav carries the mock + holder bind). media and drive stay at 512M.
HEAVY_TILES = ('phone', 'nav', 'settings')
MEM_LIGHT = '512M'
MEM_HEAVY = '1G'
# rt-start's own image filenames (tools/qemu_rt3.py: RT = ROOT/emulator-rt/images)
IMAGE_FILES = ('rt.cpio.gz', 'rt-stock.cpio.gz')
DEFAULT_WORKTREE_ROOT = '/tmp/nac-wave2'
DEFAULT_RUN_ROOT = '/tmp/w2'

# --------------------------------------------------------------------------
# lane specs (pure data; every command is generated from these)
# --------------------------------------------------------------------------
# The witness baseline both arms share (b8 pin §7: witness lane, one at a
# time, NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M, SIX_EVIDENCE short).
# The W1 set is part of the baseline now: without it the guest hooks that
# bring the internal app up are inert (the 2026-12-08 g2 lesson) and a stall
# cannot be told apart from a hook that was never armed.
B8_COMMON = {
    'NAC_RT_STREAM_PARK': '0',
    'NAC_RT_CRASH_PRELOAD': '1',
    'NAC_HOME_TRACE': '1',
    'NAC_HOME_HKS': '1',
    'NAC_HOME_PROBE': '0',          # the probe build is the apps-run1 139 artefact
    'NAC_HOME_CMD_RETRIES': '1',    # a second press is a second dispatch
    'SIX_HOME_TRACE': '1',
    'SIX_BOOT_RETRIES': '0',
    'SIX_TILE_RETRIES': '0',
    'SIX_DEADLINE': '1800',
    'SIX_APP_WAIT': '300',
    'SIX_PREFLIGHT_WAIT': '300',
    # rt-start W1 internal-app registration (2026-12-08 fix; see g2 LANE_ENV)
    'NAC_W1_BROKER_HOOK': '1',
    'NAC_W1_ONCE': '1',
    'NAC_W1_BROKER_SECS': '150',
}
B8_ARMS = {
    # CONTROL: measure only. The probe must NOT change the rate.
    'control': {
        'NAC_MASTER_GUARD': '1',
        'NAC_RT_MASTER_GATE': '1',
        'NAC_MASTER_PRELOAD': '/tmp/nac/libNacMasterGateProbe.so',
    },
    # SHIM: control + the multi-client ProfileManagement provider.
    'shim': {
        'NAC_MASTER_GUARD': '1',
        'NAC_RT_MASTER_GATE': '1',
        'NAC_MASTER_PRELOAD': '/tmp/nac/libNacMasterGateProbe.so',
        'NAC_RT_PROFILE_PROVIDER_MULTI': '1',
        'NAC_RT_PROFILE_MOCK': '0',
    },
}
# One warm-up tile for the B8 question: media is the lightest documented tile
# (512M, no PCL/RCT fixture) and the home witness has run it before, so a
# stall in this lane is the master gate and not app data.
B8_TILE = 'media'

# PROBE lanes (2026-12-08): before either real arm, prove the staging on the
# guest. The B8 shims are only meaningful if the guest sees
# /tmp/nac/libNacMasterGateProbe.so (and the provider .so) — the ext-temp run7
# lesson: a knob that never reaches the guest measures "off". A probe boots the
# combined HMI lane (app stream only, no tile click) and runs ONE stock HOME
# dispatch (`NAC_HOME_PROBE=0`; the input path itself, through the unchanged
# emulator-rt/guest/nac-home-cmd.sh), then prints whether the run is
# DISPATCH-ONLY. The observer is the existing six_tile_witness with the warm-up
# tile selected and never clicked, so **a probe is always no-claim** by
# construction: it can never produce a G2/B8 tile verdict.
PROBE_COMMON = {
    'NAC_RT_STREAM_PARK': '0',
    'NAC_RT_CRASH_PRELOAD': '1',
    'NAC_HOME_TRACE': '1',
    'NAC_HOME_HKS': '1',
    'NAC_HOME_PROBE': '0',          # never the probe build (a 2nd dispatch)
    'NAC_W1_BROKER_HOOK': '1',
    'NAC_W1_ONCE': '1',
    'NAC_W1_BROKER_SECS': '150',
}
# A probe proves the *staging*, so it uses the same delivered payload the real
# arm will: the B8 arm's knobs (NAC_RT_MASTER_GATE + the preload) are what the
# guest must act on. `nodisp` leaves them out and only checks what a shared
# image contains.
PROBE_VARIANTS = {
    'arm': {},                        # control staging (probe observer only)
    'shim': {'NAC_RT_PROFILE_PROVIDER_MULTI': '1', 'NAC_RT_PROFILE_MOCK': '0'},
    'nodisp': {},                     # nothing armed: staging checks only
}
PROBE_ENV = {
    'SIX_DEADLINE': '1200',
    'SIX_APP_WAIT': '120',
    'SIX_PREFLIGHT_WAIT': '120',
}


def probe_env(variant: str) -> dict:
    """One probe lane's env: staging knobs per variant, witness timeouts."""
    if variant not in PROBE_VARIANTS:
        raise ValueError('unknown probe variant %r (known: %s)'
                         % (variant, ', '.join(PROBE_VARIANTS)))
    env = dict(PROBE_COMMON)
    env.update(PROBE_ENV)
    if variant in ('arm', 'shim'):
        env.update({'NAC_RT_MASTER_GATE': '1',
                    'NAC_MASTER_GUARD': '1',
                    'NAC_MASTER_PRELOAD': '/tmp/nac/libNacMasterGateProbe.so'})
    env.update(PROBE_VARIANTS[variant])
    return env


# g2 tiles: the §3 rows of notes/g2-combined-2026-12-08.md, verbatim, with the
# W1 hook on every row (see the 2026-12-08 wave entry on the board).
G2_COMMON = {
    'NAC_RT_STREAM_PARK': '0',
    'NAC_RT_CRASH_PRELOAD': '1',
    'NAC_HOME_TRACE': '1',
    'NAC_HOME_HKS': '1',
    'NAC_HOME_PROBE': '0',
    'NAC_HOME_CMD_RETRIES': '1',
    'SIX_HOME_TRACE': '1',
    'SIX_BOOT_RETRIES': '0',
    'SIX_TILE_RETRIES': '0',
    'SIX_DEADLINE': '1800',
    'SIX_APP_WAIT': '300',
    'SIX_PREFLIGHT_WAIT': '300',
    'NAC_W1_BROKER_HOOK': '1',
    'NAC_W1_ONCE': '1',
    'NAC_W1_BROKER_SECS': '150',
}
G2_TILES = {
    'media': {'NAC_TILE_MMS_MODE': 'mock', 'NAC_MMS_MOCK_DEVICE': 'jukebox'},
    'phone': {},
    'settings': {'NAC_RT_PCL_FIXTURE': '1',
                 'NAC_RT_PCL_FIXTURE_APPS': 'ovip-sys-hmi-settings'},
    'drive': {'NAC_RT_APP_SERVICES': '1', 'NAC_RT_SEED_RCT': '1',
              'NAC_RT_SEED_RCT_FACTORY': '1', 'NAC_RT_PCL_FIXTURE': '1',
              'NAC_RT_PCL_FIXTURE_APPS': 'ovip-sys-veh-drive-app'},
    'apps': {'NAC_RT_APP_SERVICES': '1', 'NAC_RT_SEED_RCT': '1',
             'NAC_RT_SEED_RCT_FACTORY': '1', 'NAC_RT_PCL_FIXTURE': '1',
             'NAC_RT_PCL_FIXTURE_APPS': 'ovip-sys-conn-internet-app',
             'NAC_RT_DLT': '1'},
    'nav': {'NAC_RT_NAV_FDT': '1', 'NAC_RT_NAVCORE_MOCK': '1',
            'NAC_RT_NAV_HOLDER_BIND': '1'},
}
# Report order: apps first on the board, then the light tiles, nav last (it is
# reported as separate:nav and legitimately aborts).
G2_ORDER = ('media', 'phone', 'settings', 'drive', 'apps', 'nav')
G2_HELD_OUT = ('nav',)


# --------------------------------------------------------------------------
# small pure helpers (the unit tests drive exactly these)
# --------------------------------------------------------------------------
def run_dir_bytes(run_dir) -> int:
    return len(str(run_dir).encode())


def _ports(slot: int):
    """The slot's 55xx window (tools/qemu_slots.py is the one definition)."""
    import qemu_slots  # noqa: PLC0415 - import-time env read, keep it lazy
    return qemu_slots.slot_ports(slot)


def tile_mem(tile: str) -> str:
    return MEM_HEAVY if tile in HEAVY_TILES else MEM_LIGHT


def lane_env(arm: str) -> dict:
    """B8: the shared witness baseline + one arm. Raises on an unknown arm."""
    if arm not in B8_ARMS:
        raise ValueError('unknown B8 arm %r (known: %s)'
                         % (arm, ', '.join(B8_ARMS)))
    env = dict(B8_COMMON)
    env.update(B8_ARMS[arm])
    return env


def g2_env(tile: str) -> dict:
    """g2: the shared observer baseline + the tile's fixture knobs."""
    if tile not in G2_TILES:
        raise ValueError('unknown g2 tile %r (known: %s)'
                         % (tile, ', '.join(G2_TILES)))
    env = dict(G2_COMMON)
    env.update(G2_TILES[tile])
    return env


def check_run_dir(run_dir) -> None:
    """Refuse a run dir the QMP socket cannot live under (before anything)."""
    size = run_dir_bytes(run_dir)
    if size > MAX_RUN_DIR_BYTES:
        raise ValueError('run dir %s is %d bytes (max %d): QEMU binds its QMP '
                         'socket relative to the run dir; use a short /tmp path'
                         % (run_dir, size, MAX_RUN_DIR_BYTES))


def check_slots(slots) -> dict:
    """Slots must be distinct and inside the gate's 1..N range.

    Returns the host bounds a plan is subject to (``{max_slot, count}``) so a
    caller can report them instead of silently truncating a lane list.
    """
    slots = list(slots)
    bad = [s for s in slots if not isinstance(s, int) or not 1 <= s <= MAX_SLOT]
    if bad:
        raise ValueError('%d lane(s) need slot(s) %r outside 1..%d: the host '
                         'has %d gate slots - run the B8 A/B family and the g2 '
                         'family as two commands (the brief order), or pass a '
                         'smaller --count'
                         % (len(slots), bad, MAX_SLOT, MAX_SLOT))
    if len(set(slots)) != len(slots):
        dupes = sorted({s for s in slots if slots.count(s) > 1})
        raise ValueError('slot(s) %r assigned to more than one lane' % (dupes,))
    return {'max_slot': MAX_SLOT, 'count': len(slots),
            'min': min(slots) if slots else None,
            'max': max(slots) if slots else None}


def check_run_dirs(run_dirs) -> None:
    """Every lane run dir must be short and planned once."""
    seen = set()
    for run_dir in run_dirs:
        check_run_dir(run_dir)
        real = str(Path(str(run_dir)))
        if real in seen:
            raise ValueError('run dir %s planned twice' % real)
        seen.add(real)


def shell_env(env: dict) -> str:
    """`K=V K=V` in a stable order (shlex-quoted: values stay literal)."""
    return ' '.join('%s=%s' % (k, shlex.quote(str(env[k])))
                    for k in sorted(env))


def lane_command(lane: dict) -> str:
    """The ONE line a lane runs: env + gate + the tool, from the lane data."""
    return ('cd %s && %s sh tools/qemu_gate.sh %s'
            % (shlex.quote(lane['worktree']),
               shell_env(lane['env']),
               lane['cmd']))


def lane_row(lane: dict) -> dict:
    """What a board/plan shows for one lane (no filesystem access)."""
    return {
        'lane': lane['name'],
        'kind': lane['kind'],
        'worktree': lane['worktree'],
        'branch': lane['branch'],
        'slot': lane['slot'],
        'run_dir': lane['run_dir'],
        'mem': lane['env'].get('NAC_RT_MEM'),
        'command': lane_command(lane),
    }


# --------------------------------------------------------------------------
# plan construction (pure: no filesystem, no git)
# --------------------------------------------------------------------------
def _lane(*, name, kind, worktree, branch, slot, run_dir, mem, env, cmd,
          tile=None, arm=None, report=None) -> dict:
    full = {'NAC_QEMU_SLOTS': str(DEFAULT_SLOTS),
            'NAC_QEMU_SLOT_PREF': str(slot),
            'NAC_RT_SMP': '1',
            'NAC_RT_MEM': mem}
    full.update(env)
    check_run_dir(run_dir)
    return {'name': name, 'kind': kind, 'worktree': str(worktree),
            'branch': branch, 'slot': slot, 'run_dir': str(run_dir),
            'env': full, 'cmd': cmd, 'tile': tile, 'arm': arm,
            'report': report}


def plan_b8(*, count: int, worktrees, slots, run_root=DEFAULT_RUN_ROOT,
            tile: str = B8_TILE) -> list[dict]:
    """control x count, then shim x count (the pin's order: C first)."""
    if count < 1:
        raise ValueError('b8 count must be >= 1')
    lanes = []
    arms = ['control'] * count + ['shim'] * count
    if len(slots) < len(arms):
        raise ValueError('%d B8 lanes need %d slots (got %d)'
                         % (len(arms), len(arms), len(slots)))
    for i, (arm, wt, slot) in enumerate(zip(arms, worktrees, slots), start=1):
        short = 'c' if arm == 'control' else 's'
        run_dir = Path(run_root) / ('b8%s-%d' % (short, i))
        env = lane_env(arm)
        env.update({'SIX_TILES': tile, 'SIX_EVIDENCE': str(run_dir)})
        lanes.append(_lane(
            name='b8-%s-%02d' % (arm, i), kind='b8',
            worktree=wt, branch='zeron/b8-%s-%02d' % (short, i),
            slot=slot, run_dir=run_dir, mem=tile_mem(tile), env=env,
            cmd='python3 -u tools/six_tile_witness.py', tile=tile, arm=arm,
            report=str(run_dir / 'summary.json')))
    return lanes


def plan_g2(*, worktrees, slots, run_root=DEFAULT_RUN_ROOT,
            tiles=G2_ORDER) -> list[dict]:
    """One boot per tile; the nav tile is held out but still gets a lane."""
    tiles = [t for t in tiles]
    if len(slots) < len(tiles):
        raise ValueError('%d g2 lanes need %d slots (got %d)'
                         % (len(tiles), len(tiles), len(slots)))
    lanes = []
    for i, (tile, wt, slot) in enumerate(zip(tiles, worktrees, slots), start=1):
        run_dir = Path(run_root) / ('g2-%s-%d' % (tile, i))
        env = g2_env(tile)
        lanes.append(_lane(
            name='g2-%s-%02d' % (tile, i), kind='g2',
            worktree=wt, branch='zeron/g2-%s-%02d' % (tile, i),
            slot=slot, run_dir=run_dir, mem=tile_mem(tile), env=env,
            cmd='python3 -u tools/g2_combined.py --tile %s --evidence %s'
                % (tile, shlex.quote(str(run_dir))),
            tile=tile, report=str(run_dir / 'g2-verdicts.json')))
    return lanes


def plan_probe(*, worktrees, slots, run_root=DEFAULT_RUN_ROOT,
               variants=('nodisp', 'arm', 'shim'),
               tile: str = B8_TILE) -> list[dict]:
    """Staging probes: one boot each, always no-claim (warm-up tile, no click)."""
    variants = list(variants)
    if len(slots) < len(variants):
        raise ValueError('%d probe lanes need %d slots (got %d)'
                         % (len(variants), len(variants), len(slots)))
    lanes = []
    for i, (variant, wt, slot) in enumerate(zip(variants, worktrees, slots),
                                           start=1):
        run_dir = Path(run_root) / ('pb-%s-%d' % (variant, i))
        env = probe_env(variant)
        env.update({'SIX_TILES': tile, 'SIX_EVIDENCE': str(run_dir)})
        lanes.append(_lane(
            name='probe-%s-%02d' % (variant, i), kind='probe',
            worktree=wt, branch='zeron/probe-%s-%02d' % (variant, i),
            slot=slot, run_dir=run_dir, mem=tile_mem(tile), env=env,
            cmd='python3 -u tools/six_tile_witness.py', tile=tile,
            arm=variant, report=str(run_dir / 'summary.json')))
    return lanes


def plan_wave(*, wave: str, count: int = 3, tiles=G2_ORDER,
              worktree_root=DEFAULT_WORKTREE_ROOT,
              run_root=DEFAULT_RUN_ROOT, slot_start: int = 1,
              prefix: str = 'w2') -> dict:
    """The whole plan: slot assignment, worktree paths, env, commands.

    ``wave='all'`` (B8 x2*count + g2 x6) needs 12 lanes and the host has ten
    slots: that combination is REFUSED here with the pre-assigned
    ``--lane b8`` / ``--lane g2`` plans named instead (the g2 slots of the B8
    plan are free again once B8 finishes - see notes/wave2-launch-2026-12-08.md).
    """
    if wave not in ('probe', 'b8', 'g2', 'all'):
        raise ValueError('unknown wave %r (probe|b8|g2|all)' % (wave,))
    worktree_root = Path(worktree_root)
    lanes: list[dict] = []
    slot = slot_start
    if wave == 'probe':
        n = len(PROBE_VARIANTS)
        wts = [worktree_root / ('%s-pb-%02d' % (prefix, i))
               for i in range(1, n + 1)]
        lanes += plan_probe(worktrees=wts, slots=list(range(slot, slot + n)),
                            run_root=run_root)
        slot += n
    # Slots are GLOBAL to the host: the two sub-plans of `--lane all` are
    # laid out back to back here (and the combination is still subject to the
    # MAX_SLOT check below).
    if wave in ('b8', 'all'):
        n = 2 * count
        wts = [worktree_root / ('%s-b8-%02d' % (prefix, i))
               for i in range(1, n + 1)]
        lanes += plan_b8(count=count, worktrees=wts,
                         slots=list(range(slot, slot + n)), run_root=run_root)
        slot += n
    if wave in ('g2', 'all'):
        n = len(tiles)
        wts = [worktree_root / ('%s-g2-%02d' % (prefix, i))
               for i in range(1, n + 1)]
        lanes += plan_g2(worktrees=wts, slots=list(range(slot, slot + n)),
                         run_root=run_root, tiles=tiles)
        slot += n
    slot_bounds = check_slots([lane['slot'] for lane in lanes])
    check_run_dirs([lane['run_dir'] for lane in lanes])
    return {'wave': wave, 'lanes': lanes,
            'worktree_root': str(worktree_root), 'run_root': str(run_root),
            'slots': [lane['slot'] for lane in lanes],
            'slot_bounds': slot_bounds,
            'vehicle_tested': False, 'installable': False}


# --------------------------------------------------------------------------
# verdict / operations the plan prints per lane (read-only)
# --------------------------------------------------------------------------
def status_command(lane: dict) -> list[str]:
    """Read-only checks: no QEMU? no lock? what is in the run dir?"""
    return [
        'pgrep -fl qemu-system-arm || echo "no qemu running"',
        'test -e %s/emulator-rt/images/.qemu-rt.lock && echo "LOCK PRESENT" '
        '|| echo "no worktree lock"' % shlex.quote(lane['worktree']),
        'ls -la %s 2>/dev/null || echo "no run dir yet"'
        % shlex.quote(lane['run_dir']),
    ]


def stop_command(lane: dict) -> str:
    """Stop one lane ONLY: its own run dir's qmp socket, never a pid guess."""
    return ('test -S %s/qmp.sock && python3 -c "import socket,sys;'
            's=socket.socket(socket.AF_UNIX);s.connect(sys.argv[1]);'
            's.sendall(b\'{\"execute\":\"quit\"}\\r\\n\');s.close()" '
            '%s || echo "no qmp socket in %s"'
            % (shlex.quote(lane['run_dir']), shlex.quote(lane['run_dir']),
               lane['run_dir']))


def verdict_readout(lane: dict) -> dict:
    """The per-lane readout the lead greps (paths, never a claim)."""
    rd = lane['run_dir']
    if lane['kind'] == 'probe':
        # staging first: what the guest image actually contains, then the arm's
        # own markers. A probe never presses HOME; its only input is the stock
        # path's own boot, so nothing here is a tile verdict.
        greps = [
            "grep -a 'NAC_MASTER_GATESTAGE' %s/console*.log   # in-guest "
            "staging (probe lane observer)" % rd,
            "grep -a 'NAC_MASTER_PRELOAD path=' %s/console*.log"
            "   # nodisp variant: must be ABSENT" % rd,
            "grep -aE 'NAC_MASTER_(START|WAIT|START_FAILED)' "
            "%s/console*.log   # the boot reached the master" % rd,
            "grep -aE 'SIX PREFLIGHT|SIX DONE|NO-DISPATCH-PROBE' "
            "%s/console*.log   # observer line; no tile was clicked" % rd,
        ]
        if lane.get('arm') == 'shim':
            greps.append(
                "grep -aE 'NAC_PROFILE_MULTI_(READY|NAME_OWNED)' "
                "%s/console*.log /tmp/nac-profile-multi.log | head -5" % rd)
        return {'console': '%s/console*.log' % rd, 'greps': greps,
                'shim_only': [], 'report': lane['report'], 'claimed': False}
    if lane['kind'] == 'b8':
        return {
            'console': '%s/console*.log' % rd,
            'greps': [
                "grep -a 'NAC_MASTER_PRELOAD path=' %s/console*.log" % rd,
                "grep -aE 'NAC_MASTER_GATE_(READY|OPCODES|ARMED)' "
                "%s/console*.log %s/master-stderr*.log" % (rd, rd),
                "grep -ac 'NAC_MASTER_GATE_PATCH_REFUSED' "
                "%s/console*.log %s/master-stderr*.log   # must be 0" % (rd, rd),
                "grep -a 'NAC_MASTER_GATE_THIS' %s/console*.log "
                "%s/master-stderr*.log   # state=fired | waiting_f5 | waiting_f6"
                % (rd, rd),
                "grep -aE 'NAC_MASTER_(START|WAIT|START_FAILED)' "
                "%s/console*.log   # owned=1 | START_FAILED" % rd,
            ],
            # only the shim arm runs the provider: the control arm must not
            # be read as if it had (a missing marker there would be a false
            # 'inert' reading of a lane that never armed it)
            'shim_only': ([
                "grep -aE 'NAC_PROFILE_MULTI_(READY|NAME_OWNED|REGISTER|NOTIFY)' "
                "%s/console*.log /tmp/nac-profile-multi.log" % rd,
            ] if lane.get('arm') == 'shim' else []),
            'report': lane['report'],
            'claimed': False,
        }
    return {
        'console': '%s/console*.log' % rd,
        'greps': [
            "tail -3 %s/console*.log" % rd,
            "grep -aE 'G2 (PREFLIGHT|DONE)|G2 [a-z]+ (open=|home=)' "
            "%s/console*.log" % rd,
            "grep -a 'G2 LANE_ENV' %s/console*.log   # the 2026-12-08 fix "
            "armed W1" % rd,
        ],
        'shim_only': [],
        'report': lane['report'],
        'claimed': False,
    }


def aggregate_command(run_root=DEFAULT_RUN_ROOT, slots=None, out=None) -> str:
    """The D9 aggregate at the end of the wave (one command, no QEMU)."""
    dirs = []
    if slots:
        for i, (tile, slot) in enumerate(zip(G2_ORDER, slots), start=1):
            dirs.append('%s/g2-%s-%d' % (run_root, tile, i))
    else:
        dirs = ['%s/g2-%s-<slot>' % (run_root, t) for t in G2_ORDER]
    out = out or 'evidence/acceptance-report-wave2'
    return ('python3 tools/acceptance_aggregate.py --root evidence '
            '--g2 %s --out %s' % (' '.join(dirs), out))


# --------------------------------------------------------------------------
# filesystem operations (only after --dry-run is ruled out)
# --------------------------------------------------------------------------
def sha256_file(path: Path) -> str | None:
    try:
        h = hashlib.sha256()
        with path.open('rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def images_present(worktree: Path) -> list[str]:
    """Which rt-start images exist in a worktree (read-only check)."""
    d = Path(worktree) / 'emulator-rt' / 'images'
    return [name for name in IMAGE_FILES if (d / name).exists()]


def worktree_known(path: Path, *, root: Path = ROOT) -> bool:
    """Is `path` already a registered worktree of this repository?

    A worktree whose directory was deleted is still listed by git but marked
    ``prunable``; it is NOT a usable lane worktree.
    """
    try:
        out = subprocess.run(['git', 'worktree', 'list', '--porcelain'],
                             cwd=str(root), capture_output=True, text=True,
                             timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    if out.returncode != 0:
        return False
    real = os.path.realpath(str(path))
    entries: list[dict] = []
    cur: dict | None = None
    for line in out.stdout.splitlines():
        if not line.strip():
            if cur is not None:
                entries.append(cur)
                cur = None
            continue
        key, _, value = line.partition(' ')
        if key == 'worktree':
            cur = {'worktree': value, 'prunable': False}
        elif cur is not None and key == 'prunable':
            cur['prunable'] = True
    if cur is not None:
        entries.append(cur)
    return any(os.path.realpath(e['worktree']) == real and not e['prunable']
               for e in entries)


def dirty_worktree(path: Path) -> bool:
    try:
        out = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'],
                             cwd=str(path), capture_output=True, text=True,
                             timeout=60)
        if out.returncode != 0:
            return True
        return bool(out.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        return True


def ensure_worktree(lane: dict, *, base: str, log=print) -> dict:
    """Create the lane's worktree/branch if missing; never touch a dirty one.

    ``git worktree add -B <branch> <path> <base>`` is idempotent for a clean
    worktree that already sits on that branch; a reused worktree with local
    changes is refused (a lane must not boot someone else's half-edit).
    """
    repo = ROOT              # the repository the lanes are worktrees of
    wt = Path(lane['worktree'])
    if wt.exists():
        if not worktree_known(wt, root=repo):
            # 1. a registration git reports prunable (directory deleted) is a
            #    stale RECORD: clearing it is metadata only. 2. a directory that
            #    is not a worktree at all is left ALONE (never deleted); git
            #    worktree add refuses to write into it and that error is the
            #    right outcome.
            subprocess.run(['git', 'worktree', 'prune'], cwd=str(repo),
                           capture_output=True, text=True, timeout=120)
            if not worktree_known(wt, root=repo):
                raise RuntimeError('%s exists but is not a worktree of %s'
                                   % (wt, repo))
        if dirty_worktree(wt):
            raise RuntimeError('%s has local changes; refusing to boot a lane '
                               'in a dirty worktree' % wt)
        log('worktree reuse %s (%s)' % (wt, lane['branch']))
        return {'worktree': str(wt), 'created': False}
    wt.parent.mkdir(parents=True, exist_ok=True)
    out = subprocess.run(['git', 'worktree', 'add', '-B', lane['branch'],
                          str(wt), base], cwd=str(repo), capture_output=True,
                         text=True, timeout=600)
    if out.returncode != 0:
        raise RuntimeError('git worktree add failed for %s: %s'
                           % (wt, (out.stderr or out.stdout).strip()))
    log('worktree created %s (%s from %s)' % (wt, lane['branch'], base))
    return {'worktree': str(wt), 'created': True}


def stage_payload(lane: dict, *, share_from: Path | None = None,
                  build: bool = False, log=print) -> dict:
    """Give the lane a guest runtime: a copy of a prebuilt image, or a build.

    ``share_from``: a worktree that already holds ``emulator-rt/images``. Its
    images are copied (read-only source, never written). ``build``: run
    ``NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`` inside the lane worktree
    (expensive; the fleet brief says only right before a runtime slot).
    """
    wt = Path(lane['worktree'])
    have = images_present(wt)
    if have:
        d = wt / 'emulator-rt' / 'images'
        return {'worktree': str(wt), 'mode': 'existing',
                'images': {n: sha256_file(d / n) for n in have}}
    if share_from is not None:
        src = Path(share_from) / 'emulator-rt' / 'images'
        src_names = [n for n in IMAGE_FILES if (src / n).exists()]
        if 'rt.cpio.gz' not in src_names:
            raise RuntimeError('%s has no rt.cpio.gz to share' % src)
        dst = wt / 'emulator-rt' / 'images'
        dst.mkdir(parents=True, exist_ok=True)
        copied = {}
        for name in src_names:
            shutil.copyfile(src / name, dst / name)
            copied[name] = sha256_file(dst / name)
            if copied[name] != sha256_file(src / name):
                raise RuntimeError('payload copy %s -> %s changed bytes'
                                   % (src / name, dst / name))
        log('payload shared %s -> %s (%s)' % (src, dst, copied['rt.cpio.gz']))
        return {'worktree': str(wt), 'mode': 'shared', 'images': copied,
                'source': str(src)}
    if build:
        log('building payload in %s …' % wt)
        out = subprocess.run([sys.executable, 'tools/prepare_rt.py'],
                             cwd=str(wt), capture_output=True, text=True,
                             env=dict(os.environ, NAC_RT_MINIMAL='1'),
                             timeout=4 * 3600)
        if out.returncode != 0:
            raise RuntimeError('prepare_rt failed in %s: %s'
                               % (wt, (out.stderr or out.stdout)[-2000:]))
        d = wt / 'emulator-rt' / 'images'
        return {'worktree': str(wt), 'mode': 'built',
                'images': {n: sha256_file(d / n)
                           for n in images_present(wt)}}
    return {'worktree': str(wt), 'mode': 'missing', 'images': {}}


def lock_present(lane: dict) -> bool:
    return (Path(lane['worktree']) / 'emulator-rt' / 'images'
            / '.qemu-rt.lock').exists()


# --------------------------------------------------------------------------
# rendering (what a human / the lead reads)
# --------------------------------------------------------------------------
def render_plan(plan: dict) -> str:
    lines = []
    lanes = plan['lanes']
    lines.append('WAVE-2 PLAN wave=%s lanes=%d slots=%s'
                 % (plan['wave'], len(lanes), ','.join(str(s) for s in
                                                       plan['slots'])))
    lines.append('worktrees: %s   run dirs: %s'
                 % (plan['worktree_root'], plan['run_root']))
    lines.append('vehicle_tested=false installable=false '
                 '(nothing below is a claim)')
    for lane in lanes:
        lines.append('')
        lines.append('# %s  slot=%s  mem=%s  run=%s'
                     % (lane['name'], lane['slot'],
                        lane['env'].get('NAC_RT_MEM'), lane['run_dir']))
        lines.append(lane_command(lane))
    return '\n'.join(lines) + '\n'


def render_commands(plan: dict) -> str:
    """Just the one-line-per-lane commands (copy/paste block)."""
    return '\n'.join(lane_command(lane) for lane in plan['lanes']) + '\n'


def render_readouts(plan: dict) -> str:
    lines = []
    for lane in plan['lanes']:
        ro = verdict_readout(lane)
        lines.append('# %s (slot %s) — verdict readout, no claim'
                     % (lane['name'], lane['slot']))
        for g in ro['greps']:
            lines.append('  ' + g)
        if lane['kind'] == 'b8' and lane.get('arm') == 'shim':
            for g in ro['shim_only']:
                lines.append('  ' + g)
        lines.append('  report: %s' % ro['report'])
        lines.append('  status: ' + ' ; '.join(status_command(lane)))
        lines.append('  stop:   ' + stop_command(lane))
        lines.append('')
    return '\n'.join(lines).rstrip() + '\n'


# --------------------------------------------------------------------------
# CLI
# --------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description='Wave-2 launcher: one gated command per lane, one '
                    'worktree per lane. Starts no QEMU; printing is not a claim.',
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--lane', choices=('probe', 'b8', 'g2', 'all'),
                    default='all',
                    help='which lane family to plan (probe = staging check, '
                         'always no-claim; default all)')
    ap.add_argument('--count', type=int, default=3,
                    help='B8 boots per arm (control xN + shim xN; default 3)')
    ap.add_argument('--tiles', default=','.join(G2_ORDER),
                    help='g2 tiles, comma separated (default all six)')
    ap.add_argument('--worktree-root', default=DEFAULT_WORKTREE_ROOT,
                    help='where lane worktrees are created (default %s)'
                         % DEFAULT_WORKTREE_ROOT)
    ap.add_argument('--run-root', default=DEFAULT_RUN_ROOT,
                    help='where lane run/evidence dirs live (default %s)'
                         % DEFAULT_RUN_ROOT)
    ap.add_argument('--slot-start', type=int, default=1,
                    help='first slot to assign (default 1)')
    ap.add_argument('--prefix', default='w2', help='worktree name prefix')
    ap.add_argument('--base', default='main',
                    help='git base for new lane worktrees (default main)')
    ap.add_argument('--no-worktree', action='store_true',
                    help='do not create/reuse worktrees (plan only)')
    ap.add_argument('--share-payload', metavar='WORKTREE', default=None,
                    help='copy emulator-rt/images/*.cpio.gz from this worktree '
                         'into each lane worktree (read-only source)')
    ap.add_argument('--build-payload', action='store_true',
                    help='run NAC_RT_MINIMAL=1 tools/prepare_rt.py per lane '
                         '(expensive; only right before a granted slot)')
    ap.add_argument('--dry-run', action='store_true',
                    help='print the plan and touch NOTHING (no worktree, no '
                         'copy, no file)')
    ap.add_argument('--json', action='store_true', help='print the plan as JSON')
    ap.add_argument('--commands', action='store_true',
                    help='print only the one-line commands')
    ap.add_argument('--readouts', action='store_true',
                    help='print the per-lane verdict readout commands')
    ap.add_argument('--aggregate', action='store_true',
                    help='print the D9 aggregate command for this plan')
    ap.add_argument('--out', default=None,
                    help='write the plan (commands + readouts) to this file '
                         '(written only when not --dry-run)')
    args = ap.parse_args(argv)

    tiles = tuple(t.strip() for t in args.tiles.split(',') if t.strip())
    try:
        plan = plan_wave(wave=args.lane, count=args.count, tiles=tiles,
                         worktree_root=args.worktree_root,
                         run_root=args.run_root, slot_start=args.slot_start,
                         prefix=args.prefix)
    except ValueError as exc:
        print('wave2: %s' % exc, file=sys.stderr)
        return 2

    if args.dry_run:
        # NOTHING below this branch may run: a dry run creates no worktree,
        # copies no payload and writes no file.
        if args.commands:
            sys.stdout.write(render_commands(plan))
        elif args.readouts:
            sys.stdout.write(render_readouts(plan))
        elif args.aggregate:
            sys.stdout.write(aggregate_command(args.run_root) + '\n')
        elif args.json:
            data = dict(plan)
            data['aggregate'] = aggregate_command(args.run_root)
            data['dry_run'] = True
            sys.stdout.write(json.dumps(data, indent=2, sort_keys=True) + '\n')
        else:
            sys.stdout.write(render_plan(plan))
        return 0

    prepared = []
    if not args.no_worktree or args.share_payload or args.build_payload:
        share_src = Path(args.share_payload) if args.share_payload else None
        if share_src is not None and not images_present(share_src):
            print('wave2: --share-payload %s has no emulator-rt/images'
                  % share_src, file=sys.stderr)
            return 2
        for lane in plan['lanes']:
            try:
                if not args.no_worktree:
                    ensure_worktree(lane, base=args.base)
                if (share_src is not None or args.build_payload):
                    prepared.append(stage_payload(
                        lane, share_from=share_src, build=args.build_payload))
            except (RuntimeError, OSError) as exc:
                print('wave2: %s: %s' % (lane['name'], exc), file=sys.stderr)
                return 2

    if args.json:
        data = dict(plan)
        data['prepared'] = prepared
        data['aggregate'] = aggregate_command(args.run_root)
        sys.stdout.write(json.dumps(data, indent=2, sort_keys=True) + '\n')
    elif args.commands:
        sys.stdout.write(render_commands(plan))
    elif args.readouts:
        sys.stdout.write(render_readouts(plan))
    elif args.aggregate:
        sys.stdout.write(aggregate_command(args.run_root) + '\n')
    else:
        sys.stdout.write(render_plan(plan))
        sys.stdout.write('\n' + render_readouts(plan))
        sys.stdout.write('\n# D9 aggregate (after the lanes finish):\n%s\n'
                         % aggregate_command(args.run_root))
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_plan(plan) + '\n'
                       + render_readouts(plan)
                       + '\n# D9 aggregate:\n'
                       + aggregate_command(args.run_root) + '\n')
        print('wave2: plan written to %s' % out, file=sys.stderr)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
