#!/usr/bin/env python3
"""Fail-closed tests for tools/frame_provenance.py (offline, synthetic).

No QEMU, no guest, no firmware, no repo evidence is written.  Every case
builds a tiny 8x8 PNG/PPM/console run in a temporary directory, then breaks
exactly one provenance property and asserts that the verifier refuses it.

The cases are grouped by the contract they protect:

* decoders: PNG chunk CRC/zlib/filter/IEND/trailing bytes, palette/gray/RGBA,
  strict P6 PPM, command-echo marker filtering;
* recorder: one run id per directory, capture chain, capture-time bounds,
  console prefix and marker offsets, optional PPM equality;
* verifier: missing/corrupt/stale/wrong-run images, broken chain, duplicate
  ids, summary linkage, path traversal, G8 drawn-page markers, and CLI exit;
* legacy evidence: pre-contract evidence without run.json is unlinked and
  fails closed instead of being trusted.
"""
from __future__ import annotations

import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import frame_provenance as fp  # noqa: E402

TOOL = ROOT / 'tools' / 'frame_provenance.py'
SIZE = (8, 8)


def default_console() -> bytes:
    return (
        'guest boot\r\n'
        'NAC_RT_BRIDGE_LOADED\r\n'
        'NAC_RT_GLDIAG swap#0 draw_fb=0 read_fb=0 exposed=1 '
        'renderer=Gallium 0.4 on softpipe\r\n'
        'NAC_RT_STREAM_CONNECTED=10.0.2.2:5556\r\n'
        'NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml\r\n'
    ).encode()


def rgb8(seed: int = 1) -> bytes:
    return bytes((x * 7 + y * 13 + seed) & 0xFF
                 for y in range(SIZE[1]) for x in range(SIZE[0]) for _ in range(3))


def codes(report: dict) -> set[str]:
    return {p['code'] for p in report.get('problems', [])}


class FrameTestBase(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory(prefix='frame-provenance-test-')
        self.base = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    # -- builders ----------------------------------------------------------

    def make_run(self, name: str = 'run', *, width=8, height=8,
                 rgb: bytes | None = None, console: bytes | None = None,
                 captures: int = 1, ppms: bool = True, pass_: bool = True,
                 summary: bool = True, require_markers: bool = True,
                 summary_mutator=None) -> Path:
        base = self.base / name
        evidence = base / 'evidence' / 'run1'
        evidence.mkdir(parents=True)
        live = base / 'live-console.log'
        live.write_bytes(default_console() if console is None else console)
        rec = fp.RunRecorder(evidence, witness='frame_provenance_test',
                             tiles=['media'])
        rec.start()
        payloads = []
        for index in range(captures):
            value = (rgb8(index + 1) if rgb is None else rgb)
            png = evidence / f'frame{index}.png'
            ppm = evidence / f'frame{index}.ppm'
            png.write_bytes(fp.encode_png(width, height, value))
            ppm.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + value)
            rec.capture(
                png, ppm_path=(ppm if ppms else None), stream='media',
                sequence=index, console_path=live,
                require_markers=require_markers)
            payloads.append(value)
        if summary:
            detail = {}
            if captures:
                first = payloads[0]
                detail['media'] = {'open': True, 'frame': {
                    'w': width, 'h': height, 'stream': 'media', 'sequence': 0,
                    'sha256': fp.sha256_bytes(first), 'png': 'frame0.png',
                }}
            obj = {'pass': pass_, 'detail': detail}
            if summary_mutator is not None:
                summary_mutator(obj)
            summary_path = evidence / 'summary.json'
            summary_path.write_text(json.dumps(obj))
        else:
            summary_path = None
        rec.finish(summary_path=summary_path, console_path=live,
                   pass_=pass_, tag='final')
        return evidence

    # -- mutation helpers --------------------------------------------------

    @staticmethod
    def run_path(evidence: Path) -> Path:
        return evidence / fp.RUN_FILE

    @staticmethod
    def sidecars(evidence: Path) -> list[Path]:
        return sorted(evidence.glob(f'*{fp.FRAME_SUFFIX}'))

    def mutate_run(self, evidence: Path, mutate) -> None:
        path = self.run_path(evidence)
        run = json.loads(path.read_text())
        mutate(run)
        path.write_text(json.dumps(run, indent=2, sort_keys=True) + '\n')

    def mutate_sidecar(self, evidence: Path, mutate, *, reseal=True) -> None:
        path = self.sidecars(evidence)[0]
        entry = json.loads(path.read_text())
        mutate(entry)
        path.write_text(json.dumps(entry, indent=2, sort_keys=True) + '\n')
        if reseal:
            fp._reseal_chain(evidence)

    def restamp_png(self, evidence: Path, *, rgb: bytes | None = None,
                    ppm: Path | None = None) -> None:
        png = evidence / 'frame0.png'
        fp._restamp_png_sidecar(evidence, png, rgb=rgb, ppm=ppm)

    def restamp_summary(self, evidence: Path, mutate) -> None:
        path = evidence / 'summary.json'
        obj = json.loads(path.read_text())
        mutate(obj)
        path.write_text(json.dumps(obj))
        data = path.read_bytes()
        self.mutate_run(evidence, lambda run: run.__setitem__(
            'summary', {'path': 'summary.json',
                        'sha256': fp.sha256_bytes(data),
                        'size': len(data)}))

    def verify(self, evidence: Path, **kwargs) -> dict:
        kwargs.setdefault('expected_size', SIZE)
        return fp.verify_evidence(evidence, **kwargs)


