# carplay-wireless-harness — gated emulator protocol harness (prepared, one run pending)

**Status: PREPARED — no QEMU run yet in this lane.** The instant-boot lane held
`tools/qemu_gate.sh` (`/tmp/nac-qemu-gate.lock`) for the whole preparation
window, so nothing here has been executed in a VM. `run-gated.sh` is the single
entry point; it refuses with exit 2 while the lock exists. Every finding this
harness could produce is **no-claim** until the gate is released, one run is
made, and the evidence is committed.

No firmware/QML/shipped byte is touched: the harness uses the stock-systemd
lane's RAM initramfs, `/run`, runtime `systemctl` actions, and QEMU
`snapshot=on`.

## Goal

Prove (or refute) in the emulator that the **shipped** wireless-CarPlay code
path is alive: `oip-pi-dipo.service` → `conn_DigitalIPodOut` →
`libNmeCarPlay.so` (Bonjour `CarPlayBonjourService` advertising
`_carplay-ctrl._tcp` / `_airplay._tcp`, AirPlay RTSP receiver,
`NmeWifiTransportServer`) over the emulated Ethernet (slirp, guest 10.0.2.15).

## Why Ethernet instead of Wi-Fi

The emulator has **no radio**: `board-headless.dtb` disables both usdhc slots
that could carry the CSR/unifi SDIO chip, and QEMU sabrelite has no SDIO Wi-Fi
model, so `unifi_sdio` has nothing to bind and `wifimgr` has no
`/dev/unifiudi0`. The NME transport takes its interface from **data**, not from
shipped code: `libNmeBaseClasses.so` carries the option defaults
`CarPlay/WifiTransportName=eth3` (slot 10222 in the strings table) and
`CarPlay/Bonjour/ZeroconfType=DNSResponder`; `/etc/airplay.conf` is the file
`libNmeCarPlay.so` reads. Pointing the transport at `eth0` is therefore a data
change, not a byte patch. Caveat: the conf *layout* (flat `Key/Sub=value`) is
inferred from those strings; verify via the dipo log/DLT at runtime.

## One run (when the gate is free)

```
tools/carplay-wireless-harness/run-gated.sh \
    --evidence evidence/carplay-wireless-2026-11-28/run-1
```

`run-gated.sh` refuses while `/tmp/nac-qemu-gate.lock` exists (exit 2). When
free it takes the gate and runs `run_harness.py`, which:

1. builds/uses `rt-stock-full.cpio.gz` with `NAC_FULLOS_CARPLAY_HARNESS=1`
   (adds `carplay-wireless-harness.service`, its `nac-full-os.target` drop-in,
   and the guest script to the initramfs — the **default image is unchanged**);
2. boots the stock-systemd lane (firmware initramfs + stock systemd 204 PID 1,
   `systemd.unit=nac-full-os.target`, QEMU `snapshot=on`, `--hold` so the guest
   stays live past report-done);
3. the guest unit runs `guest-setup.sh` after `nac-net.service` (eth0):
   unmask `mdnsd.service`, write the runtime `/etc/airplay.conf`
   (`CarPlay/WifiTransportName=eth0`), start `mdnsd`, then `oip-pi-dipo.service`
   — falling back to the unit's own `ExecStart`
   (`/usr/bin/conn_DigitalIPodOut debug`) because the shipped unit
   `Requires=mdnsd wayland mms oip-pi-dynamicfirewall iptables` cannot be
   satisfied in the emulator — best-effort `CarPlayApplication`, then settle and
   report listeners, processes, D-Bus names and the raw dipo log;
4. the host runs `host_probe.py --guest 10.0.2.15` while QEMU is live: unicast
   DNS-SD PTR browse, SRV/A resolution, TCP probes and RTSP `GET /info`;
5. stops QEMU (SIGINT → the lane's `finally`), asserts no `qemu-system-arm`
   remains, and writes `summary.json`, `probe.txt`, `guest-cwh.txt`,
   `console.log`, `driver.log` under the evidence directory.

## Expected outcomes (both are publishable; no over-claim)

- **Green:** `_carplay-ctrl._tcp` and/or `_airplay._tcp` answered on 5353 and the
  AirPlay port (7000 or the advertised SRV port) answers `GET /info` ⇒ the
  shipped code path is alive over IP.
- **Explicit no-claim:** the guest reaches `CWH DONE` but nothing is advertised
  (e.g. NME refuses `eth0`, mdnsd does not come up, dipo exits) — the captured
  dipo log and listener table say which layer refused; no advertisement is
  claimed.

## Proves vs cannot prove

- **Proves (if green):** the shipped DIPO/NME stack starts in the guest and its
  Bonjour advertisement + AirPlay control endpoint are reachable over IP — the
  *code path* for wireless CarPlay exists and runs.
- **Cannot prove:** MFi/iAP2 authentication, H.264/audio streaming, pairing, any
  real-iPhone session, any radio behaviour (no SDIO model exists), and anything
  about the real unit's config (persistency lives on the unit's `/Data`).

## Files

- `run-gated.sh` — gate refusal + single gated entry.
- `run_harness.py` — boot/probe/stop driver; writes the evidence.
- `guest-setup.sh` — RAM-only guest setup (packed as
  `/run/nac-full/scripts/carplay-wireless-harness.sh`).
