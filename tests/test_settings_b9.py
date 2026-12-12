"""B9 / G7: Settings profile-name fixture contract + witness checker (offline).

Pins the identity, the three PCL keys, the RCT declaration and the fail-closed
verdict of tools/settings_b9_witness.py. The RE behind the pins is
notes/settings-b9-run-2026-12-07.md; the contract module is
tools/settings_b9_contract.py. No QEMU, no guest.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / 'tools'))

import settings_b9_contract as contract  # noqa: E402
import settings_b9_witness as witness  # noqa: E402
from full_os_witness import read_ppm  # noqa: E402

ASSETS = REPO / 'emulator-rt' / 'guest' / 'assets'
BASE_RCT = ASSETS / 'rct-factory-settings.itz'


def write_ppm(path, rgb, width=witness.WHD_W, height=witness.WHD_H):
    path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + rgb)


def blank_frame(value=0):
    return bytes([value]) * (witness.WHD_W * witness.WHD_H * 3)


def frame_with_text(shade=(150, 150, 150)):
    """A dark frame with a text-ish blob inside the name row region."""
    return frame_with_region_text(witness.NAME_REGION_APP, shade)


def frame_with_status_text(shade=(150, 150, 150)):
    """A dark frame with text-ish ink only in the status row (positive control)."""
    return frame_with_region_text(witness.STATUS_REGION_APP, shade)


def frame_with_region_text(region, shade=(150, 150, 150)):
    rgb = bytearray(blank_frame())
    x0, y0, x1, y1 = witness.whd_region(region)
    for y in range(y0 + 10, y1 - 10, 4):
        for x in range(x0 + 10, x1 - 10, 3):
            i = (y * witness.WHD_W + x) * 3
            rgb[i:i + 3] = bytes(shade)
    return bytes(rgb)


def good_console():
    """Console of a passing Settings seed, shared by the marker/verdict tests."""
    lines = [
        'NAC_RT_PERSIST_START persadm',
        'NAC_PCL_FIXTURE_PERSADMIN wait=3s',
        f'NAC_PCL_FIXTURE_PROFILE_NAMES file=/tmp/nac-pcl-settings.txt '
        f'({contract.FIXTURE_NOTICE})',
        f'NAC_B9_CONTRACT_RCT unit={contract.SETTINGS_UNIT} '
        f'src=/tmp/nac/assets/{contract.B9_RCT.name}',
        f'NAC_PCL_FIXTURE_RCT_UNIT unit={contract.SETTINGS_UNIT} rows=3 '
        f'responsible={contract.SETTINGS_UNIT}',
    ]
    for key in contract.PROFILE_NAME_KEYS:
        n = len(contract.fixture_bytes(key))
        lines.append(f'NAC_PCL_SEED_WRITE app={contract.SETTINGS_UNIT} '
                     f'key={key} len={n} rc={n} ok')
    lines += [
        f'NAC_PCL_SEED_INIT app={contract.SETTINGS_UNIT} rc=0',
        f'NAC_PCL_SEED_READ key={contract.PROFILE_NAME_KEYS[0]} len=4 hex=44656d6f',
        f'NAC_PCL_SEED_DONE app={contract.SETTINGS_UNIT} ok=3 fail=0',
        f'pclInitLibrary => Application: {contract.SETTINGS_UNIT}',
    ]
    return '\n'.join(lines) + '\n'


class IdentityContract(unittest.TestCase):
    def test_unit_is_the_shipped_namespace(self):
        self.assertEqual('ovip-sys-hmi-settings', contract.SETTINGS_UNIT)
        self.assertNotEqual(contract.SETTINGS_UNIT, contract.LEGACY_SETTINGS_UNIT)
        # the literal is pinned to the library + enclosing function (note §2.1)
        self.assertIn('cf3b110c00f07e956af88c9d95a1c7d4611f77f327bc7fc4eb6b3d7b9fad3a21',
                      contract.SETTINGS_UNIT_SOURCE)
        self.assertIn('0x3787e838', contract.SETTINGS_UNIT_SOURCE)

    def test_starter_units_use_the_contract_id(self):
        text = contract.START.read_text()
        seed = [line for line in text.splitlines()
                if 'NAC_RT_SEED_RCT_UNITS' in line]
        self.assertTrue(seed, 'hmi-start.sh lost its RCT unit list')
        self.assertIn(' ovip-sys-hmi-settings ', seed[0] + ' ')
        self.assertNotIn('ovip-sys-hmi-settings-app', text)
        self.assertIn('ovip-sys-hmi-settings)     nac_rct_tag=settings', text)

    def test_hook_accepts_contract_id_and_flags_the_legacy_one(self):
        text = contract.HOOK.read_text()
        self.assertIn('ovip-sys-hmi-settings)', text)
        self.assertIn('NAC_PCL_FIXTURE_UNIT_MISMATCH', text)
        self.assertIn('NAC_PCL_FIXTURE_RCT_UNIT', text)
        self.assertEqual([], contract.hook_carries_contract())


class KeyContract(unittest.TestCase):
    def test_three_name_keys_width_zero(self):
        names = tuple(key for key, width in contract.PROFILE_KEY_TABLE if width == 0)
        for key in contract.PROFILE_NAME_KEYS:
            self.assertIn(key, names)
        widths = dict(contract.PROFILE_KEY_TABLE)
        for key in contract.PROFILE_NAME_KEYS:
            self.assertEqual(0, widths[key], f'{key} must be a width-0 key')

    def test_fixture_values_are_labelled_ascii_user_data(self):
        for key, value in contract.PROFILE_NAME_FIXTURE.items():
            self.assertIn(key, contract.PROFILE_NAME_KEYS)
            self.assertTrue(value and value.isascii())
            self.assertEqual(value.encode('ascii'), contract.fixture_bytes(key))
        # a car's names are user data: nothing shipped carries these values
        self.assertIn('not car data', contract.FIXTURE_NOTICE)

    def test_profile_name_file_matches_the_contract(self):
        text = (ASSETS / 'pcl-settings-userprofile.txt').read_text()
        rows = {}
        for line in text.splitlines():
            if line.strip() and not line.startswith('#'):
                key, hexv = line.split('\t')
                rows[key] = hexv
        self.assertEqual(list(contract.PROFILE_NAME_KEYS), list(rows))
        for key, hexv in rows.items():
            self.assertEqual(contract.fixture_bytes(key), bytes.fromhex(hexv))


class RctDeclaration(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='nac-b9-'))
        self.rct = self.tmp / 'resource-table-cfg.itz'
        shutil.copyfile(BASE_RCT, self.rct)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_base_fixture_declares_no_name_row(self):
        ok, problems, _ = contract.verify_staged_rct(self.rct)
        self.assertFalse(ok)
        self.assertTrue(all('not declared' in p for p in problems), problems)
        con = sqlite3.connect(str(self.rct))
        rows = con.execute("select ResourceID from LocalDB "
                           "where ResourceID like '%PROFILE%'").fetchall()
        con.close()
        self.assertEqual([], rows)

    def test_declare_then_verify(self):
        added = contract.declare_in_rct(self.rct)
        self.assertEqual(list(contract.PROFILE_NAME_KEYS), added)
        ok, problems, marks = contract.verify_staged_rct(self.rct)
        self.assertTrue(ok, problems)
        for key in contract.PROFILE_NAME_KEYS:
            mark = marks[key]
            self.assertEqual(contract.SETTINGS_UNIT, mark['responsible'])
            self.assertEqual(0, mark['type'])
            self.assertEqual(0, mark['permission'])
            self.assertEqual(len(contract.fixture_bytes(key)), mark['max_size'])

    def test_wrong_responsible_is_rejected(self):
        contract.declare_in_rct(self.rct, responsible=contract.LEGACY_SETTINGS_UNIT)
        ok, problems, _ = contract.verify_staged_rct(self.rct)
        self.assertFalse(ok)
        self.assertTrue(any('responsible' in p for p in problems), problems)

    def test_cfg_blob_layout(self):
        blob = contract.cfg_blob('x' * 100, max_size=7)
        self.assertEqual(contract.CFG_SIZE, len(blob))
        cfg = contract.parse_cfg(blob)
        self.assertEqual('x' * 63, cfg['responsible'])   # 64 bytes incl. NUL
        self.assertEqual(7, cfg['max_size'])

    def test_checked_in_b9_fixture_declares_the_rows(self):
        # generated on the host (no python3 in the shipped guest) and packed
        self.assertTrue(contract.B9_RCT.is_file(), contract.B9_RCT)
        ok, problems, marks = contract.verify_staged_rct(contract.B9_RCT)
        self.assertTrue(ok, problems)
        self.assertEqual(3, len(marks))

    def test_b9_fixture_is_the_base_fixture_plus_rows(self):
        base = contract.read_rows(contract.BASE_RCT)
        declared = contract.read_rows(contract.B9_RCT)
        for key in contract.PROFILE_NAME_KEYS:
            self.assertNotIn(key, base)
            self.assertIn(key, declared)
        # nothing else was dropped or re-purposed
        self.assertEqual(set(base) - set(contract.PROFILE_NAME_KEYS),
                         set(declared) - set(contract.PROFILE_NAME_KEYS))

    def test_fixture_builder_is_reproducible(self):
        import settings_b9_rct_fixture as fixture
        out = self.tmp / 'regen.itz'
        written, problems = fixture.build(out=out, base=contract.BASE_RCT)
        self.assertEqual([], problems)
        # Byte equality is not the contract: SQLite records the writing host
        # library's version in the header, so a checked-in asset made with
        # libsqlite3 3.54.1 and a regeneration with 3.55.0 differ in header
        # bytes 98-99 only (same pages, same rows). What must reproduce is the
        # logical database: every base RCT row unchanged plus exactly the
        # three declared profile-name rows (verify_staged_rct above already
        # pins their responsible/type/permission/max_size).
        regenerated = contract.read_rows(Path(written))
        self.assertEqual(contract.read_rows(contract.B9_RCT), regenerated)
        base = contract.read_rows(contract.BASE_RCT)
        self.assertEqual(set(base) | set(contract.PROFILE_NAME_KEYS),
                         set(regenerated))
        for key, row in base.items():
            self.assertEqual(row, regenerated[key], key)

    def test_opt_in_helper(self):
        self.assertTrue(contract.profile_names_enabled({'NAC_RT_PCL_PROFILE_NAMES': '1'}))
        self.assertFalse(contract.profile_names_enabled({}))
        self.assertFalse(contract.profile_names_enabled({'NAC_RT_PCL_PROFILE_NAMES': '0'}))


class MarkerContract(unittest.TestCase):
    def good_console(self):
        return good_console()

    def test_complete_markers_pass(self):
        self.assertEqual([], witness.marker_problems(self.good_console()))

    def test_each_missing_marker_fails_closed(self):
        good = self.good_console()
        for needle in ('NAC_PCL_FIXTURE_PERSADMIN', contract.FIXTURE_NOTICE,
                       'NAC_B9_CONTRACT_RCT',
                       f'NAC_PCL_SEED_INIT app={contract.SETTINGS_UNIT} rc=0',
                       'hex=44656d6f',
                       f'NAC_PCL_SEED_DONE app={contract.SETTINGS_UNIT} ok=3 fail=0'):
            if needle not in good:
                continue
            with self.subTest(missing=needle[:40]):
                self.assertTrue(witness.marker_problems(good.replace(needle, 'XX')))

    def test_zero_or_negative_write_rc_is_not_success(self):
        good = self.good_console().replace(
            'key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok',
            'key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=-6 fail')
        problems = witness.marker_problems(good)
        self.assertTrue(any('rc>0' in p for p in problems), problems)

    def test_failure_markers_are_fatal(self):
        for line in ('pclInitLibrary => Failed to establish IPC protocol for PCL.',
                     'CPersistencePaths::CreatePath(...): Failed to create path, error: -32',
                     'NAC_PCL_FIXTURE_NO_PERSADMIN wait=30s',
                     'NAC_PCL_FIXTURE_RCT_DECLARE_FAIL missing=/tmp/nac/assets/x',
                     'NAC_PCL_FIXTURE_RCT_MISSING path=/Data/mnt-wt/x/resource-table-cfg.itz',
                     'NAC_PCL_FIXTURE_RCT_UNVERIFIED path=/x reason=no-sqlite3',
                     'NAC_PCL_FIXTURE_UNIT_MISMATCH unit=ovip-sys-hmi-settings-app'):
            with self.subTest(line=line[:30]):
                self.assertTrue(witness.fail_marker_problems(line))

    def no_sqlite_console(self):
        """A console where the shipped guest could not read the RCT back.

        There is no sqlite3 CLI in the shipped rootfs, so the hook prints
        RCT_UNVERIFIED reason=no-sqlite3; the PCL seeder still writes and
        reads every profile-name key back under the shipped identity.
        """
        lines = [
            'NAC_RT_PERSIST_START persadm',
            'NAC_PCL_FIXTURE_PERSADMIN wait=1s',
            f'NAC_PCL_FIXTURE_PROFILE_NAMES file=/tmp/nac-pcl-settings.txt '
            f'({contract.FIXTURE_NOTICE})',
            f'NAC_B9_CONTRACT_RCT unit={contract.SETTINGS_UNIT} '
            f'src=/tmp/nac/assets/{contract.B9_RCT.name}',
            f'NAC_PCL_FIXTURE_RCT_UNVERIFIED path=/Data/mnt-wt/'
            f'{contract.SETTINGS_UNIT}/shared_public/resource-table-cfg.itz '
            f'reason=no-sqlite3',
            f'NAC_PCL_SEED_INIT app={contract.SETTINGS_UNIT} rc=0',
        ]
        for key in contract.PROFILE_NAME_KEYS:
            n = len(contract.fixture_bytes(key))
            lines.append(f'NAC_PCL_SEED_WRITE app={contract.SETTINGS_UNIT} '
                         f'key={key} len={n} rc={n} ok')
            lines.append(f'NAC_PCL_SEED_READ key={key} len={n} '
                         f'hex={contract.fixture_bytes(key).hex()}')
        lines += [
            f'NAC_PCL_SEED_DONE app={contract.SETTINGS_UNIT} ok=3 fail=0',
            f'pclInitLibrary => Application: {contract.SETTINGS_UNIT}',
        ]
        return '\n'.join(lines) + '\n'

    def test_settings_tour_needs_the_extra_perso_byte(self):
        console = self.no_sqlite_console().replace('ok=3', 'ok=4')
        self.assertTrue(witness.marker_problems(console))
        console += witness.TOUR_FIXTURE + '\n'
        self.assertTrue(witness.marker_problems(console))
        console += (f'NAC_PCL_SEED_WRITE app={contract.SETTINGS_UNIT} '
                    f'key={witness.PERSO_KEY} len=1 rc=1 ok\n'
                    f'NAC_PCL_SEED_READ key={witness.PERSO_KEY} len=1 hex=01\n')
        self.assertEqual([], witness.marker_problems(console))
        self.assertTrue(witness.marker_problems(console.replace('hex=01', 'hex=00')))

    def test_no_sqlite3_probe_is_permitted_only_with_exact_readback(self):
        good = self.no_sqlite_console()
        self.assertEqual([], witness.marker_problems(good))
        self.assertEqual([], witness.fail_marker_problems(good))

    def test_no_sqlite3_probe_without_exact_readback_stays_fatal(self):
        good = self.no_sqlite_console()
        key = contract.PROFILE_NAME_KEYS[2]
        n = len(contract.fixture_bytes(key))
        cases = {
            'one read missing': good.replace(
                f'NAC_PCL_SEED_READ key={key} len={n} '
                f'hex={contract.fixture_bytes(key).hex()}\n', ''),
            'one read wrong': good.replace(
                f'hex={contract.fixture_bytes(key).hex()}',
                'hex=' + '00' * n),
            'one write failed': good.replace(
                f'key={key} len={n} rc={n} ok',
                f'key={key} len={n} rc=-6 fail'),
            'legacy identity': good.replace(
                f'pclInitLibrary => Application: {contract.SETTINGS_UNIT}',
                f'pclInitLibrary => Application: {contract.LEGACY_SETTINGS_UNIT}'),
            'init failed': good.replace(
                f'NAC_PCL_SEED_INIT app={contract.SETTINGS_UNIT} rc=0',
                f'NAC_PCL_SEED_INIT app={contract.SETTINGS_UNIT} rc=-36'),
            'done failed': good.replace('ok=3 fail=0', 'ok=2 fail=1'),
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                self.assertTrue(witness.fail_marker_problems(text), name)
                self.assertTrue(witness.marker_problems(text), name)

    def test_no_sqlite3_probe_with_conflicting_read_is_fatal(self):
        key = contract.PROFILE_NAME_KEYS[0]
        text = (self.no_sqlite_console()
                + f'NAC_PCL_SEED_READ key={key} len=4 hex=00000000\n')
        self.assertTrue(witness.fail_marker_problems(text))

    def test_other_unverified_reasons_stay_fatal(self):
        text = self.no_sqlite_console().replace('reason=no-sqlite3',
                                                'reason=rows-mismatch')
        self.assertTrue(witness.fail_marker_problems(text))

    def test_sha256_rct_proof_is_a_positive_declaration(self):
        # The shipped rootfs has no sqlite3; the hook compares the staged RCT
        # to the host-verified B9 fixture by sha256 instead.
        line = (f'NAC_PCL_FIXTURE_RCT_UNIT unit={contract.SETTINGS_UNIT} rows=3 '
                f'responsible={contract.SETTINGS_UNIT} proof=sha256-eq-source '
                f'sha256={"a" * 64}')
        text = self.good_console().replace(
            f'NAC_PCL_FIXTURE_RCT_UNIT unit={contract.SETTINGS_UNIT} rows=3 '
            f'responsible={contract.SETTINGS_UNIT}', line)
        self.assertIn(line, text)
        self.assertEqual([], witness.marker_problems(text))
        self.assertEqual([], witness.fail_marker_problems(text))

    def test_sha256_mismatch_stays_fatal(self):
        text = ('NAC_PCL_FIXTURE_RCT_UNVERIFIED path=/x '
                'reason=sha256-mismatch staged=aa source=bb')
        self.assertTrue(witness.fail_marker_problems(text))

    def test_shipped_identity_is_required_even_with_rct_unit(self):
        # The seeder is our own preload; only the app's DLT line proves the
        # shipped Settings process uses the unit.
        text = self.good_console().replace(
            f'pclInitLibrary => Application: {contract.SETTINGS_UNIT}', '')
        self.assertTrue(any('identity' in p
                            for p in witness.marker_problems(text)))


class PixelContract(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='nac-b9-ev-'))
        self.step = self.tmp / '01-SETTINGS_0003SkinLogic'
        self.step.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def publish(self, rgb, *, proof=None, dims=None):
        width, height = dims or (witness.WHD_W, witness.WHD_H)
        ppm = self.step / 'screen.ppm'
        write_ppm(ppm, rgb, width, height)
        (self.step / 'screen.png').write_bytes(b'\x89PNG\r\n\x1a\n')
        digest = hashlib.sha256(rgb).hexdigest()
        (self.step / 'screen.json').write_text(json.dumps({
            'screen': 'HMIApplications/Settings/qml/SettingsHMILib/SETTINGS_0003SkinLogic.qml',
            'pixel_proof': {'source': 'glReadPixels', 'sha256': proof or digest,
                            'w': width, 'h': height}}))
        return digest

    def test_raw_tour_primary_uses_no_sidebar(self):
        frame = bytearray(blank_frame())
        for y in range(300, 310):
            offset = (y * 1920 + 740) * 3
            frame[offset:offset+90] = bytes([150]) * 90
        region = witness.STATUS_REGION_APP
        self.assertEqual(0, witness.region_stats(frame, 1920, 720, region)['ink'])
        self.assertEqual(300, witness.region_stats(frame, 1920, 720, region, raw_app=True)['ink'])
        self.assertEqual(0, witness.region_stats(frame, 1920, 720, raw_app=True)['ink'])

    def test_text_region_is_measured_and_found(self):
        self.publish(frame_with_text())
        stats = witness.region_stats(frame_with_text(), witness.WHD_W, witness.WHD_H)
        self.assertTrue(witness.text_ok(stats), stats)
        self.assertEqual(list(witness.NAME_REGION_APP), stats['region_app'])
        self.assertEqual(witness.NAME_REGION_APP[0] + witness.SIDEBAR,
                         stats['region_whd'][0])

    def test_blank_frame_has_no_name_text(self):
        stats = witness.region_stats(blank_frame(), witness.WHD_W, witness.WHD_H)
        self.assertEqual(0, stats['ink'])
        self.assertFalse(witness.text_ok(stats))

    def test_full_white_block_is_not_text(self):
        # a solid white rectangle is not an anti-aliased label
        stats = witness.region_stats(frame_with_text((255, 255, 255)),
                                     witness.WHD_W, witness.WHD_H)
        self.assertGreater(stats['ink'], 0)
        self.assertFalse(witness.text_ok(stats), stats)

    def test_name_row_label_distinguishes_empty_from_missing(self):
        blank = blank_frame()
        name_blank = witness.region_stats(blank, witness.WHD_W, witness.WHD_H)
        status_blank = witness.region_stats(blank, witness.WHD_W, witness.WHD_H,
                                            witness.STATUS_REGION_APP)
        # nothing rendered at all: a missing label, not an empty one
        self.assertEqual('missing',
                         witness.name_row_label(name_blank, status_blank))
        status_text = witness.region_stats(frame_with_status_text(),
                                           witness.WHD_W, witness.WHD_H,
                                           witness.STATUS_REGION_APP)
        self.assertGreater(status_text['ink'], 0)
        # the primary panel is up (status row renders) but the name is blank
        self.assertEqual('empty', witness.name_row_label(name_blank, status_text))
        name_text = witness.region_stats(frame_with_text(), witness.WHD_W, witness.WHD_H)
        self.assertEqual('text', witness.name_row_label(name_text, status_text))
        solid = witness.region_stats(frame_with_text((255, 255, 255)),
                                     witness.WHD_W, witness.WHD_H)
        self.assertEqual('unreadable',
                         witness.name_row_label(solid, status_text))

    def test_wrong_dimensions_rejected(self):
        with self.assertRaises(ValueError):
            witness.region_stats(blank_frame(), 800, 480)


class VerdictContract(PixelContract):
    def run_verdict(self, console_lines='', rgb=None, require_text=True):
        if console_lines:
            (self.tmp / 'console-final.log').write_text(console_lines)
        if rgb is not None:
            self.publish(rgb)
        return witness.verdict(self.tmp, require_text=require_text)

    def test_missing_everything_is_no_claim(self):
        result = self.run_verdict()
        self.assertEqual('NO_CLAIM', result['status'])
        self.assertTrue(any('console' in r for r in result['reasons']))
        self.assertTrue(any('Settings frame' in r for r in result['reasons']))
        self.assertFalse(result['vehicle_tested'])
        self.assertFalse(result['installable'])

    def test_green_evidence_passes(self):
        result = self.run_verdict(MarkerContract.good_console(self),
                                  frame_with_text())
        self.assertEqual('PASS', result['status'], result['reasons'])
        self.assertEqual(list(contract.PROFILE_NAME_KEYS), result['keys'])

    def test_tampered_raw_frame_rejected(self):
        self.publish(frame_with_text())
        self.publish(frame_with_text(), proof='0' * 64)
        (self.tmp / 'console-final.log').write_text(MarkerContract.good_console(self))
        result = witness.verdict(self.tmp)
        self.assertEqual('NO_CLAIM', result['status'])
        self.assertTrue(any('sha256' in r for r in result['reasons']), result['reasons'])

    def test_blank_name_row_rejected(self):
        result = self.run_verdict(MarkerContract.good_console(self), blank_frame())
        self.assertEqual('NO_CLAIM', result['status'])
        self.assertTrue(any('name row' in r for r in result['reasons']), result['reasons'])

    def test_blank_name_row_with_live_status_is_named_empty(self):
        result = self.run_verdict(MarkerContract.good_console(self),
                                  frame_with_status_text())
        self.assertEqual('NO_CLAIM', result['status'])
        self.assertEqual('empty', result['pixels']['name_row']['label'])
        self.assertTrue(any('label empty' in r for r in result['reasons']),
                        result['reasons'])

    def test_missing_ppm_is_no_claim(self):
        self.publish(frame_with_text())
        (self.step / 'screen.ppm').unlink()
        (self.tmp / 'console-final.log').write_text(MarkerContract.good_console(self))
        result = witness.verdict(self.tmp)
        self.assertEqual('NO_CLAIM', result['status'])
        self.assertTrue(any('raw frame' in r for r in result['reasons']))

    def test_read_ppm_roundtrip(self):
        self.publish(frame_with_text())
        parsed = read_ppm(self.step / 'screen.ppm')
        self.assertIsNotNone(parsed)
        self.assertEqual((witness.WHD_W, witness.WHD_H), parsed[:2])


class SummaryFrameProof(unittest.TestCase):
    """A plain six-tile run has no per-PNG sidecar: summary.json is the proof.

    Only the Settings *open* capture named by `detail.settings.frame` may be
    reused, and only while the summary agrees with the artifact (stream, open,
    dimensions, path, hash) and is not stale. A summary that disagrees is a
    NO-CLAIM; it is never silently ignored when it is the only proof. Ink on
    the name row stays a separate heuristic - it is not glyph text and no test
    here equates the two.
    """

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='nac-b9-sum-'))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def publish(self, rgb, *, frame=True, stream='settings', open_=True,
                sha=None, png=None, ppm=None, summary_evidence=True,
                summary_after=True, sidecar_proof=None):
        png_path = self.tmp / '01-settings-open.png'
        ppm_path = self.tmp / '01-settings-open.ppm'
        write_ppm(ppm_path, rgb)
        png_path.write_bytes(b'\x89PNG\r\n\x1a\n')
        if sidecar_proof is not None:
            (self.tmp / '01-settings-open.json').write_text(json.dumps({
                'pixel_proof': {'source': 'glReadPixels',
                                'sha256': sidecar_proof}}))
        digest = hashlib.sha256(rgb).hexdigest()
        if frame:
            info = {'nonblack': 0, 'w': witness.WHD_W, 'h': witness.WHD_H,
                    'stream': stream, 'sequence': 7, 'sha256': sha or digest,
                    'png': str(png if png is not None else png_path),
                    'ppm': str(ppm if ppm is not None else ppm_path)}
            summary = {'tiles': ['settings'], 'pass': True,
                       'detail': {'settings': {'open': open_, 'frame': info}},
                       'evidence': (str(self.tmp) if summary_evidence
                                    else '/elsewhere')}
            path = self.tmp / 'summary.json'
            path.write_text(json.dumps(summary))
            if not summary_after:
                old = min(png_path.stat().st_mtime,
                          ppm_path.stat().st_mtime) - 10
                os.utime(path, (old, old))
        return png_path, ppm_path, digest

    def run_verdict(self, rgb=None, **kw):
        if rgb is not None:
            self.publish(rgb, **kw)
        (self.tmp / 'console-final.log').write_text(good_console())
        return witness.verdict(self.tmp)

    def assert_no_claim(self, result, needle):
        self.assertEqual('NO_CLAIM', result['status'], result['reasons'])
        self.assertTrue(any(needle in r for r in result['reasons']),
                        (needle, result['reasons']))

    def test_summary_proof_replaces_the_missing_sidecar(self):
        self.assertFalse((self.tmp / '01-settings-open.json').exists())
        result = self.run_verdict(frame_with_text())
        self.assertEqual('PASS', result['status'], result['reasons'])
        self.assertEqual('summary.json detail.settings.frame',
                         result['pixels']['proof_source'])

    def test_open_capture_is_preferred_over_home(self):
        for name in ('01-settings-home.png', '01-settings-open.png'):
            (self.tmp / name).write_bytes(b'\x89PNG\r\n\x1a\n')
        found = witness.find_settings_png(self.tmp)
        self.assertEqual('01-settings-open.png', found[0].name)

    def test_no_sqlite3_run_with_summary_proof_passes(self):
        # both B9 checker fixes together: the guest could not read the RCT
        # back, but the exact 3-key PCL read-back and the summary frame do.
        self.publish(frame_with_text())
        (self.tmp / 'console-final.log').write_text(
            MarkerContract.no_sqlite_console(self))
        result = witness.verdict(self.tmp)
        self.assertEqual('PASS', result['status'], result['reasons'])

    def test_relative_summary_paths_name_the_artifacts(self):
        result = self.run_verdict(
            frame_with_text(), png=Path('01-settings-open.png'),
            ppm=Path('01-settings-open.ppm'))
        self.assertEqual('PASS', result['status'], result['reasons'])

    def test_summary_without_a_frame_is_no_proof(self):
        self.assert_no_claim(self.run_verdict(frame_with_text(), frame=False),
                             'no trusted pixel proof')

    def test_wrong_stream_is_no_claim(self):
        self.assert_no_claim(
            self.run_verdict(frame_with_text(), stream='media'), 'stream')

    def test_closed_tile_is_no_claim(self):
        self.assert_no_claim(
            self.run_verdict(frame_with_text(), open_=False), 'did not open')

    def test_summary_for_another_png_is_no_proof(self):
        self.assert_no_claim(
            self.run_verdict(frame_with_text(), png=self.tmp / 'other.png'),
            'no trusted pixel proof')

    def test_summary_hash_mismatch_is_no_claim(self):
        self.assert_no_claim(
            self.run_verdict(frame_with_text(), sha='0' * 64), 'sha256')

    def test_stale_summary_is_no_claim(self):
        self.assert_no_claim(
            self.run_verdict(frame_with_text(), summary_after=False), 'stale')

    def test_summary_of_another_evidence_dir_is_no_claim(self):
        self.assert_no_claim(
            self.run_verdict(frame_with_text(), summary_evidence=False),
            'belongs to')

    def test_agreeing_sidecar_and_summary_pass(self):
        rgb = frame_with_text()
        self.publish(rgb, sidecar_proof=hashlib.sha256(rgb).hexdigest())
        result = self.run_verdict()
        self.assertEqual('PASS', result['status'], result['reasons'])

    def test_conflicting_sidecar_is_no_claim(self):
        self.assert_no_claim(
            self.run_verdict(frame_with_text(), sidecar_proof='0' * 64),
            'conflicting pixel proofs')

    def test_unrelated_summary_is_ignored_with_a_valid_sidecar(self):
        rgb = frame_with_text()
        self.publish(rgb, png=self.tmp / 'other.png',
                     sidecar_proof=hashlib.sha256(rgb).hexdigest())
        result = self.run_verdict()
        self.assertEqual('PASS', result['status'], result['reasons'])

    def test_tampered_ppm_with_matching_summary_is_no_claim(self):
        png, ppm, digest = self.publish(frame_with_text())
        write_ppm(ppm, blank_frame())
        (self.tmp / 'console-final.log').write_text(good_console())
        result = witness.verdict(self.tmp)
        self.assert_no_claim(result, 'sha256')


class CommandContract(unittest.TestCase):
    def test_printed_lane_command_is_gated_once_and_opt_in(self):
        run, check = witness.print_command('7')
        # screen_tour_witness gates its own six_tile_witness child; a second
        # outer gate would wait for the same slot.
        self.assertNotIn('qemu_gate.sh', run)
        self.assertIn('python3 -u tools/screen_tour_witness.py', run)
        self.assertIn('NAC_QEMU_SLOT_PREF=7', run)
        self.assertIn('NAC_QEMU_SLOTS=10', run)
        self.assertIn('NAC_RT_STREAM_PARK=0', run)
        self.assertIn('NAC_RT_PCL_PROFILE_NAMES=1', run)
        self.assertIn('NAC_RT_PCL_FIXTURE=1', run)
        # the shipped PCL identity line is a DLT log; DLT must be on to see it
        self.assertIn('NAC_RT_DLT=1', run)
        self.assertIn('NAC_RT_APP_SERVICES=1', run)
        self.assertIn('--screen SETTINGS_0014SkinLogic.qml', run)
        self.assertIn('/tmp/nac-set-b9-7', run)          # short evidence path
        self.assertIn('settings_b9_witness.py --evidence', check)

    def test_tour_screen_is_a_committed_reviewed_route(self):
        import screen_tour_witness as tour
        manifest = json.loads((REPO / 'tools' / 'screen_tour_manifest.json').read_text())
        path = tour.route(manifest, tour.match_screen(manifest['screens'],
                                                      'SETTINGS_0014SkinLogic.qml'))
        # The route starts at the app's real primary panel (the Settings tile
        # raises SETTINGS_0003), enters the Options secondary panel from its
        # bottom-left "Secondary access" button (requestShow(prScreenID_Z1_11)),
        # and only then clicks Combine Perso (requestShow(prScreenID_Z1_55)).
        # The old SETTINGS_0006 row repeated the carousel tile click, so the
        # first step waited for a screen that click could never raise.
        self.assertEqual(['SETTINGS_0003SkinLogic.qml', 'SETTINGS_0006SkinLogic.qml',
                          'SETTINGS_0014SkinLogic.qml'],
                         [Path(row['qml']).name for row, _ in path])
        self.assertEqual('existing_tile_route', path[0][1]['status'])
        self.assertEqual([568, 600], path[0][1]['xy'])
        self.assertEqual('requestShow(prScreenID_Z1_11)', path[1][1]['action'])
        self.assertEqual([432, 670], path[1][1]['xy'])
        self.assertEqual('requestShow(prScreenID_Z1_55)', path[2][1]['action'])
        self.assertEqual([960, 540], path[2][1]['xy'])
        self.assertEqual('no_datetime', path[2][1]['xy_attempts'][0]['placement'])


if __name__ == '__main__':
    unittest.main()
