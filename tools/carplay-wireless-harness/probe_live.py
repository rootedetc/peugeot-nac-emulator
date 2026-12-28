#!/usr/bin/env python3
"""probe_live.py — bounded live wireless-CarPlay active probe.

Dependency-free Python stdlib probe that:
  1. Sends bounded-timeout IPv4/IPv6 mDNS PTR queries
     (224.0.0.251:5353 and ff02::fb:5353) for
     `_carplay-ctrl._tcp.local` and `_airplay._tcp.local`.
     Permission or network errors are recorded cleanly and yield an
     `inconclusive` verdict rather than crashing or fabricating discovery.
  2. Performs bounded TCP port probes (default 7000, 7001, 7100; configurable
     via `--ports`) against `--host` (e.g., guest SLIRP/tap forward).
  3. Optionally sends RTSP `GET /info RTSP/1.0` to the first open TCP port
     (or `--rtsp-port`) when `--rtsp` is passed.
  4. Emits JSON compatible with both `readiness.py` and
     `carplay_milestone_check.py`.

Never fabricates discovery. Honest scope:
  vehicle_tested=False, installable=False, real_iphone=False.
"""
from __future__ import annotations

import argparse
import json
import socket
import struct
import sys
from typing import Any

MDNS_IPV4_GROUP = "224.0.0.251"
MDNS_IPV6_GROUP = "ff02::fb"
MDNS_PORT = 5353
DEFAULT_SERVICES = ("_carplay-ctrl._tcp.local", "_airplay._tcp.local")
DEFAULT_PORTS = (7000, 7001, 7100)

DNS_TYPE_A = 1
DNS_TYPE_PTR = 12
DNS_TYPE_TXT = 16
DNS_TYPE_AAAA = 28
DNS_TYPE_SRV = 33
DNS_CLASS_IN = 0x0001
DNS_CLASS_IN_QU = 0x8001


def encode_dns_name(name: str) -> bytes:
    """Encode a dotted domain name into DNS wire format."""
    cleaned = name.strip(".")
    if not cleaned:
        return b"\x00"
    out = bytearray()
    for label in cleaned.split("."):
        encoded = label.encode("utf-8")
        if len(encoded) > 63:
            raise ValueError(f"DNS label too long ({len(encoded)} > 63): {label!r}")
        out.append(len(encoded))
        out.extend(encoded)
    out.append(0)
    return bytes(out)


def build_mdns_ptr_query(
    qname: str,
    *,
    qtype: int = DNS_TYPE_PTR,
    unicast_response: bool = True,
    txid: int = 0,
) -> bytes:
    """Build a DNS/mDNS query packet for `qname`."""
    header = struct.pack(">HHHHHH", txid & 0xFFFF, 0x0000, 1, 0, 0, 0)
    qclass = DNS_CLASS_IN_QU if unicast_response else DNS_CLASS_IN
    return header + encode_dns_name(qname) + struct.pack(">HH", qtype, qclass)


def decode_dns_name(buf: bytes, offset: int, *, _depth: int = 0) -> tuple[str, int]:
    """Decode a DNS wire-format name with compression pointer support."""
    if _depth > 16:
        raise ValueError("DNS compression pointer loop detected")
    labels: list[str] = []
    jumped = False
    end_offset = offset
    buf_len = len(buf)
    pos = offset

    while True:
        if pos >= buf_len:
            raise ValueError("truncated DNS name")
        length = buf[pos]
        if length == 0:
            pos += 1
            if not jumped:
                end_offset = pos
            break
        if (length & 0xC0) == 0xC0:
            if pos + 1 >= buf_len:
                raise ValueError("truncated DNS compression pointer")
            ptr = ((length & 0x3F) << 8) | buf[pos + 1]
            if not jumped:
                end_offset = pos + 2
            pos = ptr
            jumped = True
            _depth += 1
            if _depth > 16:
                raise ValueError("DNS compression pointer loop detected")
            continue
        if (length & 0xC0) != 0:
            raise ValueError(f"unsupported DNS label type: 0x{length:02x}")
        pos += 1
        if pos + length > buf_len:
            raise ValueError("truncated DNS label")
        labels.append(buf[pos:pos + length].decode("utf-8", errors="replace"))
        pos += length

    return ".".join(labels), end_offset


