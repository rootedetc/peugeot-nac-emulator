# carplay-wireless-harness — GATED emulator protocol harness (design implemented, runtime gated)

**Status: GATED — no QEMU run.** The data lane holds `tools/qemu_gate.sh`
(lock `/tmp/nac-qemu-gate.lock`); nothing here has been executed in a VM.
All findings it could produce are **no-claim** until the gate is released and
a run is witnessed. No firmware/QML/shipped bytes are touched: the harness
uses only RAM (`/run`), runtime `systemctl` actions, and QEMU `snapshot=on`.

## Goal

Prove (or refute) in the emulator that the **shipped** wireless-CarPlay code
path is alive: `oip-pi-dipo.service` → `conn_DigitalIPodOut` →
`libNmeCarPlay.so` (Bonjour `CarPlayBonjourService` advertising
`_carplay-ctrl._tcp` / `_airplay._tcp`, AirPlay RTSP receiver,
`NmeWifiTransportServer`) over the emulated Ethernet (slirp, guest
10.0.2.15, configured by `emulator-rt/guest/stock-overlay/net.sh`).

## Why Ethernet instead of Wi-Fi

The emulator has **no radio**: `board-headless.dtb`
(`repos/psa_NAC-emulator/tools/dtb.py::headless()`) sets
`usdhc@02190000` and `usdhc@02198000` to `disabled`, and QEMU sabrelite has no
CSR/unifi SDIO device model, so `unifi_sdio` has nothing to bind and
`wifimgr` has no `/dev/unifiudi0`. The NME wifi transport takes its interface
from **data**, not from shipped code: `libNmeBaseClasses.so` config keys
`CarPlay/WifiTransportName`, `CarPlay/IAP/FilePath`,
`CarPlay/Bonjour/ZeroconfType` (file `/etc/airplay.conf`, absent from the RO
rootfs → runtime file on EFS on a real unit; NME has built-in defaults when
absent). So pointing the transport at `eth0` via a runtime
`/etc/airplay.conf` bind-mount is a **data-path** change, not a byte patch.
Caveat: the exact conf format is inferred from the slash-key strings; verify
via DLT at runtime. Whether the real unit's `WifiTransportName` is `unifi1`
(wlan) can only be read on the unit.

## Files

- `guest-setup.sh` — run inside the gated guest: unmask `mdnsd.service`
  (stock `mask.list` masks it), `systemctl start mdnsd oip-pi-dipo
  ovip-sys-conn-carplayapplication`, optionally bind-mount
  `/run/airplay.conf` → `/etc/airplay.conf` with `CarPlay/WifiTransportName=eth0`,
  then print status + D-Bus name owners.
- `host_probe.py` — run on the host: unicast DNS-SD (mDNS port 5353) PTR
  browse for `_carplay-ctrl._tcp.local.` / `_airplay._tcp.local.` /
  `_raop._tcp.local.` / `_mfi-config._tcp.local.` against 10.0.2.15
  (multicast does not cross slirp; Apple mDNSResponder answers unicast QU
  queries on 5353), TCP probes, and an RTSP `GET /info` probe on the
  advertised/default AirPlay port (7000).
- `run-gated.sh` — wrapper that goes through `sh tools/qemu_gate.sh` and is a
  no-op with an explicit message while the lock is held by the data lane.

## Run (when the gate is free)

1. boot the stock lane with networking (`net.sh` gives eth0 10.0.2.15);
2. in the guest: `tools/carplay-wireless-harness/guest-setup.sh`;
3. on the host: `python3 tools/carplay-wireless-harness/host_probe.py --guest 10.0.2.15`;
4. capture DLT logs from the guest (`/Cinemo/CarPlay/*`,
   `CarPlayBonjourService`, `AirPlay servers started`) into `evidence/`.

## Proves vs cannot prove

- **Proves (if green):** the shipped DIPO/NME stack starts in the guest and
  its Bonjour advertisement + AirPlay control endpoint are reachable over IP —
  the *code path* for wireless CarPlay exists and runs; CEDC/WLAN connection
  handling (`conn_WLAN` in `libCarPlayAL`) can be driven by a network peer.
- **Cannot prove:** MFi/iAP2 authentication, H.264/audio streaming, pairing,
  any real-iPhone session, any radio behaviour (no SDIO model exists), and
  anything about the real unit's config (persistency lives on the unit's
  /Data, not in the image). A U2W dongle or phone is still required for the
  decisive real-world check — and per the owner directive the goal is
  *native* wireless, dongle only as fallback.

## Revert

Emulator: QEMU `snapshot=on` — reboot discards `/run`, the bind-mount and all
`systemctl` actions; nothing persists. Unit (future, owner-authorized only):
read keys → write enabling values via the official diag telecoding service →
record → revert by writing the recorded values back; see
`notes/carplay-wireless-enablement-2026-11-28.md`.
