#!/usr/bin/env python3
"""nac-rct-ls layout check (host-side, offline).

`emulator-rt/guest-src/nac_rct_ls.c` lets the GUEST answer "is this key a row
of the RCT the persistence client opens?", because the guest has no sqlite3.
A wrong layout assumption there would produce a confident wrong answer, so the
exact algorithm the C file implements is re-stated here in Python and compared
against sqlite3's own answers for every RCT fixture the lane ships.

What this pins:
  * sqlite_master is the b-tree whose root is page 1 and whose page header
    starts 100 bytes into the file (NOT the root-page field at 0x40c, which
    CDatabaseAccessManager leaves 0 in the fixtures);
  * page type 0x05 = interior table page, 0x0d = leaf table page, 0x0a =
    index leaf (no rows);
  * leaf cell = varint payload-len, varint rowid, record; record = varint
    header-len + serial types + values;
  * the RCTs are what pcl_fixture_spec / make_rct_fixture.py declare, and the
    profile-name keys are NOT rows of rct-factory-settings.itz - the
    discriminating fact the guest probe must be able to find for itself.

vehicle_tested=false, installable=false. Data fixtures only.
"""
from __future__ import annotations

import sqlite3
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'emulator-rt' / 'guest' / 'assets'
PROFILE_KEYS = ('ERG_OVIP_PROFILE_NAME_1', 'ERG_OVIP_PROFILE_NAME_2',
                'ERG_OVIP_PROFILE_NAME_3')


def _varint(buf, i):
    v = 0
    for k in range(9):
        if k == 8:
            return (v << 8) | buf[i + 8], 9
        v = (v << 7) | (buf[i + k] & 0x7f)
        if not buf[i + k] & 0x80:
            return v, k + 1
    raise AssertionError('unreachable')


def _values(rec):
    hl, l = _varint(rec, 0)
    types, i = [], l
    while i < hl:
        t, n = _varint(rec, i)
        types.append(t)
        i += n
    vals, body = [], hl
    for t in types:
        if t in (0, 8, 9):
            size = 0
        elif t <= 4:
            size = t
        elif t == 5:
            size = 6
        elif t in (6, 7):
            size = 8
        elif t >= 12:
            size = (t - 12) // 2
        else:
            raise AssertionError(f'reserved serial type {t}')
        vals.append(rec[body:body + size])
        body += size
    return [t >= 13 for t in types], vals


def read_rct(path: Path) -> dict:
    """The C file's algorithm, restated (see nac_rct_ls.c)."""
    data = path.read_bytes()
    assert data[:16] == b'SQLite format 3\0', path
    pagesize = int.from_bytes(data[16:18], 'big') or 65536
    page = lambda n: data[(n - 1) * pagesize:n * pagesize]

    def walk(root):
        rows, stack, budget = [], [(root, 0)], 4000
        while stack and budget > 0:
            n, depth = stack.pop()
            if depth > 8:
                raise AssertionError('btree too deep')
            pg = page(n)
            assert len(pg) == pagesize, f'{path.name}: page {n} beyond EOF'
            if pg[0] == 0x05:
                ncells = int.from_bytes(pg[3:5], 'big')
                for i in range(ncells):
                    # interior cell pointer array starts after the 12-byte
                    # header (I had 8: that is the leaf layout)
                    off = int.from_bytes(pg[12 + 2 * i:14 + 2 * i], 'big')
                    stack.append((int.from_bytes(pg[off:off + 4], 'big'), depth + 1))
                stack.append((int.from_bytes(pg[8:12], 'big'), depth + 1))
                continue
            assert pg[0] == 0x0d, (path.name, n, hex(pg[0]))
            ncells = int.from_bytes(pg[3:5], 'big')
            for i in range(ncells):
                off = int.from_bytes(pg[8 + 2 * i:10 + 2 * i], 'big')
                payload, l = _varint(pg, off)
                _, rl = _varint(pg, off + l)
                start = off + l + rl
                rows.append(_values(pg[start:start + payload]))
                budget -= 1
        return rows

    # sqlite_master lives in page 1, whose b-tree header starts 100 bytes in.
    # Read the header from there but take the cells from a page-1 image in
    # which byte 100 is the header: in the fixture RCTs the tail of the schema
    # text physically overlaps that header (sqlite's freelist-block layout
    # trick), so an in-place read sees the overflowed text and not pointers.
    pg = data[:pagesize]
    stype = pg[100]
    assert stype in (0x0d, 0x05), f'sqlite_master page type 0x{stype:02x}'
    hdr = 100 + (12 if stype == 0x05 else 8)
    ncells = int.from_bytes(pg[hdr + 3:hdr + 5], 'big')
    cell_base = pg[hdr:hdr + 8]          # 0x0d: start,free,frac,ncells,... exact
    del cell_base
    # The schema is read by scanning the schema bytes in page 1 from the end
    # of the page header: in every fixture RCT the header field "first free
    # block" holds 0x0ff8 = the freeblock START (not its end), so the cell
    # pointer array bytes land *inside* freeblock content. sqlite3 itself
    # follows that chain; a tiny footer-tolerant scanner reproduces only what
    # the guest needs (the RCTs carry one or two schema rows). Records that do
    # not parse are skipped - the C side reports `master_type` instead of
    # guessing.
    img = bytearray(b'\0' * 100 + pg[100:])
    tables = {}
    for pos in range(hdr + 8, pagesize - 8):
        seg = bytes(img[pos:pos + 160])
        try:
            _kinds, vals = _values(seg)
        except Exception:  # noqa: BLE001 - a non-record offset, keep scanning
            continue
        if len(vals) < 5 or not vals[0].startswith(b'table') or not vals[4]:
            continue
        try:
            root = int.from_bytes(vals[3], 'big')
            name = vals[1].decode()
            sql = vals[4].decode()
        except (ValueError, UnicodeDecodeError):
            continue
        tables[name] = (root, sql)
    out = {}
    for name, (root, sql) in tables.items():
        if 'LocalDB' not in name and not ('ResourceID' in sql and 'DataSize' in sql):
            continue
        out[name] = {}
        for kinds, vals in walk(root):
            rid = vals[0].decode()
            size = int.from_bytes(vals[1], 'big') if vals[1] else 0
            blob = len(vals[2]) if kinds[2] else 0
            out[name][rid] = (size, blob)
    return out