- `carplay-wireless-harness.service` — opt-in unit template.
- `host_probe.py` — host-side DNS-SD/SRV/RTSP probe.
- `probe_live.py` — bounded IPv4/IPv6 mDNS PTR + TCP/RTSP active probe emitting JSON compatible with `readiness.py` and `carplay_milestone_check.py`.
- `readiness.py` — offline CLI summarizer for mDNS/listener/RTSP evidence.
- `tests/test_carplay_wireless_harness.py` — offline tests (gate refusal,
  RAM-only audit, unit parse, opt-in isolation, driver dry-run).
- `tests/test_carplay_probe_live.py` — offline tests for `probe_live.py` (DNS codec, loopback TCP/RTSP server, error-path `inconclusive`).

## Live active probe (`probe_live.py`)

Send bounded IPv4/IPv6 mDNS PTR queries (`224.0.0.251:5353`, `ff02::fb:5353`)
plus TCP port probes (default `7000,7001,7100`) and an optional RTSP
`GET /info RTSP/1.0` check against a target host:

```
python3 tools/carplay-wireless-harness/probe_live.py \
    --host 10.0.2.15 \
    --ports 7000,7001,7100 \
    --rtsp
```

Permission or network errors are reported as `inconclusive` (never fabricated).
Output JSON is directly compatible with `readiness.py` and
`tools/carplay_milestone_check.py` and always sets
`real_iphone=false`.

## Offline readiness & witness CLI

Summarize captured guest markers / mDNS / listener / RTSP probe outputs (use
`-` to read any input from stdin; add `--strict` to exit non-zero on non-`pass`):

```
python3 tools/carplay-wireless-harness/readiness.py \
    --markers evidence/run-1/guest-cwh.txt \
    --probe evidence/run-1/probe.txt \
    --json --strict
```

Separate mDNS capture and listener dump files are also accepted via `--mdns`
and `--listeners`.

For the S3/S5 connectivity witness, require a matching `CarPlayQtService`
owner PID and emit `carplay_baseline` in `summary.json`:

```
python3 tools/native_connectivity_witness.py \
    --from-console path/to/console.log \
    --out /tmp/nac-conn-witness \
    --require-carplay-owner
```

## Focus responder hook (offline)

`focus_hook.py` maps `probe_live.py --json` / `probe.txt` evidence onto the
dependency-free focus state machine in `tools/carplay_focus_responder.py`.
RTSP 401/403/407 (or `WWW-Authenticate`) freezes the responder at the auth
boundary and shapes no further `setVideoFocus`/`setAudioFocus`/
`setNavigationFocus` calls; RTSP 2xx only marks reachability and never implies
authentication. The hook opens no socket or bus and is opt-in:

```
python3 tools/carplay-wireless-harness/focus_hook.py \
    --probe evidence/run-1/probe.json --json
```

## Host receiver (LIVI 11.1.0)

Based on LIVI by Lasse Heitgres (https://github.com/f-io/LIVI).
The launcher starts an independently installed GPL-3.0-or-later receiver in
its own window. It does not project into the guest or require a QEMU boot.

1. Download the [desktop release](https://github.com/f-io/LIVI/releases/tag/v11.1.0).
   On Mac drag LIVI.app into Applications. On Linux make the AppImage
   executable and set `NAC_LIVI_BIN` to its absolute path before launching Rune.
   This override also works for a trusted Mac app's Contents/MacOS/LIVI.
   Otherwise Rune searches Applications, ~/Applications and PATH (livi or LIVI).
2. Close other LIVI sessions. In Settings → CarPlay & Android Auto select
   your authorized DER PKCS#7 certificate and unencrypted DER PKCS#8 P-256 key.
   With both fields empty Rune reads `NAC_CARPLAY_MFI_CERT` and
   `NAC_CARPLAY_MFI_KEY`. With neither configured it uses LIVI's normal
   profile and authentication options, including supported hardware.
3. Choose Start LIVI. Rune checks the key against the certificate set,
   without verifying Apple trust or entitlement. LIVI reads certificate.p7b
   and identity.pk8 through symlinks in a private temporary profile and
   handles signing. Only use a trusted executable. Stop LIVI removes that
   profile, including its pairing state. A crash may leave temporary links.
4. Check authentication and connection in LIVI. The launcher reports process
   state only. Use a USB data cable for wired CarPlay. Wireless requires
   Bluetooth pairing and Wi-Fi, with LIVI Link required on macOS. Linux can
   use supported host adapters. macOS lacks Basic Accessory Authentication
   support in this release. See [upstream requirements](https://github.com/f-io/LIVI/tree/v11.1.0).

The optional desktop smoke test opens LIVI with a temporary self-signed
identity and checks the configuration digest before stopping the process.
With OpenSSL CLI and LIVI installed, run
`cargo test --manifest-path launcher-rune/Cargo.toml --bin launcher-rune receiver::tests::desktop_smoke -- --ignored`.
This cannot establish phone authentication, video, audio or touch.

## Revert

Emulator: `snapshot=on` — reboot discards `/run`, the runtime
`/etc/airplay.conf` and every `systemctl` action; nothing persists. Unit (future,
owner-authorized only): see `notes/carplay-wireless-enablement-2026-11-28.md`
§4 — read keys, write enabling values through the official diag telecoding
service, record, revert by writing the recorded values back.
