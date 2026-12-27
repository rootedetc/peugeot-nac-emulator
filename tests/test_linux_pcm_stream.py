"""Offline unit tests for tools/linux_pcm_stream.py and tools/host_pcm.py.

No sound server, no QEMU, no guest: the sink is a fake player script that just
copies its stdin to a file, so every assertion is about the bytes this lane
would hand to paplay/pw-cat/aplay and about the resolution rules of
NAC_AUDIO_PLAYER / --player. Linux-only lanes are asserted against
run-native-qemu.sh's --print-config (which never boots), and the macOS branch
of the same resolution is pinned textually so neither platform can silently
lose its sink.
"""

from __future__ import annotations

import contextlib
import io
import os
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import threading
import unittest
import wave
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import host_pcm  # noqa: E402
import linux_pcm_stream as streamer  # noqa: E402

LAUNCHER = ROOT / "run-native-qemu.sh"
FAKE_PLAYER_BODY = '#!/bin/sh\nexec cat > "$NAC_FAKE_PCM_OUT"\n'


def fake_which(available):
    """A shutil.which stand-in that resolves only the named tools."""
    return lambda name: f"/usr/bin/{name}" if name in available else None


def pcm_bytes(frames=64, channels=2):
    """Deterministic s16le stereo PCM (no audio maths needed)."""
    import struct

    out = bytearray()
    for i in range(frames):
        out += struct.pack("<hh", i % 1000, -(i % 1000))
    return bytes(out[: frames * channels * 2])


class PlayerResolution(unittest.TestCase):
    def test_argv_matches_each_host_sink(self):
        self.assertEqual(
            streamer.player_argv("/usr/bin/paplay"),
            ["/usr/bin/paplay", "--raw", "--format=s16le", "--rate=44100",
             "--channels=2", "-"],
        )
        self.assertEqual(
            streamer.player_argv("/usr/bin/pw-cat"),
            ["/usr/bin/pw-cat", "--playback", "--raw", "--format=s16",
             "--rate=44100", "--channels=2", "-"],
        )
        self.assertEqual(
            streamer.player_argv("/usr/bin/aplay"),
            ["/usr/bin/aplay", "-q", "-t", "raw", "-f", "S16_LE",
             "-r", "44100", "-c", "2"],
        )

    def test_argv_honours_format_overrides(self):
        argv = streamer.player_argv("/usr/bin/paplay", sample_rate=48000, channels=1)
        self.assertIn("--rate=48000", argv)
        self.assertIn("--channels=1", argv)

    def test_unknown_player_is_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            streamer.player_argv("/usr/bin/mpv")
        self.assertIn("paplay", str(ctx.exception))

    def test_preference_order_is_paplay_then_pwcat_then_aplay(self):
        for available, expected in (
            ({"paplay", "pw-cat", "aplay"}, "/usr/bin/paplay"),
            ({"pw-cat", "aplay"}, "/usr/bin/pw-cat"),
            ({"aplay"}, "/usr/bin/aplay"),
        ):
            with self.subTest(available=available):
                got = streamer.find_player(which=fake_which(available), env={})
                self.assertEqual(got, expected)

    def test_no_player_names_the_candidates_and_the_hint(self):
        with self.assertRaises(streamer.PlayerNotFound) as ctx:
            streamer.find_player(which=fake_which(set()), env={})
        message = str(ctx.exception)
        for needle in ("paplay", "pw-cat", "aplay", "NAC_AUDIO_PLAYER"):
            self.assertIn(needle, message)

    def test_env_pin_wins_over_detection_and_flag_wins_over_env(self):
        which = fake_which({"paplay", "aplay"})
        self.assertEqual(
            streamer.find_player(which=which, env={"NAC_AUDIO_PLAYER": "aplay"}),
            "/usr/bin/aplay",
        )
        self.assertEqual(
            streamer.find_player("aplay", which=which,
                                 env={"NAC_AUDIO_PLAYER": "paplay"}),
            "/usr/bin/aplay",
        )

    def test_pinned_missing_player_fails_instead_of_falling_back(self):
        with self.assertRaises(streamer.PlayerNotFound) as ctx:
            streamer.find_player(which=fake_which({"paplay"}),
                                 env={"NAC_AUDIO_PLAYER": "pw-cat"})
        self.assertIn("pw-cat", str(ctx.exception))

    def test_absolute_path_must_be_an_executable_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "paplay"
            good.write_text(FAKE_PLAYER_BODY)
            good.chmod(0o755)
            self.assertEqual(streamer.find_player(str(good), which=fake_which(set()),
                                                  env={}), str(good))
            plain = Path(tmp) / "notexec"
            plain.write_text("#!/bin/sh\n")
            plain.chmod(stat.S_IRUSR | stat.S_IWUSR)
            with self.assertRaises(streamer.PlayerNotFound):
                streamer.find_player(str(plain), which=fake_which(set()), env={})
            with self.assertRaises(streamer.PlayerNotFound):
                streamer.find_player(str(Path(tmp) / "absent"),
                                     which=fake_which(set()), env={})


