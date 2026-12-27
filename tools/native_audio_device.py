#!/usr/bin/env python3
"""Genuine USB-audio lane for the native (sabrelite) QEMU boot.

The stock 3.10.53 rootfs ships `kernel/sound/usb/snd-usb-audio.ko` and
`modules.alias` carries the generic USB-audio-class alias
(`usb:v*p*d*dc*dsc*dp*ic01isc01ip*in*`), so a QEMU `usb-audio` device on the
emulated ChipIdea bus is claimed by the shipped driver with no guest change.
That replaces the 115200-baud `ttymxc1` UART bridge (slower than real time,
witness only) as the default `--audio-live` lane.

This module only decides QEMU argv. It never touches the guest, the firmware
image or the host audio stack; the host backend is `none` unless a live sink is
explicitly reachable, so a headless boot can never fail on a missing sound
server.
"""

from __future__ import annotations

import argparse
import platform as host_platform
import sys

AUDIODEV_ID = "nacaudio"
DEVICE_ID = "nac-usb-audio"
# The card gets its own ChipIdea root port. Every ChipIdea bus on sabrelite is a
# single-port EHCI (no companion controller, no hub), so a second device on an
# occupied bus fails at realize time:
#   qemu-system-arm: -device usb-tablet,bus=usb-bus.3: tried to attach usb
#   device QEMU USB Tablet to a bus with no free ports
# The shipped board.dtb exposes three of the four controllers the machine
# creates, so only usb-bus.0, usb-bus.1 and usb-bus.3 can ever reach the guest
# (verified: they enumerate as usb 1-1, 2-1 and 3-1 = ci_hdrc.0/.1/.2). A device
# on usb-bus.2 is realized by QEMU and then never seen by Linux -- no USB bus, no
# snd-usb-audio, silent fallback to the pipe sink. The launcher pins
# usb-bus.3 to the usb-tablet. Solo persist takes usb-bus.1; --usb-mp3 and
# --nav-map take usb-bus.0 (combined media share one usb-bot there, which
# frees usb-bus.1). usb-bus.0 is the default card port when it is free.
BUS = "usb-bus.0"
# Buses a usb-audio card may take in the stock lane. usb-bus.1 is free when
# persist is off, or when persist shares the usb-bot on usb-bus.0 with
# --usb-mp3/--nav-map; the launcher owns that occupancy check and auto-places
# the card on usb-bus.1 when usb-bus.0 holds storage. Everything else can
# never work here: usb-bus.3 is the usb-tablet's single root port (a second
# device there fails realize), usb-bus.2 is absent from the shipped
# board.dtb (QEMU realizes a card there but the guest never enumerates it --
# the silent pipe-sink fallback), and any other string is not a sabrelite
# ChipIdea bus at all (a comma in it would also inject extra QEMU device
# properties). Reject them before boot instead of letting the probe report
# "supported" for a bus the real command line cannot use.
FREE_BUSES = ("usb-bus.0", "usb-bus.1")

BACKENDS = ("none", "wav", "coreaudio", "pa", "pipewire", "alsa", "sdl", "oss",
            "jack", "dsound", "spice")


def guest_bus_default() -> str:
    return BUS


def resolve_backend(live: bool, headless: bool, backend: str | None,
                    wav_tee: str | None,
                    system: str | None = None) -> str:
    """Return the `-audiodev` driver spec (without the id).

    Precedence, highest first:
      1. explicit backend (NAC_AUDIO_BACKEND / --backend)
      2. NAC_AUDIO_WAV_TEE -> wav capture file (works headless)
      3. headless or not live -> none (never open a host device implicitly)
      4. platform live default: macOS coreaudio, Linux pa
    """
    system = system or host_platform.system()
    chosen = (backend or "auto").strip().lower()
    tee = (wav_tee or "").strip()
    if chosen not in ("auto", "") and chosen not in BACKENDS:
        raise ValueError(
            f"unknown audio backend {backend!r} (choose from {', '.join(BACKENDS)})")
    if tee and chosen not in ("auto", "", "wav"):
        raise ValueError("NAC_AUDIO_WAV_TEE needs the wav backend; unset "
                         "NAC_AUDIO_BACKEND or set NAC_AUDIO_BACKEND=wav")
    if chosen == "wav" and not tee:
        raise ValueError("NAC_AUDIO_BACKEND=wav needs NAC_AUDIO_WAV_TEE=<file>")
    if chosen in ("auto", ""):
        if tee:
            chosen = "wav"
        elif headless or not live:
            chosen = "none"
        elif system == "Darwin":
            chosen = "coreaudio"
        elif system == "Linux":
            chosen = "pa"
        else:
            raise ValueError(f"no default live audio backend on {system}")
    spec = chosen
    if chosen == "wav":
        spec = f"wav,path={tee}"
    return spec


def audio_argv(spec: str, bus: str | None = None) -> list[str]:
    """QEMU argv for the genuine USB-audio device."""
    bus = bus or guest_bus_default()
    if any(ch.isspace() for ch in spec):
        raise ValueError(f"audio path must not contain whitespace: {spec!r}")
    if bus not in FREE_BUSES:
        raise ValueError(
            f"usb-audio bus must be one of {', '.join(FREE_BUSES)} "
            f"(got {bus!r}): usb-bus.3 is reserved for the usb-tablet and "
            f"usb-bus.2 is absent from the shipped board.dtb")
    return [
        "-audiodev", f"{spec},id={AUDIODEV_ID}",
        "-device", f"usb-audio,audiodev={AUDIODEV_ID},bus={bus},id={DEVICE_ID}",
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true",
                        help="host sink requested (--audio-live)")
    parser.add_argument("--headless", action="store_true",
                        help="no display device; default to the none backend")
    parser.add_argument("--backend", default=None,
                        help="NAC_AUDIO_BACKEND (auto|none|wav|coreaudio|pa|...)")
    parser.add_argument("--wav-tee", default=None,
                        help="NAC_AUDIO_WAV_TEE capture file")
    parser.add_argument("--bus", default=None, help=f"USB bus (default {BUS})")
    parser.add_argument("--print-backend", action="store_true",
                        help="print only the resolved backend spec")
    args = parser.parse_args(argv)
    try:
        spec = resolve_backend(args.live, args.headless, args.backend,
                               args.wav_tee)
        if args.print_backend:
            print(spec)
            return 0
        words = audio_argv(spec, args.bus)
    except ValueError as exc:
        print(f"native_audio_device: {exc}", file=sys.stderr)
        return 2
    # One line, whitespace-joined: the launcher feeds it to `set -- $...`, the
    # same contract tools/native_vuc_persist_hook.sh uses for vuc_qemu_args.
    print(" ".join(words))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
