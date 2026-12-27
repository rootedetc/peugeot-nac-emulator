#!/usr/bin/env python3
"""Zero-dependency live macOS CoreAudio PCM streamer for QEMU serial sockets.

Reads raw 44100 Hz 16-bit stereo signed little-endian PCM from a QEMU second
serial chardev (TCP or Unix socket, or stdin) and plays it live through macOS
AudioToolbox.framework (AudioQueue) using Python ctypes only.

Supports --wav-tee <path> and --no-audio-device for deterministic headless
verification.

The socket/frame/loop plumbing is host-neutral and lives in ``host_pcm`` (the
Linux sink, ``linux_pcm_stream.py``, shares it); this module only owns the
AudioToolbox output. ``FrameAligner``, ``connect_socket``, ``stream_pcm`` and
the ``DEFAULT_*`` format constants stay importable from here for callers that
already use them.
"""

from __future__ import annotations

import argparse
import ctypes
import signal
import socket
import sys
import threading
from pathlib import Path
from typing import BinaryIO, Optional

from host_pcm import (  # noqa: F401  (re-exported names)
    DEFAULT_CHANNELS,
    DEFAULT_SAMPLE_RATE,
    DEFAULT_SAMPLE_WIDTH,
    FrameAligner,
    connect_socket,
    stream_pcm,
)

# CoreAudio constants
K_AUDIO_FORMAT_LINEAR_PCM = 0x6C70636D  # 'lpcm'
K_LINEAR_PCM_FORMAT_FLAG_IS_SIGNED_INTEGER = 1 << 2
K_LINEAR_PCM_FORMAT_FLAG_IS_PACKED = 1 << 3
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
                status = self._lib.AudioQueueStop(self._queue, 1)
                self._started = False
                if status != 0:
                    print(
                        f"NAC_COREAUDIO_STREAM stop_status={status}",
                        file=sys.stderr,
                    )
            status = self._lib.AudioQueueDispose(self._queue, 1)
            if status != 0:
                print(
                    f"NAC_COREAUDIO_STREAM dispose_status={status}",
                    file=sys.stderr,
                )
            self._queue = ctypes.c_void_p(0)
        self._buffers = []

    def __enter__(self) -> "CoreAudioPlayer":
        self.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self.close()


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Stream live 16-bit PCM from a QEMU serial socket to macOS CoreAudio."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--tcp", help="TCP host:port of QEMU serial server (e.g. 127.0.0.1:4555)")
    src.add_argument("--unix", help="Unix socket path of QEMU serial server")
    src.add_argument("--stdin", action="store_true", help="Read raw PCM from stdin")
    src.add_argument(
        "--check-player",
        action="store_true",
        help="print CoreAudio availability and exit (0 ready, 1 unavailable)",
    )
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

    if args.check_player:
        try:
            _load_audiotoolbox()
        except (RuntimeError, OSError) as exc:
            print(f"NAC_PCM_PLAYER state=missing {exc}", file=sys.stderr)
            return 1
        print(
            "NAC_PCM_PLAYER state=ready name=coreaudio path=AudioToolbox",
            file=sys.stderr,
        )
        return 0

    stop_event = threading.Event()
    sock: Optional[socket.socket] = None
    player: Optional[CoreAudioPlayer] = None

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
        if player is not None:
            player.close()
        print(
            f"NAC_COREAUDIO_STREAM bytes={stats['bytes']} frames={stats['frames']} "
            f"chunks={stats['chunks']} wav_tee={stats['wav_tee'] or 'none'}",
            file=sys.stderr,
        )
        return 0
    except (TimeoutError, ValueError, RuntimeError, OSError) as exc:
        print(
            f"NAC_COREAUDIO_STREAM error={type(exc).__name__} {exc}",
            file=sys.stderr,
        )
        return 1
    finally:
        if sock is not None:
            sock.close()
        if player is not None:
            player.close()


if __name__ == "__main__":
    raise SystemExit(main())
