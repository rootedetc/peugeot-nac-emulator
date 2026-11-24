#!/usr/bin/env python3
"""RT plumbing test v2: console socket + QMP + usb-tablet(bus3) + FEC ethernet (slirp).
Verifies in guest: fec up, 10.0.2.15, TCP roundtrip to host 10.0.2.2:5555, /dev/input/event*, QMP input-send-event.
Keeps QEMU alive at the end so rt_viewer.py can attach.
"""
import subprocess, socket, json, os, time, threading
from pathlib import Path

BASE = str(Path(__file__).resolve().parents[1] / "firmware/w4-44.07.33.32/emulator")
IMG = os.path.join(BASE, "images")
SOCK_CONSOLE = "/tmp/nac-console.sock"
SOCK_QMP = "/tmp/nac-qmp.sock"
TCP_PORT = 5555
for s in (SOCK_CONSOLE, SOCK_QMP):
    try: os.unlink(s)
    except FileNotFoundError: pass

cmd = [
    "qemu-system-arm", "-M", "sabrelite", "-accel", "tcg,thread=multi", "-smp", "1", "-m", "1G",
    "-device", "loader,addr=0x02098000,data=0x349,data-len=4",
    "-display", "none", "-monitor", "none",
    "-nic", "user,model=imx.enet",
    "-qmp", f"unix:{SOCK_QMP},server=on,wait=off",
    "-chardev", f"socket,id=console,path={SOCK_CONSOLE},server=on,wait=off",
    "-serial", "chardev:console",
    "-device", "usb-tablet,bus=usb-bus.3",
    "-kernel", os.path.join(IMG, "zImage"),
    "-dtb", os.path.join(IMG, "board-rt.dtb"),
    "-initrd", os.path.join(IMG, "earlyaudio-dynamic-emmc.cpio"),
    "-append", "console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog root=/dev/mmcblk3 rootwait init=/bin/sh",
    "-drive", f"file={IMG}/rootfs-sd.img,if=none,id=nacroot,format=raw,snapshot=on",
    "-device", "sd-card,drive=nacroot,bus=sd-bus",
]
p = subprocess.Popen(cmd, cwd=BASE)
print("QEMU pid", p.pid, flush=True)

# host TCP listener on 5555 (host = 10.0.2.2 from guest)
tcp_log = []
def tcp_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", TCP_PORT)); srv.listen(4); srv.settimeout(600)
    try:
        while True:
            c, a = srv.accept()
            tcp_log.append(f"conn from {a}")
            try:
                c.settimeout(5); d = c.recv(1024)
                tcp_log.append(f"recv {d!r}")
                c.sendall(b"PONG")
            except Exception as e:
                tcp_log.append(f"err {e}")
            c.close()
    except socket.timeout:
        pass
threading.Thread(target=tcp_server, daemon=True).start()

time.sleep(2)
con = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); con.connect(SOCK_CONSOLE)
con.settimeout(1)
cbuf = b""
def drain():
    global cbuf
    try:
        while True:
            d = con.recv(65536)
            if not d: break
            cbuf += d
    except socket.timeout:
        pass
def send(s, delay=0.04):
    for ch in s:
        con.sendall(ch.encode()); time.sleep(delay)
    time.sleep(0.3)
def wait_for(marker, timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        drain(); time.sleep(1)
        if marker.encode() in cbuf: return True
    return False

print("waiting for shell...", flush=True)
wait_for("# ", timeout=300)
drain()
M = "/lib/modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/kernel"
cmds = [
    "echo ===RT-PLUMB===\n",
    f"insmod {M}/drivers/net/ethernet/freescale/fec.ko && echo FEC_OK\n",
    "ip link set eth0 up && ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up && route add default gw 10.0.2.2 && echo NET_OK\n",
    "ip addr show eth0 | head -4\n",
    "echo PING | nc -w3 10.0.2.2 5555; echo NC_EXIT=$?\n",
    f"insmod {M}/drivers/usb/class/cdc-acm.ko && echo CDC_OK\n",
    f"insmod {M}/drivers/hid/hid.ko && insmod {M}/drivers/hid/usbhid/usbhid.ko && insmod {M}/drivers/input/evdev.ko && insmod {M}/drivers/input/mousedev.ko && echo HID_OK\n",
    "ls /dev/input/ 2>/dev/null\n",
    "echo ===RT-DONE===\n",
]
for c in cmds:
    send(c); time.sleep(4); drain()

# QMP input-send-event test
q = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); q.connect(SOCK_QMP)
qf = q.makefile("rwb"); qf.readline()
def qmpexec(o):
    qf.write((json.dumps(o)+"\n").encode()); qf.flush()
    while True:
        d = json.loads(qf.readline())
        if "return" in d or "error" in d: return d
qmpexec({"execute": "qmp_capabilities"})
r = qmpexec({"execute": "input-send-event", "arguments": {"events": [
    {"type": "abs", "data": {"axis": "x", "value": 400}},
    {"type": "abs", "data": {"axis": "y", "value": 240}},
    {"type": "btn", "data": {"down": True, "button": "left"}},
]}})
print("QMP input-send-event:", r, flush=True)
send("for f in /dev/input/event*; do echo ==$f; timeout 2 head -c 16 $f | od -An -tx1; done\n")
time.sleep(5); drain()

out = cbuf.decode(errors="replace")
i = out.find("===RT-PLUMB===")
print("---- guest transcript ----")
print(out[i:i+3000] if i >= 0 else out[-3000:])
print("---- tcp log ----"); print("\n".join(tcp_log))
print("RESULT fec:", "FEC_OK" in out, "| net:", "NET_OK" in out, "| hid:", "HID_OK" in out,
      "| inputdir:", "/dev/input" in out, "| qmp:", "return" in json.dumps(r), flush=True)
print("QEMU still running (pid %d). Viewer: /usr/bin/python3 tools/rt_viewer.py --port %d" % (p.pid, TCP_PORT), flush=True)
try:
    p.wait()
except KeyboardInterrupt:
    p.kill()
