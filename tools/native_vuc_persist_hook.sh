#!/bin/sh
# Source from run-native-qemu.sh after mode, tmp and assets are set.
# Outputs are empty by default, so the existing initrd and QEMU argv are
# unchanged unless NAC_STOCK_VUC_PERSIST=1 is explicitly selected.
NAC_VUC_PERSIST_QEMU_ARGS=
NAC_VUC_PERSIST_CPIO=

nac_vuc_persist=${NAC_STOCK_VUC_PERSIST:-0}
case $nac_vuc_persist in
    0) ;;
    1)
        if [ "${mode:-}" != stock ]; then
            echo "NAC_STOCK_VUC_PERSIST=1 requires --stock-os" >&2
            return 2
        fi
        if [ -z "${tmp:-}" ] || [ -z "${assets:-}" ]; then
            echo "native_vuc_persist_hook.sh requires tmp and assets" >&2
            return 2
        fi
        persist_dir=$tmp/vuc-persist
        mkdir -p "$persist_dir" || return 1
        ntw_ko=$assets/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/kernel/oip/ntw.ko
        if [ ! -r "$ntw_ko" ]; then
            ntw_ko=$HOME/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/lib/modules/3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56/kernel/oip/ntw.ko
        fi
        python3 "$assets/tools/stock_persist_vuc.py" stage \
            --out-dir "$persist_dir" \
            --mask-list "$assets/emulator-rt/guest/stock-overlay/mask.list" \
            --ntw-ko "$ntw_ko" \
            --device sda || return $?
        NAC_VUC_PERSIST_CPIO=$persist_dir/vuc-persist.cpio.gz
        NAC_VUC_PERSIST_QEMU_ARGS="-drive file=$persist_dir/mnt-wt.img,if=none,id=nacvucpersist,format=raw,snapshot=on -device usb-storage,drive=nacvucpersist"
        ;;
    *)
        echo "NAC_STOCK_VUC_PERSIST must be 0 or 1 (got $nac_vuc_persist)" >&2
        return 2
        ;;
esac
export NAC_VUC_PERSIST_QEMU_ARGS NAC_VUC_PERSIST_CPIO
