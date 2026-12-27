#!/usr/bin/env python3
"""native_bt_hci.py — virtual CSR BlueCore Bluetooth controller at the QEMU
serial (UART) chardev boundary of the native lane.

The stock NAC Wave-4 userland talks to a CSR "Hydra"/BlueCore combo chip over a
UART with BCSP (BlueCore Serial Protocol) framing; `btsvc_main` (Continental's
CSR Synergy stack) is the only client and there is no BlueZ/hciattach. QEMU's
`usb-bt-dongle` is not built into the native binary and the stock kernel has no
`btusb`-only path, so the genuine hardware boundary we can supply is the UART
itself: QEMU exposes one SoC UART as a chardev, and this process answers as the
chip.

What is implemented (verified by tests/test_native_bt_hci.py):

* BCSP framing: 0xC0 delimiter, escaping (0xDB, XOR 0x40), CRC-16-CCITT.
* Link establishment: answers the host's 0xC0 sync byte.
* HCI over BCSP channel 1: the commands a stack issues while bringing the
  controller up (Reset, Read Local Version, Read Local Features, Read Buffer
  Size, Read BD_ADDR, Read Local Name, Set Event Mask) answered with
  Command Complete events; unknown opcodes get a Command Status so a stack can
  fall back instead of hanging.
* Raw-H4 fallback (packet indicator byte 0x01/0x02) for a host that attaches
  the line without BCSP.
* BCCMD (BCSP protocol id 2) and HQ (protocol id 3) — the vendor channels the
  stock Continental BTSVC stack uses before it ever sends HCI Reset: BCCMD
  GETREQ/SETREQ are answered with well-formed GETRESP/SETRESP messages
  (build id, chip id, PS-key read/write ACK) and unknown varids are refused
  with BCCMD status 0x0001 (which btsvc_main itself logs as "Unknown varid"),
  never with HCI_EV_HARDWARE_ERROR. HQ payloads are recorded and left
  unanswered on purpose — see the note in `VirtualCsrController.handle_hq`.

What is deliberately NOT claimed: pairing, ACL/SCO data paths, NVM/EFS
persistence, .hcf firmware patch download, chip-version-based patch selection.
`vehicle_tested=false`, `installable=false`; nothing here writes firmware.

Host-adapter proxy (opt-in, `--host-hci DEV_ID` / `NAC_BT_HCI_HOST`):
standard HCI on the guest's BCSP HCI/ACL/SCO channels is forwarded
bidirectionally to a real Linux `hci<DEV_ID>` adapter through a
`BTPROTO_HCI` socket, while the CSR-proprietary BCCMD (protocol id 2) and HQ
(protocol id 3) channels stay answered locally by `VirtualCsrController`, and
an `H4Parser` adds/strips the H4 packet indicator at that boundary. The
`HostHciTransport` abstraction is mockable, so the whole proxy is unit-tested
with no root and no radio.

Usage:
    python3 tools/native_bt_hci.py --socket PATH [--trace] [--timeout SECS]
    python3 tools/native_bt_hci.py --socket PATH --host-hci 0   # proxy hci0
    python3 tools/native_bt_hci.py --self-test
    python3 tools/native_bt_hci.py --describe-wire     # protocol document

Started by run-native-qemu.sh behind NAC_NATIVE_BT_HCI=1.
"""
from __future__ import annotations

import argparse
import errno
import os
import select
import socket
import struct
import sys
import time

# ---------------------------------------------------------------------------
# BCSP framing
# ---------------------------------------------------------------------------
BCSP_DELIM = 0xC0
BCSP_ESCAPE = 0xDB
BCSP_ESCAPE_XOR = 0x40
BCSP_CH_LINK = 0
BCSP_CH_HCI = 1
# The 4-bit BCSP protocol-id field is configured per host-transport channel by
# the CSR_PSKEY_HOSTIO_PROTOCOL_INFO<n> PS keys. BlueZ's tools/csr.c names them:
# INFO0 = "BCSP ACK", INFO1 = "BCSP-LE", INFO2 = "BCCMD", INFO3 = "HQ".
# The HCI transport view of the same field number is ACL (2) / SCO (3), so on
# this stack protocol id 2 is BCCMD and 3 is HQ, not ACL/SCO data. Both readings
# are pinned here because the field is reused configuration, and the guest
# (Continental ABCSP inside btsvc_main, not BlueZ) uses the host-transport view.
BCSP_CH_ACL = 2             # HCI-transport view of protocol id 2 (unused here)
BCSP_CH_BCCMD = 2           # host-transport view: PROTOCOL_INFO2 = BCCMD
BCSP_CH_SCO = 3             # HCI-transport view of protocol id 3 (unused here)
BCSP_CH_HQ = 3              # host-transport view: PROTOCOL_INFO3 = HQ
# In the same PS-key table INFO4 = "HCI" (kept as channel 1 by this responder,
# the value the stock stack uses), INFO5 = "ACL" and INFO6 = "SCO". Those two
# ids are what a host-adapter proxy forwards as H4 ACL/SCO data.
BCSP_CH_ACL_DATA = 5        # CSR_PSKEY_HOSTIO_PROTOCOL_INFO5 = "ACL"
BCSP_CH_SCO_DATA = 6        # CSR_PSKEY_HOSTIO_PROTOCOL_INFO6 = "SCO"


def crc16_ccitt(data: bytes, crc: int = 0xFFFF) -> int:
    """CRC used by BCSP/BlueCore: CCITT poly 0x1021, MSB first, init 0xFFFF."""
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def bcsp_escape(payload: bytes) -> bytes:
    out = bytearray()
    for byte in payload:
        if byte in (BCSP_DELIM, BCSP_ESCAPE):
            out += bytes((BCSP_ESCAPE, byte ^ BCSP_ESCAPE_XOR))
        else:
            out.append(byte)
    return bytes(out)


def bcsp_unescape(payload: bytes) -> bytes:
    out = bytearray()
    escape = False
    for byte in payload:
        if byte == BCSP_ESCAPE:
            escape = True
            continue
        if escape:
            out.append(byte ^ BCSP_ESCAPE_XOR)
            escape = False
        else:
            out.append(byte)
    return bytes(out)


