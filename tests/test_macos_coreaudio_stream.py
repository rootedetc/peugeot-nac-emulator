"""Unit tests for tools/macos_coreaudio_stream.py."""

from __future__ import annotations

import math
import socket
import struct
import sys
import tempfile
import threading
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import macos_coreaudio_stream as streamer  # noqa: E402


class TestMacosCoreAudioStream(unittest.TestCase):
    def test_asbd_layout(self) -> None:
        asbd = streamer.make_pcm_asbd(44100, 2, 2)
        self.assertEqual(asbd.mSampleRate, 44100.0)
        self.assertEqual(asbd.mFormatID, 0x6C70636D)
        self.assertEqual(asbd.mBytesPerFrame, 4)
        self.assertEqual(asbd.mChannelsPerFrame, 2)
        self.assertEqual(asbd.mBitsPerChannel, 16)

    def test_frame_aligner_handles_unaligned_chunks(self) -> None:
        aligner = streamer.FrameAligner(4)
        self.assertEqual(aligner.push(b"\x01\x02\x03"), b"")
        self.assertEqual(aligner.push(b"\x04\x05"), b"\x01\x02\x03\x04")
        self.assertEqual(aligner.push(b"\x06\x07\x08"), b"\x05\x06\x07\x08")

    def test_tcp_stream_and_wav_tee(self) -> None:
        # Generate 0.1 s of 440 Hz 16-bit stereo PCM
        rate = 44100
        frames = 4410
        pcm = bytearray()
        for i in range(frames):
            s = int(0.4 * 32767 * math.sin(2 * math.pi * 440.0 * i / rate))
            pcm += struct.pack("<hh", s, s)
        payload = bytes(pcm)

        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(("127.0.0.1", 0))
        port = srv.getsockname()[1]
        srv.listen(1)

        def _serve() -> None:
            conn, _ = srv.accept()
            with conn:
                # Send in odd-sized chunks to test frame alignment
                step = 333
                for off in range(0, len(payload), step):
                    conn.sendall(payload[off : off + step])
            srv.close()

        t = threading.Thread(target=_serve, daemon=True)
        t.start()

        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "out.wav"
            rc = streamer.main(
                [
                    "--tcp",
                    f"127.0.0.1:{port}",
                    "--no-audio-device",
                    "--wav-tee",
                    str(wav_path),
                ]
            )
            self.assertEqual(rc, 0)
            self.assertTrue(wav_path.is_file())
            with wave.open(str(wav_path), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getsampwidth(), 2)
                self.assertEqual(wf.getframerate(), 44100)
                self.assertEqual(wf.getnframes(), frames)
                self.assertEqual(wf.readframes(frames), payload)
        t.join(timeout=5.0)

    def test_unix_socket_stream_and_wav_tee(self) -> None:
        payload = struct.pack("<hh", 1200, -1200) * 100
        with tempfile.TemporaryDirectory() as tmp:
            sock_path = str(Path(tmp) / "audio.sock")
            srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            srv.bind(sock_path)
            srv.listen(1)

            def _serve() -> None:
                conn, _ = srv.accept()
                with conn:
                    conn.sendall(payload)
                srv.close()

            t = threading.Thread(target=_serve, daemon=True)
            t.start()

            wav_path = Path(tmp) / "unix.wav"
            rc = streamer.main(
                [
                    "--unix",
                    sock_path,
                    "--no-audio-device",
                    "--wav-tee",
                    str(wav_path),
                ]
            )
            self.assertEqual(rc, 0)
            with wave.open(str(wav_path), "rb") as wf:
                self.assertEqual(wf.getnframes(), 100)
                self.assertEqual(wf.readframes(100), payload)
            t.join(timeout=5.0)

    @unittest.skipUnless(sys.platform == "darwin", "macOS AudioToolbox test")
    def test_real_coreaudio_queue_create_and_dispose(self) -> None:
        player = streamer.CoreAudioPlayer(sample_rate=44100, channels=2)
        try:
            self.assertTrue(player._queue.value)
            self.assertEqual(len(player._buffers), streamer.DEFAULT_NUM_BUFFERS)
            player.write(b"\x00" * 16384)
        finally:
            player.close()
        self.assertEqual(player._queue.value, None)
        player.close()  # idempotent

    def test_check_player_reports_coreaudio_on_macos(self) -> None:
        import io
        import contextlib
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            rc = streamer.main(["--check-player"])
        if sys.platform == "darwin":
            self.assertEqual(rc, 0)
            self.assertIn("NAC_PCM_PLAYER state=ready", stderr.getvalue())
            self.assertIn("coreaudio", stderr.getvalue())
        else:
            self.assertEqual(rc, 1)
            self.assertIn("NAC_PCM_PLAYER state=missing", stderr.getvalue())

    def test_bad_tcp_address_is_a_clean_error(self) -> None:
        import io
        import contextlib
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            rc = streamer.main(["--tcp", "noport", "--no-audio-device",
                                "--connect-timeout", "0.1"])
        self.assertEqual(rc, 1)
        self.assertIn("NAC_COREAUDIO_STREAM error=ValueError", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
