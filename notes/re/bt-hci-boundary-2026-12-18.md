# Bluetooth HCI boundary of the native lane (2026-12-18, rev. 2)

**Status: boundary implemented (HCI + BCCMD/HQ channels), end-to-end un-masking
NOT yet proven.** `vehicle_tested=false`, `installable=false`. Every fact below
is an offline read of the staged assets (`debugfs` on `rootfs-sd.img`, `strings`
on the shipped binaries) plus offline unit tests; no QEMU boot was run.

## What the stock OS actually expects

Read-only from `NAC_ASSETS` (`…/emulator/images/rootfs-sd.img`, diffed against
`…/unpacked/rootfs-nand/ubifs-root`, `…/emulator/images/kernel.config`). Unless
stated otherwise, the command behind each row is
`debugfs -R "cat <path>" …/rootfs-sd.img` (never mounted, never written).

| Fact | Evidence |
|---|---|
| `bluetooth.service` = `/usr/sbin/btsvc_main` (Continental BTSVC, CSR Synergy stack), `BusName=com.contiautomotive.Bluetooth.MgrService`, `WatchdogSec=20`, `Restart=on-failure`; `ExecStartPre=/usr/sbin/nvmconverter`, `/sbin/modprobe tun` | `/lib/systemd/system/bluetooth.service` |
| `csr_powerup.service` is `Type=oneshot`, `RemainAfterExit=yes`, `ExecStart=/usr/sbin/csr_chip_power -c all -x on`; it is *Wanted* by `bluetooth.service` together with `systemd-tmpfiles-bt-efs-setup.service` (`/usr/bin/systemd-tmpfiles --create --remove /etc/bt_efs_create.conf`) | the two unit files + `/etc/bt_efs_create.conf` |
| `csr_powerup` runs no shell script of its own, but `csr_chip_power` forks helpers: `/usr/sbin/load_hydra.sh %d [disable_power_control low_sdio_frequency]`, `/usr/sbin/export_gpio.sh %d out|in`, `/usr/sbin/load_hydra_extra.sh 2000000 %s …`, `/usr/sbin/unload_hydra.sh`, `/usr/sbin/csr_chip_power.sh %s %s %d %d` | `strings -a /usr/sbin/csr_chip_power` |
| GPIO/sysfs paths touched: `/sys/class/gpio/export`, `/sys/class/gpio/gpio<N>/direction`, `/sys/class/gpio/gpio<reset>/value`, `/sys/class/gpio/gpio<data>/value`, `/sys/devices/btrecovery/value`; it writes reset=1, polls the data pin, retries ids 28..38, logs via `dlt-adaptor-stdin -a CSR -c RST`, and exits 1 on `Btrecovery fail` | `/usr/sbin/csr_chip_power.sh` |
| Kernel side of the reset: `load_hydra.sh` does `insmod btrecovery.ko gpio=$reset_gpio` (plus `oska.ko`, `csr_sdio_mmc.ko`, `hydra_core.ko [SDIOFrequency=50000000] [DisableDeepsleep=1]`, `hydra_sdio.ko`) | `/usr/sbin/load_hydra.sh` |
| UART side: `load_hydra_extra.sh 2000000 <port> …` runs `ldattach -8e1s 2000000 19 <port>` (protocol 19 = N_HCI) after `insmod uart.ko hydra_proxy.ko`; `<port>` comes from `csr_chip_power`, whose only candidates are `/dev/ttymxc1` and `/dev/ttyUSB0` | `/usr/sbin/load_hydra_extra.sh`; `strings -a /usr/sbin/csr_chip_power` |
| So the board's BT-facing UART is **`/dev/ttymxc1`** (2 000 000 baud, 8E1, kernel HCI line discipline) when the Hydra proxy is loaded, with `/dev/ttyUSB0` as the USB fallback | same two scripts |
| `btsvc_main` defaults are the bench setup, not the board: `-C <dev> … Default: '%s'` with `/dev/ttyS0` (Casira), `-D … Default` with `/dev/bt_usb` (Nanosira); its board probe list is `/dev/ttyUSB0` → `/dev/ttymxc3` → `/dev/ttymxc1` (strings adjacent in `.rodata`: "`/dev/ttyUSB0 is present, we are testing 8311`" / "`not present, we are testing BC06`") | `strings -a -t x /usr/sbin/btsvc_main` |
| **Baud is not a constant**: `sched_scan_pskeys_for_baudrate` scans the PS-key block and logs `done, latched baudrate: %d`; `uart port = %s, baudrate = %d`, `CsrUartDrvStart: unsupported baud rate: %d`, `uartDeviceConfigure: set baud rate failed` | `strings -a /usr/sbin/btsvc_main` |
| The stack runs real ABCSP + BCCMD before HCI: `CsrAbcsp*` (crc/le/tconf/tshy), `CSR_BCCMD_PRIM`, `CSR_BCCMD_HANDLER`, `CM_BCCMD_CFM: success, build id: %d (%s)`, `CM_BCCMD_CFM not received. Trying again`, `Failed to retrieve build ID from device (0x%04X)`, `BCCMD 0x%04X status 0x%04X reason 0x%04X`, `Args <= ((65535 - BCCMD_HEADER_LENGTH) / 2)`, `Starting Bootstrap (Build ID: %u)`, `CsrBccmdPsKeyCommandBuild`, `Unknown varid`, `Config data block exceeds maximum HQ size`, and `BCHS_UpdateFaultStatus: BT_FAULT_COMMUNICATION_FAILURE` for "unexpected reset/resync/no reply" | `strings -a /usr/sbin/btsvc_main` |
| Chip family: `/lib/firmware/CSR_4422XXXX_subsys{0,1,2,3}_config*.hcf`, `CSR_XXXX666C_subsys1_patch0_fw00002C39.hcf`, `subsys2_patch0_fw0000063D.hcf` (401 KiB), `csr_default/`, board dirs `sgm/ wave2/ gwm/` | `ls /lib/firmware` |
| `/etc/bluetooth` holds only `dhcpd.conf`; the runtime config is `/Data/mnt-wt/bluetooth/node/btsvc.conf` (empty in the image) and `/var/tmp/csr_chip_reset.conf` (written by `csr_chip_power`, present but empty) | `ls /etc/bluetooth`, `ls /Data/mnt-wt` |
| Kernel BT modules exist (`btusb.ko`, `hci_uart.ko`) but there is **no BlueZ, no `hciattach`/`btattach`**, so the kernel stack is not the path BTSVC uses; QEMU 11.1.4 has **no `usb-bt-dongle`** | module tree, `qemu-system-arm -device usb-bt-dongle` |
| Boot failure signature: `bluetooth.service: main process exited, code=exited, status=1/FAILURE`, restart loop, `FAILED_COUNT n=1` | `evidence/carplay-s3-variants-2026-12-12-slot5/boot/console.log` |