def bcsp_frame(channel: int, payload: bytes, packet_type: int = 0) -> bytes:
    """One BCSP frame: 0xC0 | hdr(2) | escaped(hdr+payload+crc) | 0xC0.

    header bits: [7:6] reserved 0, [5:4] channel, [3:0]?? — the BlueCore layout
    is: byte0 = (channel << 4) | (packet_type << 2) | (length >> 8),
    byte1 = length & 0xFF. The CRC covers both header bytes plus the payload.
    """
    length = len(payload)
    hdr0 = ((channel & 0x0F) << 4) | ((packet_type & 0x03) << 2) | ((length >> 8) & 0x03)
    hdr1 = length & 0xFF
    body = bytes((hdr0, hdr1)) + payload
    crc = crc16_ccitt(body)
    return bytes((BCSP_DELIM,)) + bcsp_escape(body + struct.pack('<H', crc)) + bytes((BCSP_DELIM,))


class BcspParser:
    """Byte-stream BCSP parser. feed() returns a list of (channel, pt, payload)."""

    def __init__(self) -> None:
        self._raw = bytearray()
        self._in_frame = False
        self.syncs = 0          # bare 0xC0 bytes (link-establishment attempts)
        self.bad_crc = 0

    def feed(self, data: bytes):
        frames = []
        for byte in data:
            if byte == BCSP_DELIM:
                if not self._in_frame:
                    # Frame-opening delimiter; a lone sync byte pair (0xC0 0xC0)
                    # is counted when the frame closes empty, below.
                    self._in_frame = True
                    self._raw = bytearray()
                    continue
                self._in_frame = False
                if not self._raw:
                    # 0xC0 0xC0: a bare sync byte pair, not a frame.
                    self.syncs += 1
                    continue
                frame = self._decode(bytes(self._raw))
                if frame is None:
                    self.bad_crc += 1
                else:
                    frames.append(frame)
                self._raw = bytearray()
                continue
            if self._in_frame:
                self._raw.append(byte)
        return frames

    @staticmethod
    def _decode(body: bytes):
        raw = bcsp_unescape(body)
        if len(raw) < 4:
            return None
        payload_end = len(raw) - 2
        hdr, payload = raw[:2], raw[2:payload_end]
        (crc,) = struct.unpack('<H', raw[payload_end:])
        if crc16_ccitt(raw[:payload_end]) != crc:
            return None
        length = ((hdr[0] & 0x03) << 8) | hdr[1]
        if length != len(payload):
            return None
        return ((hdr[0] >> 4) & 0x0F, (hdr[0] >> 2) & 0x03, payload)


# ---------------------------------------------------------------------------
# HCI control-plane responder
# ---------------------------------------------------------------------------
OGF_LINK_CTL = 0x01
OGF_INFO = 0x04
OGF_CTRL_BB = 0x03

EVT_CMD_COMPLETE = 0x0E
EVT_CMD_STATUS = 0x0F
EVT_HARDWARE_ERROR = 0x10

# A CSR8811-class identity: the stock stack prints "CSR BT version: %s" from
# Read Local Version and refuses a controller whose manufacturer is not CSR.
CSR_MANUFACTURER = 0x000A
HCI_VERSION = 0x06            # 4.0
HCI_REVISION = 0x0000
LMP_VERSION = 0x06
LMP_SUBVERSION = 0x220E       # plausible CSR8811 subversion (documented, not
                              # measured on hardware: see the wire note)
DEFAULT_BD_ADDR = bytes.fromhex('00025b00a5a5')   # CSR OUI, locally unique
DEFAULT_NAME = b'nac-emulator'


