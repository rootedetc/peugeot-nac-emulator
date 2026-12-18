# Bluetooth HCI boundary of the native lane (2026-12-18)

**Status: boundary implemented, end-to-end un-masking NOT yet proven.**
`vehicle_tested=false`, `installable=false`. Static reads of the staged assets
plus offline tests only; no QEMU boot was run in this lane.

## What the stock OS actually expects

Read-only from `NAC_ASSETS` (`…/emulator/images/rootfs-sd.img`,
`…/unpacked/rootfs-nand/ubifs-root`, `…/emulator/images/kernel.config`):

| Fact | Evidence |
|---|---|
| `bluetooth.service` = `/usr/sbin/btsvc_main` (Continental BTSVC, CSR Synergy stack), `BusName=com.contiautomotive.Bluetooth.MgrService`, `WatchdogSec=20` | `cat /lib/systemd/system/bluetooth.service` |
| Its prerequisites `csr_powerup.service` (`/usr/sbin/csr_chip_power -c all -x on`) and `systemd-tmpfiles-bt-efs-setup.service` also run | unit files |
| The chip is a CSR BlueCore/Hydra: `/lib/firmware/CSR_4422XXXX_subsys*_config*.hcf`, `CSR_XXXX666C_subsys1_patch0_*.hcf` | `ls /lib/firmware` |
| `btsvc_main` speaks BCSP (abcsp) directly to a tty: `-C <dev>` "serial port for the Casira", `-B <baud>`, `transportType`, `CSR_BT_SUPPLIER_HCI`; device names in the binary: `/dev/ttyS0`, `/dev/ttymxc1`, `/dev/ttymxc3`, `/dev/ttyUSB0`, `/dev/bt_usb` | `strings -a /usr/sbin/btsvc_main` |
| The kernel does ship `drivers/bluetooth/btusb.ko` and `hci_uart.ko`, but there is **no BlueZ, no `hciattach`/`btattach`** in the rootfs, so the kernel BT stack is not the path BTSVC uses | `ls /lib/modules/…/kernel/drivers/bluetooth` |
| QEMU 11.1.4 (`~/nac-qemu-native/qemu-system-arm`) has **no `usb-bt-dongle`** (`-device usb-bt-dongle` → not a valid device model), so no QEMU BT model can be attached | `qemu-system-arm -device usb-bt-dongle` |
| Boot failure signature: `bluetooth.service: main process exited, code=exited, status=1/FAILURE`, restart loop, `FAILED_COUNT n=1` | `evidence/carplay-s3-variants-2026-12-12-slot5/boot/console.log` |

So the honest hardware boundary for this userland is **the BT UART**, not USB
and not SDIO: the chip is a serial peer that answers BCSP/HCI.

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
* Raw-H4 fallback (`--h4`) for a host that attaches the line without BCSP.

Launcher wiring (`run-native-qemu.sh`), strict `0|1`, inert by default so every
earlier lane's argv stays byte-identical:

```sh
NAC_NATIVE_BT_HCI=1 sh tools/qemu_gate.sh ./run-native-qemu.sh --stock-os
# stderr: NAC_BT_HCI controller=csr-bluecore framing=bcsp socket=… guest_tty=ttymxc1-or-2
```

It adds exactly one `-chardev socket,id=nacbt,path=…,server=on,wait=off` and one
`-serial chardev:nacbt`, and starts one host responder that is killed in the
launcher's exit trap. `run-native-qemu.sh --print-config` reports `bt_hci=0|1`.
The guest UART is whichever SoC UART the extra `-serial` lands on: `ttymxc1`
with no other serial, `ttymxc2` when the audio lane already took uart2.

## Wire contract

```
0xC0 | escaped( hdr0 hdr1 payload crc16_le ) | 0xC0
hdr0 = (channel<<4) | (packet_type<<2) | (len>>8)
hdr1 = len & 0xFF
crc16 = CRC-16-CCITT, poly 0x1021, init 0xFFFF, over hdr0 hdr1 payload
escape: 0xC0 and 0xDB → 0xDB, byte^0x40
channels: 0 link control, 1 HCI, 2 ACL, 3 SCO
channel 1 payload = bare HCI command (opcode LE, plen, params); no H4 indicator
```

`python3 tools/native_bt_hci.py --describe-wire` prints the same contract from
the tool itself.

## Known gaps (why FAILED_COUNT is not yet 0)

1. BCCMD/HQ vendor commands, NVM/EFS download and the `.hcf` firmware patch
   sequence are **not** implemented. BTSVC boots through those before it can
   report a working controller, so a boot with `NAC_NATIVE_BT_HCI=1` is expected
   to move the failure, not remove it, until BCCMD `Build`/`Read` responses and
   the `CSR_4422XXXX` patch download are added.
2. The exact guest tty (`ttymxc1` vs `ttymxc3`) BTSVC selects on this board was
   not proven from the binary in this window; the launcher reports the UART it
   actually wired and the note above records both candidates.
3. `csr_powerup.service` drives a GPIO reset and reads
   `/sys/class/gpio/gpio<N>/value`; QEMU models no such GPIO line, so even a
   perfect UART peer may be gated by the power-up unit.
4. Nothing was booted: the mask list still carries no `bluetooth.service` line
   (`tests/test_native_bt_hci.py::LauncherWiringTest` asserts that), so the
   failure is currently *unmasked and unexplained*, not masked.

Evidence for the boundary itself is offline: `tests/test_native_bt_hci.py`
(23 tests: CRC/escaping/fragmentation, sync vs frame, every boot opcode,
"no opcode yields HCI_EV_HARDWARE_ERROR", socket end-to-end, launcher wiring).
