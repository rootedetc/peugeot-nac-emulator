#!/usr/bin/env python3
"""Machine-check per-screen tour evidence against the 505-row manifest.

The screen-tour manifest is a static inventory: one row per shipped QML screen
(505 rows, 485 ``*SkinLogic*`` files). A tour boot can only attempt one route,
and a route is only evidence when the guest really showed that exact QML, a
fresh app-stream frame was captured, and the run's own summary accepted it
(exact route, guest-observed HOME, no emulator-drawn page).

This tool is the bridge between the two. It scans committed evidence for
``tour-run.json`` records written by ``tools/screen_tour_witness.py`` and
derives one status per manifest row:

``verified``
    An accepted run captured this exact row: manifest fingerprint, route,
    PPM SHA-256/dimensions, ``screen.json``, PNG, and guest ``requestShow`` +
    ``NAC_TOUR_GL_FRAME`` markers all check out, and the run summary passes
    the existing fail-closed tour verdict.
``captured_unverified``
    A per-screen frame exists but its run is explicitly ``no_claim`` (for
    example HOME failed), so the frame is not accepted coverage.
``frame_only_no_claim``
    A committed legacy first-frame screenshot exists (the pre-tour evidence
    recorded by ``tools/screen_audit.py``), but it has no machine-checkable
    tour route, ``requestShow``/GL sequence or HOME verdict. It is explicitly
    not coverage.
``attempted_unverified``
    The route was attempted but no accepted frame exists for this row.
``evidence_rejected``
    Only structurally invalid or overclaiming evidence names this row. It is
    never counted as coverage.
``unattempted``
    No machine-checked tour-run record names this row.

The denominator stays the whole manifest (505 rows / 485 SkinLogic files),
not just the rows that happen to be runnable. Every row is therefore either
verified or explicitly no-claim/unattempted; nothing is silently omitted.

Offline only: this tool reads JSON, PPM and PNG files and never starts QEMU or
touches firmware. ``--check`` fails when the committed report is stale.

Usage:
  python3 tools/screen_tour_coverage.py            # rewrite report + summary
  python3 tools/screen_tour_coverage.py --check    # fail if committed report differs
  python3 tools/screen_tour_coverage.py --json     # print the machine report
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import screen_tour_witness as tour  # noqa: E402

MANIFEST = ROOT / 'tools' / 'screen_tour_manifest.json'
REPORT = ROOT / 'tools' / 'screen_tour_coverage.json'
EVIDENCE = ROOT / 'evidence'
SCHEMA = 1
RECORD = 'tour-run.json'
STATUS_ORDER = ('verified', 'captured_unverified', 'frame_only_no_claim',
                'attempted_unverified', 'evidence_rejected', 'unattempted')
# Strength, not display order: a later/weaker record must never downgrade an
# already verified row, and an explicit rejected attempt beats "unattempted".
STATUS_RANK = {'unattempted': 0, 'evidence_rejected': 1,
               'attempted_unverified': 2, 'frame_only_no_claim': 3,
               'captured_unverified': 4, 'verified': 5}
STATUS_MEANINGS = {
    'verified': ('accepted tour run: exact route, fresh frame hash, guest '
                 'requestShow + GL markers, summary PASS and guest-observed HOME'),
    'captured_unverified': ('a per-screen frame exists, but its run is no-claim '
                            'or not accepted end-to-end'),
    'frame_only_no_claim': ('a legacy first-frame screenshot exists, but it has '
                            'no machine-checkable tour route, requestShow/GL '
                            'sequence or HOME verdict'),
    'attempted_unverified': ('the route was attempted, but no accepted frame '
                             'exists for this row'),
    'evidence_rejected': ('only invalid or overclaiming evidence names this row; '
                          'it never counts as coverage'),
    'unattempted': 'no machine-checked tour-run record names this row',
}
STEP_STATUSES = ('captured', 'attempted', 'not_attempted')
SHOW = re.compile(r'^NAC_HMI_TRACE requestShow name=(\S+) id=(\S+)$', re.M)
GL = re.compile(r'^NAC_TOUR_GL_FRAME seq=(\d+)$', re.M)
SHA = re.compile(r'^[0-9a-f]{64}$')


def manifest_fingerprint(manifest):
    """Canonical content hash used by the witness and this checker."""
    return tour.manifest_fingerprint(manifest)


def read_json(path):
    try:
        return json.loads(Path(path).read_text()), None
    except (OSError, ValueError, TypeError) as exc:
        return None, f'{path}: {exc}'


def relative(path, root):
    """Evidence-relative POSIX path, never an absolute host path in the report."""
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except (OSError, ValueError):
        return Path(path).as_posix()


def read_ppm(path):
    """Return (width, height, rgb) for a binary P6 PPM, else None.

    Kept local (rather than importing the acceptance witness) so coverage
    checking remains an independent, offline consumer of the evidence bytes.
    """
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    parts = data.split(None, 4)
    if len(parts) != 5 or parts[0] != b'P6' or parts[3] != b'255':
        return None
    try:
        width, height = int(parts[1]), int(parts[2])
    except ValueError:
        return None
    rgb = parts[4]
    if width <= 0 or height <= 0 or len(rgb) != width * height * 3:
        return None
    return width, height, rgb


def png_size(path):
    """Return (width, height) for a normal PNG, without decoding the pixels."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return None
    if (len(data) < 24 or data[:8] != b'\x89PNG\r\n\x1a\n'
            or data[12:16] != b'IHDR'):
        return None
    return int.from_bytes(data[16:20], 'big'), int.from_bytes(data[20:24], 'big')


