# Native audio: genuine USB-audio path and its QEMU boundary (2026-12-18)

Target: NAC Wave 4 `44.07.33.32_NAC-r0`, stock kernel
`3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56`, QEMU v11.1.4
`-M sabrelite`. `vehicle_tested=false`, `installable=false`.

## What the shipped guest already has (verified, read-only)

`firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img`, read with
`debugfs -R dump` (no mount, no write):

```
/lib/modules/<ver>/modules.dep   -> kernel/sound/usb/snd-usb-audio.ko:
                                    kernel/sound/core/snd-hwdep.ko
                                    kernel/sound/usb/snd-usbmidi-lib.ko
                                    kernel/sound/core/snd-rawmidi.ko
/lib/modules/<ver>/modules.alias -> alias usb:v*p*d*dc*dsc*dp*ic01isc01ip*in* snd_usb_audio
```

So a USB audio-class device is bound by **stock udev + stock snd-usb-audio**
through the generic interface-class alias; no guest module, unit or config
change is needed. The stock card chain is also present as modules
(`snd-soc-fsl-ssi/esai/spdif`, `snd-imxesai-sdmamux`, `snd-soc-imx-*`), but the
SoC path is unusable in the emulator: QEMU has no ESAI/SSI or SDMA model and
the guest logs `imx-sdma 20ec000.sdma: Timeout waiting for CH0 ready`. A USB
audio device does not use SDMA, so it is the only genuine hardware path.

## QEMU side

`qemu-system-arm -device usb-audio,help` (v11.1.4) exists and the ChipIdea
controllers are `SysBusEHCI` (`hw/usb/chipidea.c`:
`TypeInfo.parent = TYPE_SYS_BUS_EHCI`, `sec->portnr = 1`).

Boundary, measured with the pinned binary:

```
qemu-system-arm -M sabrelite -display none -monitor none -serial none -nic none \
  -S -audiodev none,id=a -device usb-audio,audiodev=a,bus=usb-bus.3
-> Warning: speed mismatch trying to attach usb device "QEMU USB Audio
   Interface" (full speed) to bus "usb-bus.3", port "1" (high speed)
-> exit status 1 (device realize fails)
```

Cause, from the v11.1.4 tree:

- `hw/usb/hcd-ehci.c`: `usb_register_port(..., USB_SPEED_MASK_HIGH)` — the
  root port accepts high speed only.
- `hw/usb/dev-audio.c`: `.bcdUSB = 0x0100` (USB 1.0, full speed) and no speed
  property.
- `hw/usb/hcd-ehci.c` siTD path: `/* TODO: split transfers are not
  implemented */`, so a full-speed device behind a high-speed port cannot
  stream even if the attach were allowed.
- `hw/usb/dev-hub.c` registers a LOW|FULL hub, so a hub cannot be placed on the
  high-speed port to carry the card either.

Closing the gap is real QEMU work, not plumbing: either an HS-capable
`usb-audio` variant (USB 2.0 descriptors, HS endpoint sizes) or split
transactions in the EHCI model, or an SDMA + ESAI/SSI model. None is a
one-liner, and none was attempted here.

## What the lane now does

`run-native-qemu.sh --audio-live`:

1. resolves the backend in `tools/native_audio_device.py` (explicit
   `NAC_AUDIO_BACKEND` > `NAC_AUDIO_WAV_TEE` > `none` when headless > platform
   sink: `coreaudio` on Darwin, `pa` on Linux);
2. probes the pinned QEMU binary once, paused (`-S`), for
   `usb-audio,audiodev=...,bus=usb-bus.3` (`NAC_AUDIO_USB_PROBE=auto|1|0`);
3. if attachable, boots with `-audiodev <spec>,id=nacaudio -device
   usb-audio,audiodev=nacaudio,bus=usb-bus.3,id=nac-usb-audio`;
   otherwise prints
   `NAC_NATIVE_AUDIO_FALLBACK reason=qemu-usb-fs-unsupported to=serial-witness`
   and runs the existing `ttymxc1` bridge — which is now reachable only as the
   explicit `--audio-serial` / `NAC_AUDIO_SERIAL=1` lane or as this fallback.

Guest side (`nac-native-audio.sh prepare`): the card lookup is fixed. It used
to read column 2 of `/proc/asound/cards` (the literal `[imxesai`), so the ALSA
branch could never match and every lane chose `module-pipe-sink`. It now
enumerates `/proc/asound/cardN`, prefers a card with a playback PCM
(`pcm0p`) and skips the dead `imxesai` stub, emitting
`device=hw:<index>,0`; without such a card it keeps the pipe fallback.

## Status

- Offline: `tests/test_native_audio_device.py` (21 tests) plus the existing
  audio/launcher suites — all green.
- Runtime: not verified in this session. This host has no `dtc`, so a boot was
  not staged here; the QEMU verdict above is from the pinned binary directly.
  The first lane to boot should record `/proc/asound/cards`,
  `NAC_NATIVE_ALSA_CARD`/`NAC_NATIVE_ALSA_SINK_CARD` markers and
  `NAC_NATIVE_AUDIO_USB`/`NAC_NATIVE_AUDIO_FALLBACK`.