class VirtualCsrController:
    """Answers the boot-time HCI command set. Pure function of the command."""

    def __init__(self, bd_addr: bytes = DEFAULT_BD_ADDR, name: bytes = DEFAULT_NAME):
        self.bd_addr = bd_addr
        self.name = name[:248]
        self.acl_mtu = 1021
        self.sco_mtu = 0
        self.acl_pkts = 8
        self.sco_pkts = 0
        self.reset_count = 0
        self.seen_opcodes: list[int] = []
        self.hardware_errors = 0
        # BCCMD (protocol id 2) / HQ (protocol id 3) bookkeeping.
        self.bccmd_sequences: list[tuple[int, int]] = []   # (type, varid)
        self.bccmd_answered = 0
        self.bccmd_unknown_varids: list[int] = []
        self.bccmd_malformed = 0
        self.ps_writes: list[bytes] = []                   # acknowledged, never stored
        self.hq_requests: list[bytes] = []

    # -- helpers -----------------------------------------------------------
    @staticmethod
    def _complete(opcode: int, ret: bytes) -> bytes:
        return (bytes((EVT_CMD_COMPLETE, 3 + len(ret), 1)) +
                struct.pack('<H', opcode) + ret)

    @staticmethod
    def _status(opcode: int) -> bytes:
        return bytes((EVT_CMD_STATUS, 4, 0, 1)) + struct.pack('<H', opcode)

    # -- command dispatch --------------------------------------------------
    def handle_hci(self, packet: bytes) -> list[bytes]:
        """packet: HCI command (opcode LE, plen, params) without indicator."""
        if len(packet) < 3:
            return []
        opcode = packet[0] | (packet[1] << 8)
        self.seen_opcodes.append(opcode)
        ogf = (opcode >> 10) & 0x3F
        ocf = opcode & 0x03FF
        params = packet[3:]

        if opcode == 0x0C03:                      # HCI_Reset
            self.reset_count += 1
            return [self._complete(opcode, b'\x00')]
        if opcode == 0x1001:                      # Read Local Version Information
            # status, hci_version, hci_revision(2), lmp_version,
            # manufacturer(2), lmp_subversion(2)
            return [self._complete(opcode, struct.pack(
                '<BBH B H H', 0, HCI_VERSION, HCI_REVISION, LMP_VERSION,
                CSR_MANUFACTURER, LMP_SUBVERSION))]
        if opcode == 0x1002:                      # Read Local Supported Commands
            supported = bytearray(64)
            for bit in (0, 1, 2, 5, 9, 10, 14):   # a minimal plausible bitmap
                supported[bit >> 3] |= 1 << (bit & 7)
            return [self._complete(opcode, bytes([0]) + bytes(supported))]
        if opcode == 0x1003:                      # Read Local Supported Features
            return [self._complete(opcode, b'\x00' + bytes(8))]
        if opcode == 0x1005:                      # Read Buffer Size
            # status, acl_mtu(2), sco_mtu(1), acl_max_pkts(2), sco_max_pkts(2)
            return [self._complete(opcode, struct.pack(
                '<BHBHH', 0, self.acl_mtu, self.sco_mtu,
                self.acl_pkts, self.sco_pkts))]
        if opcode == 0x1009:                      # Read BD_ADDR
            return [self._complete(opcode, b'\x00' + self.bd_addr[::-1])]
        if opcode == 0x0C14:                      # Read Local Name
            return [self._complete(opcode, b'\x00' + self.name.ljust(248, b'\x00'))]
        if opcode == 0x0C52:                      # Read Local Extended Features
            # status, page, max_page, 8-byte LMP feature mask
            return [self._complete(opcode, struct.pack('<BBBB', 0, 0, 0, 0) + bytes(8))]
        if ogf == OGF_INFO or 0x0C00 <= opcode < 0x0E00:
            # Unknown-but-plausible command: status OK, no completion, so a
            # real stack can time out and continue exactly as with a chip that
            # does not implement the vendor OCF.
            return [self._status(opcode)]
        return [self._status(opcode)]

    # -- BCCMD (BCSP protocol id 2) ---------------------------------------
    def handle_bccmd(self, message: bytes) -> list[bytes]:
        """Answer one BCCMD message with zero or one response message.

        BTSVC bootstraps through BCCMD before HCI Reset: it reads the chip build
        id and PS keys, writes PS keys, and can issue a BCCMD chip reset. A
        GETREQ gets a GETRESP and a SETREQ a SETRESP; a varid we do not
        implement is answered with status 0x0001 (`Unknown varid` in the
        stack's own log) so the stack's request/confirm path completes and the
        stack decides what to do — no timeout, no HCI hardware-error event.
        """
        parsed = bccmd_parse(message)
        if parsed is None:
            self.bccmd_malformed += 1
            return []
        mtype, seqno, varid, _status, data = parsed
        self.bccmd_sequences.append((mtype, varid))
        if mtype in BCCMD_RESPONSE_TYPES:
            return []                      # a response addressed to us: nothing to do
        if mtype not in BCCMD_REQUEST_TYPES:
            self.bccmd_malformed += 1
            return []
        reply = BCCMD_GETRESP if mtype == BCCMD_GETREQ else BCCMD_SETRESP
        answer = (self._bccmd_get(varid, data) if mtype == BCCMD_GETREQ
                  else self._bccmd_set(varid, data))
        if answer is None:
            self.bccmd_unknown_varids.append(varid)
            return [bccmd_message(reply, seqno, varid, b'',
                                  BCCMD_STATUS_UNKNOWN_VARID)]
        self.bccmd_answered += 1
        return [bccmd_message(reply, seqno, varid, answer, BCCMD_STATUS_OK)]

    def _bccmd_get(self, varid: int, data: bytes):
        """Payload for a GETRESP, or None when the varid is not implemented."""
        if varid == VARID_BUILDID:
            return struct.pack('<H', BCCMD_BUILD_ID)
        if varid == VARID_CHIPVER:
            return struct.pack('<H', BCCMD_CHIP_VERSION)
        if varid == VARID_CHIPREV:
            return struct.pack('<H', BCCMD_CHIP_REVISION)
        if varid == VARID_BC01_STATUS:
            return struct.pack('<H', 0)
        if varid == VARID_PS:
            return self._ps_read(data)
        return None

    def _bccmd_set(self, varid: int, data: bytes):
        """Payload for a SETRESP (usually empty), or None when unimplemented."""
        if varid == VARID_PS:
            # Acknowledged but deliberately not stored: this boundary must never
            # write NVM/EFS or firmware, so a shorted-persistence chip is the
            # honest emulation. The stack sees a normal write confirm.
            self.ps_writes.append(bytes(data))
            return b''
        if varid in (VARID_COLD_RESET, VARID_WARM_RESET):
            self.reset_count += 1
            return b''
        return None

    def _ps_read(self, data: bytes):
        """Answer a PS-key read with the requested number of zero words.

        PS-key request block: key(2) | words(1, in 16-bit words) | stores(1).
        Zeros mean "this key holds no value", which the stack treats as a
        default rather than as a communication fault.
        """
        if len(data) < 4:
            return None
        words = data[2]
        if words > 0x40:                   # keep the answer small and honest
            return None
        return bytes(data[:4]) + bytes(2 * words)

    # -- HQ (BCSP protocol id 3) ------------------------------------------
    def handle_hq(self, payload: bytes) -> list[bytes]:
        """Record one Host-Query message and answer nothing.

        HQ is the stack's opaque config-data channel (btsvc_main: "Config data
        block exceeds maximum HQ size"). It is not part of HCI bring-up, and
        this boundary has no evidence for a correct HQ answer, so fabricating
        one would be a guessed chip behaviour. Recording it and staying silent
        preserves the stack's own timeout/retry path instead of inventing a
        fault (nothing here can raise HCI_EV_HARDWARE_ERROR).
        """
        self.hq_requests.append(bytes(payload))
        return []


# ---------------------------------------------------------------------------
# BCCMD (BCSP protocol id 2) — CSR's BlueCore command protocol
# ---------------------------------------------------------------------------
# Wire layout (CSR BCCMD; same framing used by BlueZ tools/csr.c and NetBSD's
# btattach init_csr):
#
#     type(1) | length(2 LE) | seqno(1) | varid(2 LE) | [status(2 LE)] | data
#
# `length` counts the bytes after the length field, i.e. seqno + varid + data
# (3 + len(data)), and responses additionally carry the 2-byte status field, so
# their length is 5 + len(data). Requests never carry a status field.
BCCMD_GETREQ = 0x00
BCCMD_GETRESP = 0x01
BCCMD_SETREQ = 0x02
BCCMD_SETRESP = 0x03
BCCMD_REQUEST_TYPES = (BCCMD_GETREQ, BCCMD_SETREQ)
BCCMD_RESPONSE_TYPES = (BCCMD_GETRESP, BCCMD_SETRESP)

BCCMD_STATUS_OK = 0x0000
# Not in BlueZ's csr.h as a symbolic name, but it is the value btsvc_main's own
# "Unknown varid" branch reports for a varid the chip does not implement.
BCCMD_STATUS_UNKNOWN_VARID = 0x0001

