#!/usr/bin/env python3
"""Fail-closed, artifact-free HOME proof for one carousel tile.

Why this module exists
----------------------
`tools/six_tile_witness.py` proved HOME by *sampling the serial console*: it
regularly counted marker strings in a text stream that the UART interleaves
with echoed command text, guest chatter and app logs. apps-run1 (2026-12-07,
`evidence/home-139-2026-12-06/apps-run1/`) showed what that costs: the guest had
provably acknowledged the stock HOME command
(`NAC_TILE_HOME_CMD sent=1 command=36 … reply=ok`) and the shipped HMI had
performed a counted `requestShow(HMI_2115)`, yet the witness printed
`home=False reply=no-output` because the line was not "fresh" in the slice it
sampled (apps-run2 missed it inside its 15 s window instead). apps-run1 also
showed that a `NAC_HOME_PROBE=1` build adds a *second* dispatch and the HMI then
dies with SIGSEGV — so the proof must also be able to reject a run that
dispatched HOME more than once.

How the proof is made artifact-free
-----------------------------------
Nothing is matched by substring in a tail. Each HOME step is one *recorded
block*:

  * the witness stages one tiny guest helper (`HELPER`, below) whose source
    contains no token and no record text — it collects values into variables
    and prints ``HOMEZ <token> <record> <tag> key=value`` records from
    printf format strings it is given at call time;
  * each block is ONE short console command carrying the per-run token:
    define the marker function, emit BEGIN, execute the step, emit the
    payload + END. The console echo of that command contains ``HOMEW`` only as
    part of the quoted function body, never as a ``HOMEW <token>`` record;
  * the dispatch itself goes through `INJECTOR`, a guest script that calls the
    *unchanged* stock `nac-home-cmd.sh` exactly once and re-emits the
    injector's own acknowledgement as a record;
  * the parser accepts only strict ``^HOMEW <token> (BEGIN|SPEAK|PAYLOAD|END)
    <tag> …$`` lines. A torn/interleaved console line fails the strict match; an
    echoed command cannot produce one; a missing block is explicit.

Verdict rules (`prove_home`, fail-closed on any doubt):

  1. dispatch     EXACTLY ONE stock HOME dispatch per tile — one witness
                  dispatch (`assert_single_dispatch`), one guest
                  acknowledgement (`sent=1 command=<cmd> … reply=ok`, or the
                  VUC variant `frame=0f01240501 write_rc=0`, labelled), and
                  one injector invocation: `inject_count=1` inside the
                  injector's own BEGIN/END DISPATCH block, with at most one
                  HOME `NAC_HOME_TRACE force_input` in that same window. The
                  whole-log master count is reported but never a rule (it
                  also counts unrelated app input);
  2. requestShow  the shipped HMI's own counted
                  `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml`
                  total, grepped by the guest over the WHOLE HMI log, grew by
                  >= 1 versus the count taken BEFORE the dispatch;
  3. pixels       a FRESH HMI frame (newer than the dispatch) whose non-black
                  pixel count clears the tile's HOME threshold — measured by
                  the caller from the bridge's own frames;
  4. no crash     zero `NAC_RT_CRASH sig=` lines in the console up to the
                  verdict, zero crash lines since the dispatch, and zero in the
                  HMI's own log (a fault report is not a HOME return).

It starts no QEMU: the runtime driver is `tools/six_tile_witness.py`, the
offline driver is `tests/test_home_witness.py`.

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import os
import re

# The stock HMI's own show trace for the carousel screen
# (MenuPopup_GeneralMenuLogic.qml, window id 0xad74a8 in apps-run1).
HOME_SHOW_MARKER = 'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml'
# Guest root for everything this module stages/reads. The runtime lane uses
# the default; the offline wire tests point NAC_WIT_ROOT at a temp dir so they
# can never touch a real run's files (the module starts no guest by itself).
WIT_ROOT = os.environ.get('NAC_WIT_ROOT', '/tmp/nac')
# Where the shipped HMI and master write their own trace (guest paths).
HOME_HMI_LOG = os.environ.get('NAC_WIT_HMI_LOG', '/tmp/nac-combined-hmi.log')
HOME_MASTER_LOG = os.environ.get('NAC_WIT_MASTER_LOG', '/tmp/nac-hmi-master.log')
# The stock-lane injector staged by prepare_rt (emulator-rt/guest/nac-home-cmd.sh).
HOME_CMD_SCRIPT = WIT_ROOT + '/nac-home-cmd.sh'
# Guest paths staged by this module (RAM only, nothing on disk).
HELPER = WIT_ROOT + '/nac-home-wit.sh'
INJECTOR = WIT_ROOT + '/nac-home-inject.sh'
# 36 (0x24) is the press code of the HMI's registered carousel line
# SInputLine(0xf,0,0x24,5,0) -> SOutputLine(0x20,…); 32 (0x20) is the HMI
# command CCarouselHandler maps to requestShow(HMI_2115). 36 first: it is the
# code the vehicle sends and the one apps-run1/run2 proved (sent=1 reply=ok,
# counted requestShow 1->2).
HOME_COMMANDS = ('36', '32')
HOME_BLOCK_WAIT = float(os.environ.get('HOME_WITNESS_BLOCK_WAIT', '120'))
HOME_SETTLE = float(os.environ.get('HOME_WITNESS_SETTLE', '45'))

BASELINE, DISPATCH, VERIFY = 'BASELINE', 'DISPATCH', 'VERIFY'
TAGS = (BASELINE, DISPATCH, VERIFY)
# Record prefix every guest-emitted line starts with (tests import it too).
MARK = 'HOMEZ'
# The guest initramfs shell (busybox ash) line editor caps ONE physical input
# line at ~1022 chars (CONFIG_FEATURE_EDITING_MAX_LEN default 1024, minus the
# terminator). Measured on the 2026-12-08 G2 media run: the 1859-char
# single-line VERIFY command echoed as an exact 1022-char prefix and left the
# shell on its PS2 `>` prompt (unterminated quote), so no VERIFY record was
# ever executed. 1015 is the entry-line budget the runtime already enforces
# for this tty; every mailbox line we send must stay under it.
MAILBOX_LINE_MAX = 1015

# --------------------------------------------------------------------------
# Guest helper: prints records, owns no token. `$1`=token `$2`=record `$3`=tag.
# Staged once per run and used by the injector for its block bracket.
# --------------------------------------------------------------------------
HELPER_SRC = (r'''#!/bin/sh
# nac-home-wit.sh - HOME witness block emitter (host tool, RAM only).
# Prints `HOMEZ <token> <record> <tag> [key=value]` records. No token inside.
b=${NAC_WIT_BB:-/bin/busybox}
case "$2" in
BEGIN|END|SPEAK)
    $b printf 'MARK %s %s %s\n' "$1" "$2" "$3"
    if [ "$2" = SPEAK ]; then
        $b printf 'MARK %s PAYLOAD %s guest_t=%s\n' "$1" "$3" \
            "$($b date +%s 2>/dev/null)"
    fi
    ;;
PAY) $b printf 'MARK %s PAYLOAD %s %s\n' "$1" "$3" "$4" ;;
*)   $b printf 'MARK %s PAYLOAD %s unknown=%s\n' "$1" "$3" "$2" ;;
esac
''').replace('MARK', MARK)

# --------------------------------------------------------------------------
# The injector: the ONLY path that dispatches HOME. One call of the unchanged
# stock nac-home-cmd.sh, re-emitted as records. It also brackets its own
# execution with BEGIN/SPEAK/END so the block is attributable even if the
# console tears the surrounding block.
# --------------------------------------------------------------------------
INJECTOR_SRC = (r'''#!/bin/sh
# nac-home-inject.sh - ONE bracketed dispatch of the stock HOME command.
# The dispatch is emulator-rt/guest/nac-home-cmd.sh, unchanged; this wrapper
# only re-emits the injector's own acknowledgement (`NAC_TILE_HOME_CMD sent=...`)
# as HOMEZ records, so the witness reads a guest record instead of a console
# tail. Nothing here is fabricated: a marker absent from the injector's output
# is absent from the records too.
# Usage: nac-home-inject.sh <token> <command> [helper]
t=$1; c=$2; h=${3:-ROOT_PLACEHOLDER}; d=$(dirname "$h"); b=${NAC_WIT_BB:-/bin/busybox}
$h "$t" BEGIN DISPATCH
$h "$t" SPEAK DISPATCH
g() { $h "$t" PAY DISPATCH "$1"; }
n=0
[ -f $d/.hw.count ] && n=$(cat $d/.hw.count 2>/dev/null)
n=$(( ${n:-0} + 1 ))
echo "$n" > $d/.hw.count 2>/dev/null
g "inject_count=$n"
if [ ! -f $d/nac-home-cmd.sh ]; then
    g missing=1
    $h "$t" END DISPATCH
    exit 1
fi
out=$(sh $d/nac-home-cmd.sh "$c" 2>&1)
one() { printf '%s\n' "$out" | $b grep -a "$1" | $b tail -n 1 | tr ' ' '|'; }
g "spec=$(one '^NAC_TILE_HOME_CMD_SPEC')"
g "cmd=$(one '^NAC_TILE_HOME_CMD sent=')"
g "vuc=$(one '^NAC_TILE_HOME_VUC ')"
g "missing=$(one '^NAC_TILE_HOME_CMD_MISSING')"
$h "$t" END DISPATCH
''').replace('ROOT_PLACEHOLDER', HELPER)

# One result variable per measured quantity, so the host never parses a
# composite line: `HOMEZ <tok> PAYLOAD <tag> <key>=<value>`.
# `BB` is the guest busybox; the offline tests point it at a host stand-in via
# NAC_WIT_BB (the runtime lane never sets it, so the real path is unchanged).
BB = os.environ.get('NAC_WIT_BB', '/bin/busybox')
_SHOW = (BB + ' grep -ac ' + "'" + HOME_SHOW_MARKER + "' " + HOME_HMI_LOG
         + ' 2>/dev/null || true')
_HMI_CRASH = (BB + ' grep -ac ' + "'" + 'NAC_RT_CRASH sig=' + "' "
              + HOME_HMI_LOG + ' 2>/dev/null || true')
_HMI_SIGS = (BB + ' grep -acE ' + "'" + 'Segmentation fault|SIGSEGV|'
             'SIGABRT|Aborted' + "' " + HOME_HMI_LOG + ' 2>/dev/null || true')
_MASTER_INJ = (BB + ' grep -ac ' + "'" + 'NAC_HOME_TRACE force_input' + "' "
               + HOME_MASTER_LOG + ' 2>/dev/null || true')
_MASTER_PROBE = (BB + ' grep -ac ' + "'" + 'NAC_HOME_PROBE' + "' "
                 + HOME_MASTER_LOG + ' 2>/dev/null || true')


def _q(text: str) -> str:
    """Single-quote a shell word (tokens/tags/keys here are [a-z0-9_])."""
    if "'" in text:
        raise ValueError('payload must not contain a single quote')
    return "'" + text + "'"


def _counts(token: str, helper: str, tag: str, *, crash: bool) -> str:
    """One measured block: `<marker fn> BEGIN; measure; PAYLOAD…; END`.

    The records are emitted by shell functions written INSIDE this command
    (`$1`=token `$2`=tag), so the console echo of the command never carries a
    record line, and the echoed `$( … )` bodies are never executed.

    The block is delivered as several PHYSICAL lines (one statement each):
    the guest shell's line editor truncates a single line past ~1022 chars
    (see ``MAILBOX_LINE_MAX``), and the VERIFY block is ~1859 chars when
    wrapped for the tty. Newline is a command separator like ``;`` here, so
    the executed script is unchanged.
    """
    steps = [('show_count', _SHOW)]
    if crash:
        steps += [('hmi_log_crash', _HMI_CRASH), ('hmi_log_sigs', _HMI_SIGS),
                  ('master_injects', _MASTER_INJ),
                  ('probe_markers', _MASTER_PROBE)]
    parts = [
        'mk() { ' + BB + ' printf \'' + MARK + ' %s %s %s\\n\' "$1" "$2" "$3"; }',
        'pay() { ' + BB + ' printf \'' + MARK + ' %s PAYLOAD %s %s=%s\\n\' '
        '"$1" "$2" "$3" "$4"; }',
        'mk ' + _q(token) + ' BEGIN ' + _q(tag),
        'mk ' + _q(token) + ' SPEAK ' + _q(tag),
    ]
    for key, cmd in steps:
        # a missing/unreadable log must read as 0, never as an empty count
        parts.append('%s=$( { %s; } | %s tail -n 1 )' % (key, cmd, BB))
        parts.append('case "${%s}" in ""|*[!0-9]*) %s=0 ;; esac' % (key, key))
        parts.append('pay ' + _q(token) + ' ' + _q(tag) + ' ' + _q(key)
                     + ' "${%s}"' % key)
    parts.append('mk ' + _q(token) + ' END ' + _q(tag))
    return '\n'.join(parts)


def baseline_command(token: str, helper: str = HELPER) -> str:
    """The pre-dispatch count block (guest-greps the WHOLE HMI log)."""
    return _counts(token, helper, BASELINE, crash=False)


def dispatch_command(token: str, cmd: str) -> str:
    """ONE stock dispatch, bracketed by the injector's own records."""
    return 'sh %s %s %s' % (INJECTOR, token, cmd)


