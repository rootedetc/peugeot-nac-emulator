# CarPlay S4 on Wave 4, Slot 4

Base `2ae82577`. See [raw boot](../../evidence/w90-carplay-s4-2026-12-18-slot4/boot/console.log).
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

## Wireless boundary

The entry points here are tools/carplay-wireless-harness/guest-setup.sh
and tools/stock_full_boot.py. The overlay supplies airplay.conf in RAM.
Compare both files and match the whole transport line with anchored grep.
Start the capture job before asking systemd to start mdnsd. The unit may
already be running and background launch does not guarantee packet ordering.
The helper filters IPv4 mDNS and TCP SYN traffic to ports 7000–7100.
It cannot attest an authenticated control exchange or rule out IPv6 traffic.
Check both TCP and UDP sockets. The fallback reads hex ports and little-endian
IGMP group FB0000E0. These last two proc parsing fixes were tested offline and in the repeat
after the boot image was packed.

On 44.07.33.32 the responder is mDNSResponder. No Avahi file was found.
libCarPlayAL.so.1.0.0 contains conn_WLAN and the USB role switch watcher.
libNmeCarPlay.so exports NmeWifiTransportServer::Create and on_iap_message.
The DIPO binary describes getCEDeviceList and setSvcActivationState.
libCarPlayDBusSvcAdaptorPlugin.so exposes requestShowCPMainScreen,
requestShowCPPhoneScreen, requestShowCPGpsQuestionConnErrorScreen,
requestShowCPHighImportantPopUp and requestUpdateInformation. These are
presentation and update requests. None establishes a paired iAP2 peer.
The precise selection trigger remains unresolved. Observe a genuine peer's
device-list transition and transport selection before attributing a session
to the WLAN path. No simulated phone, authentication or UI was supplied.

## USB engineering decision

The shipped emulator/images/kernel.config builds CHIPIDEA, CHIPIDEA_UDC,
CHIPIDEA_HOST, CHIPIDEA_OTG_FSM and USB_GADGET in. USB_FUNCTIONFS and
USB_G_NCM are modules, FUNCTIONFS_NCM and FUNCTIONFS_AUDIO enabled.
USB_DUMMY_HCD is unset. Under unpacked/rootfs-nand/ubifs-root/lib/modules/
3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/kernel/drivers/usb/gadget/
both g_ffs.ko and g_ncm.ko exist. Neither supplies a controller.
CCarPlayUSBManager tracks /dev/usbotg1 symlink changes and role switches.
usr/bin/carplay_ncm.sh selects the interface by MAC 22:22:22:33:d1:70.

Inspected QEMU 11.1.4 source in /tmp/w88-src, independently of the native
VUC executable used to boot. SHA-256 for hw/usb/chipidea.c is
`5b37f9ea845e6bbb5d3e7c9395e4888bdddbf5d09c4e6445bbf47d58cb5d5a53`
and for hw/usb/hcd-ehci.c is
`cb3076c06abaef0047d7ae37d9b407b379abf5c9166c912849dd563bf2de7e38`.

* hw/arm/fsl-imx6.c:358 maps 0x02184000 + 0x200*i. chipidea.c:51–74,
  105–143 and chipidea_class_init place DCIVERSION at +0x120 (1),
  DCCPARAMS at +0x124 (HC only, 0x100), capabilities at +0x100 and
  operational registers at +0x140. The +0x1a4..+0x1dc region reads zero
  and discards writes. hcd-ehci.c:2594–2601 installs host operations.
* Implement an opt-in dual-role property on controller zero only. Preserve
  existing host defaults. Replace the endpoint stub and multiplex shared
  operational registers by role. Model OTGSC ID/VBUS changes, USBMODE
  device selection, reset/run, interrupt mask and write-one-to-clear status.
  In device mode implement DEVICEADDR and ENDPTLISTADDR in place of EHCI
  schedule pointers, setup status, prime, flush, active, complete and endpoint
  controls. Provide bounded DMA queue-head and transfer-descriptor handling,
  EP0 setup/data/status and reset/disconnect with a real USB host backend.
  Reset and migrate the added state. Validate endpoint count against i.MX6
  hardware before advertising DC bit 7 and DEN bits 4:0. The source comment
  about eight endpoints references i.MX7.
* Require host-mode regression, register and IRQ tests, then gated guest
  evidence of UDC registration, gadget binding, role event, enumeration and
  NCM traffic separately. A capability-only patch could expose a phantom
  controller. No such patch or replacement kernel module was used.

## Initial run

The RAM bind verified, mdnsd registered eth0, and DIPO seeding returned 0.
The shipped oip-pi-dipo unit requires wayland.service, masked in the W5
display lane. Its start returned 1. The existing direct ExecStart fallback
ran PID 2108 and the CEDC name appeared. The final unit probe returned 3,
so READY correctly stayed absent. An early name sample missed the Qt service.
The later AEC launch of app 5 returned 0, CPS3 reported main=owner=2188,
mapped=1 and iface=1, and DLT recorded HMI creation and CPAL_Main startup.
The 15 s capture exited 0 with sent=0, rcvd=0, syn=0 and other=34.
Its window does not cover the late AEC launch. S4 remains unverified.

## Repeat with Slot 4 stream port 5855

The corrected proc probes now show eth0 FB0000E0 and udp/udp6 14E9
state 07. No TCP entry in the target range appeared at sampling time.
The 15 s helper returned 0, sent=0 rcvd=0 syn=0 other=56. DIPO again
returned 3 at the final unit check. CPS1 and CPS3 agreed on PID 2201,
and CPS3 recorded mapped=1 iface=1 after app 5 launch rc=0.
Sequence 5 shows the stock six-tile HOME screen. No S4 claim.