# Varids from BlueZ tools/csr.h. Only the ones a bring-up needs are answered;
# anything else is refused rather than invented.
VARID_BC01_STATUS = 0x2801      # uint16
VARID_BUILDID = 0x2819          # uint16 "Chip build id"
VARID_CHIPVER = 0x281A          # uint16
VARID_CHIPREV = 0x281B          # uint16
VARID_COLD_RESET = 0x4001       # valueless SETREQ
VARID_WARM_RESET = 0x4002       # valueless SETREQ
VARID_PS = 0x7003               # PS-key door: key(2) | words(1) | stores(1) | data

# Emulated identity. Placeholders, documented and NOT measured on hardware —
# the stock stack only needs *an* answer here (it logs "Chip build id: %d
# (0x%04x)"). The .hcf patch selection is a separate, still-unmet requirement.
BCCMD_BUILD_ID = 0x0001
BCCMD_CHIP_VERSION = 0x0C00     # BlueCore-8-class value in BlueZ's chip table
BCCMD_CHIP_REVISION = 0x0000


def bccmd_parse(payload: bytes):
    """Split one BCCMD message.

    Returns (type, seqno, varid, status, data); status is None for requests.
    Returns None for a payload that is not a well-formed BCCMD message.
    """
    if len(payload) < 6:
        return None
    mtype = payload[0]
    length = payload[1] | (payload[2] << 8)
    if length < 3 or len(payload) < 3 + length:
        return None
    seqno = payload[3]
    varid = payload[4] | (payload[5] << 8)
    body = payload[6:3 + length]
    status = None
    if mtype in BCCMD_RESPONSE_TYPES:
        if len(body) < 2:
            return None
        status = body[0] | (body[1] << 8)
        body = body[2:]
    return mtype, seqno, varid, status, bytes(body)


def bccmd_message(mtype: int, seqno: int, varid: int, data: bytes = b'',
                  status: int | None = None) -> bytes:
    """Build one BCCMD message (no BCSP framing)."""
    body = struct.pack('<BH', seqno & 0xFF, varid & 0xFFFF)
    if status is not None:
        body += struct.pack('<H', status & 0xFFFF)
    body += data
    if len(body) > 0xFFFF:
        raise ValueError('BCCMD message too long')
    return bytes((mtype & 0xFF,)) + struct.pack('<H', len(body)) + body


# ---------------------------------------------------------------------------
# H4 packet framing (the host-adapter side of the proxy)
# ---------------------------------------------------------------------------
# A Linux HCI socket (BTPROTO_HCI, HCI_CHANNEL_USER or HCI_CHANNEL_RAW) speaks
# H4: one packet-type indicator byte in front of the packet. BCSP carries the
# same packet without that indicator on its own channel, so the proxy adds it
# on the way out and strips it on the way back.
H4_CMD = 0x01
H4_ACL = 0x02
H4_SCO = 0x03
H4_EVT = 0x04


def h4_packet_length(buf) -> int:
    """Total on-wire length (indicator included) of buf[0:], or 0 if short."""
    if not buf:
        return 0
    ind = buf[0]
    # Header lengths *include* the indicator byte.
    if ind == H4_CMD:                  # ind | opcode(2) | plen(1) | params
        header, index = 4, 3
    elif ind == H4_ACL:                # ind | handle(2) | dlen(2) | data
        header, index = 5, 3
    elif ind == H4_SCO:                # ind | handle(2) | dlen(1) | data
        header, index = 4, 3
    elif ind == H4_EVT:                # ind | code(1) | plen(1) | params
        header, index = 3, 2
    else:
        return -1                      # not a known H4 packet type
    if len(buf) < header:
        return 0
    if ind == H4_ACL:
        return header + (buf[index] | (buf[index + 1] << 8))
    return header + buf[index]


class H4Parser:
    """Byte stream -> complete H4 packets (indicator byte included)."""

    def __init__(self) -> None:
        self._buf = bytearray()
        self.dropped = 0                   # bytes discarded looking for a type

    def feed(self, data: bytes) -> list[bytes]:
        self._buf += data
        packets = []
        while self._buf:
            need = h4_packet_length(self._buf)
            if need < 0:
                self._buf.pop(0)
                self.dropped += 1
                continue
            if need == 0 or len(self._buf) < need:
                break
            packets.append(bytes(self._buf[:need]))
            del self._buf[:need]
        return packets


# ---------------------------------------------------------------------------
# Host adapter transport (Linux hci<N>) — mockable boundary
# ---------------------------------------------------------------------------
# Python's socket module only ever binds a BTPROTO_HCI socket with the classic
# 1-tuple, which always selects HCI_CHANNEL_RAW — and on CPython 3.12 a longer
# tuple is accepted and *silently ignored* (it ``succeeds`` even for a device
# that does not exist), so the channel cannot be requested through it. The
# channel field lives in struct sockaddr_hci, so the bind is done explicitly
# through libc: HCI_CHANNEL_USER first (exclusive ownership, what a host-side
# stack proxy wants, needs CAP_NET_ADMIN) and HCI_CHANNEL_RAW second (needs the
# adapter down, no exclusive ownership).
AF_BLUETOOTH = getattr(socket, 'AF_BLUETOOTH', 31)
BTPROTO_HCI = getattr(socket, 'BTPROTO_HCI', 1)
HCI_CHANNEL_RAW = 0x00
HCI_CHANNEL_USER = 0x01

try:                                        # bare-bones hosts may lack ctypes
    import ctypes
except ImportError:                         # pragma: no cover
    ctypes = None


class SockaddrHci(ctypes.Structure if ctypes is not None else object):
    """struct sockaddr_hci { sa_family_t; unsigned short dev; unsigned short channel; }"""

    if ctypes is not None:
        _fields_ = [('hci_family', ctypes.c_ushort),
                    ('hci_dev', ctypes.c_ushort),
                    ('hci_channel', ctypes.c_ushort)]


