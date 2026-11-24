#!/usr/bin/env python3
"""Multi-connection NACF listener: accepts several guest connections on one port
(e.g. HMI + qt-render-probe both streaming to NAC_RT_PORT), saves PPMs per
connection and prints pixel stats so black frames are obvious.

usage: python3 tools/dump_multi.py [port] [max_frames_total] [outprefix] [max_seconds]
"""
import socket, struct, sys, threading, time, os

port = int(sys.argv[1]) if len(sys.argv) > 1 else 5557
max_frames = int(sys.argv[2]) if len(sys.argv) > 2 else 400
prefix = sys.argv[3] if len(sys.argv) > 3 else "/tmp/rt"
max_seconds = int(sys.argv[4]) if len(sys.argv) > 4 else 1200

srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", port))
srv.listen(8)
srv.settimeout(5)
print("listening on", port, "prefix", prefix, flush=True)

lock = threading.Lock()
total = 0
t0 = time.time()
conn_id = 0
stop = False

def stats(payload):
    mn, mx = min(payload), max(payload)
    s = sum(payload[::997])
    n = max(1, len(payload[::997]))
    # count distinct-ish: sample every 4096th byte into a set
    uniq = len(set(payload[::4096]))
    return mn, mx, s / n, uniq

def handle(conn, addr, cid):
    global total
    print(f"[c{cid}] connected from {addr}", flush=True)
    buf = b""
    saved = 0
    try:
        while total < max_frames and time.time() - t0 < max_seconds:
            try:
                d = conn.recv(1 << 20)
            except socket.timeout:
                continue
            if not d:
                break
            buf += d
            while len(buf) >= 20 and buf[:4] == b"NACF":
                seq, w, h, ln = struct.unpack("<IIII", buf[4:20])
                if len(buf) < 20 + ln:
                    break
                payload = buf[20:20 + ln]
                buf = buf[20 + ln:]
                with lock:
                    total += 1
                saved += 1
                path = f"{prefix}_c{cid}_f{seq}.ppm"
                with open(path, "wb") as f:
                    f.write(b"P6\n%d %d\n255\n" % (w, h) + payload)
                mn, mx, mean, uniq = stats(payload)
                print(f"[c{cid}] frame {seq}: {w}x{h} -> {path} min={mn} max={mx} mean~{mean:.1f} uniq~{uniq}", flush=True)
    except OSError as e:
        print(f"[c{cid}] error {e}", flush=True)
    finally:
        print(f"[c{cid}] done, saved {saved}", flush=True)
        conn.close()

while total < max_frames and time.time() - t0 < max_seconds:
    try:
        conn, addr = srv.accept()
    except socket.timeout:
        continue
    conn.settimeout(10)
    conn_id += 1
    threading.Thread(target=handle, args=(conn, addr, conn_id), daemon=True).start()

print("total frames:", total, flush=True)
