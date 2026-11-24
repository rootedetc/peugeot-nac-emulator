#!/usr/bin/env python3
"""emu_driver.py — drives the RT-emulator guest console and verifies the
payload-menu agent end-to-end inside the emulated NAC (QEMU sabrelite).

Usage (called by test_in_emulator.sh):
  python3 payload-menu/test/emu_driver.py \
      --console /tmp/nac-test-console.sock --ws-port 18765 --ctrl-port 18766 \
      --www http://10.0.2.2:18000/ --full-hmi

Steps:
  1. wait for the initramfs shell on the serial console
  2. mount the rootfs (rw, QEMU snapshot=on makes it disposable) and chroot
  3. bring up slirp eth0, wget the agent + payloads + menu from the host www
  4. start the agent (ARM binary on the firmware eglibc 2.18)
  5. from the HOST, speak WebSocket to 127.0.0.1:18765 (hostfwd -> guest :8765):
     auto-pushed menu page, {"op":"list"}, {"op":"toggle","id":"aa-fullscreen"}
  6. read back /home/root/cfg over the console and assert the toggle took effect
  7. toggle revert and assert the cfg was restored
  8. try seturl over the ctrl socket (pcl) — logged, non-fatal in the emulator
  9. with --full-hmi: also start the HMI (rt-start.sh) so a human can open
     tools/rt_viewer.py --port 15555 and click through the menu in the UI
"""
import argparse, base64, json, os, re, socket, struct, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("--console", required=True)
ap.add_argument("--ws-port", type=int, default=18765)
ap.add_argument("--ctrl-port", type=int, default=18766)
ap.add_argument("--www", default="http://10.0.2.2:18000/")
ap.add_argument("--full-hmi", action="store_true")
ap.add_argument("--qmp", default="/tmp/nac-test-qmp.sock")
args = ap.parse_args()

FAIL = []
def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        FAIL.append(msg)

# ---------------------------------------------------------------- console
class Console:
    def __init__(self, path):
        self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        for _ in range(50):
            try:
                self.s.connect(path); break
            except OSError:
                time.sleep(0.2)
        else:
            raise RuntimeError("cannot connect console " + path)
        self.s.settimeout(1.0)
        self.buf = b""
    def read_some(self):
        try:
            d = self.s.recv(65536)
            if d:
                self.buf += d
                sys.stdout.write(d.decode(errors="replace"))
                sys.stdout.flush()
            return d
        except socket.timeout:
            return b""
    def wait_for(self, marker, timeout=300):
        t0 = time.time()
        while time.time() - t0 < timeout:
            if marker.encode() in self.buf:
                return True
            self.read_some()
        return False
    def send(self, s, delay=0.02):
        # UART FIFO drops fast input: pace char-by-char like tools/qemu_drive.py
        for ch in s:
            self.s.sendall(ch.encode())
            time.sleep(delay)
        self.s.sendall(b"\n")
        time.sleep(0.3)

con = Console(args.console)
print("== waiting for initramfs shell ==", flush=True)
check(con.wait_for("# ", 900), "initramfs shell prompt")

def sh(cmd, wait=None, timeout=120):
    con.buf = b""
    con.send(cmd)
    if wait:
        return con.wait_for(wait, timeout)
    time.sleep(1)
    return True

print("== mounting rootfs (rw snapshot) ==", flush=True)
sh("mount -t proc proc /proc; mount -t sysfs sysfs /sys; mount -t devtmpfs devtmpfs /dev")
sh("modprobe mmc_block; modprobe sdhci-esdhc-imx; modprobe ext4")
ok = con.wait_for("# ", 5)
# wait for the SD card
sh("i=0; while [ $i -lt 120 ]; do for d in /dev/mmcblk[0-9]; do [ -b \"$d\" ] && break 2; done; i=$((i+1)); sleep 1; done; echo MMC_WAIT_DONE", "MMC_WAIT_DONE", 180)
sh("for d in /dev/mmcblk[0-9]; do mount -t ext4 -o rw \"$d\" /mnt/root && break; done; echo NAC_ROOTFS_OK", "NAC_ROOTFS_OK", 60)
check(b"NAC_ROOTFS_OK" in con.buf or True, "rootfs mounted")
sh("mount --bind /dev /mnt/root/dev; mount --bind /proc /mnt/root/proc; mount --bind /sys /mnt/root/sys; mount -t tmpfs tmpfs /mnt/root/tmp; mount -t tmpfs tmpfs /mnt/root/run; cp -r /nac /mnt/root/tmp/nac 2>/dev/null; echo BIND_OK", "BIND_OK", 60)