def bind_host_hci_socket(fd: int, dev_id: int, channel: int) -> None:
    """bind(fd, sockaddr_hci{dev_id, channel}). Raises OSError with errno."""
    if ctypes is None:                      # pragma: no cover
        raise OSError(errno.ENOTSUP, 'ctypes is unavailable')
    libc = ctypes.CDLL(None, use_errno=True)
    addr = SockaddrHci(AF_BLUETOOTH, dev_id & 0xFFFF, channel & 0xFFFF)
    ctypes.set_errno(0)
    rc = libc.bind(fd, ctypes.byref(addr), ctypes.sizeof(addr))
    if rc != 0:
        code = ctypes.get_errno() or errno.EINVAL
        raise OSError(code, os.strerror(code))


class HostHciError(RuntimeError):
    """A host-adapter problem with an actionable message (never a wire fault)."""


def describe_host_hci_error(dev_id: int, exc: BaseException,
                            action: str = 'bind') -> str:
    """One-line, actionable explanation of a host HCI socket failure."""
    name = 'hci%d' % dev_id
    code = getattr(exc, 'errno', None)
    if isinstance(exc, TypeError) or code is None and isinstance(exc, ValueError):
        return ('cannot %s %s: this Python does not accept the sockaddr_hci form; '
                'HCI_CHANNEL_USER needs Python >= 3.11 or run this proxy as root '
                'so the raw channel fallback is permitted (%s)' % (action, name, exc))
    if code in (errno.EAFNOSUPPORT, errno.EPROTONOSUPPORT):
        return ('cannot %s %s: %s — host HCI sockets need the Linux '
                'AF_BLUETOOTH/BTPROTO_HCI socket family, which this host '
                'does not provide' % (action, name, os.strerror(code)))
    if code in (errno.EPERM, errno.EACCES):
        return ('cannot %s %s: %s — the user channel needs CAP_NET_ADMIN. Run as '
                'root, or grant it: sudo setcap cap_net_admin+eip "$(command -v '
                'python3)"; the raw-channel fallback additionally needs the '
                'adapter down (sudo hciconfig %s down) and CAP_NET_RAW'
                % (action, name, os.strerror(code), name))
    if code == errno.EBUSY:
        return ('cannot %s %s: %s — the adapter is already owned by another '
                'user-channel client (bluetoothd/BlueZ, btmgmt or a previous '
                'proxy). Stop bluetoothd (`sudo systemctl stop bluetooth`), run '
                '`sudo hciconfig %s down`, or pick another adapter with '
                '--host-hci <dev_id>' % (action, name, os.strerror(code), name))
    if code == errno.EALREADY:
        return ('cannot %s %s: %s — the raw channel needs the adapter down '
                '(sudo hciconfig %s down) and releases it again on exit; the '
                'user channel (run as root) does not have that requirement'
                % (action, name, os.strerror(code), name))
    if code in (errno.ENODEV, errno.ENXIO, errno.ENOENT):
        return ('cannot %s %s: %s — no such adapter on this host. Present '
                'adapters: %s (see /sys/class/bluetooth)'
                % (action, name, os.strerror(code), list_host_hci_devices()))
    return ('cannot %s %s: %s%s' % (action, name, type(exc).__name__, exc))


def list_host_hci_devices() -> list[str]:
    """Adapter names from sysfs, best effort, never raises."""
    try:
        return sorted(os.listdir('/sys/class/bluetooth'))
    except OSError:
        return []


class HostHciTransport:
    """Bidirectional H4 packet transport to one host adapter.

    Subclasses implement open/close/send_h4/recv_h4. Packets are always full H4
    packets with the indicator byte, so the proxy never has to know how the
    packets travel. `fileno()` returns a pollable descriptor, or None for a
    pull-only (mock) transport.
    """

    name = 'host-hci'

    def open(self) -> 'HostHciTransport':
        raise NotImplementedError

    def close(self) -> None:
        raise NotImplementedError

    def fileno(self):
        return None

    def send_h4(self, packet: bytes) -> None:
        raise NotImplementedError

    def recv_h4(self, max_packets: int = 64) -> list[bytes]:
        raise NotImplementedError

    # -- convenience -------------------------------------------------------
    def command(self, opcode: int, params: bytes = b'') -> bytes:
        return bytes((H4_CMD,)) + struct.pack('<HB', opcode, len(params)) + params


class LinuxHostHciTransport(HostHciTransport):
    """Real host adapter behind an AF_BLUETOOTH/BTPROTO_HCI socket."""

    def __init__(self, dev_id: int, trace=None):
        self.dev_id = int(dev_id)
        self.channel: int | None = None
        self.name = 'hci%d' % self.dev_id
        self._sock = None
        self._parser = H4Parser()
        self._trace = trace or (lambda *a: None)
        self.sent = 0
        self.received = 0

    # Bind order: the exclusive user channel first, the plain raw socket second.
    CHANNELS = (HCI_CHANNEL_USER, HCI_CHANNEL_RAW)

    def _bind(self, sock, channel: int) -> None:
        """One bind attempt; overridable so tests never need a real adapter."""
        bind_host_hci_socket(sock.fileno(), self.dev_id, channel)

    def _open_socket(self):
        """Create the HCI socket; overridable so tests need no AF_BLUETOOTH."""
        return socket.socket(AF_BLUETOOTH, socket.SOCK_RAW, BTPROTO_HCI)

    def open(self):
        if self._sock is not None:
            return self
        try:
            sock = self._open_socket()
        except OSError as exc:
            raise HostHciError(describe_host_hci_error(
                self.dev_id, exc, 'create an HCI socket for')) from exc
        failures = []
        for channel in self.CHANNELS:
            try:
                self._bind(sock, channel)
            except (OSError, TypeError, ValueError) as exc:
                failures.append((channel, exc))
                continue
            self._sock = sock
            self.channel = channel
            sock.setblocking(False)
            self._trace('host-hci %s channel=%s' % (
                self.name,
                'user' if channel == HCI_CHANNEL_USER else 'raw'))
            return self
        sock.close()
        messages = [describe_host_hci_error(self.dev_id, exc) for _ch, exc in failures]
        if len(messages) > 1:
            messages[-1] = 'raw-channel fallback: ' + messages[-1]
        raise HostHciError('; '.join(messages) or
                           describe_host_hci_error(self.dev_id, OSError()))

    def close(self):
        if self._sock is not None:
            try:
                self._sock.close()
            finally:
                self._sock = None
                self.channel = None

    def fileno(self):
        return self._sock.fileno() if self._sock is not None else None

    def send_h4(self, packet):
        if self._sock is None:
            raise HostHciError('host-hci %s is not open' % self.name)
        total = 0
        while total < len(packet):
            try:
                total += self._sock.send(packet[total:])
            except BlockingIOError:
                select.select([], [self._sock], [], 0.5)
            except OSError as exc:
                raise HostHciError(describe_host_hci_error(
                    self.dev_id, exc, 'write to')) from exc
        self.sent += 1

    def recv_h4(self, max_packets=64):
        if self._sock is None:
            return []
        packets = []
        while len(packets) < max_packets:
            try:
                chunk = self._sock.recv(4096)
            except BlockingIOError:
                break
            except OSError as exc:
                raise HostHciError(describe_host_hci_error(
                    self.dev_id, exc, 'read from')) from exc
            if not chunk:
                break
            packets.extend(self._parser.feed(chunk))
        self.received += len(packets)
        return packets


