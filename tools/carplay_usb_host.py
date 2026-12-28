#!/usr/bin/env python3
"""Virtual USB host side of the NUDC v1 protocol for ChipIdea UDC enumeration.

Connects to a QEMU-exported AF_UNIX SOCK_STREAM socket implementing NUDC v1,
waits for the guest UDC to enter device mode with Run/Stop asserted, resets
the bus, performs USB 2.0 enumeration (device descriptor, SET_ADDRESS,
configuration/interface/endpoint descriptors, SET_CONFIGURATION, best-effort
string descriptors), and optionally probes a discovered vendor-specific /
FunctionFS iAP2 bulk endpoint pair with an iAP2 SYN frame.

Outputs milestone-compatible JSON with vehicle_tested=False,
installable=False, and real_iphone_verified=False.
"""

from __future__ import annotations

import argparse
import json
import socket
import struct
import sys
import time
from pathlib import Path
from typing import Any

# Reuse iAP2 packet encoder/decoder from tools/carplay_iap2_wire.py
try:
    from tools import carplay_iap2_wire as iap2_wire
except ImportError:  # pragma: no cover - direct script execution path
    _TOOLS_DIR = str(Path(__file__).resolve().parent)
    if _TOOLS_DIR not in sys.path:
        sys.path.insert(0, _TOOLS_DIR)
    import carplay_iap2_wire as iap2_wire  # type: ignore[no-redef]

# NUDC v1 wire protocol constants (little-endian, 12-byte header)
NUDC_MAGIC = 0x4344554E  # "NUDC" little-endian
NUDC_HEADER = struct.Struct("<IHHI")
NUDC_U32 = struct.Struct("<I")
NUDC_I32 = struct.Struct("<i")
NUDC_STATE_BODY = struct.Struct("<II")
NUDC_MAX_LEN = 65536

NUDC_RESET = 1
NUDC_SETUP = 2
NUDC_XFER_OUT = 3
NUDC_XFER_IN = 4
NUDC_DATA_IN = 5
NUDC_XFER_DONE = 6
NUDC_STATE = 7
NUDC_PING = 8

NUDC_EP_IN = 0x80
NUDC_EP_OUT = 0x00

# Linux/errno status values carried in NUDC_XFER_DONE
NUDC_STATUS_OK = 0
NUDC_STATUS_ENODEV = -19  # detached
NUDC_STATUS_EPIPE = -32   # STALL

# USB 2.0 constants
USB_REQ_GET_DESCRIPTOR = 0x06
USB_REQ_SET_ADDRESS = 0x05
USB_REQ_SET_CONFIGURATION = 0x09

USB_DESC_DEVICE = 0x01
USB_DESC_CONFIGURATION = 0x02
USB_DESC_STRING = 0x03
USB_DESC_INTERFACE = 0x04
USB_DESC_ENDPOINT = 0x05

USB_CLASS_CDC = 0x02
USB_SUBCLASS_NCM = 0x0D
USB_CLASS_VENDOR_SPEC = 0xFF
USB_EP_ATTR_BULK = 0x02

MILESTONE_NAMES: tuple[str, ...] = (
    "service_owned",
    "iap2_transport",
    "ncm_gadget",
    "mdns_discovery",
    "rtsp_handshake",
    "mfi_auth",
    "video_first_frame",
    "audio_active",
    "touch_roundtrip",
)


class NudcError(RuntimeError):
    """Protocol or transport error over the NUDC v1 socket."""

    def __init__(self, message: str, status: int | None = None) -> None:
        super().__init__(message)
        self.status = status


class NudcStallError(NudcError):
    """Endpoint returned STALL (-32)."""

    def __init__(self, message: str = "endpoint STALL (-32)") -> None:
        super().__init__(message, status=NUDC_STATUS_EPIPE)


class NudcDetachedError(NudcError):
    """Guest UDC is detached (-19)."""

    def __init__(self, message: str = "guest UDC detached (-19)") -> None:
        super().__init__(message, status=NUDC_STATUS_ENODEV)


