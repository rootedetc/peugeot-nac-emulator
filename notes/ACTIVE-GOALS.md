# ACTIVE GOALS — cloud takeover

Update this file every 30–60 minute cycle. Status values: TODO / ACTIVE / PASS /
BLOCKED. A PASS needs markers + stream + PNG + HOME.

## Cloud session 2026-11-25 (Linux sandbox, Debian 13 x86_64)

- Repo cloned via connector after access grant; `main` at bd2e0e7.
- Boot assets fetched from the private `boot-assets` release and SHA-256
  verified: `tools/fetch_boot_bundle.sh` + `tools/fetch_prebuilt_initrd.sh`
  + Zig 0.14.1 from the release (`tools/zig/zig`). `check_assets.py --staged`
  → ASSETS OK. `NAC_RT_MINIMAL=1 NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py`
  rebuilt the guest payload and both initrds cleanly. `sh tools/check_host.sh`
  → HOST CHECKS PASS.
- QEMU: no sudo → 50+ Debian trixie .debs downloaded with user apt lists and
  extracted into `~/.local/qemu`; `qemu-system-arm` 10.0.13 runs via wrapper
  `/home/appuser/bin/qemu-system-arm` (sets LD_LIBRARY_PATH), exported as
  `NAC_QEMU` from `/workspace/nac-env.sh`.
- Host tooling fix (this session): `tools/six_tile_witness.py` and
  `tools/fom_popup_witness.py` only wired the witness loop into the macOS
  AppKit viewer; on Linux they fell through to the Tk frontend and died on
  `import tkinter`. Both now use the `combined_witness.py` pattern
  (`run_headless_viewer = witness` + `--headless` on non-darwin).
- Boot discipline: the tool kills long foreground commands at ~10 min, so gated
  witnesses are launched detached (`setsid nohup sh /workspace/run-gated.sh
  <log> <cmd>`) — the gate lock stays held by the detached session for the
  whole run, one QEMU globally. One orphan from a tool-timeout kill was cleaned
  (evidence kept under `evidence/cloud-20261125-settings/orphan-1/`).
- Cycle 1: settings tile witness repro run in progress
  (`evidence/cloud-20261125-settings`).

| # | Goal | Owner | Status | Next action / evidence |
|---|---|---|---|---|
| G1 | Full OS emulation, all six tiles + clock/temp | lead | ACTIVE | 4/6 tiles PASS; HmiAfwk is the linchpin; cloud repro of settings PASS running |
| G1a | Media tile | W1 | PASS | `evidence/verify-media-hooks`, 10,712 px |
| G1b | Phone tile | W1 | PASS | `evidence/final-phone`, 11,904 px |
| G1c | Settings tile | W1 | PASS | `evidence/guard-settings`, 33,786 px |
| G1d | Drive tile | W1 | PASS | `evidence/guard-drive`, 22,428 px |
| G1e | Internet/Apps tile | W4 | BLOCKED | master owner=1, WiFi mock ready, app registers 0 shm slots → HmiAfwk |
| G1f | Navigation tile | W4 | BLOCKED | same; map placeholder staged, GPS mock pending |
| G1g | Status-line clock/temp | W5 | BLOCKED | SHM group 0/1 writes, QML text empty; force helper boot PARTIAL |
| G1h | Stock-systemd entire OS | W5 | PARTIAL PASS | 0 failed units, carousel + sidebars/art; clock text missing |
| G2 | Payload/exploit lane + native UI | lead | PASS/PARTIAL | FOM popup PASS (`evidence/r28`); manager planned |
| G3 | Hardware entry point | lead | TODO | Pi Zero 2 W plan; needs bench |
| G4 | Widescreen CarPlay | lead | BLOCKED | needs iPhone + car/bench |
| G5 | Wireless CarPlay | lead | BLOCKED | needs phone/BT/WLAN/car |
| G6 | Hidden/debug inventory | lead | ACTIVE | FOM/diagnosis inventory started |

Next: HmiAfwk/master provider → Apps/Nav + statusline; run six-tile acceptance;
then commit/update this board.