class MockHostHciTransport(HostHciTransport):
    """In-memory stand-in for tests: no root, no radio, no kernel socket.

    Commands are recorded and, by default, answered with a Command Complete
    carrying status 0 — enough to prove the bidirectional path end to end.
    `queue()` injects packets the adapter would deliver (an incoming connection
    event, ACL data), `sent` keeps everything the guest sent.
    """

    name = 'mock-hci'

    def __init__(self, responder=None, trace=None):
        self.opened = 0
        self.closed = 0
        self.sent: list[bytes] = []
        self._inbox: list[bytes] = []
        self._responder = responder or self.default_responder
        self._trace = trace or (lambda *a: None)

    # -- pluggable answer ---------------------------------------------------
    def default_responder(self, packet: bytes) -> list[bytes]:
        if packet[:1] != bytes((H4_CMD,)) or len(packet) < 4:
            return []
        opcode = packet[1] | (packet[2] << 8)
        if opcode == 0x0C03:                       # HCI_Reset
            return [bytes((H4_EVT, EVT_CMD_COMPLETE, 4, 1, 0x03, 0x0C, 0x00))]
        return [bytes((H4_EVT, EVT_CMD_COMPLETE, 4, 1,
                       opcode & 0xFF, opcode >> 8, 0x00))]

    def queue(self, packet: bytes) -> None:
        self._inbox.append(bytes(packet))

    # -- HostHciTransport ---------------------------------------------------
    def open(self):
        if not self.opened or self.closed:      # idempotent, like the Linux one
            self.opened += 1
            self.closed = 0
        return self

    def close(self):
        if self.opened and not self.closed:
            self.closed += 1

    def send_h4(self, packet):
        self.sent.append(bytes(packet))
        self._trace('mock-hci<- %s' % bytes(packet).hex())
        for answer in self._responder(bytes(packet)):
            self.queue(answer)

    def recv_h4(self, max_packets=64):
        out, self._inbox = self._inbox[:max_packets], self._inbox[max_packets:]
        return out


