#!/usr/bin/env python3
"""host_probe.py — host-side probe for the NAC wireless-CarPlay harness.

Runs on the host while the stock-systemd lane (rt-stock-full.cpio.gz, QEMU
slirp user network) has the guest at 10.0.2.15 with mdnsd + oip-pi-dipo started
by tools/carplay-wireless-harness/guest-setup.sh.

What it does (read-only against the guest):
  1. unicast DNS-SD PTR browse on <guest>:5353 for
     _carplay-ctrl._tcp / _airplay._tcp / _raop._tcp / _mfi-config._tcp
     (multicast does not cross slirp; Apple mDNSResponder answers unicast QU
     queries on 5353, which the NAC ships as /usr/sbin/mdnsd);
  2. resolves each advertised instance with an SRV query, then the SRV target
     with an A query, and reports the advertised port;
  3. TCP-connects to the advertised ports and to the AirPlay default 7000, and
     sends RTSP `GET /info` to whichever AirPlay port answers, printing the raw
     status line and the response headers.

What a green result proves: the shipped libNmeCarPlay Bonjour advertisement and
AirPlay control endpoint are reachable over the emulated Ethernet — the *code
path* for wireless CarPlay is alive in the guest.
What it can NEVER prove: MFi/iAP2 authentication, H.264/audio streaming,
pairing with a real iPhone, any radio behaviour (the emulator has no SDIO/Wi-Fi
model). No "wireless CarPlay works" claim follows from this probe.

So a "no answer" from the default slirp guest address is NOT evidence that the
shipped stack did not advertise: slirp forwards TCP ports only, and 5353 is
UDP (hostfwd=udp: is rejected by qemu-system-arm's slirp). The authoritative
readout of the guest is therefore guest-side (guest-setup.sh's mdns-membership
and tcpdump dumps); host_probe is the optional extra hop.

Usage: host_probe.py [--guest 10.0.2.15] [--mdns-port 5353]
                     [--airplay-port 7000] [--attempts 1]
Exit code 0 = at least one CarPlay/AirPlay service answered; 1 = nothing.
Exit code 3 = the probe target is unreachable/deaf, so nothing can be claimed
either way (distinguish this from 1 "answered but empty").
"""
import argparse
import json
import socket
import struct
import sys
import time

SERVICES = ("_carplay-ctrl._tcp.local.", "_airplay._tcp.local.",
            "_raop._tcp.local.", "_mfi-config._tcp.local.")


