# SPDX-License-Identifier: GPL-3.0-or-later
"""Continental ntw.ko RTP frames (offline) and the ECSPI1 VUC inject queue.

The QEMU ECSPI1 VUC peer (``tools/patches/qemu-vuc-sync.patch``, opt-in via
``NAC_NATIVE_VUC_SYNC=1``) has two independent host-side inputs:

* ``NAC_VUC_HOME_TRIGGER_PATH`` — the original single-purpose HOME counter
  (kept byte-for-byte compatible: one channel-5 HOME press per increment);
* ``NAC_VUC_INJECT_PATH`` — the generalized queue added here: complete,
  already-framed RTP packets, one hex line per frame, that the peer clocks to
  the guest exactly like guest-side ECSPI1 traffic.
* ``NAC_VUC_TX_CAPTURE_PATH`` — optional guest->host export: the same peer
  appends every checksum-valid guest ECSPI1 TX RTP frame as one hex line when
  the variable is set (zero overhead when unset). ``TxCaptureReader``,
  ``VucBridge`` and ``TcpVucBridge`` decode those frames and bridge a framed
  TCP VuC peer (the launcher's localhost BSI server) both ways:

      python3 tools/native_vuc_rtp.py --queue PATH --tx-capture PATH \
          --connect-tcp 127.0.0.1:PORT

Everything in this module is offline: it encodes frames and (optionally)
appends them to a queue file. No guest, no QEMU run, no firmware bytes.

The host CLI writes one frame per invocation into a running guest's queue:

    python3 tools/native_vuc_rtp.py --queue PATH home
    python3 tools/native_vuc_rtp.py --queue PATH can <hex>
    python3 tools/native_vuc_rtp.py --queue PATH chan 7 <hex>
    python3 tools/native_vuc_rtp.py --slot N home
    python3 tools/native_vuc_rtp.py --queue PATH --tx-capture TX \
        --connect-tcp 127.0.0.1:PORT

A fresh process per frame means the encoded data sequence restarts at 0 every
invocation, so it is only advisory: the QEMU peer stamps the link's own
``s->vuc_rx_seq`` and recomputes the negotiated checksum on every data frame it
clocks to the guest (admin frames, e.g. SYNC ``0x60``, travel verbatim). The
appends are taken under ``fcntl.flock(LOCK_EX)`` on the queue file, matching the
peer's ``LOCK_EX | LOCK_NB`` read-and-truncate, so no line is ever lost.

``run-native-qemu.sh`` arms that queue (``NAC_NATIVE_VUC_SYNC=1``, ``--stock-ui``,
``--vcar`` or an explicit ``NAC_VUC_INJECT_PATH``) and prints its path in one
``NAC_VUC_INJECT path=...`` marker line on the boot's stderr.

Honesty boundary (see ``notes/re/vuc-sim-emmc-storage-2026-12-12.md``):

* verified: SOF ``aa aa``, FC/control byte, length byte, XOR (type 1) and
  shifted-sum (type 2) checksums, the 32-frame data sequence window, admin
  SYNC ``control 0x60`` / empty payload, channel ``0x05`` = ``/dev/vuc_key``
  with the HOME payload ``05 01 24 05 01`` and the faceplate FMUX key payload
  ``05 01 <hnetFlux> 05 01`` (the stock EHnetFlux codes below come from
  ``libHmiCommon.so``'s ``uifwk::myenumutils::toString(EHnetFlux)`` switch and
  the HOME frame ``0f 01 24 05 01`` verified on the wire), channel ``0x01`` = ``/dev/vuc_can``
  and the LC lifecycle payload ``01 02 02``;
* NOT verified: capture of the other keys end-to-end in QEMU (their wire
  frames are derived from stock enum values and the verified HOME frame
  layout), steering-wheel physical mappings, event timing and device routing,
  and every CAN payload layout. Event profiles are based on the referenced
  project and remain unverified in this emulator.
"""
import argparse
import fcntl
import os
import re
import socket
import subprocess
import time
from enum import IntEnum
from functools import reduce
from operator import xor
from pathlib import Path

from qemu_slots import MAX_SLOT


# Wave 2 reference records only. See docs/NACTWIN-REFERENCE.md.
VUC_KEY3_CHANNEL = 0x33  # ntw device routing id; mirrored records retain 0x05
EHnetFlux = IntEnum("EHnetFlux", """
    CLIMATE NAVIGATION DRIVE MEDIA WEB SETTINGS PHONE MICROPHONE MODE SOURCE
    WHEEL_SEEK_UP WHEEL_SEEK_DOWN WHEEL_VOLUME_UP WHEEL_VOLUME_DOWN
    WHEEL_SOURCE_PHONE WHEEL_LIST WHEEL_AUDIO_OK WHEEL_SOURCE WHEEL_MENU_OK
    WHEEL_BACK WHEEL_MODE LEFT_STALK WHEEL_PHONE WHEEL_PUSH_MODE RIGHT_STALK
    CITY_PARK MEMORY WHEEL_MUTE MODE_SOURCE STANDBY WHEEL_VOICE EJECT
    MULTI_DRIVE UNKNOWN_21 CLIMATE_OPTIONS DARK MENU LIST_MINUS LIST_PLUS
    LIST_PHONE LIST_CONFIRM SOURCE_MUTE MASSAGE_DRIVER MASSAGE_PASSENGER
""", start=0)
EPressType = IntEnum("EPressType", """
    P SUP MP RP UNKNOWN_04 SP LP VLP VVLP RELEASE SMP MPR LPALL LPW VLPW VVLPW VSP
""", start=0)


def key3_record(flux, press):
    """Return (device id, mirrored key body) for offline routing."""
    return VUC_KEY3_CHANNEL, bytes((5, 1, EHnetFlux(flux), EPressType(press)))


def decode_key3(device, body):
    if device != VUC_KEY3_CHANNEL or len(body) != 4 or body[:2] != b"\x05\x01":
        raise ValueError("invalid key3 button record")
    return EHnetFlux(body[2]), EPressType(body[3])


# Name -> (request prefix, response prefix, allowed values)
_OCTET = range(256)
_SUBCHANNELS = {
    "beep": (b"\x61\x01", b"\x21\x02", _OCTET),
    "unmuted": (b"\x61\x04", None, (0, 1)),
    "engine_sound": (b"\x4b\x01", b"\x0b\x02", (0, 1)),
    "smps": (b"\x62\x01", b"\x22\x02", _OCTET),
    "app_mode": (b"\x01\x02", None, (1, 2, 3, 0x30)),
    "diagnosis": (b"\x01\x04", None, range(0, 0x40, 8)),
    "emergency_shutdown": (b"\x01\x07", None, (0,)),
    "popup": (b"\x01\x0b", None, (*range(1, 8), *range(129, 136))),
    "degraded": (b"\x01\x10", None, _OCTET),
    "fast_shutdown": (b"\x01\x11", None, (0,)),
}


def encode_subchannel(name, value, *, response=False):
    request, reply, allowed = _SUBCHANNELS[name]
    prefix = reply if response else request
    if prefix is None or value not in allowed:
        raise ValueError("unsupported direction or value")
    return prefix + bytes([value])


def decode_subchannel(data):
    """Return (name, value, is_response). Accept zero-padded device writes."""
    if len(data) < 3 or any(data[3:]):
        raise ValueError("invalid subchannel length or padding")
    for name, (request, reply, allowed) in _SUBCHANNELS.items():
        if data[:2] in (request, reply) and data[2] in allowed:
            return name, data[2], data[:2] == reply
    raise ValueError("unknown subchannel message or invalid value")


def subchannel_reply(data):
    name, value, response = decode_subchannel(data)
    if not response and _SUBCHANNELS[name][1] is not None:
        return encode_subchannel(name, value, response=True)
    return None