So the honest hardware boundary for this userland is **the BT UART**, not USB
and not SDIO: the chip is a serial peer that answers ABCSP/BCCMD/HCI.

### Which guest UART we virtualize, and why

The launcher's argv order pins it: `-serial stdio` is the first `-serial`
(imx UARTs probe in order, `console=ttymxc0,115200`), the BT chardev is the
second (`/dev/ttymxc1`), and the audio lane's `-serial` is prepended into `"$@"`,
i.e. appended *after* the BT one, so it takes `ttymxc2` and can never displace
BT. That matches the asset evidence above (`/dev/ttymxc1` is the Hydra/UART port
`csr_chip_power` hands to `load_hydra_extra.sh` at 2 000 000 baud), and BTSVC's
own probe list ends on `/dev/ttymxc1` as well. `/dev/ttymxc3` remains BTSVC's
other candidate (it is also the `ovip-sys-finish-swl.service` `TTYPath`), and
BTSVC's compiled-in `-C` default is the Casira bench port `/dev/ttyS0` — the
board's final choice is a runtime config (`btsvc.conf` / argv), not a constant,
so the boot witness must read `NAC_BT_HCI … guest_tty=ttymxc1` rather than
assume it.

## Implemented boundary

`tools/native_bt_hci.py` is a virtual CSR BlueCore controller:

* BCSP framing (0xC0 delimiter, 0xDB escaping, CRC-16-CCITT) both directions.
* Link establishment: answers the host's bare 0xC0 sync.
* HCI over BCSP channel 1 (packet_type 3 = event): `0x0C03 Reset`,
  `0x1001 Read Local Version` (manufacturer `0x000A` = CSR), `0x1002`, `0x1003`,
  `0x1005`, `0x1009 Read BD_ADDR` (CSR OUI `00:02:5B`), `0x0C14 Read Local Name`,
  `0x0C52`. Unknown opcodes get `Command Status` — never
  `HCI_EV_HARDWARE_ERROR` (0x10), the event that sets
  `BT_FAULT_CONTROLLER_FAILURE` in the stock BCHS fault handler.
