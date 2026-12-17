# W88 Slot 5 stock PulseAudio null-sink verification (2026-12-18)

Gated run: `NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=5 NAC_STOCK_AUDIO_NULL=1
NAC_ASSETS=/Users/marko/Documents/peugeot NAC_RT_SMP=4` (exact env in
`run.sh`; `NAC_RT_SMP=4` is the native lane default, chosen so the stock
multi-user target — and with it `pulseaudio.service` — is reached inside a
reasonable deadline; the task's `NAC_RT_SMP=1` spec was applied to the rt-lane
media witness where it is meaningful). Native stock lane
(`./run-native-qemu.sh --stock-os --headless`), which hard-codes
`-drive file=…/rootfs-sd.img,…,format=raw,snapshot=on` (run-native-qemu.sh).
Rootfs SHA-256 before == after:
`6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
(`rootfs-sha256-after.txt`; the before value is the same file recorded in
`../w88-media-cas-slot5-2026-12-17/rootfs-sha256-before.txt`).

## Result (console.log)

```
NAC_STOCK_AUDIO_NULL_READY socket=/var/run/pulse/native sink=null driver=module-null-sink.c
```

The opt-in overlay (commit `28be6c14`) rewrote `/etc/pulse/default.pa` into a
RAM-only copy that keeps the shipped `module-null-sink`,
`module-native-protocol-unix` and `set-default-sink null` lines and drops only
the ALSA hardware sink line (`prepare` step, fail-closed on unexpected stock
config), started the shipped `pulseaudio --system` with that config, and after
the stock `Type=notify` ready edge the `ready` probe verified:

- the native protocol socket exists at `/var/run/pulse/native`, and
- `pactl -s unix:/var/run/pulse/native list short sinks` reports a sink named
  `null` whose driver is `module-null-sink.c`.

Zero `NAC_STOCK_AUDIO_NULL_UNREADY` / `NAC_STOCK_AUDIO_NULL_FAIL` lines in the
console. The run was stopped after the READY marker was captured; the guest
QEMU terminated on SIGTERM (last console line), the slot 5 gate lock was
released, and no QEMU from this run remains (the one surviving
`nac-native.*` QEMU on the host belongs to the parallel w88-vuc-rtp-useron
lane, verified by parent pid and binary path).

## Honest limits

- This proves the stock null sink + native socket come up live in QEMU with
  the opt-in RAM config. It does not prove audible playback, the shipped
  AudioManager routing, or on-car behaviour.
- `vehicle_tested=false`, `installable=false`,
  `installability_verified=false`.