def verify_command(token: str, helper: str = HELPER) -> str:
    """Post-HOME block: counted requestShow, crash counters, master injects."""
    return _counts(token, helper, VERIFY, crash=True)


def stage_commands() -> list[str]:
    """The tiny heredocs that stage the helper and the injector.

    One send each (~1 KB / ~1.1 KB), each ending in an `HOME_WIT_STAGE_*_OK`
    marker the witness waits for before using it. Neither source carries the
    per-run token, so nothing here can be mistaken for a record.
    """
    return [
        'mkdir -p %s 2>/dev/null; cat > %s <<"HOMEWITH"\n%sHOMEWITH\n'
        'chmod +x %s 2>/dev/null; echo HOME_WIT_STAGE_WIT_OK' % (
            WIT_ROOT, HELPER, HELPER_SRC, HELPER),
        'mkdir -p /tmp/nac 2>/dev/null; cat > %s <<"HOMEWINJ"\n%sHOMEWINJ\n'
        'chmod +x %s 2>/dev/null; echo HOME_WIT_STAGE_INJ_OK' % (
            INJECTOR, INJECTOR_SRC, INJECTOR),
    ]


# --------------------------------------------------------------------------
# host-side parsing
# --------------------------------------------------------------------------
def new_token(seed: int | None = None) -> str:
    if seed is None:
        seed = int.from_bytes(os.urandom(4), 'big')
    return '%08x' % (seed & 0xffffffff)


