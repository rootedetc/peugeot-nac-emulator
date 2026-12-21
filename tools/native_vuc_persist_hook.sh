#!/bin/sh
# Source from run-native-qemu.sh after mode, tmp and assets are set.
# Outputs are empty by default, so the existing initrd and QEMU argv are
# unchanged unless NAC_STOCK_VUC_PERSIST=1 is explicitly selected.
# Both namings are exposed, kept identical: the NAC_VUC_PERSIST_* exports
# (older direct-sourcing callers/tests) and vuc_cpio / vuc_qemu_args (the
# run-native-qemu.sh contract). vuc_qemu_args is a single space-separated
# string that the launcher intentionally word-splits (`set -- $vuc_qemu_args`),
# so its values must contain no spaces, quotes or globs (the $tmp paths here
# never do).
vuc_qemu_args=
vuc_cpio=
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
        gal_shim_arg=
        case ${NAC_STOCK_GAL_SHIM:-0} in
            0) ;;
            1) gal_shim_arg=--gal-shim ;;
            *)
                echo "NAC_STOCK_GAL_SHIM must be 0 or 1" >&2
                return 2
                ;;
        esac
        # Default staging lives inside the launcher's $tmp, which its exit
        # trap removes. A P0 witness run re-inspects the observed QEMU argv
        # AFTER the launcher exits (fail-closed on unresolvable drives), so
        # callers that need post-exit drive resolvability set
        # NAC_VUC_PERSIST_DIR to a fresh path outside $tmp (no spaces: the
        # QEMU args string is intentionally word-split). The dir must be
        # fresh per run: stage refuses to overwrite a non-empty out-dir.
        persist_dir=${NAC_VUC_PERSIST_DIR:-$tmp/vuc-persist}
        mkdir -p "$persist_dir" || return 1
        if [ -r "${root:-}/tools/stock_persist_vuc.py" ] && \
           [ -r "${root:-}/emulator-rt/guest/stock-overlay/mask.list" ]; then
            repo_root=$root
        elif [ -r "$PWD/tools/stock_persist_vuc.py" ] && \
             [ -r "$PWD/emulator-rt/guest/stock-overlay/mask.list" ]; then
            repo_root=$PWD
        else
            repo_root=$assets
        fi
        # The guest ntw.ko is resolved by the helper, in order of authority:
        # the unpacked NAND rootfs copy under $assets, a read-only `debugfs`
        # dump out of the shipped rootfs image in $assets, and -- with
        # --allow-guest-module, the default -- nothing at all, so the guest
        # modprobes its own /lib/modules copy. A host checkout without the
        # unpacked NAND root (the live Linux slots) therefore still stages the
        # persist half instead of skipping the whole lane; the helper prints
        # which source it used. $assets is authoritative for this run (the
        # launcher requires the image tree there), so it is passed as
        # NAC_ASSETS rather than whatever the environment happened to hold.
        # Staged in a subshell: this file is sourced, so `set --` here must
        # never disturb the launcher's positional parameters.
        (
            set -- stage \
                --out-dir "$persist_dir" \
                --mask-list "$repo_root/emulator-rt/guest/stock-overlay/mask.list" \
                --label "${NAC_VUC_PERSIST_LABEL:-persist}"
            if [ -n "${NAC_VUC_PERSIST_NTW_KO:-}" ]; then
                set -- "$@" --ntw-ko "$NAC_VUC_PERSIST_NTW_KO"
            fi
            if [ -n "${NAC_VUC_PERSIST_ROOTFS_IMAGE:-}" ]; then
                set -- "$@" --rootfs-image "$NAC_VUC_PERSIST_ROOTFS_IMAGE"
            fi
            case ${NAC_VUC_PERSIST_ALLOW_GUEST_MODULE:-1} in
                0) ;;
                1) set -- "$@" --allow-guest-module ;;
                *)
                    echo "NAC_VUC_PERSIST_ALLOW_GUEST_MODULE must be 0 or 1" >&2
                    exit 2
                    ;;
            esac
            set -- "$@" $gal_shim_arg
            NAC_ASSETS=$assets \
                python3 "$repo_root/tools/stock_persist_vuc.py" "$@"
        ) || return $?
        NAC_VUC_PERSIST_CPIO=$persist_dir/vuc-persist.cpio.gz
        # Bus 3 is reserved by run-native-qemu.sh for usb-tablet and bus 0 is
        # the --usb-mp3 medium, which the stock guest expects as /dev/sda. The
        # persist disk therefore takes its own controller (bus 1): with both
        # media attached the mp3 stick keeps sda, and the persist disk is
        # aliased to /dev/persist by its ext4 label, not by its sdX letter.
        NAC_VUC_PERSIST_QEMU_ARGS="-drive file=$persist_dir/mnt-wt.img,if=none,id=nacvucpersist,format=raw,snapshot=on -device usb-storage,drive=nacvucpersist,bus=usb-bus.1"
        ;;
    *)
        echo "NAC_STOCK_VUC_PERSIST must be 0 or 1 (got $nac_vuc_persist)" >&2
        return 2
        ;;
esac
# Compatibility glue: mirror the canonical NAC_VUC_PERSIST_* outputs onto the
# vuc_cpio / vuc_qemu_args names run-native-qemu.sh reads, so sourcing this
# hook serves both contracts (empty on the default path, staged on opt-in).
vuc_cpio=$NAC_VUC_PERSIST_CPIO
vuc_qemu_args=$NAC_VUC_PERSIST_QEMU_ARGS
export NAC_VUC_PERSIST_QEMU_ARGS NAC_VUC_PERSIST_CPIO