class DecoderTests(FrameTestBase):
    def test_png_rgb_roundtrip(self):
        rgb = rgb8()
        raster = fp.decode_png(fp.encode_png(8, 8, rgb))
        self.assertEqual((8, 8), (raster.width, raster.height))
        self.assertEqual(rgb, raster.rgb)
        self.assertEqual(64, fp.nonblack_count(rgb))

    def test_png_rgba_is_reduced_to_rgb(self):
        w = h = 4
        rgba = b''.join(bytes((x * 10, y * 10, 7, 128))
                        for y in range(h) for x in range(w))
        rows = b''.join(b'\x00' + rgba[y * w * 4:(y + 1) * w * 4]
                        for y in range(h))
        data = (b'\x89PNG\r\n\x1a\n'
                + fp._png_chunk(b'IHDR', struct.pack('>IIBBBBB',
                                                     w, h, 8, 6, 0, 0, 0))
                + fp._png_chunk(b'IDAT', zlib.compress(rows))
                + fp._png_chunk(b'IEND', b''))
        raster = fp.decode_png(data)
        self.assertEqual(w * h * 3, len(raster.rgb))

    def test_png_gray_and_palette_are_supported(self):
        w = h = 3
        gray = bytes((x + y) & 0xFF for y in range(h) for x in range(w))
        rows = b''.join(b'\x00' + gray[y * w:(y + 1) * w] for y in range(h))
        gray_png = (b'\x89PNG\r\n\x1a\n'
                    + fp._png_chunk(b'IHDR', struct.pack('>IIBBBBB',
                                                         w, h, 8, 0, 0, 0, 0))
                    + fp._png_chunk(b'IDAT', zlib.compress(rows))
                    + fp._png_chunk(b'IEND', b''))
        raster = fp.decode_png(gray_png)
        self.assertEqual(bytes((gray[0],) * 3), raster.rgb[:3])

        palette = b'\x01\x02\x03\x04\x05\x06'
        indexes = bytes((x + y) % 2 for y in range(h) for x in range(w))
        rows = b''.join(b'\x00' + indexes[y * w:(y + 1) * w]
                        for y in range(h))
        pal_png = (b'\x89PNG\r\n\x1a\n'
                   + fp._png_chunk(b'IHDR', struct.pack('>IIBBBBB',
                                                        w, h, 8, 3, 0, 0, 0))
                   + fp._png_chunk(b'PLTE', palette)
                   + fp._png_chunk(b'IDAT', zlib.compress(rows))
                   + fp._png_chunk(b'IEND', b''))
        raster = fp.decode_png(pal_png)
        self.assertEqual(bytes((1, 2, 3)), raster.rgb[:3])

    def test_bad_chunk_crc_is_rejected(self):
        data = bytearray(fp.encode_png(8, 8, rgb8()))
        data[40] ^= 0xFF
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_png(bytes(data))

    def test_truncated_png_is_rejected(self):
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_png(fp.encode_png(8, 8, rgb8())[:-12])

    def test_trailing_bytes_are_rejected(self):
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_png(fp.encode_png(8, 8, rgb8()) + b'junk')

    def test_interlaced_png_is_rejected(self):
        data = bytearray(fp.encode_png(8, 8, rgb8()))
        # IHDR payload starts at 16; interlace is the 13th byte.
        data[16 + 12] = 1
        data[29:33] = struct.pack('>I', zlib.crc32(bytes(data[12:29])) & 0xFFFFFFFF)
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_png(bytes(data))

    def test_16_bit_png_is_rejected(self):
        data = bytearray(fp.encode_png(8, 8, rgb8()))
        data[16 + 8] = 16
        data[29:33] = struct.pack('>I', zlib.crc32(bytes(data[12:29])) & 0xFFFFFFFF)
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_png(bytes(data))

    def test_unknown_critical_chunk_is_rejected(self):
        data = (fp.encode_png(8, 8, rgb8())[:-12]
                + fp._png_chunk(b'ZZZZ', b'bad')
                + fp._png_chunk(b'IEND', b''))
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_png(data)

    def test_ppm_roundtrip_and_strict_lengths(self):
        rgb = rgb8()
        ppm = b'P6\n8 8\n255\n' + rgb
        raster = fp.decode_ppm(ppm)
        self.assertEqual(rgb, raster.rgb)
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_ppm(ppm + b'\x00')
        with self.assertRaises(fp.FrameIntegrityError):
            fp.decode_ppm(b'P6\n8 8\n254\n' + rgb)

    def test_ppm_comments_are_allowed(self):
        rgb = rgb8()
        ppm = b'P6\n# synthetic\n8 8\n255\n' + rgb
        self.assertEqual(rgb, fp.decode_ppm(ppm).rgb)

    def test_provenance_markers_ignore_command_echoes(self):
        console = (
            b'$ grep -aE "NAC_RT_BRIDGE_LOADED|NAC_RT_GLDIAG swap#" app.log\r\n'
            b'NAC_RT_GLDIAG swap#2 draw_fb=0 read_fb=0 exposed=1 '
            b'renderer=Gallium 0.4 on softpipe\r\n'
        )
        records = fp.marker_records(console)
        self.assertTrue(fp._has_provenance(records))
        self.assertEqual(1, len(records))


