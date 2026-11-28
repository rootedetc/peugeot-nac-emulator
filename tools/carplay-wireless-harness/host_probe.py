#!/usr/bin/env python3
"""host_probe.py — host-side probe for the NAC wireless-CarPlay harness.

GATED TOOL: no QEMU run happens here. This script is meant to run on the host
while a gated QEMU stock-lane boot (slirp user network) has the guest at
10.0.2.15 (see emulator-rt/guest/stock-overlay/net.sh) with mdnsd and
oip-pi-dipo unmasked/started by the carplay-wireless overlay.

What it does (all read-only against the guest):
  1. unicast DNS-SD query to 10.0.2.15:5353 for PTR records of
     _carplay-ctrl._tcp.local. and _airplay._tcp.local. (unicast mDNS on
     port 5353 is answered by Apple mDNSResponder, which the NAC ships as
     /usr/sbin/mdnsd; multicast over slirp is not reliable, so we use the
     unicast fallback), then resolves the advertised SRV/TXT/A;
  2. TCP connect probes for the AirPlay/CEDC ports (default 7000 + the
     port from SRV);
  3. an RTSP `GET /info` probe against the AirPlay receiver (what a phone
     does first), reporting the response status line only.

What this proves when it succeeds: the shipped libNmeCarPlay Bonjour
advertisement (_carplay-ctrl._tcp / _airplay._tcp) and the AirPlay control
endpoint are reachable over the emulated Ethernet — i.e. the *code path*
for wireless CarPlay is alive in the guest.

What it can NEVER prove: MFi/iAP2 authentication, H.264 screen streaming,
pairing with a real iPhone, or any radio behaviour (the emulator has no
SDIO/Wi-Fi model — board-headless.dtb disables the usdhc slots). No claim of
"wireless CarPlay works" follows from this probe.

Usage: host_probe.py [--guest 10.0.2.15] [--port 5353] [--airplay-port 7000]
Exit code 0 = at least one CarPlay/AirPlay service answered; 1 = nothing.
"""
import argparse
import socket
import struct
import sys

SERVICES = ("_carplay-ctrl._tcp.local.", "_airplay._tcp.local.",
            "_raop._tcp.local.", "_mfi-config._tcp.local.")


def encode_name(name):
    out = b""
    for label in name.rstrip(".").split("."):
        out += bytes([len(label)]) + label.encode()
    return out + b"\x00"


def build_query(qname, qtype=12):  # PTR
    header = struct.pack(">HHHHHH", 0, 0x0000, 1, 0, 0, 0)  # id=0, flags=0 (QU unicast ok)
    return header + encode_name(qname) + struct.pack(">HH", qtype, 0x8001)  # class IN, QU bit set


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
            records.append((name, "PTR", target))
        elif rtype == 33:  # SRV
            prio, weight, port = struct.unpack(">HHH", rdata[:6])
            target, _ = parse_name(buf, off + 6)
            records.append((name, "SRV", f"{target} port={port}"))
        elif rtype == 16:  # TXT
            records.append((name, "TXT", rdata.hex()))
        elif rtype == 1:  # A
            records.append((name, "A", socket.inet_ntoa(rdata)))
        off += rdlen
    return flags, records


def mdns_query(guest, port, qname, timeout=2.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    try:
        s.sendto(build_query(qname), (guest, port))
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


def rtsp_info(guest, port, timeout=3.0):
    try:
        s = socket.create_connection((guest, port), timeout=timeout)
        s.settimeout(timeout)
        s.sendall(b"GET /info RTSP/1.0\r\nCSeq: 1\r\nUser-Agent: carplay-harness-probe\r\n\r\n")
        data = s.recv(256)
        s.close()
        return data.split(b"\r\n")[0].decode("utf-8", "replace") if data else "(empty)"
    except OSError as e:
        return f"(error: {e})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--guest", default="10.0.2.15")
    ap.add_argument("--mdns-port", type=int, default=5353)
    ap.add_argument("--airplay-port", type=int, default=7000)
    args = ap.parse_args()

    found_any = False
    for svc in SERVICES:
        flags, recs = mdns_query(args.guest, args.mdns_port, svc)
        if recs:
            found_any = True
            print(f"[mDNS] {svc} -> {len(recs)} record(s) via {args.guest}:{args.mdns_port}")
            for name, rtype, val in recs[:8]:
                print(f"    {rtype} {name} -> {val}")
        else:
            print(f"[mDNS] {svc} -> no answer (timeout or refused)")

    for port in (args.airplay_port, args.mdns_port):
        ok = tcp_probe(args.guest, port)
        print(f"[TCP] {args.guest}:{port} -> {'open' if ok else 'closed'}")
        if port == args.airplay_port and ok:
            print(f"[RTSP] GET /info -> {rtsp_info(args.guest, port)}")
            found_any = True

    print("VERDICT:", "CarPlay/AirPlay endpoints reachable (code path alive; NOT a real-iPhone claim)"
          if found_any else "no CarPlay/AirPlay advertisement reachable")
    return 0 if found_any else 1


if __name__ == "__main__":
    sys.exit(main())