_REC = re.compile(r'^' + MARK + r' ([0-9a-f]{8}) (BEGIN|SPEAK|PAYLOAD|END) (\S+)(?: (.*))?$')


def parse_records(text: str, token: str) -> list[dict]:
    """Every well-formed record for ``token``, in console order (strict)."""
    out: list[dict] = []
    if not text or not token:
        return out
    for i, line in enumerate(str(text).splitlines()):
        m = _REC.match(line.strip())
        if not m or m.group(1) != token:
            continue
        out.append({'kind': m.group(2), 'tag': m.group(3), 'line': i,
                    'payload': (m.group(4) or '').strip()})
    return out


def blocks(records: list[dict], tag: str) -> list[dict]:
    """Split records into BEGIN … SPEAK … PAYLOAD* … END blocks for ``tag``.

    ``line``/``end_line`` are the console line indexes of the block's BEGIN and
    END records (``end_line`` stays None on a torn block): host-side metadata
    for windowing reads, never part of the strict record grammar.
    """
    res: list[dict] = []
    cur = None
    for r in records:
        if r['tag'] != tag:
            continue
        if r['kind'] == 'BEGIN':
            if cur is not None:
                res.append(cur)          # BEGIN without END: torn block
            cur = {'speaker': None, 'spoke': False, 'payload': [],
                   'ended': False, 'duplicate_speak': False,
                   'line': r['line'], 'end_line': None}
        elif cur is None:
            continue                     # orphan record is not attributable
        elif r['kind'] == 'SPEAK':
            if cur['spoke']:
                cur['duplicate_speak'] = True
            cur['spoke'] = True
            cur['speaker'] = r['payload']
        elif r['kind'] == 'PAYLOAD':
            cur['payload'].append(r['payload'])
        elif r['kind'] == 'END':
            cur['ended'] = True
            cur['end_line'] = r['line']
            res.append(cur)
            cur = None
    if cur is not None:
        res.append(cur)
    return res


