# NAC Twin offline protocol reference

[lloesche/nactwin v0.2.2](https://github.com/lloesche/nactwin/tree/v0.2.2)
describes Wave 2 **21.08.90.52**. These Python fixtures use the MIT protocol
references in nac-vuc, nac-cluster and nac-iphone/src/sim. The upstream
[license exceptions](https://github.com/lloesche/nactwin/tree/v0.2.2#license)
include GPL-2.0-or-later QEMU patches and GPL-2.0-only kernel patches.
Neither patch set is included. The kernel patches are excluded from this
GPL-3.0 project. No fonts, map data, firmware or credentials are bundled.

## What carries over to Wave 4

The local **44.07.33.32** FMUX path uses five bytes for HOME
(`05 01 24 05 01`). Wave 2 mirrors four bytes (`05 01 24 05`) to key3,
whose device route is 0x33. The reference leaves flux 0x21 and press 0x04
unnamed. Wheel volume 0x0c/0x0d differs from panel volume 0x65/0x66.
Tk uses 2 s for long presses. The 4 s and 8 s boundaries are reference
constants only. No extra hold actions are injected.

The local [CAN table](../cockpit/can-table.txt) agrees on filtered outside
temperature at zero-based byte 6 of 0x0F6 and rear status at bits 30–31
of 0x3D0. Wave 2 uses 0.5 °C per count minus 40. **0x350 conflicts** with
the local CSS_SUSPENSION_STATUS label. Keep climate fixtures offline.
For 0x361 equipment, 0x260 current and 0x15B requested settings, use
MSB-first offsets. Hands-free tailgate, hands-free lock, attention alert
and speed advisor change positions between current and requested layouts
in the final two bytes. Reject unavailable snapshots when applying state.

Feed 0x328 to the cluster decoder after USDT reassembly. Arrival distance
in km and the 1–250 km/h speed filter are upstream inferences. The catalogue
helper matches selected zone names only. No Wave 4 coding values or bit
compatibility are inferred. Other mappings await Wave 4 trace validation.

## Wave 2 diagnostic leads

- [Sound](https://github.com/lloesche/nactwin/blob/v0.2.2/docs/sound.md)
  lists imxesai devices 0 primary and 1 cpmedia for playback, 2 waveformrec
  and 3 debug for capture. Siri and calls use synchroloop-0 from the phone
  and synchroloop-1 toward it.
- [First boot](https://github.com/lloesche/nactwin/blob/v0.2.2/docs/emulator.md)
  can miss the saved last app while defaults are copied. Check vlow startup
  timing against the 50 s fallback before diagnosing a hang. This does
  not establish the cause of any Wave 4 delay.
- [EGL](https://github.com/lloesche/nactwin/blob/v0.2.2/docs/gpu-acceleration.md)
  filters eglGetConfigs and eglChooseConfig to ≤8 bpc before truncating
  results. Preserve RGB565 and ordering to avoid 10-bit readback conversion.
- [User-mode CarPlay](https://github.com/lloesche/nactwin/blob/v0.2.2/docs/usermode.md)
  needs IPV6_MULTICAST_IF for mDNS on the phone interface and
  remap_file_pages() for adjacent ring-buffer aliases. Check these separately
  from full-system emulation. The offline simulator stops at iAP2 and RTSP
  authentication boundaries. It never authenticates or opens sockets.

## Upstream notice

MIT License

Copyright (c) 2026 Lukas Lösche

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