def capture_error(run_dir, step, row):
    """Validate one captured step against its own files. Return (proof, error).

    The run record is not trusted for pixels: the PPM bytes are re-hashed, the
    dimensions are re-read, the PNG dimensions are checked, and the guest log
    must carry the exact QML ``requestShow`` followed by the recorded GL frame
    sequence. Any mismatch rejects the run rather than crediting a screen.
    """
    name = step.get('dir')
    if (not isinstance(name, str) or not name or Path(name).is_absolute()
            or Path(name).name != name or name in ('.', '..')):
        return None, 'capture dir is not one relative step directory'
    dest = run_dir / name
    if not dest.is_dir():
        return None, f'missing capture dir {name!r}'
    record, error = read_json(dest / 'screen.json')
    if error:
        return None, f'{name}: {error}'
    if not isinstance(record, dict) or record.get('screen') != row['qml']:
        return None, f'{name}: screen.json does not name this QML row'
    if record.get('naci_queued') is not True:
        return None, f'{name}: NACI click was not queued'
    proof = record.get('pixel_proof')
    if not isinstance(proof, dict):
        return None, f'{name}: missing pixel_proof'
    seq = proof.get('sequence')
    digest = proof.get('sha256')
    if (proof.get('source') != 'glReadPixels'
            or proof.get('stream') != row['stream']
            or (proof.get('w'), proof.get('h')) != (1920, 720)
            or type(seq) is not int or not isinstance(digest, str)
            or not SHA.fullmatch(digest)):
        return None, f'{name}: pixel_proof is not a 1920x720 glReadPixels frame'
    ppm = read_ppm(dest / 'screen.ppm')
    if ppm is None:
        return None, f'{name}: missing or invalid P6 screen.ppm'
    width, height, rgb = ppm
    actual = hashlib.sha256(rgb).hexdigest()
    nonblack = sum(1 for i in range(0, len(rgb), 3) if rgb[i:i + 3] != b'\x00\x00\x00')
    if (width, height) != (1920, 720) or actual != digest or nonblack <= 0:
        return None, f'{name}: PPM bytes do not match the recorded frame hash'
    if png_size(dest / 'screen.png') != (1920, 720):
        return None, f'{name}: missing or wrong-size screen.png'
    try:
        log = (dest / 'guest.log').read_text(errors='replace')
    except OSError:
        return None, f'{name}: missing guest.log'
    shows = list(SHOW.finditer(log))
    if (not shows or shows[-1][1] != Path(row['qml']).name
            or shows[-1][2] in ('(nil)', '0x0')):
        return None, f'{name}: guest log has no current requestShow for this QML'
    if str(seq) not in GL.findall(log, shows[-1].end()):
        return None, f'{name}: no guest GL frame with the recorded sequence'
    return {'dir': name, 'sequence': seq, 'sha256': digest,
            'nonblack': nonblack}, None


