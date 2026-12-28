#!/usr/bin/env python3
"""Offline-testable readiness summarizer for the wireless-CarPlay harness.

Parses guest-side `CWH ...` markers and optional host `probe.txt` output to
summarize IPv4/IPv6 multicast mDNS/DNS-SD discovery, active TCP/UDP listeners,
and RTSP probe/connection evidence into a strict verdict:

  - "pass": at least one target service (_carplay-ctrl._tcp or _airplay._tcp)
    was observed AND an AirPlay TCP listener or RTSP response was confirmed.
  - "absent": guest-side evidence was captured and completed, but target
    services / RTSP endpoint were not observed.
  - "inconclusive": evidence is missing, incomplete, failed, or the host probe
    path was unreachable (e.g. slirp udp-deaf).

Never fabricates discovery. Honest scope: vehicle_tested=False,
installable=False, real_iphone=False.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

TARGET_SERVICES = ("_carplay-ctrl._tcp", "_airplay._tcp")
MDNS_PORT = 5353
AIRPLAY_PORT_RANGE = (7000, 7100)

_SOCK_RE = re.compile(
    r"^(tcp6?|udp6?)\s+([0-9A-Fa-f]{4})\s+state=([0-9A-Fa-f]{2})$"
)
_TCP_PROBE_RE = re.compile(r"^\[TCP\]\s+\S+:(\d+)\s+->\s+(open|closed)\s*$")
_RTSP_STATUS_RE = re.compile(r"^\s*(RTSP/\d\.\d\s+\d+\s+.*)$")
_MDNS_REC_RE = re.compile(
    r"^\s*(PTR|SRV|TXT|AAAA|A)\s+(\S+)\s+->\s+(\S+)(?:\s+port=(\d+))?"
)


def parse_mdns_records(lines: list[str], probe_text: str = "") -> dict:
    """Extract IPv4/IPv6 multicast membership and DNS-SD records."""
    ipv4_multicast = False
    ipv6_multicast = False
    services_seen = {svc: False for svc in TARGET_SERVICES}
    records: list[dict] = []

    all_lines = list(lines) + (probe_text.splitlines() if probe_text else [])
    for raw in all_lines:
        s = raw.strip()
        upper = s.upper()
        if "FB0000E0" in upper or "224.0.0.251" in s:
            ipv4_multicast = True
        if "FF02::FB" in upper or "FF0200000000000000000000000000FB" in upper:
            ipv6_multicast = True
        for svc in TARGET_SERVICES:
            if svc in s and ("no answer" not in s.lower()):
                if re.search(rf"\b(PTR|SRV|TXT|A|AAAA)\b.*{re.escape(svc)}", s) or \
                        re.search(rf"{re.escape(svc)}.*->\s*\d+\s+record", s) or \
                        s.startswith("CWH MDNS_RECORD ") and svc in s:
                    services_seen[svc] = True
        m = _MDNS_REC_RE.match(raw)
        if m:
            rtype, name, target, port = m.groups()
            records.append({
                "type": rtype,
                "name": name,
                "target": target,
                "port": int(port) if port else None,
            })

    return {
        "ipv4_multicast": ipv4_multicast,
        "ipv6_multicast": ipv6_multicast,
        "services_seen": services_seen,
        "records": records,
    }


def parse_listeners(lines: list[str]) -> dict:
    """Parse active TCP/UDP listeners from CWH SOCK_BEGIN..SOCK_END blocks."""
    tcp: list[dict] = []
    udp: list[dict] = []
    in_sock = False
    for raw in lines:
        s = raw.strip()
        if s == "CWH SOCK_BEGIN":
            in_sock = True
            continue
        if s == "CWH SOCK_END":
            in_sock = False
            continue
        if not in_sock:
            continue
        m = _SOCK_RE.match(s)
        if not m:
            continue
        proto, hex_port, state = m.groups()
        port = int(hex_port, 16)
        entry = {"proto": proto, "port": port, "state": state.upper()}
        if proto.startswith("tcp"):
            # 0A = TCP_LISTEN
            if state.upper() == "0A":
                tcp.append(entry)
        else:
            udp.append(entry)

    has_mdns_udp_5353 = any(e["port"] == MDNS_PORT for e in udp)
    has_airplay_tcp = any(
        AIRPLAY_PORT_RANGE[0] <= e["port"] <= AIRPLAY_PORT_RANGE[1]
        for e in tcp
    )
    return {
        "tcp": tcp,
        "udp": udp,
        "has_mdns_udp_5353": has_mdns_udp_5353,
        "has_airplay_tcp": has_airplay_tcp,
        "sock_block_present": any(l.strip() == "CWH SOCK_BEGIN" for l in lines),
    }


def parse_rtsp_evidence(probe_text: str = "") -> dict:
    """Parse host_probe.py output for TCP open ports and RTSP GET /info."""
    if not probe_text:
        return {
            "probed": False,
            "tcp_open_ports": [],
            "info_status": None,
            "responded": False,
            "reachability": None,
        }
    tcp_open: list[int] = []
    info_status: str | None = None
    reachability: str | None = None
    for raw in probe_text.splitlines():
        tm = _TCP_PROBE_RE.match(raw.strip())
        if tm and tm.group(2) == "open":
            tcp_open.append(int(tm.group(1)))
        rm = _RTSP_STATUS_RE.match(raw)
        if rm and info_status is None:
            info_status = rm.group(1).strip()
        if raw.startswith("RESULT "):
            try:
                reachability = json.loads(raw[len("RESULT "):]).get("reachability")
            except ValueError:
                pass
    return {
        "probed": True,
        "tcp_open_ports": sorted(set(tcp_open)),
        "info_status": info_status,
        "responded": bool(info_status),
        "reachability": reachability,
    }


def summarize_readiness(markers: list[str], probe_text: str = "") -> dict:
    """Produce a strict pass/absent/inconclusive readiness summary."""
    mdns = parse_mdns_records(markers, probe_text)
    listeners = parse_listeners(markers)
    rtsp = parse_rtsp_evidence(probe_text)

    capture_failed = any(
        "CWH CAPTURE_STATUS state=failed" in m for m in markers
    )
    capture_not_finished = any(
        "CWH CAPTURE_STATUS state=not-finished" in m for m in markers
    )
    guest_done = any(m.strip() == "CWH DONE" for m in markers)

    any_target_service = any(mdns["services_seen"].values())
    transport_alive = bool(listeners["has_airplay_tcp"] or rtsp["responded"])

    reasons: list[str] = []
    if any_target_service and transport_alive:
        verdict = "pass"
        reasons.append("target mDNS/DNS-SD service and AirPlay/RTSP transport observed")
    elif not markers and not probe_text:
        verdict = "inconclusive"
        reasons.append("no guest markers or host probe output provided")
    elif capture_failed or capture_not_finished:
        verdict = "inconclusive"
        reasons.append("guest capture failed or did not finish")
    elif not guest_done and not rtsp["probed"]:
        verdict = "inconclusive"
        reasons.append("guest harness did not reach CWH DONE and no host probe ran")
    elif rtsp["reachability"] == "udp-deaf" and not listeners["sock_block_present"]:
        verdict = "inconclusive"
        reasons.append("host probe was udp-deaf and guest listener dump is absent")
    elif not listeners["sock_block_present"] and not rtsp["probed"]:
        verdict = "inconclusive"
        reasons.append("no listener table or host probe evidence present")
    else:
        verdict = "absent"
        if not any_target_service:
            reasons.append("neither _carplay-ctrl._tcp nor _airplay._tcp observed")
        if not transport_alive:
            reasons.append("no AirPlay TCP listener or RTSP response observed")

    return {
        "verdict": verdict,
        "reasons": reasons,
        "mdns": mdns,
        "listeners": listeners,
        "rtsp": rtsp,
        "guest_done": guest_done,
        "vehicle_tested": False,
        "installable": False,
        "real_iphone": False,
    }


def _read_source(path_arg: str | None) -> str:
    if not path_arg:
        return ""
    if path_arg == "-":
        import sys
        return sys.stdin.read()
    return Path(path_arg).read_text(errors="replace")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--markers", help="path to guest-cwh.txt (or '-' for stdin)")
    ap.add_argument("--mdns", help="path to mDNS capture (or '-' for stdin)")
    ap.add_argument("--listeners", help="path to listener dump (or '-' for stdin)")
    ap.add_argument("--probe", help="path to RTSP probe output / probe.txt (or '-' for stdin)")
    ap.add_argument("--json", action="store_true", help="emit JSON summary")
    ap.add_argument(
        "--strict",
        action="store_true",
        help="exit non-zero when verdict is not 'pass' (including 'absent')",
    )
    args = ap.parse_args(argv)

    marker_parts: list[str] = []
    if args.markers:
        marker_parts.extend(_read_source(args.markers).splitlines())
    if args.mdns:
        marker_parts.extend(_read_source(args.mdns).splitlines())
    if args.listeners:
        listener_lines = _read_source(args.listeners).splitlines()
        has_block = any(l.strip() == "CWH SOCK_BEGIN" for l in listener_lines)
        if not has_block and listener_lines:
            marker_parts.append("CWH SOCK_BEGIN")
            marker_parts.extend(listener_lines)
            marker_parts.append("CWH SOCK_END")
        else:
            marker_parts.extend(listener_lines)
    probe = _read_source(args.probe) if args.probe else ""

    summary = summarize_readiness(marker_parts, probe)
    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"verdict: {summary['verdict']}")
        for reason in summary["reasons"]:
            print(f"  - {reason}")
        print(
            "scope: vehicle_tested=false installable=false real_iphone=false"
        )
    if args.strict and summary["verdict"] != "pass":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
