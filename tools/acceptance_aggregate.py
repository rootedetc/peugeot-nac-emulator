#!/usr/bin/env python3
"""D9 acceptance aggregator: one machine-checkable report from per-lane evidence.

GOALS.md D9 asks for a machine-checkable acceptance run that captures a PNG +
marker per screen and exits 0 only when every screen passes. The 2026-12-07
harnesses each produce their own verdict artifact in their own evidence
directory; nothing joins them yet, so "is D9 green?" was a manual read of a
dozen notes. This tool is that join, and nothing more:

* it reads the SPECIFIC files a run already produced and re-derives the
  verdict from those files with the SAME classifier the lane uses (imported,
  never re-implemented), so a stale JSON that says PASS while the underlying
  log says otherwise cannot pass here;
* every criterion is classified as exactly one of

      PASS       the criterion's own accept rule is met by re-read evidence
      FAIL       the evidence shows the requirement is violated (an observed
                 failure, or a contradicted accept rule)
      NO-CLAIM   evidence exists but decides nothing yet (the lane's own
                 in-progress wording: missing marker, unproven path, ...)
      NOT-RUN    the evidence a criterion needs is absent or unreadable

  fail-closed: a missing file, a corrupt file, or a missing verdict field is
  NOT-RUN, never PASS. A PASS carries its evidence paths (with SHA-256s) and
  the commit that produced them (`evidence_commit`), so any PASS can be
  re-verified later: `--verify-only` re-reads every PASS's evidence and turns
  the run red if a cited artifact changed or disappeared.

Usage
-----
  python3 tools/acceptance_aggregate.py --root <evidence-root> [...] \\
      [--out evidence/acceptance-report-<tag>] [--json] [--verify-only]

  Aim one lane at its dir explicitly when auto-discovery is too broad (the
  roots hold every historical run): --g3 <statusline run dir>, --g6 <internet
  evidence dir>, --g7 <settings evidence dir>, --g4 <climate run dir>, --g5
  <media stock-writer run dir>, --g2 <witness evidence dir>.

  --root  an evidence ROOT (a directory whose children are evidence dirs).
          The fleet keeps one per worktree, so pass one --root per worktree
          (`<worktree>/evidence`). Repeatable. Where a criterion must pick ONE
          run among several, the rule is stated on that criterion (recency
          decides for G2 - one coherent run, or the newest run per tile when
          those are strictly newer - and newest for G3); roots are not ordered
          by priority - use --gN to pin when it matters.

  --pair  G1=<boot-bench JSON or dir>   explicit evidence for one criterion
          (repeatable; same KEY=PATH form). Optional G6=..., G5=..., ...

Exit codes (also documented in notes/acceptance-aggregate-2026-12-07.md)
  0  every in-scope criterion is PASS, and every PASS re-verifies. A PASS
     whose evidence is not committed yet is still 0 but is listed under
     STALE / UNPINNED in the table and `staleness` in the JSON (commit the
     evidence and `--verify-only` to pin it); `--max-age-days N` turns an old
     PASS into FAIL instead
  1  at least one in-scope criterion is FAIL, or a re-verification failed
     (the report still says which)
  3  nothing failed, but at least one in-scope criterion is NO-CLAIM / NOT-RUN
     (D9 is not green; the run is honest, not passing)
  2  usage / tool error (bad --root, unreadable report) - never a verdict

Scope: G1..G7 by default (`--require g1,g2,...` narrows it, `--require all`
adds G8/NAV/P2). G8 is the zero-host-stand-in audit and D10 the snapshot-only
rule; both are cross-cutting and are reported as rows with the evidence the
2026-12-07 board cites.

IN-SCOPE criteria (the 2026-12-07 D9 scope, notes/acceptance-aggregate note):
  g1  boot within stage-1 budget, all markers      tools/bench_boot.py JSONs
  g2  every carousel tile opens + returns to HOME  six_tile_witness summary.json
                                                   + home-verdicts.json
  g3  status line clock + temperature rendered     statusline_acceptance.py
  g4  climate screen from shipped QML + mock data  climate_g4_readout.py
  g5  media rows through the stock writer          media_stockwriter_readout.py
  g6  Internet panel from mock connectivity        internet run verdict file
  g7  Settings navigable + mock vehicle data       settings_b9 run verdict file

Honesty: this tool runs no QEMU, writes only its own report, and never edits
evidence. `vehicle_tested=false`, `installable=false`,
`installability_verified=false` in every report it writes.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

PASS, FAIL, NO_CLAIM, NOT_RUN = 'PASS', 'FAIL', 'NO-CLAIM', 'NOT-RUN'
VERDICTS = (PASS, FAIL, NO_CLAIM, NOT_RUN)
SCHEMA = 1
TOOL = 'tools/acceptance_aggregate.py'

# The six carousel tiles (tools/six_tile_witness.py TILES). D9 spells the
# Media / Phone / Settings / Drive / Apps-Internet / Nav journeys out.
TILES = ('media', 'phone', 'settings', 'drive', 'apps', 'nav')
G2_TILES = TILES
# Wall-clock windows for "fresh": a PASS older than this is still a PASS but
# carries its age and evidence commit, and `--max-age-days` can enforce a
# re-run policy. 0 disables the age check.
DEFAULT_MAX_AGE_DAYS = 0.0

DEFAULT_ROOTS = ('evidence',)


# ---------------------------------------------------------------------------
# small helpers
# ---------------------------------------------------------------------------

def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def sha256_file(path: Path) -> str | None:
    try:
        h = hashlib.sha256()
        with open(path, 'rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''):
                h.update(chunk)
        return h.hexdigest()
    except OSError:
        return None


def read_json(path: Path):
    """Parsed JSON or None (missing, unreadable, malformed - all None)."""
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError, UnicodeDecodeError):
        return None


def read_text(path: Path) -> str | None:
    try:
        return Path(path).read_text(errors='replace')
    except OSError:
        return None


def first_existing(base: Path, names) -> Path | None:
    for name in names:
        p = Path(base) / name
        if p.is_file():
            return p
    return None


def age_days(path: Path | None) -> float | None:
    """Age of an evidence artifact. Uses SOURCE_DATE_EPOCH (test hook) when set."""
    if path is None:
        return None
    fake = os.environ.get('SOURCE_DATE_EPOCH')
    if fake and fake.isdigit():
        now = float(fake)
        try:
            t = Path(path).stat().st_mtime
        except OSError:
            return None
        return round(max(0.0, (now - t) / 86400.0), 3)
    try:
        t = _dt.datetime.fromtimestamp(path.stat().st_mtime, _dt.timezone.utc)
    except OSError:
        return None
    return round((_dt.datetime.now(_dt.timezone.utc) - t).total_seconds() / 86400.0, 3)


def rel(path: Path | None) -> str | None:
    """Path relative to the git top level when possible, else absolute."""
    if path is None:
        return None
    p = Path(path)
    if not p.is_absolute():
        return str(p)
    # A path under an evidence root is reported relative to the tree root so
    # the report reads the same from any worktree (`evidence/<run>/...`).
    try:
        rp = p.resolve()
        for root in _EVIDENCE_ROOTS:
            try:
                return str(rp.relative_to(root))
            except ValueError:
                continue
    except OSError:
        pass
    for base in _GIT_TOPS:
        try:
            return str(p.relative_to(base))
        except ValueError:
            continue
    return str(p)


_GIT_TOPS: list[Path] = [ROOT]
# Absolute evidence roots of the current run (set by build_rows), used by rel().
_EVIDENCE_ROOTS: list[Path] = []


def _git(args, cwd: Path) -> str | None:
    try:
        out = subprocess.run(['git', *args], cwd=str(cwd), capture_output=True,
                             text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


_COMMIT_CACHE: dict = {}


def _cached(key, fn):
    if key not in _COMMIT_CACHE:
        _COMMIT_CACHE[key] = fn()
    return _COMMIT_CACHE[key]


def evidence_commit(path: Path | None) -> dict:
    """Which commit produced an evidence path (or why that cannot be said).

    Two facts, both needed to re-verify a PASS later:

    * `evidence_commit` - the newest commit whose TREE contains the cited file.
      That is the id of the evidence itself, which is what a stale-PASS check
      and a re-verification need (`git log -1 --format=%H -- <path>`);
    * `head_commit` - the HEAD of the checkout that produced it, and whether a
      re-run would reproduce that HEAD (`dirty` = the tree had modifications).

    `None` is honest: an uncommitted live-wave run has no evidence commit yet
    and is labelled, never given a made-up id.
    """
    if path is None:
        return {'commit': None, 'branch': None, 'tracked': None, 'dirty': None}
    try:
        key = str(Path(path).resolve())
    except OSError:
        key = str(path)
    return dict(_cached(('commit', key), lambda: _evidence_commit_uncached(Path(path))))


def _evidence_commit_uncached(path: Path) -> dict:
    out = {'commit': None, 'branch': None, 'tracked': None, 'dirty': None,
           'head_commit': None, 'head_dirty': None}
    top = None
    try:
        probe = Path(path).resolve()
        if probe.is_file():
            probe = probe.parent
        top = _git(['rev-parse', '--show-toplevel'], probe)
        if top:
            top = Path(top)
            if top not in _GIT_TOPS:
                _GIT_TOPS.insert(0, top)
    except OSError:
        top = None
    cwd = top or ROOT
    head = _cached(('head', str(cwd)), lambda: (
        _git(['rev-parse', 'HEAD'], cwd),
        _git(['rev-parse', '--abbrev-ref', 'HEAD'], cwd)))
    out['head_commit'], out['branch'] = head
    out['head_dirty'] = _cached(('status', str(cwd)), lambda: bool(
        _git(['status', '--porcelain'], cwd)))
    if top is not None:
        try:
            target = Path(path).resolve().relative_to(top)
            rels = str(target)
            tracked = _git(['ls-files', '--error-unmatch', rels], cwd) is not None
            out['tracked'] = tracked
            if tracked:
                out['commit'] = _cached(
                    ('evcommit', str(cwd), rels),
                    lambda: _git(['log', '-1', '--format=%H', '--', rels], cwd))
                out['dirty'] = bool(_git(['status', '--porcelain', '--', rels],
                                         cwd))
            else:
                # not committed: no evidence id, and say where it came from
                out['commit'] = None
                out['untracked'] = True
            out['commit_cwd'] = str(top)
        except (ValueError, OSError):
            pass
    return out


def row_lines_summary(verdicts) -> str:
    counts = {v: 0 for v in VERDICTS}
    for v in verdicts:
        counts[v] = counts.get(v, 0) + 1
    return ' '.join('%s=%d' % (k, counts[k]) for k in VERDICTS)


@dataclass
class Row:
    """One criterion's verdict record (the unit of the report)."""
    id: str
    title: str
    verdict: str
    reason: str
    evidence: dict = field(default_factory=dict)
    evidence_paths: dict = field(default_factory=dict)
    detail: dict = field(default_factory=dict)
    required: bool = True

    def __post_init__(self):
        if self.verdict not in VERDICTS:
            raise ValueError('bad verdict %r for %s' % (self.verdict, self.id))

    def as_dict(self) -> dict:
        return {
            'id': self.id,
            'title': self.title,
            'required': bool(self.required),
            'verdict': self.verdict,
            'reason': self.reason,
            'evidence': self.evidence,
            'evidence_paths': self.evidence_paths,
            'detail': self.detail,
        }


def _row(cid, title, verdict, reason, evidence, paths=None, detail=None,
         required=True) -> Row:
    return Row(id=cid, title=title, verdict=verdict, reason=reason,
               evidence=evidence or {}, evidence_paths=paths or {},
               detail=detail or {}, required=required)


def _evidence(path: Path | None, basis: str) -> dict:
    """The evidence block for one artifact: path, sha256, producing commit."""
    if path is None:
        return {'path': None, 'sha256': None, 'basis': basis}
    path = Path(path)
    commit = evidence_commit(path)
    if not path.exists():
        return {'path': rel(path), 'abs_path': str(path), 'sha256': None,
                'size': None, 'mtime': None, 'age_days': None, 'missing': True,
                'basis': basis}
    return {
        'path': rel(path),
        'abs_path': str(path),
        'sha256': sha256_file(path),
        'size': path.stat().st_size,
        'mtime': _dt.datetime.fromtimestamp(path.stat().st_mtime,
                                            _dt.timezone.utc
                                            ).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'age_days': age_days(path),
        'evidence_commit': commit.get('commit'),
        'branch': commit.get('branch'),
        'head_commit': commit.get('head_commit'),
        'tracked': commit.get('tracked'),
        'dirty': commit.get('dirty'),
        'basis': basis,
    }


def _reverify_one(evidence: Path) -> tuple[bool, str]:
    """Re-read one cited evidence file: still there AND unchanged?"""
    sha = evidence.get('sha256')
    candidates = []
    if evidence.get('abs_path'):
        candidates.append(Path(evidence['abs_path']))
    if evidence.get('path'):
        candidates.append(Path(evidence['path']))
        candidates.append(ROOT / evidence['path'])
    for cand in candidates:
        if cand.is_file():
            current = sha256_file(cand)
            if sha is None:
                return False, 'evidence has no sha256 recorded (%s)' % cand
            if current != sha:
                return False, 'changed since the report: %s' % cand
            return True, 'unchanged: %s' % cand
    return False, 'missing since the report: %s' % (evidence.get('path')
                                                    or evidence.get('abs_path'))


