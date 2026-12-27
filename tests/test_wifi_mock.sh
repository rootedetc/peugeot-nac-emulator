#!/bin/sh
# Host-side (OFFLINE) unit test for the WIFI.MgrService mock.
#
# No QEMU, no gate slot, no firmware write: the mock's own translation unit is
# compiled for the host with NAC_WIFI_MOCK_HOST_TEST, which replaces its
# libdbus-1 externs with tests/wifi_mock_hostdbus.h (a recorder). The test then
# asserts the emitted D-Bus signatures against the contract read out of the
# shipped objects (notes/re/wifi-mgrservice-contract-2026-12-07.md):
#
#   * the member table equals /usr/sbin/wifimgr's registration table
#     (names in table order + request signatures)
#   * ack members answer with NO out arguments
#   * read members answer ONE a{sv}
#   * the dict values use the struct/array types the client demarshals
#   * Status/ApStatus carry one uint with the documented event codes, and the
#     NAC_WIFI_MOCK_*_CODE knobs really move them
#   * an unknown member yields org.freedesktop.DBus.Error.UnknownMethod
#   * the introspection document lists exactly the learned members
#
# What this does NOT prove: that the shipped app ACCEPTS the replies at
# runtime. Only the gated run in notes/wifi-mock-run-2026-12-07.md can.
#
#   sh tests/test_wifi_mock.sh            # syntax + build + run
#   sh tests/test_wifi_mock.sh --syntax   # syntax of the guest TU only
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
SRC="$ROOT/emulator-rt/guest-src/nac_wifi_mock.c"
TEST="$ROOT/tests/test_wifi_mock.c"
OUT="${TMPDIR:-/tmp}/test_wifi_mock"
CC=${CC:-cc}
CC_BIN=${CC%% *}

command -v "$CC_BIN" >/dev/null 2>&1 || {
    echo "test_wifi_mock: no host compiler ($CC_BIN)" >&2
    exit 1
}

FLAGS="-std=c99 -Wall -Wextra -Wno-unused-parameter -Wno-typedef-redefinition"
# The mock declares its libc/libdbus entry points by hand in the guest's
# -nostdlib style; -Wno-builtin-requires-header/-Wno-... keep the host compiler
# quiet about that style rather than changing the guest source for the test.
HOSTONLY="-Wno-builtin-requires-header"

echo "== syntax: guest translation unit (the file the ARM build compiles)"
# shellcheck disable=SC2086
$CC $FLAGS $HOSTONLY -fsyntax-only "$SRC"

if [ "${1:-}" = "--syntax" ]; then
    echo "test_wifi_mock: syntax OK (no firmware touched; nothing built for ARM)"
    exit 0
fi

echo "== build+run: host recorder test (reply signatures)"
# shellcheck disable=SC2086
$CC $FLAGS $HOSTONLY -I "$ROOT/tests" -o "$OUT" "$TEST" || {
    echo "test_wifi_mock: build failed" >&2
    exit 1
}
# The mock's stderr markers are the point of the guest build but noise here;
# the test's own verdict goes to stdout.
"$OUT" 2>/dev/null
