#!/usr/bin/env python3
"""Host-independent PCM plumbing shared by the live audio streamers.

The guest's AudioEffectManager (AEC) side of the emulator writes raw
44100 Hz 16-bit stereo signed little-endian PCM to a dedicated QEMU serial
chardev. Everything below is host-neutral:

* ``FrameAligner`` keeps partial socket reads on whole PCM frames,
* ``connect_socket`` waits for the QEMU chardev (TCP or Unix),
* ``stream_pcm`` is the read/write loop, with optional WAV tee and an idle
  timeout for deterministic headless verification.

The OS-specific sinks live next to this module:
``macos_coreaudio_stream.py`` (AudioToolbox) and ``linux_pcm_stream.py``
(paplay / pw-cat / aplay). Both pass their own player object to
``stream_pcm``; this module never touches an audio device itself, so it is
safe to import (and unit test) on any host.
"""

from __future__ import annotations

import socket
import threading
import time
import wave
from pathlib import Path
from typing import Any, Optional

DEFAULT_SAMPLE_RATE = 44100
DEFAULT_CHANNELS = 2
DEFAULT_SAMPLE_WIDTH = 2  # 16-bit signed LE


class FrameAligner:
    """Buffers partial reads so downstream consumers always get whole PCM frames."""

    def __init__(self, frame_bytes: int = DEFAULT_CHANNELS * DEFAULT_SAMPLE_WIDTH) -> None:
        if frame_bytes <= 0:
            raise ValueError("frame_bytes must be positive")
        self.frame_bytes = frame_bytes
        self._remainder = bytearray()

    def push(self, chunk: bytes) -> bytes:
        if not chunk:
            return b""
        if self._remainder:
            buf = bytes(self._remainder) + chunk
            self._remainder.clear()
        else:
            buf = chunk
        usable = (len(buf) // self.frame_bytes) * self.frame_bytes
        if usable < len(buf):
            self._remainder.extend(buf[usable:])
        return buf[:usable]


def connect_socket(
    *,
    tcp: Optional[str] = None,
    unix_path: Optional[str] = None,
    timeout: float = 30.0,
    retry_interval: float = 0.2,
) -> socket.socket:
    if tcp:
        if ":" not in tcp:
            raise ValueError("TCP address must be host:port, got %r" % tcp)
        host, port_str = tcp.rsplit(":", 1)
        if not host or not port_str.isdigit():
            raise ValueError("TCP address must be host:port, got %r" % tcp)
        port = int(port_str)
        if not 1 <= port <= 65535:
            raise ValueError("TCP port must be in 1..65535, got %r" % tcp)
    elif not unix_path:
        raise ValueError("either tcp or unix_path must be specified")
    deadline = time.monotonic() + timeout
    last_err: Optional[OSError] = None
    while True:
        sock: Optional[socket.socket] = None
        try:
            if tcp:
                sock = socket.create_connection((host, port), timeout=2.0)
            else:
                sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                sock.settimeout(2.0)
                sock.connect(unix_path)
            sock.settimeout(1.0)
            return sock
        except OSError as exc:
            last_err = exc
            if sock is not None:
                sock.close()
            if time.monotonic() >= deadline:
                raise TimeoutError(
                    f"timed out connecting to {tcp or unix_path}: {last_err}"
                ) from exc
            time.sleep(retry_interval)


def stream_pcm(
    read_fn,
    *,
    player: Optional[Any] = None,
    wav_tee: Optional[Path] = None,
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    channels: int = DEFAULT_CHANNELS,
    sample_width: int = DEFAULT_SAMPLE_WIDTH,
    stop_event: Optional[threading.Event] = None,
    max_bytes: int = 0,
    idle_timeout: float = 0.0,
) -> dict:
    aligner = FrameAligner(channels * sample_width)
    wav_file: Optional[wave.Wave_write] = None
    if wav_tee is not None:
        wav_tee.parent.mkdir(parents=True, exist_ok=True)
        wav_file = wave.open(str(wav_tee), "wb")
        wav_file.setnchannels(channels)
        wav_file.setsampwidth(sample_width)
        wav_file.setframerate(sample_rate)

    total_bytes = 0
    chunks = 0
    last_data = time.monotonic()
    try:
        while True:
            if stop_event is not None and stop_event.is_set():
                break
            try:
                raw = read_fn(4096)
            except socket.timeout:
                if idle_timeout > 0 and (time.monotonic() - last_data) >= idle_timeout:
                    break
                continue
            except OSError:
                # Peer closed or the caller shut the socket down: treat as EOF
                # so WAV tee and player close still run in the finally block.
                break
            if not raw:
                break
            last_data = time.monotonic()
            aligned = aligner.push(raw)
            if not aligned:
                continue
            if max_bytes > 0 and total_bytes + len(aligned) > max_bytes:
                keep = max_bytes - total_bytes
                keep = (keep // aligner.frame_bytes) * aligner.frame_bytes
                aligned = aligned[:keep]
            if aligned:
                if player is not None:
                    player.write(aligned)
                if wav_file is not None:
                    wav_file.writeframes(aligned)
                total_bytes += len(aligned)
                chunks += 1
            if max_bytes > 0 and total_bytes >= max_bytes:
                break
    finally:
        if wav_file is not None:
            wav_file.close()

    return {
        "bytes": total_bytes,
        "frames": total_bytes // (channels * sample_width),
        "chunks": chunks,
        "sample_rate": sample_rate,
        "channels": channels,
        "wav_tee": str(wav_tee) if wav_tee is not None else None,
    }