# ---------------------------------------------------------------------------
# criteria: G1 boot
# ---------------------------------------------------------------------------
BOOT_STAGE1_BUDGET = 45.0     # GOALS.md §0 G1 / D0 (2026-11-28 owner directive)
BOOT_CAROUSEL_MARKER = 'NAC_RT_COMBINED_CAROUSEL_READY'


def g1_boot(bench_files, budget=BOOT_STAGE1_BUDGET) -> Row:
    """G1: all boot markers seen and stage 1 within the budget.

    `tools/bench_boot.py` writes one JSON per boot with `markers` (marker ->
    wall seconds), `all_markers_seen` and the env snapshot. The stage-1 value
    is the carousel marker's own time. `rc=130` is the harness stopping the
    guest after the markers (SIGINT), so it is not a failure signal; a missing
    carousel marker is.
    """
    title = 'boot: all markers, stage 1 <= %gs' % budget
    files = [Path(p) for p in bench_files if Path(p).is_file()]
    parsed = []
    corrupt = []
    for p in files:
        data = read_json(p)
        if not isinstance(data, dict):
            corrupt.append(p)
            continue
        parsed.append((p, data))
    if not parsed:
        reason = ('no readable boot-bench JSON' if not corrupt
                  else 'boot-bench JSON unreadable: %s'
                  % ', '.join(rel(p) for p in corrupt))
        return _row('g1', title, NOT_RUN, reason,
                    _evidence(corrupt[0] if corrupt else None,
                              'tools/bench_boot.py JSON (none found)'),
                    paths={'bench': [rel(p) for p in files]})
    boots = []
    for p, data in parsed:
        markers = data.get('markers') if isinstance(data.get('markers'), dict) else {}
        stage1 = markers.get(BOOT_CAROUSEL_MARKER)
        try:
            stage1 = float(stage1)
        except (TypeError, ValueError):
            stage1 = None
        boots.append({
            'label': data.get('label') or p.stem,
            'path': rel(p),
            'all_markers_seen': bool(data.get('all_markers_seen')),
            'markers': markers,
            'stage1_s': stage1,
            'budget_s': budget,
            'within_budget': (stage1 is not None and stage1 <= budget),
            'wall_seconds': data.get('wall_seconds'),
            'finished': data.get('finished'),
            'env': data.get('env'),
        })
    measured = [b for b in boots if b['stage1_s'] is not None]
    path_map = {'bench': [b['path'] for b in boots]}
    if not measured:
        return _row('g1', title, NOT_RUN,
                    'no boot JSON carries %s' % BOOT_CAROUSEL_MARKER,
                    _evidence(parsed[0][0], 'tools/bench_boot.py JSON'),
                    paths=path_map, detail={'boots': boots})
    best = min(measured, key=lambda b: b['stage1_s'])
    ev = _evidence(Path(best['path']) if best['path'] in (str(ROOT / best['path']),)
                   else _resolve(parsed, best), 'tools/bench_boot.py JSON')
    complete = [b for b in measured if b['all_markers_seen']]
    incomplete = [b['label'] for b in measured if not b['all_markers_seen']]
    # The G1 claim is about the fastest complete boot: a slow or partial boot
    # beside a complete one is history, not a contradiction of the capability.
    best_complete = min(complete, key=lambda b: b['stage1_s']) if complete else None
    detail = {'boots': boots, 'best_stage1_s': best['stage1_s'],
              'best_complete_stage1_s': (best_complete or {}).get('stage1_s'),
              'budget_s': budget, 'not_all_markers': incomplete}
    if best_complete and best_complete['within_budget']:
        return _row('g1', title, PASS,
                    'best complete boot: stage 1 %.1fs <= %gs (%s)'
                    % (best_complete['stage1_s'], budget,
                       best_complete['label']),
                    _evidence(_resolve(parsed, best_complete),
                              'tools/bench_boot.py JSON'),
                    paths=path_map, detail=detail)
    if best_complete:
        return _row('g1', title, FAIL,
                    'fastest complete boot: stage 1 %.1fs exceeds the %gs '
                    'budget (%s)' % (best_complete['stage1_s'], budget,
                                     best_complete['label']), ev,
                    paths=path_map, detail=detail)
    return _row('g1', title, NO_CLAIM,
                'no boot in %d saw every marker (carousel at %.1fs in %s)'
                % (len(measured), best['stage1_s'], best['label']), ev,
                paths=path_map, detail=detail)


def _resolve(parsed, boot) -> Path:
    for p, data in parsed:
        if (data.get('label') or p.stem) == boot['label']:
            return p
    return Path(boot['path'])


def g1_from_roots(roots: list[Path], extra: list[Path]) -> Row:
    cands: list[Path] = []
    for root in ([] if extra else roots):
        bench = Path(root) / 'boot-bench'
        if bench.is_dir():
            cands.extend(sorted(bench.glob('*.json')))
        # a root that IS a boot-bench dir (or a witness dir with summary.json)
        if Path(root).name == 'boot-bench':
            cands.extend(sorted(Path(root).glob('*.json')))
    cands.extend(extra)
    return g1_boot(cands)


# ---------------------------------------------------------------------------
# criteria: G2 tiles (open + HOME)
# ---------------------------------------------------------------------------
def _witness_dirs(roots) -> list[Path]:
    """Every directory that holds a six_tile_witness summary.json."""
    out: list[Path] = []
    for root in roots:
        root = Path(root)
        if (root / 'summary.json').is_file():
            out.append(root)
        if not root.is_dir():
            continue
        for child in sorted(root.iterdir()):
            if not child.is_dir():
                continue
            if (child / 'summary.json').is_file():
                out.append(child)
            # full_os_witness keeps one dir per tile: <ev>/<tile>/summary.json
            for grand in sorted(child.iterdir()):
                if grand.is_dir() and (grand / 'summary.json').is_file():
                    out.append(grand)
    return out


_SUMMARY_CACHE: dict = {}


_COMMIT_TIME_CACHE: dict = {}


def _commit_ts(commit_sha: str | None, cwd: str | None) -> float | None:
    """The commit's own time (committer date), cached."""
    if not commit_sha:
        return None
    key = (commit_sha, cwd)
    if key not in _COMMIT_TIME_CACHE:
        base = Path(cwd) if cwd else ROOT
        out = _git(['log', '-1', '--format=%cI', commit_sha], base)
        ts = None
        if out:
            try:
                ts = _dt.datetime.fromisoformat(out).timestamp()
            except ValueError:
                ts = None
        _COMMIT_TIME_CACHE[key] = ts
    return _COMMIT_TIME_CACHE[key]


def _run_dir_recency(d: Path) -> tuple[int, float]:
    """(class, ts) recency for a run directory.

    Committed evidence orders by the last commit that touched it - a real
    chronology that survives a fresh checkout, where every file mtime is
    flattened to the checkout instant and ordering by mtime would just read
    back the checkout's write order. mtime is only the fallback (a live
    uncommitted run's own mtime, which is real and current).
    """
    info = evidence_commit(d)
    ts = _commit_ts(info.get('commit'), info.get('commit_cwd'))
    if ts is not None:
        return (1, ts)
    try:
        return (0, max((f.stat().st_mtime for f in d.iterdir()
                        if f.is_file()), default=0.0))
    except OSError:
        return (0, 0.0)


def _run_recency(d: Path, s: dict) -> tuple[int, float]:
    """When a witness run happened, from the run's own record.

    The summary's `finished` timestamp is the evidence's own clock and
    survives a fresh checkout; file mtimes do not (a clone flattens every
    file to the checkout instant, which would beat every real timestamp).
    So a run WITH an embedded timestamp always outranks one without (the
    leading 1 vs 0), and within each class the time decides.
    """
    fin = s.get('finished')
    if isinstance(fin, str) and fin.strip():
        try:
            return (1, _dt.datetime.fromisoformat(fin.strip()).timestamp())
        except ValueError:
            pass
    try:
        return (0, (Path(d) / 'summary.json').stat().st_mtime)
    except OSError:
        return (0, 0.0)


def _six_tile_summary(ev: Path) -> dict | None:
    """summary.json if it is a six_tile_witness summary, else None.

    Cached by (path, mtime, size): the walk visits every candidate run several
    times (tile rows, G8 audit, nav), and re-parsing 200 summaries each time
    is pure cost. A changed file is a new key, so the cache cannot go stale.
    """
    p = Path(ev) / 'summary.json'
    try:
        st = p.stat()
        key = (str(p), st.st_mtime_ns, st.st_size)
    except OSError:
        return None
    if key not in _SUMMARY_CACHE:
        _SUMMARY_CACHE[key] = read_json(p)
    data = _SUMMARY_CACHE[key]
    if not isinstance(data, dict):
        return None
    if 'detail' not in data or 'tiles' not in data:
        return None
    return data


def _home_verdicts_for(ev: Path, tt: str) -> tuple[dict | None, Path | None]:
    acc = read_json(ev / 'home-verdicts.json')
    if isinstance(acc, dict):
        v = acc.get(tt)
        if isinstance(v, dict):
            return v, ev / 'home-verdicts.json'
    # The per-tile files are the raw record; if the accumulator disagrees with
    # them the evidence is not self-consistent, and reading "whichever file
    # wins" is how a stale or hand-edited file becomes a pass.
    files = sorted(ev.glob('*-%s-home.json' % tt),
                   key=lambda p: (p.stat().st_mtime, p.name))
    for f in reversed(files):
        v = read_json(f)
        if isinstance(v, dict):
            if isinstance(acc, dict) and acc.get(tt) != v:
                return {'conflict': True, 'home': None,
                        'fail_closed': ['per-tile %s disagrees with '
                                        'home-verdicts.json[%s]'
                                        % (f.name, tt)]}, f
            return v, f
    return None, None


def _home_subsystem_version() -> str | None:
    """The sha256 of tools/home_witness.py that defines today's HOME rule.

    A counting rule changes meaning over time; a PASS produced by an older
    rule (the pre-token console sampling) must never be read as a PASS under
    the current one. Recording the rule file's hash makes that visible.
    """
    return sha256_file(ROOT / 'tools' / 'home_witness.py')