def check_steps(record, target_route):
    """Validate route/step structure and every captured step.

    Returns (steps, errors, names). ``names`` is best-effort attribution used
    for rejected evidence so a tampered record still shows up as an explicit
    rejected attempt instead of silently becoming "unattempted".
    """
    errors = []
    raw_steps = record.get('steps')
    raw_route = record.get('route')
    names = []
    if isinstance(raw_route, list):
        names = [q for q in raw_route if isinstance(q, str)]
    if not isinstance(raw_steps, list):
        return [], ['steps is not a list'], names
    if [step.get('qml') if isinstance(step, dict) else None
            for step in raw_steps] != target_route:
        errors.append('steps do not follow the manifest route exactly')
    steps = []
    for index, step in enumerate(raw_steps):
        qml = target_route[index] if index < len(target_route) else None
        if not isinstance(step, dict) or step.get('qml') != qml:
            errors.append(f'step {index + 1}: malformed or wrong QML')
            continue
        status = step.get('status')
        if status not in STEP_STATUSES:
            errors.append(f'step {index + 1}: unknown status {status!r}')
            continue
        cleaned = {'qml': qml, 'status': status,
                   'reason': step.get('reason')}
        if status == 'captured':
            # Structural fields only; the caller validates the pixels and the
            # guest log against the manifest row.
            cleaned.update({k: step[k] for k in ('dir', 'sha256', 'sequence')
                            if k in step})
        elif not isinstance(step.get('reason'), str) or not step['reason'].strip():
            errors.append(f'step {index + 1}: {status} without a reason')
        if status == 'captured' and not isinstance(step.get('dir'), str):
            errors.append(f'step {index + 1}: captured without a capture dir')
        steps.append(cleaned)
    return steps, errors, names


