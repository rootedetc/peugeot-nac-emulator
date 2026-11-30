#!/usr/bin/env python3
"""Drive /tmp/nac-b8diag: wait for NAC_MASTER_START_FAILED in the console,
then dump the stalled master's log/state through the extra.cmd mailbox."""
import os, re, subprocess, sys, time

RUN = "/tmp/nac-b8diag"
CON = os.path.join(RUN, "console.log")
EXTRA = os.path.join(RUN, "extra.cmd")

def wait_for(pattern, timeout):
    t0 = time.monotonic()
    seen = 0
    while time.monotonic() - t0 < timeout:
        try:
            data = open(CON, "rb").read().decode("utf-8", "replace")
        except FileNotFoundError:
            time.sleep(5); continue
        if re.search(pattern, data):
            return True
        time.sleep(5)
    return False

def send(line):
    with open(EXTRA, "w") as f:
        f.write(line + "\n")
    print("sent:", line[:80], flush=True)

ok = wait_for(r"NAC_MASTER_START_FAILED", 3000)
print("master_failed_seen:", ok, flush=True)
if not ok:
    ok2 = wait_for(r"NAC_RT_COMBINED_CAROUSEL_READY", 600)
    print("carousel_ready_fallback:", ok2, flush=True)

time.sleep(10)
send("echo B8DUMP_BEGIN; ls -la /tmp/nac-hmi-master.log /tmp/nac-master-stderr.attempt*.log 2>&1")
time.sleep(15)
send("tail -n 120 /tmp/nac-hmi-master.log 2>&1; echo B8DUMP_LOG1_END")
time.sleep(20)
send("cat /tmp/nac-master-stderr.attempt1.log 2>&1 | tail -n 80; echo B8DUMP_ATT1_END")
time.sleep(20)
send("p=$(/bin/busybox pidof UIFwkMasterProcess 2>/dev/null); echo B8PID=$p; head -6 /proc/$p/status 2>/dev/null; for t in /proc/$p/task/*; do echo TASK=$(basename $t) wchan=$(cat $t/wchan 2>/dev/null); done 2>/dev/null | head -40; echo B8DUMP_PROC_END")
time.sleep(20)
send("dbus-send --system --print-reply --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.ListNames 2>&1 | grep -a string | head -40; echo B8DUMP_NAMES_END")
time.sleep(30)
send("echo B8DUMP_ALL_DONE")
print("driver done", flush=True)