class NudcClient:
    """Client for the NUDC v1 virtual USB host protocol over AF_UNIX."""

    def __init__(self, sock_path: str | Path, timeout: float = 5.0) -> None:
        self.sock_path = str(sock_path)
        self.timeout = timeout
        self._sock: socket.socket | None = None

    def connect(self) -> None:
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        sock.connect(self.sock_path)
        self._sock = sock

    def close(self) -> None:
        if self._sock is not None:
            try:
                self._sock.close()
            finally:
                self._sock = None

    def __enter__(self) -> "NudcClient":
        self.connect()
        return self

    def __exit__(self, *_: object) -> None:
        self.close()

    def _require_sock(self) -> socket.socket:
        if self._sock is None:
            raise NudcError("socket is not connected")
        return self._sock

    def _recv_exact(self, n: int) -> bytes:
        sock = self._require_sock()
        chunks: list[bytes] = []
        remaining = n
        while remaining > 0:
            chunk = sock.recv(remaining)
            if not chunk:
                raise NudcError(f"unexpected EOF while reading {n} bytes")
            chunks.append(chunk)
            remaining -= len(chunk)
        return b"".join(chunks)

    def send_msg(self, msg_type: int, ep: int, payload: bytes = b"") -> None:
        if len(payload) > NUDC_MAX_LEN:
            raise NudcError(f"payload length {len(payload)} exceeds max {NUDC_MAX_LEN}")
        sock = self._require_sock()
        header = NUDC_HEADER.pack(NUDC_MAGIC, msg_type, ep & 0xFF, len(payload))
        sock.sendall(header + payload)

    def recv_msg(self) -> tuple[int, int, bytes]:
        raw_hdr = self._recv_exact(NUDC_HEADER.size)
        magic, msg_type, ep, length = NUDC_HEADER.unpack(raw_hdr)
        if magic != NUDC_MAGIC:
            raise NudcError(f"bad NUDC magic: 0x{magic:08x}")
        if length > NUDC_MAX_LEN:
            raise NudcError(f"incoming payload length {length} exceeds max {NUDC_MAX_LEN}")
        payload = self._recv_exact(length) if length else b""
        return msg_type, ep, payload

    def _check_status(self, payload: bytes, context: str) -> int:
        if len(payload) != 4:
            raise NudcError(f"{context}: expected 4-byte status, got {len(payload)}")
        (status,) = NUDC_I32.unpack(payload)
        if status == NUDC_STATUS_ENODEV:
            raise NudcDetachedError(f"{context}: detached (-19)")
        if status == NUDC_STATUS_EPIPE:
            raise NudcStallError(f"{context}: STALL (-32)")
        if status != NUDC_STATUS_OK:
            raise NudcError(f"{context}: error status {status}", status=status)
        return status

    def ping(self) -> tuple[int, int]:
        self.send_msg(NUDC_PING, 0, b"")
        msg_type, _ep, payload = self.recv_msg()
        if msg_type != NUDC_STATE or len(payload) != NUDC_STATE_BODY.size:
            raise NudcError(f"NUDC_PING expected NUDC_STATE(8), got type={msg_type} len={len(payload)}")
        return NUDC_STATE_BODY.unpack(payload)

    def wait_ready(self, wait_timeout: float, poll_interval: float = 0.05) -> dict[str, int]:
        deadline = time.monotonic() + max(0.0, wait_timeout)
        last_usbcmd = 0
        last_usbmode = 0
        while True:
            last_usbcmd, last_usbmode = self.ping()
            rs = bool(last_usbcmd & 1)
            mode = last_usbmode & 3
            if rs and mode == 2:
                return {"usbcmd": last_usbcmd, "usbmode": last_usbmode}
            if time.monotonic() >= deadline:
                raise NudcError(
                    f"guest UDC not ready before timeout "
                    f"(usbcmd=0x{last_usbcmd:x}, usbmode=0x{last_usbmode:x})"
                )
            time.sleep(poll_interval)

    def reset(self) -> None:
        self.send_msg(NUDC_RESET, 0, b"")
        msg_type, _ep, payload = self.recv_msg()
        if msg_type != NUDC_XFER_DONE:
            raise NudcError(f"NUDC_RESET expected NUDC_XFER_DONE, got type={msg_type}")
        self._check_status(payload, "NUDC_RESET")

    def setup(self, bm_request_type: int, b_request: int, w_value: int, w_index: int, w_length: int) -> None:
        pkt = struct.pack("<BBHHH", bm_request_type, b_request, w_value, w_index, w_length)
        self.send_msg(NUDC_SETUP, 0, pkt)
        msg_type, _ep, payload = self.recv_msg()
        if msg_type != NUDC_XFER_DONE:
            raise NudcError(f"NUDC_SETUP expected NUDC_XFER_DONE, got type={msg_type}")
        self._check_status(payload, "NUDC_SETUP")

    def xfer_in(self, ep_num: int, max_len: int) -> bytes:
        ep = NUDC_EP_IN | (ep_num & 0x0F)
        self.send_msg(NUDC_XFER_IN, ep, NUDC_U32.pack(max_len))
        msg_type, _resp_ep, payload = self.recv_msg()
        if msg_type == NUDC_DATA_IN:
            return payload
        if msg_type == NUDC_XFER_DONE:
            self._check_status(payload, f"NUDC_XFER_IN(ep=0x{ep:02x})")
            return b""
        raise NudcError(f"NUDC_XFER_IN expected NUDC_DATA_IN/XFER_DONE, got type={msg_type}")

    def xfer_out(self, ep_num: int, data: bytes) -> None:
        ep = NUDC_EP_OUT | (ep_num & 0x0F)
        self.send_msg(NUDC_XFER_OUT, ep, data)
        msg_type, _resp_ep, payload = self.recv_msg()
        if msg_type != NUDC_XFER_DONE:
            raise NudcError(f"NUDC_XFER_OUT expected NUDC_XFER_DONE, got type={msg_type}")
        self._check_status(payload, f"NUDC_XFER_OUT(ep=0x{ep:02x})")

    def control_in(self, bm_request_type: int, b_request: int, w_value: int, w_index: int, w_length: int) -> bytes:
        self.setup(bm_request_type, b_request, w_value, w_index, w_length)
        data = self.xfer_in(0, w_length) if w_length > 0 else b""
        self.xfer_out(0, b"")
        return data

    def control_no_data(self, bm_request_type: int, b_request: int, w_value: int, w_index: int) -> None:
        self.setup(bm_request_type, b_request, w_value, w_index, 0)
        self.xfer_in(0, 0)