# Wave 2 aud/engsnd/rad subchannel responders (docs/NACTWIN-REFERENCE.md).
# These are explicit, opt-in helpers: nothing in the default bridge, queue or
# guest audio-offline shim calls them implicitly.  The numeric ids are the
# reply subchannel prefixes of each device group, not RTP channel numbers.
VUC_AUD_ACK_ID = 0x21
VUC_ENGSND_ACK_ID = 0x0B
VUC_RAD_ACK_ID = 0x22
VUC_ACK_GROUPS = {
    "aud": ("beep", "unmuted"),
    "engsnd": ("engine_sound",),
    "rad": ("smps",),
}
_VUC_ACK_IDS = {
    VUC_AUD_ACK_ID: "aud",
    VUC_ENGSND_ACK_ID: "engsnd",
    VUC_RAD_ACK_ID: "rad",
}


def vuc_ack_device(device):
    """Resolve an aud/engsnd/rad device name or 0x21/0x0b/0x22 id."""
    if isinstance(device, str):
        key = device.strip().lower()
        if key in VUC_ACK_GROUPS:
            return key
    elif isinstance(device, int) and not isinstance(device, bool):
        key = _VUC_ACK_IDS.get(device)
        if key is not None:
            return key
    raise ValueError("unknown VUC ack device %r (expected aud, engsnd or rad)"
                     % (device,))


def vuc_ack(device, data):
    """Return the opt-in acknowledgement for one aud/engsnd/rad write.

    ``data`` is the three-byte subchannel request (zero-padded device writes
    are accepted, like :func:`decode_subchannel`).  Returns ``None`` when the
    request has no reply (``61 04 <unmuted>`` mute) or when ``data`` is
    already an acknowledgement.  Raises ``ValueError`` for a message belonging
    to another group or for invalid values/padding.  No transport state is
    touched: callers opt in by forwarding the returned bytes themselves.
    """
    key = vuc_ack_device(device)
    name, value, is_response = decode_subchannel(data)
    if name not in VUC_ACK_GROUPS[key]:
        raise ValueError("%s is not a %s subchannel" % (name, key))
    if is_response or _SUBCHANNELS[name][1] is None:
        return None
    return encode_subchannel(name, value, response=True)


def aud_ack(data):
    """Ack for /dev/vuc_aud: beep ``61 01 <lvl>`` -> ``21 02 <lvl>``; mute None."""
    return vuc_ack("aud", data)


def engsnd_ack(data):
    """Ack for /dev/vuc_engsnd: ``4b 01 <on>`` -> ``0b 02 <on>``."""
    return vuc_ack("engsnd", data)


def rad_ack(data):
    """Ack for /dev/vuc_rad: SMPS ``62 01 <cfg>`` -> ``22 02 <cfg>``."""
    return vuc_ack("rad", data)


class VucSubchannelResponder:
    """Explicit opt-in responder for the aud/engsnd/rad ack groups."""

    def __init__(self, devices=("aud", "engsnd", "rad")):
        enabled = []
        for device in devices:
            key = vuc_ack_device(device)
            if key not in enabled:
                enabled.append(key)
        if not enabled:
            raise ValueError("at least one VUC ack device must be enabled")
        self.devices = tuple(enabled)

    def respond(self, device, data):
        key = vuc_ack_device(device)
        if key not in self.devices:
            raise ValueError("VUC ack device %s is not enabled" % key)
        return vuc_ack(key, data)


def frame(control, payload=b"", *, crc_type=1):
    """Encode the body at ntw.ko 0x5c98 (admin) or 0x5e30 (data)."""
    if not 0 <= control < 128 or len(payload) > 251:
        raise ValueError("invalid control or length")
    if bool(control >> 5) == bool(payload):
        raise ValueError("admin requires zero length, data requires payload")
    body = bytes([control, len(payload)]) + payload
    if crc_type == 1:
        check = reduce(xor, body)
    elif crc_type == 2:
        check = ((sum(body) << 3) | 1) & 255
    else:
        raise ValueError("select negotiated checksum type 1 or 2")
    return b"\xaa\xaa" + body + bytes([check])


def decode(packet, *, crc_type=1):
    """Validate one complete unpadded frame and return control and payload."""
    if len(packet) < 5 or packet != frame(packet[2], packet[4:-1], crc_type=crc_type):
        raise ValueError("bad RTP frame")
    return packet[2], packet[4:-1]


def decode_tx_packet(packet):
    """Decode a guest TX RTP frame using either negotiated checksum type.

    Returns ``(crc_type, control, payload)``. The ECSPI1 peer negotiates XOR
    (type 1) or the shifted sum (type 2) at boot, so a capture line written by
    QEMU may carry either checksum.
    """
    packet = bytes(packet)
    if len(packet) < 5 or packet[:2] != b"\xaa\xaa":
        raise ValueError("bad RTP frame")
    for crc_type in (1, 2):
        try:
            control, payload = decode(packet, crc_type=crc_type)
            return crc_type, control, payload
        except ValueError:
            pass
    raise ValueError("bad RTP frame")


def user_on_request(payload):
    """Stock LC input signature. ProductLcSession is a downstream NSM output."""
    return len(payload) >= 3 and payload[0] & 63 == 1 and payload[1:3] == b"\x02\x02"


VUC_KEY_CHANNEL = 0x05
VUC_HOME_KEY_PAYLOAD = bytes.fromhex("05 01 24 05 01")
VUC_CAN_CHANNEL = 0x01
# Wire headers verified in shipped libCanPlugIn.so (44.07.33.32, SHA-256
# e2187e0e2b7939b6d59a13d9e04a5d369140ca7f8117d8cd5cea540fc24aa5e1):
# NAC->VuC always writes 0x42; real VuC->NAC uses 0x02 (CCanPlugIn ignores byte 0).
VUC_CAN_TX_HEADER = 0x42
VUC_CAN_RX_HEADER = 0x02
VUC_LC_ON_REQUEST_PAYLOAD = bytes.fromhex("01 02 02")
VUC_ADMIN_SYNC_CONTROL = 0x60
MAX_SEQ = 32

# Verified stock faceplate FMUX hnetFlux codes.  The 5-byte /dev/vuc_key
# frame the vehicle sends is {steering=0x0f, sswType=0x01, hnetFlux,
# pressType=0x05 (PRESS_TYPE_SP), pressed=0x01}; on RTP channel 5 the channel
# byte replaces the steering byte, giving payload ``05 01 <flux> 05 01``.
# Each flux value is the numeric enum value returned by the shipped
# ``uifwk::myenumutils::toString(MyEnum::EHnetFlux)`` switch in libHmiCommon
# (44.07.33.32); HOME (INFO_FMUX_MENU = 0x24) is the end-to-end verified one.
VUC_KEY_SSW_TYPE = 0x01
VUC_KEY_PRESS_TYPE = 0x05
VUC_KEY_PRESSED = 0x01
VUC_FMUX_KEYS = {
    "climate": 0x00,          # INFO_FMUX_CLIMATE
    "nav": 0x01,              # INFO_FMUX_NAV
    "drive": 0x02,            # INFO_FMUX_DRIVE
    "media": 0x03,            # INFO_FMUX_MEDIA
    "web": 0x04,              # INFO_FMUX_WEB (Applications)
    "config": 0x05,           # INFO_FMUX_CONFIG (Settings / Vehicle)
    "phone": 0x06,            # INFO_FMUX_PHONE
    "climate_options": 0x22,  # INFO_FMUX_CLIMATE_OPTIONS
    "menu": 0x24,             # INFO_FMUX_MENU (HOME)
    "volume_up": 0x65,        # INFO_FMUX_VOLUME_UP
    "volume_down": 0x66,      # INFO_FMUX_VOLUME_DWN
}



