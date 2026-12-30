#!/usr/bin/env bash
# Stage separately built Linux components. Never modify stock assets.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
out=${NAC_FAST_USERMODE_DIR:-$root/work/fast-usermode}
target=auto
check=0
dry=0
while (($#)); do
    case "$1" in
        --check) check=1 ;;
        --dry-run) dry=1 ;;
        --target) target=${2:?missing target}; shift ;;
        --out-dir) out=${2:?missing output directory}; shift ;;
        -h|--help) echo "Usage: $0 [--check] [--dry-run] [--target auto|macos-hvf|linux-kvm] [--out-dir DIR]"; exit ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
    shift
done
host=$(uname -s)-$(uname -m)
case "$host" in
    Darwin-arm64) local_target=macos-hvf; arch=aarch64 ;;
    Linux-aarch64|Linux-arm64) local_target=linux-kvm; arch=aarch64 ;;
    Linux-x86_64) local_target=linux-kvm; arch=x86_64 ;;
    *) echo "Unsupported host: $host" >&2; exit 1 ;;
esac
[[ $target != auto ]] || target=$local_target
case "$target" in
    macos-hvf) arch=aarch64; echo "macos-hvf: qemu-system-aarch64 HVF CoreAudio" ;;
    linux-kvm) echo "linux-kvm: qemu-system-$arch KVM" ;;
    *) echo "Invalid target: $target" >&2; exit 2 ;;
esac
echo "Stage external Linux 6.6 kernel, harness initrd and patched static Linux qemu-arm in $out"
echo "Set NAC_FAST_KERNEL, NAC_FAST_INITRD and NAC_FAST_QEMU_ARM (or NAC_FAST_QEMU_SRC on Linux). See docs/FAST-USERMODE.md"
if ((dry)); then
    echo "Linux source build: configure --static --target-list=arm-linux-user --disable-system && make qemu-arm"
    exit 0
fi
[[ $target == "$local_target" ]] || { echo "Run on the selected host or use --dry-run" >&2; exit 1; }
export NAC_FAST_USERMODE_DIR="$out"
if ((check)); then
    python3 "$root/tools/fast_usermode.py" --probe
    python3 "$root/tools/fast_usermode.py" run --dry-run >/dev/null
    exit
fi
: "${NAC_FAST_KERNEL:?provide external Linux 6.6 kernel (docs/FAST-USERMODE.md)}"
: "${NAC_FAST_INITRD:?provide Linux harness initrd}"
if [[ -z ${NAC_FAST_QEMU_ARM:-} ]]; then
    [[ $target == linux-kvm ]] || { echo "Supply NAC_FAST_QEMU_ARM built on ARM64 Linux" >&2; exit 1; }
    src=$(cd "${NAC_FAST_QEMU_SRC:?provide patched QEMU source}" && pwd)
    build=$(mktemp -d)
    trap 'rm -rf "$build"' EXIT
    (cd "$build"; "$src/configure" --static --target-list=arm-linux-user --disable-system; make qemu-arm)
    NAC_FAST_QEMU_ARM=$build/qemu-arm
fi
for input in "$NAC_FAST_KERNEL" "$NAC_FAST_INITRD" "$NAC_FAST_QEMU_ARM"; do
    [[ -f $input && -s $input ]] || { echo "Missing input: $input" >&2; exit 1; }
done
mkdir -p "$out/runtime"
install -m 644 "$NAC_FAST_KERNEL" "$out/kernel"
install -m 644 "$NAC_FAST_INITRD" "$out/initrd"
install -m 755 "$NAC_FAST_QEMU_ARM" "$out/runtime/qemu-arm"
