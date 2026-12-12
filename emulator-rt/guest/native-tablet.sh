# Sourced inside the SD chroot. No udev daemon runs in this lane.
if [ ! -c /dev/fb0 ] && [ -r /sys/class/graphics/fb0/dev ]; then
    dev=$(cat /sys/class/graphics/fb0/dev)
    mknod /dev/fb0 c "${dev%:*}" "${dev#*:}"
fi
for module in phy-mxs-usb ehci-hcd usbmisc_imx ci_hdrc_imx evdev hid-generic usbhid; do
    modprobe "$module" || echo "NAC_NATIVE_MODULE_FAILED $module"
done
mkdir -p /dev/input
for attempt in $(seq 1 15); do
    for node in /sys/class/input/event*; do
        [ -r "$node/device/name" ] || continue
        case "$(cat "$node/device/name")" in
            *Tablet*|*tablet*)
                NAC_NATIVE_TABLET=/dev/input/${node##*/}
                dev=$(cat "$node/dev")
                [ -c "$NAC_NATIVE_TABLET" ] || mknod "$NAC_NATIVE_TABLET" c "${dev%:*}" "${dev#*:}"
                export NAC_NATIVE_TABLET
                break 2 ;;
        esac
    done
    sleep 1
done
echo "NAC_NATIVE_TABLET=${NAC_NATIVE_TABLET:-missing}"