def parse_device_descriptor(raw: bytes) -> dict[str, Any]:
    if len(raw) < 18 or raw[1] != USB_DESC_DEVICE:
        raise NudcError(f"invalid device descriptor (len={len(raw)})")
    (
        b_length,
        b_desc_type,
        bcd_usb,
        b_dev_class,
        b_dev_subclass,
        b_dev_proto,
        b_max_pkt0,
        id_vendor,
        id_product,
        bcd_device,
        i_manufacturer,
        i_product,
        i_serial,
        b_num_configs,
    ) = struct.unpack_from("<BBHBBBBHHHBBBB", raw, 0)
    return {
        "bLength": b_length,
        "bDescriptorType": b_desc_type,
        "bcdUSB": f"0x{bcd_usb:04x}",
        "bDeviceClass": b_dev_class,
        "bDeviceSubClass": b_dev_subclass,
        "bDeviceProtocol": b_dev_proto,
        "bMaxPacketSize0": b_max_pkt0,
        "idVendor": f"0x{id_vendor:04x}",
        "idProduct": f"0x{id_product:04x}",
        "bcdDevice": f"0x{bcd_device:04x}",
        "iManufacturer": i_manufacturer,
        "iProduct": i_product,
        "iSerialNumber": i_serial,
        "bNumConfigurations": b_num_configs,
    }


