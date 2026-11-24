#!/usr/bin/env python3
"""Listen on a TCP port, save the first N NACF frames from the guest as PPM files,
print pixel stats so we can tell black/empty frames from real UI content.
usage: python3 tools/dump_frame.py [port] [count] [outprefix]
"""
import socket, struct, sys

port = int(sys.argv[1]) if len(sys.argv) > 1 else 5556
count = int(sys.argv[2]) if len(sys.argv) > 2 else 5
prefix = sys.argv[3] if len(sys.argv) > 3 else "/tmp/frame"

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", port))
srv.listen(1)
print("listening on", port, flush=True)
conn, addr = srv.accept()
print("guest connected:", addr, flush=True)
buf = b""
saved = 0
while saved < count:
    d = conn.recv(1 << 20)
    if not d:
        print("guest disconnected", flush=True)
        break
    buf += d
    while len(buf) >= 20 and buf[:4] == b"NACF":
        seq, w, h, ln = struct.unpack("<IIII", buf[4:20])
        if len(buf) < 20 + ln:
            break
        payload = buf[20:20 + ln]
        buf = buf[20 + ln:]
        saved += 1
        path = f"{prefix}{saved}.ppm"
        with open(path, "wb") as f:
            f.write(b"P6\n%d %d\n255\n" % (w, h) + payload)
        px = payload
        mn, mx = min(px), max(px)
        mean = sum(px[::997]) / max(1, len(px[::997]))
        print(f"frame {seq}: {w}x{h} -> {path}  min={mn} max={mx} mean~{mean:.1f}", flush=True)
print("done, saved", saved, flush=True)