class RecorderTests(FrameTestBase):
    def test_start_writes_run_and_refuses_reuse(self):
        ev = self.base / 'evidence'
        rec = fp.RunRecorder(ev, witness='test')
        run = rec.start()
        self.assertEqual(fp.RUN_SCHEMA, run['schema'])
        self.assertTrue((ev / fp.RUN_FILE).is_file())
        with self.assertRaises(fp.FrameIntegrityError):
            fp.RunRecorder(ev, witness='test').start()

    def test_capture_and_finish_seal_hashes_and_chain(self):
        ev = self.make_run()
        run = json.loads((ev / fp.RUN_FILE).read_text())
        entry = json.loads(self.sidecars(ev)[0].read_text())
        self.assertEqual(run['run_id'], entry['run_id'])
        self.assertEqual(fp.CHAIN_ZERO, entry['prev_capture_sha256'])
        self.assertEqual(0, entry['capture_index'])
        self.assertEqual('console.log', entry['console']['path'])
        self.assertEqual(1, run['frame_count'])
        self.assertEqual(fp.sha256_bytes((ev / fp.CONSOLE_FILE).read_bytes()),
                         run['console']['sha256'])
        self.assertEqual(64, len(run['capture_chain_sha256']))

    def test_capture_refuses_missing_png(self):
        ev = self.base / 'evidence'
        rec = fp.RunRecorder(ev, witness='test')
        rec.start()
        with self.assertRaises(fp.FrameIntegrityError):
            rec.capture(ev / 'nope.png', stream='media', sequence=0)

    def test_capture_refuses_png_ppm_disagreement(self):
        ev = self.base / 'evidence'
        rec = fp.RunRecorder(ev, witness='test')
        rec.start()
        png = ev / 'frame.png'
        png.write_bytes(fp.encode_png(8, 8, rgb8()))
        ppm = ev / 'frame.ppm'
        ppm.write_bytes(b'P6\n8 8\n255\n' + bytes(8 * 8 * 3))
        with self.assertRaises(fp.FrameIntegrityError):
            rec.capture(png, ppm_path=ppm, stream='media', sequence=0,
                        console_path=self.base / 'console.log',
                        require_markers=False)

    def test_capture_refuses_missing_provenance_marker(self):
        ev = self.base / 'evidence'
        rec = fp.RunRecorder(ev, witness='test')
        rec.start()
        png = ev / 'frame.png'
        png.write_bytes(fp.encode_png(8, 8, rgb8()))
        console = self.base / 'console.log'
        console.write_bytes(b'boot\r\nNAC_HMI_TRACE requestShow name=x\r\n')
        with self.assertRaises(fp.FrameIntegrityError):
            rec.capture(png, stream='media', sequence=0, console_path=console)

    def test_capture_refuses_drawn_page_marker(self):
        ev = self.base / 'evidence'
        rec = fp.RunRecorder(ev, witness='test')
        rec.start()
        png = ev / 'frame.png'
        png.write_bytes(fp.encode_png(8, 8, rgb8()))
        console = self.base / 'console.log'
        console.write_bytes(default_console() + b'NAC_PAYLOAD_MENU_ENABLED\r\n')
        with self.assertRaises(fp.FrameIntegrityError):
            rec.capture(png, stream='media', sequence=0, console_path=console)

    def test_capture_refuses_stale_time(self):
        ev = self.base / 'evidence'
        rec = fp.RunRecorder(ev, witness='test')
        rec.start()
        png = ev / 'frame.png'
        png.write_bytes(fp.encode_png(8, 8, rgb8()))
        console = self.base / 'console.log'
        console.write_bytes(default_console())
        with self.assertRaises(fp.FrameIntegrityError):
            rec.capture(png, stream='media', sequence=0, console_path=console,
                        captured_unix=time.time() - 60)

    def test_attach_resumes_running_run_and_appends_chain(self):
        ev = self.base / 'evidence'
        rec = fp.RunRecorder(ev, witness='test')
        rec.start()
        console = self.base / 'console.log'
        console.write_bytes(default_console())
        png = ev / 'frame0.png'
        png.write_bytes(fp.encode_png(8, 8, rgb8()))
        rec.capture(png, stream='media', sequence=0, console_path=console)
        rec2 = fp.RunRecorder.attach(ev)
        png2 = ev / 'frame1.png'
        png2.write_bytes(fp.encode_png(8, 8, rgb8(2)))
        rec2.capture(png2, stream='media', sequence=1, console_path=console)
        rec2.finish(pass_=False, tag='final')
        entries = [json.loads(p.read_text()) for p in self.sidecars(ev)]
        second = entries[1]
        first_bytes = self.sidecars(ev)[0].read_bytes()
        self.assertEqual(fp.sha256_bytes(first_bytes),
                         second['prev_capture_sha256'])
        with self.assertRaises(fp.FrameIntegrityError):
            fp.RunRecorder.attach(ev)


