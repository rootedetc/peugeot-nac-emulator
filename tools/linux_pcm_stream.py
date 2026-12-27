#!/usr/bin/env python3
"""Zero-dependency live Linux PCM player for QEMU serial audio sockets.

The Linux twin of ``tools/macos_coreaudio_stream.py``: it reads the same raw
guest PCM (44100 Hz, 16-bit signed stereo, little-endian) from a QEMU second
serial chardev (TCP or Unix socket, or stdin) and writes it to whichever host
sound server this machine actually has:

* ``paplay`` (:pkg:`pulseaudio-utils`, also shipped by ``pipewire-pulse``)
* ``pw-cat``  (:pkg:`pipewire-bin`)
* ``aplay``   (:pkg:`alsa-utils`)

Only the standard library is used; the socket/frame/loop plumbing is shared
with the macOS lane through ``tools/host_pcm.py``, and the sink is a plain
subprocess pipe. ``NAC_AUDIO_PLAYER`` (or ``--player``) pins one player by name
or absolute path; ``--check-player`` reports what the lane would use so
``run-native-qemu.sh`` can fail before a boot instead of after it.

A player that dies (no sound server in the session, device busy) never stops
the stream: the remaining PCM is drained and dropped, so the guest's audio
chardev cannot block, and one diagnostic line names the exit status.

Supports --wav-tee <path> and --no-audio-device for deterministic headless
verification.
"""

from __future__ import annotations

import argparse
import os
import shutil
import signal
import socket
import subprocess
import sys
import threading
from pathlib import Path
from typing import BinaryIO, Optional

from host_pcm import (
    DEFAULT_CHANNELS,
    DEFAULT_SAMPLE_RATE,
    DEFAULT_SAMPLE_WIDTH,
    connect_socket,
    stream_pcm,
)

# Preference order: PulseAudio clients first (PipeWire answers them through
# pipewire-pulse on modern desktops), then native PipeWire, then raw ALSA.
PLAYER_ORDER = ("paplay", "pw-cat", "aplay")
INSTALL_HINT = (
    "install pulseaudio-utils (paplay), pipewire-bin (pw-cat) or "
    "alsa-utils (aplay), or set NAC_AUDIO_PLAYER"
)


class PlayerNotFound(RuntimeError):
    """No usable host PCM player, or the requested one is not installed."""


def player_name(player: str) -> str:
    """The tool name an argv/player path belongs to (paplay, pw-cat, aplay)."""
    return os.path.basename(player)


def player_argv(
    player: str,
    *,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    channels: int = DEFAULT_CHANNELS,
) -> list[str]:
    """The exact argv that makes ``player`` consume raw s16le PCM on stdin."""
    name = player_name(player)
    if name == "paplay":
        return [
            player,
            "--raw",
            "--format=s16le",
            f"--rate={sample_rate}",
            f"--channels={channels}",
            "-",
        ]
    if name == "pw-cat":
        return [
            player,
            "--playback",
            "--raw",
            "--format=s16",
            f"--rate={sample_rate}",
            f"--channels={channels}",
            "-",
        ]
    if name == "aplay":
        return [
            player,
            "-q",
            "-t",
            "raw",
            "-f",
            "S16_LE",
            "-r",
            str(sample_rate),
            "-c",
            str(channels),
        ]
    raise ValueError(
        f"unsupported PCM player {name!r} (expected one of {', '.join(PLAYER_ORDER)})"
    )


def find_player(
    explicit: Optional[str] = None,
    *,
    which=shutil.which,
    env: Optional[dict] = None,
) -> str:
    """Resolve the player to use, honouring --player, NAC_AUDIO_PLAYER, then order.

    ``explicit`` wins over the environment (a CLI flag is a deliberate choice),
    then ``NAC_AUDIO_PLAYER``, then the first installed tool of PLAYER_ORDER.
    A pinned player that is missing is an error: silently falling back to a
    different sound server would hide a misconfigured lane.
    """
    environ = dict(os.environ if env is None else env)
    requested = explicit or environ.get("NAC_AUDIO_PLAYER") or ""
    if requested:
        if os.sep in requested:
            if os.path.isfile(requested) and os.access(requested, os.X_OK):
                return requested
            raise PlayerNotFound(f"audio player {requested!r} is not an executable file")
        resolved = which(requested)
        if resolved:
            return resolved
        raise PlayerNotFound(
            f"requested audio player {requested!r} is not in PATH; {INSTALL_HINT}"
        )
    for name in PLAYER_ORDER:
        resolved = which(name)
        if resolved:
            return resolved
    raise PlayerNotFound(
        f"no Linux PCM player found (tried {', '.join(PLAYER_ORDER)}); {INSTALL_HINT}"
    )