def validate_run(record_path, manifest, evidence_root):
    """Return one run descriptor, rejected or valid, with explicit reasons."""
    rel = relative(record_path, evidence_root)
    record, error = read_json(record_path)
    if error:
        return {'evidence': rel, 'rejected': True, 'errors': [error],
                'names': [], 'record': None}
    errors = []
    names = []
    if not isinstance(record, dict) or record.get('schema_version') != SCHEMA:
        errors.append('unsupported or missing schema_version')
    target = record.get('target') if isinstance(record, dict) else None
    route = record.get('route') if isinstance(record, dict) else None
    if not isinstance(target, str) or not target:
        errors.append('missing target')
    if not isinstance(route, list) or not route or not all(
            isinstance(qml, str) for qml in route):
        errors.append('route is not a list of QML paths')
        route = []
    names = list(route)
    if isinstance(record, dict) and isinstance(record.get('steps'), list):
        # Best-effort attribution for rejected evidence: a malformed route
        # must still show up as an explicit rejected attempt on the rows the
        # steps named, never as silently unattempted.
        names += [step.get('qml') for step in record['steps']
                  if isinstance(step, dict) and isinstance(step.get('qml'), str)]
    names = list(dict.fromkeys(names))
    if isinstance(record, dict):
        if record.get('vehicle_tested') is not False:
            errors.append('vehicle_tested is not false')
        if record.get('installable') is not False:
            errors.append('installable is not false')
        fingerprint = record.get('manifest_sha256')
        if fingerprint is None:
            # The child witness writes its incremental record before the host
            # has the manifest. A child-only no_claim record is a valid
            # attempt (and a retry's stalled first attempt stays no_claim),
            # but it can never become verified without the final host record.
            if record.get('status') == 'verified':
                errors.append('verified claim without a manifest fingerprint')
        elif fingerprint != manifest_fingerprint(manifest):
            errors.append('manifest fingerprint mismatch')
        if record.get('status') not in ('verified', 'no_claim'):
            errors.append('unknown run status')
    rows = manifest['screens']
    expected = []
    if not errors or target in rows:
        try:
            pairs = tour.route(manifest, target)
            expected = [row['qml'] for row, _entry in pairs]
        except (KeyError, TypeError, ValueError) as exc:
            errors.append(f'manifest route does not resolve: {exc}')
    if expected and route != expected:
        errors.append('recorded route is not the manifest route for the target')
    if route and route[-1] != target:
        errors.append('route does not end at the target')
    steps, step_errors, step_names = check_steps(
        record if isinstance(record, dict) else {}, expected or route)
    names = names or step_names
    errors.extend(step_errors)
    # Validate capture bytes only after the structural route is known. A
    # malformed route must not let arbitrary evidence directories be read.
    if isinstance(record, dict) and not errors:
        for step in steps:
            if step['status'] != 'captured':
                continue
            row = rows.get(step['qml'])
            if row is None:
                errors.append(f'{step["qml"]}: not in manifest')
                continue
            proof, capture_errors = capture_error(
                record_path.parent, step, row)
            if capture_errors:
                errors.append(capture_errors)
            elif (step.get('sha256') != proof['sha256']
                  or step.get('sequence') != proof['sequence']):
                errors.append(f'{step["qml"]}: step record does not match '
                              'screen.json capture identity')
            else:
                step.update(proof)
    summary, summary_error = read_json(record_path.parent / 'summary.json')
    verdict = None
    accepted = False
    if isinstance(record, dict):
        status = record.get('status')
        if status == 'verified':
            if summary_error:
                errors.append('record claims verified without a summary.json')
            elif expected:
                path = [(rows[qml], {}) for qml in expected]
                try:
                    ok, reason = tour.summary_verdict(summary, path)
                except (KeyError, TypeError, ValueError) as exc:
                    ok, reason = False, f'summary could not be read: {exc}'
                verdict = {'ok': bool(ok), 'reason': reason}
                if not ok:
                    # An explicit verified claim that the summary rejects is
                    # overclaiming evidence, not a mere no-claim.
                    errors.append(f'verified claim rejected by summary: {reason}')
                elif any(step['status'] != 'captured' for step in steps):
                    errors.append('verified claim without every step captured')
                elif not errors:
                    accepted = True
    if errors:
        return {'evidence': rel, 'rejected': True, 'errors': errors,
                'names': names, 'record': record, 'steps': steps,
                'summary_verdict': verdict,
                'reason': record.get('reason') if isinstance(record, dict) else None}
    return {'evidence': rel, 'rejected': False, 'errors': [],
            'names': names, 'record': record, 'steps': steps,
            'summary_verdict': verdict, 'accepted': accepted,
            'reason': record.get('reason') if not accepted else None}


def scan(evidence_root, manifest):
    runs, rejected = [], []
    root = Path(evidence_root)
    if not root.is_dir():
        raise ValueError(f'evidence root is not a directory: {root}')
    for path in sorted(root.rglob(RECORD), key=lambda p: p.as_posix()):
        try:
            path.resolve().relative_to(root.resolve())
        except (OSError, ValueError):
            continue  # never follow a broken symlink or leave the evidence tree
        run = validate_run(path, manifest, root)
        (rejected if run['rejected'] else runs).append(run)
    return runs, rejected


def legacy_frames(manifest):
    """The pre-tour first-frame inventory, from the existing screen audit.

    ``screen_audit.RUNTIME`` is a committed inventory of first frames, not a
    tour verdict. This checker only credits those files as explicit
    ``frame_only_no_claim`` after re-checking the PNG bytes/dimensions; a
    missing file is rejected rather than silently retained as "open".
    """
    try:
        from screen_audit import RUNTIME
    except (ImportError, AttributeError):
        return {}
    return {qml: (kind, path) for qml, (kind, path) in RUNTIME.items()
            if qml in manifest['screens']}