class VerifierTests(FrameTestBase):
    def test_good_run_passes(self):
        report = self.verify(self.make_run())
        self.assertTrue(report['pass'], report['problems'])
        self.assertEqual(1, report['checked']['frames'])

    def test_multiple_captures_chain_passes(self):
        report = self.verify(self.make_run(captures=3))
        self.assertTrue(report['pass'], report['problems'])
        self.assertEqual(3, report['checked']['frames'])

    def test_extra_unlinked_png_fails(self):
        ev = self.make_run()
        (ev / 'stray.png').write_bytes(fp.encode_png(8, 8, rgb8(5)))
        report = self.verify(ev)
        self.assertIn('FRAME_PNG_UNLINKED', codes(report))
        allowed = self.verify(ev, allow_unlinked_pngs=True)
        self.assertNotIn('FRAME_PNG_UNLINKED', codes(allowed))

    def test_missing_run_manifest_fails(self):
        ev = self.make_run()
        (ev / fp.RUN_FILE).unlink()
        report = self.verify(ev)
        self.assertIn('RUN_MANIFEST_MISSING', codes(report))

    def test_invalid_run_json_fails(self):
        ev = self.make_run()
        (ev / fp.RUN_FILE).write_text('{')
        report = self.verify(ev)
        self.assertIn('RUN_MANIFEST_INVALID', codes(report))

    def test_wrong_run_schema_fails(self):
        ev = self.make_run()
        self.mutate_run(ev, lambda run: run.__setitem__('schema', 'other'))
        report = self.verify(ev)
        self.assertIn('RUN_SCHEMA_UNKNOWN', codes(report))

    def test_run_evidence_mismatch_fails(self):
        ev = self.make_run()
        self.mutate_run(ev, lambda run: run.__setitem__('evidence', 'evidence/other'))
        report = self.verify(ev)
        self.assertIn('RUN_EVIDENCE_MISMATCH', codes(report))

    def test_unfinished_run_fails_closed(self):
        ev = self.base / 'unfinished'
        ev.mkdir()
        rec = fp.RunRecorder(ev, witness='test')
        rec.start()
        report = self.verify(ev)
        self.assertIn('RUN_NOT_FINISHED', codes(report))
        allowed = self.verify(ev, allow_unfinished=True)
        self.assertNotIn('RUN_NOT_FINISHED', codes(allowed))

    def test_missing_png_fails(self):
        ev = self.make_run()
        (ev / 'frame0.png').unlink()
        report = self.verify(ev)
        self.assertIn('FRAME_PNG_MISSING', codes(report))

    def test_png_hash_mismatch_fails(self):
        ev = self.make_run()
        png = ev / 'frame0.png'
        data = bytearray(png.read_bytes())
        data[40] ^= 0xFF
        png.write_bytes(bytes(data))
        report = self.verify(ev)
        self.assertIn('FRAME_PNG_HASH_MISMATCH', codes(report))

    def test_png_chunk_corruption_fails(self):
        ev = self.make_run()
        png = ev / 'frame0.png'
        data = bytearray(png.read_bytes())
        data[40] ^= 0xFF
        png.write_bytes(bytes(data))
        self.restamp_png(ev)
        report = self.verify(ev)
        self.assertIn('FRAME_PNG_CORRUPT', codes(report))

    def test_png_truncation_fails(self):
        ev = self.make_run()
        png = ev / 'frame0.png'
        png.write_bytes(png.read_bytes()[:-12])
        self.restamp_png(ev)
        report = self.verify(ev)
        self.assertIn('FRAME_PNG_CORRUPT', codes(report))

    def test_raw_rgb_hash_mismatch_fails(self):
        ev = self.make_run()
        self.mutate_sidecar(ev, lambda entry: entry.__setitem__('rgb_sha256', 'f' * 64))
        report = self.verify(ev)
        self.assertIn('FRAME_RGB_HASH_MISMATCH', codes(report))

    def test_wrong_dimensions_fail(self):
        ev = self.make_run()
        self.mutate_sidecar(ev, lambda entry: entry.__setitem__('width', 9))
        report = self.verify(ev)
        self.assertIn('FRAME_DIM_MISMATCH', codes(report))

    def test_all_black_frame_fails(self):
        ev = self.make_run(rgb=bytes(SIZE[0] * SIZE[1] * 3))
        report = self.verify(ev)
        self.assertIn('FRAME_BLACK', codes(report))

    def test_nonblack_count_mismatch_fails(self):
        ev = self.make_run()
        self.mutate_sidecar(ev, lambda entry: entry.__setitem__('nonblack', 99))
        report = self.verify(ev)
        self.assertIn('FRAME_NONBLACK_MISMATCH', codes(report))

    def test_missing_ppm_fails(self):
        ev = self.make_run()
        (ev / 'frame0.ppm').unlink()
        report = self.verify(ev)
        self.assertIn('FRAME_PPM_MISSING', codes(report))

    def test_ppm_png_disagreement_fails(self):
        ev = self.make_run()
        ppm = ev / 'frame0.ppm'
        data = bytearray(ppm.read_bytes())
        data[-1] ^= 0xFF
        ppm.write_bytes(bytes(data))
        self.restamp_png(ev, ppm=ppm)
        report = self.verify(ev)
        self.assertIn('FRAME_PIXELS_DISAGREE', codes(report))

    def test_ppm_corruption_fails(self):
        ev = self.make_run()
        ppm = ev / 'frame0.ppm'
        ppm.write_bytes(ppm.read_bytes()[:-3])
        self.restamp_png(ev, ppm=ppm)
        report = self.verify(ev)
        self.assertIn('FRAME_PPM_CORRUPT', codes(report))

    def test_missing_console_fails(self):
        ev = self.make_run()
        (ev / fp.CONSOLE_FILE).unlink()
        report = self.verify(ev)
        self.assertIn('FRAME_CONSOLE_MISSING', codes(report))

    def test_truncated_console_fails(self):
        ev = self.make_run()
        (ev / fp.CONSOLE_FILE).write_bytes(b'boot\r\n')
        report = self.verify(ev)
        self.assertIn('FRAME_CONSOLE_TRUNCATED', codes(report))

    def test_console_prefix_mismatch_fails(self):
        ev = self.make_run()
        data = bytearray((ev / fp.CONSOLE_FILE).read_bytes())
        data[0] ^= 0xFF
        (ev / fp.CONSOLE_FILE).write_bytes(bytes(data))
        report = self.verify(ev)
        self.assertIn('FRAME_CONSOLE_PREFIX_MISMATCH', codes(report))

    def test_missing_bridge_marker_fails(self):
        ev = self.make_run(console=b'boot\r\nNAC_HMI_TRACE requestShow name=x\r\n',
                           require_markers=False)
        report = self.verify(ev)
        self.assertIn('FRAME_MARKER_MISSING', codes(report))

    def test_marker_offset_tamper_fails(self):
        ev = self.make_run()

        def bump(entry):
            entry['markers'][0]['offset'] += 1
        self.mutate_sidecar(ev, bump)
        report = self.verify(ev)
        self.assertIn('FRAME_MARKER_OFFSET_MISMATCH', codes(report))

    def test_marker_after_capture_prefix_fails(self):
        ev = self.make_run()
        console = ev / fp.CONSOLE_FILE
        before = console.read_bytes()
        marker = (b'NAC_RT_GLDIAG swap#9 draw_fb=0 read_fb=0 exposed=1 '
                  b'renderer=Gallium 0.4 on softpipe')
        console.write_bytes(before + marker + b'\r\n')
        offset = len(before)
        self.mutate_sidecar(ev, lambda entry: entry.__setitem__(
            'markers', [{'text': marker.decode(), 'offset': offset}]))
        report = self.verify(ev)
        self.assertIn('FRAME_MARKER_OFFSET_MISMATCH', codes(report))

    def test_capture_skip_marker_fails(self):
        console = default_console() + b'NAC_RT_CAPTURE_SKIP reason=held\r\n'
        ev = self.make_run(console=console)
        report = self.verify(ev)
        self.assertIn('FRAME_CAPTURE_SKIP', codes(report))

    def test_drawn_page_marker_fails(self):
        ev = self.make_run()
        self.mutate_sidecar(ev, lambda entry: entry['markers'].append(
            {'text': 'NAC_PAYLOAD_MENU_ENABLED', 'offset': 0}))
        report = self.verify(ev)
        self.assertIn('FRAME_DRAWN_PAGE', codes(report))

    def test_stale_capture_before_run_fails(self):
        ev = self.make_run()

        def stale(entry):
            entry['captured_unix'] -= 500
            entry['captured_at'] = fp._iso_from_unix(entry['captured_unix'])
            entry['captured_monotonic_ns'] -= 500_000_000
        self.mutate_sidecar(ev, stale)
        report = self.verify(ev)
        self.assertIn('FRAME_TIME_BEFORE_RUN', codes(report))

    def test_stale_mtime_fails_unless_disabled(self):
        ev = self.make_run()
        path = ev / 'frame0.png'
        old = time.time() - 3600
        os.utime(path, (old, old))
        report = self.verify(ev)
        self.assertIn('FRAME_MTIME_STALE', codes(report))
        allowed = self.verify(ev, check_mtime=False)
        self.assertNotIn('FRAME_MTIME_STALE', codes(allowed))

    def test_capture_after_run_fails(self):
        ev = self.make_run()

        def late(entry):
            entry['captured_unix'] += 500
            entry['captured_at'] = fp._iso_from_unix(entry['captured_unix'])
            entry['captured_monotonic_ns'] += 500_000_000
        self.mutate_sidecar(ev, late)
        report = self.verify(ev)
        self.assertIn('FRAME_TIME_AFTER_RUN', codes(report))

    def test_future_capture_fails(self):
        ev = self.make_run()
        future = time.time() + 10_000

        def ahead(entry):
            entry['captured_unix'] = future
            entry['captured_at'] = fp._iso_from_unix(future)
        self.mutate_sidecar(ev, ahead)
        report = self.verify(ev)
        self.assertIn('FRAME_TIME_FUTURE', codes(report))

    def test_capture_time_iso_mismatch_fails(self):
        ev = self.make_run()
        self.mutate_sidecar(ev, lambda entry: entry.__setitem__(
            'captured_at', '2000-01-01T00:00:00Z'))
        report = self.verify(ev)
        self.assertIn('FRAME_TIME_INVALID', codes(report))

    def test_wrong_run_id_fails(self):
        ev = self.make_run()
        self.mutate_sidecar(ev, lambda entry: entry.__setitem__('run_id', 'other-run'))
        report = self.verify(ev)
        self.assertIn('FRAME_RUN_MISMATCH', codes(report))

    def test_wrong_stream_fails_summary_link(self):
        ev = self.make_run()
        self.restamp_summary(ev, lambda obj: obj['detail']['media']['frame'].__setitem__(
            'stream', 'hmi'))
        report = self.verify(ev)
        self.assertIn('FRAME_SUMMARY_FIELD_MISMATCH', codes(report))

    def test_summary_hash_mismatch_fails(self):
        ev = self.make_run()
        (ev / 'summary.json').write_bytes((ev / 'summary.json').read_bytes() + b'\n')
        report = self.verify(ev)
        self.assertIn('RUN_SUMMARY_HASH_MISMATCH', codes(report))

    def test_missing_summary_fails(self):
        ev = self.make_run()
        (ev / 'summary.json').unlink()
        report = self.verify(ev)
        self.assertIn('RUN_SUMMARY_MISSING', codes(report))

    def test_summary_verdict_conflict_fails(self):
        ev = self.make_run(pass_=True)
        self.restamp_summary(ev, lambda obj: obj.__setitem__('pass', False))
        report = self.verify(ev)
        self.assertIn('RUN_VERDICT_MISMATCH', codes(report))

    def test_summary_frame_reference_missing_fails(self):
        ev = self.make_run()

        def add_ref(obj):
            obj['detail']['extra'] = {'frame': {
                'w': 8, 'h': 8, 'stream': 'media', 'sequence': 99,
                'sha256': 'a' * 64, 'png': 'missing.png'}}
        self.restamp_summary(ev, add_ref)
        report = self.verify(ev)
        self.assertIn('FRAME_SUMMARY_REF_MISSING', codes(report))

    def test_summary_frame_hash_mismatch_fails(self):
        ev = self.make_run()
        self.restamp_summary(ev, lambda obj: obj['detail']['media']['frame'].__setitem__(
            'sha256', 'b' * 64))
        report = self.verify(ev)
        self.assertIn('FRAME_SUMMARY_HASH_MISMATCH', codes(report))

    def test_path_traversal_fails(self):
        ev = self.make_run()
        self.mutate_sidecar(ev, lambda entry: entry['png'].__setitem__(
            'path', '../outside.png'))
        report = self.verify(ev)
        self.assertIn('FRAME_PATH_INVALID', codes(report))

    def test_chain_has_no_duplicate_capture_ids(self):
        ev = self.make_run(captures=2)
        first, second = self.sidecars(ev)
        one = json.loads(first.read_text())
        two = json.loads(second.read_text())
        two['capture_id'] = one['capture_id']
        second.write_text(json.dumps(two, indent=2, sort_keys=True) + '\n')
        fp._reseal_chain(ev)
        report = self.verify(ev)
        self.assertIn('FRAME_CAPTURE_ID_INVALID', codes(report))

    def test_chain_has_no_duplicate_png_artifacts(self):
        ev = self.make_run(captures=2)
        first, second = self.sidecars(ev)
        one = json.loads(first.read_text())
        two = json.loads(second.read_text())
        two['png'] = one['png']
        second.write_text(json.dumps(two, indent=2, sort_keys=True) + '\n')
        fp._reseal_chain(ev)
        report = self.verify(ev)
        self.assertIn('FRAME_ARTIFACT_DUPLICATE', codes(report))

    def test_broken_chain_fails(self):
        ev = self.make_run(captures=2)
        path = self.sidecars(ev)[1]
        entry = json.loads(path.read_text())
        entry['prev_capture_sha256'] = '1' * 64
        path.write_text(json.dumps(entry))
        report = self.verify(ev)
        self.assertIn('FRAME_CHAIN_MISMATCH', codes(report))

    def test_deleted_sidecar_fails(self):
        ev = self.make_run()
        self.sidecars(ev)[0].unlink()
        report = self.verify(ev)
        self.assertIn('FRAME_COUNT_MISMATCH', codes(report))
        self.assertIn('FRAME_SUMMARY_REF_MISSING', codes(report))

    def test_frame_count_tamper_fails(self):
        ev = self.make_run()
        self.mutate_run(ev, lambda run: run.__setitem__('frame_count', 7))
        report = self.verify(ev)
        self.assertIn('FRAME_COUNT_MISMATCH', codes(report))

    def test_duplicate_run_id_across_directories_fails(self):
        ev = self.make_run()
        dup = self.base / 'dup'
        shutil.copytree(ev, dup / 'a')
        shutil.copytree(ev, dup / 'b')
        for child in ('a', 'b'):
            path = dup / child / fp.RUN_FILE
            run = json.loads(path.read_text())
            run['evidence'] = str((dup / child).resolve())
            path.write_text(json.dumps(run, indent=2, sort_keys=True) + '\n')
        report = self.verify(dup / 'a', scan_root=dup)
        self.assertIn('RUN_DUPLICATE_ID', codes(report))

    def test_duplicate_capture_id_across_runs_fails(self):
        ev = self.make_run('one')
        other = self.make_run('two')
        first_id = json.loads(self.sidecars(ev)[0].read_text())['capture_id']
        path = self.sidecars(other)[0]
        entry = json.loads(path.read_text())
        entry['capture_id'] = first_id
        path.write_text(json.dumps(entry, indent=2, sort_keys=True) + '\n')
        fp._reseal_chain(other)
        report = self.verify(other, scan_root=self.base)
        self.assertIn('FRAME_CAPTURE_ID_INVALID', codes(report))

    def test_scan_root_missing_fails(self):
        ev = self.make_run()
        report = self.verify(ev, scan_root=self.base / 'nope')
        self.assertIn('RUN_SCAN_ROOT_MISSING', codes(report))

    def test_passing_run_without_captures_fails(self):
        ev = self.make_run(captures=0, pass_=True)
        report = self.verify(ev)
        self.assertIn('RUN_NO_LINKED_CAPTURES', codes(report))

    def test_max_age_fails_old_run(self):
        ev = self.make_run()
        run = json.loads(self.run_path(ev).read_text())
        report = self.verify(ev, now=run['finished_unix'] + 10_000,
                             max_age_seconds=10)
        self.assertIn('RUN_STALE', codes(report))