def tile_verdict(tt: str, ev: Path, summary: dict) -> dict:
    """One tile's G2 state from the witness's own summary + HOME verdict."""
    detail = (summary.get('detail') or {}).get(tt)
    rec = {'tile': tt, 'evidence_dir': rel(ev),
           'summary': rel(ev / 'summary.json'),
           'open': None, 'home': None, 'home_reject': [], 'fail': [],
           'no_claim': [], 'screens': []}
    png_open = ev / ('%s-%s-open.png' % (_idx_of(summary, tt), tt))
    if not isinstance(detail, dict):
        rec['no_claim'].append('tile %r not in this witness run (tiles=%s)'
                               % (tt, summary.get('tiles')))
        return rec
    rec['open'] = bool(detail.get('open'))
    rec['pixels'] = detail.get('pixels')
    rec['threshold'] = detail.get('threshold')
    rec['home'] = bool(detail.get('home'))
    rec['home_proof'] = detail.get('home_proof')
    errors = [str(e) for e in (detail.get('errors') or [])]
    if summary.get('drawn_page'):
        rec['fail'].append('emulator-drawn page marker present (G8)')
    # ---- the OPEN half: the tile's own open.json + the captured frame ----
    if rec['open']:
        open_json = _tile_json(ev, tt, 'open')
        png = _tile_png(ev, tt, 'open')
        rec['screens'].append(rel(png) if png else None)
        # `open` is the witness's own fail-closed verdict (threshold, bridge,
        # GL swap, 1920x720 frame, stream tag, sha256 - six_tile_witness
        # open_verdict). Re-read the artifacts it claims: the frame record in
        # summary.json and the PNG that capture wrote. A missing old-format
        # sidecar JSON is NOT a contradiction of a self-consistent summary.
        frame = detail.get('frame') or {}
        rec['open_frame'] = {k: frame.get(k) for k in
                             ('nonblack', 'w', 'h', 'stream', 'sha256')}
        if not rec['open_frame'].get('sha256'):
            # Types, not just fields: the pre-2026-11-29 witness wrote a bare
            # frame stamp, and `True`/`"yes"` in a boolean field is not a
            # proof. Either way the summary cannot define today's open.
            typed_bad = [k for k in ('bridge_loaded', 'gl_swap')
                         if not isinstance(detail.get(k), bool)]
            if typed_bad or 'home_proof' not in detail:
                rec['fail'].append('open=true on a summary that cannot define '
                                   'today\'s open (wrong field types / schema)')
            else:
                # A legacy witness format (no pixel hash): open was a
                # threshold + "connected frame" check. Not a contradiction -
                # simply not today's proof. The tile keeps whatever it has;
                # the unknown half fails closed when the summary is combined.
                rec['open'] = None
                rec['missing'] = True
                rec['no_claim'].append(
                    'open recorded by a legacy witness format (no frame sha256): '
                    'not the current proof, needs a re-run with '
                    'tools/acceptance_run.sh')
        elif png is None:
            rec['missing'] = True
            rec['no_claim'].append('open frame PNG not kept in the evidence dir: '
                                   'the screenshot cannot be re-read')
        elif not _png_is_real(png):
            rec['fail'].append('open PNG is unreadable/not a 1920x720 PNG')
        if not detail.get('bridge_loaded') or not detail.get('gl_swap'):
            typed = any(k in detail for k in ('bridge_loaded', 'gl_swap'))
            if typed:
                rec['fail'].append('open without the in-process bridge/GL markers')
            else:
                rec['missing'] = True
                rec['no_claim'].append('summary carries no bridge/GL marker '
                                       'fields: open cannot be re-verified')
        if open_json is None:
            rec.setdefault('notes', []).append(
                'no separate open verdict JSON (summary detail is the record)')
        if any('capture_skip' in e or 'NAC_RT_CAPTURE_SKIP' in e for e in errors):
            rec['fail'].append('capture skipped inside the app')
        if 'HOME not observed by guest' in ' '.join(errors):
            rec['no_claim'].append('HOME not observed by guest (host focus only)')
    else:
        rec['no_claim'].append('tile did not open (pixels=%s threshold=%s %s)'
                               % (rec['pixels'], rec['threshold'],
                                  '; '.join(errors[:2]) or 'no error line'))
    # ---- the HOME half: the token-paired, counted stock 0x20 proof ----
    hv, hv_path = _home_verdicts_for(ev, tt)
    if hv is None:
        is_nav = (tt == 'nav')
        if summary.get('home_witness') is None:
            if is_nav:
                # D9 keeps nav separate (home_witness.summary_verdict does the
                # same), so a nav tile without a HOME verdict is reported, not
                # treated as a missing run.
                rec['no_claim'].append('no home_witness verdict for nav '
                                       '(separate:nav lane)')
            else:
                rec['missing'] = True
                rec['no_claim'].append('no home_witness verdicts (pre-2026-12-07 '
                                       'witness rule: console sampling)')
        else:
            rec['no_claim'].append('home_witness ran but wrote no verdict for '
                                   'this tile')
    elif hv.get('conflict'):
        rec['missing'] = True
        rec['fail'].append('inconsistent HOME evidence: '
                           + '; '.join(hv.get('fail_closed') or []))
    elif 'home' not in hv:
        rec['missing'] = True
        rec['no_claim'].append('home verdict JSON carries no "home" field '
                               '(schema it does not define): not a pass')
    else:
        rec['home_json'] = rel(hv_path)
        rec['screens'].append((hv.get('frame') or {}).get('png'))
        reasons = [str(r) for r in (hv.get('fail_closed') or [])]
        ok = hv.get('home')
        if ok is not True and ok is not False:
            ok = None
        # Type AND the verdict's own fail-closed reasons: `home: true` beside a
        # non-empty `fail_closed` is a contradicting file (last writer won),
        # and neither half may be used to outvote the other - that is NOT-RUN.
        if ok is True and (hv.get('fail_closed') or []):
            self_conflict = ('home=true with fail_closed=%r'
                             % (list(hv.get('fail_closed') or [])[:2],))
        else:
            self_conflict = None
        if self_conflict:
            rec['missing'] = True
            rec['fail'].append('inconsistent HOME evidence: ' + self_conflict)
        elif ok is True:
            rec['home'] = True
            rec['home_proof'] = hv.get('home_proof')
            rec['show_delta'] = hv.get('show_delta')
            vc = hv.get('verify') or {}
            dc = hv.get('dispatch') or {}
            # Windowed dispatch count (B12): the injector's own count and the
            # HOME force_inputs inside its BEGIN/END block decide. The
            # whole-log master_injects also counts unrelated app input (the
            # 2026-12-09 drive boot's pre-dispatch cmd=98079), so it is never a
            # rule here; it is read only for verdicts recorded before the
            # windowed fields existed.
            ic = dc.get('inject_count')
            win = dc.get('window_home_inputs')
            if ic is not None and int(ic) != 1:
                rec['fail'].append('injector dispatch count %s (double '
                                   'dispatch artefact)' % ic)
            if win is not None and int(win) > 1:
                rec['fail'].append('master injected %s HOME input commands '
                                   'inside the injector window (double '
                                   'dispatch artefact)' % win)
            if ic is None and win is None:
                legacy = vc.get('master_injects')
                if legacy is not None and int(legacy) > 1:
                    rec['fail'].append('master injected %s input commands '
                                       '(legacy whole-log verdict; double '
                                       'dispatch artefact)' % legacy)
            if int(hv.get('crash_lines_console') or 0) > 0:
                rec['fail'].append('console carries crash lines at verdict time')
            if int(hv.get('crash_lines_since_dispatch') or 0) > 0:
                rec['fail'].append('HMI crashed after HOME')
        else:
            rec['home'] = False
            rec['home_proof'] = hv.get('home_proof')
            rec['home_reject'] = reasons
            seen = ' '.join(reasons)
            if self_conflict:
                rec['missing'] = True
                rec['fail'].append('home verdict contradicts itself: '
                                   + self_conflict)
            elif ok is None:
                rec['missing'] = True
                rec['no_claim'].append('home field is %r, not a boolean'
                                       % (hv.get('home'),))
            elif ('host-focus' in str(detail.get('home_proof'))
                    or 'HOME not observed by guest' in seen):
                rec['no_claim'].append('HOME is host-focus-only (rejected)')
            elif ('dispatched HOME' in seen or 'injected' in seen
                  or 'double dispatch' in seen):
                rec['fail'].append('HOME dispatched more than once: ' + seen[:200])
            elif ('no new counted carousel' in seen
                  or 'baseline' in seen or 'no HMI frame newer' in seen):
                rec['no_claim'].append('HOME return not counted/rendered: '
                                       + seen[:200])
            elif 'HMI log carries' in seen or 'crash' in seen:
                rec['fail'].append('HOME window carries crash lines: ' + seen[:200])
            else:
                rec['no_claim'].append('HOME proof incomplete: ' + seen[:200])
            # a guest-acknowledged stock command with no counted show is the
            # "observation only" class the CEO rule keeps at no-claim
            disp = hv.get('dispatch') or {}
            if (disp.get('sent') == '1' and disp.get('reply') == 'ok'):
                rec['dispatch'] = {'sent': disp.get('sent'),
                                   'command': disp.get('command'),
                                   'reply': disp.get('reply')}
    return rec


def _idx_of(summary, tt) -> str:
    tiles = summary.get('tiles') or []
    try:
        return '%02d' % (tiles.index(tt) + 1)
    except ValueError:
        return '01'


def _tile_json(ev: Path, tt: str, kind: str) -> Path | None:
    cands = sorted(ev.glob('*-%s-%s.json' % (tt, kind)))
    if kind == 'open':
        cands = sorted(ev.glob('*-%s-open.json' % tt))
    return cands[-1] if cands else None


def _tile_png(ev: Path, tt: str, kind: str) -> Path | None:
    cands = sorted(ev.glob('*-%s-%s.png' % (tt, kind)))
    return cands[0] if cands else None


def _png_is_real(path: Path) -> bool:
    """A readable PNG with a 1920x720 IHDR (the shipped HMI frame size)."""
    try:
        raw = Path(path).read_bytes()
    except OSError:
        return False
    if raw[:8] != b'\x89PNG\r\n\x1a\n' or raw[12:16] != b'IHDR':
        return False
    try:
        import struct
        w, h = struct.unpack('>II', raw[16:24])
    except (struct.error, IndexError):
        return False
    return (w, h) == (1920, 720)


def g2_tiles(dirs, tiles=G2_TILES) -> Row:
    """G2: every requested tile opens (real frame) AND returns to HOME."""
    title = 'all six tiles open + return to HOME (counted stock 0x20)'
    dirs = [Path(d) for d in dirs]
    # Which witness runs exist at all?
    runs = []
    for d in dirs:
        s = _six_tile_summary(d)
        if s is not None:
            runs.append((d, s))
    if not runs:
        any_ev = [d for d in dirs if (d / 'summary.json').is_file()]
        if any_ev:
            return _row('g2', title, NOT_RUN,
                        'summary.json present but not a six_tile_witness summary '
                        '(missing tiles/detail): %s' % rel(any_ev[0]),
                        _evidence(any_ev[0], 'six_tile_witness summary.json'),
                        paths={'summary': [rel(d / 'summary.json') for d in any_ev]})
        return _row('g2', title, NOT_RUN,
                    'no six_tile_witness summary.json under the evidence roots',
                    _evidence(None, 'six_tile_witness summary.json (none found)'),
                    paths={'searched': [rel(d) for d in dirs[:20]]})
    # Run selection, most coherent picture first:
    #   1. one run that carried every tile (a whole six-tile journey);
    #   2. else the single run carrying the most tiles (one boot's picture,
    #      never a frankenstein of unrelated boots);
    #   3. else (no run carries two tiles) the newest run per tile, which is
    #      the full_os_witness layout (<ev>/<tile>/summary.json).
    # But recency outranks coherence when the tiles' newest runs are strictly
    # newer than the single-run picture: since 2026-12-12 the G2 evidence is
    # one per-tile journey per run (g2-home-w3x/w4x-*), and letting a stale
    # whole run outvote them would report last month's schema failure, not
    # today's lane (the same rule G3 applies). Equal recency keeps the
    # coherent single run.
    whole = [r for r in runs if set(tiles) <= set(r[1].get('tiles') or [])]
    coverage = [len(set(tiles) & set(r[1].get('tiles') or [])) for r in runs]
    chosen = None
    if whole:
        chosen = whole[-1]
    elif coverage and max(coverage) > 1:
        chosen = runs[coverage.index(max(coverage))]
    # The newest run per tile, always computed (it is also the fallback).
    newest: dict[str, tuple[Path, dict] | None] = {}
    for tt in tiles:
        cands = [(d, s) for d, s in runs if tt in (s.get('tiles') or [])]
        newest[tt] = (max(cands, key=lambda ds: _run_recency(*ds))
                      if cands else None)
    per_tile_newer = any(newest.values()) and (
        max((_run_recency(*newest[tt]) for tt in tiles if newest[tt]),
            default=(0, 0.0))
        > (_run_recency(*chosen) if chosen is not None else (0, 0.0)))
    use_per_tile = chosen is None or per_tile_newer
    per: dict[str, dict] = {}
    if not use_per_tile:
        d, s = chosen
        for tt in tiles:
            if tt in (s.get('tiles') or []):
                per[tt] = tile_verdict(tt, d, s)
            else:
                per[tt] = {'tile': tt, 'evidence_dir': None,
                           'no_claim': ['tile not in the selected witness run '
                                        '(%s)' % rel(d)]}
            per[tt].update(run_finished=s.get('finished'), run_tag=s.get('tag'),
                           run_pass=s.get('pass'))
    else:
        for tt in tiles:
            best = newest[tt]
            if best is None:
                per[tt] = {'tile': tt, 'evidence_dir': None,
                           'no_claim': ['tile never attempted in any witness '
                                        'run found']}
                continue
            d, s = best
            per[tt] = tile_verdict(tt, d, s)
            per[tt].update(run_finished=s.get('finished'), run_tag=s.get('tag'),
                           run_pass=s.get('pass'))
    verdicts = [verdict_for_tile(v) for v in per.values()]
    detail = {'tiles': per,
              'home_rule_sha256': _home_subsystem_version(),
              'selection': {
                  'picture': ('newest-per-tile' if use_per_tile
                              else 'single-run'),
                  'single_run': rel(chosen[0]) if chosen is not None else None,
                  'per_tile': {tt: (rel(newest[tt][0]) if newest[tt] else None)
                               for tt in tiles},
              },
              'witness_dirs': [rel(d) for d, _ in runs]}
    cited = [d / 'summary.json' for d, _ in runs if (d / 'summary.json').is_file()]
    # The cited artifact is the run the selection actually used, not the
    # first summary in the walk: in per-tile mode that is the newest run of
    # the first tile that has one.
    if use_per_tile:
        sel = [newest[tt][0] / 'summary.json' for tt in tiles if newest[tt]]
    else:
        sel = [chosen[0] / 'summary.json'] if chosen is not None else []
    ev_path = (sel or cited or [None])[0]
    paths = {'summaries': [rel(d / 'summary.json') for d, _ in runs]}
    missing = [tt for tt, v in per.items() if v.get('evidence_dir') is None]
    worse = _worst(verdicts)
    if worse == PASS:
        return _row('g2', title, PASS, 'all %d tiles open and returned to HOME'
                    % len(tiles),
                    _evidence(ev_path, 'six_tile_witness + home_witness'),
                    paths=paths, detail=detail)
    if worse == FAIL:
        bad = [tt for tt, v in per.items() if verdict_for_tile(v) == FAIL]
        return _row('g2', title, FAIL,
                    'contradicted tiles: %s (%s)'
                    % (', '.join(bad), _first_reason(per, bad)),
                    _evidence(ev_path, 'six_tile_witness + home_witness'),
                    paths=paths, detail=detail)
    broken = [tt for tt, v in per.items() if tile_broken(v)]
    if broken:
        return _row('g2', title, FAIL,
                    'tiles claim open+HOME but their evidence cannot be '
                    're-verified: ' + ', '.join(broken),
                    _evidence(ev_path, 'six_tile_witness + home_witness'),
                    paths=paths, detail=detail)
    unresolved = [tt for tt, v in per.items() if verdict_for_tile(v) == NOT_RUN]
    if unresolved:
        return _row('g2', title, NOT_RUN,
                    'tiles never attempted / unresolved: '
                    + ', '.join(unresolved),
                    _evidence(ev_path, 'six_tile_witness + home_witness'),
                    paths=paths, detail=detail)
    nc = [tt for tt, v in per.items() if verdict_for_tile(v) == NO_CLAIM]
    unresolved = [tt for tt, v in per.items() if verdict_for_tile(v) == NOT_RUN]
    return _row('g2', title, NO_CLAIM,
                'tiles not proven: %s; unresolved: %s (%s)'
                % (', '.join(nc) or '-', ', '.join(unresolved) or '-',
                   _first_reason(per, nc + unresolved)),
                _evidence(Path(_abs(ev_path)), 'six_tile_witness + home_witness'),
                paths=paths, detail=detail)