def values(block: dict) -> dict:
    """`key=value` pairs of one block (first occurrence wins)."""
    vals: dict = {}
    for s in block.get('payload') or []:
        m = re.match(r'^([a-z_]+)=(.*)$', s.strip())
        if m and m.group(1) not in vals:
            vals[m.group(1)] = m.group(2)
    return vals


# The master's own input trace (emulator-rt/guest-src/nac_home_trace.c):
#   NAC_HOME_TRACE force_input self=0x.. cmd=<n> real=1
# It is emitted for EVERY input the master receives, not only HOME: the
# 2026-12-09 drive boot carries an unrelated `cmd=98079` from the Drive app's
# startup, outside the HOME dispatch. Only lines printed inside the injector's
# own BEGIN/END DISPATCH window are attributable to this dispatch.
FORCE_INPUT_RE = re.compile(r'^NAC_HOME_TRACE force_input self=\S+ cmd=(-?\d+)')


def window_force_inputs(text: str, block: dict) -> list[dict]:
    """`NAC_HOME_TRACE force_input` lines inside ONE block's console window.

    The injector brackets its dispatch with BEGIN/END DISPATCH records, so the
    console lines between them were emitted while the stock HOME command ran.
    Each entry is ``{'line': <index>, 'cmd': <int|None>}``; ``cmd`` is None
    when a line that starts the trace prefix has no readable count (garbled).
    Lines that merely *mention* the marker (an echoed grep command) do not
    start with the trace prefix and are ignored.
    """
    lines = str(text or '').splitlines()
    lo = int(block.get('line') or 0)
    hi = block.get('end_line')
    hi = len(lines) - 1 if hi is None else int(hi)
    out: list[dict] = []
    for i in range(max(lo, 0), min(hi, len(lines) - 1) + 1):
        s = lines[i].strip()
        if not s.startswith('NAC_HOME_TRACE force_input'):
            continue
        m = FORCE_INPUT_RE.match(s)
        out.append({'line': i, 'cmd': _int(m.group(1)) if m else None})
    return out


# The counted fields a VERIFY block carries, in emission order. The console
# delivers the guest's records one line at a time; a verdict taken between them
# is a read race, not a HOME result (2026-12-09 drive boot: show_count had
# arrived, master_injects/END had not, and the witness snapshotted). This is a
# READ-ORDERING rule for the drivers below, never a pass rule: prove_home still
# applies every strict check to whatever block it is given.
VERIFY_FIELDS = ('show_count', 'hmi_log_crash', 'hmi_log_sigs',
                 'master_injects', 'probe_markers')