class RealCaptureCompatibilityTests(FrameTestBase):
    """The strict decoder must accept the committed capture encoders' output.

    This is not an acceptance claim: these files predate the linkage contract
    and the verifier still rejects them as unsealed.  It only proves the
    decoder is not so strict that a real rt_viewer/Pillow 1920x720 PNG becomes
    unreadable, which would turn every future sealed run into a false failure.
    """

    def test_committed_capture_pngs_decode(self):
        samples = [
            ROOT / 'evidence/r25/01-media-open.png',
            ROOT / 'evidence/p0-stock-mac7/frame-1920x720-seq3-seq3.png',
        ]
        present = [path for path in samples if path.is_file()]
        if not present:
            self.skipTest('no committed 1920x720 capture available')
        for path in present:
            with self.subTest(path=path.name):
                raster = fp.read_raster(path)
                self.assertEqual((1920, 720), (raster.width, raster.height))
                self.assertGreater(fp.nonblack_count(raster.rgb), 0)


class CliAndLegacyTests(FrameTestBase):
    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(TOOL), *map(str, args)],
            cwd=str(ROOT), capture_output=True, text=True,
            env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})

    def test_cli_good_and_bad_exit_codes(self):
        ev = self.make_run()
        good = self.run_cli('verify', '--evidence', ev, '--size', '8x8', '--json')
        self.assertEqual(0, good.returncode, good.stdout + good.stderr)
        self.assertTrue(json.loads(good.stdout)['pass'])
        (ev / 'frame0.png').unlink()
        bad = self.run_cli('verify', '--evidence', ev, '--size', '8x8')
        self.assertEqual(1, bad.returncode, bad.stdout + bad.stderr)
        self.assertIn('FRAME_PNG_MISSING', bad.stdout)

    def test_cli_self_test_exits_zero(self):
        proc = self.run_cli('--self-test')
        self.assertEqual(0, proc.returncode, proc.stdout + proc.stderr)
        self.assertIn('FRAME-PROVENANCE SELF-TEST PASS', proc.stdout)

    def test_pre_contract_evidence_is_unlinked(self):
        r25 = ROOT / 'evidence' / 'r25'
        if not r25.is_dir():
            self.skipTest('evidence/r25 not present')
        report = self.verify(r25)
        self.assertFalse(report['pass'])
        self.assertIn('RUN_MANIFEST_MISSING', codes(report))


if __name__ == '__main__':
    unittest.main()