* **BCSP protocol id 2 = BCCMD** (this is the vendor channel, *not* ACL data:
  the field is configured per host transport, and `CSR_PSKEY_HOSTIO_PROTOCOL_INFO2/3`
  are named "Host transport channel 2 (BCCMD)" / "channel 3 (HQ)" in
  `tools/csr.c` of BlueZ). Message layout
  `type(1) | length(2 LE) | seqno(1) | varid(2 LE) | [status(2 LE)] | data`,
  `length = 3 + len(data)` for requests and `5 + len(data)` for responses,
  types `0x00 GETREQ / 0x01 GETRESP / 0x02 SETREQ / 0x03 SETRESP`.
  Answered GETREQs (varids from BlueZ `tools/csr.h`): `0x2819 BUILDID`,
  `0x281A CHIPVER`, `0x281B CHIPREV`, `0x2801 BC01_STATUS`, `0x7003 PS`
  (returns the requested number of zero words = "no stored value").
  Answered SETREQs: `0x7003 PS` (status-only ACK, deliberately never stored),
  `0x4001/0x4002` cold/warm reset. **Any other varid is refused with status
  `0x0001`** — the value `btsvc_main` itself reports through its `Unknown varid`
  branch — so the request/confirm path completes and the stack decides, instead
  of timing out or seeing a link fault.
* **BCSP protocol id 3 = HQ** is recorded (`hq_requests`) and left unanswered by
  design: HQ carries opaque config-data blocks, the shipped binary gives no
  evidence for a correct answer, and a guessed one would be fabricated chip
  behaviour. Silence preserves the stack's own timeout/retry path.
* Raw-H4 fallback (`--h4`) for a host that attaches the line without BCSP.

The emulated identity is a documented placeholder, not a measurement:
`BCCMD_BUILD_ID = 0x0001`, `BCCMD_CHIP_VERSION = 0x0C00` (BlueCore-8-class
value in BlueZ's chip table), `BCCMD_CHIP_REVISION = 0x0000`, and the same
`LMP_SUBVERSION = 0x220E` note as before. Nothing here writes firmware/NVM/EFS:
PS-key writes are acknowledged and discarded.

Launcher wiring (`run-native-qemu.sh`), strict `0|1`, inert by default so every
earlier lane's argv stays byte-identical:

```sh
NAC_NATIVE_BT_HCI=1 sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-os
# stderr: NAC_BT_HCI controller=csr-bluecore framing=bcsp socket=… guest_tty=ttymxc1
```

It adds exactly one `-chardev socket,id=nacbt,path=…,server=on,wait=off` and one
`-serial chardev:nacbt`, and starts one host responder that is killed in the
launcher's exit trap. `run-native-qemu.sh --print-config` reports `bt_hci=0|1`.

## Wire contract

```
0xC0 | escaped( hdr0 hdr1 payload crc16_le ) | 0xC0
hdr0 = (channel<<4) | (packet_type<<2) | (len>>8)
hdr1 = len & 0xFF
crc16 = CRC-16-CCITT, poly 0x1021, init 0xFFFF, over hdr0 hdr1 payload
escape: 0xC0 and 0xDB → 0xDB, byte^0x40
channels: 0 link control, 1 HCI, 2 BCCMD (host transport) / ACL (HCI view),
          3 HQ (host transport) / SCO (HCI view)
channel 1 payload = bare HCI command (opcode LE, plen, params); no H4 indicator
channel 2 payload = BCCMD message (see above)
```

`python3 tools/native_bt_hci.py --describe-wire` prints the same contract from
the tool itself.

Evidence for the boundary itself is offline: `tests/test_native_bt_hci.py`
(36 tests: CRC/escaping/fragmentation, sync vs frame, every boot opcode,
"no opcode yields HCI_EV_HARDWARE_ERROR", BCCMD GETREQ/SETREQ/PS/reset/unknown
varid framing and responses, HQ record-and-stay-silent, "no BCCMD input can
raise a hardware error", socket end-to-end, launcher wiring).

## Known gaps (why FAILED_COUNT is not yet 0)

1. NVM/EFS download and the `.hcf` firmware patch sequence are still not
   implemented, and chip-version-based patch selection cannot be satisfied by a
   placeholder `CHIPVER`. `bluetooth.service` may still exit 1, but now with a
   transport peer that answers HCI *and* BCCMD, so the failure moves to the
   application/patch layer instead of "no reply / communication failure".
2. `csr_powerup.service` is gated by real hardware the emulator does not model:
   `/sys/class/gpio/gpio<reset>/value`, the data-pin read-back,
   `/sys/devices/btrecovery/value` and `btrecovery.ko`; it exits 1 on
   `Btrecovery fail`, and `bluetooth.service` is `After=`/`Wants=` it. A model
   for that GPIO pair (or a witnessed pass) is required before BT can be
   claimed un-masked, independent of the UART peer.
3. Nothing was booted: the mask list still carries no `bluetooth.service` line
   (`tests/test_native_bt_hci.py::LauncherWiringTest` asserts that), so the
   failure is currently *unmasked and unexplained*, not masked.