def _abs(p):
    if p is None:
        return None
    p = Path(p)
    return p if p.is_absolute() else ROOT / p


def _first_reason(per, tiles) -> str:
    out = []
    for tt in tiles:
        v = per.get(tt) or {}
        why = (v.get('fail') or []) + (v.get('home_reject') or []) + \
              (v.get('no_claim') or [])
        out.append('%s: %s' % (tt, (why[0] if why else 'no verdict')[:120]))
    return '; '.join(out)


def verdict_for_tile(rec: dict) -> str:
    """One tile: FAIL if contradicted, NOT-RUN if not attempted, else PASS/NO-CLAIM."""
    if rec.get('fail'):
        return FAIL
    if rec.get('evidence_dir') is None or rec.get('missing'):
        return NOT_RUN
    # Strict bool True on BOTH halves: `None` (a leg the summary cannot prove)
    # or a string/number is not a pass, whatever the other half says.
    if rec.get('open') is True and rec.get('home') is True:
        return PASS
    return NO_CLAIM


def tile_broken(rec: dict) -> bool:
    """Every leg claims yes (open dim, home, or the open's home_proof) while an
    artifact the claim rests on cannot be re-read: a broken claim, not a pass.
    """
    claimed = bool(rec.get('open') or rec.get('home')
                   or rec.get('home_proof'))
    return bool(claimed and not rec.get('fail') and rec.get('missing'))


_ORDER = {PASS: 0, NO_CLAIM: 1, NOT_RUN: 2, FAIL: 3}


def _worst(verdicts) -> str:
    verdicts = list(verdicts)
    if not verdicts:
        return NOT_RUN
    return max(verdicts, key=lambda v: _ORDER.get(v, 3))


# ---------------------------------------------------------------------------
# criteria: G3 status line
# ---------------------------------------------------------------------------
def _statusline_readout(run_dir: Path):
    """Run tools/statusline_acceptance.evaluate_run on a run dir (read-only)."""
    try:
        import statusline_acceptance as SA  # noqa: PLC0415
    except Exception:  # noqa: BLE001 - a missing tool is a missing readout
        return None, None
    try:
        result = SA.evaluate_run(Path(run_dir), 'both')
    except (SystemExit, ValueError, OSError, json.JSONDecodeError) as exc:
        return None, str(exc)
    return result, None


def _explicit_run_dirs(extra) -> list[Path]:
    """Resolve --gN arguments to run dirs (a file means its directory)."""
    out = []
    for p in extra:
        p = Path(p)
        if p.is_dir():
            out.append(p)
        elif p.is_file():
            out.append(p.parent)
    return out


# How many levels under an evidence root a run dir may sit. The fleet writes
# both flat runs (<root>/<run>) and grouped ones
# (<root>/statusline-2026-12-06/<run>); the bound keeps the walk finite on a
# historical tree without excluding a run one grouping level deeper.
MAX_RUN_DEPTH = 3


def _statusline_run_dirs(roots) -> list[Path]:
    """Every dir under the roots that carries status-line console evidence.

    A dir with the markers is a run and is not descended into (its subdirs are
    frames, not runs). A dir without them is only a container, so the walk
    continues: that is what finds the nested layout
    evidence/statusline-2026-12-06/window-b-run1, which a first-level scan
    misses. Depth is bounded (MAX_RUN_DEPTH) and unreadable dirs are skipped,
    never guessed.
    """
    out: list[Path] = []

    def walk(d: Path, depth: int) -> None:
        if _has_statusline_evidence(d):
            out.append(d)
            return
        if depth >= MAX_RUN_DEPTH:
            return
        try:
            children = sorted(d.iterdir())
        except OSError:
            return
        for child in children:
            if child.is_dir():
                walk(child, depth + 1)

    for root in roots:
        root = Path(root)
        if not root.is_dir():
            continue
        try:
            children = sorted(root.iterdir())
        except OSError:
            continue
        for d in children:
            if d.is_dir():
                walk(d, 1)
    return out


def g3_statusline(roots: list[Path], extra: list[Path]) -> Row:
    """G3: clock + outside temperature rendered in a real shared-window frame.

    The verdict is re-derived with `tools/statusline_acceptance.py` from the
    run's own console/frames, never read from a saved readout (that can only be
    corroboration). Selection, in order:

    * `--g3 <dir|file>` pins the run - the lead's normal use after a wave. One
      or more pinned runs decide the row and nothing else is read;
    * otherwise every evidence dir under the roots that carries status-line
      evidence is judged - flat runs and nested ones
      (`<root>/<group>/<run>`, e.g. statusline-2026-12-06/window-b-run1) - and
      the NEWEST run decides (an old run's FAIL is history, not a verdict on
      today's lane: that is what the 24 rejected layout experiments are). The
      older runs are still listed with their verdicts and their blocking
      stage, so nothing is hidden. "Newest" is commit chronology
      (_run_dir_recency): a fresh checkout flattens every mtime, so file
      times cannot order history. When recency ties exactly (one batch
      commit), an accepted run is kept ahead of a blocked one.

    A run the readout cannot decide (no status-line data path at all) is a
    NO-CLAIM for a pinned run; in discovery mode it simply cannot win against
    a decided run.
    """
    title = 'status line: real clock + temperature rendered'
    pinned = _explicit_run_dirs(extra)
    if pinned:
        cands = pinned
    else:
        cands = _statusline_run_dirs(roots)
        cands.sort(key=_run_dir_recency)
    if not cands:
        return _row('g3', title, NOT_RUN,
                    'no status-line run dir (console + NAC_RT_STATUSBAR* / '
                    'NAC_RT_TIMEGROUP_PROBE markers) under the roots',
                    _evidence(None, 'tools/statusline_acceptance.evaluate_run'),
                    paths={'searched': [rel(p) for p in roots]})
    results = []
    for d in cands:
        res, err = _statusline_readout(d)
        results.append((d, res, err))
    detail = {'pinned': bool(pinned),
              'runs': [{'dir': rel(d), 'accepted': bool((r or {}).get('accepted')),
                        'verdict': (r or {}).get('verdict'), 'error': e,
                        'blocked_by': {k: v.get('blocked_by') for k, v in
                                       ((r or {}).get('labels') or {}).items()}}
                       for d, r, e in results]}
    if pinned:
        decide = results
    else:
        decided = [x for x in results if x[1]]
        if decided:
            # Recency is commit chronology (_run_dir_recency); a tie inside
            # one commit carries no ordering information, so an accepted run
            # is kept ahead of a blocked one instead of letting the file-walk
            # order decide.
            newest = max(_run_dir_recency(d) for d, _, _ in decided)
            tied = [x for x in decided if _run_dir_recency(x[0]) == newest]
            decide = ([x for x in tied if (x[1] or {}).get('accepted')]
                      or tied)[-1:]
        else:
            decide = results[-1:]
    ok = [(d, r) for d, r, _ in decide if r and r.get('accepted')]
    if ok:
        d, r = ok[0]
        console = first_existing(d, ('console.log', 'console.txt',
                                     'statusbar-markers.txt'))
        return _row('g3', title, PASS,
                    'statusline_acceptance ACCEPT for %s in %s'
                    % (', '.join(r.get('labels') or {}), rel(d)),
                    _evidence(console, 'tools/statusline_acceptance.evaluate_run'),
                    paths={'run': rel(d)}, detail=detail)
    if not [x for x in decide if x[1]]:
        d, _, err = decide[0] if decide else (None, None, 'no run')
        return _row('g3', title, NOT_RUN,
                    'statusline readout could not read the run: %s' % err,
                    _evidence(d, 'tools/statusline_acceptance.evaluate_run'),
                    paths={'run': rel(d) if d else None}, detail=detail)
    d, r = [(x[0], x[1]) for x in decide if x[1]][0]
    console = first_existing(d, ('console.log', 'console.txt',
                                 'statusbar-markers.txt'))
    blocked = {k: v.get('blocked_by') for k, v in (r.get('labels') or {}).items()}
    detail['blocked_by'] = blocked
    # Fail-closed by the readout's own words: a label that PAsses its ink stage
    # but fails a data stage is contradicted; a label that never got a
    # meaningful seed cannot be contradicted (nothing was measured).
    contradicted = []
    for label, lab in (r.get('labels') or {}).items():
        stages = lab.get('stages') or {}
        ink = (stages.get('bright_text_pixels') or {}).get('status')
        if ink != 'PASS':
            continue
        for name, st in stages.items():
            if isinstance(st, dict) and st.get('status') == 'FAIL':
                contradicted.append('%s/%s: %s' % (label, name,
                                                   st.get('detail')))
                break
    if contradicted:
        return _row('g3', title, FAIL,
                    'contradicted stage(s): ' + '; '.join(contradicted[:3]),
                    _evidence(console, 'tools/statusline_acceptance.evaluate_run'),
                    paths={'run': rel(d)}, detail=detail)
    return _row('g3', title, NO_CLAIM,
                'statusline_acceptance %s blocked_by=%s (%s)'
                % (r.get('verdict'), blocked, rel(d)),
                _evidence(console, 'tools/statusline_acceptance.evaluate_run'),
                paths={'run': rel(d)}, detail=detail)


def _has_statusline_evidence(d: Path) -> bool:
    """Does this run dir carry the shared-window status-line markers at all?"""
    text = ''
    for name in ('console.log', 'console.txt', 'statusbar-markers.txt'):
        p = d / name
        if p.is_file():
            try:
                text = p.read_text(errors='replace')
            except OSError:
                text = ''
            break
    return 'NAC_RT_STATUSBAR' in text or 'NAC_RT_TIMEGROUP_PROBE' in text


# ---------------------------------------------------------------------------
# criteria: G4 climate
# ---------------------------------------------------------------------------
def _climate_readout(ev: Path):
    try:
        import climate_g4_readout as CG  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return None, 'tools/climate_g4_readout.py not importable'
    try:
        res = CG.readout(Path(ev))
    except (OSError, ValueError) as exc:
        return None, str(exc)
    if isinstance(res, dict) and res.get('error'):
        return None, res['error']
    return res, None


def g4_climate(roots: list[Path], extra: list[Path]) -> Row:
    """G4: climate app owns its service and renders a distinct climate frame."""
    title = 'climate: shipped climate UI from mock sensor data'
    cands = [Path(p) for p in extra if Path(p).is_dir()]
    for root in ([] if cands else roots):
        root = Path(root)
        if not root.is_dir():
            continue
        for d in sorted(root.iterdir()):
            if not d.is_dir():
                continue
            # A run's climate console may sit at the top level (console-*.log,
            # incl. the gzipped copies the fleet commits, or a witness
            # summary.json) or under the per-app log dir the 2026-12-11 RCT
            # lane wrote (app-logs/climate.log).
            has_console = any(d.glob('console-*.log')) or \
                any(d.glob('console-*.log.gz')) or \
                (d / 'app-logs' / 'climate.log').is_file()
            if has_console or (d / 'summary.json').is_file():
                if _looks_climate(d):
                    cands.append(d)
    if not cands:
        return _row('g4', title, NOT_RUN,
                    'no climate evidence dir (console-*.log / summary.json)',
                    _evidence(None, 'tools/climate_g4_readout.readout'),
                    paths={'searched': [rel(p) for p in roots]})
    results = []
    for d in cands:
        res, err = _climate_readout(d)
        results.append((d, res, err))
    detail = {'runs': [{'dir': rel(d),
                        'split': ((r or {}).get('R1_ownership') or {}).get('split'),
                        'owned': ((r or {}).get('R1_ownership') or {}).get('owned'),
                        'error': e} for d, r, e in results]}
    frame_ok = []
    for d, r, _ in results:
        if not r:
            continue
        own = r.get('R1_ownership') or {}
        if own.get('split') != 'owned' or own.get('owned') is not True:
            continue
        ok, why = _climate_frame(d, extra)
        frame_ok.append((d, why, ok))
    good = [x for x in frame_ok if x[2]]
    if good:
        d, why, _ = good[0]
        return _row('g4', title, PASS,
                    'climate service owned by the app and ' + why,
                    _evidence(d / 'summary.json' if (d / 'summary.json').is_file()
                              else d, 'tools/climate_g4_readout.readout'),
                    paths={'run': rel(d)}, detail=dict(detail,
                                                       frame={'ok': True,
                                                              'why': why}))
    if frame_ok:
        d, why, _ = frame_ok[0]
        return _row('g4', title, NO_CLAIM,
                    'service ownership observed but ' + why,
                    _evidence(d / 'summary.json' if (d / 'summary.json').is_file()
                              else d, 'climate_g4_readout + frame rule'),
                    paths={'run': rel(d)},
                    detail=dict(detail, frame={'ok': False, 'why': why}))
    # A run that never reached the climate data service says nothing about G4
    # (it is not evidence of a failure - it is not evidence). -> NOT-RUN.
    informative = [(d, r) for d, r, _ in results
                   if r and (r.get('R1_ownership') or {}).get('split')
                   not in (None, 'no_app_trace', 'unknown')]
    if not informative:
        err = next((e for _, _, e in results if e), None)
        why = ('the climate readout could not read any run (%s)' % err
               if err else
               'no run reached the climate data service '
               '(climate_g4_readout split=no_app_trace)')
        return _row('g4', title, NOT_RUN, why,
                    _evidence(results[0][0] if results else None,
                              'tools/climate_g4_readout.readout'),
                    paths={'run': [rel(d) for d, _, _ in results]},
                    detail=detail)
    d, r = informative[0]
    own = r.get('R1_ownership') or {}
    split = own.get('split')
    if split == 'contradiction':
        return _row('g4', title, FAIL, 'ownership contradiction: '
                    + str(own.get('reason'))[:200],
                    _evidence(d, 'tools/climate_g4_readout.readout'),
                    paths={'run': rel(d)}, detail=detail)
    return _row('g4', title, NO_CLAIM,
                'climate service not owned by the app: split=%s %s'
                % (split, str(own.get('reason') or '')[:160]),
                _evidence(d, 'tools/climate_g4_readout.readout'),
                paths={'run': rel(d)}, detail=detail)


