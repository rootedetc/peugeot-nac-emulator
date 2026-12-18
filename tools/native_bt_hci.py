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

Usage:
    python3 tools/native_bt_hci.py --socket PATH [--trace] [--timeout SECS]
    python3 tools/native_bt_hci.py --self-test
    python3 tools/native_bt_hci.py --describe-wire     # protocol document

Started by run-native-qemu.sh behind NAC_NATIVE_BT_HCI=1.
"""
from __future__ import annotations

import argparse
import os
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
# Serial peer (QEMU chardev)
# ---------------------------------------------------------------------------
class BtSerialPeer:
    """Drives a socket chardev. QEMU side: server=on,wait=off; this is the client."""

    def __init__(self, path: str, controller: VirtualCsrController | None = None,
                 trace=None, use_bcsp: bool = True):
        self.path = path
        self.ctrl = controller or VirtualCsrController()
        self.parser = BcspParser()
        self.use_bcsp = use_bcsp
        self._trace = trace or (lambda *a: None)
        self._pending_h4 = bytearray()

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
        self._trace('connected path=%s' % self.path)
        buf = b''
        last_rx = time.time()
        with sock:
            while True:
                if idle_timeout is not None and time.time() - last_rx > idle_timeout:
                    self._trace('idle-timeout')
                    return 0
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
                buf = b''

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
            if ind == 0x01:
                for evt in self.ctrl.handle_hci(frame[1:]):
                    out.append(b'\x04' + evt)
        return out

    def _respond(self, channel: int, payload: bytes) -> list[bytes]:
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
            # never answered with an HCI event.
            return [bcsp_frame(BCSP_CH_BCCMD, resp)
                    for resp in self.ctrl.handle_bccmd(payload)]
        if channel == BCSP_CH_HQ:
            self.ctrl.handle_hq(payload)
            return []
        self._trace('bcsp-unhandled channel=%d %s' % (channel, payload.hex()))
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
    ap.add_argument('--bd-addr', default=DEFAULT_BD_ADDR.hex())
    ap.add_argument('--name', default=DEFAULT_NAME.decode())
    ap.add_argument('--describe-wire', action='store_true')
    ap.add_argument('--self-test', action='store_true')
    args = ap.parse_args(argv)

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
    try:
        rc = peer.serve_forever(args.timeout)
    except OSError as exc:
        trace('error %s' % exc)
        return 1
    trace('resets=%d opcodes=%d' % (ctrl.reset_count, len(ctrl.seen_opcodes)))
    return rc


if __name__ == '__main__':
    sys.exit(main())
