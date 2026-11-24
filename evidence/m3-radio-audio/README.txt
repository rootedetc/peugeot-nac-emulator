W3 — Radio and Audio evidence (diagnostic QEMU lane)
====================================================

Captured (Radio, real shipped RadioApp QML, app lane port 5562):

  radio-app-lane.png / radio-app-lane.ppm   real RadioApp stream (1920x720,
                                            20,978 non-black pixels; Band /
                                            OPTIONS / Frequency / Presets /
                                            List / SOURCES)
  console-radio-app-lane.log                full serial console with
                                            NAC_MOCK_RADIO_*, NAC_MOCK_AUDIO_*,
                                            NAC_RT_PBUFFER, NAC_RT_GLDIAG and
                                            NAC_RT_STREAM_CONNECTED=10.0.2.2:5562
  markers-radio.txt                         extracted marker lines
  radio-run.json                            ports, pixel count, visible UI
  run-radio-app-lane.log                    host harness output
  w3_probe.py                               host harness used for the run
  w3_patch_initrd.py                        temporary initrd append helper

Not captured yet:

  audio-app-lane.png                        real AudioApp frame; the
                                            PulseAudio null sink and
                                            AudioManager were up, but the
                                            targeted Audio app-lane run was
                                            canceled to free the shared QEMU
                                            gate. Exact command is in
                                            notes/W3-RADIO-AUDIO.md §4.
  whd-radio.png / whd-audio.png             host-composited views; not needed
                                            for the raw app evidence.

No emulator-drawn UI is used. The app frame is produced by the shipped
RadioApp binary under minimalegl + softpipe and transported by
libNacStreamBridge.so.

vehicle_tested=false, installable=false.
