# run-1 — NO-CLAIM (harness aborted before the wire capture)

**Slot:** 2 (pinned, `slot.txt`), `NAC_RT_SMP=1`, merged main `dd77e26` first.
**Started:** 2026-11-29 22:48 · **stopped:** 22:58 · **RC:** 1
**Verdict:** no-claim. **No `SENT`/`RCVD`/`COUNT` from the capture exists** — the
only `COUNT` in the console is `NAC_FULLOS_FAILED_COUNT n=1`. Nothing about the
shipped wireless stack is proven or refuted by this run.

## What it did establish (markers, exact lines)

```
CWH_BEGIN pid=1233
CWH STEP env systemd=1 pid1=systemd
CWH NET eth0_present=1 addr=10.0.2.15
CWH STEP unmask path=/etc/systemd/system/mdnsd.service result=removed
```

The unit-path fix from `3ec0095` works: the harness service started and ran the
guest script (the pre-fix run failed with `status=203/EXEC`). Stock systemd PID 1,
guest ethernet addressed at 10.0.2.15, `mdnsd` unmask applied in RAM.

## The failure, exactly

```
/run/nac-full/carplay-wireless-harness.sh: line 76: can't create /etc/airplay.conf: Read-only file system
carplay-wireless-harness.service: main process exited, code=exited, status=2/INVALIDARGUMENT
Unit carplay-wireless-harness.service entered failed state.
NAC_FULLOS_FAILED unit=carplay-wireless-harness.service load=loaded active=failed sub=failed
```

`/etc` is read-only in this lane and `/etc/airplay.conf` is absent. The step that
was meant to create it, `: > /etc/airplay.conf 2>/dev/null`, is a redirection
error on a POSIX *special builtin*, which busybox ash treats as fatal — it killed
the script before `mdnsd`, `dipo` and the capture ever ran. A readiness probe
that could terminate the run was the real defect; the missing file was only its
trigger.

## Second defect (evidence-writing, not the guest)

`run_harness.py` replayed the BOOT log **after** its `finally` closed
`driver.log`, so it died with `ValueError: I/O operation on closed file` before
writing `summary.json` / `guest-cwh.txt`. The guest's own `console.txt`,
`markers.json`, `console.log` and `slot.txt` survived, which is why this file can
state the verdict at all. Fixed in the same commit as the guest-script fix.

## Not proven, and explicitly not claimed

- No mDNS/Bonjour advertisement, no `_carplay-ctrl._tcp`, no AirPlay `/info`.
- No statement about `libNmeCarPlay` behaviour, `mdnsd` answering, or the
  `NmeWifiTransportServer` interface binding.
- Radio, MFi/iAP2, H.264/audio, real iPhone: absent/untested as always.
  `vehicle_tested=false`, `installable=false`.

## Next discriminating observation (morning run-2)

Same command; the guest script now (a) can never abort on the read-only `/etc`
(guarded subshell + `remount_rw`/`created` recorded, snapshot-backed), and
(b) always reaches the capture, so run-2 yields a real `COUNT sent= rcvd= syn=`.
If `bind=0` and the stack sent nothing, the next question is whether NME refuses
its built-in `eth3` transport — answered by `DIPO_HEAD` in `guest-cwh.txt`.
