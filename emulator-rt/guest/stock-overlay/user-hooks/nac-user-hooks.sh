#!/bin/sh
# nac-user-hooks.sh --- opt-in RAM-only runner for user-supplied guest scripts.
#
# Started by nac-user-hooks.service after nac-report.service has printed
# NAC_FULLOS_REPORT_DONE. Scripts are staged from the packed overlay into
# RAM-only /run/nac-user-hooks/. The stock rootfs stays read-only (QEMU
# snapshot=on). Path, size and symlink checks fail closed. Each script runs
# under a bounded timeout and emits:
#   NAC_USER_HOOK_BEGIN name=... timeout=...
#   NAC_USER_HOOK_END name=... rc=...
#
# vehicle_tested=false, installable=false.
set -u
if [ "${NAC_USER_HOOKS_KEEP_PATH:-0}" != 1 ]; then
    export PATH=/bin:/sbin:/usr/bin:/usr/sbin
fi
export LANG=C LC_ALL=C

if [ "${NAC_USER_HOOKS_NO_CONSOLE:-0}" != 1 ] && [ -w /dev/console ]; then
    exec >/dev/console 2>&1
fi

SRC=${NAC_USER_HOOKS_SRC:-/run/nac-full/user-hooks}
DST=${NAC_USER_HOOKS_DST:-/run/nac-user-hooks}
ENV_FILE=${NAC_USER_HOOKS_ENV:-/run/nac-full/user-hooks.env}
MARKER=${NAC_USER_HOOKS_MARKER:-/run/nac-full/with-user-hooks}
TIMEOUT_BIN=${NAC_USER_HOOK_TIMEOUT_BIN:-/usr/bin/timeout}
REPORT_WAIT=${NAC_USER_HOOK_REPORT_WAIT:-1800}
HOOK_TIMEOUT=${NAC_USER_HOOK_TIMEOUT:-30}
MAX_BYTES=${NAC_USER_HOOK_MAX_BYTES:-65536}
MAX_TOTAL=${NAC_USER_HOOK_MAX_TOTAL:-262144}
MAX_COUNT=${NAC_USER_HOOK_MAX_COUNT:-16}

if [ -r "$ENV_FILE" ]; then
    # Values are written by the host packager as KEY=VALUE lines only.
    # shellcheck disable=SC1090
    . "$ENV_FILE"
    REPORT_WAIT=${NAC_USER_HOOK_REPORT_WAIT:-$REPORT_WAIT}
    HOOK_TIMEOUT=${NAC_USER_HOOK_TIMEOUT:-$HOOK_TIMEOUT}
fi

fail() {
    echo "NAC_USER_HOOKS_FAIL reason=$1"
    exit 1
}

is_uint() {
    case "$1" in
        ''|*[!0-9]*) return 1 ;;
        *) return 0 ;;
    esac
}