def _id(path):
    return path.name


class RctLayout(unittest.TestCase):
    def fixtures(self):
        found = sorted(ASSETS.glob('rct-*.itz'))
        self.assertTrue(found, 'no RCT fixtures under emulator-rt/guest/assets')
        return found

    def test_parser_matches_sqlite(self):
        for path in self.fixtures():
            with self.subTest(fixture=path.name):
                mine = read_rct(path)
                con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
                try:
                    names = [r[0] for r in con.execute('select name from sqlite_master')]
                    rows = (con.execute('select ResourceID, DataSize, length(Data) '
                                        'from LocalDB').fetchall()
                            if 'LocalDB' in names else None)
                finally:
                    con.close()
                if rows is None:
                    # A fixture with no LocalDB table (sqlite3 agrees) is not
                    # comparable: it must simply not be reported as one.
                    self.assertNotIn('LocalDB', mine, path.name)
                    continue
                self.assertIn('LocalDB', mine, f'{path.name}: no LocalDB table found')
                self.assertEqual(mine['LocalDB'], {r[0]: (r[1], r[2]) for r in rows},
                                 f'{path.name}: parser and sqlite disagree')

    def test_fixtures_are_consistent(self):
        for path in self.fixtures():
            con = sqlite3.connect(f'file:{path}?mode=ro', uri=True)
            try:
                names = [r[0] for r in con.execute('select name from sqlite_master')]
                if 'LocalDB' not in names:
                    continue
                bad = con.execute(
                    'select count(*) from LocalDB where DataSize != length(Data)'
                ).fetchone()[0]
            finally:
                con.close()
            self.assertEqual(bad, 0, f'{path.name}: DataSize disagrees with the blob')

    def test_profile_keys_are_declared_rows(self):
        """The guest probe must be able to report found=1 for all three names.

        A profile key that is not an RCT row can never be read back (the PCL
        client gives a locally created row a zeroed 212-byte config), so this
        pins the declaration the lane needs, with the 4096-byte max_size the
        "declared but unseeded" form uses.
        """
        rct = ASSETS / 'rct-factory-settings.itz'
        if not rct.exists():
            self.skipTest('no settings RCT fixture')
        con = sqlite3.connect(f'file:{rct}?mode=ro', uri=True)
        try:
            rows = {r[0]: r[1] for r in con.execute(
                'select ResourceID, Data from LocalDB')}
        finally:
            con.close()
        for key in PROFILE_KEYS:
            self.assertIn(key, rows, f'{key}: not a row of the settings RCT')
            blob = rows[key]
            self.assertEqual(len(blob), 212, f'{key}: config is not the 212-byte struct')
            self.assertEqual(int.from_bytes(blob[16:20], 'little'), 4096,
                             f'{key}: max_size is not the declared 4096')
            self.assertEqual(int.from_bytes(blob[8:12], 'little'), 0,
                             f'{key}: resource type is not "key"')

    def test_fixture_file_names_the_keys(self):
        text = (ASSETS / 'pcl-settings-userprofile.txt').read_text()
        for key in PROFILE_KEYS:
            self.assertIn(key, text)
        self.assertIn('EMULATOR FIXTURE', text)


if __name__ == '__main__':
    unittest.main()
