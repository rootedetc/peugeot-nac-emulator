#!/usr/bin/env python3
"""Offline tests for tools/log_window.py (synthetic files, no QEMU, no Tk)."""
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import log_window as lw  # noqa: E402


class FileTailerTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / 'console.log'

    def tearDown(self):
        self._tmp.cleanup()

    def test_missing_file_is_empty(self):
        tailer = lw.FileTailer(self.path)
        self.assertEqual(tailer.read_new(), [])
        self.assertEqual(tailer.read_new(), [])

    def test_appended_lines(self):
        self.path.write_text('one\ntwo\n')
        tailer = lw.FileTailer(self.path)
        self.assertEqual(tailer.read_new(), ['one', 'two'])
        self.assertEqual(tailer.read_new(), [])
        with self.path.open('a') as handle:
            handle.write('three\n')
        self.assertEqual(tailer.read_new(), ['three'])

    def test_partial_line_is_held(self):
        self.path.write_text('par')
        tailer = lw.FileTailer(self.path)
        self.assertEqual(tailer.read_new(), [])
        with self.path.open('a') as handle:
            handle.write('tial\nnext')
        self.assertEqual(tailer.read_new(), ['partial'])
        with self.path.open('a') as handle:
            handle.write('\n')
        self.assertEqual(tailer.read_new(), ['next'])

    def test_truncation_restarts(self):
        self.path.write_text('aaa\nbbb\n')
        tailer = lw.FileTailer(self.path)
        self.assertEqual(tailer.read_new(), ['aaa', 'bbb'])
        self.path.write_text('c\n')
        self.assertEqual(tailer.read_new(), ['c'])
        self.assertEqual(tailer.truncations, 1)

    def test_from_end_skips_existing(self):
        self.path.write_text('old\n')
        tailer = lw.FileTailer(self.path, from_start=False)
        self.assertEqual(tailer.read_new(), [])
        with self.path.open('a') as handle:
            handle.write('new\n')
        self.assertEqual(tailer.read_new(), ['new'])

    def test_crlf_is_normalised(self):
        self.path.write_bytes(b'a\r\nb\r\n')
        tailer = lw.FileTailer(self.path)
        self.assertEqual(tailer.read_new(), ['a', 'b'])


class MultiplexerTest(unittest.TestCase):
    def test_tags_route_to_tabs(self):
        mux = lw.LogMultiplexer()
        lines = [
            'NAC_RT_BOOT_READY',
            '[[HMI]] QML engine started',
            '[[TILE:media.log]] NAC_TILE_APP_START',
            '[[TILES]] launch media',
            '[[DBUS]] method call sgnShowMainScreen',
            '[[MASTER]] master ready',
            '[[UNKNOWN]] not a configured source',
        ]
        for line in lines:
            mux.feed(line)
        self.assertEqual(mux.console_count, len(lines))
        self.assertEqual(mux.lines('Console')[0], 'NAC_RT_BOOT_READY')
        self.assertEqual(mux.lines('HMI'), ['QML engine started'])
        self.assertEqual(mux.lines('Tiles'),
                         ['NAC_TILE_APP_START', 'launch media'])
        self.assertEqual(mux.lines('D-Bus'), ['method call sgnShowMainScreen'])
        self.assertEqual(mux.lines('Master'), ['master ready'])
        # An unknown tag never leaks into another tab.
        self.assertEqual(mux.lines('AFW'), [])
        self.assertEqual(mux.lines('DLT'), [])

    def test_untagged_lines_stay_in_console_only(self):
        mux = lw.LogMultiplexer()
        mux.feed('plain line')
        self.assertEqual(mux.lines('Console'), ['plain line'])
        for name in ('HMI', 'Tiles', 'D-Bus'):
            self.assertEqual(mux.lines(name), [])

    def test_buffers_are_bounded(self):
        mux = lw.LogMultiplexer(max_lines=10)
        for i in range(30):
            mux.feed(f'[[HMI]] line {i}')
        self.assertEqual(len(mux.lines('HMI')), 10)
        self.assertEqual(mux.lines('HMI')[-1], 'line 29')
        self.assertEqual(mux.counts['HMI'], 30)

    def test_required_sources_exist(self):
        names = {name for name, _p, _f in lw.DEFAULT_SOURCES}
        self.assertTrue({'HMI', 'Tiles', 'D-Bus'} <= names)

    def test_tag_parser(self):
        self.assertEqual(lw.ParsedLine.parse('[[TILE:nav.log]] body').tag,
                         'TILE:nav.log')
        self.assertIsNone(lw.ParsedLine.parse('no tag').tag)
        self.assertEqual(lw.ParsedLine.parse('[[HMI]] ').body, '')


class ColourTest(unittest.TestCase):
    def test_levels(self):
        self.assertIn('error', lw.line_tags('ERROR: boom'))
        self.assertIn('error', lw.line_tags('rc=139'))
        self.assertIn('warn', lw.line_tags('warning: slow'))
        self.assertIn('marker', lw.line_tags('NAC_RT_CAROUSEL_READY'))
        self.assertEqual(lw.line_tags('plain text'), [])


class DumpModeTest(unittest.TestCase):
    def test_dump_reads_existing_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            console = Path(tmp) / 'console.log'
            console.write_text('[[HMI]] hello\nraw\n')
            # _dump_mode is time-bounded; 0.3 s is enough for the first poll.
            import contextlib
            import io
            sink = io.StringIO()
            with contextlib.redirect_stdout(sink):
                rc = lw._dump_mode(console, from_end=False, seconds=0.3)
            self.assertEqual(rc, 0)
            self.assertIn('[HMI] hello', sink.getvalue())
            self.assertIn('raw', sink.getvalue())


if __name__ == '__main__':
    unittest.main()