def _looks_climate(d: Path) -> bool:
    def _text(cand: Path) -> str | None:
        if cand.suffix == '.gz':
            try:
                import gzip  # noqa: PLC0415
                with gzip.open(cand, 'rt', errors='replace') as fh:
                    return fh.read()
            except OSError:
                return None
        return read_text(cand)

    text = ''
    for cand in (sorted(d.glob('console-*.log'))
                 + sorted(d.glob('console-*.log.gz'))
                 + sorted((d / 'app-logs').glob('climate*.log')
                          if (d / 'app-logs').is_dir() else [])):
        t = _text(cand)
        if t:
            text += t
            break
    if text:
        return 'CLIMATE' in text.upper() or 'NAC_TILE_CLIMATE' in text
    s = read_json(d / 'summary.json') or {}
    return 'climate' in (s.get('tiles') or [])


def _climate_frame(d: Path, extra) -> tuple[bool, str]:
    """The G4 frame rule (climate_g4_readout.frame_rule) on a witness run."""
    try:
        import climate_g4_readout as CG  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return False, 'climate readout not importable'
    summary = read_json(d / 'summary.json')
    if not isinstance(summary, dict):
        # Not a six_tile summary: the climate_witness lane saves the raw
        # captured frames + the rule's verdict (climate-frame-*.png /
        # frame-rule-*.json); re-derive there. The summary shape below keeps
        # its own rule (a witness run never re-derives from files).
        frame = CG.frame_evidence(d)
        return bool(frame.get('ok')), str(frame.get('reason') or
                                          'no frame evidence')
    detail = (summary.get('detail') or {}).get('climate')
    if not isinstance(detail, dict) or not detail.get('open'):
        return False, 'the climate tile did not open in this run'
    frame = detail.get('frame') or {}
    climate_png = _png_pixels(Path(frame.get('png')) if frame.get('png') else None)
    hmi_png = _png_pixels(first_existing(d, ('00-carousel.png',)))
    ok, why = CG.frame_rule(climate_png, hmi_png)
    return bool(ok), why


def _png_pixels(path: Path | None):
    """Raw RGB of a PNG through the statusline reader (stdlib only)."""
    if path is None or not Path(path).is_file():
        return None
    try:
        import statusline_acceptance as SA  # noqa: PLC0415
        r = SA.read_png(Path(path))
    except Exception:  # noqa: BLE001
        return None
    if getattr(r, 'w', None) != 1920 or getattr(r, 'h', None) != 720:
        return None
    return r.rgb


# ---------------------------------------------------------------------------
# criteria: G5 media (stock writer)
# ---------------------------------------------------------------------------
def _media_stockwriter_console(d: Path) -> Path | None:
    console = first_existing(d, ('console-final-end.log', 'console-final.log',
                                 'console.log', 'runner.log'))
    if console is not None:
        return console
    # The 2026-12-11 MMS opt-in lane wrote its console under a phase name
    # (console-timeout.log). Any console-*.log is admissible; the marker
    # filter in g5_media still decides whether the run says anything.
    snaps = sorted(d.glob('console-*.log'))
    return snaps[0] if snaps else None


def g5_media(roots, extra) -> Row:
    title = 'media: mock library rows through the stock indexer'
    cands = [Path(p) for p in extra if Path(p).is_dir()]
    for root in ([] if cands else roots):
        root = Path(root)
        if not root.is_dir():
            continue
        for d in sorted(root.iterdir()):
            if d.is_dir() and _media_stockwriter_console(d) is not None:
                text = read_text(_media_stockwriter_console(d)) or ''
                if ('NAC_MMS_INDEX' in text or 'NAC_MEDIA_JUKEBOX' in text
                        or 'NAC_CAS_SEED' in text):
                    cands.append(d)
    if not cands:
        return _row('g5', title, NOT_RUN,
                    'no stock-writer media run (NAC_MMS_INDEX / '
                    'NAC_MEDIA_JUKEBOX markers) under the roots',
                    _evidence(None, 'tools/media_stockwriter_readout.classify'),
                    paths={'searched': [rel(p) for p in roots]})
    try:
        import media_stockwriter_readout as MS  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return _row('g5', title, NOT_RUN, 'media_stockwriter_readout not '
                    'importable', _evidence(None, 'media_stockwriter_readout'))
    results = []
    for d in cands:
        console = _media_stockwriter_console(d)
        text = read_text(console) if console else None
        db = first_existing(d, ('mms.db', 'jukebox.db', 'mms-snapshot.db'))
        if db is None:
            snaps = sorted(d.glob('*.db'))
            db = snaps[0] if snaps else None
        try:
            rec = MS.classify(text, db)
        except (OSError, ValueError, TypeError) as exc:
            rec = {'verdict': 'no-claim', 'reason': 'readout raised: %r' % exc}
        results.append((d, rec, console))
    detail = {'runs': [{'dir': rel(d), 'verdict': r.get('verdict'),
                        'reader_effective_path': r.get('reader_effective_path'),
                        'reader_redirect_ambiguous': bool(
                            r.get('reader_redirect_ambiguous')),
                        'reason': r.get('reason') or r.get('next')}
                       for d, r, _ in results]}
    for want in ('rows-written',):
        hit = [(d, r, c) for d, r, c in results
               if r.get('verdict') == want
               and not r.get('reader_redirect_ambiguous')]
        if hit:
            d, r, c = hit[0]
            return _row('g5', title, PASS, r.get('reason') or r.get('next') or want,
                        _evidence(c, 'tools/media_stockwriter_readout.classify'),
                        paths={'run': rel(d)}, detail=detail)
    amb = [(d, r, c) for d, r, c in results
           if r.get('verdict') == 'rows-written'
           and r.get('reader_redirect_ambiguous')]
    if amb:
        d, r, c = amb[0]
        return _row('g5', title, NO_CLAIM,
                    'rows-written: legacy open_done marker omits effective '
                    'path/redirect (redirect_ambiguous=true), so a real '
                    'unredirected jukebox DB open cannot be claimed',
                    _evidence(c, 'tools/media_stockwriter_readout.classify'),
                    paths={'run': rel(d)}, detail=detail)
    # decided-but-not-pass shapes are no-claims; a missing required marker is
    # NOT-RUN (the run did not arm the fixture), per the readout's own words.
    d, r, c = results[0]
    verdict = r.get('verdict')
    if verdict in ('no-claim', 'no-data'):
        return _row('g5', title, NOT_RUN,
                    '%s: %s' % (verdict, str(r.get('reason'))[:200]),
                    _evidence(c, 'tools/media_stockwriter_readout.classify'),
                    paths={'run': rel(d)}, detail=detail)
    return _row('g5', title, NO_CLAIM,
                '%s: %s' % (verdict, str(r.get('reason'))[:200]),
                _evidence(c, 'tools/media_stockwriter_readout.classify'),
                paths={'run': rel(d)}, detail=detail)


# ---------------------------------------------------------------------------
# criteria: G6 Internet, G7 Settings (verdict-file lanes)
# ---------------------------------------------------------------------------
G6_TITLE = 'apps/internet: real Internet panel with a mock connectivity provider'
G7_TITLE = 'settings: navigable shipped settings with mock vehicle data'
G6_FILES = ('internet-verdict.json', 'verdict.json', 'run-verdict.json',
            'summary.json')
G7_FILES = ('settings-verdict.json', 'verdict.json', 'run-verdict.json',
            'summary.json', 'b9.json')
# The Settings B9 lane's native verdict kind (b9.json): kind=settings-b9-verdict
# with a `status` field and a `reasons` list. NO_CLAIM and FAIL map directly;
# a PASS in this schema is never accepted by the aggregator (it carries no
# console-marker proof) - the lane must re-issue its verdict-schema file.
B9_KIND = 'settings-b9-verdict'
# Directory-name fragments that mark a lane's evidence dir. Deliberately narrow:
# a generic `apps`/`settings` substring matches a hundred historical runs, and a
# discovery that guesses wrong is how a verdict file becomes a false NOT-RUN.
LANE_HINTS = {
    'g6': ('internet', 'internet-u1', 'wifi-mock'),
    'g7': ('settings-b9', 'settings-profile', 'settings'),
}


def g_lane_verdict(cid, title, root_globs, gate_keys, markers=(),
                   globs_hint=None, native=None):
    """A lane's own verdict file, mapped to D9 classes by an explicit allowlist.

    `gate_keys` is (file_kind, keys): the file must be a JSON object carrying
    every key, and its `verdict` must be one of PASS/FAIL/NO_CLAIM/NOT-RUN (the
    lane's own schema). Anything else is NOT-RUN - a file this tool does not
    understand is never a pass. `markers` are console markers that must also be
    present in the cited console file for a PASS.
    `native` (when set) is a lane's native verdict `kind`; a file carrying it
    is read on its own schema (status/reasons) and owns its run directory, so
    a generic same-dir file cannot outvote it. A schema-mismatched file is
    never allowed to mask a verdict the tool did understand.
    """
    kind, keys = gate_keys
    found = []
    explicit = [Path(p) for p in root_globs if Path(p).is_absolute()]
    for pattern in ([] if explicit else root_globs):
        base, name = os.path.split(pattern)
        for root in _CURRENT_ROOTS:
            d = Path(root) / base if base else Path(root)
            p = d / name
            if p.is_file():
                found.append(p)
    # An explicit path is either a verdict FILE or the run DIR holding one.
    for p in explicit:
        if p.is_file():
            found.append(p)
        elif p.is_dir():
            found.extend(p / name for name in G6_FILES + G7_FILES
                         if (p / name).is_file())
    if not found:
        return _row(cid, title, NOT_RUN,
                    'no %s verdict file found; expected at %s'
                    % (kind, globs_hint or ', '.join(root_globs) or 'n/a'),
                    _evidence(None, '%s verdict file (none found)' % kind),
                    paths={'searched': [globs_hint or ', '.join(root_globs)]})
    decisions = []
    native_hits = set()
    # Files the schema gate rejected (unreadable, keys absent, verdict word
    # unknown). They stay visible in detail but must never outvote a verdict
    # file the gate understood: G6_FILES/G7_FILES also match a witness's bare
    # summary.json, and in discovery mode that NOT-RUN would otherwise beat a
    # valid same-dir verdict file (worst-verdict-wins).
    rejected = set()
    for p in found:
        data = read_json(p)
        if not isinstance(data, dict):
            rejected.add(p)
            decisions.append((p, NOT_RUN, 'unreadable/invalid JSON'))
            continue
        if native and data.get('kind') == native:
            native_hits.add(p)
            raw = str(data.get('status') or '').strip().upper().replace('_', '-')
            if raw not in ('PASS', 'FAIL', 'NO-CLAIM', 'NOT-RUN'):
                rejected.add(p)
                decisions.append((p, NOT_RUN, 'status %r is not PASS/FAIL/'
                                  'NO-CLAIM/NOT-RUN' % data.get('status')))
            elif raw == 'PASS':
                decisions.append((p, NO_CLAIM,
                                  '%s says PASS: never accepted by this '
                                  'aggregator (no console-marker proof); '
                                  're-issue the %s verdict schema'
                                  % (native, kind)))
            else:
                reasons = data.get('reasons', [])
                if not isinstance(reasons, list) or not all(isinstance(r, str)
                                                            for r in reasons):
                    rejected.add(p)
                    decisions.append((p, NOT_RUN, 'malformed native reasons'))
                    continue
                decisions.append((p, raw, '; '.join(reasons) or raw))
            continue
        missing = [k for k in keys if k not in data]
        if missing:
            rejected.add(p)
            decisions.append((p, NOT_RUN, 'key(s) absent: %s' % ', '.join(missing)))
            continue
        raw = str(data.get('verdict') or '').strip().upper().replace('_', '-')
        if raw not in ('PASS', 'FAIL', 'NO-CLAIM', 'NOT-RUN'):
            rejected.add(p)
            decisions.append((p, NOT_RUN, 'verdict %r is not PASS/FAIL/'
                              'NO-CLAIM/NOT-RUN' % data.get('verdict')))
            continue
        if raw == 'PASS' and markers:
            console = data.get('console')
            text = read_text(Path(console)) if console else ''
            if console and text is None:
                decisions.append((p, NOT_RUN, 'cited console missing'))
                continue
            text = text or ''
            absent = [m for m in markers if m not in text]
            if not console:
                decisions.append((p, NOT_RUN, 'PASS without a cited console file'))
                continue
            if absent:
                decisions.append((p, NOT_RUN, 'PASS but console lacks %s'
                                  % ', '.join(absent)))
                continue
        decisions.append((p, raw, str(data.get('reason') or raw)))
    # A run directory's native verdict file owns that directory: generic
    # same-dir candidates (e.g. a witness summary.json) do not outvote it.
    if native_hits:
        dirs = {p.parent for p in native_hits}
        decisions = [d for d in decisions
                     if d[0] in native_hits or d[0].parent not in dirs]
    order = {PASS: 0, FAIL: 3, NO_CLAIM: 1, NOT_RUN: 2}
    # A file the schema gate rejected is not evidence of record: when at least
    # one candidate was understood, it decides (worst verdict still wins among
    # understood files). Only when nothing is understood does NOT-RUN stand.
    # Native lanes keep their own rule (any understood non-NOT-RUN verdict);
    # without `native`, every schema-rejected file is dropped from the pool so
    # a bare witness summary.json sharing the run dir cannot mask the lane's
    # own verdict file.
    if native:
        pool = [d for d in decisions if d[1] != NOT_RUN] or decisions
    else:
        pool = [d for d in decisions if d[0] not in rejected] or decisions
    pool.sort(key=lambda x: order[x[1]], reverse=True)
    p, verdict, reason = pool[0]
    return _row(cid, title, verdict, reason,
                _evidence(p, '%s verdict file' % kind),
                paths={'verdict': [rel(d) for d, _, _ in decisions]},
                detail={'files': [{'path': rel(dd), 'verdict': v, 'why': why}
                                  for dd, v, why in decisions]})