def parse_configuration_descriptor(raw: bytes) -> dict[str, Any]:
    if len(raw) < 9 or raw[1] != USB_DESC_CONFIGURATION:
        raise NudcError(f"invalid configuration descriptor (len={len(raw)})")
    (
        b_length,
        b_desc_type,
        w_total_length,
        b_num_interfaces,
        b_config_value,
        i_config,
        bm_attributes,
        b_max_power,
    ) = struct.unpack_from("<BBHBBBBB", raw, 0)

    interfaces: list[dict[str, Any]] = []
    current_iface: dict[str, Any] | None = None
    pos = b_length
    limit = min(len(raw), w_total_length)

    while pos + 2 <= limit:
        d_len = raw[pos]
        d_type = raw[pos + 1]
        if d_len < 2 or pos + d_len > limit:
            break
        desc = raw[pos:pos + d_len]
        if d_type == USB_DESC_INTERFACE and d_len >= 9:
            (
                _bl,
                _bt,
                b_if_num,
                b_alt,
                b_num_eps,
                b_if_class,
                b_if_subclass,
                b_if_proto,
                i_if,
            ) = struct.unpack_from("<BBBBBBBBB", desc, 0)
            current_iface = {
                "bInterfaceNumber": b_if_num,
                "bAlternateSetting": b_alt,
                "bNumEndpoints": b_num_eps,
                "bInterfaceClass": b_if_class,
                "bInterfaceSubClass": b_if_subclass,
                "bInterfaceProtocol": b_if_proto,
                "iInterface": i_if,
                "endpoints": [],
            }
            interfaces.append(current_iface)
        elif d_type == USB_DESC_ENDPOINT and d_len >= 7 and current_iface is not None:
            _bl, _bt, b_ep_addr, bm_ep_attr, w_mps, b_interval = struct.unpack_from(
                "<BBBBHB", desc, 0
            )
            current_iface["endpoints"].append(
                {
                    "bEndpointAddress": f"0x{b_ep_addr:02x}",
                    "ep_num": b_ep_addr & 0x0F,
                    "direction": "IN" if (b_ep_addr & 0x80) else "OUT",
                    "bmAttributes": bm_ep_attr,
                    "type": "bulk" if (bm_ep_attr & 0x03) == USB_EP_ATTR_BULK else f"0x{bm_ep_attr & 0x03:x}",
                    "wMaxPacketSize": w_mps,
                    "bInterval": b_interval,
                }
            )
        pos += d_len

    ncm_detected = any(
        iface["bInterfaceClass"] == USB_CLASS_CDC and iface["bInterfaceSubClass"] == USB_SUBCLASS_NCM
        for iface in interfaces
    )

    iap2_endpoints: dict[str, Any] | None = None
    for iface in interfaces:
        if iface["bInterfaceClass"] != USB_CLASS_VENDOR_SPEC:
            continue
        bulk_in = next(
            (ep for ep in iface["endpoints"] if ep["type"] == "bulk" and ep["direction"] == "IN"),
            None,
        )
        bulk_out = next(
            (ep for ep in iface["endpoints"] if ep["type"] == "bulk" and ep["direction"] == "OUT"),
            None,
        )
        if bulk_in and bulk_out:
            iap2_endpoints = {
                "interface": iface["bInterfaceNumber"],
                "in_ep": bulk_in["ep_num"],
                "in_addr": bulk_in["bEndpointAddress"],
                "in_mps": bulk_in["wMaxPacketSize"],
                "out_ep": bulk_out["ep_num"],
                "out_addr": bulk_out["bEndpointAddress"],
                "out_mps": bulk_out["wMaxPacketSize"],
            }
            break

    return {
        "bLength": b_length,
        "bDescriptorType": b_desc_type,
        "wTotalLength": w_total_length,
        "bNumInterfaces": b_num_interfaces,
        "bConfigurationValue": b_config_value,
        "iConfiguration": i_config,
        "bmAttributes": f"0x{bm_attributes:02x}",
        "bMaxPower": b_max_power,
        "interfaces": interfaces,
        "ncm_detected": ncm_detected,
        "iap2_endpoints": iap2_endpoints,
    }