# Control values and press profiles adapted from DrumSlayers/psa-nac-emulator,
# cockpit/keys.py and KEYS.md, GPL-3.0-or-later. Codes are established by
# factory metadata; physical mapping, routing and timing remain assumptions.
VUC_CONTROLS = {
    **VUC_FMUX_KEYS,
    "amplify": 0x20, "volume": 0x1d, "voice": 0x1e,
    "wheel_vol_up": 0x0c, "wheel_vol_down": 0x0d, "wheel_mute": 0x1b,
    "src": 0x11, "wheel_phone": 0x16, "wheel": 0x10, "list": 0x0f,
    "seek_prev": 0x0b, "seek_next": 0x0a,
}
# These controls act on the simulated car, never as an EHnetFlux key.
BSI_CONTROLS = {
    "stop_start": "stop_start", "defrost_front": "defrost",
    "recirc": "recirc", "defrost_rear": "rear_defrost",
    "clim_off": "off", "hazard": "hazard",
}
ROTARY_CONTROLS = {"volume": (0, 1), "wheel": (1, -1)}


def control_key_payload(key, value, *, acceleration=None):
    """Channel-5 key event; optional fifth byte is acceleration.

    This is distinct from the legacy five-byte single-frame FMUX payload.
    Routing to vuc_key2 and the physical press timing are not verified.
    """
    if key not in VUC_CONTROLS:
        raise ValueError("unknown VUC control: %s" % key)
    if not isinstance(value, int) or not 0 <= value <= 255:
        raise ValueError("press type must be a byte")
    payload = bytes((5, 1, VUC_CONTROLS[key], value))
    if acceleration is not None:
        if not isinstance(acceleration, int) or not 0 <= acceleration <= 255:
            raise ValueError("acceleration must be a byte")
        payload += bytes((acceleration,))
    return payload


def rotary_payload(control, steps, *, acceleration=None):
    """Positive steps mean clockwise volume or upward steering knob."""
    if control not in ROTARY_CONTROLS:
        raise ValueError("unknown rotary control: %s" % control)
    if not isinstance(steps, int) or not -127 <= steps <= 127 or not steps:
        raise ValueError("steps must be a nonzero integer in -127..127")
    number, direction = ROTARY_CONTROLS[control]
    payload = bytes((5, 2, number, (steps * direction) & 255))
    if acceleration is not None:
        if not isinstance(acceleration, int) or not 0 <= acceleration <= 255:
            raise ValueError("acceleration must be a byte")
        payload += bytes((acceleration,))
    return payload


def key_event_values(key, action):
    """Return assumed VuC event sequence for short, long, or very-long interaction.

    For interactive use, send the first event on press, intermediate events
    while held, and the final event on release. No duration is implied here.
    ``very_long`` (VLP 0x07) and ``very_very_long`` (VVLP 0x08) apply only to
    standard keys whose long release is LP (0x06), ending with RELEASE (0x09).
    """
    if key not in VUC_CONTROLS:
        raise ValueError("unknown VUC control: %s" % key)
    if action == "short":
        return (0, 0x10) if key == "voice" else ((0, 0x10, 5) if key.startswith("seek_") else (0, 5))
    if action == "long":
        return (0, 0x0f) if key == "voice" else ((0, 2, 0x0b) if key.startswith("seek_") else (0, 0x0d, 6))
    if action in ("very_long", "very_very_long"):
        if key == "voice" or key.startswith("seek_"):
            raise ValueError("%s has no %s press variant" % (key, action))
        return (0, 0x0d, 0x07, 0x09) if action == "very_long" else (0, 0x0d, 0x07, 0x08, 0x09)
    raise ValueError("action must be short, long, very_long, or very_very_long")


def control_frames(key, action, *, start=0, crc_type=1):
    """Encode a complete event sequence with consecutive RTP sequence values."""
    seq = Sequencer(start)
    return [record_frame(seq.take(5), 5, control_key_payload(key, value), crc_type=crc_type)
            for value in key_event_values(key, action)]


def fmux_key_payload(key):
    """Build the verified channel-5 payload for a faceplate FMUX key.

    ``key`` is either a name from :data:`VUC_FMUX_KEYS` or an already-resolved
    0..255 hnetFlux byte.  Only the HOME flux (0x24) has been captured on the
    wire; the rest come from the shipped EHnetFlux enum table.
    """
    if isinstance(key, str):
        try:
            flux = VUC_FMUX_KEYS[key.lower()]
        except KeyError:
            raise ValueError("unknown FMUX key %r (known: %s)"
                             % (key, ", ".join(sorted(VUC_FMUX_KEYS)))) from None
    else:
        flux = int(key)
        if not 0 <= flux <= 0xFF:
            raise ValueError("hnetFlux code must be in 0..255")
    return bytes([VUC_KEY_CHANNEL, VUC_KEY_SSW_TYPE, flux,
                  VUC_KEY_PRESS_TYPE, VUC_KEY_PRESSED])


def fmux_key_frame(seq, key, *, crc_type=1):
    """Encode one faceplate FMUX key press on channel 5 (/dev/vuc_key)."""
    if not 0 <= seq < MAX_SEQ:
        raise ValueError("RTP data sequence must be in 0..31")
    return frame(seq, fmux_key_payload(key), crc_type=crc_type)


def home_key_frame(seq, *, crc_type=1):
    """Encode an authentic Continental RTP channel-5 (/dev/vuc_key) HOME press."""
    if not 0 <= seq < MAX_SEQ:
        raise ValueError("RTP data sequence must be in 0..31")
    return frame(seq, VUC_HOME_KEY_PAYLOAD, crc_type=crc_type)


def admin_sync_frame(*, crc_type=1):
    """The admin SYNC frame the peer answers with (control 0x60, no payload)."""
    return frame(VUC_ADMIN_SYNC_CONTROL, b"", crc_type=crc_type)


def record_payload(channel, body):
    """Validate a wire payload whose first byte is the VUC channel.

    ``channel`` is the first payload byte ntw.ko dispatches on (0x05 key,
    0x01 CAN) and the payload is taken verbatim: nothing is added, so a CAN
    body that happens to start with the same byte value is never mangled. The
    body is caller-supplied — only the HOME key payload and the LC ``01 02 02``
    lifecycle payload are verified; other hard keys and every CAN layout must
    come from the caller, not from a guess in this module.
    """
    if not 0 < channel < MAX_SEQ:
        raise ValueError("VUC channel must be in 1..31")
    body = bytes(body)
    if not body:
        raise ValueError("empty VUC data payload")
    if body[0] != channel:
        raise ValueError("VUC payload must start with its channel byte 0x%02x"
                         % channel)
    if len(body) > 251:
        raise ValueError("VUC data payload exceeds 251 bytes")
    return body


def record_frame(seq, channel, body, *, crc_type=1):
    """Encode one data frame on ``channel`` (default sequence from a stream)."""
    if not 0 <= seq < MAX_SEQ:
        raise ValueError("RTP data sequence must be in 0..31")
    return frame(seq, record_payload(channel, body), crc_type=crc_type)


def parse_can_packet(packet, *, direction="any"):
    """Validate one VuC ``/dev/vuc_can`` packet and return (id, data).

    ``direction`` selects the allowed header byte: ``"tx"`` for NAC->VuC
    (``0x42``), ``"rx"`` for real VuC->NAC (``0x02``), or ``"any"`` for both.
    """
    packet = bytes(packet)
    if direction == "tx":
        prefixes = (b"\x42\x01", b"\x42\x02")
    elif direction == "rx":
        prefixes = (b"\x02\x01", b"\x02\x02")
    elif direction == "any":
        prefixes = (b"\x42\x01", b"\x42\x02", b"\x02\x01", b"\x02\x02")
    else:
        raise ValueError("direction must be 'tx', 'rx', or 'any'")
    if len(packet) < 5 or packet[:2] not in prefixes:
        raise ValueError("not a VuC CAN frame")
    can_id, length = int.from_bytes(packet[2:4], "big"), packet[4]
    if can_id > 0x7ff or length > 8 or len(packet) != 5 + length:
        raise ValueError("invalid VuC CAN frame")
    return can_id, packet[5:]


