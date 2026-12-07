#!/usr/bin/env python3
"""Climate B8 (master-ownership) diagnosis + b4-run3 variant planner.

OFFLINE ONLY. This module never starts QEMU, never takes a gate lock, never
touches a guest and never writes outside stdout. It answers two questions that
b4-run2 left open, from **committed / on-disk text only**:

  1. **Which env knobs did b4-run2 lack** compared with the runs in this same
     family that DID own ``org.ovip.uifwk`` (ext-temp run6: ``owned=1`` in 24 s,
     hmi139: ``owned=1`` in 15 s)? ``env_diff()`` reads the guest entry line that
     ``qemu_rt3.py`` typed into the serial shell and reports, per key, present /
     absent / changed. An absent knob is a *fact about the run line*; it is
     never automatically a cause.

  2. **Did the run actually reach the pre-master fixtures?** This is the trap
     the ext-temp note found the hard way: a knob can be on the boot line and
     still never reach the code that uses it. ``fixture_order()`` reports, per
     marker, whether it appears and whether it appears BEFORE the master start,
     and ``stall_shape()`` reads the B8 cut out of the master's own stderr.

Why this exists (the b4-run3 prep): the ext-temp B8 diagnosis
(notes/exttemp-run9-2026-12-07.md) concluded that run7/8 were **inert** -- the
knobs were on the boot line but never reached the helper. The climate lane has
the same class of trap and one more: ``17-pcl-fixture.sh`` is a *service hook*,
and ``rt-start.sh`` sources service hooks ONLY in the on-demand-app paths and
AFTER ``. /tmp/nac/hmi-start.sh`` has already started the master. So in the
climate lane the PCL factory fixture is **always post-master**, and the witness
setting ``NAC_RT_PCL_FIXTURE=1`` looks like pre-master seeding while not being
it. ``fixture_order()`` makes exactly that visible instead of letting a run be
read as if the fixture had preceded the master.

Honesty rules (each pinned by tests/test_climate_b8.py):
  * an absent line is ``None`` ("unmeasured"), never ``False``;
  * a key missing from one run's entry line is reported as an env delta, never
    as a cause;
  * ordering is only claimed when both line numbers exist;
  * nothing here decides a climate claim. It classifies a boot as
    ``owned`` / ``stall`` / ``unknown`` and stops there.

Usage:
  python3 tools/climate_b8.py --evidence <dir>            # one run
  python3 tools/climate_b8.py --diff <runA> <runB>        # env delta
  python3 tools/climate_b8.py --variants                  # the b4-run3 lines
  python3 tools/climate_b8.py --selftest
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------- markers ---

# Block A of the ext-temp note's grep list (notes/exttemp-run9-2026-12-07.md
# §6): the master guard's own liveness / ownership / guard-path lines. Order is
# the guard's execution order, so a missing prefix names the step it died at.
MASTER_MARKERS = (
    'NAC_MASTER_PROBE',
    'NAC_MASTER_BUS_WAIT',
    'NAC_MASTER_MOCK_WAIT',
    'NAC_MASTER_MOCK_OWNER',
    'NAC_MASTER_MOCK_DEAD',
    'NAC_MASTER_MOCK_RESTART',
    'NAC_MASTER_MOCK_RESTART_FAILED',
    'NAC_MASTER_SVC_WAIT',
    'NAC_MASTER_START',
    'NAC_MASTER_CENSUS',
    'NAC_MASTER_PID',
    'NAC_MASTER_WAIT',
    'NAC_MASTER_RETRY',
    'NAC_MASTER_WATCH_BEGIN',
    'NAC_MASTER_WATCH alive',
    'NAC_MASTER_WATCH died',
    'NAC_MASTER_WATCH_SKIPPED',
    'NAC_MASTER_STALL_POINT',
    'NAC_MASTER_DUMP',
    'NAC_MASTER_START_FAILED',
)

# Block B of the same list: the pre-master fixture markers, whose whole point is
# the *ordering* against NAC_MASTER_START.
FIXTURE_MARKERS = (
    'NAC_PCL_SEED_INIT',
    'NAC_PCL_SEED_WRITE',
    'NAC_PCL_SEED_READ',
    'NAC_PCL_SEED_DONE',
    'NAC_EXT_TEMP_AVAIL_SEED',
    'NAC_RCT_SEED',
)

# Block F/G: the master's own side of the B8 gate. These are what split "the
# master never got the one-shot [0xf5]/[0xf6] pair" from "it got it and still
# did not register".
B8_CUT_MARKERS = (
    'method=registerMe',
    'method=GetSessionState',
    'method=confirm',
    'onRequestApplicationDetails',
    'method=RequestName',
)

# --------------------------------------------------------------- entry env ---

_ENTRY_RE = re.compile(r'NAC_GUEST_ENTRY=([A-Za-z0-9_.-]+\.sh)')
_ENTRY_END = '/bin/sh /nac/enter-guest.sh'
_KV_RE = re.compile(r'^(NAC_[A-Z0-9_]+)=(.*)$')
# A kernel printk record as it appears in the console: "[  292.454820] text".
# It can be glued to either end of a wrapped entry-line fragment, because the
# serial console interleaves dmesg with the typed line.
_KERNEL_RE = re.compile(r'\[\s*\d+\.\d+\][^\[]*?(?=\[\s*\d+\.\d+\]|NAC_|$)')


def entry_env(lines):
    """The env qemu_rt3.py typed into the guest, as a dict, or None.

    The serial console wraps lines at ~80 columns and interleaves kernel
    messages, so the entry line is reassembled: everything between
    ``NAC_GUEST_ENTRY=<x>.sh`` and ``/bin/sh /nac/enter-guest.sh``. Kernel
    ``[  N.NNNNNN] ...`` noise inside that span is dropped. Returns None when
    the console carries no complete entry line -- absent means unmeasured, and
    a caller must not read it as "no knobs were passed".
    """
    buf = []
    inside = False
    for line in lines:
        if not inside:
            if _ENTRY_RE.search(line):
                inside = True
            else:
                continue
        if _ENTRY_END in line or _ENTRY_END.lstrip('/') in line:
            # The console can wrap mid-token (".../\nbin/sh /nac/enter-guest.sh"),
            # so the closing "/" may sit on the previous fragment.
            head = line.split(_ENTRY_END, 1)[0].split(_ENTRY_END.lstrip('/'), 1)[0]
            buf.append(head)
            break
        buf.append(line)
    else:
        return None
    # Reassemble the wrapped line FIRST, on the raw fragments: a console
    # continuation line carries no leading "/ # " prompt and, at a mid-token
    # wrap, no separating space either ("NAC_MO" + "CK_VEHICLE_TAGIDS=1",
    # "1796" + "670429"). Joining the fragments without an inserted space is
    # the inverse of the console's own wrap, not a guess.
    text = ''.join(buf)
    # Drop every kernel printk record, including one glued to the entry text
    # ("rt-start.sh[  292.454820] hrtimer: ...") and one spanning two console
    # lines ("[  904.567083] sdhci: ... driver/ N ...").
    text = _KERNEL_RE.sub(' ', text)
    text = re.sub(r'\[\s*\d+\.\d+\]\s*[^\[]*', ' ', text)
    env = {}
    for tok in text.split():
        m = _KV_RE.match(tok)
        if m:
            env[m.group(1)] = m.group(2)
    return env or None


def entry_bytes(env):
    """Inline bytes of one entry env (the witness's 1015-byte budget)."""
    return sum(len(k) + len(v) + 3 for k, v in (env or {}).items())


def env_diff(left, right, left_name='left', right_name='right'):
    """Per-key delta between two entry envs.

    Returns ``{'only_left': {...}, 'only_right': {...}, 'changed': {k: (l, r)}}``
    plus the raw dicts. A key present in only one run is an env delta and
    nothing more; ``None`` on either side means that run's entry line was not
    readable, in which case the delta is not computed at all.
    """
    if left is None or right is None:
        return {'unmeasured': True, 'left': left, 'right': right,
                'only_left': {}, 'only_right': {}, 'changed': {}}
    only_left = {k: v for k, v in left.items() if k not in right}
    only_right = {k: v for k, v in right.items() if k not in left}
    changed = {k: (left[k], right[k]) for k in left
               if k in right and left[k] != right[k]}
    return {'unmeasured': False, 'left_name': left_name,
            'right_name': right_name, 'left': left, 'right': right,
            'only_left': only_left, 'only_right': only_right,
            'changed': changed}


# ------------------------------------------------------------------ lines ---

def _indexed(lines, needle):
    return [i for i, line in enumerate(lines) if needle in line]


def marker_order(lines, marker, anchor='NAC_MASTER_START'):
    """(first_marker_line_no, first_anchor_line_no, before) with 1-based nos.

    ``before`` is only claimed when both lines exist: otherwise it is None
    (unmeasured), never False.
    """
    m = _indexed(lines, marker)
    a = _indexed(lines, anchor)
    ml = m[0] + 1 if m else None
    al = a[0] + 1 if a else None
    before = None if (ml is None or al is None) else (ml < al)
    return ml, al, before


def fixture_order(lines):
    """Per fixture marker: present, first line, and whether it PRECEDED the
    master start. The ext-temp run6 pass condition is ``before is True``."""
    out = {}
    for marker in FIXTURE_MARKERS:
        ml, al, before = marker_order(lines, marker)
        out[marker] = {'line': ml, 'master_start_line': al, 'before': before}
    return out


def master_block(lines):
    """Block A as ``{marker: first_line_no_or_None}`` plus the verdict lines.

    ``start_attempts`` and ``owned`` are parsed from the guard's own text, so a
    caller never infers them from a count of starts.
    """
    first = {m: (i[0] + 1 if i else None) for m in MASTER_MARKERS
             for i in [_indexed(lines, m)]}
    attempts = None
    for line in lines:
        if 'NAC_MASTER_START ' in line or line.startswith('NAC_MASTER_START '):
            m = re.search(r'attempt=(\d+)', line)
            if m:
                attempts = max(attempts or 0, int(m.group(1)))
    owned = None
    for line in lines:
        if 'NAC_MASTER_WAIT ' in line:
            m = re.search(r'owned=(\d)', line)
            if m:
                owned = m.group(1) == '1'
    failed = any('NAC_MASTER_START_FAILED' in l for l in lines)
    return {'first': first, 'start_attempts': attempts, 'owned': owned,
            'start_failed': failed or None}


def stall_shape(lines):
    """The B8 cut: how many times each master-side method appears in the
    interposer trace. ``trace_present`` is False when the run carries no
    ``SIX_MASTER_TAIL`` block at all -- which is the case for the climate
    witness, because only ``nac-evidence.sh`` (driven by six_tile_witness.py)
    emits it. That absence is reported as unmeasured (None), not as 0."""
    tail = []
    inside = False
    for line in lines:
        if 'SIX_MASTER_TAIL' in line and 'SIX_MASTER_TAIL_END' not in line:
            inside = True
            continue
        if inside:
            if 'SIX_MASTER_TAIL_END' in line:
                break
            tail.append(line)
    if not tail:
        return {'trace_present': False, 'counts': None}
    return {'trace_present': True,
            'counts': {m: sum(1 for l in tail if m in l)
                       for m in B8_CUT_MARKERS}}


def boot_verdict(lines):
    """``owned`` / ``stall`` / ``unknown`` -- a classification of the BOOT.

    Not a climate verdict: an ``owned`` boot says nothing about G4.
    """
    mb = master_block(lines)
    if mb['owned'] is True:
        return 'owned'
    if mb['start_failed']:
        return 'stall'
    return 'unknown'


# --------------------------------------------------------------- variants ---

# The knobs that the owned-run controls had and the climate witness does NOT
# set. Verified per key against tools/qemu_rt3.py's forwarding list: a knob the
# forwarder does not pass is inert in the guest no matter what the host sets.
#
# NAC_RT_AFW_NATIVE reaches the guest (it sits in the NAC_RT_-prefixed list as
# 'AFW_NATIVE') and hmi-start.sh:820 reads exactly that name.
CONTROL_ENV = {
    'NAC_RT_AFW_NATIVE': '1',
    'NAC_MOCK_VEHICLE_LOG_SENDS': '1',
    'NAC_MOCK_VEHICLE_VERBOSE': '1',
}

# FORWARDING BUG (found offline 2026-12-07, tests/test_climate_b8.py pins it):
# `NAC_MASTER_OWN_WAIT_SECS` -- the guard's own knob at hmi-start.sh:487
# (`olimit=${NAC_MASTER_OWN_WAIT_SECS:-60}`) -- CANNOT be set from the host.
# qemu_rt3.py line 1346 lists 'MASTER_OWN_WAIT_SECS' inside the *NAC_RT_-
# prefixed* loop, so what reaches the guest is `NAC_RT_MASTER_OWN_WAIT_SECS`,
# which nothing reads. The bare `NAC_MASTER_OWN_WAIT_SECS=180` that hmi139's
# run-home139.sh and the climate plan pass therefore never leaves the host
# process env: neither evidence/home-139-2026-12-06/apps-run2/console-final-end.log
# nor the climate consoles carry it. A 180 s ownership window is NOT reachable
# in this lane today; the guard always uses its 60 s default. Variant (a) must
# not be described as "the 180 s control" until that is fixed.
GUARD_WAIT_KEY = 'NAC_MASTER_OWN_WAIT_SECS'
GUARD_WAIT_FORWARDED_AS = 'NAC_RT_MASTER_OWN_WAIT_SECS'
GUARD_WAIT_NOTE = (
    'NAC_MASTER_OWN_WAIT_SECS is not forwarded to the guest (qemu_rt3.py '
    'prefixes it to NAC_RT_MASTER_OWN_WAIT_SECS, which hmi-start.sh does not '
    'read); the guard runs its 60 s default in every variant until that is '
    'fixed or the knob is renamed')

# What the climate witness sets itself (tools/climate_witness.py main()
# os.environ.update). Listed so the control diff is readable, and so a test can
# fail if the witness stops setting one of them.
WITNESS_SETS = {
    'NAC_RT_MODE': 'combined',
    'NAC_RT_AFW_NATIVE': None,          # NOT set -> guest default 0
    'NAC_MASTER_OWN_WAIT_SECS': None,   # NOT set -> guard default 60
    'NAC_RT_SEED_RCT': '1',
    'NAC_RT_SEED_RCT_FACTORY': '1',
    'NAC_RT_PCL_FIXTURE': '1',
    'NAC_RT_SEED_HMI_LUC': '1',
    'NAC_RT_SEED_HMI_LUC_UNIT': 'ovip-sys-veh-climate',
    'NAC_RT_APP_SERVICES': '1',
    'NAC_MOCK_VEHICLE_TAGIDS': '1',
    'NAC_RT_DLT': '1',
    'NAC_RT_DBUS_TRACE': '1',
    'NAC_RT_STREAM_PARK': '0',
}


def variants(slot='<slot>'):
    """The b4-run3 variants, as one-line shell commands (no QEMU is run here).

    Every variant is the climate witness in the witness lane, one boot at a
    time. ``slot`` is the lead's to grant; ports shift by 100*(slot-1) from
    tools/qemu_slots.py. ``--run-dir`` MUST be absolute and short (QMP path
    limit); the evidence dir is kept short for the same reason.
    """
    base = ('NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF={slot} NAC_RT_SMP=1 '
            'NAC_RT_STREAM_PARK=0').format(slot=slot)

    def cmd(extra, out, secs=900):
        return (
            '{base} {extra} sh tools/qemu_gate.sh python3 -u '
            'tools/climate_witness.py --out {out} --secs {secs} '
            '--run-dir /tmp/nac-clb3-{slot} --luc-unit ovip-sys-veh-climate '
            '--probe-mode none'
        ).format(base=base, extra=extra, out=out, secs=secs, slot=slot)

    return {
        # (a) CONTROL: the owned-run shape that actually reaches the guest --
        # AFW-native (8-extension ctor registration) plus the mock's send log so
        # the pre-master setSignals traffic is attributable, not inferred.
        # NOT a 180 s control: see GUARD_WAIT_NOTE -- that knob cannot be set
        # from the host today, so this variant still runs the guard's 60 s.
        'a': cmd(
            'NAC_RT_AFW_NATIVE=1 '
            'NAC_MOCK_VEHICLE_LOG_SENDS=1 NAC_MOCK_VEHICLE_VERBOSE=1',
            '/tmp/clb3a'),
        # (b) minus the seeded persistence store: does U1 (seeded vs unseeded
        # CPersistence) matter? SEED_RCT is what creates the per-unit RCT file
        # the app's PCL client requires, so turning it off is expected to make
        # the app's own PCL init fail differently -- that difference IS the
        # measurement, and a fail is a result, not a broken run.
        'b': cmd(
            'NAC_RT_AFW_NATIVE=1 '
            'NAC_RT_SEED_RCT=0 NAC_RT_SEED_RCT_FACTORY=0 NAC_RT_PCL_FIXTURE=0',
            '/tmp/clb3b'),
        # (c) plus the sensor-plane rename knob: does the registration/name
        # order matter for climate? The climate values ride the id-indexed
        # sensor plane served by nac_mock_vehicle.c, so the same knob the
        # ext-temp lane used is the one to arm. ARMED must appear or the
        # variant measured nothing (inert), exactly as for ext-temp.
        'c': cmd(
            'NAC_RT_AFW_NATIVE=1 '
            'NAC_MOCK_VEHICLE_SENSOR_RENAME=1 NAC_MOCK_VEHICLE_VERBOSE=1',
            '/tmp/clb3c'),
    }


VARIANT_ORDER = ('a', 'b', 'c')

VARIANT_QUESTIONS = {
    'a': 'control: does the owned-run AFW-native env own the master in this '
         'lane at all? (the 180 s window is NOT part of it -- not forwardable)',
    'b': 'U1: is the seeded persistence store implicated? SEED_RCT off.',
    'c': 'sensor plane: does SENSOR_RENAME change the climate outcome? '
         '(inert unless ..._ARMED appears)',
}


def readout(path_or_lines):
    """One-block summary of a run: boot verdict, env, fixtures, B8 shape."""
    if isinstance(path_or_lines, (list, tuple)):
        lines = list(path_or_lines)
    else:
        from pathlib import Path
        path = Path(path_or_lines)
        # Precedence matches tools/climate_g4_readout.read_console: the saved
        # console first, then the plain console of a live /tmp run dir.
        files = []
        for name in ('console-exit.log', 'console.log'):
            if (path / name).exists():
                files.append(path / name)
                break
        files.extend(sorted(p for p in path.glob('console-*.log')
                            if p not in files))
        lines = []
        for f in files:
            try:
                lines.extend(f.read_text(errors='replace').splitlines())
            except OSError:
                continue
    env = entry_env(lines)
    return {
        'lines': len(lines),
        'boot': boot_verdict(lines),
        'entry_env': env,
        'entry_bytes': entry_bytes(env),
        'master': master_block(lines),
        'fixtures': fixture_order(lines),
        'b8': stall_shape(lines),
    }


def format_readout(res, tag=''):
    pre = f'CLIMATE_B8 tag={tag}' if tag else 'CLIMATE_B8'
    out = [f"{pre} boot={res['boot']} entry_keys="
           f"{len(res['entry_env'] or {})} entry_bytes={res['entry_bytes']}"]
    mb = res['master']
    out.append(f"{pre}_MASTER attempts={mb['start_attempts']} "
               f"owned={mb['owned']} start_failed={int(bool(mb['start_failed']))}")
    for marker in MASTER_MARKERS:
        line = mb['first'][marker]
        out.append(f"{pre}_MARK {marker} line={line if line else 'absent'}")
    for marker, row in res['fixtures'].items():
        before = '-' if row['before'] is None else int(row['before'])
        out.append(f"{pre}_FIXTURE {marker} line="
                   f"{row['line'] or 'absent'} "
                   f"master_start={row['master_start_line'] or 'absent'} "
                   f"before_master={before}")
    b8 = res['b8']
    if not b8['trace_present']:
        out.append(f'{pre}_B8 trace=absent '
                   '(SIX_MASTER_TAIL is emitted only by nac-evidence.sh; the '
                   'climate witness does not call it -> cut unmeasured)')
    else:
        out.append(f"{pre}_B8 trace=present "
                   + ' '.join(f'{k}={v}' for k, v in b8['counts'].items()))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--evidence', help='one evidence dir (console-*.log)')
    ap.add_argument('--diff', nargs=2, metavar=('A', 'B'),
                    help='per-key entry-env delta between two evidence dirs')
    ap.add_argument('--variants', action='store_true',
                    help='print the b4-run3 one-line commands')
    ap.add_argument('--slot', default='<slot>', help='slot placeholder')
    ap.add_argument('--selftest', action='store_true',
                    help='run tests/test_climate_b8.py (offline)')
    a = ap.parse_args(argv)
    if a.selftest:
        import os
        import unittest
        # The repo root must be on sys.path for `tests` to be importable, and
        # this script is often run from inside tools/ or from another cwd.
        for p in (str(ROOT), str(ROOT / 'tools')):
            if p not in sys.path:
                sys.path.insert(0, p)
        os.chdir(ROOT)
        loader = unittest.TestLoader()
        suite = loader.loadTestsFromName('tests.test_climate_b8')
        return 0 if unittest.TextTestRunner(verbosity=1).run(suite).wasSuccessful() else 1
    if a.variants:
        cmds = variants(a.slot)
        print('# NOTE: ' + GUARD_WAIT_NOTE)
        for key in VARIANT_ORDER:
            print(f'# variant {key}: {VARIANT_QUESTIONS[key]}')
            print(cmds[key])
        return 0
    if a.diff:
        left = readout(a.diff[0])['entry_env']
        right = readout(a.diff[1])['entry_env']
        d = env_diff(left, right, a.diff[0], a.diff[1])
        if d['unmeasured']:
            print('CLIMATE_B8_DIFF unmeasured: an entry line is missing/'
                  'unreadable; no delta is claimed')
            return 2
        for k, v in sorted(d['only_left'].items()):
            print(f'CLIMATE_B8_DIFF only_in_{d["left_name"]} {k}={v}')
        for k, v in sorted(d['only_right'].items()):
            print(f'CLIMATE_B8_DIFF only_in_{d["right_name"]} {k}={v}')
        for k, (l, r) in sorted(d['changed'].items()):
            print(f'CLIMATE_B8_DIFF changed {k} '
                  f'{d["left_name"]}={l} {d["right_name"]}={r}')
        print(f'CLIMATE_B8_DIFF done keys_{d["left_name"]}={len(left)} '
              f'keys_{d["right_name"]}={len(right)}')
        return 0
    if a.evidence:
        for line in format_readout(readout(a.evidence), a.evidence):
            print(line)
        return 0
    ap.error('give --evidence, --diff, --variants or --selftest')


if __name__ == '__main__':
    raise SystemExit(main())
