# Post-run checklist — wireless-CarPlay harness (fleet lane, 2026-11-29)

**Status: prepared, NOT run.** No QEMU has been started for this lane. Slot 3,
third in line behind nav then instant (lead-assigned). Everything here is the
decision procedure to apply to `evidence/carplay-wireless-fleet-2026-11-29/run-1/`
the moment the run ends. It exists so the verdict is read off markers, not
inferred from a green summary.

## The one command (slot 3)

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=3 NAC_RT_SMP=1 \
sh tools/carplay-wireless-harness/run-gated.sh \
    --evidence evidence/carplay-wireless-fleet-2026-11-29/run-1 \
    --wait 1200 --timeout 1800
```

Slot 3 stream base is 5755. This lane binds no 55xx port at all
(`--with-display` is off, so there is no frame listener and no
`NAC_RT_STREAM` on the kernel cmdline), so the pin exists for bookkeeping and
to avoid ever colliding with a neighbour's listener. `CWH_DRY_RUN=1` prints the
slot/port decision without taking a slot. `slot.txt` and `summary.qemu_slot`
record what was actually held.

**Neighbour check before trusting a capture:** if another guest is on the wire
at the same time, slirp keeps L2 separate, but confirm only one
`qemu-system-arm` is yours and that `slot.txt` matches `NAC_QEMU_SLOT_PREF`.

Driver contract: waits for `CWH DONE` on the console, then runs `host_probe.py`
against the live guest, then SIGINTs `stock_full_boot.py` (which stops QEMU and
writes `console.txt`/`markers.json`), then asserts no `qemu-system-arm` remains.

## Why the host probe can never be the acceptance test

QEMU slirp forwards **TCP** `hostfwd` only; `qemu-system-arm` 11.1.3 rejects
`hostfwd=udp` outright. The guest's mDNS is UDP 5353, so the host cannot query
it. `host_probe.py` therefore exits **3** (`udp-deaf`) and prints "no claim"
instead of a misleading "nothing reachable". Acceptance comes from the
guest-side capture in `guest-cwh.txt`.

## Read these markers first

| marker | meaning |
|---|---|
| `CWH NET eth0_present=1 addr=10.0.2.15` | slirp NIC up in the guest |
| `CWH STEP unmask ... result=removed` | `mdnsd.service` mask lifted in RAM |
| `CWH AIRPLAY_CONF bind=1 iface=eth0` | NME pointed at eth0 (not its `eth3` default) |
| `CWH UNIT mdnsd.service state=active` | shipped mDNSResponder running |
| `CWH MDNSD pid=N` | `mdnsd` forked and wrote `/var/run/mdnsd.pid` |
| `CWH UNIT oip-pi-dipo.service state=...` | shipped unit, or the direct-ExecStart fallback |
| `CWH DIPO direct pid=N` | `conn_DigitalIPodOut` is alive |
| `CWH CAPTURE af_packet=1 ...` | the ARM capture helper actually started |
| `CWH MDNS_MEMBERSHIP_BEGIN ...` | what `mdnsd` joined on 224.0.0.251 |
| `CWH SOCK_BEGIN ...` | `:5353` / 7000-7100 listeners from `/proc/net/*` |
| `CWH CAPTURE_RESULT_BEGIN ... COUNT ...` | **the wire verdict** |
| `CWH DIPO_HEAD_BEGIN` / `CWH DIPO_SIZE bytes=N` | where DIPO stops (first lines) |
| `CWH READY` / `CWH DONE` | guest finished; driver may probe and stop |

## Decision table (capture `COUNT sent= rcvd= syn=`)

| observation | verdict |
|---|---|
| `sent>0` and `rcvd>0`, names include `_carplay-ctrl._tcp` / `_airplay._tcp` | **Acceptance met**: the shipped `libNmeCarPlay` Bonjour registration and `mdnsd` answer over emulated Ethernet. Still code-path only. |
| `sent>0` and `rcvd=0` | Stack announced, `mdnsd` never answered: name the missing component (control socket/`/var/run/mdnsd`, or the Bonjour callback never firing). No acceptance. |
| `sent=0`, `syn>0` on 7000-7100 | Receiver listened but advertised nothing (Bonjour registration gated). No acceptance; next observation = `CarPlay/LogLevel` + the `Registered Bonjour` line in `dipo.log`. |
| `sent=0`, `syn=0` | The stack never came up. Read `DIPO_HEAD` for the first refusal (library, `CINEMO_PLUGIN_INIT`, `CCinemoCarPlayHandler`, `Create() of io service`). No acceptance. |
| no `CAPTURE af_packet=1` | Capture helper not staged or no AF_PACKET: **no-claim**, do not interpret the empty capture. |

Any `CWH DIPO_SIZE bytes=0` means DIPO wrote nothing: treat as "did not reach
logging", not as "clean start".

## What this run can and cannot prove

- **Can:** the shipped DIPO/NME AirPlay-Bonjour receiver is reachable over IP in
  the emulator (code path), with raw DNS/SRV/TXT evidence captured on the guest.
- **Cannot:** any radio behaviour (no SDIO model), MFi/iAP2, H.264/audio, a real
  iPhone session, or anything about the real unit's telecoding — those keys
  (`ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` etc.) default to `00` in the image and can
  only be read on the car (owner's job, `notes/carplay-wireless-runbook.md`).

`vehicle_tested=false`, `installable=false` throughout.

## Revert

`snapshot=on`: reboot discards `/run`, the runtime `/etc/airplay.conf`, the
systemd actions and the capture. Nothing in the firmware tree is written.
