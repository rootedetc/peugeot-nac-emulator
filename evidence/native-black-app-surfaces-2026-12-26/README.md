# Native black app surfaces · offline comparison

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
The original captures are in `/tmp/nac-all-apps-gal2d-slot1` (W17) and
`/tmp/nac-all-apps-v2-slot1` (W20). This investigation made no new guest capture.

| Capture | W17 | W20 |
|---|---|---|
| Before first HOME | Settings, 26,996 bright centre pixels in the witness | Zero bright centre pixels |
| Settings | 26,996 bright centre pixels | Zero after 122.39 s |
| Climate | 34,853 bright centre pixels | 34,853 at 21.17 s |
| Drive | Lit list at 121.66 s. The old carousel classifier mislabeled the list and the returned image was unchanged. | Zero after 122.40 s |
| Media / Phone | No verified foreground | Zero after 122.36 / 122.01 s |
| Apps | No verified foreground | 33,215 bright centre pixels at 11.79 s |
| GAL sample at operation 256 | `hit=254 sw=2 format-conv=2` (console 4235) | `hit=125 sw=131 format-conv=131` (console 4397) |
| GAL sample at operation 512 | `hit=510 sw=2 format-conv=2` (console 19596) | No sample |

W20 also lost much of the sidebar background before HOME. Counting nonzero
RGB pixels in the two 320 px sidebar columns of `01-before-home.png` gives
169,028 and 168,844 for W17, versus 2,701 and 4,274 for W20. Both first HOME
frames have 133,530 nonzero RGB pixels in the central 1280 px column.

Both summaries record QEMU SHA-256
`c2caf83783dc4c417555da71ad93e241b3908050b126360148562a28d4587f9f`.
The cache entries printed in the consoles match the logged ELF hashes.
Comparing all file-backed `SHF_ALLOC` sections of the two cached
`libGAL.so`, `libNacWaylandEgl.so` and `libNacGal2dMap.so` pairs yielded
identical bytes in each pair. The file hashes include non-loadable content.

## Launch and app lifecycle

- Both runs reached master ownership (26 / 27 s) and the internal HMI
  service (5 / 4 s) before Settings. The settings probe found the owner in
  28 / 29 polls. The app queue saw Wayland and SurfaceManager active with
  zero wait. It then queued Media, Drive, Phone, Apps and Climate in the same
  order. See W17 console 2632, 2733, 3310–3314, 3374–3756 and W20 console
  2637, 2734, 3285–3297, 3349–3684.
- Media and Phone owned their queue names in both. Drive and Apps were active
  before their names appeared at report. Climate was still activating at the
  queue deadline in both. W20 later painted Apps and Climate. These observations
  distinguish the queue's readiness check from actual painting.
- Both reported active DisplayManager, SurfaceManager, Winston and UIFwkMaster.
  Settings requested the same 1280×720 region and got
  `SR_SHOWN_UNFOCUSED` in both (W17 5792/5805, W20 5707/5720).
  Both had `UserOn` and later delivered a Settings focus callback
  (W17 5408/7597, W20 5328/7299). W17's lit Climate also got
  `SR_SHOWN_UNFOCUSED` (8931). In W20 the HMI popup
  `HMI_2115` was focused and painted (6053–6078 and the first HOME PNG).
  W20's six subsequent HOME captures each returned with a counted show.
  Its touch bridge logged presses at the Settings, Drive, Media and Phone
  coordinates (5599, 11047, 15247 and 18672). Both summaries report zero
  captured exception occurrences.
- The two revisions share the HMI app queue, Mesa client drop-ins and EGL
  layout shim. The app units get Mesa softpipe, `QSG_RENDER_LOOP=basic`,
  `-platform wayland` and `libNacWaylandEgl.so`. The EGL shim allocates
  the window descriptor and dispatches Mesa resize/destruction callbacks.
  Buffer allocation and commits occur downstream in Mesa and Wayland.
  Both boots staged the base display payload and logged
  `NAC_MOCK_NET_ENV_DISPLAY mode=stock-wayland xvfb=skipped`. The changed
  Navigation staging branch was inactive. The sole reported failed unit in
  each boot was RadioApp (W17 4391, W20 4331). The available log snapshots
  contain no per-client buffer commit, alpha histogram or IVI visibility
  sequence for the black apps.

## Compositor contract and offline regression

- Shipped Winston SHA-256
  `8aa49a085fd17a0d8fddc2f704ddf45a15df0d24e930a932d0b47d75f682eb27`.
  `wlxs_output_create_buffer` at `0x14828–0x1485c` passes SHM dimensions
  and format to the output plugin. Its `wlxs_view_set_alpha` export is at
  `0x1cfd0`. The shipped IVI plugin (SHA-256
  `3091e51a091de8a0af7122b9996ece159cfa8d03b68783a68c38c7795e0b5b16`)
  imports that setter. The ZoneManagement library (SHA-256
  `2bea6fd54448608f5b1d7dc2ede7963a1c1d86abd931df6f7908637c5c58b350`)
  exports `createSurfaceManager` at `0x376a7e38` and
  `WaylandAnimation::setOpacity` at `0x376834fc`.
- Shipped `libwlxs-viv-output.so` SHA-256
  `27bbda47d3488ced2ac08a1fdb2e81dd43a44f1aa7d050f3d015101df5f0b221`.
  At `0xe8ac–0xe8b4` the SHM path selects GAL 212 for ARGB and 211
  for XRGB. The framebuffer wrapper at `0xff20–0x10068` uses fbdev
  bitfields and pitch. The SHM copy-out path passes the target SHM stride at
  `0x16dd4–0x16e04` and the readback branch at `0xd200–0xd4d0` wraps a
  temporary XRGB surface. Both that copy and compositor fallbacks contributed
  to the old `format-conv` bucket. An opaque XRGB blend can increment it even
  when the source and destination format IDs match. The old totals cannot
  identify the routes or pixels behind W20's additional 129 fallbacks.
- The output plugin chooses its alpha path at `0x11ef4–0x11f2c`. It sets
  source-over factors at `0x12964`, packs layer opacity into the top byte of
  the source global color at `0x12a0c–0x12a1c`, and selects source RGB
  premultiplication at `0x12948–0x12960` and `0x12ac4–0x12ad8`. Shipped
  `libGAL.so` SHA-256
  `3bc05cc3ab043eedc6047ac7a599a681eec9b580b13f5e99ee47a77504f4af71`.
  Its functions at `0x36256438`, `0x36256c8c` and `0x36256d6c` retain
  those separate settings.

The emulator previously painted an opaque black XRGB layer over lit
destination pixels even when Winston requested zero layer opacity.
`NAC_STOCK_GAL_LAYER_ALPHA=1` enables the corrected source-over path in
Winston's RAM-only drop-in. A hidden layer leaves the destination intact.
Partial opacity and premultiplied blends use the software path. Fully opaque
straight ARGB blends retain GAL2D offload. The offline device harness
replays the stock setter sequence and checks actual destination words for
zero and partial opacity, straight and premultiplied ARGB, and the scaled
path. It also checks the hardware-offload decision with a mapped test device.

With GAL2D stats enabled, the next cold run records `format-copy`,
`format-composite`, bounded `NAC_GAL2D_FORMAT` lines with formats and
strides, and bounded `NAC_GAL2D_LAYER_ALPHA` lines. Compare those with the
pre-HOME Settings frame, individual app foreground captures and counted
HOME returns. W20 causality and a runtime rendering fix remain unverified.