safe_name() {
    _n=$1
    case "$_n" in
        ''|.*|*/*|*..*|*[!A-Za-z0-9._-]*) return 1 ;;
    esac
    case "$_n" in
        *.sh) return 0 ;;
        *) return 1 ;;
    esac
}

# Resolve an executable by walking PATH with the shell's [ -x ] test.
# The shipped BusyBox v1.21.1 ash cannot see external commands via
# `command -v` (it reports systemctl/journalctl absent even when executable),
# so using it here skipped both report checks and let the wait loop sleep
# through every iteration without ever emitting NAC_USER_HOOKS_REPORT.
find_cmd() {
    _find_name=$1
    _find_found=
    _find_old_ifs=$IFS
    IFS=:
    for _find_dir in ${PATH:-}; do
        [ -n "$_find_dir" ] || _find_dir=.
        if [ -x "$_find_dir/$_find_name" ] && [ ! -d "$_find_dir/$_find_name" ]; then
            _find_found="$_find_dir/$_find_name"
            break
        fi
    done
    IFS=$_find_old_ifs
    [ -n "$_find_found" ]
}

wait_for_report_done() {
    if [ "${NAC_USER_HOOKS_ASSUME_REPORT_DONE:-0}" = 1 ]; then
        echo "NAC_USER_HOOKS_REPORT ready=1 source=assume"
        return 0
    fi
    is_uint "$REPORT_WAIT" || fail bad_report_wait
    _systemctl=
    if find_cmd systemctl; then
        _systemctl=$_find_found
    fi
    _journalctl=
    if find_cmd journalctl; then
        _journalctl=$_find_found
    fi
    _i=0
    while [ "$_i" -lt "$REPORT_WAIT" ]; do
        if [ -n "$_systemctl" ]; then
            # Wave 4 systemctl predates show --value. is-active prints the
            # state even when its exit code is nonzero (including failed).
            _state=$("$_systemctl" is-active nac-report.service 2>/dev/null || true)
            if [ "$_state" = active ]; then
                echo "NAC_USER_HOOKS_REPORT ready=1 source=nac-report.service state=active"
                return 0
            fi
            if [ "$_state" = failed ]; then
                fail report_failed
            fi
        fi
        if [ -n "$_journalctl" ]; then
            if "$_journalctl" -u nac-report.service --no-pager -o cat 2>/dev/null |
                    grep -q '^NAC_FULLOS_REPORT_DONE$'; then
                echo "NAC_USER_HOOKS_REPORT ready=1 source=journal"
                return 0
            fi
        fi
        _i=$((_i + 1))
        sleep 1
    done
    fail report_timeout
}

stage_one() {
    _src=$1
    _name=$2
    if [ -L "$_src" ]; then
        fail "symlink:$_name"
    fi
    if [ ! -f "$_src" ]; then
        fail "not_regular:$_name"
    fi
    safe_name "$_name" || fail "bad_name:$_name"
    _size=$(wc -c < "$_src" | tr -d ' \t')
    is_uint "$_size" || fail "bad_size:$_name"
    if [ "$_size" -lt 1 ] || [ "$_size" -gt "$MAX_BYTES" ]; then
        fail "size:$_name bytes=$_size"
    fi
    TOTAL=$((TOTAL + _size))
    if [ "$TOTAL" -gt "$MAX_TOTAL" ]; then
        fail total_size
    fi
    cp "$_src" "$DST/$_name" || fail "copy:$_name"
    chmod 0755 "$DST/$_name" || fail "chmod:$_name"
    if [ -L "$DST/$_name" ] || [ ! -f "$DST/$_name" ]; then
        fail "staged_invalid:$_name"
    fi
}

echo "NAC_USER_HOOKS_BEGIN src=$SRC dst=$DST"

if [ ! -e "$MARKER" ]; then
    fail missing_opt_in_marker
fi
if [ -L "$SRC" ] || [ ! -d "$SRC" ]; then
    fail bad_src
fi
if [ -L "$DST" ]; then
    fail dst_symlink
fi

wait_for_report_done

mkdir -p "$DST" || fail mkdir_dst
# Destination must stay on the RAM /run tree.
case "$DST" in
    /run/nac-user-hooks|/run/nac-user-hooks/*) ;;
    *)
        if [ "${NAC_USER_HOOKS_ALLOW_TEST_DST:-0}" != 1 ]; then
            fail dst_not_ram
        fi
        ;;
esac

is_uint "$HOOK_TIMEOUT" || fail bad_timeout
if [ "$HOOK_TIMEOUT" -lt 1 ] || [ "$HOOK_TIMEOUT" -gt 300 ]; then
    fail timeout_range
fi
is_uint "$MAX_BYTES" || fail bad_max_bytes
is_uint "$MAX_TOTAL" || fail bad_max_total
is_uint "$MAX_COUNT" || fail bad_max_count

TOTAL=0
COUNT=0
# Sorted, fail-closed inventory. Unrecognised names abort the whole run.
for _path in "$SRC"/*; do
    [ -e "$_path" ] || [ -L "$_path" ] || continue
    _name=${_path##*/}
    COUNT=$((COUNT + 1))
    if [ "$COUNT" -gt "$MAX_COUNT" ]; then
        fail too_many
    fi
    stage_one "$_path" "$_name"
done

if [ "$COUNT" -eq 0 ]; then
    fail empty_hooks
fi

if [ ! -x "$TIMEOUT_BIN" ]; then
    fail missing_timeout
fi

# BusyBox v1.21.1 timeout only accepts `-t SECS PROG...`; a positional SECS
# is parsed as PROG (rc 127). GNU coreutils timeout (host unit tests) only
# accepts the positional form. Probe once so both keep working.
TIMEOUT_STYLE=gnu
if "$TIMEOUT_BIN" -t 1 true >/dev/null 2>&1; then
    TIMEOUT_STYLE=busybox
fi

FAILS=0
RAN=0
for _path in "$DST"/*.sh; do
    [ -e "$_path" ] || continue
    _name=${_path##*/}
    echo "NAC_USER_HOOK_BEGIN name=$_name timeout=$HOOK_TIMEOUT"
    if [ "$TIMEOUT_STYLE" = busybox ]; then
        "$TIMEOUT_BIN" -t "$HOOK_TIMEOUT" /bin/sh "$_path"
    else
        "$TIMEOUT_BIN" "$HOOK_TIMEOUT" /bin/sh "$_path"
    fi
    _rc=$?
    echo "NAC_USER_HOOK_END name=$_name rc=$_rc"
    RAN=$((RAN + 1))
    if [ "$_rc" -ne 0 ]; then
        FAILS=$((FAILS + 1))
    fi
done

echo "NAC_USER_HOOKS_DONE n=$RAN fail=$FAILS"
if [ "$FAILS" -ne 0 ]; then
    exit 1
fi
exit 0