def parse_mdns_response(buf: bytes) -> dict[str, Any]:
    """Parse a DNS/mDNS response packet into structured records."""
    if len(buf) < 12:
        raise ValueError("DNS packet shorter than 12-byte header")
    txid, flags, qdcount, ancount, nscount, arcount = struct.unpack(">HHHHHH", buf[:12])
    off = 12

    questions: list[dict[str, Any]] = []
    for _ in range(qdcount):
        qname, off = decode_dns_name(buf, off)
        if off + 4 > len(buf):
            raise ValueError("truncated DNS question section")
        qtype, qclass = struct.unpack(">HH", buf[off:off + 4])
        off += 4
        questions.append({"name": qname, "type": qtype, "class": qclass})

    records: list[dict[str, Any]] = []
    total_rr = ancount + nscount + arcount
    for _ in range(total_rr):
        name, off = decode_dns_name(buf, off)
        if off + 10 > len(buf):
            raise ValueError("truncated DNS resource record header")
        rtype, rclass, ttl, rdlen = struct.unpack(">HHIH", buf[off:off + 10])
        off += 10
        if off + rdlen > len(buf):
            raise ValueError("truncated DNS resource record data")
        rdata_start = off
        rdata = buf[rdata_start:rdata_start + rdlen]
        off += rdlen

        rec: dict[str, Any] = {
            "name": name,
            "type": _rr_type_name(rtype),
            "rtype": rtype,
            "class": rclass,
            "ttl": ttl,
            "target": None,
            "port": None,
        }
        if rtype == DNS_TYPE_PTR:
            target, _ = decode_dns_name(buf, rdata_start)
            rec["target"] = target
        elif rtype == DNS_TYPE_SRV and len(rdata) >= 6:
            _prio, _weight, port = struct.unpack(">HHH", rdata[:6])
            target, _ = decode_dns_name(buf, rdata_start + 6)
            rec["target"] = target
            rec["port"] = port
        elif rtype == DNS_TYPE_A and len(rdata) == 4:
            rec["target"] = socket.inet_ntop(socket.AF_INET, rdata)
        elif rtype == DNS_TYPE_AAAA and len(rdata) == 16:
            rec["target"] = socket.inet_ntop(socket.AF_INET6, rdata)
        elif rtype == DNS_TYPE_TXT:
            rec["target"] = rdata.hex()
        records.append(rec)

    return {
        "txid": txid,
        "flags": flags,
        "questions": questions,
        "records": records,
    }


def _rr_type_name(rtype: int) -> str:
    return {
        DNS_TYPE_A: "A",
        DNS_TYPE_PTR: "PTR",
        DNS_TYPE_TXT: "TXT",
        DNS_TYPE_AAAA: "AAAA",
        DNS_TYPE_SRV: "SRV",
    }.get(rtype, f"TYPE{rtype}")


def _service_key(name: str) -> str:
    return name.rstrip(".").removesuffix(".local")


def probe_mdns_family(
    family: int,
    group: str,
    services: tuple[str, ...] = DEFAULT_SERVICES,
    *,
    port: int = MDNS_PORT,
    timeout: float = 0.5,
) -> dict[str, Any]:
    """Send bounded-timeout mDNS PTR queries over IPv4 or IPv6 multicast."""
    label = "ipv6" if family == socket.AF_INET6 else "ipv4"
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    queries: list[dict[str, Any]] = []
    sent_ok = False

    try:
        sock = socket.socket(family, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    except OSError as exc:
        return {
            "family": label,
            "group": group,
            "port": port,
            "sent_ok": False,
            "queries": [],
            "records": [],
            "errors": [f"{label} socket error: {exc}"],
        }

    try:
        sock.settimeout(timeout)
        if family == socket.AF_INET:
            sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 255)
        else:
            sock.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_MULTICAST_HOPS, 255)

        for svc in services:
            pkt = build_mdns_ptr_query(svc, qtype=DNS_TYPE_PTR, unicast_response=True)
            q_entry: dict[str, Any] = {
                "service": svc,
                "sent": False,
                "responses": 0,
                "error": None,
            }
            try:
                sock.sendto(pkt, (group, port))
                sent_ok = True
                q_entry["sent"] = True
            except OSError as exc:
                msg = f"{label} sendto({group}:{port}) for {svc} failed: {exc}"
                q_entry["error"] = msg
                errors.append(msg)
                queries.append(q_entry)
                continue

            while True:
                try:
                    data, _addr = sock.recvfrom(4096)
                except socket.timeout:
                    break
                except OSError as exc:
                    msg = f"{label} recvfrom for {svc} failed: {exc}"
                    q_entry["error"] = msg
                    errors.append(msg)
                    break
                try:
                    parsed = parse_mdns_response(data)
                except ValueError as exc:
                    q_entry["error"] = f"{label} malformed response for {svc}: {exc}"
                    continue
                q_entry["responses"] += 1
                records.extend(parsed["records"])
            queries.append(q_entry)
    except OSError as exc:
        errors.append(f"{label} multicast setup error: {exc}")
    finally:
        sock.close()

    return {
        "family": label,
        "group": group,
        "port": port,
        "sent_ok": sent_ok,
        "queries": queries,
        "records": records,
        "errors": errors,
    }


