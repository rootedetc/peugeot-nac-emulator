# L7 internet B rerun (typed WIFI.MgrService mock + B13 log export) — NO-CLAIM

**Date:** 2026-12-09 · **Agent:** fleet subagent · **Branch:** `zeron/w5-fu-l7` ·
**Worktree:** `/private/tmp/nac-w5/fu-l7` · **Base:** `origin/main 439a5f17`
**Slot:** 9 (gate-assigned both boots) · **Image:** `rt.cpio.gz` sha256
`df92a34e173699bc82e497edc512c32fa3994ab19024549e98dd5d86c79cf8d5`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, once)

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No firmware/NAND/eMMC/SWL bytes were written; QEMU ran only through
`tools/qemu_gate.sh` with `NAC_RT_MEM=1G NAC_RT_SMP=1 NAC_RT_STREAM_PARK=0`,
and no QEMU or gate lock was left behind.

## Question

Does a typed `com.contiautomotive.WIFI.MgrService` owner change what the
shipped `InternetApplication` asks its WiFi stack, and does it change the apps
panel, compared with control A (no owner)?

## Runs

| # | evidence dir | result |
|---|---|---|
| A control (prior, `53bd3558`) | `evidence/wave5-internet-A-2026-12-09/` | app open 19,956 px, WiFi mock off, no owner |
| B treatment (prior, `af2f0e4a`) | `zeron/w5-cl-b` `evidence/wave5-internet-B-2026-12-09/` | owner present, app open 19,956 px, CALL/REPLY not observable (no log export) |
| B treatment attempt 1 | `/tmp/w5/inet-b-9` → `attempt1-no-claim/` | **NO-CLAIM**: apps tile never delivered a frame (`pixels=0`) |
| B treatment retry 1 | `/tmp/w5/inet-b-9r` → `attempt2-retry1-no-claim/` | **NO-CLAIM**: same; retry once, labelled |

## A/B table

| item | A control | B treatment (prior, cl-b) | B treatment (this rerun, 2/2 boots) |
|---|---|---|---|
| `WIFI.MgrService` owner | **not owned** (`NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off`, no `NAC_WIFI_MOCK_NAME_OWNED`) | **owned** `members=33` | **owned** `members=33` both boots |
| PCL seed | `ok=9 fail=0` | `ok=9 fail=0` | `ok=9 fail=0` both boots |
| `NAC_WIFI_MOCK_CALL` / `REPLY` | n/a (mock off) | **unobservable** (log not exported) | **0 / 0** (exported log is 157 B, `NAME_OWNED` only) |
| app open pixels | 19,956 | 19,956 | **0** (`APP TIMEOUT pixels=0`, no frame) |
| frame sha256 | `99fb0571…` | `45bcb3a9…` | none (no app frame) |

Prior-frame pixel compare (A vs prior B, both 1920×720): **7 differing
pixels**, bbox x 414–1153, y 664–685. Region counts are identical
(nonblack 355,847 = left 168,267 + right 167,624 + centre 19,956).

## Marker lines (this rerun, from `console-exception-end.log`)

```
NAC_MASTER_WAIT owned=1 wait=13s attempt=1 pid=1253 lived=0 comm=UIFwkMasterProc
NAC_PCL_SEED_DONE app=ovip-sys-conn-internet-app ok=9 fail=0
NAC_WIFI_MOCK_HOOK=launch so=/tmp/nac/libNacWifiMock.so log=/tmp/nac-wifi-mock.log
NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService path=/com/contiautomotive/WIFI/WIFIObject iface=com.contiautomotive.WIFIManager members=33
NAC_WIFI_MOCK_HOOK_NAME_OWNED=1 wait=1s
SIX_PROFILE_STUB_COUNT register=0 det_register=4 skipped=0 promote=0
SIX_PROFILE_STUB_COUNT notify_op1=0 notify_op2=0 det_notify_op1=4 det_notify_op2=4
SIX RUN SUMMARY tile=apps boot_time_s=90.6 master_owned=True ... swap=False stream_connected=True pixels=0 ... open=False home=False
SIX witness exception: KeyError('hw_token')
SIX DONE pass=False
```

Exported `guest-logs/nac-wifi-mock.log` (sha256
`4faa333c9e71a20f2e2dd51a991334e7ac2f3154351221ef35ddf9e2c93a52ab`):

```
NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService path=/com/contiautomotive/WIFI/WIFIObject iface=com.contiautomotive.WIFIManager members=33
```

## Reading (no-claim)

1. **The export works.** The B13 round-trip delivered
   `guest-logs/nac-wifi-mock.log` sha-verified together with
   `guest-artifacts.json` (also `nac-profile-mock.log`, 2,175 B, and
   `nac-phone-mock.log` = `absent`). The CALL/REPLY marker gap is no longer a
   plumbing gap.
2. **No provider call was observed** in either boot: the only line the mock
   ever logged is `NAME_OWNED`. There is no `GetStatus` call, no reply, and the
   app's own `CWifiManagerService::sltGetStatusReplyReceived` /
   `dbus reply for GetStatus() is invalid` lines never appear.
3. **But the panel question cannot be attributed.** The apps tile launched
   (`NAC_TILE_APP_LAUNCH tile=apps pid=…`, process alive) yet never swapped a
   frame in either boot (`swap=False`, `pixels=0`, stream stuck on the carousel
   frame). With no app frame, "0 calls" cannot be read as "the app does not use
   the mock".
4. Prior B (cl-b image) did open at 19,956 px with the mock owned and a
   7-pixel frame difference vs A: consistent with the mock not being the lever,
   but also unproven because its CALL/REPLY was never observed.

## Next discriminator

Re-run the same B line on a boot where the apps tile opens (drop host
contention, or raise `SIX_APP_WAIT`), and in parallel re-run control A on the
**same image**:

- A also fails to open on this image ⇒ image/harness regression, not an
  Internet finding; fix that first.
- B opens and `nac-wifi-mock.log` still has no `CALL` ⇒ the app's
  `CWifiManagerService` proxy never calls `WIFI.MgrService`; U1 ("`features.*`
  is PCL-only / the mock is not the lever") is supported.
- B opens with `CALL`/`REPLY` ⇒ read reply acceptance
  (`emitting sgnGetStatus` vs `dbus reply for GetStatus() is invalid`) and
  then the centre-panel pixel delta vs A.