def build(manifest, evidence_root, include_legacy=None):
    tour.validate_manifest(manifest)
    rows = manifest['screens']
    runs, rejected = scan(evidence_root, manifest)
    if include_legacy is None:
        # Legacy first frames are repo-relative inventory entries; a custom
        # evidence root stays a pure scan of that root (and tests can opt in).
        include_legacy = Path(evidence_root).resolve() == EVIDENCE.resolve()
    status = {qml: 'unattempted' for qml in rows}
    reasons = {}
    refs = collections.defaultdict(set)
    legacy_out = []
    runnable = {}
    for qml, row in rows.items():
        if row['scope'] != 'tour':
            runnable[qml] = False
            continue
        try:
            tour.route(manifest, qml)
            runnable[qml] = True
        except (KeyError, TypeError, ValueError):
            runnable[qml] = False

    def note(qml, value, reason, evidence):
        if STATUS_RANK[value] > STATUS_RANK[status[qml]]:
            status[qml] = value
            reasons[qml] = reason
        if evidence:
            refs[qml].add(evidence)

    for run in rejected:
        reason = 'evidence rejected: ' + '; '.join(run['errors'][:2])
        for qml in run['names']:
            if qml in rows:
                note(qml, 'evidence_rejected', reason, run['evidence'])
    for run in runs:
        for step in run['steps']:
            qml = step['qml']
            if qml not in rows:
                continue
            if run['accepted'] and step['status'] == 'captured':
                note(qml, 'verified', None, run['evidence'])
            elif step['status'] == 'captured':
                note(qml, 'captured_unverified',
                     run['reason'] or 'run is no-claim', run['evidence'])
            elif step['status'] == 'attempted':
                note(qml, 'attempted_unverified',
                     step.get('reason') or run['reason'] or 'attempt has no frame',
                     run['evidence'])
            else:
                refs[qml].add(run['evidence'])

    if include_legacy:
        for qml, (kind, path) in sorted(legacy_frames(manifest).items()):
            full = ROOT / path
            valid_png = (full.is_file() and png_size(full) == (1920, 720))
            if kind == 'open' and valid_png:
                note(qml, 'frame_only_no_claim',
                     'legacy first-frame screenshot; no machine-checked tour '
                     'route, requestShow/GL sequence or HOME verdict',
                     None)
                legacy_out.append({'qml': qml, 'path': path,
                                   'kind': 'legacy_open_frame',
                                   'status': 'frame_only_no_claim',
                                   'accepted': False})
            elif kind == 'open':
                note(qml, 'evidence_rejected',
                     f'legacy open-frame evidence is missing or not 1920x720: {path}',
                     None)
                legacy_out.append({'qml': qml, 'path': path,
                                   'kind': 'legacy_open_frame',
                                   'status': 'evidence_rejected',
                                   'accepted': False})
            elif kind == 'blocked' and full.is_file():
                note(qml, 'attempted_unverified',
                     f'legacy run was blocked; no frame: {path}', None)
                legacy_out.append({'qml': qml, 'path': path,
                                   'kind': 'legacy_blocked_run',
                                   'status': 'attempted_unverified',
                                   'accepted': False})
            else:
                note(qml, 'evidence_rejected',
                     f'legacy blocked-run evidence is missing: {path}', None)
                legacy_out.append({'qml': qml, 'path': path,
                                   'kind': 'legacy_blocked_run',
                                   'status': 'evidence_rejected',
                                   'accepted': False})

    legacy_by_qml = {item['qml']: item for item in legacy_out}
    screens = {}
    for qml in sorted(rows):
        row = rows[qml]
        entry = {'status': status[qml], 'scope': row['scope'],
                 'skin_logic': row['skin_logic'], 'runnable': runnable[qml]}
        if status[qml] != 'unattempted':
            entry['reason'] = reasons.get(qml)
            entry['runs'] = sorted(refs[qml])
        if qml in legacy_by_qml:
            entry['legacy'] = legacy_by_qml[qml]
        screens[qml] = entry

    counts = collections.Counter(entry['status'] for entry in screens.values())
    skin_counts = collections.Counter(
        entry['status'] for entry in screens.values() if entry['skin_logic'])
    verified = counts['verified']
    skin_verified = skin_counts['verified']
    skin_total = manifest['skin_logic_total']
    unverified = len(rows) - verified
    breakdown = ', '.join(f'{counts[name]} {name}' for name in STATUS_ORDER
                          if name != 'verified' and counts[name])
    statement = (
        f'{verified} of {len(rows)} rows ({skin_verified} of {skin_total} '
        f'SkinLogic files) have accepted tour evidence; {unverified} rows are '
        f'explicit no-claim/unattempted ({breakdown or "none"}).')
    return {
        'schema_version': SCHEMA,
        'manifest': relative(MANIFEST, ROOT),
        'manifest_sha256': manifest_fingerprint(manifest),
        'evidence_root': relative(evidence_root, ROOT),
        'denominators': {
            'rows': len(rows),
            'skin_logic': skin_total,
            'scope': dict(sorted(collections.Counter(
                row['scope'] for row in rows.values()).items())),
            'tour_runnable': sum(1 for value in runnable.values() if value),
        },
        'claim': {
            'verified': verified,
            'skin_logic_verified': skin_verified,
            'skin_logic_denominator': skin_total,
            'unverified': len(rows) - verified,
            'status_counts': {name: counts[name] for name in STATUS_ORDER},
            'statement': statement,
        },
        'statuses': STATUS_MEANINGS,
        'legacy_frames': legacy_out,
        'runs': [{'evidence': run['evidence'],
                  'target': run['record'].get('target'),
                  'accepted': run['accepted'],
                  'reason': run['reason'],
                  'steps': [{'qml': step['qml'], 'status': step['status'],
                             'reason': step.get('reason')}
                            for step in run['steps']]}
                 for run in runs],
        'rejected_runs': [{'evidence': run['evidence'],
                           'errors': run['errors'][:8]}
                          for run in rejected],
        'safety': {'vehicle_tested': False, 'installable': False,
                   'installability_verified': False},
        'screens': screens,
    }