def block_complete(block: dict | None) -> bool:
    """Strict-grammar completeness of ONE parsed block: own SPEAK and END."""
    return bool(block and block.get('spoke') and not block.get('duplicate_speak')
                and block.get('ended'))


def newest_block(records: list[dict], tag: str) -> dict | None:
    """The newest parsed block for ``tag`` (None when the console has none)."""
    found = blocks(records, tag)
    return found[-1] if found else None


def verify_complete(text: str, token: str) -> bool:
    """True when the newest VERIFY block in ``text`` is complete and counted.

    A driver polls this while the block is still arriving (bounded); when the
    bound runs out it hands the FINAL text to `prove_home`, which fails closed
    on a torn block with the same reason as before. It never turns a doubt
    into a pass and never changes the strict record grammar.
    """
    block = newest_block(parse_records(text, token), VERIFY)
    if not block_complete(block):
        return False
    vals = values(block)
    return all(str(vals.get(key) or '').strip() for key in VERIFY_FIELDS)


_CRASH_SIG = re.compile(r'NAC_RT_CRASH sig=\d')


def count_crash_lines(text: str) -> int:
    """`NAC_RT_CRASH sig=<digits>` lines in the console (line-anchored).

    Anchored so a console *echo* of a command that mentions the marker (the
    witness's own `grep 'NAC_RT_CRASH sig=' …` is one) is never counted as a
    crash report. The shipped crash lib prints its report at column 0 and
    always carries a decimal signal number (`sig=%d`): the 2026-12-12 settings
    run's UART echo was shredded by concurrent guest output into a chunk that
    began exactly `NAC_RT_CRASH sig='"…` — anchored, but the quote where the
    digits belong, so the number is part of the check and an echo can never
    count.
    """
    n = 0
    for line in str(text or '').splitlines():
        s = line.strip()
        if _CRASH_SIG.match(s):
            n += 1
        elif s.startswith('NAC_RT_') and _CRASH_SIG.search(s):
            # the crash lib prefixes some reports with its own tag
            n += 1
    return n


def _int(value, default=None):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def _injector_ack(vals: dict) -> dict:
    """Read the injector's re-emitted lines (spaces were swapped for `|`).

    The injector emits ``spec=``, ``cmd=``, ``vuc=`` and ``missing=`` through
    its ``one()`` helper, which prints an EMPTY value when its grep finds
    nothing. Every one of those fields is optional on the wire: an absent
    value stays ``None`` (or ``False`` for ``missing``) and its key is named
    in ``empty_fields``. Nothing is invented and no field list is indexed.
    """
    out: dict = {'sent': None, 'command': None, 'reply': None,
                 'spec': None, 'vuc_frame': None, 'vuc_write_rc': None,
                 'missing': False, 'missing_raw': None, 'empty_fields': []}
    for key in ('spec', 'cmd', 'vuc', 'missing'):
        if not str(vals.get(key) or '').strip():
            out['empty_fields'].append(key)
    spec = (vals.get('spec') or '').replace('|', ' ')
    if spec:
        m = re.search(r'dest=(\S+) path=(\S+) method=(\S+)(.*)$', spec)
        if m:
            out['spec'] = {'dest': m.group(1), 'path': m.group(2),
                           'method': m.group(3),
                           'args': m.group(4).strip()}
    cmd = (vals.get('cmd') or '').replace('|', ' ')
    if cmd:
        m = re.search(r'NAC_TILE_HOME_CMD sent=(\d+) command=(\d+)(.*)$', cmd)
        if m:
            out['sent'] = m.group(1)
            out['command'] = m.group(2)
            r = re.search(r'reply=(\S+)', m.group(3))
            if r:
                out['reply'] = r.group(1)
    vuc = (vals.get('vuc') or '').replace('|', ' ')
    if vuc:
        m = re.search(r'frame=([0-9a-f]+)', vuc)
        if m:
            out['vuc_frame'] = m.group(1)
        w = re.search(r'write_rc=(\d+)', vuc)
        if w:
            out['vuc_write_rc'] = w.group(1)
    missing_raw = vals.get('missing')
    out['missing_raw'] = None if missing_raw is None else str(missing_raw)
    out['missing'] = _int(missing_raw) == 1
    return out


