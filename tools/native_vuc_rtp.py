"""Offline Continental ntw.ko RTP frames, before ECSPI word padding."""
from functools import reduce
from operator import xor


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


def user_on_request(payload):
    """Stock LC input signature. ProductLcSession is a downstream NSM output."""
    return len(payload) >= 3 and payload[0] & 63 == 1 and payload[1:3] == b"\x02\x02"


VUC_KEY_CHANNEL = 0x05
VUC_HOME_KEY_PAYLOAD = bytes.fromhex("05 01 24 05 01")


def home_key_frame(seq, *, crc_type=1):
    """Encode an authentic Continental RTP channel-5 (/dev/vuc_key) HOME press."""
    if not 0 <= seq < 32:
        raise ValueError("RTP data sequence must be in 0..31")
    return frame(seq, VUC_HOME_KEY_PAYLOAD, crc_type=crc_type)


def trigger_vuc_home(trigger_path, count):
    """Atomically bump the NAC_VUC_HOME_TRIGGER_PATH counter for QEMU ECSPI1."""
    if count < 1:
        raise ValueError("trigger count must be >= 1")
    from pathlib import Path
    p = Path(trigger_path)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(f"{int(count)}\n")
    tmp.replace(p)
