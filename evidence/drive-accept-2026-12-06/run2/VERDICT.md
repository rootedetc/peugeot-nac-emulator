# Drive end-to-end acceptance — 2026-12-06 (run2): NO-CLAIM

**Verdict: NO-CLAIM for the full target.** The Drive tile opened a real
shipped-app frame on the AFW-native startup baseline, and the realistic OBC
fixture was loaded and delivered through the stock sensor-framework peer. The
frame still has no trip-computer value pixels, and the stock HOME command was
accepted by the broker but never reached `force_input`, so the counted carousel
requestShow did not advance.

`vehicle_tested=false`, `installable=false`. No firmware/NAND/eMMC/SWL write;
QEMU `snapshot=on`; rootfs SHA-256 unchanged before/after; no QEMU or slot lock
left behind.

## Configuration

- Owner Mac (24 GiB / 10 cores), QEMU 11.1.4, gate slot 9.
- AFW-native startup variant A: `NAC_RT_AFW_NATIVE=1`, rebuilt shim
  `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`.
- Light guest: `NAC_RT_MEM=512M`, `NAC_RT_SMP=1`, `NAC_RT_STREAM_PARK=0`.
- Drive fixture: `NAC_RT_SEED_RCT_FACTORY=1`, `NAC_RT_PCL_FIXTURE=1`,
  `NAC_RT_PCL_FIXTURE_APPS=ovip-sys-veh-drive-app`, `NAC_RT_DRIVE_SHOW_ARG=1`,
  `NAC_RT_VEHICLE_KIND=ice`.
- Realistic OBC data: `NAC_MOCK_VEHICLE_SIGNALS=368=252.33,404=0,
  755=110.214.6,812=124.1,813=0,752=30,487=62,473=1,346=0.0,744=0,
  806=68.0,807=72.0,808=65.0,809=45.0,810=52.0,811=38.0,818=50.0`
  plus `NAC_MOCK_VEHICLE_DEFAULT=1`.
- HOME: `NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_VUC=1
  NAC_HOME_HMI_DIRECT=1 NAC_HOME_FILTER_LOG=1 NAC_HOME_CMD_RETRIES=1`.
- One boot: `SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0`, `SIX_TILES=drive`.
- Exact command: `sh evidence/drive-accept-2026-12-06/run-drive-e2e.sh`
  with `DRIVE_E2E_EV=$PWD/evidence/drive-accept-2026-12-06/run2`.

The run used `libNacHomeTrace.so` sha256
`2fb59986869349b48ae28ac55e259008505251a9ee6387602e91c5e63ac4b242`
and `rt.cpio.gz` sha256
`04a6b189e30bc946c8fa3b389842a1b83d3deb4dc8de41e33f32dfce4cdc2bdc`.

## What was proved

1. **AFW-native baseline:** `PRE_MASTER_OWNED=boolean true` after 10 s, boot
   time 133.6 s, carousel frame nonblack 466755.
2. **Real Drive app frame:** the tile router clicked (1352,600), the shipped
   `DriveApplication` launched, the real stream bridge loaded, `eglSwapBuffers`
   ran, and the viewer captured a 1920×720 `stream=drive` frame
   (`01-drive-open.png`, 19,599 px, sequence 11, sha256
   `4a1df1d0d32f6094015317356b9d1019865712dbbadeff17536c4b591539267f`).
3. **Realistic data fixture reached the stock interface:** the drive app
   registered `n=53 ids=346,368,374,382,383,384,404,473,487,489,503,...`
   (includes speed 368, fuel 487, mileage 755); all 17 overrides loaded
   (`NAC_MOCK_VEHICLE_EXTRA id=368 value=252 len=2`,
   `id=755 value=110 len=3`, `id=812 value=124 len=2`,
   `id=487 value=62 len=1`, `id=806 value=68 len=2`, ...). The mock's
   periodic `newSignalNotification` push is the only data path and the app's
   own registration is the subscription proof.
4. **Shipped HOME command accepted by the broker:** `NAC_TILE_HOME_CMD
   sent=1 command=36 client=HMIInternalApplication reply=ok`.

## What was not proved (why no-claim)

- **No value pixels.** The frame is the shipped `DRIVE_3515` tab bar only.
  A content-region sample (`x=360..1560, y=120..600`, every 2nd pixel) is
  **0 nonblack pixels, max 0**; the tab bar has 4463 sampled nonblack. The
  crop is `01-drive-open-content-crop.png`. The sensor data was delivered but
  the trip-computer content model did not render it in the captured surface.
- **No counted HOME.** `SIX_HMI_BASE_COUNT=1` →
  `SIX_HMI_HOME_COUNT=1`. The master trace shows only
  `NAC_HOME_TRACE broker_entry ... cmd=36` and no following `force_input`.
  The HMI registered under its own ClientId (`notify_ids cid_str='-3172-0'`),
  so the broker lookup by `HMIInternalApplication` found a fresh descriptor
  whose `+0x20` state is not 1/2; the stock function returned before
  `HMIMaster::forceInputNotification`. There is no `NAC_HOME_VUC SHIM=1`,
  no `NAC_HOME_TRACE hmi_direct`, no `carousel_cmd`, and no
  `NAC_RT_COMBINED_EXIT` (the HMI survived; it simply was not asked).

## Next discriminator (prepared, not run)

The branch now carries an unrun broker-side fix: when `NAC_HOME_VUC=1`,
`nac_home_broker` delivers the same five-byte vehicle frame through
`*(ClientBroker+0xc)` (the `HMIMaster` pointer the stock branch would use),
bypassing only the descriptor bookkeeping gate. The HMI-side direct
finalizer already calls the shipped `CCarouselHandler::openCarousel` on the
marker. The next single observation is exactly the same command with the
rebuilt payload (`libNacHomeTrace.so` sha256
`9df3d7e5a43cc321f1f2cda1345c719c9119b7beb7556a3385a2774980119890`),
requiring `broker_force_direct`, `hmi_direct`, and a strictly larger counted
`requestShow`. If the value rows are still absent, the next data question is
whether `DRIVE_3515` renders its content in a different surface or needs the
`CObcLogic` trip computation initialized before the first show.

## Safety / limitations

No vehicle test, no installability claim, no firmware/QML/shipped-byte edit.
The only guest-side changes are opt-in emulator shims under
`emulator-rt/guest-src/` and data fixtures under `emulator-rt/guest/assets/`.
Run1-preflight is preserved as a labelled pre-boot tooling no-claim (guest
entry line 1223 > 1015 bytes); it started no QEMU.