_CURRENT_ROOTS: list[Path] = []


# ---------------------------------------------------------------------------
# cross-cutting rows (not in the default D9 scope, reported when --require all)
# ---------------------------------------------------------------------------
def g8_audit(roots) -> Row:
    """G8: no host-drawn UI page in the witness evidence.

    Every witness summary records `drawn_page` (the payload menu / WHD shell
    stand-ins). Any summary with it true is a G8 violation in that run.
    """
    title = 'G8: zero host-drawn UI pages in the evidence'
    dirs = _witness_dirs(_CURRENT_ROOTS)
    bad = []
    seen = 0
    for d in dirs:
        s = _six_tile_summary(d)
        if s is None:
            continue
        seen += 1
        if s.get('drawn_page'):
            bad.append(rel(d / 'summary.json'))
    if not seen:
        return _row('g8', title, NOT_RUN, 'no witness summary to audit',
                    _evidence(None, 'six_tile_witness summary.json drawn_page'),
                    required=False)
    if bad:
        return _row('g8', title, FAIL, 'drawn page marker in: ' + ', '.join(bad),
                    _evidence(Path(bad[0]), 'six_tile_witness summary.json'),
                    required=False)
    return _row('g8', title, PASS,
                '%d witness summaries carry no drawn-page marker' % seen,
                _evidence(Path(rel(dirs[0])), 'six_tile_witness summary.json'),
                required=False)


def g2_tile(tile: str, roots) -> Row:
    """One tile on its own (the per-tile packages: nav, media, phone, ...)."""
    title = '%s tile: real app screen + return to HOME' % tile
    dirs = _witness_dirs(_CURRENT_ROOTS)
    latest = None
    for d in dirs:
        s = _six_tile_summary(d)
        if s is None or tile not in (s.get('tiles') or []):
            continue
        latest = (d, s)
    if latest is None:
        return _row('g2:%s' % tile, title, NOT_RUN,
                    'no witness run carried the %s tile' % tile,
                    _evidence(None, 'six_tile_witness summary.json %s' % tile),
                    required=False)
    d, s = latest
    rec = tile_verdict(tile, d, s)
    return _row('g2:%s' % tile, title, verdict_for_tile(rec),
                _first_reason({tile: rec}, [tile]),
                _evidence(d / 'summary.json',
                          'six_tile_witness %s + home_witness' % tile),
                paths={'run': rel(d)}, required=False,
                detail={'summary': rel(d / 'summary.json'), 'tiles': {tile: rec}})


def p2_swl(roots, pair) -> Row:
    """P2: the stock SWL verifier was driven and its ladder produced a row."""
    title = 'P2: stock SWL verifier driven, ACCEPT row from the ladder'
    cands = list(_pair_paths(pair, 'p2'))
    for root in _CURRENT_ROOTS:
        root = Path(root)
        if not root.is_dir():
            continue
        for d in sorted(root.iterdir()):
            if not d.is_dir():
                continue
            for name in ('console-final-end.log', 'console-final.log',
                         'console.log', 'swl-console.log', 'runner.log'):
                p = d / name
                if p.is_file() and 'NAC_SWL_' in (read_text(p) or ''):
                    cands.append(p)
                    break
    if not cands:
        return _row('p2', title, NOT_RUN,
                    'no SWL verifier console (NAC_SWL_* markers) under the roots',
                    _evidence(None, 'tools/swl_validate_readout.readout'),
                    required=False)
    try:
        import swl_validate_readout as SW  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return _row('p2', title, NOT_RUN, 'swl_validate_readout not importable',
                    _evidence(cands[0], 'swl_validate_readout'), required=False)
    results = []
    for p in cands:
        try:
            res = SW.readout(p)
        except (OSError, ValueError) as exc:
            results.append((p, None, str(exc)))
            continue
        results.append((p, res, None))
    detail = {'runs': [{'console': rel(p),
                        'class': ((r or {}).get('verdict') or {}).get('class'),
                        'id': ((r or {}).get('verdict') or {}).get('id'),
                        'first_marker': (r or {}).get('first_marker'),
                        'accept': SW.accept_line(r) if r else None,
                        'error': e} for p, r, e in results]}
    accepted = [(p, r) for p, r, _ in results if r and r.get('verdict', {})
                .get('class') == 'answered']
    if accepted:
        p, r = accepted[0]
        return _row('p2', title, PASS, SW.accept_line(r),
                    _evidence(p, 'tools/swl_validate_readout.readout'),
                    required=False, detail=detail)
    p, r, _ = results[0]
    if r is None:
        return _row('p2', title, NOT_RUN, 'SWL readout could not read the console',
                    _evidence(p, 'swl_validate_readout'), required=False,
                    detail=detail)
    return _row('p2', title, NO_CLAIM, SW.accept_line(r),
                _evidence(p, 'tools/swl_validate_readout'), required=False,
                detail=detail)


def ext_temp_row(roots, pair) -> Row:
    """The status mock-temperature value path (the G3 honesty limit)."""
    title = 'status: mock sensor value reaches the rendered temperature'
    cands = [p for p in _pair_dirs(pair, 'exttemp') if p.is_dir()]
    for root in _CURRENT_ROOTS:
        root = Path(root)
        if not root.is_dir():
            continue
        for d in sorted(root.iterdir()):
            if d.is_dir() and _has_statusline_evidence(d) and (
                    first_existing(d, ('console-final-end.log', 'console.log'))
                    is not None):
                text = read_text(first_existing(d, ('console-final-end.log',
                                                    'console.log'))) or ''
                if 'NAC_EXT_TEMP_AVAIL_SEED' in text or \
                        'NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED' in text:
                    cands.append(d)
    if not cands:
        return _row('exttemp', title, NOT_RUN,
                    'no ext-temp run (NAC_EXT_TEMP_AVAIL_SEED / '
                    'NAC_MOCK_VEHICLE_SENSOR_RENAME_ARMED) under the roots',
                    _evidence(None, 'tools/exttemp_run_diagnosis.analyse'),
                    required=False)
    try:
        import exttemp_run_diagnosis as ED  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return _row('exttemp', title, NOT_RUN,
                    'exttemp_run_diagnosis not importable',
                    _evidence(cands[0], 'exttemp_run_diagnosis'), required=False)
    results = []
    for d in cands:
        try:
            console = ED.find_console(Path(d))
            rec = ED.analyse(ED.read_lines(console), knob_requested=True)
            results.append((d, rec, console, None))
        except SystemExit as exc:
            results.append((d, None, None, str(exc)))
        except (OSError, ValueError) as exc:
            results.append((d, None, None, str(exc)))
    detail = {'runs': [{'dir': rel(d), 'verdict': (r or {}).get('verdict'),
                        'error': e} for d, r, _, e in results]}
    if any((r or {}).get('verdict') == 'ra_confirmed' for _, r, _, _ in results):
        d, r, c, _ = next(x for x in results if (x[1] or {}).get('verdict')
                          == 'ra_confirmed')
        return _row('exttemp', title, PASS,
                    'sensor plane renamed after master start and id 405 registered',
                    _evidence(c, 'exttemp_run_diagnosis.analyse'),
                    required=False, detail=detail)
    d, r, c, e = results[0]
    return _row('exttemp', title, NO_CLAIM,
                '%s' % ((r or {}).get('verdict') or e or 'undecided'),
                _evidence(c or d, 'exttemp_run_diagnosis.analyse'),
                required=False, detail=detail)


def _media_open_claim_moment(result: dict, mot) -> str | None:
    """Return the moment named by a supported result, if it is consistent."""
    verdict_moments = {f'open-at-{moment}': moment for moment in mot.MOMENTS}
    verdict = result.get('verdict')
    if not isinstance(verdict, str):
        return None
    if verdict in verdict_moments:
        moment = verdict_moments[verdict]
        return moment if result.get('first_moment') == moment else None
    if verdict in mot.MOMENTS:
        moment = verdict
        return (moment if result.get('first_moment') in (None, moment)
                else None)
    if verdict == 'reached':
        moment = result.get('first_moment')
        return moment if moment in mot.MOMENTS else None
    return None


def _media_open_moment_status(result: dict, moment: str | None, mot) -> dict:
    """Validate a claimed moment using the producer's parsed observations.

    `media_open_trigger` owns the log grammar and success predicate. The
    aggregator requires an unambiguous new-format completion (well-formed
    effective path matching jukebox.db and redirect=0) for acceptance, keeps
    legacy ambiguous markers visible as NO_CLAIM diagnostics, and rejects
    redirected or partial/malformed suffixes.
    """
    target = mot.DEFAULT_MMS_DIR.rstrip('/') + '/jukebox.db'
    redirected = bool(result.get('redirected_opens'))
    malformed = bool(result.get('malformed_opens'))
    base = {'success': False, 'ambiguous': False, 'redirected': redirected,
            'malformed': malformed, 'effective_path': None}
    if (result.get('first_redirect') is True
            or (result.get('first_effective_path') is not None
                and result.get('first_effective_path') != target)):
        return {**base, 'redirected': True,
                'effective_path': result.get('first_effective_path')}
    if not moment:
        return base

    observations = result.get('observations')
    if not isinstance(observations, dict):
        return base
    events = observations.get(moment)
    if not isinstance(events, list):
        return base

    verified_eff = None
    ambiguous_hit = False
    for event in events:
        if not isinstance(event, dict) or event.get('source') != 'cas_seed':
            continue
        if event.get('kind') == 'open_done':
            done = event
        elif event.get('kind') == 'open_req':
            done = event.get('done')
        else:
            continue
        if not (isinstance(done, dict) and done.get('source') == 'cas_seed'
                and done.get('kind') == 'open_done'):
            continue
        if done.get('malformed_suffix'):
            malformed = True
            continue
        eff = done.get('effective_path')
        if done.get('redirect') is True or (eff is not None and eff != target):
            redirected = True
            continue
        line = done.get('line')
        if not isinstance(line, str):
            continue
        seed_db = done.get('seed_db')
        parsed = mot.parse_open_done_line(
            line, seed_db=seed_db if isinstance(seed_db, str) else None)
        if not parsed:
            continue
        if mot._is_malformed_open(parsed, mot.DEFAULT_MMS_DIR):
            malformed = True
        elif mot._is_redirected_open(parsed, mot.DEFAULT_MMS_DIR):
            redirected = True
        elif mot._successful_open(parsed, mot.DEFAULT_MMS_DIR,
                                  allow_ambiguous=False):
            verified_eff = parsed['effective_path']
        elif mot._successful_open(parsed, mot.DEFAULT_MMS_DIR,
                                  allow_ambiguous=True):
            ambiguous_hit = True

    if verified_eff is not None:
        return {'success': True, 'ambiguous': False, 'redirected': redirected,
                'malformed': malformed, 'effective_path': verified_eff}
    return {'success': False, 'ambiguous': ambiguous_hit,
            'redirected': redirected, 'malformed': malformed,
            'effective_path': None}