def dump_report(report):
    """Canonical bytes: one screen per line keeps the 505-row diff readable."""
    head = json.dumps({k: v for k, v in report.items() if k != 'screens'},
                      indent=2, sort_keys=True)
    rows = report['screens']

    def row(key):
        return (f'  {json.dumps(key)}: '
                f'{json.dumps(rows[key], separators=(",", ":"), sort_keys=True)}')

    body = ',\n'.join(row(key) for key in sorted(rows))
    return head[:-2] + ',\n "screens": {\n' + body + '\n }\n}\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=MANIFEST)
    parser.add_argument('--evidence', type=Path, default=EVIDENCE)
    parser.add_argument('--out', type=Path, default=REPORT)
    parser.add_argument('--check', action='store_true',
                        help='fail if the committed report is stale')
    parser.add_argument('--json', action='store_true',
                        help='print the report only (do not write)')
    args = parser.parse_args(argv)
    try:
        manifest = json.loads(args.manifest.read_text())
        tour.validate_manifest(manifest)
        report = build(manifest, args.evidence)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
        return 0
    text = dump_report(report)
    if args.check:
        try:
            committed = args.out.read_text()
        except OSError as exc:
            print(f'coverage report missing: {exc}', file=sys.stderr)
            return 1
        if committed != text:
            print(f'coverage report is stale: {args.out}', file=sys.stderr)
            return 1
        claim = report['claim']
        print(f'coverage in sync: {claim["verified"]}/{report["denominators"]["rows"]} '
              f'verified ({claim["skin_logic_verified"]}/'
              f'{claim["skin_logic_denominator"]} SkinLogic), '
              f'{claim["unverified"]} no-claim')
        return 0
    args.out.write_text(text)
    claim = report['claim']
    print(f'screen coverage: {claim["verified"]}/{report["denominators"]["rows"]} '
          f'verified ({claim["skin_logic_verified"]}/'
          f'{claim["skin_logic_denominator"]} SkinLogic), '
          f'{claim["unverified"]} no-claim')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