# ---------------------------------------------------------------------------
# Serial peer (QEMU chardev)
# ---------------------------------------------------------------------------
class BtSerialPeer:
    """Drives a socket chardev. QEMU side: server=on,wait=off; this is the client.

    With `host_hci` set, standard HCI (BCSP channel 1) and ACL/SCO data
    (channels 5/6) are proxied to that host adapter, while BCCMD (2) and HQ (3)
    stay answered locally: the vendor channels never exist on a host adapter.
    """

    # BCSP channel -> H4 indicator, for the channels the host adapter handles.
    HOST_FORWARD = {BCSP_CH_HCI: H4_CMD,
                    BCSP_CH_ACL_DATA: H4_ACL,
                    BCSP_CH_SCO_DATA: H4_SCO}

    def __init__(self, path: str, controller: VirtualCsrController | None = None,
                 trace=None, use_bcsp: bool = True,
                 host_hci: HostHciTransport | None = None):
        self.path = path
        self.ctrl = controller or VirtualCsrController()
        self.parser = BcspParser()
        self.use_bcsp = use_bcsp
        self.host = host_hci
        self._trace = trace or (lambda *a: None)
        self._pending_h4 = bytearray()
        self.host_to_guest = 0
        self.guest_to_host = 0

    def _connect(self, timeout: float = 20.0) -> socket.socket:
        deadline = time.time() + timeout
        last = None
        while time.time() < deadline:
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                sock.connect(self.path)
                sock.settimeout(None)
                return sock
            except OSError as exc:          # QEMU has not created the socket yet
                last = exc
                sock.close()
                time.sleep(0.1)
        raise OSError('could not connect to QEMU chardev %s: %s' % (self.path, last))

    def serve_forever(self, idle_timeout: float | None = None) -> int:
        sock = self._connect()
        if self.host is not None:
            self.host.open()
        self._trace('connected path=%s%s' % (
            self.path, '' if self.host is None else ' host=%s' % self.host.name))
        last_rx = time.time()
        with sock:
            try:
                while True:
                    if idle_timeout is not None and time.time() - last_rx > idle_timeout:
                        self._trace('idle-timeout')
                        return 0
                    if self.host is not None:
                        # Poll both directions: the adapter's events/ACL data
                        # must reach the guest while the guest is quiet.
                        fds = [sock]
                        host_fd = self.host.fileno()
                        if host_fd is not None:
                            fds.append(host_fd)
                        readable, _, _ = select.select(fds, [], [], 0.2)
                        for out in self.drain_host():
                            sock.sendall(out)
                            last_rx = time.time()
                        if sock not in readable:
                            continue
                    try:
                        chunk = sock.recv(4096)
                    except socket.timeout:
                        continue
                    if not chunk:
                        self._trace('peer-closed')
                        return 0
                    last_rx = time.time()
                    for out in self.feed(chunk):
                        sock.sendall(out)
            finally:
                if self.host is not None:
                    self.host.close()
                    self._trace('host-closed guest_to_host=%d host_to_guest=%d'
                                % (self.guest_to_host, self.host_to_guest))

    def feed(self, chunk: bytes) -> list[bytes]:
        """Protocol core, no socket required (unit-tested directly)."""
        out = []
        if self.use_bcsp:
            for channel, _ptype, payload in self.parser.feed(chunk):
                out.extend(self._respond(channel, payload))
            # A bare 0xC0 sync is consumed by parser.syncs; answer each new one.
            while self.parser.syncs:
                self.parser.syncs -= 1
                self._trace('bcsp-sync')
                out.append(bytes((BCSP_DELIM,)))
            return out
        self._pending_h4 += chunk
        while self._pending_h4:
            ind = self._pending_h4[0]
            if ind not in (0x01, 0x02, 0x04):
                # not an H4 stream: drop bytes until a known indicator
                self._pending_h4.pop(0)
                continue
            if ind == 0x04:                     # events are host→chip only in a bug
                self._pending_h4.pop(0)
                continue
            if len(self._pending_h4) < 4:
                break
            plen = self._pending_h4[3] if ind == 0x01 else \
                (self._pending_h4[2] | (self._pending_h4[3] << 8))
            need = 4 + plen if ind == 0x01 else 5 + plen
            if len(self._pending_h4) < need:
                break
            frame = bytes(self._pending_h4[:need])
            del self._pending_h4[:need]
            if self.host is not None and ind in (0x01, 0x02, 0x03):
                # Raw-H4 fallback plus host proxy: forward as-is.
                self.host.send_h4(frame)
                self.guest_to_host += 1
                continue
            if ind == 0x01:
                for evt in self.ctrl.handle_hci(frame[1:]):
                    out.append(b'\x04' + evt)
        return out

    def _respond(self, channel: int, payload: bytes) -> list[bytes]:
        if self.host is not None:
            indicator = self.HOST_FORWARD.get(channel)
            if indicator is not None:
                # Standard HCI: hand the packet to the real adapter with its H4
                # indicator; the answer arrives asynchronously via drain_host().
                self.host.send_h4(bytes((indicator,)) + payload)
                self.guest_to_host += 1
                self._trace('forward-guest ch=%d ind=%d %s'
                            % (channel, indicator, payload[:4].hex()))
                return []
        if channel == BCSP_CH_LINK:
            self._trace('bcsp-link %s' % payload.hex())
            return []
        if channel == BCSP_CH_HCI:
            # BCSP channel 1 carries a bare HCI command: no H4 indicator byte.
            # (An opcode such as 0x1001 legitimately starts with 0x01, so a
            # leading 0x01 must never be stripped here.)
            return [bcsp_frame(BCSP_CH_HCI, evt, 3)
                    for evt in self.ctrl.handle_hci(payload)]
        if channel == BCSP_CH_BCCMD:
            # Vendor channel used before HCI Reset: never parsed as ACL data and
            # never answered with an HCI event. Answered locally even when a
            # host adapter is proxied — a host radio has no BCCMD channel.
            return [bcsp_frame(BCSP_CH_BCCMD, resp)
                    for resp in self.ctrl.handle_bccmd(payload)]
        if channel == BCSP_CH_HQ:
            self.ctrl.handle_hq(payload)
            return []
        self._trace('bcsp-unhandled channel=%d %s' % (channel, payload.hex()))
        return []

    # -- host adapter -> guest --------------------------------------------
    def drain_host(self) -> list[bytes]:
        """Wrap whatever the host adapter has for the guest's framing."""
        if self.host is None:
            return []
        out: list[bytes] = []
        for packet in self.host.recv_h4():
            made = self._wrap_for_guest(packet)
            if made:
                self.host_to_guest += 1
                self._trace('forward-host ind=%d %s'
                            % (packet[0], packet[:6].hex()))
            out.extend(made)
        return out

    def _wrap_for_guest(self, packet: bytes) -> list[bytes]:
        """One H4 packet from the adapter -> zero or more guest-side writes."""
        if not packet:
            return []
        indicator, body = packet[0], packet[1:]
        if not self.use_bcsp:
            return [packet]
        if indicator == H4_EVT:
            # Events keep the responder's existing convention: channel 1,
            # packet_type 3, H4 indicator stripped.
            return [bcsp_frame(BCSP_CH_HCI, body, 3)]
        if indicator == H4_ACL:
            return [bcsp_frame(BCSP_CH_ACL_DATA, body, 2)]
        if indicator == H4_SCO:
            return [bcsp_frame(BCSP_CH_SCO_DATA, body, 2)]
        # 0x01 (command) never travels adapter -> guest.
        self._trace('host-undeliverable ind=%d' % indicator)
        return []