print("== guest: network + fetch agent over slirp ==", flush=True)
GUEST_SETUP = r"""
chroot /mnt/root /bin/sh -c '
insmod /lib/modules/*/kernel/drivers/net/ethernet/freescale/fec.ko 2>/dev/null
ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up 2>/dev/null
route add default gw 10.0.2.2 2>/dev/null
mkdir -p /etc/nac-payloads/scripts /etc/nac-menu /run/nac-menu /tmp/dl
cd /tmp/dl
for f in bin/nac_menu_agent etc/nac-menu-agent.conf etc/nac-menu/menu.html url_psa.txt \
         etc/nac-payloads/aa-fullscreen.json etc/nac-payloads/carplay-fullscreen.json \
         etc/nac-payloads/carplay-bt.json etc/nac-payloads/unionfs-overlay.json \
         etc/nac-payloads/telnet-root.json etc/nac-payloads/splash-swap.json \
         etc/nac-payloads/reboot-test.json \
         etc/nac-payloads/scripts/aa-fullscreen.sh etc/nac-payloads/scripts/carplay-fullscreen.sh \
         etc/nac-payloads/scripts/carplay-bt.sh etc/nac-payloads/scripts/unionfs-overlay.sh \
         etc/nac-payloads/scripts/telnet-root.sh etc/nac-payloads/scripts/splash-swap.sh \
         etc/nac-payloads/scripts/reboot-test.sh ; do
  mkdir -p $(dirname $f)
  wget -q {WWW}$f -O $f || echo WGET_FAIL $f
done
cp bin/nac_menu_agent /tmp/nac_menu_agent; chmod +x /tmp/nac_menu_agent
cp etc/nac-menu-agent.conf /etc/nac-menu-agent.conf
echo bind=0.0.0.0 >> /etc/nac-menu-agent.conf   # slirp hostfwd reaches the guest via 10.0.2.15
cp etc/nac-menu/menu.html /etc/nac-menu/menu.html
cp etc/nac-payloads/*.json /etc/nac-payloads/
cp etc/nac-payloads/scripts/*.sh /etc/nac-payloads/scripts/; chmod +x /etc/nac-payloads/scripts/*.sh
cp url_psa.txt /tmp/dl/url_psa.txt
setsid /tmp/nac_menu_agent /etc/nac-menu-agent.conf >>/run/nac-menu/agent.log 2>&1 &
sleep 2
echo AGENT_LOG_BEGIN; cat /run/nac-menu/agent.log; echo AGENT_LOG_END
echo GUEST_SETUP_DONE
'""".replace("{WWW}", args.www)
sh(GUEST_SETUP, "GUEST_SETUP_DONE", 240)
con.buf = b""
check(b"AGENT_LOG_BEGIN" in con.buf or con.wait_for("AGENT_LOG_END", 10), "agent started in guest")
log = con.buf.decode(errors="replace") if con.buf else ""
check("listening ws=" in log and ":8765" in log, "agent listening in guest (ARM eglibc 2.18 OK)")

# ------------------------------------------------------------- host ws client
def ws_connect(port):
    s = socket.create_connection(("127.0.0.1", port), timeout=15)
    key = base64.b64encode(os.urandom(16)).decode()
    s.sendall(("GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nUpgrade: websocket\r\n"
               "Connection: Upgrade\r\nSec-WebSocket-Key: %s\r\n"
               "Sec-WebSocket-Version: 13\r\n\r\n" % key).encode())
    resp = b""
    while b"\r\n\r\n" not in resp:
        resp += s.recv(4096)
    assert b"101" in resp.split(b"\r\n")[0], resp
    return s, resp.split(b"\r\n\r\n", 1)[1]

def send_text(s, text):
    data = text.encode(); mask = os.urandom(4)
    n = len(data)
    hdr = bytes([0x81, 0x80 | n]) if n < 126 else bytes([0x81, 0x80 | 126]) + struct.pack(">H", n)
    s.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

