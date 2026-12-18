# Native MP3 decode path — 2026-12-18 (Slot 4)

The stock rootfs carries no MP3 decoder (GStreamer 0.10 ships only
`libgstcoreelements.so`/`libgstcoreindexers.so`; there is no `gst-launch`,
`mad`, `mpg123` or `ffmpeg`), so `--usb-mp3` used to depend on a stale macOS
staging path (`/tmp/w93-5e/nac-mp3-decode`) that no checkout ever produced.
The launcher now cross-builds `nac-mp3-decode` from the vendored CC0-minimp3
wrapper with the pinned Zig toolchain and stages it in the native-audio
overlay. No host path or prebuilt binary is involved.

## Method

Linux x86_64, patched QEMU 11.1.4, ARMv7 `sabrelite` under TCG:

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 \
  sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-os --headless \
  --usb-mp3 <tone.mp3> --audio-live
```

Both runs used `NAC_AUDIO_NO_DEVICE=1` (the host had no sound server; the
PCM stream was drained by `tools/linux_pcm_stream.py` with `player=none`).
The USB stick is generated as a disposable FAT32 image with
`snapshot=on`.

## Results

Run 1 used a 3 s 440 Hz / 44.1 kHz stereo MP3 (48 900 B, 113 frames). The
guest mounted the stick read-only, probed the decoder, decoded all 113
frames and started playback. The operator timeout stopped the emulated UART
witness bridge while it was still draining PCM to the host
(`NAC_PCM_STREAM bytes=248548`), so no completion marker was reached in
that run.

Run 2 used a 0.5 s tone (9 194 B, 22 frames) and completed end to end:

```
sh[2119]: NAC_NATIVE_MP3_FORMAT path=/media/nac-jukebox/NAC-TONE.MP3 rate=44100 channels=2
sh[2119]: NAC_MP3_DECODE frames=22 rate=44100 channels=2
sh[2119]: NAC_NATIVE_MP3_PLAY_DONE path=/media/nac-jukebox/NAC-TONE.MP3 rc=0
NAC_PCM_STREAM bytes=182272 frames=45568
```

Raw markers: [console-excerpt.log](console-excerpt.log).

## Hashes and limits

- Rootfs `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
  matched before and after both runs.
- Built guest decoder: static ARM EABI5 ELF, 51 984 B,
  SHA-256 `3f43af2bcdf90fa687f11b4c26e0a1f749d327f4d11dbfef67dddfb0f23dced9`.
- `tests/test_native_audio_mp3.py` passes 18/18 (host decode is checked for
  non-silence and 440 Hz energy; the guest build is checked for `EM_ARM` and a
  static link).
- The pipe-sink → `ttymxc1` bridge is a witness path, not production audio:
  it drains slower than real time, so a full-length song would not complete
  inside a short operator timeout. No listening check, no vehicle:
  `vehicle_tested=false`, `installable=false`, `installability_verified=false`.