def prove_home(*, text: str, token: str, tile: str,
               dispatch_index: int,
               frame_t: float | None = None,
               dispatch_t: float | None = None,
               nonblack: int = 0, home_threshold: int | None = None,
               carousel_nonblack: int = 0,
               crash_since_dispatch: int = 0,
               open_ok: bool | None = None) -> dict:
    """The single HOME verdict for one tile. Fail-closed: anything unread = False.

    ``dispatch_index`` is the witness's own running count of HOME dispatches
    sent for THIS tile (must be exactly 1). ``frame_t``/``dispatch_t`` are
    monotonic host times of the newest HMI frame and of the dispatch: a frame
    older than the dispatch cannot be a HOME return. ``text`` is the whole
    console text at verdict time (the caller budgets the read).
    """
    reasons: list[str] = []
    tok = str(token or '')
    recs = parse_records(text, tok)
    base_blocks = blocks(recs, BASELINE)
    disp_blocks = blocks(recs, DISPATCH)
    ver_blocks = blocks(recs, VERIFY)

    out: dict = {
        'tile': tile, 'token': tok,
        'open': open_ok,
        'home': False, 'home_proof': 'none', 'fail_closed': [],
        'baseline': None, 'show_count': None, 'show_delta': None,
        'dispatch': {'witness_dispatches': int(dispatch_index),
                     'blocks': len(disp_blocks), 'sent': None,
                     'command': None, 'reply': None, 'spec': None,
                     'vuc_frame': None, 'vuc_write_rc': None,
                     'injector_missing': False, 'missing_raw': None,
                     'empty_fields': [],
                     'inject_count': None, 'window_force_inputs': None,
                     'window_home_inputs': None, 'window_other_inputs': None},
        'verify': {'blocks': len(ver_blocks), 'master_injects_whole_log': None,
                   'probe_markers': None, 'hmi_log_crash': None,
                   'hmi_log_sigs': None},
        'crash_lines_console': count_crash_lines(text),
        'crash_lines_since_dispatch': int(crash_since_dispatch or 0),
        'frame': {'nonblack': int(nonblack or 0),
                  'threshold': home_threshold,
                  'fresh': bool(frame_t is not None and dispatch_t is not None
                                and frame_t >= dispatch_t),
                  'carousel_nonblack': int(carousel_nonblack or 0)},
    }

    # ---- 0. the witness must have dispatched exactly once ----------------
    if int(dispatch_index) != 1:
        reasons.append('witness dispatched HOME %d times for this tile '
                       '(must be exactly 1)' % int(dispatch_index))

    # ---- 1. pre-dispatch baseline ----------------------------------------
    base_count = None
    if len(base_blocks) != 1:
        reasons.append('baseline blocks=%d (must be 1)' % len(base_blocks))
    else:
        b = base_blocks[0]
        if not b['ended'] or b['duplicate_speak'] or not b['spoke']:
            reasons.append('baseline block torn (no clean SPEAK/END)')
        base_count = _int(values(b).get('show_count'))
        if base_count is None:
            reasons.append('baseline show_count missing or garbled')
    out['baseline'] = base_count

    # ---- 2. the dispatch -------------------------------------------------
    ack: dict = {}
    if len(disp_blocks) != 1:
        reasons.append('dispatch blocks=%d (must be 1)' % len(disp_blocks))
    else:
        d = disp_blocks[0]
        clean = bool(d['ended'] and not d['duplicate_speak'] and d['spoke'])
        if not clean:
            reasons.append('dispatch block torn (no clean SPEAK/END)')
        d_vals = values(d)
        ack = _injector_ack(d_vals)
        if ack['missing']:
            reasons.append('stock injector missing on the guest (%s)'
                           % HOME_CMD_SCRIPT)
        ok_reply = ack['reply'] == 'ok'
        ok_vuc = (ack['vuc_frame'] == '0f01240501'
                  and ack['vuc_write_rc'] == '0')
        if ack['sent'] != '1' or not (ok_reply or ok_vuc):
            reasons.append('guest did not acknowledge the stock dispatch '
                           '(sent=%s command=%s reply=%s)'
                           % (ack['sent'], ack['command'], ack['reply']))
        out['home_via'] = ('vehicle-frame (vuc)' if ok_vuc and not ok_reply
                           else 'clientbroker sltForceInputNotification')
        out['dispatch'].update(ack)
        # The injector's own invocation count IS the windowed dispatch count:
        # exactly one. It is emitted by the injector inside this block, so it
        # cannot be inflated by unrelated master input outside the dispatch
        # (2026-12-09 drive: a pre-dispatch force_input cmd=98079) and it
        # cannot hide a second injector call (the counter is monotonic).
        inj_n = _int(d_vals.get('inject_count'))
        out['dispatch']['inject_count'] = inj_n
        if inj_n is None:
            reasons.append('injector dispatch count missing or garbled')
        elif inj_n != 1:
            # apps-run1: a double dispatch is what ends in the HMI SIGSEGV.
            reasons.append('injector dispatch count=%d (must be exactly 1; '
                           'double dispatch)' % inj_n)
        if clean:
            # Cross-check the window on the master's own trace: every
            # force_input printed between BEGIN and END DISPATCH belongs to
            # this dispatch. More than one HOME command there is a double
            # dispatch even if inject_count was (wrongly) 1, e.g. a probe or
            # retry inside the stock script.
            win = window_force_inputs(text, d)
            cmds = [w['cmd'] for w in win]
            home_n = sum(1 for c in cmds
                         if c is not None and str(c) in HOME_COMMANDS)
            out['dispatch']['window_force_inputs'] = cmds
            out['dispatch']['window_home_inputs'] = home_n
            out['dispatch']['window_other_inputs'] = [
                c for c in cmds
                if c is not None and str(c) not in HOME_COMMANDS]
            if any(c is None for c in cmds):
                reasons.append('in-window force_input count missing or '
                               'garbled')
            if home_n > 1:
                reasons.append('master injected %d HOME input commands inside '
                               'the injector window (double dispatch; '
                               'NAC_HOME_PROBE / retry artefact)' % home_n)

    # ---- 3. verify block: counted requestShow, crashes, injects ---------
    ver_vals: dict = {}
    if len(ver_blocks) != 1:
        reasons.append('verify blocks=%d (must be 1)' % len(ver_blocks))
    else:
        v = ver_blocks[0]
        if not v['ended'] or v['duplicate_speak'] or not v['spoke']:
            reasons.append('verify block torn (no clean SPEAK/END)')
        ver_vals = values(v)
        shows = _int(ver_vals.get('show_count'))
        injects = _int(ver_vals.get('master_injects'))
        probe = _int(ver_vals.get('probe_markers'))
        hmi_crash = _int(ver_vals.get('hmi_log_crash'))
        hmi_sigs = _int(ver_vals.get('hmi_log_sigs'))
        # master_injects_whole_log is REPORTED ONLY: it counts every
        # force_input in the master log (unrelated app input included), so it
        # can never be a pass input. The injector window above decides.
        out['verify'].update({'master_injects_whole_log': injects,
                              'probe_markers': probe,
                              'hmi_log_crash': hmi_crash,
                              'hmi_log_sigs': hmi_sigs})
        if shows is not None and base_count is not None:
            out['show_count'] = shows
            out['show_delta'] = shows - base_count
            if shows - base_count < 1:
                reasons.append('no new counted carousel requestShow after HOME '
                               '(base=%d after=%d)' % (base_count, shows))
        elif shows is None:
            reasons.append('post-HOME show_count missing or garbled')
        if probe:
            reasons.append('NAC_HOME_PROBE dispatch markers=%d in the master '
                           'log (probe build, not a single stock dispatch)'
                           % probe)
        if hmi_crash:
            reasons.append('HMI log carries %d NAC_RT_CRASH sig= line(s)'
                           % hmi_crash)
        if hmi_sigs:
            reasons.append('HMI log carries %d SIGSEGV/SIGABRT line(s)'
                           % hmi_sigs)

    # ---- 4. pxels: a FRESH HMI frame above the HOME threshold ------------
    thr = _int(home_threshold)
    if thr is None:
        reasons.append('HOME pixel threshold not supplied')
    elif int(nonblack or 0) < thr:
        reasons.append('carousel frame nonblack=%d below HOME threshold=%d'
                       % (int(nonblack or 0), thr))
    if not out['frame']['fresh']:
        reasons.append('no HMI frame newer than the dispatch '
                       '(frame_t=%r dispatch_t=%r)' % (frame_t, dispatch_t))
    if carousel_nonblack is None:
        reasons.append('carousel region not measured in the post-HOME frame')
    elif int(carousel_nonblack) <= 0:
        reasons.append('carousel region empty in the post-HOME frame')

    # ---- 5. crash gate ---------------------------------------------------
    if out['crash_lines_console'] > 0:
        reasons.append('console carries %d NAC_RT_CRASH sig= line(s)'
                       % out['crash_lines_console'])
    if out['crash_lines_since_dispatch'] > 0:
        reasons.append('HMI crashed after HOME (%d crash line(s) since the '
                       'dispatch)' % out['crash_lines_since_dispatch'])

    # ---- verdict ---------------------------------------------------------
    out['fail_closed'] = reasons
    out['home'] = not reasons
    if out['home']:
        out['home_proof'] = 'counted-requestShow-%d' % int(out['show_delta'])
    elif ack.get('reply') == 'no-output' and not reasons[0].startswith(
            'witness dispatched'):
        out['home_proof'] = 'no-output (fail-closed)'
    elif (ack.get('sent') == '1' and out['show_delta'] == 1):
        out['home_proof'] = 'guest-show-without-frame (rejected)'
    else:
        out['home_proof'] = 'fail-closed'
    return out


