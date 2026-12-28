#!/bin/sh
# Run manually in the guest before switching roles. No writes or module loads.
# Optional second argument is a fixture root for offline tests.
set -eu
delay=${1:-10}
root=${2:-}
controller=$root/sys/bus/platform/devices/ci_hdrc.0
udc=$root/sys/class/udc/ci_hdrc.0

read_attr() {
    cat "$1" 2>/dev/null || printf '?'
}

sample() {
    role=$(read_attr "$controller/role")
    case "$role" in host|gadget|device) ;; *) role=? ;; esac
    registered=?
    if [ -d "$udc" ]; then
        registered=yes
    elif [ -d "$controller" ] && [ -r "$root/sys/class/udc" ] && [ -x "$root/sys/class/udc" ]; then
        registered=no
    fi
    modules=$(awk '
        $1 == "g_ffs" && $5 == "Live" { f=1 }
        $1 == "g_ncm" && $5 == "Live" { n=1 }
        END { print f && n ? "both" : f ? "g_ffs" : n ? "g_ncm" : "none" }
    ' "$root/proc/modules" 2>/dev/null) || modules=?
    case "$(read_attr "$udc/function")" in
        FunctionFS|g_ffs) bound=g_ffs ;;
        'CDC Network Control Model (NCM)'|g_ncm) bound=g_ncm ;;
        *) bound=? ;;
    esac
    state=$(read_attr "$udc/state")
    case "$state" in
        configured|addressed|default|powered|suspended) ;;
        'not attached') state=detached ;;
        *) state=? ;;
    esac
    printf 'NAC_UDC %s ci_hdrc.0 role=%s udc=%s modules=%s bound=%s state=%s\n' \
        "$1" "$role" "$registered" "$modules" "$bound" "$state"
}

sample before
sleep "$delay"
sample after
