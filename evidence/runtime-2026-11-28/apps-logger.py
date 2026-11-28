#!/usr/bin/env python3
"""One-shot: after the Apps open frame appears, install a guest-side loop that
repeats the apps.log tail on the console. Diagnostic only; never touches input,
focus, or rendering."""
import os, sys, time
from pathlib import Path

run = Path(sys.argv[1])
extra = run / 'extra.cmd'
deadline = time.time() + 900
while time.time() < deadline:
    try:
        con = (run / 'console.log').read_text(errors='replace')
    except OSError:
        con = ''
    if 'SIX apps open pixels=' in con:
        time.sleep(6)  # let the witness's own tail/watch commands run first
        cmd = ("/bin/busybox setsid sh -c 'while :; do sleep 20; "
               "echo SIX_LOG_apps; /bin/busybox tail -120 "
               "/tmp/nac-tile-apps/apps.log 2>/dev/null; "
               "echo SIX_LOG_END_apps; done' >/dev/null 2>&1 & "
               "echo SIX_LOGGER_STARTED\n")
        staged = extra.with_suffix('.logger.%d' % os.getpid())
        staged.write_text(cmd)
        os.replace(staged, extra)
        print('logger injected', flush=True)
        sys.exit(0)
    time.sleep(3)
print('logger: open frame never seen', flush=True)
sys.exit(1)