def no_frame_verdict(*, tile: str, pixels: int = 0, threshold=None,
                     frame: dict | None = None, open_ok: bool | None = None,
                     text: str = '') -> dict:
    """Fail-closed HOME verdict for a tile that never delivered a frame.

    On an APP TIMEOUT the driver never reaches the baseline stage, so no
    home_witness token was issued and no BASELINE/DISPATCH/VERIFY command was
    ever sent to the guest. This verdict invents neither: ``token`` is None,
    every block count is 0, HOME is False, and the reasons name the missing
    frame and the missing token. It is not a pass rule - it can never return
    ``home=True`` - and it keeps the same shape as `prove_home` so every
    consumer (``hw_write``, `summary_verdict`, the aggregate) reads it the
    same way.
    """
    frame = frame or {}
    reasons = [
        'app never delivered a frame (pixels=%d%s)'
        % (int(pixels or 0),
           '' if threshold is None else ', threshold=%s' % threshold),
        'home_witness token never issued: no baseline, dispatch or verify '
        'was sent for tile=%s' % tile,
        'HOME not attempted after app timeout (fail-closed)',
    ]
    crashes = count_crash_lines(text)
    if crashes:
        reasons.append('console carries %d NAC_RT_CRASH sig= line(s)' % crashes)
    return {
        'tile': tile, 'token': None, 'open': open_ok,
        'home': False, 'home_proof': 'fail-closed', 'fail_closed': reasons,
        'baseline': None, 'show_count': None, 'show_delta': None,
        'dispatch': {'witness_dispatches': 0, 'blocks': 0, 'sent': None,
                     'command': None, 'reply': None, 'spec': None,
                     'vuc_frame': None, 'vuc_write_rc': None,
                     'injector_missing': False, 'missing_raw': None,
                     'empty_fields': [], 'inject_count': None,
                     'window_force_inputs': None, 'window_home_inputs': None,
                     'window_other_inputs': None},
        'verify': {'blocks': 0, 'master_injects_whole_log': None,
                   'probe_markers': None, 'hmi_log_crash': None,
                   'hmi_log_sigs': None},
        'crash_lines_console': crashes,
        'crash_lines_since_dispatch': 0,
        'frame': {'nonblack': int(frame.get('nonblack') or 0),
                  'threshold': threshold,
                  'fresh': False,
                  'carousel_nonblack': int(frame.get('carousel') or 0)},
    }