def _decode_string_descriptor(raw: bytes) -> str:
    if len(raw) < 2 or raw[1] != USB_DESC_STRING:
        return ""
    body = raw[2:raw[0]]
    return body.decode("utf-16-le", errors="replace")


def fetch_string_best_effort(client: NudcClient, index: int, langid: int = 0x0409) -> str | None:
    if index == 0:
        return None
    try:
        raw = client.control_in(0x80, USB_REQ_GET_DESCRIPTOR, (USB_DESC_STRING << 8) | index, langid, 255)
        return _decode_string_descriptor(raw)
    except (NudcError, OSError):
        return None


def probe_iap2_syn(client: NudcClient, iap2_endpoints: dict[str, Any]) -> dict[str, Any]:
    """Send an iAP2 SYN packet on Bulk OUT and read any reply on Bulk IN."""
    syn_frame = iap2_wire.Packet(iap2_wire.Flag.SYN, seq=0, ack=0).encode()
    out_ep = int(iap2_endpoints["out_ep"])
    in_ep = int(iap2_endpoints["in_ep"])
    result: dict[str, Any] = {
        "sent": False,
        "out_ep": f"0x{out_ep:02x}",
        "in_ep": f"0x{0x80 | in_ep:02x}",
        "syn_hex": syn_frame.hex(),
        "reply_received": False,
        "reply_hex": None,
        "reply_decoded": None,
        "error": None,
    }
    try:
        client.xfer_out(out_ep, syn_frame)
        result["sent"] = True
        reply = client.xfer_in(in_ep, 1024)
        if reply:
            result["reply_received"] = True
            result["reply_hex"] = reply.hex()
            try:
                pkt = iap2_wire.Packet.decode(reply)
                result["reply_decoded"] = {
                    "flags": int(pkt.flags),
                    "flags_name": str(pkt.flags),
                    "seq": pkt.seq,
                    "ack": pkt.ack,
                    "session": pkt.session,
                    "payload_len": len(pkt.payload),
                }
            except ValueError as exc:
                result["error"] = f"invalid iAP2 reply packet: {exc}"
    except (NudcError, TimeoutError, OSError) as exc:
        result["error"] = str(exc)
    return result


def _base_report(sock_path: str) -> dict[str, Any]:
    return {
        "schema_version": 1,
        "ok": False,
        "sock": sock_path,
        "milestones": {m: "absent" for m in MILESTONE_NAMES},
        "mock_detected": False,
        "real_iphone_evidence_flag": False,
        "real_iphone_verified": False,
        "vehicle_tested": False,
        "installable": False,
        "warnings": [],
        "state": None,
        "device": None,
        "configuration": None,
        "interfaces": [],
        "ncm_detected": False,
        "iap2_endpoints": None,
        "strings": {},
        "iap2_probe": None,
        "error": None,
    }


