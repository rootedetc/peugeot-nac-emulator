# L7 internet B (treatment) rerun with the B14-fixed witness — NO-CLAIM, apps opened (2026-12-09)

**Lane:** fleet follow-up `fu2-l7` · **worktree** `/private/tmp/nac-w5/fu2-l7` ·
**branch** `zeron/w5-fu2-l7` (from `origin/main 3ba3a57f`) · **slot** 6 ·
**run dir** `/tmp/w5/inet-b-6b` · **image** `rt.cpio.gz` sha256
`7037d8cd1bdefc709726de20d94c9c8005dcfe888b830a8e73e94dd21b440c7b`
(`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` in this worktree).

**Card:** `notes/wave5-content-lanes-2026-12-09.md` §1 L7 variant B, with
`NAC_PROFILE_DET=1` prepended (post-B8 switch), `SIX_APP_WAIT=500
SIX_DEADLINE=2100` (give the app time to swap a frame), exact line in
`evidence/wave5-internet-Bc-2026-12-09/command.txt`. No SSW chain (not a
HOME-judging card).

**Witness:** carries B14 (`8eef139f`, `notes/hwtoken-fix-2026-12-09.md`) and
B13 log export. `vehicle_tested=false`, `installable=false`. QEMU only through
`tools/qemu_gate.sh`; no QEMU and no lock left at the end.

## Result

**NO-CLAIM on the lane's own accept markers, but the prior no-frame blocker is
gone: the apps tile opened a real frame.**

- `NAC_MASTER_WAIT owned=1 wait=12s attempt=1`
- PCL seeded 9/9; the typed `WIFI.MgrService` mock owned the name (33 members)
- det profile stub arm-live: `det_ready=1`, `det_register=4`,
  `det_notify_op1=4`, `edges=13`
- **apps open=True, 19,956 content px**, `swap=True gl_swap=True`,
  frame sha256 `75d0d465…`, region counts left 168,267 + right 167,624 +
  centre 19,956 = nonblack 355,847
- HOME fail-closed (`base=1 after=1`, dispatch `cmd=36 sent=1 reply=ok`)
- **no `SIX witness exception`** (B14 effective); `tag=final`

The exported `guest-logs/nac-wifi-mock.log` (157 B, sha256 `4faa333c…`) holds
**only the `NAME_OWNED` line: 0 `CALL`, 0 `REPLY`** — in a boot where the app
did render its panel. That is the discriminator the prior no-frame rerun
(Bb) could not produce.

## A/B table

| item | A control `evidence/wave5-internet-A-2026-12-09/` | B prior `zeron/w5-cl-b` | B this rerun (Bc) |
|---|---|---|---|
| `WIFI.MgrService` owner | **not owned** (`skipped reason=explicit_off`) | **owned** `members=33` | **owned** `members=33` |
| PCL seed | `ok=9 fail=0` | `ok=9 fail=0` | `ok=9 fail=0` |
| `NAC_WIFI_MOCK_CALL` / `REPLY` | n/a (mock off) | unobservable (no export) | **0 / 0** (exported, sha-verified) |
| app open pixels | 19,956 | 19,956 | 19,956 |
| frame sha256 | `99fb0571…` | `45bcb3a9…` | `75d0d465…` |
| HOME | fail-closed | n/a | fail-closed (no SSW in card) |

Frame compare (decoded PNG, 1920×720 RGB, `tools/frame_provenance.decode_png`;
full numbers in `frame-compare.txt`):

- A vs prior B: **7 differing px** (bbox x 414-1153, y 664-685) — reproduces
  the recorded 7-px delta;
- A vs Bc: **4 differing px** (x 357-498, y 663-676);
- prior B vs Bc: **11 differing px** (x 357-1153, y 663-685).

All differences sit in a small status-line text strip; the region counts are
identical in all three frames.

## Reading / no-claim

- B opens with the mock owned and **zero calls to it**: nothing in the apps
  process invoked `WIFI.MgrService` during this boot. U1 is supported: the
  typed WiFi mock is not the lever for the Internet panel content.
- No panel-content claim in either direction: A and Bc are pixel-identical
  apart from a text strip, so owning the WiFi name changes nothing visible.
- Caveat kept explicit: the app may reach connectivity another way (the net
  stack also launches connman); "0 calls to this mock" is not "the app never
  asked for network state".
- HOME is fail-closed in both A and Bc; without the SSW chain this card does
  not judge HOME, and the no-claim here is not a HOME finding.

## Next discriminator

Instrument the app side (`NAC_RT_DBUS_TRACE=1` on the apps process, app log)
to see whether the Internet app ever queries `WIFI.MgrService` or any other
connectivity service; then find where `InternetApi.features.*.available` is
set (U1). If the app never queries, the next lever is the feature/PCL side,
not the WiFi mock.

## Evidence

`evidence/wave5-internet-Bc-2026-12-09/`: `VERDICT.md`, `command.txt`,
`image-sha256.txt`, `summary.json`, `console-final-end.log`,
`guest-artifacts.json`, `guest-logs/nac-wifi-mock.log` +
`nac-profile-mock.log`, `home-verdicts.json`, `wifi-markers.txt`,
`frame-compare.txt`, `01-apps-open.png`, `01-apps-home.png`.
