# Native cockpit port

The cockpit, vehicle simulator, signal tables and notice were ported from
[DrumSlayers/psa-nac-emulator](https://github.com/DrumSlayers/psa-nac-emulator),
GPL-3.0-or-later. See `NOTICE.md`, `LICENSE`, and `LICENSES/Apache-2.0.txt`.
No firmware or dump is included. The original scripts and documentation refer
to the upstream emulator; use `native_cockpit.py` with this repository.

Install the optional dependency with `python3 -m pip install -r cockpit/requirements.txt`.
Run `python3 cockpit/native_cockpit.py` for a standalone simulated dashboard.
For an existing gated QEMU cold boot, set `NAC_NATIVE_QMP` to a Unix socket
when launching, then run `python3 cockpit/native_cockpit.py --qmp SOCKET
--home HOME_PATH --queue INJECT_PATH` with the paths printed by the launcher.
The screen and touch use QMP; HOME uses the counter and supported VUC keys use
the queue. Vehicle/cluster simulation is local and is not connected to the
guest CAN bus by the injection queue. An optional `--can-socket PATH` connects
to a compatible Unix SOCK_SEQPACKET peer speaking the device-level VuC CAN
protocol in `car/bsi.py`; the native QEMU launcher does not currently provide
that peer. The host must support Unix SOCK_SEQPACKET (macOS does not). VUC key2/volume is not currently supported. The adapter does
not start, stop, or reboot QEMU. QMP socket access grants control of QEMU;
restrict it to trusted local users. Live operation has not been validated.

`--light` is a cold-boot-only profile: it adds RAM-only systemd conditions for
`ovip-sys-swl-app-installer` and `ovip-sys-mirrorlink`. Navigation and DLT
logging remain enabled for normal operation and diagnostics. Snapshots and
`--stock-os` are rejected with this flag. No boot-speed gain is established.
The reference reports a `libgyro3dPlugIn.so` `nanosleep(0)` spin; a source
search here found no matching mitigation or runtime evidence, so it remains
unverified for this emulator. No gyro patch is included.