def enumerate_guest(
    sock_path: str | Path,
    *,
    timeout: float = 5.0,
    wait_ready: float = 5.0,
    iap2_probe: bool = False,
    hold_configured: float = 0,
) -> dict[str, Any]:
    report = _base_report(str(sock_path))
    try:
        with NudcClient(sock_path, timeout=timeout) as client:
            state = client.wait_ready(wait_timeout=wait_ready)
            report["state"] = state

            client.reset()
            # RESET acknowledges injection, before the guest services the IRQ.
            time.sleep(0.010)

            # Initial 8-byte device descriptor read, then full 18 bytes
            client.control_in(0x80, USB_REQ_GET_DESCRIPTOR, USB_DESC_DEVICE << 8, 0, 8)
            dev_raw = client.control_in(0x80, USB_REQ_GET_DESCRIPTOR, USB_DESC_DEVICE << 8, 0, 18)
            dev = parse_device_descriptor(dev_raw)
            report["device"] = dev

            # SET_ADDRESS(1) + 0-byte IN status stage
            client.control_no_data(0x00, USB_REQ_SET_ADDRESS, 1, 0)

            # Configuration descriptor header (9 bytes), then full wTotalLength
            cfg_hdr = client.control_in(0x80, USB_REQ_GET_DESCRIPTOR, USB_DESC_CONFIGURATION << 8, 0, 9)
            if len(cfg_hdr) < 4:
                raise NudcError(f"short configuration descriptor header (len={len(cfg_hdr)})")
            (total_len,) = struct.unpack_from("<H", cfg_hdr, 2)
            cfg_raw = client.control_in(0x80, USB_REQ_GET_DESCRIPTOR, USB_DESC_CONFIGURATION << 8, 0, total_len)
            cfg = parse_configuration_descriptor(cfg_raw)
            report["configuration"] = cfg
            report["interfaces"] = cfg["interfaces"]
            report["ncm_detected"] = cfg["ncm_detected"]
            report["iap2_endpoints"] = cfg["iap2_endpoints"]

            # SET_CONFIGURATION(bConfigurationValue)
            client.control_no_data(0x00, USB_REQ_SET_CONFIGURATION, cfg["bConfigurationValue"], 0)

            # Best-effort string descriptors
            langid = 0x0409
            try:
                lang_raw = client.control_in(0x80, USB_REQ_GET_DESCRIPTOR, USB_DESC_STRING << 8, 0, 4)
                if len(lang_raw) >= 4 and lang_raw[1] == USB_DESC_STRING:
                    (langid,) = struct.unpack_from("<H", lang_raw, 2)
            except (NudcError, OSError):
                pass

            strings: dict[str, str] = {}
            for key, desc_key in (
                ("manufacturer", "iManufacturer"),
                ("product", "iProduct"),
                ("serial", "iSerialNumber"),
            ):
                val = fetch_string_best_effort(client, int(dev[desc_key]), langid=langid)
                if val is not None:
                    strings[key] = val
            report["strings"] = strings

            # Update milestone statuses
            if cfg["ncm_detected"]:
                report["milestones"]["ncm_gadget"] = "pass"

            if cfg["iap2_endpoints"] is not None:
                if iap2_probe:
                    probe = probe_iap2_syn(client, cfg["iap2_endpoints"])
                    report["iap2_probe"] = probe
                    if probe["reply_received"] and probe["reply_decoded"] is not None:
                        report["milestones"]["iap2_transport"] = "pass"
                    else:
                        report["milestones"]["iap2_transport"] = "inconclusive"
                else:
                    report["milestones"]["iap2_transport"] = "inconclusive"
            elif iap2_probe:
                report["warnings"].append("iap2_probe requested but no vendor-specific bulk IN/OUT interface found")

            if hold_configured > 0:
                # Closing the socket drops VBUS before the guest can sample it.
                time.sleep(hold_configured)
            report["ok"] = True
    except (NudcError, OSError, TimeoutError) as exc:
        report["error"] = str(exc)
        report["ok"] = False

    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sock", required=True, help="Path to NUDC v1 AF_UNIX SOCK_STREAM socket")
    parser.add_argument("--timeout", type=float, default=5.0, help="Per-operation socket timeout (seconds)")
    parser.add_argument("--wait-ready", type=float, default=5.0, help="Max wait for RS=1 and device mode (seconds)")
    parser.add_argument("--hold-configured", type=float, default=0,
                        help="Seconds to keep VBUS present after enumeration")
    parser.add_argument("--iap2-probe", action="store_true", help="Send iAP2 SYN on discovered vendor bulk OUT")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--out", type=Path, help="Optional file path to write JSON report")
    args = parser.parse_args(argv)

    report = enumerate_guest(
        args.sock,
        timeout=args.timeout,
        wait_ready=args.wait_ready,
        iap2_probe=args.iap2_probe,
        hold_configured=args.hold_configured,
    )

    text = json.dumps(report, indent=2)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")

    if args.json:
        print(text)
    elif report["ok"]:
        dev = report["device"] or {}
        print(
            f"ENUMERATED {dev.get('idVendor')}:{dev.get('idProduct')} "
            f"ncm={report['ncm_detected']} iap2_ep={report['iap2_endpoints'] is not None}"
        )
    else:
        print(f"ERROR: {report['error']}", file=sys.stderr)

    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
