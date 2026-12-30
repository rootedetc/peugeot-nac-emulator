# Wave 4 44.07.33.32 · 1920×720

**Native Full Fidelity** is the default. It runs the stock ARMv7 Linux 3.10 system under TCG and retains native savevm/loadvm. **Fast Hybrid HVF/KVM** is experimental. A host-architecture Linux 6.6 VM runs ARMv7 applications through patched static Linux qemu-arm. Boot, performance, service compatibility and UI output are unverified. A ready probe means prerequisites are present. It cannot verify patch provenance, firmware version or guest functionality.

Apple Silicon uses HVF and CoreAudio. Linux x86_64 and ARM64 use KVM. Install the matching qemu-system executable with virtfs and virtio GPU support, plus virtio sound on macOS. Override its path with NAC_FAST_QEMU. Software framebuffer output uses loopback VNC port 5900 unless headless. There is no OpenGL/virgl acceleration on macOS HVF. A future host bridge could replace VNC.

## Prepare external inputs

1. Build standard upstream Linux 6.6 separately on matching Linux hardware. Start with defconfig, enable initramfs, serial console, PCI, virtio PCI, 9P over virtio, DRM virtio GPU and framebuffer console built in, then run `make Image` on arm64 or `make bzImage` on x86_64. Supply the resulting kernel separately. Keep Linux as an external aggregate. Never import GPL-2.0-only kernel patches into GPL-3.0 sources. No nactwin code is bundled. Its MIT crates/docs and GPL-2.0-or-later QEMU code have separate licensing from its kernel patches.
2. Provide a trusted patched static qemu-arm built for the VM's Linux architecture. On Linux, replacing NAC_FAST_QEMU_ARM with NAC_FAST_QEMU_SRC pointing at an already patched source tree enables an out-of-tree static build. For macOS, supply the ARM64 Linux executable.
3. Supply a matching Linux initramfs. Its /init must mount the read-only virtio 9P tags stock and runtime at /stock and /runtime, set up disposable writable state, start needed services and Wayland/display, VUC and graphics shims, then execute its arguments (`/runtime/qemu-arm -L /stock /stock/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication`). The harness and patches are external prerequisites. The script does not generate them.
4. Set NAC_ASSETS to the directory containing firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root or NAC_FAST_ROOTFS to that extracted root directly. Keep the output directory separate from firmware. Both shares are read-only. No NAND, eMMC or SWL devices are attached.

```sh
./tools/build_fast_usermode.sh --target auto --dry-run
export NAC_FAST_USERMODE_DIR="$PWD/work/fast-usermode"
NAC_FAST_KERNEL=/path/to/kernel NAC_FAST_INITRD=/path/to/initrd \
  NAC_FAST_QEMU_ARM=/path/to/qemu-arm ./tools/build_fast_usermode.sh
./tools/build_fast_usermode.sh --check
python3 tools/fast_usermode.py --probe --json
./run-native-qemu.sh --arch fast-usermode --dry-run
NAC_ARCH=fast-usermode sh tools/qemu_gate.sh ./run-native-qemu.sh --mem 2G
```

Use --out-dir to override staging output and export the same NAC_FAST_USERMODE_DIR for subsequent commands. Explicit --arch overrides the environment. Fast mode accepts --headless, --mem and --dry-run. Native-only options including snapshots are rejected.