def can_channel_payload(packet):
    """Channel-1 wire payload ``01`` + complete VuC CAN packet."""
    parse_can_packet(packet)
    return bytes((VUC_CAN_CHANNEL,)) + bytes(packet)


def channel_payload_to_can(payload):
    """Strip the channel-1 byte and validate the VuC CAN packet."""
    payload = bytes(payload)
    if payload[:1] != bytes((VUC_CAN_CHANNEL,)):
        raise ValueError("expected CAN channel 1")
    packet = payload[1:]
    parse_can_packet(packet)
    return packet


def decode_guest_tx_packet(packet):
    """Decode one guest TX RTP frame into ``(control, can_id, data)``."""
    _crc_type, control, payload = decode_tx_packet(packet)
    if control >= MAX_SEQ:
        raise ValueError("guest TX frame is not a data frame")
    can_packet = channel_payload_to_can(payload)
    can_id, data = parse_can_packet(can_packet, direction="tx")
    return control, can_id, data


def decode_tx_line(line):
    """Decode one hex line from ``NAC_VUC_TX_CAPTURE_PATH``."""
    text = str(line).split("#", 1)[0]
    packet = _hex(text)
    return decode_guest_tx_packet(packet)


class Sequencer:
    """Per-stream 5-bit RTP data sequence, wrapping 31 -> 0.

    The guest's ntw.ko tracks the sequence per VUC char device, so the host
    keeps one counter per channel and never shares a counter across streams.
    """

    def __init__(self, start=0):
        if not 0 <= start < MAX_SEQ:
            raise ValueError("sequence start must be in 0..31")
        self._start = start
        self._next = {}

    def take(self, channel):
        """Return the next sequence for ``channel`` and advance it."""
        if not 0 < channel < MAX_SEQ:
            raise ValueError("VUC channel must be in 1..31")
        seq = self._next.get(channel, self._start)
        self._next[channel] = (seq + 1) % MAX_SEQ
        return seq

    def peek(self, channel):
        if not 0 < channel < MAX_SEQ:
            raise ValueError("VUC channel must be in 1..31")
        return self._next.get(channel, self._start)


# --- injection command protocol -------------------------------------------
#
# One command per line, parsed with ``encode_command``. A command produces
# exactly one frame; ``frames_from_script`` runs a whole block through a single
# Sequencer so a batch keeps per-channel sequencing intact.
#
#   home                     verified channel-5 HOME press (/dev/vuc_key)
#   fmux <name|hex>          faceplate FMUX key: verified stock EHnetFlux code
#                            (climate, nav, drive, media, web, config, phone,
#                             climate_options, menu, volume_up, volume_down) or
#                            an explicit 0..255 hnetFlux byte
#   key  <payload-hex>       channel-5 key press, payload INCLUDING the 0x05
#                            channel byte (only HOME is a verified payload)
#   can  <payload-hex>       channel-1 CAN frame (/dev/vuc_can), payload
#                            INCLUDING the 0x01 channel byte: ignition, life
#                            phase, outside temperature, vehicle state
#   chan <1..31> <hex>       any other VUC data channel; hex must start with
#                            the same channel byte
#   lc   [payload-hex]       LC input (defaults to the verified 01 02 02)
#   sync                     admin SYNC frame (control 0x60)
#   raw  <frame-hex>         an already-complete RTP frame, re-validated

COMMANDS = ("home", "fmux", "key", "can", "chan", "lc", "sync", "raw", "event", "rotary")


def _hex(text):
    cleaned = text.replace(" ", "").replace("\t", "")
    if not cleaned or len(cleaned) % 2:
        raise ValueError("hex payload must be an even, non-empty string")
    try:
        return bytes.fromhex(cleaned)
    except ValueError as exc:
        raise ValueError("hex payload is not hex: %s" % exc) from None


def encode_command(line, sequencer=None, *, crc_type=1, seq=None):
    """Encode one injection command line into a single RTP frame."""
    text = line.split("#", 1)[0].strip()
    if not text:
        raise ValueError("empty injection command")
    name, *rest = text.split()
    body = " ".join(rest)

    def next_seq(channel):
        if seq is not None:
            return seq
        if sequencer is None:
            return 0
        return sequencer.take(channel)

    if name == "home":
        if rest:
            raise ValueError("home takes no argument")
        return home_key_frame(next_seq(VUC_KEY_CHANNEL), crc_type=crc_type)
    if name == "fmux":
        if len(rest) != 1:
            raise ValueError("fmux takes one key name or hnetFlux byte")
        try:
            key = int(rest[0], 0)
        except ValueError:
            key = rest[0]
        return fmux_key_frame(next_seq(VUC_KEY_CHANNEL), key, crc_type=crc_type)
    if name == "event":
        if len(rest) != 2:
            raise ValueError("event needs a control and press type")
        return record_frame(next_seq(5), 5, control_key_payload(rest[0], int(rest[1], 0)), crc_type=crc_type)
    if name == "rotary":
        if len(rest) != 2:
            raise ValueError("rotary needs a control and signed steps")
        return record_frame(next_seq(5), 5, rotary_payload(rest[0], int(rest[1], 0)), crc_type=crc_type)
    if name == "sync":
        if rest:
            raise ValueError("sync takes no argument")
        return admin_sync_frame(crc_type=crc_type)
    if name == "raw":
        packet = _hex(body)
        decode(packet, crc_type=crc_type)
        return packet
    if name == "key":
        payload = _hex(body)
        return record_frame(next_seq(VUC_KEY_CHANNEL), VUC_KEY_CHANNEL, payload,
                            crc_type=crc_type)
    if name == "can":
        return record_frame(next_seq(VUC_CAN_CHANNEL), VUC_CAN_CHANNEL,
                            _hex(body), crc_type=crc_type)
    if name == "lc":
        payload = _hex(body) if body else VUC_LC_ON_REQUEST_PAYLOAD
        return record_frame(next_seq(VUC_CAN_CHANNEL), VUC_CAN_CHANNEL, payload,
                            crc_type=crc_type)
    if name == "chan":
        parts = body.split()
        if len(parts) < 2:
            raise ValueError("chan needs a channel and a hex payload")
        channel = int(parts[0], 0)
        return record_frame(next_seq(channel), channel,
                            _hex("".join(parts[1:])), crc_type=crc_type)
    raise ValueError("unknown injection command %r (expected one of %s)"
                     % (name, ", ".join(COMMANDS)))


def frames_from_script(text, *, crc_type=1, start=0):
    """Encode a multi-line injection script through one per-channel Sequencer."""
    sequencer = Sequencer(start)
    frames = []
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.split("#", 1)[0].strip()
        if not stripped:
            continue
        try:
            frames.append(encode_command(stripped, sequencer, crc_type=crc_type))
        except ValueError as exc:
            raise ValueError("line %d: %s" % (number, exc)) from None
    return frames


def format_queue_entry(packet):
    """One queue line: lowercase hex of a complete frame plus a newline."""
    if not isinstance(packet, (bytes, bytearray)):
        raise ValueError("queue entries are raw frame bytes")
    return bytes(packet).hex() + "\n"