def media_open_trigger_row(roots, pair) -> Row:
    """The media CAS open-trigger discriminator (G5's static-vs-runtime split)."""
    title = 'media: shipped reader opens the mock library DB'
    cands = [p for p in _pair_dirs(pair, 'media_open') if p.is_dir()]
    for root in _CURRENT_ROOTS:
        root = Path(root)
        if not root.is_dir():
            continue
        for d in sorted(root.iterdir()):
            if d.is_dir():
                for f in sorted(d.glob('media-open-trigger.json')):
                    cands.append(f.parent)
    cands = [d for d in dict.fromkeys(cands) if
             first_existing(d, ('media-open-trigger.json', 'console-final.log',
                                'console-final-end.log')) is not None]
    if not cands:
        return _row('media_open', title, NOT_RUN,
                    'no media open-trigger run under the roots',
                    _evidence(None, 'tools/media_open_trigger.classify_moments'),
                    required=False)
    try:
        import media_open_trigger as MOT  # noqa: PLC0415
    except Exception:  # noqa: BLE001
        return _row('media_open', title, NOT_RUN,
                    'media_open_trigger not importable',
                    _evidence(cands[0], 'media_open_trigger'), required=False)
    results = []
    for d in cands:
        saved = read_json(d / 'media-open-trigger.json')
        if isinstance(saved, dict) and saved.get('verdict'):
            results.append((d, saved, d / 'media-open-trigger.json'))
            continue
        con = first_existing(d, ('console-final.log', 'console-final-end.log'))
        text = read_text(con) if con else ''
        if text is None:
            results.append((d, None, None))
            continue
        # A saved discriminator file is the run's own record; without one the
        # three moments cannot be reconstructed from a cumulative console, so
        # the run is a no-claim by construction (never guessed).
        results.append((d, {'verdict': 'unrecorded',
                            'reason': 'no media-open-trigger.json: the three '
                                      'moment samples are not in the console'},
                        con))
    checked = []
    for d, r, p in results:
        moment = _media_open_claim_moment(r, MOT) if isinstance(r, dict) else None
        status = (_media_open_moment_status(r, moment, MOT)
                  if isinstance(r, dict)
                  else {'success': False, 'ambiguous': False,
                        'redirected': False, 'malformed': False,
                        'effective_path': None})
        checked.append((d, r, p, moment, status))
    detail = {'runs': [{'dir': rel(d), 'verdict': (r or {}).get('verdict'),
                        'successful_open_moment': (moment if st['success']
                                                   else None),
                        'observed_open_moment': (
                            moment if (st['success'] or st['ambiguous'])
                            else None),
                        'effective_path': st['effective_path'],
                        'redirect_ambiguous': st['ambiguous'],
                        'redirected': st['redirected'],
                        'malformed': st['malformed'],
                        'reason': (r or {}).get('reason') or (r or {}).get('next')}
                       for d, r, _, moment, st in checked]}
    for d, r, p, moment, st in checked:
        if st['success'] and not st['ambiguous']:
            return _row('media_open', title, PASS,
                        'shipped reader completed a successful jukebox DB open '
                        'at moment=%s (effective=%s, redirect=0)'
                        % (moment, st['effective_path']),
                        _evidence(p, 'media_open_trigger'), required=False,
                        detail=detail)
    for d, r, p, moment, st in checked:
        if st['ambiguous']:
            return _row('media_open', title, NO_CLAIM,
                        'verdict=%s; legacy open_done marker at moment=%s '
                        'omits effective path/redirect '
                        '(redirect_ambiguous=true), so a real unredirected '
                        'jukebox DB open cannot be claimed'
                        % ((r or {}).get('verdict'), moment),
                        _evidence(p, 'media_open_trigger'), required=False,
                        detail=detail)
    d, r, p, _, st = checked[0]
    if any(x[4]['redirected'] for x in checked):
        return _row('media_open', title, NO_CLAIM,
                    'verdict=%s; CAS open was redirected and cannot prove a '
                    'real jukebox DB open' % (r or {}).get('verdict'),
                    _evidence(p, 'media_open_trigger'), required=False,
                    detail=detail)
    if any(x[4]['malformed'] for x in checked):
        return _row('media_open', title, NO_CLAIM,
                    'verdict=%s; open_done marker has a partial or malformed '
                    'effective/redirect suffix and cannot prove a real '
                    'jukebox DB open' % (r or {}).get('verdict'),
                    _evidence(p, 'media_open_trigger'), required=False,
                    detail=detail)
    return _row('media_open', title, NO_CLAIM,
                'verdict=%s; no successful jukebox completion was verified '
                'in the claimed moment' % (r or {}).get('verdict'),
                _evidence(p, 'media_open_trigger'), required=False, detail=detail)


def d10_snapshot(roots) -> Row:
    """D10: snapshot-only lane, no firmware/NAND/eMMC/SWL bytes written."""
    title = 'D10: snapshot=on lane, rootfs sha256 unchanged'
    hits = []
    for root in _CURRENT_ROOTS:
        root = Path(root)
        if not root.is_dir():
            continue
        # Two on-disk namings: the bench's rootfs-sha256-before.txt and the
        # per-run rootfs-before.txt the 2026-12-11/12 waves wrote. Both carry
        # "<sha256>  <path>"; the hash token is what is compared, never the
        # path (which names the host image and may legitimately differ).
        for before_name, after_name in (('rootfs-sha256-before.txt',
                                         'rootfs-sha256-after.txt'),
                                        ('rootfs-before.txt',
                                         'rootfs-after.txt')):
            for before in sorted(root.rglob(before_name)):
                after = before.with_name(after_name)
                hit = {'before': rel(before),
                       'after': rel(after) if after.is_file() else None,
                       'same': None}
                if after.is_file():
                    hit['same'] = _hash_token(read_text(before)) == \
                        _hash_token(read_text(after))
                hits.append(hit)
    if not hits:
        return _row('d10', title, NOT_RUN,
                    'no rootfs-sha256 before/after pair in the roots',
                    _evidence(None, 'rootfs-sha256-before/after.txt'),
                    required=False, detail={'pairs': []})
    if any(h['same'] is False for h in hits):
        bad = [h['before'] for h in hits if h['same'] is False]
        return _row('d10', title, FAIL,
                    'rootfs sha256 CHANGED in: ' + ', '.join(bad),
                    _evidence(Root_abs(bad[0]), 'rootfs-sha256 before/after'),
                    required=False, detail={'pairs': hits})
    if not all(h['same'] is True for h in hits):
        # a "before" without its "after" proves nothing: fail closed
        missing = [h['before'] for h in hits if h['same'] is not True]
        return _row('d10', title, NO_CLAIM,
                    'before/after pair incomplete (no after file): '
                    + ', '.join(missing),
                    _evidence(Root_abs(missing[0]), 'rootfs-sha256 before/after'),
                    required=False, detail={'pairs': hits})
    return _row('d10', title, PASS,
                '%d runs show an unchanged rootfs sha256' % len(hits),
                _evidence(Root_abs(hits[0]['before']), 'rootfs-sha256 before/after'),
                required=False, detail={'pairs': hits})


def _hash_token(text: str | None) -> str | None:
    """The first whitespace token of a sha256sum line (the hash itself)."""
    if not text:
        return None
    token = text.split()
    return token[0] if token else None


def Root_abs(relpath):
    p = Path(relpath)
    return p if p.is_absolute() else ROOT / p


def nav_row(roots, pair) -> Row:
    """Navigation reported separately: engine + guidance screen.

    Even a witness tile verdict is only half: `nav_acceptance_verdict` (the
    engine's own provider/NDS markers, computed by six_tile_witness) must also
    say `proved` before the map/guidance claim holds.
    """
    title = 'navigation: real map/guidance screen (engine + HOME)'
    global _CURRENT_ROOTS
    _CURRENT_ROOTS = list(roots)
    dirs = _witness_dirs(_CURRENT_ROOTS) + _pair_dirs(pair, 'nav')
    latest = None
    for d in dirs:
        s = _six_tile_summary(d)
        if s is None or 'nav' not in (s.get('tiles') or []):
            continue
        latest = (d, s)
    if latest is None:
        return _row('nav', title, NOT_RUN, 'no witness run carried the nav tile',
                    _evidence(None, 'six_tile_witness summary.json nav'),
                    required=False)
    d, s = latest
    rec = tile_verdict('nav', d, s)
    na = s.get('nav_acceptance') or {}
    detail = {'summary': rel(d / 'summary.json'), 'nav_acceptance': na,
              'tiles': {'nav': rec}}
    tile_v = verdict_for_tile(rec)
    if tile_v == FAIL:
        return _row('nav', title, FAIL, _first_reason({'nav': rec}, ['nav']),
                    _evidence(d / 'summary.json', 'six_tile_witness nav'),
                    required=False, detail=detail)
    if tile_v == PASS and na.get('result') == 'proved':
        return _row('nav', title, PASS,
                    'tile open + HOME and the engine reached its NDS diagnostics',
                    _evidence(d / 'summary.json', 'six_tile_witness nav + '
                              'nav_acceptance_verdict'), required=False,
                    detail=detail)
    why = _first_reason({'nav': rec}, ['nav'])
    if na.get('result') != 'proved':
        why = 'nav_acceptance=%s (%s); %s' % (
            na.get('result') or 'absent', na.get('reason') or 'no record', why)
    return _row('nav', title, NO_CLAIM, why,
                _evidence(d / 'summary.json', 'six_tile_witness nav + '
                          'nav_acceptance_verdict'), required=False, detail=detail)


# ---------------------------------------------------------------------------
# planning (evidence discovery) + orchestration
# ---------------------------------------------------------------------------

@dataclass
class Plan:
    roots: list[Path]
    pair: dict[str, list[Path]]


def _resolve_roots(root_args) -> tuple[list[Path], dict[str, list[Path]], list[str]]:
    """Expand --root/--pair into roots and per-criterion explicit paths."""
    roots: list[Path] = []
    pair: dict[str, list[Path]] = {}
    notes: list[str] = []
    for raw in root_args or DEFAULT_ROOTS:
        p = Path(raw).expanduser()
        if not p.is_absolute():
            p = ROOT / p
        if not p.exists():
            notes.append('root does not exist: %s' % raw)
            continue
        roots.append(p)
    for item in _PAIRS:
        key, _, val = item.partition('=')
        if not _:
            notes.append('ignored --pair %r (expected KEY=PATH)' % item)
            continue
        p = Path(val).expanduser()
        if not p.is_absolute():
            p = ROOT / p
        pair.setdefault(key.strip().lower(), []).append(p)
    return roots, pair, notes


_PAIRS: list[str] = []


def _pair_paths(pair, key) -> list[Path]:
    return list(pair.get(key) or [])


def _pair_dirs(pair, key) -> list[Path]:
    out = []
    for p in _pair_paths(pair, key):
        if p.is_dir():
            out.append(p)
        elif p.is_file():
            out.append(p.parent)
    return out


def build_rows(roots, pair, require=None, budget=BOOT_STAGE1_BUDGET) -> list[Row]:
    global _CURRENT_ROOTS, _EVIDENCE_ROOTS
    _CURRENT_ROOTS = list(roots)
    _EVIDENCE_ROOTS[:] = [Path(r).resolve() for r in roots
                          if str(r).endswith('evidence') or True]
    want = set(require or ('g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7'))
    rows: list[Row] = []
    if 'g1' in want:
        bench = []
        for p in _pair_paths(pair, 'g1'):
            if p.is_dir():
                bench.extend(sorted(p.glob('*.json')))
            elif p.is_file():
                bench.append(p)
        rows.append(g1_from_roots(roots, bench))
    if 'g2' in want:
        # An explicit --g2 dir pins the journey: looking at other runs too
        # would let a historical six-tile run outvote the one being judged.
        dirs = (_pair_dirs(pair, 'g2') if _pair_dirs(pair, 'g2')
                else _witness_dirs(roots))
        rows.append(g2_tiles(dirs))
    if 'g3' in want:
        rows.append(g3_statusline(roots, _pair_dirs(pair, 'g3')))
    if 'g4' in want:
        rows.append(g4_climate(roots, _pair_dirs(pair, 'g4')))
    if 'g5' in want:
        rows.append(g5_media(roots, _pair_dirs(pair, 'g5')))
    if 'g6' in want:
        rows.append(g_lane_verdict(
            'g6', G6_TITLE,
            _lane_globs(roots, pair, 'g6', G6_FILES, LANE_HINTS['g6']),
            ('internet', ('verdict', 'evidence', 'console')),
            markers=('InternetHMIMain', 'NAC_TILE_APP_LAUNCH tile=apps',
                     'InternetDataService'),
            globs_hint='<root>/<dir matching internet|internet-u1|wifi-mock>/'
                       'verdict.json (schema: verdict,evidence,console)'))
    if 'g7' in want:
        rows.append(g_lane_verdict(
            'g7', G7_TITLE,
            _lane_globs(roots, pair, 'g7', G7_FILES, LANE_HINTS['g7']),
            ('settings', ('verdict', 'evidence', 'console')),
            markers=('NAC_TILE_APP_LAUNCH tile=settings',),
            native=B9_KIND,
            globs_hint='<root>/<dir matching settings|settings-b9|settings-profile>'
                       '/b9.json (schema: settings-b9-verdict) or '
                       '/verdict.json (schema: verdict,evidence,console)'))
    if 'g8' in want:
        rows.append(g8_audit(roots))
    if 'd10' in want:
        rows.append(d10_snapshot(roots))
    if 'nav' in want:
        rows.append(nav_row(roots, pair))
    for tile in EXTRA_TILES:
        if tile in want:
            rows.append(g2_tile(tile, roots))
    if 'p2' in want:
        rows.append(p2_swl(roots, pair))
    if 'exttemp' in want:
        rows.append(ext_temp_row(roots, pair))
    if 'media_open' in want:
        rows.append(media_open_trigger_row(roots, pair))
    return rows