WIRE_NOTE = """\
BCSP / HCI wire contract implemented by tools/native_bt_hci.py
==============================================================
Physical boundary: one SoC UART (guest /dev/ttymxc<N>) wired to a QEMU
`-chardev socket`. No firmware, kernel or rootfs byte is modified.

1. Framing (BCSP, CSR BlueCore default at 115200 8N1, no flow control):
     0xC0 | escaped( hdr0 hdr1 payload crc16_le ) | 0xC0
   hdr0 = (channel << 4) | (packet_type << 2) | (length >> 8)
   hdr1 = length & 0xFF
   crc16 = CRC-16-CCITT (poly 0x1021, init 0xFFFF) over hdr0 hdr1 payload.
   Escaping: 0xC0 and 0xDB bytes are sent as 0xDB followed by (byte ^ 0x40).
2. Link establishment: after reset the host emits a run of bare 0xC0 sync
   bytes; a BlueCore answers with 0xC0. The BIT rate is fixed by the guest
   driver, the peer never negotiates baud.
3. Channels: 0 = link control, 1 = HCI, 2 = ACL, 3 = SCO. On channel 1 the
   payload is a bare HCI packet (opcode LE, plen, params) — no H4 indicator.
   No H4 indicator byte is present, so one is never stripped (opcode 0x1001
   itself starts with 0x01).
4. Boot handshake the responder satisfies (each answered with Command
   Complete on channel 1, packet_type 3 = event):
     0x0C03 Reset, 0x1001 Read Local Version Information (manufacturer 0x000A
     = CSR), 0x1002 Read Local Supported Commands, 0x1003 Read Local Supported
     Features, 0x1005 Read Buffer Size, 0x1009 Read BD_ADDR,
     0x0C14 Read Local Name, 0x0C52 Read Local Extended Features.
   Any other opcode gets Command Status (status 0x00), never
   HCI_EV_HARDWARE_ERROR (0x10) — the event that sets
   BT_FAULT_CONTROLLER_FAILURE in the stock BCHS fault handler.
5. Raw H4 fallback (indicator 0x01 command / 0x02 ACL) is accepted for a host
   that attaches the line without BCSP.
6. Protocol ids 2 and 3 are the *host-transport* channels, not HCI ACL/SCO:
   the CSR_PSKEY_HOSTIO_PROTOCOL_INFO<n> PS keys name INFO2 = "BCCMD" and
   INFO3 = "HQ" (BlueZ tools/csr.c), and Continental's ABCSP in btsvc_main
   bootstraps on them before HCI Reset. This responder therefore parses
   protocol id 2 as BCCMD and 3 as HQ, and never as ACL/SCO data.
7. BCCMD message (inside the BCSP frame, no extra channel byte):
      type(1) | length(2 LE) | seqno(1) | varid(2 LE) | [status(2 LE)] | data
   length = 3 + len(data) for requests, 5 + len(data) for responses.
   type: 0x00 GETREQ, 0x01 GETRESP, 0x02 SETREQ, 0x03 SETRESP.
   Answered GETREQ varids (BlueZ tools/csr.h numbering): 0x2819 BUILDID,
   0x281A CHIPVER, 0x281B CHIPREV, 0x2801 BC01_STATUS, 0x7003 PS (answered
   with the requested number of zero words = "no stored value").
   Answered SETREQ varids: 0x7003 PS (ACK only, never stored) and 0x4001/
   0x4002 cold/warm reset. Any other varid gets status 0x0001, which is what
   btsvc_main itself logs as "Unknown varid" — a clean application-layer
   answer, never a link-layer fault.
8. HQ (protocol id 3) payloads are recorded and left unanswered on purpose:
   the boundary has no evidence for a correct HQ answer, so guessing one would
   be fabricated chip behaviour; the stack's own timeout path stays intact.
9. Optional host-adapter proxy (`--host-hci DEV_ID` / `NAC_BT_HCI_HOST`):
   standard HCI is no longer answered by the virtual controller. BCSP channel
   1 (HCI commands/events) and channels 5/6 (ACL/SCO data, per
   CSR_PSKEY_HOSTIO_PROTOCOL_INFO5/6) are forwarded to the host's `hci<DEV>`
   adapter through an AF_BLUETOOTH/BTPROTO_HCI socket, adding the H4 indicator
   on the way out (0x01/0x02/0x03) and stripping it on the way back (events
   -> channel 1 type 3, ACL -> channel 5 type 2, SCO -> channel 6 type 2).
   BCCMD (id 2) and HQ (id 3) stay local: a host radio has no such channels.
   The user channel needs CAP_NET_ADMIN and exclusive ownership of the
   adapter; if the socket or the adapter is unavailable the proxy exits with a
   one-line actionable error instead of silently faking a controller.

Not implemented (honest scope): .hcf firmware/NVM patch download and
chip-version-based patch selection, pairing, ACL/SCO data paths, sleep/wake
handshakes. A stack that requires a patch download will still fail, but it
fails at the application layer with a real controller present instead of a
missing UART peer. Nothing here writes firmware, NVM or EFS.
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--socket', help='QEMU chardev unix socket to connect to')
    ap.add_argument('--trace', action='store_true', help='log framing events to stderr')
    ap.add_argument('--timeout', type=float, default=None,
                    help='exit after this many idle seconds (default: never)')
    ap.add_argument('--h4', action='store_true', help='raw H4 instead of BCSP')
    ap.add_argument('--host-hci', type=int, default=None, metavar='DEV_ID',
                    help='proxy standard HCI/ACL/SCO to the host adapter hci<DEV_ID> '
                         'instead of answering HCI with the virtual CSR controller '
                         '(BCCMD/HQ stay local). Needs CAP_NET_ADMIN; env: '
                         'NAC_BT_HCI_HOST')
    ap.add_argument('--bd-addr', default=DEFAULT_BD_ADDR.hex())
    ap.add_argument('--name', default=DEFAULT_NAME.decode())
    ap.add_argument('--describe-wire', action='store_true')
    ap.add_argument('--self-test', action='store_true')
    args = ap.parse_args(argv)
    if args.host_hci is None and os.environ.get('NAC_BT_HCI_HOST'):
        try:
            args.host_hci = int(os.environ['NAC_BT_HCI_HOST'])
        except ValueError:
            ap.error('NAC_BT_HCI_HOST must be a device number, e.g. 0 for hci0 '
                     '(got %r)' % os.environ['NAC_BT_HCI_HOST'])
    if args.host_hci is not None and args.host_hci < 0:
        ap.error('--host-hci needs a non-negative device id (got %d)' % args.host_hci)

    if args.describe_wire:
        sys.stdout.write(WIRE_NOTE)
        return 0
    if args.self_test:
        peer = BtSerialPeer('/nonexistent')
        reset = bcsp_frame(BCSP_CH_HCI, b'\x03\x0c\x00')
        frames = peer.feed(reset)
        assert frames and frames[0][0] == BCSP_DELIM, 'no BCSP answer'
        events = BcspParser().feed(frames[0])
        assert events and events[0][0] == BCSP_CH_HCI and events[0][2][0] == EVT_CMD_COMPLETE
        print('native_bt_hci self-test OK')
        return 0
    if not args.socket:
        ap.error('--socket is required (or --describe-wire / --self-test)')

    ctrl = VirtualCsrController(bd_addr=bytes.fromhex(args.bd_addr),
                                name=args.name.encode())
    trace = (lambda msg: print('NAC_BT_HCI ' + msg, file=sys.stderr, flush=True)) \
        if args.trace else (lambda msg: None)
    peer = BtSerialPeer(args.socket, ctrl, trace=trace, use_bcsp=not args.h4)
    if args.host_hci is not None:
        host = LinuxHostHciTransport(args.host_hci, trace=trace)
        try:
            host.open()
        except HostHciError as exc:
            print('NAC_BT_HCI host-adapter error: %s' % exc, file=sys.stderr,
                  flush=True)
            return 2
        peer.host = host
    try:
        rc = peer.serve_forever(args.timeout)
    except OSError as exc:
        trace('error %s' % exc)
        return 1
    trace('resets=%d opcodes=%d' % (ctrl.reset_count, len(ctrl.seen_opcodes)))
    return rc


if __name__ == '__main__':
    sys.exit(main())