def queue_text(packets):
    """Render frames as the text block the QEMU inject poll consumes."""
    return "".join(format_queue_entry(p) for p in packets)


def trigger_vuc_home(trigger_path, count):
    """Atomically bump the NAC_VUC_HOME_TRIGGER_PATH counter for QEMU ECSPI1."""
    if count < 1:
        raise ValueError("trigger count must be >= 1")
    from pathlib import Path
    p = Path(trigger_path)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(f"{int(count)}\n")
    tmp.replace(p)


def increment_home_counter(path):
    """Advance the running QEMU's HOME counter under the shared writer lock."""
    from pathlib import Path
    counter = Path(path)
    with counter.with_name(counter.name + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        count = int(counter.read_text().strip()) + 1
        trigger_vuc_home(counter, count)
    return count


class InjectQueue:
    """Append-only queue of RTP frames for ``NAC_VUC_INJECT_PATH``.

    The QEMU peer polls the file every 15 ms, clocks every checksum-valid
    whole line to the guest, then truncates what it consumed and leaves a
    partial trailing line queued. Sends are therefore whole-line atomic appends
    (one ``write`` per batch) taken under ``fcntl.flock(LOCK_EX)``, which the
    peer honours with ``LOCK_EX | LOCK_NB``: it skips a tick instead of
    truncating a line while it is being appended. Keep it single-writer and
    never edit the file by hand while a guest is running.

    The RTP data sequence in the encoded frames is only advisory: the peer
    stamps its own ``s->vuc_rx_seq`` (and recomputes the checksum) on every
    data frame, so a fresh CLI process per frame can never collide with the
    sequence ntw.ko already saw.
    """

    def __init__(self, path, *, crc_type=1):
        from pathlib import Path
        self.path = Path(path)
        self.crc_type = crc_type
        self.sequencer = Sequencer()

    def encode(self, *commands, seq=None):
        """Encode commands (not yet queued) into frames."""
        return [encode_command(c, self.sequencer, crc_type=self.crc_type, seq=seq)
                for c in commands]

    def pending(self):
        """Queue length in bytes, for a host-side wait loop."""
        try:
            return self.path.stat().st_size
        except FileNotFoundError:
            return 0

    def send(self, *commands):
        """Encode and append commands; returns the frames that were queued."""
        packets = self.encode(*commands)
        self.send_frames(packets)
        return packets

    def send_frames(self, packets):
        """Append already-framed packets as whole lines under an flock."""
        block = queue_text(packets)
        if not block:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="ascii") as fp:
            fcntl.flock(fp.fileno(), fcntl.LOCK_EX)
            try:
                fp.write(block)
                fp.flush()
            finally:
                fcntl.flock(fp.fileno(), fcntl.LOCK_UN)

    # The peer's poll rewrites the same file; ``enqueue`` names that contract
    # for callers that only care about "append these frames safely".
    def enqueue(self, packets):
        """Locked whole-line append (alias of send_frames)."""
        self.send_frames(packets)

    def encode_can(self, packet):
        """Encode one complete VuC CAN packet as a channel-1 RTP frame."""
        body = can_channel_payload(packet)
        channel = VUC_CAN_CHANNEL
        seq = self.sequencer.take(channel)
        return record_frame(seq, channel, body, crc_type=self.crc_type)

    def send_can(self, *packets):
        """Queue complete VuC CAN packets on channel 1; returns the frames."""
        frames = [self.encode_can(packet) for packet in packets]
        self.send_frames(frames)
        return frames


class TxCaptureReader:
    """Incremental tailer/parser for ``NAC_VUC_TX_CAPTURE_PATH``.

    QEMU appends one complete RTP frame as a lowercase hex line. Poll reads
    only new bytes, keeps a partial trailing line buffered, and restarts from
    offset zero if the file is truncated or replaced.
    """

    def __init__(self, path):
        self.path = Path(path)
        self.offset = 0
        self.identity = None
        self.mtime_ns = None
        self.pending = b""

    def feed(self, data):
        self.pending += bytes(data)
        frames = []
        while b"\n" in self.pending:
            line, self.pending = self.pending.split(b"\n", 1)
            text = line.decode("ascii", "replace").strip()
            if not text or text.startswith("#"):
                continue
            try:
                frames.append(decode_tx_line(text))
            except ValueError:
                continue
        return frames

    def poll(self):
        try:
            stat = self.path.stat()
        except OSError:
            return []
        identity = (stat.st_dev, stat.st_ino)
        rewritten = (stat.st_size == self.offset and self.offset > 0
                     and self.mtime_ns is not None
                     and stat.st_mtime_ns != self.mtime_ns)
        if (stat.st_size < self.offset
                or (self.identity is not None and self.identity != identity)
                or rewritten):
            self.offset = 0
            self.pending = b""
        self.identity = identity
        self.mtime_ns = stat.st_mtime_ns
        if stat.st_size <= self.offset:
            return []
        try:
            with self.path.open("rb") as handle:
                handle.seek(self.offset)
                data = handle.read()
        except OSError:
            return []
        self.offset += len(data)
        try:
            after = self.path.stat()
            self.identity = (after.st_dev, after.st_ino)
            self.mtime_ns = after.st_mtime_ns
        except OSError:
            pass
        return self.feed(data)


class VucBridge:
    """Bidirectional bridge between a host CAN source and VUC inject/TX files."""

    def __init__(self, queue=None, tx_capture=None, *, crc_type=1, strict=None):
        self.queue = InjectQueue(queue, crc_type=crc_type) if queue is not None else None
        self.tx = TxCaptureReader(tx_capture) if tx_capture is not None else None
        self.crc_type = crc_type
        if strict is None:
            raw = os.environ.get("NAC_VUC_STRICT")
            self.strict = None if raw is None else (raw.strip() != "0")
        else:
            self.strict = bool(strict)
        self.refused_count = 0
        self.flagged_count = 0

    def send_packet(self, packet):
        """Queue one VuC CAN packet as a channel-1 RTP frame."""
        if self.queue is None:
            raise RuntimeError("No VUC injection queue configured")
        return self.queue.send_can(packet)[0]

    def send_can(self, can_id, data, *, header=VUC_CAN_RX_HEADER):
        """Encode a host->guest CAN frame (defaults to real VuC ``0x02`` header)."""
        data = bytes(data)
        if not 0 <= can_id <= 0x7ff or len(data) > 8:
            raise ValueError("CAN frame must have an 11-bit ID and at most 8 bytes")
        if header not in (VUC_CAN_RX_HEADER, VUC_CAN_TX_HEADER):
            raise ValueError("header must be VUC_CAN_RX_HEADER (0x02) or VUC_CAN_TX_HEADER (0x42)")
        packet = bytes((header, 0x01)) + can_id.to_bytes(2, "big") + bytes((len(data),)) + data
        return self.send_packet(packet)

    def poll_tx(self):
        """Return new guest->host ``(can_id, data)`` frames from TX capture."""
        if self.tx is None:
            return []
        out = []
        tx_allowed = None
        if self.strict is not None:
            import vuc_can_rules
            tx_allowed = vuc_can_rules.TX_FRAME_IDS
        for _control, can_id, data in self.tx.poll():
            if tx_allowed is not None and can_id not in tx_allowed:
                if self.strict:
                    self.refused_count += 1
                    continue
                self.flagged_count += 1
            out.append((can_id, data))
        return out


def encode_record(packet):
    """u16 big-endian length prefix used by the framed VuC TCP protocol."""
    packet = bytes(packet)
    return len(packet).to_bytes(2, "big") + packet


def decode_records(buffer):
    """Consume complete u16-length-prefixed records from ``buffer`` in place."""
    packets = []
    while len(buffer) >= 2:
        size = int.from_bytes(buffer[:2], "big")
        if not 2 <= size <= 13:
            raise ValueError("invalid VuC record size")
        if len(buffer) < 2 + size:
            break
        packets.append(bytes(buffer[2:2 + size]))
        del buffer[:2 + size]
    return packets


