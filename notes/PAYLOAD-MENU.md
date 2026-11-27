# Phase 3 — runtime payload menu: build notes + telecoding store answer (2026-11-22)

> Historical build notes for the **on-car** payload lane, which now lives in
> nac-exploit-lab (private). The emulator
> now has its own interactive Settings/payload page (see `notes/PAYLOAD-MENU-EMU.md`
> and `HANDOFF.md`); this file is still the pinned telecoding-store reference.

Deliverables live in nac-exploit-lab (private) under `payload-menu/` (agent,
payloads, menu, build.sh, emulator test, README); see its `payload-menu/README.md`
for the full architecture. Paths relative to `payload-menu/` appear below.

## Telecoding store — PINNED (was the open question)

The OBD diag tools write zones over UDS into `DiagSvcPrdTelecoding` / `DiagCalibration`,
which use the shipped persistence client lib. Direct root-side equivalent (what
`payload-menu/agent/nac_menu_agent.c` does):

```c
dlopen("/usr/lib/libpersistence_client_library.so.7", RTLD_LAZY);
pclInitLibrary("ovip-core-ssw-diag-calibration", 1);          // app/group name
pclKeyWriteData(0xff, "ERG_OVIP_URL_PSA", 0, 0, buf, 100);    // zone 0110 URL_PSA
pclKeyReadData(0, "ERG_OVIP_URL_PSA", 0, 0, buf, 100);
pclKeyGetSize(0, "ERG_OVIP_URL_PSA", 0, 0);
// zone 2108 DZR (CarPlay BT):
pclInitLibrary("ovip-sys-conn-carplay", 1);
pclKeyWriteData(0xff, "ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000", 0, 0, "\x01", 1);
```

Signatures confirmed in `decomp/libCarPlayAL.c` (`pclInitLibrary("ovip-sys-conn-carplay",1)`,
`pclKeyWriteData(0xff,"ERG_OVIP_CARPLAY_TRUSTED_DEVICE_LIST",0,0,dest,n)`),
`decomp/swl-manager.c` (`pclKeyWriteData(0xff,key,0,0,buf,len)`), and read pattern
`pclKeyGetSize(0,key,0,0)` + `pclKeyReadData(0,key,0,0,buf,size)`.
All four symbols are GLOBAL dynsym exports of `libpersistence_client_library.so.7.3.10`.

Key registry (`usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv`):
- `ERG_OVIP_URL_PSA` = DID `0x0100b281`, 100 bytes, app `ovip-core-ssw-diag-calibration`,
  zone 0110 `Calibration_Fct_INTERNET`; default `file:///usr/share/brw/local/index.html`.
  Read at browser start by `usr/lib/ovip/WebBrowser/libWebPortalAL.so` (`readData ERG_OVIP_URL_PSA`).
- `ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000` = DID `0x010088b4`, 1 byte, app `ovip-sys-conn-carplay`,
  zone 2108 `DZR` — the CarPlay feature gate read by `libCarPlayAL`.
- The 302-byte zone blob `ERG_OVIP_SSW_CALIBRATION_FCT_INTERNET` (DID `0x0100bc89`) is what
  the UDS zone read/write moves; `DiagCalibration` fans it out to the individual ERG_ keys.

Storage: `/Data/mnt-wt/<app>/…` (SQLite via `ssw_pers_cache_svc`; paths from
`libpers_common.so.2.1.6` strings: `/Data/mnt-wt/%s%s`, `/Data/mnt-wt/shared/group/%x%s`).
`/Data/mnt-wt` is mounted from `/dev/ubi0_17` (Wave 3 NAND) — i.e. telecoding persists
across power-off by design; the agent keeps a backup in `/run/nac-menu/url_psa.backup`
and exposes `restoreurl`. Payloads themselves are RAM-only.

## URL_PSA bootstrap (zone 0110, ≤100 bytes)

`payload-menu/build/url_psa.txt` (97 bytes):
```
data:text/html,<svg/onload=new(WebSocket)('ws://127.1:8765').onmessage=function(x){eval(x.data)}>
```
`127.1` = IPv4 shorthand for 127.0.0.1 (eglibc getaddrinfo resolves it). The agent
auto-pushes `menu.html` as the first WS frame after the handshake; the bootstrap evals it
(morcibacsi pattern) so the page size doesn't matter. Agent also binds `:80` when free
(variant `ws://127.0.0.1`, see `build/url_psa.variants.txt`).

## Verified this session

- `sh payload-menu/build.sh` → `build/nac_menu_agent` ELF32 ARM EABI5, all undefined
  symbols resolve in firmware `libc-2.18.so`/`libdl-2.18.so` (pyelftools check in build.sh).
- Host functional test (aarch64-macos build of the same source): WS handshake, menu
  auto-push, `list`, `toggle` apply/revert with state flip + `/run/nac-menu/state.json`,
  ping/pong, ctrl line — ALL PASSED.
- `payload-menu/test_in_emulator.sh` boots the RT emulator and verifies the ARM agent in
  the guest (run pending on this Mac — QEMU TCG).

## Open questions

- pcl group wildcard `0xff` for cross-app writes (DZR from the diag-calibration app):
  writes use 0xff per decomp; if a write ever fails, fallback = OBD diag tool (PyPSADiag).
- Whether QtWebKit 5.5 accepts the `127.1` host shorthand (QUrl → getaddrinfo should);
  if not, switch to the `:80` variant (`ws://127.0.0.1`, agent binds :80 as alias).
- Persistence daemons in the RT emulator (seturl there is informational only).
