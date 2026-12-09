# L7 internet B rerun with B13 wifi-mock log export — no-claim (2026-12-09)

**Lane:** fleet follow-up `fu-l7` · **worktree** `/private/tmp/nac-w5/fu-l7` ·
**branch** `zeron/w5-fu-l7` (from `origin/main 439a5f17`) · **slot** 9 ·
**image** `rt.cpio.gz` sha256 `df92a34e173699bc82e497edc512c32fa3994ab19024549e98dd5d86c79cf8d5`.

**Card:** `notes/wave5-content-lanes-2026-12-09.md` §1 L7 variant B, with
`NAC_PROFILE_DET=1` prepended (post-B8 switch), `SIX_EVIDENCE=/tmp/w5/inet-b-9`.
**B13 mechanics:** `notes/log-export-2026-12-09.md` (guest mock logs exported
through the console, sha256-verified, into `<evidence>/guest-logs/`).

**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. QEMU only through `tools/qemu_gate.sh`
(`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 NAC_RT_MEM=1G NAC_RT_SMP=1
NAC_RT_STREAM_PARK=0`); no QEMU and no lock left at the end.

## Result

**NO-CLAIM.** Two boots (attempt 1 + one labelled retry), both: PCL seeded
9/9, the typed `WIFI.MgrService` mock owned the name (`members=33`), the det
profile stub was arm-live (`det_ready=1`, 4 anchored register/notify pairs) -
but the **apps tile never delivered a frame** (`APP TIMEOUT pixels=0`,
`swap=False`, `gl_swap=False`; the app process launched and stayed alive).
No `NAC_WIFI_MOCK_CALL` / `NAC_WIFI_MOCK_REPLY` line exists in either exported
mock log: the exported file is 157 B and contains only `NAME_OWNED`.

## A/B table

| item | A control `evidence/wave5-internet-A-2026-12-09/` | B treatment prior `zeron/w5-cl-b` | B treatment this rerun (2/2 boots) |
|---|---|---|---|
| `WIFI.MgrService` owner | **not owned** (`NAC_MOCK_NET_WIFI_MOCK=skipped reason=explicit_off`; no `NAC_WIFI_MOCK_NAME_OWNED`) | **owned** `members=33` | **owned** `members=33` |
| PCL seed | `ok=9 fail=0` | `ok=9 fail=0` | `ok=9 fail=0` |
| `NAC_WIFI_MOCK_CALL` / `REPLY` | n/a (mock off) | unobservable (no export) | **0 / 0** |
| app open pixels | 19,956 | 19,956 | **0** (no frame) |
| frame sha256 | `99fb0571…` | `45bcb3a9…` | none |

Prior-frame pixel compare (A vs prior B, both 1920×720, stdlib PNG decode):
**7 differing pixels**, bbox x 414-1153, y 664-685; identical region counts
(nonblack 355,847 = left 168,267 + right 167,624 + centre 19,956).

## Marker lines (attempt 1; attempt 2 identical in shape)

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

`guest-artifacts.json` also records `nac-profile-mock.log` exported
(2,175 B, sha256 `cce173fb…32c76`) and `nac-phone-mock.log` `absent`.

## Reading / no-claim

- The B13 export works: CALL/REPLY is now reachable in principle, and the
  absence of any call is a real observation of the exported file - not a
  plumbing gap.
- It cannot yet be attributed to the app ignoring the mock: with no app frame
  in either boot, the app's WiFi layer may simply not have reached its proxy
  calls. The panel A/B is also unmeasurable this run.
- Prior B (cl-b image) opened at 19,956 px with the mock owned and only a
  7-pixel frame difference vs A - consistent with "mock not the lever", still
  unproven because its calls were never observed.

## Next discriminator

Re-run the same B line on a boot where the apps tile opens (drop host
contention / raise `SIX_APP_WAIT`) and re-run control A on the **same image**:

- A also fails to open ⇒ image/harness regression, not an Internet finding.
- B opens, mock log still has no `CALL` ⇒ `CWifiManagerService` never calls
  `WIFI.MgrService`; U1 (PCL-only features / mock not the lever) supported.
- B opens with `CALL`/`REPLY` ⇒ read reply acceptance
  (`emitting sgnGetStatus` vs `dbus reply for GetStatus() is invalid`) and the
  centre-panel pixel delta vs A.

## Evidence

`evidence/wave5-internet-Bb-2026-12-09/` (`VERDICT.md`, `command.txt`,
`image-sha256.txt`, `attempt1-no-claim/`, `attempt2-retry1-no-claim/`; each
attempt: end console, `summary.json`, `guest-artifacts.json`,
`guest-logs/nac-wifi-mock.log` + `nac-profile-mock.log`, `wifi-markers.txt`,
final PNG).
