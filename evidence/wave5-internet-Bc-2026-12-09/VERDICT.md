# L7 internet B (treatment) rerun with the B14-fixed witness — NO-CLAIM, but apps opened

**Lane:** fleet follow-up `fu2-l7` · worktree `/private/tmp/nac-w5/fu2-l7` ·
branch `zeron/w5-fu2-l7` (from `origin/main 3ba3a57f`) · slot 6 ·
image `rt.cpio.gz` sha256 `7037d8cd1bdefc709726de20d94c9c8005dcfe888b830a8e73e94dd21b440c7b`.

`vehicle_tested=false`, `installable=false`. QEMU only through
`tools/qemu_gate.sh` (`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G`); no QEMU and no lock left.

## Result

The apps tile **opened a real frame this time** (19,956 content px,
`swap=True gl_swap=True`) with the typed `WIFI.MgrService` mock owning the
name (`members=33`) and the det profile stub arm-live (`det_ready=1`,
4 anchored pairs). The B14 fix is effective: **no `SIX witness exception`**
on the terminal path. HOME is fail-closed (`base=1 after=1`), but this card
carries no SSW chain, so HOME is not this lane's subject (control A is also
`home=False`).

The exported wifi mock log (157 B, sha256 `4faa333c…`) contains **only
`NAME_OWNED`: 0 `CALL`, 0 `REPLY`** in a boot where the app rendered its
panel. That is the new discriminator the prior no-frame rerun could not give.

## A/B table

| item | A control `evidence/wave5-internet-A-2026-12-09/` | B prior `zeron/w5-cl-b` | B this rerun (Bc) |
|---|---|---|---|
| `WIFI.MgrService` owner | **not owned** (`skipped reason=explicit_off`) | **owned** `members=33` | **owned** `members=33` |
| PCL seed | `ok=9 fail=0` | `ok=9 fail=0` | `ok=9 fail=0` |
| `NAC_WIFI_MOCK_CALL` / `REPLY` | n/a (mock off) | unobservable (no export) | **0 / 0** (exported, sha-verified) |
| app open pixels | 19,956 | 19,956 | 19,956 |
| frame sha256 | `99fb0571…` | `45bcb3a9…` | `75d0d465…` |
| HOME | fail-closed | n/a | fail-closed (no SSW in card) |

Frame compare (decoded PNG, 1920×720 RGB): A vs prior B = 7 differing px
(bbox x 414-1153, y 664-685); A vs Bc = 4 px (x 357-498, y 663-676);
prior B vs Bc = 11 px (x 357-1153, y 663-685). All three frames have
identical region counts (nonblack 355,847 = left 168,267 + right 167,624 +
centre 19,956); every difference is in a small status-line text strip.

## Reading / no-claim

- B opens with the mock owned and **zero calls to it**: `CWifiManagerService`
  (or anything else in the apps process) never invoked `WIFI.MgrService`
  in this boot. U1 is supported: the typed WiFi mock is not the lever for
  the Internet panel content.
- No panel claim either way: A and B are pixel-identical apart from a text
  strip, so the wifi owner changes nothing visible.
- Caveat: the app could reach connectivity through another path (connman is
  launched by the net stack); "0 calls to this mock" is not "the app never
  asked for network state".

## Next discriminator

Instrument the app side (app log / `NAC_RT_DBUS_TRACE=1` on the apps process)
to see whether the Internet app ever queries `WIFI.MgrService` or any
connectivity service; then check where `InternetApi.features.*.available` is
set (U1). If the app never queries, the next lever is the feature/PCL side,
not the WiFi mock.
