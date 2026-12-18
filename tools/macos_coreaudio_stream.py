#!/usr/bin/env python3
"""Zero-dependency live macOS CoreAudio PCM streamer for QEMU serial sockets.

Reads raw 44100 Hz 16-bit stereo signed little-endian PCM from a QEMU second
serial chardev (TCP or Unix socket, or stdin) and plays it live through macOS
AudioToolbox.framework (AudioQueue) using Python ctypes only.

Supports --wav-tee <path> and --no-audio-device for deterministic headless
verification.
"""

from __future__ import annotations

import argparse
import ctypes
import os
import signal
import socket
import sys
import threading
import time
import wave
from pathlib import Path
from typing import BinaryIO, Optional

# CoreAudio constants
K_AUDIO_FORMAT_LINEAR_PCM = 0x6C70636D  # 'lpcm'
K_LINEAR_PCM_FORMAT_FLAG_IS_SIGNED_INTEGER = 1 << 2
K_LINEAR_PCM_FORMAT_FLAG_IS_PACKED = 1 << 3
DEFAULT_SAMPLE_RATE = 44100
DEFAULT_CHANNELS = 2
DEFAULT_SAMPLE_WIDTH = 2  # 16-bit signed LE
DEFAULT_BUFFER_BYTES = 4096
DEFAULT_NUM_BUFFERS = 4


class AudioStreamBasicDescription(ctypes.Structure):
    _fields_ = [
        ("mSampleRate", ctypes.c_double),
        ("mFormatID", ctypes.c_uint32),
        ("mFormatFlags", ctypes.c_uint32),
        ("mBytesPerPacket", ctypes.c_uint32),
        ("mFramesPerPacket", ctypes.c_uint32),
        ("mBytesPerFrame", ctypes.c_uint32),
        ("mChannelsPerFrame", ctypes.c_uint32),
        ("mBitsPerChannel", ctypes.c_uint32),
        ("mReserved", ctypes.c_uint32),
    ]


class AudioQueueBuffer(ctypes.Structure):
    _fields_ = [
        ("mAudioDataBytesCapacity", ctypes.c_uint32),
        ("mAudioData", ctypes.c_void_p),
        ("mAudioDataByteSize", ctypes.c_uint32),
        ("mUserData", ctypes.c_void_p),
        ("mPacketDescriptionCapacity", ctypes.c_uint32),
        ("mPacketDescriptions", ctypes.c_void_p),
        ("mPacketDescriptionCount", ctypes.c_uint32),
    ]


AUDIO_QUEUE_CALLBACK = ctypes.CFUNCTYPE(
    None,
    ctypes.c_void_p,
    ctypes.c_void_p,
    ctypes.POINTER(AudioQueueBuffer),
)


def make_pcm_asbd(
    sample_rate: int = DEFAULT_SAMPLE_RATE,
    channels: int = DEFAULT_CHANNELS,
    sample_width: int = DEFAULT_SAMPLE_WIDTH,
) -> AudioStreamBasicDescription:
    bytes_per_frame = channels * sample_width
    return AudioStreamBasicDescription(
        mSampleRate=float(sample_rate),
        mFormatID=K_AUDIO_FORMAT_LINEAR_PCM,
        mFormatFlags=(
            K_LINEAR_PCM_FORMAT_FLAG_IS_SIGNED_INTEGER
            | K_LINEAR_PCM_FORMAT_FLAG_IS_PACKED
        ),
        mBytesPerPacket=bytes_per_frame,
        mFramesPerPacket=1,
        mBytesPerFrame=bytes_per_frame,
        mChannelsPerFrame=channels,
        mBitsPerChannel=sample_width * 8,
        mReserved=0,
    )