def probe_tcp_port(host: str, port: int, *, timeout: float = 1.0) -> dict[str, Any]:
    """Perform a single bounded TCP connect probe."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return {"port": port, "open": True, "error": None}
    except OSError as exc:
        return {"port": port, "open": False, "error": str(exc)}


def probe_rtsp_info(host: str, port: int, *, timeout: float = 2.0) -> dict[str, Any]:
    """Send RTSP `GET /info RTSP/1.0` and capture status line + headers."""
    req = (
        "GET /info RTSP/1.0\r\n"
        "CSeq: 1\r\n"
        "User-Agent: carplay-wireless-probe-live\r\n"
        "\r\n"
    ).encode("ascii")
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            sock.sendall(req)
            data = b""
            while len(data) < 4096:
                chunk = sock.recv(1024)
                if not chunk:
                    break
                data += chunk
                if b"\r\n\r\n" in data:
                    break
    except OSError as exc:
        return {
            "probed": True,
            "port": port,
            "info_status": None,
            "raw_response": "",
            "responded": False,
            "error": str(exc),
        }

    text = data.decode("utf-8", errors="replace").strip()
    status_line = text.splitlines()[0].strip() if text else None
    responded = bool(status_line and status_line.upper().startswith("RTSP/"))
    return {
        "probed": True,
        "port": port,
        "info_status": status_line if responded else None,
        "raw_response": text,
        "responded": responded,
        "error": None if responded else (None if not text else "non-RTSP response"),
    }


def _parse_ports(raw: str) -> tuple[int, ...]:
    ports: list[int] = []
    for item in raw.split(","):
        tok = item.strip()
        if not tok:
            continue
        val = int(tok)
        if not (1 <= val <= 65535):
            raise ValueError(f"port out of range: {val}")
        ports.append(val)
    if not ports:
        raise ValueError("at least one port is required")
    return tuple(ports)


def run_probe(
    *,
    host: str | None = None,
    ports: tuple[int, ...] = DEFAULT_PORTS,
    services: tuple[str, ...] = DEFAULT_SERVICES,
    mdns_timeout: float = 0.5,
    tcp_timeout: float = 1.0,
    rtsp: bool = False,
    rtsp_port: int | None = None,
    skip_mdns: bool = False,
) -> dict[str, Any]:
    """Run the active probe and return a readiness- and milestone-compatible dict."""
    mdns_results: list[dict[str, Any]] = []
    mdns_errors: list[str] = []
    all_records: list[dict[str, Any]] = []
    services_seen = {_service_key(s): False for s in services}

    ipv4_multicast = False
    ipv6_multicast = False

    if not skip_mdns:
        v4 = probe_mdns_family(
            socket.AF_INET, MDNS_IPV4_GROUP, services, timeout=mdns_timeout
        )
        v6 = probe_mdns_family(
            socket.AF_INET6, MDNS_IPV6_GROUP, services, timeout=mdns_timeout
        )
        mdns_results = [v4, v6]
        ipv4_multicast = bool(v4["sent_ok"])
        ipv6_multicast = bool(v6["sent_ok"])
        mdns_errors.extend(v4["errors"])
        mdns_errors.extend(v6["errors"])
        all_records.extend(v4["records"])
        all_records.extend(v6["records"])

    for rec in all_records:
        for svc_key in list(services_seen):
            if svc_key in rec.get("name", "") or svc_key in str(rec.get("target") or ""):
                services_seen[svc_key] = True

    tcp_results: list[dict[str, Any]] = []
    if host:
        for p in ports:
            tcp_results.append(probe_tcp_port(host, p, timeout=tcp_timeout))

    open_ports = [r["port"] for r in tcp_results if r["open"]]

    rtsp_result: dict[str, Any] = {
        "probed": False,
        "port": None,
        "info_status": None,
        "raw_response": "",
        "responded": False,
        "error": None,
    }
    if host and rtsp:
        target_port = rtsp_port if rtsp_port is not None else (open_ports[0] if open_ports else ports[0])
        rtsp_result = probe_rtsp_info(host, target_port, timeout=max(tcp_timeout, 1.0))

    any_service = any(services_seen.values())
    all_services = bool(services_seen) and all(services_seen.values())
    transport_alive = bool(open_ports or rtsp_result["responded"])
    mdns_unavailable = (not skip_mdns) and (not ipv4_multicast and not ipv6_multicast)

    reasons: list[str] = []
    if any_service and transport_alive:
        verdict = "pass"
        reasons.append("target mDNS/DNS-SD service and TCP/RTSP transport observed")
    elif mdns_unavailable and not host:
        verdict = "inconclusive"
        reasons.append("mDNS IPv4/IPv6 multicast probes failed (network or permission error)")
    elif mdns_unavailable and host and not transport_alive:
        verdict = "inconclusive"
        reasons.append("mDNS multicast probes unavailable and no TCP/RTSP endpoint answered")
    else:
        verdict = "absent"
        if not any_service:
            reasons.append("neither _carplay-ctrl._tcp nor _airplay._tcp observed")
        if not transport_alive:
            reasons.append("no AirPlay TCP listener or RTSP response observed")

    # Milestone statuses compatible with carplay_milestone_check.py
    if all_services:
        mdns_milestone = "pass"
    elif any_service or mdns_unavailable:
        mdns_milestone = "inconclusive"
    else:
        mdns_milestone = "absent"

    if rtsp_result["responded"]:
        rtsp_milestone = "pass"
    elif rtsp_result["probed"] and rtsp_result["error"]:
        rtsp_milestone = "absent"
    elif open_ports:
        rtsp_milestone = "inconclusive"
    else:
        rtsp_milestone = "absent" if host else "inconclusive"

    # Build probe_text directly compatible with readiness.py parsers
    probe_lines: list[str] = []
    if ipv4_multicast:
        probe_lines.append(f"CWH MDNS_QUERY {MDNS_IPV4_GROUP}:{MDNS_PORT}")
    if ipv6_multicast:
        probe_lines.append(f"CWH MDNS_QUERY {MDNS_IPV6_GROUP}:{MDNS_PORT}")
    for rec in all_records:
        port_part = f" port={rec['port']}" if rec.get("port") is not None else ""
        target = rec.get("target") or ""
        probe_lines.append(f"  {rec['type']} {rec['name']} -> {target}{port_part}")
    if host:
        for tr in tcp_results:
            state = "open" if tr["open"] else "closed"
            probe_lines.append(f"[TCP] {host}:{tr['port']} -> {state}")
    if rtsp_result["info_status"]:
        probe_lines.append(f"  {rtsp_result['info_status']}")
    reachability = "answered" if (any_service or transport_alive) else ("udp-deaf" if mdns_unavailable else "refused")
    probe_lines.append(f"RESULT {json.dumps({'reachability': reachability})}")

    return {
        "schema_version": 1,
        "verdict": verdict,
        "reasons": reasons,
        "host": host,
        "mdns": {
            "ipv4_multicast": ipv4_multicast,
            "ipv6_multicast": ipv6_multicast,
            "services_seen": services_seen,
            "records": all_records,
            "families": mdns_results,
            "errors": mdns_errors,
        },
        "tcp_ports": tcp_results,
        "rtsp": rtsp_result,
        "milestones": {
            "mdns_discovery": mdns_milestone,
            "rtsp_handshake": rtsp_milestone,
        },
        "probe_text": "\n".join(probe_lines),
        "evidence": probe_lines,
        "vehicle_tested": False,
        "installable": False,
        "real_iphone": False,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", help="Target host for TCP/RTSP probes (e.g. 127.0.0.1 or 10.0.2.15)")
    ap.add_argument(
        "--ports",
        default=",".join(str(p) for p in DEFAULT_PORTS),
        help="Comma-separated TCP ports to probe (default: 7000,7001,7100)",
    )
    ap.add_argument(
        "--mdns-timeout",
        type=float,
        default=0.5,
        help="Per-service mDNS receive timeout in seconds (default: 0.5)",
    )
    ap.add_argument(
        "--tcp-timeout",
        type=float,
        default=1.0,
        help="Per-port TCP connect timeout in seconds (default: 1.0)",
    )
    ap.add_argument(
        "--rtsp",
        action="store_true",
        help="Send RTSP GET /info RTSP/1.0 to the first open TCP port (or --rtsp-port)",
    )
    ap.add_argument(
        "--rtsp-port",
        type=int,
        help="Explicit TCP port for RTSP GET /info probe",
    )
    ap.add_argument(
        "--skip-mdns",
        action="store_true",
        help="Skip IPv4/IPv6 multicast mDNS PTR queries",
    )
    ap.add_argument(
        "--json",
        action="store_true",
        default=True,
        help="Emit JSON output (default: true)",
    )
    args = ap.parse_args(argv)

    try:
        ports = _parse_ports(args.ports)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    result = run_probe(
        host=args.host,
        ports=ports,
        mdns_timeout=args.mdns_timeout,
        tcp_timeout=args.tcp_timeout,
        rtsp=args.rtsp,
        rtsp_port=args.rtsp_port,
        skip_mdns=args.skip_mdns,
    )
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
