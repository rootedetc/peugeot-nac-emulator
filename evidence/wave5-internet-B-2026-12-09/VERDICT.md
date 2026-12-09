# L7 internet B (treatment) — run verdict (2026-12-09, slot 5)

**Lane:** L7 variant **B** of wave-5 content batch 5C (agent `cl-b`, worktree
`/private/tmp/nac-w5/cl-b`, branch `zeron/w5-cl-b`). **QEMU:** one boot through
`tools/qemu_gate.sh`, slot 5.
**Image:** `emulator-rt/images/rt.cpio.gz` sha256 `2e8006be2f1e11045b0c962613d293834ebaae2af1d192d4f306432a02ff688b`.
**Honesty:** `vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## Verdict: NO-CLAIM (partial) — mock owned the name, typed call/reply and A-vs-B not observable

The WIFI mock half held; the "typed reply accepted by the app" half and the
A-vs-B pixel comparison cannot be read from this evidence as built.

## Command (exact)

```sh
NAC_PROFILE_DET=1 NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=1G \
NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app NAC_WIFI_MOCK=1 \
NAC_WIFI_MOCK_VERBOSE=1 SIX_TILES=apps SIX_EVIDENCE=/tmp/w5/iw-b5 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

## Accept markers (card §1 L7, B) vs this boot

| marker | this boot |
|---|---|
| `NAC_PCL_SEED_DONE … ok=9 fail=0` (prerequisite for both arms) | **PASS** — `NAC_PCL_SEED_DONE app=ovip-sys-conn-internet-app ok=9 fail=0` |
| `NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService … members=33` | **PASS** — exact line, `path=/com/contiautomotive/WIFI/WIFIObject iface=com.contiautomotive.WIFIManager members=33` |
| `NAC_WIFI_MOCK_HOOK_NAME_OWNED=1 wait=<n>s` | **PASS** — `NAC_WIFI_MOCK_HOOK_NAME_OWNED=1 wait=1s` |
| `NAC_WIFI_MOCK_CALL n=… member=GetStatus …` | **ABSENT** — 0 CALL lines in the whole console; the mock's own log `/tmp/nac-wifi-mock.log` is not exported by this tree's evidence |
| `NAC_WIFI_MOCK_REPLY n=… member=GetStatus out=a{sv}` | **ABSENT** — 0 REPLY lines (same reason) |
| `CWifiManagerService::sltGetStatusReplyReceived:emitting sgnGetStatus: status` | **ABSENT** — the app log dump is filtered to `NAC_R*` markers; app-side WiFi lines are not captured |
| B frame non-black count strictly greater than A's, extra pixels in the centre panel | **PENDING A** — no internet-A evidence exists on origin yet (`origin/main` `405f51c5`, `origin/zeron/w5-cl-c` `d1a51410` searched). B measured: open frame content 19,956 px, whole frame 355,847 px |

Supporting facts from the same boot:

- `NAC_MASTER_WAIT` absent from the summary path? No stall: `SIX PREFLIGHT master_owned=yes after 9s (probes=1)`, `boot_time_s=86.7 master_owned=True`.
- `NAC_MOCK_NET_WIFI_MOCK=yield typed=41-wifi-mock.sh`; `NAC_WIFI_MOCK_HOOK=launch so=/tmp/nac/libNacWifiMock.so log=/tmp/nac-wifi-mock.log`.
- Apps tile: `open=True` 19,956 px, `slt_msa_replies=21 slt_msa_non_ok=0 slt_alive=True`; HOME no-claim (out of scope here).
- `NAC_RT_PROFILE_MOCK_AFW_REAL`: `NAC_PROFILE_DET=1` inert by construction again (real AFW profile provider).

## Next discriminator

1. Export `/tmp/nac-wifi-mock.log` into the witness evidence (same plumbing gap as the phone mock) so `NAC_WIFI_MOCK_CALL/REPLY` and the app's `CWifiManagerService::sltGetStatusReplyReceived` line become readable; without them the "typed reply accepted" half can never be proven.
2. Compare against internet A (card requires A first): if B ≈ A with the reply accepted, U1 says `InternetApi.features.*.available` is never set and the mock is not the lever.