def reachability(guest, ports):
    """Classify the target before trusting a "no answer".

    Returns one of:
      udp-deaf  every UDP 5353 query timed out AND no port answered -> the probe
                path itself is dead (slirp): no mDNS claim is possible.
      answered  something on the guest replied (UDP or a listening TCP port).
      refused   UDP timed out but a TCP port explicitly refused -> host is up,
                stack is not listening on 5353/airplay.
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2.0)
    heard = False
    try:
        sock.sendto(build_query("_services._dns-sd._udp.local.", 12), (guest, 5353))
        sock.recvfrom(4096)
        heard = True
    except OSError:
        heard = False
    finally:
        sock.close()
    if heard:
        return "answered"
    refused = False
    for port in ports:
        try:
            s = socket.create_connection((guest, port), timeout=2.0)
            s.close()
            return "answered"
        except ConnectionRefusedError:
            refused = True
        except OSError:
            pass
    return "refused" if refused else "udp-deaf"


def encode_name(name):
    out = b""
    for label in name.rstrip(".").split("."):
        out += bytes([len(label)]) + label.encode()
    return out + b"\x00"


def build_query(qname, qtype=12):
    header = struct.pack(">HHHHHH", 0, 0x0000, 1, 0, 0, 0)  # id=0, QU bit set below
    return header + encode_name(qname) + struct.pack(">HH", qtype, 0x8001)


def parse_name(buf, off):
    labels = []
    jumped = False
    end = off
    while True:
        ln = buf[off]
        if ln == 0:
            off += 1
            if not jumped:
                end = off
            break
        if ln & 0xC0 == 0xC0:
            ptr = struct.unpack(">H", buf[off:off + 2])[0] & 0x3FFF
            if not jumped:
                end = off + 2
            off = ptr
            jumped = True
            continue
        labels.append(buf[off + 1:off + 1 + ln].decode("utf-8", "replace"))
        off += 1 + ln
    return ".".join(labels) + ".", end


def parse_response(buf):
    _, flags, qd, an, ns, ar = struct.unpack(">HHHHHH", buf[:12])
    off = 12
    for _ in range(qd):
        _, off = parse_name(buf, off)
        off += 4
    records = []
    for _ in range(an + ns + ar):
        name, off = parse_name(buf, off)
        rtype, rclass, ttl, rdlen = struct.unpack(">HHIH", buf[off:off + 10])
        off += 10
        rdata = buf[off:off + rdlen]
        if rtype == 12:  # PTR
            target, _ = parse_name(buf, off)
            records.append((name, "PTR", target, None))
        elif rtype == 33:  # SRV
            prio, weight, port = struct.unpack(">HHH", rdata[:6])
            target, _ = parse_name(buf, off + 6)
            records.append((name, "SRV", target, port))
        elif rtype == 16:  # TXT
            records.append((name, "TXT", rdata.hex(), None))
        elif rtype == 1:  # A
            records.append((name, "A", socket.inet_ntoa(rdata), None))
        off += rdlen
    return flags, records


def mdns_query(guest, port, qname, qtype=12, timeout=3.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        s.sendto(build_query(qname, qtype), (guest, port))
        buf, _ = s.recvfrom(4096)
        return parse_response(buf)
    except socket.timeout:
        return None, []
    finally:
        s.close()


def tcp_probe(guest, port, timeout=2.0):
    try:
        s = socket.create_connection((guest, port), timeout=timeout)
        s.close()
        return True
    except OSError:
        return False


def rtsp_info(guest, port, timeout=4.0):
    try:
        s = socket.create_connection((guest, port), timeout=timeout)
        s.settimeout(timeout)
        s.sendall(b"GET /info RTSP/1.0\r\nCSeq: 1\r\n"
                  b"User-Agent: carplay-harness-probe\r\n\r\n")
        data = b""
        try:
            while len(data) < 4096:
                chunk = s.recv(1024)
                if not chunk:
                    break
                data += chunk
                if b"\r\n\r\n" in data:
                    break
        finally:
            s.close()
        if not data:
            return "(empty)"
        return data.decode("utf-8", "replace").strip()
    except OSError as e:
        return f"(error: {e})"


def probe_once(guest, mdns_port, airplay_port):
    """One full pass. Returns (found_any, advertised_ports, lines)."""
    lines = []
    found = False
    ports = set()
    for svc in SERVICES:
        _, recs = mdns_query(guest, mdns_port, svc)
        if recs:
            found = True
            lines.append(f"[mDNS] {svc} -> {len(recs)} record(s) via {guest}:{mdns_port}")
            for name, rtype, val, port in recs[:8]:
                extra = f" port={port}" if port else ""
                lines.append(f"    {rtype} {name} -> {val}{extra}")
                if port:
                    ports.add(port)
            # Resolve instances that the PTR answer did not expand.
            instances = [val for name, rtype, val, _ in recs if rtype == "PTR"]
            for inst in instances[:4]:
                _, srecs = mdns_query(guest, mdns_port, inst, qtype=33)
                for name, rtype, val, port in srecs[:4]:
                    if rtype == "SRV":
                        lines.append(f"    SRV(resolved) {name} -> {val} port={port}")
                        if port:
                            ports.add(port)
        else:
            lines.append(f"[mDNS] {svc} -> no answer (timeout or refused)")

    for port in sorted(ports | {airplay_port}):
        ok = tcp_probe(guest, port)
        lines.append(f"[TCP] {guest}:{port} -> {'open' if ok else 'closed'}")
        if ok:
            found = True
            # 5353 is UDP-only in practice; only RTSP ports get /info.
            if port != mdns_port:
                body = rtsp_info(guest, port)
                lines.append(f"[RTSP] {guest}:{port} GET /info ->")
                for row in body.splitlines()[:12]:
                    lines.append(f"    {row}")
    ok = tcp_probe(guest, mdns_port)
    lines.append(f"[TCP] {guest}:{mdns_port} -> {'open' if ok else 'closed'}")
    return found, sorted(ports), lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--guest", default="10.0.2.15")
    ap.add_argument("--mdns-port", type=int, default=5353)
    ap.add_argument("--airplay-port", type=int, default=7000)
    ap.add_argument("--attempts", type=int, default=1,
                    help="full probe passes (2 s apart) before giving up")
    ap.add_argument("--interval", type=float, default=2.0)
    args = ap.parse_args()

    found = False
    ports = []
    for attempt in range(1, max(1, args.attempts) + 1):
        found, ports, lines = probe_once(args.guest, args.mdns_port, args.airplay_port)
        print(f"--- attempt {attempt}/{args.attempts} guest={args.guest} ---")
        for line in lines:
            print(line)
        if found:
            break
        if attempt < args.attempts:
            time.sleep(args.interval)

    verdict = ("CarPlay/AirPlay endpoints reachable (code path alive; "
               "NOT a real-iPhone claim)" if found else
               "no CarPlay/AirPlay advertisement reachable")
    reach = reachability(args.guest, sorted(set(ports) | {args.airplay_port}))
    if not found and reach == "udp-deaf":
        print("NOTE: the guest never answered on UDP 5353 and no TCP port "
              "answered either -> this is a probe-path limit (slirp forwards "
              "TCP only; udp hostfwd is rejected), NOT a statement about the "
              "shipped stack. Read the guest-side dumps in guest-cwh.txt.")
        print("VERDICT: inconclusive from the host (udp-deaf); no claim")
        print("RESULT " + json.dumps({"found": found, "ports": ports,
                                      "guest": args.guest, "reachability": reach,
                                      "claim": "none"}))
        return 3
    print("VERDICT:", verdict)
    print("RESULT " + json.dumps({"found": found, "ports": ports,
                                  "guest": args.guest, "reachability": reach,
                                  "claim": "code-path-only" if found else "none"}))
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
