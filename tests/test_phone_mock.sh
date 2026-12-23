#!/bin/sh
# Host-side (OFFLINE) recorder test for emulator-rt/guest-src/nac_phone_mock.c.
# Same pattern as tests/test_wifi_mock.sh: no QEMU, no gate, no firmware write.
set -eu
ROOT=$(CDPATH= cd -- "$(dirname "$0")/.." && pwd)
SRC="$ROOT/emulator-rt/guest-src/nac_phone_mock.c"
OUT="${TMPDIR:-/tmp}/test_phone_mock"
CC=${CC:-cc}
CC_BIN=${CC%% *}
command -v "$CC_BIN" >/dev/null 2>&1 || {
    echo "test_phone_mock: no host compiler ($CC_BIN)" >&2
    exit 1
}
# shellcheck disable=SC2086
$CC -std=c99 -Wall -Wextra -Wno-unused-parameter \
    -I "$ROOT/tests" -o "$OUT" "$ROOT/tests/test_phone_mock.c" || {
    echo "test_phone_mock: build failed" >&2
    exit 1
}
"$OUT" 2>/dev/null
