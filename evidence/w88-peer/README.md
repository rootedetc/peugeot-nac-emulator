# W88 ECSPI1 peer experiment

Base 6e61b6ca700308afdbf72a19695d1e0a36cc2597. QEMU v11.1.4 d82d183997549b1c62836a19621dad1cb48fbaf5.
vehicle_tested=false, installable=false, installability_verified=false.

## Reproduction

Run in the worktree on the Mac. Use a private QEMU destination. The script uses slot 1 and the stock P0 AEC observer. Preserve independent before/after hashes even for interrupted diagnostics.

```sh
python3 -m unittest discover -s tools -p test_native_vuc_rtp.py
python3 -m unittest discover -s tools -p test_native_home_trace.py
QEMU_SRC=/tmp/w88-src QEMU_DEST=/tmp/w88-wire sh tools/build_qemu_native.sh
export NAC_NATIVE_VUC_SYNC=1 NAC_VUC_QEMU=/tmp/w88-wire/qemu-system-arm
out=$PWD/evidence/w88-peer/wire
mkdir -p "$out"
f=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
shasum -a 256 "$f" > "$out/before"
. evidence/w88-peer/run.sh
echo $? > "$out/exit"
shasum -a 256 "$f" > "$out/after"
```

## Boundary evidence

Decoded board-rt.dtb with dtc -qqq -I dtb -O dts. /ntw references phandle 0x36, ECSPI1 0x02008000, GIC SPI 31 level high, bus 0, chipselect-num 1. MRQ is phandle 6 GPIO4_IO05 (0x020a8000, alias gpio3), configured as output at ntw.ko 0x7254. Physical pad mux and MRQ timing remain unverified. The generic spi_imx -22 probe does not prevent the custom ntw slave driver from transferring.

Read-only llvm-objdump -dr of ntw.ko shows CONREG 0xfff0f209 at 0x6c08, wait for completion at 0x6ce4, ISR at 0x7618 testing TDR and RR, TESTREG RX count at bits 14:8, MSB-first TX packing at 0x7870 and RX reversal at 0x7a60. The opt-in external master clocks a FIFO after 1 ms of TX inactivity. This approximates the request timing without simulating GPIO edges. Split frames can be lost. The model accepts XOR sync, ignores the alternative check byte, and has no persistent MCU state or full retransmission protocol.

RTP admin encoder 0x5c98 emits AA AA, control (kind << 5 plus sequence), length zero, check. ACK/NACK/SYNC kinds 1/2/3. Unknown-mode SYNC emits both 60 and 01 checks. Parser enables the encoder at 0x4ff4 and resets sequence state. Data encoder 0x5e30 uses control, length, payload and check per 0x5c0c. ACK matches current low five bits at 0x5054. The device write C1 00 00 00 00 00 becomes 81 00 00 00 00 00 after bit 6 is cleared at 0x3c98. The first inbound sequence is zero.

libNodeStateMachine.so 0x14f54 masks ID to six bits. decomp/nsmc-all.c lines 4917–4936 dispatch command 2 mode 2 to LcSEMUpdateParameter(5) and RiC_Create_OnUser_ev. The minimal 01 02 02 reply is inferred from this consumer. ProductLcSession is a local NSM publication via session_write and NsmSetData, never a literal SPI frame. No state was written to NSM, HMI or the framebuffer.

## Slot 1 observations

The unmodified baseline (witness/) observed the write with no verified return and lc_convert arg1=1. The boot/, sync/ and lc/ subruns were stopped via SIGTERM to the witness after collecting diagnostic evidence (exit 130). The boot observer captured c10000000000. Sync alone unblocked write but left raw 1. The intermediate lc build used the userspace ID before correction to wire ID 81 and was stopped after sync. Raw local diagnostics remain under those directories.

The final wire/ run used /tmp/w88-wire/qemu-system-arm SHA-256 768e7664a0b6baa3df5dc547ec2d73a2f155ca052a0b0960cba4ea638e30a099. Patch SHA-256 3a156baa8c20893ec86b0611f90800d86eaa9021a47550a81a9856243b6b61a7. Reapplying all four patches to a clean v11.1.4 index reproduces the tested SPI source files. Three RTP tests passed. Home observer suite ran 15 tests, one skipped.

wire-boundary.txt shows sync, 13-byte ACK plus LC response, guest ACK and 81 03 02 response. wire/witness/home-trace.local verifies write return 6, read return 3, onuser_event/entry/dispatch, product_pack and nsm_set value 32, nsm_result r0=1, lc_received and lc_convert 32, lc_signal 2. InternalApp system_key key_equal=0 leaves exact AEC SystemState publication unverified. Stock started and user_on executed. Both HOME handlers passed the +0x54 branch (functional evidence, no direct byte sampling). The first reached show_call and two runup events.

diag-09.png shows Music, Phone, Navigation, Applications, Climate and Vehicle in two columns. Both PNGs are full-size lossless conversions verified pixel-for-pixel against the original QMP PPMs. The stock helper reported HMI_2115 slots=0 and no match. The icon areas are dark and diag-10.png shows LOADING before the input probe. This proves transient six-label scanout, with no stable six-icon acceptance, exact screen grant or tile interaction claim.

Final wire witness exited 1, pass=false, rendering verdict frame-dimensions, input causal, pointer_probe no-change. See cleanup.txt for external SHA-256 and per-run cleanup. The initial global inventory included slots 2 and 3. Slot 1 was released. PID 58769 belonged to w88-nav-6of6. No foreign processes or locks were touched.
