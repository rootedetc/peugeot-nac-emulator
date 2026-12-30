"""Offline phone-side framing fixtures. No transport, identity or auth provider."""
import struct
from enum import Enum, auto


def ncm_block(frame, sequence=0):
    """NTB16 with one Ethernet datagram, NDP16 at offset 12, no CRC."""
    if not 14 <= len(frame) <= 65535 - 28:
        raise ValueError("invalid Ethernet frame length")
    return struct.pack("<4sHHHH4sHHHHHH", b"NCMH", 12, sequence, 28 + len(frame),
                       12, b"NCM0", 16, 0, 28, len(frame), 0, 0) + frame


def unpack_ncm(block):
    """Accept only this simulator's single-datagram layout."""
    if len(block) < 42:
        raise ValueError("short NTB")
    sequence = int.from_bytes(block[6:8], "little")
    if ncm_block(block[28:], sequence) != block:
        raise ValueError("invalid or unsupported NTB")
    return sequence, block[28:]


def _checked(data):
    return data + bytes([-sum(data) & 255])


def iap2_packet(control, seq, ack, session=0, payload=b""):
    body = _checked(payload) if payload else b""
    return _checked(struct.pack(">2sH4B", b"\xffZ", 9 + len(body),
                                control, seq, ack, session)) + body


def unpack_iap2(packet):
    if (len(packet) < 9 or len(packet) == 10 or packet[:2] != b"\xffZ"
            or int.from_bytes(packet[2:4], "big") != len(packet)
            or sum(packet[:9]) % 256 or sum(packet[9:]) % 256):
        raise ValueError("invalid iAP2 packet")
    return (*packet[4:8], packet[9:-1])


class Stage(Enum):
    USB = auto()
    NCM_READY = auto()
    IAP2_LINK = auto()
    AUTH_REQUIRED = auto()


class NetworkStage(Enum):
    DOWN = auto()
    NCM = auto()
    TCP = auto()
    RTSP_AUTH_REQUIRED = auto()


class Phone:
    """One deterministic offline scenario. Terminal at the first auth boundary."""
    def __init__(self, focus_responder=None):
        self.stage = Stage.USB
        self.network = NetworkStage.DOWN
        self._focus_responder = None
        if focus_responder is not None:
            self.attach_responder(focus_responder)

    def attach_responder(self, responder):
        """Optional observer hook for tools/carplay_focus_responder.py."""
        self._focus_responder = responder
        notify = getattr(responder, "sync_from_phone", None)
        if callable(notify):
            notify(self)
        return responder

    def _notify_responder(self):
        notify = getattr(self._focus_responder, "sync_from_phone", None)
        if callable(notify):
            notify(self)

    def network_event(self, event):
        """Independent network trace. The RTSP probe is the final outbound bytes."""
        if self.network is NetworkStage.NCM and event == "tcp_connected":
            self.network = NetworkStage.TCP
            self._notify_responder()
            return b""
        if self.network is NetworkStage.TCP and event == "rtsp_probe":
            self.network = NetworkStage.RTSP_AUTH_REQUIRED
            self._notify_responder()
            return rtsp_auth_probe()
        raise ValueError("unexpected network milestone")

    def advance(self, event):
        if self.stage is Stage.AUTH_REQUIRED:
            raise PermissionError("authentication requires a real peer")
        if self.stage is Stage.USB and event == "ncm_notifications":
            self.network = NetworkStage.NCM
            self.stage = Stage.NCM_READY
            self._notify_responder()
            return b""
        if self.stage is Stage.NCM_READY and event == "iap2_syn":
            self.stage = Stage.IAP2_LINK
            self._notify_responder()
            return iap2_packet(0x80, 0, 0, payload=bytes.fromhex(
                "01 05 04 00 04 00 00 17 1e 03 0a 00 01"))
        if self.stage is Stage.IAP2_LINK and event == "iap2_syn_ack":
            self.stage = Stage.AUTH_REQUIRED
            self._notify_responder()
            return iap2_packet(0x40, 0, 0)
        raise ValueError("unexpected milestone")


def rtsp_auth_probe():
    """Independent network fixture. Never implies iAP2 login or RTSP success."""
    return b"POST /auth-setup RTSP/1.0\r\nCSeq: 1\r\nContent-Length: 0\r\n\r\n"