def _load_audiotoolbox() -> ctypes.CDLL:
    if sys.platform != "darwin":
        raise RuntimeError("AudioToolbox CoreAudio output is only available on macOS")
    lib = ctypes.CDLL(
        "/System/Library/Frameworks/AudioToolbox.framework/AudioToolbox"
    )
    lib.AudioQueueNewOutput.argtypes = [
        ctypes.POINTER(AudioStreamBasicDescription),
        AUDIO_QUEUE_CALLBACK,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.POINTER(ctypes.c_void_p),
    ]
    lib.AudioQueueNewOutput.restype = ctypes.c_int32

    lib.AudioQueueAllocateBuffer.argtypes = [
        ctypes.c_void_p,
        ctypes.c_uint32,
        ctypes.POINTER(ctypes.POINTER(AudioQueueBuffer)),
    ]
    lib.AudioQueueAllocateBuffer.restype = ctypes.c_int32

    lib.AudioQueueEnqueueBuffer.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(AudioQueueBuffer),
        ctypes.c_uint32,
        ctypes.c_void_p,
    ]
    lib.AudioQueueEnqueueBuffer.restype = ctypes.c_int32

    lib.AudioQueueStart.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    lib.AudioQueueStart.restype = ctypes.c_int32

    lib.AudioQueueStop.argtypes = [ctypes.c_void_p, ctypes.c_uint8]
    lib.AudioQueueStop.restype = ctypes.c_int32

    lib.AudioQueueDispose.argtypes = [ctypes.c_void_p, ctypes.c_uint8]
    lib.AudioQueueDispose.restype = ctypes.c_int32
    return lib