def key_command(line):
    """Translate cockpit key lines to a channel-5 injection.

    Both logical devices carry 05-prefixed messages. The native wire has
    no verified second channel, so keep the payload intact.
    """
    fields = line.split()
    if len(fields) == 3 and fields[0] == "key" and fields[2] in ("down", "up"):
        name = fields[1].lower()
        name = {"car": "drive", "apps": "web", "home": "menu", "mute": "wheel_mute"}.get(name, name)
        data = control_key_payload(name, 0 if fields[2] == "down" else 5)
    elif len(fields) == 2 and fields[0] in ("vuckey", "vuckey2"):
        data = bytes.fromhex(fields[1])
        if len(data) not in (4, 5) or data[:2] not in (b"\x05\x01", b"\x05\x02"):
            raise ValueError("invalid key payload")
    else:
        raise ValueError("invalid key command")
    return "key " + data.hex()


class CanTextServer:
    """Local newline protocol, driven by poll() on the owner's event loop.

    Clients inject rx and keys. tx is guest output only. Pass captured
    frames to publish() when another component already owns the TX reader.
    """
    def __init__(self, bridge, *, path=None, port=None):
        if (path is None) == (port is None) or bridge.queue is None:
            raise ValueError("choose a Unix path or loopback port and supply a queue")
        self.bridge = bridge
        self.clients = {}
        self.path = Path(path) if path is not None else None
        self.listener = socket.socket(socket.AF_UNIX if self.path else socket.AF_INET,
                                      socket.SOCK_STREAM)
        try:
            self.listener.bind(str(self.path) if self.path else ("127.0.0.1", port))
            if self.path:
                self.inode = self.path.stat().st_ino
                self.path.chmod(0o600)
            self.listener.listen(8)
            self.listener.setblocking(False)
        except Exception:
            self.close()
            raise

    def close(self):
        for client in list(self.clients):
            self._drop(client)
        self.listener.close()
        if self.path and hasattr(self, "inode"):
            try:
                if self.path.stat().st_ino == self.inode:
                    self.path.unlink()
            except FileNotFoundError:
                pass

    def _drop(self, client):
        del self.clients[client]
        client.close()

    def publish(self, direction, ident, data):
        line = f"{direction} {ident:03X} {data.hex()}\n".encode()
        for client, (_, output) in list(self.clients.items()):
            if len(output) > 65536:
                self._drop(client)
            else:
                output.extend(line)

    def _line(self, line, output):
        fields = line.split()
        if fields == ["caps"]:
            output.extend(b"caps rx key\n")
        elif len(fields) in (2, 3) and fields[0] == "rx":
            ident = int(fields[1], 16)
            data = bytes.fromhex(fields[2]) if len(fields) == 3 else b""
            self.bridge.send_can(ident, data)
            self.publish("rx", ident, data)
        else:
            self.bridge.queue.send(key_command(line))

    def poll(self):
        if len(self.clients) < 16:
            try:
                client, _ = self.listener.accept()
            except BlockingIOError:
                pass
            else:
                client.setblocking(False)
                self.clients[client] = bytearray(), bytearray(b"caps rx key\n")
        for client, (pending, output) in list(self.clients.items()):
            if client not in self.clients:
                continue
            try:
                try:
                    chunk = client.recv(4096)
                except BlockingIOError:
                    chunk = None
                if chunk == b"":
                    self._drop(client)
                    continue
                if chunk:
                    pending.extend(chunk)
                    while b"\n" in pending and client in self.clients:
                        line, _, rest = pending.partition(b"\n")
                        pending[:] = rest
                        try:
                            if len(line) > 256:
                                raise ValueError("line too long")
                            self._line(line.decode("ascii"), output)
                        except ValueError:
                            output.extend(b"error invalid command\n")
                if client not in self.clients:
                    continue
                if len(pending) > 256 or len(output) > 65536:
                    self._drop(client)
                elif output:
                    del output[:client.send(output)]
            except BlockingIOError:
                pass
            except ConnectionError:
                self._drop(client)


class TcpVucBridge:
    """Bridge a framed TCP VuC peer (e.g. launcher bsi::Server) with VucBridge.

    Complete VuC CAN packets read from the socket are encoded onto the VUC
    inject queue; guest TX frames tailed from the capture file are sent back as
    framed VuC CAN packets. Control packets (READY/CATALOGUE/shutdown) are
    consumed by the handshake. ``send_ready`` sends READY on construction so a
    listening launcher BSI server immediately emits its state snapshot.
    """

    def __init__(self, sock, bridge, *, send_ready=True):
        self.sock = sock
        self.bridge = bridge
        self.input = bytearray()
        self.output = bytearray()
        if send_ready:
            self._queue(b"\x42\x00\x00\x00\x00\x01")
            self._drain()

    def _queue(self, packet):
        self.output.extend(encode_record(packet))

    def _drain(self):
        while self.output:
            try:
                count = self.sock.send(self.output)
            except BlockingIOError:
                return
            if not count:
                raise ConnectionError("CAN transport disconnected")
            del self.output[:count]

    def poll(self):
        self._drain()
        while True:
            try:
                chunk = self.sock.recv(4096)
            except BlockingIOError:
                break
            if not chunk:
                raise ConnectionError("CAN transport disconnected")
            self.input.extend(chunk)
            for packet in decode_records(self.input):
                if packet[:2] in (b"\x42\x01", b"\x42\x02", b"\x02\x01", b"\x02\x02"):
                    self.bridge.send_packet(packet)
                elif len(packet) == 3 and packet[:2] in (b"\x42\x0e", b"\x02\x0e"):
                    # Catalogue announced by the peer; send NAC->VuC ack (0x42 0x0f).
                    self._queue(b"\x42\x0f\x00")
        for can_id, data in self.bridge.poll_tx():
            # Peer BSI expects NAC->VuC frames with the 0x42 header.
            packet = bytes((VUC_CAN_TX_HEADER, 0x01)) + can_id.to_bytes(2, "big") + bytes((len(data),)) + data
            self._queue(packet)
        self._drain()
        return self


# --- slot path discovery ----------------------------------------------------
#
# ``--slot N`` finds a live gated guest's VUC files without copying the
# launcher's NAC_VUC_INJECT / NAC_VUC_HOME marker lines by hand. Discovery is
# read-only: it never starts QEMU, never writes the gate lock, and never
# guesses a path that is not present on that slot's process tree.
#
# Order:
#   1. the numbered gate lock ``$NAC_QEMU_GATE.slotN`` (default
#      ``/tmp/nac-qemu-gate.lock.slotN``) must name a live holder pid;
#   2. walk that pid's descendants (``ps -Ao pid,ppid,command`` on macOS and
#      Linux) and read each process environment
#      (Linux ``/proc/<pid>/environ``, macOS ``ps eww``);
#   3. take ``NAC_VUC_INJECT_PATH`` / ``NAC_VUC_HOME_TRIGGER_PATH`` from the
#      QEMU process when present, otherwise from the launcher;
#   4. if the environment is unreadable, fall back to the QEMU ``-dtb``
#      sibling files ``nac-vuc-inject.hex`` and ``nac-vuc-home.count`` in the
#      run's ``/tmp/nac-native.*`` directory.

_ENV_KEYS = (
    "NAC_VUC_INJECT_PATH",
    "NAC_VUC_INJECT",
    "NAC_VUC_HOME_TRIGGER_PATH",
    "NAC_VUC_TX_CAPTURE_PATH",
    "NAC_QEMU_SLOT",
)
_DTB_RE = re.compile(r"(?:^|\s)-dtb\s+(\S+)")
_DEFAULT_GATE = "/tmp/nac-qemu-gate.lock"