def assert_single_dispatch(prev_dispatches: int, tile: str) -> None:
    """Guard the witness: refuse to send HOME twice for one tile.

    apps-run1 (2026-12-07) proved the HMI exits 139 when the stock command is
    delivered twice (NAC_HOME_PROBE=1). A second dispatch is a bug, not a
    retry: raise instead of producing a run whose pixels cannot be trusted.
    """
    if int(prev_dispatches) >= 1:
        raise RuntimeError(
            'home_witness: refusing a second HOME dispatch for tile=%s '
            '(prev=%d); a double dispatch is the apps-run1 139 artefact'
            % (tile, int(prev_dispatches)))


def summary_verdict(tile_verdicts: dict, *, tiles=None) -> dict:
    """Whole-run verdict, nav reported separately (D9 wording).

    Green only when every non-nav tile is ``open AND home``. The nav tile is
    reported as ``separate:nav`` while its holder lane is missing, so its known
    abort neither masks the other five nor is masked by them.
    """
    want = tuple(tiles or tile_verdicts.keys())
    per: dict = {}
    ok = True
    for tile in want:
        v = tile_verdicts.get(tile)
        if not v:
            row = {'verdict': 'not-run' if tile == 'nav' else 'missing',
                   'open': False, 'home': False}
            per[tile] = row
            if tile == 'nav':
                row['verdict'] = 'separate:nav'
            else:
                ok = False
            continue
        green = bool(v.get('open') and v.get('home'))
        row = {'verdict': 'pass' if green else 'no-claim',
               'open': bool(v.get('open')),
               'home': bool(v.get('home')),
               'home_proof': v.get('home_proof'),
               'show_delta': v.get('show_delta'),
               'fail_closed': list(v.get('fail_closed') or [])[:8]}
        if tile == 'nav' and not green:
            row['verdict'] = 'separate:nav'
            per[tile] = row
            continue
        per[tile] = row
        ok = ok and green
    return {'pass': bool(ok), 'tiles': per,
            'separate': sorted(t for t, r in per.items()
                               if str(r['verdict']).startswith('separate')),
            'vehicle_tested': False, 'installable': False}


__all__ = [
    'HOME_SHOW_MARKER', 'HOME_COMMANDS', 'BASELINE', 'DISPATCH', 'VERIFY',
    'VERIFY_FIELDS', 'HELPER', 'INJECTOR', 'stage_commands',
    'baseline_command', 'dispatch_command', 'verify_command', 'new_token',
    'parse_records', 'blocks', 'values', 'window_force_inputs',
    'block_complete', 'newest_block',
    'verify_complete', 'prove_home', 'no_frame_verdict',
    'assert_single_dispatch', 'summary_verdict', 'count_crash_lines',
]