class CoreAudioPlayer:
    """Live macOS CoreAudio AudioQueue output player using ctypes."""

    def __init__(
        self,
        sample_rate: int = DEFAULT_SAMPLE_RATE,
        channels: int = DEFAULT_CHANNELS,
        sample_width: int = DEFAULT_SAMPLE_WIDTH,
        buffer_bytes: int = DEFAULT_BUFFER_BYTES,
        num_buffers: int = DEFAULT_NUM_BUFFERS,
        max_queued_bytes: int = 262144,
    ) -> None:
        self.sample_rate = sample_rate
        self.channels = channels
        self.sample_width = sample_width
        self.frame_bytes = channels * sample_width
        self.buffer_bytes = (buffer_bytes // self.frame_bytes) * self.frame_bytes
        if self.buffer_bytes <= 0:
            self.buffer_bytes = self.frame_bytes
        self.num_buffers = num_buffers
        self.max_queued_bytes = max_queued_bytes

        self._lib = _load_audiotoolbox()
        self._lock = threading.Lock()
        self._pcm = bytearray()
        self._closed = False
        self._started = False
        self._queue = ctypes.c_void_p(0)
        self._buffers: list[ctypes.POINTER(AudioQueueBuffer)] = []
        self._callback = AUDIO_QUEUE_CALLBACK(self._on_buffer_done)

        asbd = make_pcm_asbd(sample_rate, channels, sample_width)
        status = self._lib.AudioQueueNewOutput(
            ctypes.byref(asbd),
            self._callback,
            None,
            None,
            None,
            0,
            ctypes.byref(self._queue),
        )
        if status != 0 or not self._queue.value:
            raise RuntimeError(f"AudioQueueNewOutput failed with OSStatus={status}")

        for _ in range(self.num_buffers):
            buf_ptr = ctypes.POINTER(AudioQueueBuffer)()
            status = self._lib.AudioQueueAllocateBuffer(
                self._queue, self.buffer_bytes, ctypes.byref(buf_ptr)
            )
            if status != 0 or not buf_ptr:
                self.close()
                raise RuntimeError(
                    f"AudioQueueAllocateBuffer failed with OSStatus={status}"
                )
            self._buffers.append(buf_ptr)

    def _fill_buffer(self, buf_ptr: ctypes.POINTER(AudioQueueBuffer)) -> None:
        buf = buf_ptr.contents
        cap = int(buf.mAudioDataBytesCapacity)
        with self._lock:
            avail = min(len(self._pcm), cap)
            avail = (avail // self.frame_bytes) * self.frame_bytes
            if avail > 0:
                chunk = bytes(self._pcm[:avail])
                del self._pcm[:avail]
            else:
                chunk = b""
        if len(chunk) < cap:
            chunk += b"\x00" * (cap - len(chunk))
        ctypes.memmove(buf.mAudioData, chunk, cap)
        buf.mAudioDataByteSize = cap

    def _on_buffer_done(
        self,
        _user_data: Optional[int],
        aq: Optional[int],
        buf_ptr: ctypes.POINTER(AudioQueueBuffer),
    ) -> None:
        if self._closed or not aq:
            return
        self._fill_buffer(buf_ptr)
        self._lib.AudioQueueEnqueueBuffer(aq, buf_ptr, 0, None)

    def start(self) -> None:
        if self._started or self._closed:
            return
        for buf_ptr in self._buffers:
            self._fill_buffer(buf_ptr)
            status = self._lib.AudioQueueEnqueueBuffer(
                self._queue, buf_ptr, 0, None
            )
            if status != 0:
                raise RuntimeError(
                    f"AudioQueueEnqueueBuffer failed with OSStatus={status}"
                )
        status = self._lib.AudioQueueStart(self._queue, None)
        if status != 0:
            raise RuntimeError(f"AudioQueueStart failed with OSStatus={status}")
        self._started = True

    def write(self, data: bytes) -> None:
        if not data or self._closed:
            return
        with self._lock:
            self._pcm.extend(data)
            if len(self._pcm) > self.max_queued_bytes:
                drop = len(self._pcm) - self.max_queued_bytes
                drop = (drop // self.frame_bytes) * self.frame_bytes
                if drop > 0:
                    del self._pcm[:drop]

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._queue.value:
            if self._started:
                self._lib.AudioQueueStop(self._queue, 1)
                self._started = False
            self._lib.AudioQueueDispose(self._queue, 1)
            self._queue = ctypes.c_void_p(0)

    def __enter__(self) -> "CoreAudioPlayer":
        self.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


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
    deadline = time.monotonic() + timeout
    last_err: Optional[OSError] = None
    while True:
        sock: Optional[socket.socket] = None
        try:
            if tcp:
                host, port_str = tcp.rsplit(":", 1)
                sock = socket.create_connection((host, int(port_str)), timeout=2.0)
            elif unix_path:
                sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                sock.settimeout(2.0)
                sock.connect(unix_path)
            else:
                raise ValueError("either tcp or unix_path must be specified")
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
    player: Optional[CoreAudioPlayer] = None,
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


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Stream live 16-bit PCM from a QEMU serial socket to macOS CoreAudio."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--tcp", help="TCP host:port of QEMU serial server (e.g. 127.0.0.1:4555)")
    src.add_argument("--unix", help="Unix socket path of QEMU serial server")
    src.add_argument("--stdin", action="store_true", help="Read raw PCM from stdin")
    parser.add_argument("--wav-tee", type=Path, help="Tee received PCM to a WAV file")
    parser.add_argument(
        "--no-audio-device",
        action="store_true",
        help="Do not open CoreAudio output (for headless verification)",
    )
    parser.add_argument("--sample-rate", type=int, default=DEFAULT_SAMPLE_RATE)
    parser.add_argument("--channels", type=int, default=DEFAULT_CHANNELS)
    parser.add_argument("--connect-timeout", type=float, default=30.0)
    parser.add_argument("--idle-timeout", type=float, default=0.0)
    parser.add_argument("--max-bytes", type=int, default=0)
    args = parser.parse_args(argv)

    stop_event = threading.Event()

    def _handle_sig(_signum: int, _frame: object) -> None:
        stop_event.set()

    signal.signal(signal.SIGINT, _handle_sig)
    signal.signal(signal.SIGTERM, _handle_sig)

    player: Optional[CoreAudioPlayer] = None
    sock: Optional[socket.socket] = None
    try:
        if not args.no_audio_device:
            player = CoreAudioPlayer(
                sample_rate=args.sample_rate,
                channels=args.channels,
            )
            player.start()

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
            stop_event=stop_event,
            max_bytes=args.max_bytes,
            idle_timeout=args.idle_timeout,
        )
        print(
            f"NAC_COREAUDIO_STREAM bytes={stats['bytes']} frames={stats['frames']} "
            f"chunks={stats['chunks']} wav_tee={stats['wav_tee'] or 'none'}",
            file=sys.stderr,
        )
        return 0
    finally:
        if sock is not None:
            sock.close()
        if player is not None:
            player.close()


if __name__ == "__main__":
    raise SystemExit(main())