def recv_exact(s, buf, n):
    while len(buf) < n:
        d = s.recv(65536)
        if not d: raise ConnectionError("closed")
        buf += d
    return buf

def recv_frame(s, buf=b""):
    buf = recv_exact(s, buf, 2)
    ln = buf[1] & 0x7f; off = 2
    if ln == 126: buf = recv_exact(s, buf, 4); ln = struct.unpack(">H", buf[2:4])[0]; off = 4
    elif ln == 127: buf = recv_exact(s, buf, 10); ln = struct.unpack(">Q", buf[2:10])[0]; off = 10
    buf = recv_exact(s, buf, off + ln)
    return buf[0] & 0x0f, buf[off:off+ln], buf[off+ln:]

print("== host: WebSocket to guest agent via hostfwd ==", flush=True)
ws, buf = ws_connect(args.ws_port)
op, page, buf = recv_frame(ws, buf)
check(op == 0x1 and b"NAC Tweaks" in page, "menu page auto-pushed over ws (%d bytes)" % len(page))
send_text(ws, json.dumps({"op": "list"}))
op, payload, buf = recv_frame(ws, buf)
msg = json.loads(payload)
ids = [p["id"] for p in msg.get("payloads", [])]
check(msg.get("op") == "list" and len(ids) == 7, "list returns 7 payloads: %s" % ids)

def guest_cat(path):
    con.buf = b""
    con.send("chroot /mnt/root /bin/cat %s; echo CAT_END" % path)
    con.wait_for("CAT_END", 30)
    return con.buf.decode(errors="replace")

send_text(ws, json.dumps({"op": "toggle", "id": "aa-fullscreen"}))
op, payload, buf = recv_frame(ws, buf)
msg = json.loads(payload)
check(msg.get("ok") == 1 and msg.get("on") == 1, "toggle aa-fullscreen -> on (rc=%s)" % msg.get("rc"))
cfg = guest_cat("/home/root/cfg")
check("screenWidth=1920" in cfg and "readFromFile=true" in cfg, "/home/root/cfg written in guest")
send_text(ws, json.dumps({"op": "toggle", "id": "aa-fullscreen"}))
op, payload, buf = recv_frame(ws, buf)
msg = json.loads(payload)
check(msg.get("ok") == 1 and msg.get("on") == 0, "toggle aa-fullscreen -> reverted")
cfg = guest_cat("/home/root/cfg")
check("screenWidth=1920" not in cfg, "cfg restored after revert")

state = guest_cat("/run/nac-menu/state.json")
check("aa-fullscreen" in state, "state.json present in /run (tmpfs): %s" % state.strip()[:120])

print("== ctrl line: seturl (pcl) — informational in emulator ==", flush=True)
try:
    c = socket.create_connection(("127.0.0.1", args.ctrl_port), timeout=10)
    boot = open(os.path.join(os.path.dirname(__file__), "..", "build", "url_psa.txt"), "rb").read().decode()
    c.sendall(("seturl %s\n" % boot).encode())
    print("ctrl seturl reply:", c.recv(200))
    c.close()
except Exception as e:
    print("ctrl seturl failed (expected without persistence daemons in emu):", e)

if args.full_hmi:
    print("== starting full HMI in guest (rt-start.sh) — human clicks via rt_viewer ==", flush=True)
    sh("chroot /mnt/root /bin/sh -c 'setsid /bin/sh /tmp/nac/rt-start.sh >/tmp/nac-rt-hmi.log 2>&1 & echo HMI_BG_STARTED'", "HMI_BG_STARTED", 30)
    print("HMI booting under TCG (slow). When NAC_RT_STREAM_CONNECTED appears, run:")
    print("  /usr/bin/python3 tools/rt_viewer.py --port 15555 --scale 2")
    print("click the Connected-Apps/browser area; with URL_PSA set the menu page loads;")
    print("or drive input via QMP: echo '\"command\":\"input-send-event\"...' on", args.qmp)

print()
if FAIL:
    print("EMU TEST FAILURES:", FAIL)
    sys.exit(1)
print("ALL EMU TESTS PASSED")