def parse_slot_number(value):
    """Return slot 1..MAX_SLOT, or raise ValueError."""
    text = str(value).strip()
    if not text.isascii() or not text.isdigit() or text != str(int(text)):
        raise ValueError("slot must be an integer 1..%d" % MAX_SLOT)
    slot = int(text)
    if not 1 <= slot <= MAX_SLOT:
        raise ValueError("slot must be an integer 1..%d" % MAX_SLOT)
    return slot


def slot_lock_dir(slot, *, gate=None):
    """Numbered gate lock directory for ``slot`` (does not create it)."""
    slot = parse_slot_number(slot)
    base = gate if gate is not None else os.environ.get("NAC_QEMU_GATE",
                                                        _DEFAULT_GATE)
    return Path("%s.slot%d" % (base, slot))


def read_lock_pid(lock_dir):
    """Live holder pid from a gate lock directory, or None."""
    pid_file = Path(lock_dir) / "pid"
    try:
        text = pid_file.read_text().strip()
    except OSError:
        return None
    if not text.isdigit():
        return None
    pid = int(text)
    try:
        os.kill(pid, 0)
    except OSError:
        return None
    return pid


def process_table(*, runner=None):
    """Return ``{pid: (ppid, command)}`` from ``ps`` (macOS and Linux)."""
    run = subprocess.run if runner is None else runner
    out = run(["ps", "-ww", "-Ao", "pid=,ppid=,command="],
              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    text = out.stdout.decode() if isinstance(out.stdout, (bytes, bytearray)) \
        else (out.stdout or "")
    rows = {}
    for line in text.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) < 3:
            continue
        try:
            pid, ppid = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        rows[pid] = (ppid, parts[2])
    return rows


def descendant_pids(root_pid, table):
    """Pids whose parent chain leads to ``root_pid``, including the root."""
    children = {}
    for pid, (ppid, _cmd) in table.items():
        children.setdefault(ppid, []).append(pid)
    found = []
    stack = [int(root_pid)]
    seen = set()
    while stack:
        pid = stack.pop()
        if pid in seen:
            continue
        seen.add(pid)
        found.append(pid)
        stack.extend(children.get(pid, ()))
    return found


def parse_environ_blob(blob):
    """Parse a Linux ``/proc/<pid>/environ`` blob or a macOS ``ps eww`` line."""
    env = {}
    if isinstance(blob, (bytes, bytearray)):
        items = blob.split(b"\0")
        for item in items:
            if b"=" not in item:
                continue
            key, value = item.split(b"=", 1)
            env[key.decode("utf-8", "replace")] = value.decode("utf-8",
                                                               "replace")
        return env
    text = blob or ""
    for key in _ENV_KEYS:
        match = re.search(r"(?:^|\s)%s=(\S+)" % re.escape(key), text)
        if match:
            env[key] = match.group(1)
    return env