# The per-tile sub-rows a lane package can demand on its own (each is already
# covered inside G2, so they are extras that change nothing in D9 scope).
EXTRA_TILES = ('nav', 'media', 'phone', 'settings', 'drive', 'apps')
CRITERIA = ('g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7', 'g8', 'd10', 'nav',
            'p2', 'exttemp', 'media_open') + tuple('g2:%s' % t for t in EXTRA_TILES)


def _lane_globs(roots, pair, key, filenames, name_hints) -> list[str]:
    """Candidate verdict files for a lane: explicit --pair first, then roots."""
    out = list(str(p) for p in _pair_paths(pair, key) if p.is_file())
    for p in _pair_dirs(pair, key):
        for name in filenames:
            if (p / name).is_file():
                out.append(str(p / name))
    seen_dirs = set()
    for root in roots:
        root = Path(root)
        if not root.is_dir():
            continue
        for d in sorted(root.iterdir()):
            if not d.is_dir() or not any(h in d.name for h in name_hints):
                continue
            for name in filenames:
                found = d / name
                if found.is_file() and str(found) not in seen_dirs:
                    seen_dirs.add(str(found))
                    out.append(str(found))
    # de-dupe, keep order
    seen, uniq = set(), []
    for item in out:
        if item not in seen:
            seen.add(item)
            uniq.append(item)
    return uniq


def _support_modules() -> dict:
    """The classifier modules the report's verdicts were computed with."""
    out = {}
    for name in ('six_tile_witness.py', 'home_witness.py',
                 'statusline_acceptance.py', 'climate_g4_readout.py',
                 'media_stockwriter_readout.py', 'bench_boot.py',
                 'acceptance_aggregate.py'):
        out[name] = sha256_file(ROOT / 'tools' / name)
    return out


def build_report(rows, roots, *, max_age_days=DEFAULT_MAX_AGE_DAYS,
                 pair_notes=None) -> dict:
    rows = list(rows)
    required = [r for r in rows if r.required]
    verdicts = [r.verdict for r in required]
    counts = {v: verdicts.count(v) for v in VERDICTS}
    all_rows = [r.as_dict() for r in rows]
    staleness = _staleness(rows, max_age_days)
    stale_fail = [s for s in staleness if s.get('stale')]
    if stale_fail:
        # --max-age-days is an explicit re-run policy: a PASS older than the
        # window stops being a PASS for THIS report (the evidence stays, and
        # the row keeps its evidence block, but the verdict becomes FAIL).
        for r in required:
            if any(s['id'] == r.id for s in stale_fail):
                r.detail.setdefault('stale', []).append(
                    'evidence older than --max-age-days=%g' % max_age_days)
                r.reason = 'STALE: ' + r.reason
                r.verdict = FAIL
        counts = {v: [r.verdict for r in required].count(v) for v in VERDICTS}
    if counts[FAIL]:
        overall = FAIL
    elif counts[NO_CLAIM] or counts[NOT_RUN]:
        # A mixture is still "expected, not shown": overall NO-CLAIM, and the
        # NOT-RUN rows are named individually in the table/JSON.
        overall = NO_CLAIM
    else:
        overall = PASS
    unknown = [r.id for r in required if r.verdict not in VERDICTS]
    if unknown:
        overall = FAIL
    exit_code = {'PASS': 0, 'FAIL': 1, 'NO-CLAIM': 3, 'NOT-RUN': 3}[overall]
    head = evidence_commit(ROOT)
    return {
        'schema': SCHEMA,
        'tool': TOOL,
        'generated_at': now_iso(),
        'overall': overall,
        'exit_code': exit_code,
        'counts': counts,
        'summary': row_lines_summary(verdicts),
        'criteria': all_rows,
        'required': [r.id for r in required],
        'not_required': [r.id for r in rows if not r.required],
        'staleness': staleness,
        'stale': stale_fail,
        'evidence_roots': [_root_label(p) for p in roots],
        'head': {'commit': head.get('commit'), 'branch': head.get('branch')},
        'support_modules_sha256': _support_modules(),
        'honesty': {'vehicle_tested': False, 'installable': False,
                    'installability_verified': False,
                    'qemu_runs': 0,
                    'note': 'offline aggregator: reads evidence, starts nothing'},
        'notes': list(pair_notes or []),
    }


def _root_label(root: Path) -> str:
    """A root's name as the operator typed it: the last two path components
    (`fleet-media-run/evidence`), which is unambiguous across worktrees."""
    return '/'.join(Path(root).resolve().parts[-2:])


def _staleness(rows, max_age_days) -> list[dict]:
    out = []
    for r in rows:
        ev = r.evidence or {}
        if r.verdict != PASS or not ev.get('path'):
            continue
        item = {
            'id': r.id,
            'path': ev.get('path'),
            'sha256': ev.get('sha256'),
            'age_days': ev.get('age_days'),
            'evidence_commit': ev.get('evidence_commit'),
            'branch': ev.get('branch'),
            'tracked': ev.get('tracked'),
            'stale': False,
            'why': [],
        }
        if ev.get('evidence_commit') is None:
            item['why'].append('evidence is not committed: no commit id to pin '
                               'it (commit it, then re-run the aggregator '
                               'with --verify-only)')
        if ev.get('tracked') is False:
            item['why'].append('evidence file is untracked in git')
        if (max_age_days and ev.get('age_days') is not None
                and ev['age_days'] > max_age_days):
            item['why'].append('older than --max-age-days=%g' % max_age_days)
            item['stale'] = True
        out.append(item)
    return out


def verify_pass_rows(report: dict) -> list[dict]:
    """Re-read every PASS row's cited evidence. Returns failing checks."""
    bad = []
    for row in report.get('criteria') or []:
        if row.get('verdict') != PASS:
            continue
        ev = row.get('evidence') or {}
        path = ev.get('path')
        if not path:
            bad.append({'id': row.get('id'), 'why': 'PASS without an evidence path'})
            continue
        ok, why = _reverify_one(ev)
        if not ok:
            bad.append({'id': row.get('id'), 'path': path, 'why': why})
    return bad


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------

def render_table(report: dict) -> str:
    lines = []
    lines.append('D9 ACCEPTANCE REPORT  overall=%s  (%s)'
                 % (report.get('overall'), report.get('summary')))
    lines.append('generated=%s  head=%s(%s)  vehicle_tested=%s installable=%s'
                 % (report.get('generated_at'),
                    (report.get('head') or {}).get('commit'),
                    (report.get('head') or {}).get('branch'),
                    report['honesty']['vehicle_tested'],
                    report['honesty']['installable']))
    lines.append('')
    lines.append('%-5s %-7s %-9s %s' % ('ID', 'SCOPE', 'VERDICT', 'CRITERION / REASON'))
    lines.append('-' * 100)
    for row in report.get('criteria') or []:
        scope = 'in' if row.get('required') else 'extra'
        lines.append('%-5s %-7s %-9s %s' % (row['id'].upper(), scope,
                                            row['verdict'], row['title']))
        lines.append('      %s' % row['reason'])
        ev = row.get('evidence') or {}
        if ev.get('path'):
            lines.append('      evidence: %s sha256=%s commit=%s age=%sd'
                         % (ev['path'], (ev.get('sha256') or '')[:16] or '-',
                            (ev.get('evidence_commit') or '-')[:12],
                            ev.get('age_days')))
        detail = row.get('detail') or {}
        tiles = detail.get('tiles')
        if isinstance(tiles, dict):
            for tt in G2_TILES:
                rec = tiles.get(tt) or {}
                if not rec:
                    continue
                v = verdict_for_tile(rec)
                why = (rec.get('fail') or []) + (rec.get('home_reject') or []) + \
                      (rec.get('no_claim') or [])
                lines.append('        tile %-8s open=%-5s home=%-5s %-9s %s'
                             % (tt, rec.get('open'), rec.get('home'), v,
                                (why[0] if why else '')[:80]))
    stale = report.get('stale') or []
    if stale:
        lines.append('')
        lines.append('STALE / UNPINNED PASS EVIDENCE:')
        for s in stale:
            lines.append('  %s %s' % (s['id'], '; '.join(s['why'])))
    lines.append('')
    lines.append('exit %d -> %s' % (report.get('exit_code'),
                                    _EXIT_WORDS.get(report.get('exit_code'))))
    return '\n'.join(lines)


_EXIT_WORDS = {0: 'D9 GREEN (every in-scope criterion PASS)',
               1: 'D9 RED (a criterion is FAIL / contradicted)',
               3: 'D9 NOT GREEN (no failure, but something is NO-CLAIM / NOT-RUN)',
               2: 'tool error'}


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main(argv=None) -> int:
    global _PAIRS
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', action='append', default=None,
                    help='evidence root (children are evidence dirs); repeatable')
    ap.add_argument('--pair', action='append', default=[],
                    help='KEY=PATH evidence for one criterion (e.g. g1=evidence/boot-bench)')
    ap.add_argument('--out', default=None,
                    help='report directory (default: evidence/acceptance-report-<UTC>)')
    ap.add_argument('--require', default='g1,g2,g3,g4,g5,g6,g7',
                    help="comma list of in-scope criteria, or 'all'")
    ap.add_argument('--max-age-days', type=float, default=DEFAULT_MAX_AGE_DAYS,
                    help='fail a PASS whose evidence is older than this (0 = off)')
    ap.add_argument('--verify-only', action='store_true',
                    help='re-verify an existing --out report instead of building')
    for key, help_ in (
            ('g1', 'boot-bench JSON file or dir (repeatable)'),
            ('g2', 'six_tile_witness evidence dir (repeatable)'),
            ('g3', 'status-line run dir (repeatable)'),
            ('g4', 'climate run dir (repeatable)'),
            ('g5', 'media stock-writer run dir (repeatable)'),
            ('g6', 'Internet("apps") evidence dir (repeatable)'),
            ('g7', 'Settings evidence dir (repeatable)')):
        ap.add_argument('--%s' % key, action='append', default=[], metavar='PATH',
                        help=help_)
    ap.add_argument('--json', action='store_true', help='print the report JSON')
    ap.add_argument('--quiet', action='store_true', help='print only the table')
    args = ap.parse_args(argv)

    out = Path(args.out) if args.out else \
        ROOT / 'evidence' / ('acceptance-report-' +
                             _dt.datetime.now(_dt.timezone.utc).strftime('%Y%m%d-%H%M%S'))
    if args.verify_only:
        data = read_json(out / 'acceptance-report.json')
        if not isinstance(data, dict):
            print('verify-only: no readable %s' % (out / 'acceptance-report.json'),
                  file=sys.stderr)
            return 2
        bad = verify_pass_rows(data)
        data['reverified_at'] = now_iso()
        data['reverify'] = {'pass': not bad, 'failures': bad}
        if bad:
            data['overall'] = FAIL
            data['exit_code'] = 1
        (out / 'acceptance-report.json').write_text(json.dumps(data, indent=2) + '\n')
        print(render_table(data))
        if bad:
            print('\nRE-VERIFY FAILED:')
            for item in bad:
                print('  %s: %s' % (item.get('id'), item.get('why')))
        return int(data.get('exit_code') or 0)

    require = args.require.strip().lower()
    if require == 'all':
        want = CRITERIA
    else:
        want = tuple(x.strip() for x in require.split(',') if x.strip())
        bad = [w for w in want if w not in CRITERIA]
        if bad:
            ap.error('unknown criterion/ies: %s (known: %s)'
                     % (bad, ', '.join(CRITERIA)))
    _PAIRS = list(args.pair)
    for key in ('g1', 'g2', 'g3', 'g4', 'g5', 'g6', 'g7'):
        for item in getattr(args, key) or []:
            _PAIRS.append('%s=%s' % (key, item))
    roots, pair, notes = _resolve_roots(args.root)
    if not roots:
        print('no usable --root (see notes); nothing to aggregate', file=sys.stderr)
        for n in notes:
            print('  ' + n, file=sys.stderr)
        return 2
    rows = build_rows(roots, pair, require=want)
    report = build_report(rows, roots, max_age_days=args.max_age_days,
                          pair_notes=notes)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'acceptance-report.json').write_text(json.dumps(report, indent=2) + '\n')
    table = render_table(report)
    (out / 'acceptance-report.txt').write_text(table + '\n')
    if not args.quiet:
        print(table)
    if args.json:
        print(json.dumps(report, indent=2))
    return int(report['exit_code'])


if __name__ == '__main__':
    raise SystemExit(main())