class PipePlayer:
    """Writes PCM into a player subprocess's stdin (paplay/pw-cat/aplay).

    Mirrors the CoreAudio player's small surface (``start``/``write``/``close``)
    so ``host_pcm.stream_pcm`` drives either sink unchanged. A dead player is
    recorded once and then ignored: the stream keeps being drained so the guest
    never blocks on a full chardev buffer.
    """

    def __init__(self, argv: list[str], *, popen=subprocess.Popen) -> None:
        self.argv = list(argv)
        self._popen = popen
        self.proc: Optional[subprocess.Popen] = None
        self.exit_status: Optional[int] = None
        self.broken_pipe = False
        self._reported = False

    def start(self) -> "PipePlayer":
        if self.proc is not None:
            return self
        try:
            self.proc = self._popen(
                self.argv,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
            )
        except OSError as exc:
            raise RuntimeError(
                "cannot start PCM player %s: %s" % (self._argv_name(), exc)
            ) from exc
        return self

    def _note_gone(self, reason: str) -> None:
        self.broken_pipe = True
        if not self._reported:
            self._reported = True
            print(
                f"NAC_PCM_PLAYER state=gone player={self._argv_name()} reason={reason}",
                file=sys.stderr,
            )

    def _argv_name(self) -> str:
        return self.argv[0] if self.argv else "none"

    def write(self, data: bytes) -> None:
        if not data or self.proc is None or self.proc.stdin is None:
            return
        if self.broken_pipe:
            return
        try:
            self.proc.stdin.write(data)
            self.proc.stdin.flush()
        except (BrokenPipeError, ValueError, OSError) as exc:
            self._note_gone(type(exc).__name__)

    def close(self, *, wait: float = 2.0) -> None:
        # Idempotent (like CoreAudioPlayer.close): main() closes the player
        # to read its real exit status for the marker, and its finally
        # closes again. A second close must keep exit_status, not crash.
        if self.proc is None:
            return
        proc = self.proc
        self.proc = None
        if proc.stdin is not None:
            try:
                proc.stdin.close()
            except (BrokenPipeError, ValueError, OSError):
                pass
        try:
            proc.wait(timeout=wait)
        except subprocess.TimeoutExpired:
            proc.terminate()
            try:
                proc.wait(timeout=wait)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        self.exit_status = proc.returncode

    def __enter__(self) -> "PipePlayer":
        return self.start()

    def __exit__(self, *_exc: object) -> None:
        self.close()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Stream live 16-bit PCM from a QEMU serial socket to a Linux host "
            "sound server (paplay, pw-cat or aplay)."
        )
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--tcp", help="TCP host:port of QEMU serial server (e.g. 127.0.0.1:4555)")
    src.add_argument("--unix", help="Unix socket path of QEMU serial server")
    src.add_argument("--stdin", action="store_true", help="Read raw PCM from stdin")
    src.add_argument(
        "--check-player",
        action="store_true",
        help="print the resolved player and exit (0 found, 1 none)",
    )
    parser.add_argument("--wav-tee", type=Path, help="Tee received PCM to a WAV file")
    parser.add_argument(
        "--no-audio-device",
        action="store_true",
        help="Do not open host audio output (for headless verification)",
    )
    parser.add_argument(
        "--player",
        help="pin the player by name (paplay/pw-cat/aplay) or absolute path",
    )
    parser.add_argument("--sample-rate", type=int, default=DEFAULT_SAMPLE_RATE)
    parser.add_argument("--channels", type=int, default=DEFAULT_CHANNELS)
    parser.add_argument("--connect-timeout", type=float, default=30.0)
    parser.add_argument("--idle-timeout", type=float, default=0.0)
    parser.add_argument("--max-bytes", type=int, default=0)
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    player_path: Optional[str] = None
    player: Optional[PipePlayer] = None
    if args.check_player:
        try:
            player_path = find_player(args.player)
        except PlayerNotFound as exc:
            print(f"NAC_PCM_PLAYER state=missing {exc}", file=sys.stderr)
            return 1
        print(
            f"NAC_PCM_PLAYER state=ready name={player_name(player_path)} "
            f"path={player_path} argv={' '.join(player_argv(player_path))}",
            file=sys.stderr,
        )
        return 0

    stop_event = threading.Event()
    sock: Optional[socket.socket] = None

    def _handle_sig(_signum: int, _frame: object) -> None:
        stop_event.set()
        if sock is not None:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    try:
        if not args.no_audio_device:
            player_path = find_player(args.player)
            player = PipePlayer(
                player_argv(player_path,
                            sample_rate=args.sample_rate,
                            channels=args.channels)
            ).start()

        if args.stdin:
            stream: BinaryIO = sys.stdin.buffer
            read_fn = stream.read
        else:
            sock = connect_socket(
                tcp=args.tcp,
                unix_path=args.unix,
                timeout=args.connect_timeout,
            )
            read_fn = sock.recv

        stats = stream_pcm(
            read_fn,
            player=player,
            wav_tee=args.wav_tee,
            sample_rate=args.sample_rate,
            channels=args.channels,
            sample_width=DEFAULT_SAMPLE_WIDTH,
            stop_event=stop_event,
            max_bytes=args.max_bytes,
            idle_timeout=args.idle_timeout,
        )
        # Close before reading exit_status: it is only set by close(), so
        # reporting from here previously always printed player_exit=None
        # on the success path (the real close happened in finally, after
        # this marker). close() is idempotent, so finally can re-close.
        if player is not None:
            player.close()
        exit_note = "none" if player is None else (
            "gone" if player.broken_pipe else str(player.exit_status))
        print(
            f"NAC_PCM_STREAM player={player_path or 'none'} bytes={stats['bytes']} "
            f"frames={stats['frames']} chunks={stats['chunks']} "
            f"wav_tee={stats['wav_tee'] or 'none'} player_exit={exit_note}",
            file=sys.stderr,
        )
        return 0
    except PlayerNotFound as exc:
        print(f"NAC_PCM_STREAM error=player-missing {exc}", file=sys.stderr)
        return 1
    except (TimeoutError, ValueError, RuntimeError, OSError) as exc:
        print(f"NAC_PCM_STREAM error={type(exc).__name__} {exc}", file=sys.stderr)
        return 1
    finally:
        if sock is not None:
            sock.close()
        if player is not None:
            player.close()


if __name__ == "__main__":
    raise SystemExit(main())