def read_process_environ(pid, *, sysname=None, runner=None):
    """Best-effort environment of ``pid`` on Linux and macOS."""
    sysname = sysname or os.uname().sysname
    proc_env = Path("/proc/%d/environ" % int(pid))
    if sysname == "Linux" or proc_env.is_file():
        try:
            return parse_environ_blob(proc_env.read_bytes())
        except OSError:
            return {}
    run = subprocess.run if runner is None else runner
    try:
        out = run(["ps", "eww", "-p", str(int(pid)), "-o", "command="],
                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except OSError:
        return {}
    if getattr(out, "returncode", 0) not in (0, None):
        return {}
    text = out.stdout.decode() if isinstance(out.stdout, (bytes, bytearray)) \
        else (out.stdout or "")
    return parse_environ_blob(text)


def paths_from_environ(env):
    """VUC inject queue and HOME counter named by a process environment."""
    queue = env.get("NAC_VUC_INJECT_PATH") or env.get("NAC_VUC_INJECT")
    home = env.get("NAC_VUC_HOME_TRIGGER_PATH")
    return (Path(queue) if queue else None, Path(home) if home else None)


def paths_from_qemu_argv(command):
    """Fallback: sibling VUC files next to the QEMU ``-dtb`` board file."""
    match = _DTB_RE.search(command or "")
    if not match:
        return None, None
    run_dir = Path(match.group(1)).parent
    queue = run_dir / "nac-vuc-inject.hex"
    home = run_dir / "nac-vuc-home.count"
    return (queue if queue.exists() or run_dir.is_dir() else None,
            home if home.is_file() else None)


def discover_slot_vuc_paths(slot, *, gate=None, table=None, environ_fn=None,
                            lock_pid=None):
    """Resolve a running slot's NAC_VUC_INJECT / NAC_VUC_HOME paths.

    Returns a dict with ``slot``, ``pid``, ``queue``, ``home_counter`` and
    ``source``. Raises ValueError with an actionable message when the slot is
    idle or the paths cannot be found. Never starts QEMU.
    """
    slot = parse_slot_number(slot)
    lock_dir = slot_lock_dir(slot, gate=gate)
    pid = lock_pid if lock_pid is not None else read_lock_pid(lock_dir)
    if pid is None:
        raise ValueError(
            "slot %d is not running (no live holder at %s)" % (slot, lock_dir))
    rows = process_table() if table is None else table
    if pid not in rows:
        # The lock holder may have exited between the kill(0) check and ps.
        rows = dict(rows)
        rows[pid] = (0, "")
    env_of = read_process_environ if environ_fn is None else environ_fn
    queue = home = tx_capture = None
    source = None
    qemu_cmd = ""
    for child in descendant_pids(pid, rows):
        command = rows.get(child, (0, ""))[1]
        env = env_of(child) or {}
        slot_env = env.get("NAC_QEMU_SLOT")
        if slot_env and slot_env.isdigit() and int(slot_env) != slot:
            continue
        found_queue, found_home = paths_from_environ(env)
        found_tx = env.get("NAC_VUC_TX_CAPTURE_PATH")
        found_tx = Path(found_tx) if found_tx else None
        is_qemu = "qemu-system-arm" in command
        if is_qemu:
            qemu_cmd = command
        if found_queue is not None or found_home is not None or found_tx is not None:
            if is_qemu or source != "qemu-environ":
                if found_queue is not None:
                    queue = found_queue
                if found_home is not None:
                    home = found_home
                if found_tx is not None:
                    tx_capture = found_tx
                source = "qemu-environ" if is_qemu else "launcher-environ"
            if is_qemu and queue is not None and home is not None and tx_capture is not None:
                break
    if (queue is None or home is None) and qemu_cmd:
        fallback_queue, fallback_home = paths_from_qemu_argv(qemu_cmd)
        if queue is None and fallback_queue is not None:
            queue = fallback_queue
            source = source or "qemu-dtb"
        if home is None and fallback_home is not None:
            home = fallback_home
            source = source or "qemu-dtb"
    if queue is None and home is None:
        raise ValueError(
            "slot %d is running (pid %d) but NAC_VUC_INJECT / NAC_VUC_HOME "
            "paths were not found on its process tree" % (slot, pid))
    return {
        "slot": slot,
        "pid": pid,
        "queue": queue,
        "home_counter": home,
        "tx_capture": tx_capture,
        "source": source or "unknown",
        "lock": lock_dir,
    }


# --- host CLI ---------------------------------------------------------------
#
# One command per invocation, encoded through encode_command() and appended as
# one whole queue line, so a shell script can drive a running guest:
#
#   python3 tools/native_vuc_rtp.py --queue PATH home
#   python3 tools/native_vuc_rtp.py --slot N home
#   python3 tools/native_vuc_rtp.py --queue PATH key 05 01 24 05 01
#   python3 tools/native_vuc_rtp.py --queue PATH can 01 03 01 02
#   python3 tools/native_vuc_rtp.py --queue PATH chan 7 07 08
#
# The queue file is the same one the QEMU ECSPI1 VUC peer polls (see
# InjectQueue): whole lines only, one frame per line, single writer.

COMMAND_HELP = ("one injection command: home | fmux <name|hex> | lc [hex] | sync | "
                "key <hex> | event <name> <value> | rotary <name> <steps> | "
                "sequence <name> <short|long> | can <hex> | chan <n> <hex> | raw <frame-hex>")


def build_parser():
    """Argument parser for the host injection CLI (pure, testable)."""
    parser = argparse.ArgumentParser(
        prog="native_vuc_rtp.py",
        description="Queue native VUC RTP frames for a running QEMU guest "
                    "through its NAC_VUC_INJECT_PATH file. One command per "
                    "invocation; the frame is appended as one whole queue "
                    "line and its hex is printed.")
    parser.add_argument("--slot", type=int, metavar="N",
                        help="discover NAC_VUC_INJECT / NAC_VUC_HOME from the "
                             "live gate slot 1..%d (macOS and Linux)" % MAX_SLOT)
    parser.add_argument("--home-counter", metavar="PATH",
                        help="NAC_VUC_HOME counter of a running interactive guest")
    parser.add_argument("--queue", metavar="PATH",
                        help="NAC_VUC_INJECT_PATH file of the running guest "
                             "(the NAC_VUC_INJECT path=... marker line)")
    parser.add_argument("--tx-capture", metavar="PATH",
                        help="NAC_VUC_TX_CAPTURE_PATH file of the running guest "
                             "(for --connect-tcp bidirectional bridging)")
    listen = parser.add_mutually_exclusive_group()
    listen.add_argument("--can-listen", metavar="PATH", help="serve local can.sock text protocol")
    listen.add_argument("--can-listen-tcp", type=int, metavar="PORT", help="serve CAN text on loopback")
    parser.add_argument("--connect-tcp", metavar="HOST:PORT",
                        help="connect to a framed VuC TCP peer and bridge its "
                             "CAN frames to --queue / --tx-capture")
    parser.add_argument("--crc-type", type=int, choices=(1, 2), default=1,
                        help="negotiated RTP checksum type (default 1)")
    parser.add_argument("--seq", type=int, default=None,
                        help="pin the RTP data sequence instead of the queue's "
                             "own per-channel counter")
    parser.add_argument("--start", type=int, default=0,
                        help="first sequence for a fresh queue (default 0)")
    parser.add_argument("--dry-run", action="store_true",
                        help="print the frame and queue nothing")
    parser.add_argument("command", nargs="*", metavar="COMMAND",
                        help=COMMAND_HELP)
    return parser


def queue_command(queue_path, command, *, crc_type=1, seq=None, start=0,
                  dry_run=False):
    """Encode one command line and append it to ``queue_path`` (pure-ish).

    Returns the encoded frame. ``dry_run`` encodes and validates but writes
    nothing, which is what the offline tests use.
    """
    if isinstance(command, (list, tuple)):
        command = " ".join(command)
    packet = encode_command(command, Sequencer(start), crc_type=crc_type,
                            seq=seq)
    if not dry_run:
        InjectQueue(queue_path, crc_type=crc_type).send_frames([packet])
    return packet


def resolve_cli_targets(args, parser):
    """Fill --queue / --home-counter from --slot when those flags are omitted."""
    if args.slot is not None:
        try:
            found = discover_slot_vuc_paths(args.slot)
        except ValueError as exc:
            parser.error(str(exc))
        if args.queue is None and found["queue"] is not None:
            args.queue = str(found["queue"])
        if args.home_counter is None and found["home_counter"] is not None:
            args.home_counter = str(found["home_counter"])
        if args.tx_capture is None and found.get("tx_capture") is not None:
            args.tx_capture = str(found["tx_capture"])
    if args.home_counter and args.queue and args.slot is None:
        parser.error("use either --home-counter or --queue, not both")
    if not args.home_counter and not args.queue:
        parser.error("provide --slot, --home-counter, or --queue")
    return args


def parse_host_port(text):
    host, sep, port = str(text).rpartition(":")
    if not sep or not host or not port.isdigit():
        raise ValueError("expected HOST:PORT")
    port = int(port)
    if not 1 <= port <= 65535:
        raise ValueError("port must be in 1..65535")
    return host, port


def main(argv=None):
    """CLI entry point; returns the process exit status."""
    parser = build_parser()
    args = parser.parse_args(argv)
    resolve_cli_targets(args, parser)
    if args.can_listen is not None or args.can_listen_tcp is not None:
        if not args.queue or args.command or args.connect_tcp or args.dry_run:
            parser.error("CAN listener requires a queue and no command, TCP peer or dry run")
        bridge = VucBridge(args.queue, args.tx_capture, crc_type=args.crc_type)
        server = CanTextServer(bridge, path=args.can_listen, port=args.can_listen_tcp)
        try:
            while True:
                for ident, data in bridge.poll_tx():
                    server.publish("tx", ident, data)
                server.poll()
                time.sleep(.01)
        except KeyboardInterrupt:
            return 0
        finally:
            server.close()
    if args.connect_tcp:
        if args.command:
            parser.error("--connect-tcp bridges a socket; do not pass a command")
        if args.home_counter and not args.queue:
            parser.error("--connect-tcp needs --queue or --slot")
        try:
            host, port = parse_host_port(args.connect_tcp)
            tx_capture = args.tx_capture or os.environ.get(
                "NAC_VUC_TX_CAPTURE_PATH") or None
            bridge = VucBridge(args.queue, tx_capture, crc_type=args.crc_type)
            with socket.create_connection((host, port), timeout=10) as sock:
                sock.setblocking(False)
                link = TcpVucBridge(sock, bridge)
                while True:
                    try:
                        link.poll()
                    except BlockingIOError:
                        pass
                    except ConnectionError:
                        break
                    time.sleep(0.01)
        except (OSError, ValueError) as exc:
            parser.exit(1, "native_vuc_rtp.py: bridge failed: %s\n" % exc)
        return 0
    if not args.command:
        parser.error("provide an injection command or --connect-tcp")
    line = " ".join(args.command)
    if args.home_counter and (line == "home" and not args.dry_run
                              and args.seq is None):
        try:
            count = increment_home_counter(args.home_counter)
        except (OSError, ValueError) as exc:
            parser.exit(1, f"native_vuc_rtp.py: cannot increment HOME counter: {exc}\n")
        print(count)
        return 0
    if args.home_counter and not args.queue:
        parser.error("--home-counter accepts only the live home command")
    if not args.queue:
        parser.error("provide --queue or --slot for non-HOME commands")

    if args.command[0] == "sequence":
        if len(args.command) != 3:
            parser.error("sequence needs a control and short or long")
        try:
            packets = control_frames(args.command[1], args.command[2],
                                     start=args.seq if args.seq is not None else args.start,
                                     crc_type=args.crc_type)
            if not args.dry_run:
                InjectQueue(args.queue, crc_type=args.crc_type).send_frames(packets)
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
        for packet in packets:
            print(packet.hex())
        return 0
    try:
        packet = queue_command(args.queue, line, crc_type=args.crc_type,
                               seq=args.seq, start=args.start,
                               dry_run=args.dry_run)
    except ValueError as exc:
        parser.error("%s: %s" % (line, exc))
    except OSError as exc:
        parser.exit(1, "native_vuc_rtp.py: cannot queue into %s: %s\n"
                    % (args.queue, exc))
    print(packet.hex())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