class PipePlayerSink(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.player = self.tmp / "paplay"
        self.player.write_text(FAKE_PLAYER_BODY)
        self.player.chmod(0o755)
        self.out = self.tmp / "pcm.raw"

    def tearDown(self):
        self._tmp.cleanup()

    def test_streams_the_exact_bytes_to_the_player(self):
        payload = pcm_bytes(128)
        with mock.patch.dict(os.environ, {"NAC_FAKE_PCM_OUT": str(self.out)}):
            player = streamer.PipePlayer(
                streamer.player_argv(str(self.player))).start()
            for off in range(0, len(payload), 4096):
                player.write(payload[off:off + 4096])
            player.close()
        self.assertFalse(player.broken_pipe)
        self.assertEqual(player.exit_status, 0)
        self.assertEqual(self.out.read_bytes(), payload)

    def test_close_is_idempotent_and_keeps_exit_status(self):
        payload = pcm_bytes(16)
        with mock.patch.dict(os.environ, {"NAC_FAKE_PCM_OUT": str(self.out)}):
            player = streamer.PipePlayer(
                streamer.player_argv(str(self.player))).start()
            player.write(payload)
            player.close()
            self.assertEqual(player.exit_status, 0)
            player.close()  # second close: no raise, status preserved
            self.assertEqual(player.exit_status, 0)
            self.assertIsNone(player.proc)
        self.assertEqual(self.out.read_bytes(), payload)

    def test_a_dead_player_never_blocks_the_stream(self):
        dead = self.tmp / "dead"
        dead.write_text("#!/bin/sh\nexit 3\n")
        dead.chmod(0o755)
        stderr = io.StringIO()
        player = streamer.PipePlayer([str(dead)]).start()
        player.proc.wait(timeout=10)
        with contextlib.redirect_stderr(stderr):
            for _ in range(3):
                player.write(pcm_bytes(8))  # must not raise
            player.write(pcm_bytes(8))      # reported once, then silent
        player.close()
        self.assertTrue(player.broken_pipe)
        self.assertEqual(player.exit_status, 3)
        lines = [l for l in stderr.getvalue().splitlines()
                 if l.startswith("NAC_PCM_PLAYER state=gone")]
        self.assertEqual(len(lines), 1, stderr.getvalue())


class StreamLoop(unittest.TestCase):
    def test_frames_stay_aligned_and_tee_is_written(self):
        class Recorder:
            def __init__(self):
                self.data = bytearray()

            def write(self, data):
                self.data += data

        with tempfile.TemporaryDirectory() as tmp:
            tee = Path(tmp) / "out.wav"
            chunk = pcm_bytes(16) + b"\x01\x02"  # trailing partial frame
            data = chunk + pcm_bytes(16)
            reads = [data, b""]
            recorder = Recorder()
            stats = host_pcm.stream_pcm(
                lambda _n: reads.pop(0) if reads else b"",
                player=recorder, wav_tee=tee,
            )
            with wave.open(str(tee), "rb") as wav:
                self.assertEqual(wav.getnchannels(), 2)
                self.assertEqual(wav.getsampwidth(), 2)
                self.assertEqual(wav.getframerate(), 44100)
                self.assertEqual(wav.readframes(10 ** 6), bytes(recorder.data))
        self.assertEqual(stats["frames"], len(recorder.data) // 4)
        self.assertEqual(stats["bytes"], (len(chunk) - 2 + len(pcm_bytes(16))))

    def test_oserror_on_read_is_clean_eof(self):
        def boom(_n):
            raise OSError("socket closed")

        stats = host_pcm.stream_pcm(boom)
        self.assertEqual(stats["bytes"], 0)
        self.assertEqual(stats["chunks"], 0)

    def test_connect_socket_rejects_bad_tcp_before_retrying(self):
        with self.assertRaises(ValueError):
            host_pcm.connect_socket(tcp="noport", timeout=0.1)
        with self.assertRaises(ValueError):
            host_pcm.connect_socket(timeout=0.1)


class StdinLanes(unittest.TestCase):
    def _stdin(self, data):
        class FakeStdin:
            buffer = io.BytesIO(data)
        return FakeStdin()

    def test_no_audio_device_still_tees_a_valid_wav(self):
        payload = pcm_bytes(100)
        with tempfile.TemporaryDirectory() as tmp:
            tee = Path(tmp) / "cap.wav"
            stderr = io.StringIO()
            with mock.patch.object(sys, "stdin", self._stdin(payload)), \
                    contextlib.redirect_stderr(stderr):
                rc = streamer.main(["--stdin", "--no-audio-device",
                                    "--wav-tee", str(tee)])
            self.assertEqual(rc, 0, stderr.getvalue())
            with wave.open(str(tee), "rb") as wav:
                self.assertEqual(wav.readframes(10 ** 6), payload)
            self.assertIn("player=none", stderr.getvalue())

    def test_stdin_pipes_to_the_pinned_player(self):
        payload = pcm_bytes(100)
        with tempfile.TemporaryDirectory() as tmp:
            player = Path(tmp) / "aplay"
            player.write_text(FAKE_PLAYER_BODY)
            player.chmod(0o755)
            out = Path(tmp) / "raw"
            stderr = io.StringIO()
            with mock.patch.object(sys, "stdin", self._stdin(payload)), \
                    mock.patch.dict(os.environ, {"NAC_FAKE_PCM_OUT": str(out)}), \
                    contextlib.redirect_stderr(stderr):
                rc = streamer.main(["--stdin", "--player", str(player)])
            self.assertEqual(rc, 0, stderr.getvalue())
            self.assertEqual(out.read_bytes(), payload)
            self.assertIn("NAC_PCM_STREAM", stderr.getvalue())
            self.assertIn(f"player={player}", stderr.getvalue())
            # The marker must carry the player's real exit status, not the
            # pre-close None (exit_status is only set by close()).
            self.assertIn("player_exit=0", stderr.getvalue())

    def test_missing_player_is_a_clean_error(self):
        payload = pcm_bytes(8)
        stderr = io.StringIO()
        with mock.patch.object(sys, "stdin", self._stdin(payload)), \
                mock.patch.dict(os.environ, {"PATH": "/no/such/pcm-bin",
                                             "NAC_AUDIO_PLAYER": ""}), \
                contextlib.redirect_stderr(stderr):
            rc = streamer.main(["--stdin"])
        self.assertEqual(rc, 1)
        self.assertIn("NAC_PCM_STREAM error=player-missing", stderr.getvalue())

    def test_bad_tcp_address_is_a_clean_error(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            rc = streamer.main(["--tcp", "noport", "--no-audio-device",
                                "--connect-timeout", "0.1"])
        self.assertEqual(rc, 1)
        self.assertIn("NAC_PCM_STREAM error=ValueError", stderr.getvalue())

    def test_unix_socket_lane_matches_the_macos_contract(self):
        payload = pcm_bytes(200)
        with tempfile.TemporaryDirectory() as tmp:
            sock_path = str(Path(tmp) / "pcm.sock")
            player = Path(tmp) / "pw-cat"
            player.write_text(FAKE_PLAYER_BODY)
            player.chmod(0o755)
            out = Path(tmp) / "raw"
            srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            srv.bind(sock_path)
            srv.listen(1)

            def serve():
                conn, _ = srv.accept()
                with conn:
                    for off in range(0, len(payload), 333):
                        conn.sendall(payload[off:off + 333])
                srv.close()

            thread = threading.Thread(target=serve, daemon=True)
            thread.start()
            stderr = io.StringIO()
            with mock.patch.dict(os.environ, {"NAC_FAKE_PCM_OUT": str(out)}), \
                    contextlib.redirect_stderr(stderr):
                rc = streamer.main(["--unix", sock_path, "--player", str(player),
                                    "--max-bytes", str(len(payload))])
            thread.join(timeout=10)
            self.assertEqual(rc, 0, stderr.getvalue())
            self.assertEqual(out.read_bytes(), payload)
            self.assertIn(f"bytes={len(payload)}", stderr.getvalue())


class CheckPlayerLane(unittest.TestCase):
    def test_reports_ready_with_the_resolved_argv(self):
        with tempfile.TemporaryDirectory() as tmp:
            player = Path(tmp) / "pw-cat"
            player.write_text(FAKE_PLAYER_BODY)
            player.chmod(0o755)
            stderr = io.StringIO()
            with mock.patch.dict(os.environ, {"PATH": tmp,
                                              "NAC_AUDIO_PLAYER": ""}), \
                    contextlib.redirect_stderr(stderr):
                self.assertEqual(streamer.main(["--check-player"]), 0)
            line = stderr.getvalue().strip()
            self.assertIn("NAC_PCM_PLAYER state=ready", line)
            self.assertIn("name=pw-cat", line)
            self.assertIn("--playback", line)

    def test_reports_missing_when_no_sink_is_installed(self):
        with tempfile.TemporaryDirectory() as tmp:
            stderr = io.StringIO()
            with mock.patch.dict(os.environ, {"PATH": tmp,
                                              "NAC_AUDIO_PLAYER": ""}), \
                    contextlib.redirect_stderr(stderr):
                self.assertEqual(streamer.main(["--check-player"]), 1)
            self.assertIn("NAC_PCM_PLAYER state=missing", stderr.getvalue())
            self.assertIn("NAC_AUDIO_PLAYER", stderr.getvalue())


class LauncherWiring(unittest.TestCase):
    @staticmethod
    def config(*args, **env_extra):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("NAC_STOCK_", "NAC_NATIVE_", "NAC_INPUT_"))}
        for key in ("NAC_QEMU_GATE_HELD", "NAC_ASSETS", "NAC_AUDIO_PLAYER",
                    "NAC_AUDIO_STREAMER"):
            env.pop(key, None)
        env.update(env_extra)
        res = subprocess.run([str(LAUNCHER), "--print-config", *args],
                             env=env, capture_output=True, text=True,
                             timeout=120)
        return res, res.stdout

    def test_print_config_resolves_the_host_sink(self):
        expected = ("tools/macos_coreaudio_stream.py"
                    if os.uname().sysname == "Darwin"
                    else "tools/linux_pcm_stream.py")
        res, out = self.config("--stock-ui")
        self.assertEqual(res.returncode, 0, res.stderr)
        line = [l for l in out.splitlines() if l.startswith("NAC_NATIVE_CONFIG ")]
        self.assertEqual(len(line), 1, out)
        cfg = dict(part.split("=", 1) for part in line[0].split()[1:])
        self.assertEqual(cfg["audio_streamer"], expected)
        self.assertEqual(cfg["audio_live"], "0")

    def test_audio_live_does_not_change_the_argv_by_itself(self):
        res, out = self.config("--stock-ui")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("audio_live=0", out)
        text = LAUNCHER.read_text()
        # the streamer is only started inside the --audio-live branch
        self.assertIn('if [ "$audio_live" = 1 ]; then', text)
        self.assertIn('python3 "$audio_streamer" $audio_args &', text)
        self.assertIn('python3 "$audio_streamer" --check-player', text)

    def test_streamer_override_is_honoured_and_validated(self):
        res, out = self.config("--stock-ui",
                               NAC_AUDIO_STREAMER="tools/linux_pcm_stream.py")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("audio_streamer=tools/linux_pcm_stream.py", out)
        res, _ = self.config("--stock-ui",
                             NAC_AUDIO_STREAMER="/tmp/a b/stream.py")
        self.assertEqual(res.returncode, 2)
        self.assertIn("NAC_AUDIO_STREAMER", res.stderr)

    def test_both_platform_sinks_are_wired(self):
        text = LAUNCHER.read_text()
        self.assertIn("Darwin) audio_streamer=tools/macos_coreaudio_stream.py", text)
        self.assertIn("Linux) audio_streamer=tools/linux_pcm_stream.py", text)
        # no lane may hard-code the macOS streamer again
        self.assertNotIn("python3 tools/macos_coreaudio_stream.py $audio_args", text)
        self.assertIn("--audio-live", text)
        self.assertIn("NAC_AUDIO_PLAYER", text)


@unittest.skipIf(shutil.which("dtc") is not None,
                 "host has dtc, so the missing-tool hint cannot be observed")
class MissingHostToolHint(unittest.TestCase):
    """A Linux host without dtc fails with the install hint, not 'not found'."""

    def test_missing_dtc_is_named_before_the_asset_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            images = root / "firmware/w4-44.07.33.32/emulator/images"
            images.mkdir(parents=True)
            for name in ("board-rt.dtb", "zImage", "rootfs-sd.img"):
                (images / name).write_bytes(b"fixture")
            base = root / "emulator-rt/images/rt-stock-full.cpio.gz"
            base.parent.mkdir(parents=True)
            base.write_bytes(b"fixture")
            qemu = root / "qemu-system-arm"
            qemu.write_bytes(b"fixture")
            res = subprocess.run(
                ["sh", str(LAUNCHER), "--stock-os", "--prepare-only"],
                env={k: v for k, v in os.environ.items()
                     if not k.startswith(("NAC_STOCK_", "NAC_NATIVE_"))}
                | {"NAC_ASSETS": str(root), "NAC_QEMU": str(qemu)},
                capture_output=True, text=True, timeout=120)
            self.assertEqual(res.returncode, 1, res.stderr)
            self.assertIn("missing host tool 'dtc'", res.stderr)
            self.assertIn("device-tree-compiler", res.stderr)


if __name__ == "__main__":
    unittest.main()
