#!/bin/sh
# Build a local qemu-system-arm with the i.MX6 GPT clock fix (3 MHz).
#
# Why: the Wave-4 vendor kernel drives the GPT from clock source 2 but
# assumes 3 MHz; stock QEMU feeds it CLK_IPG_HIGH (~66 MHz on sabrelite),
# so guest time runs ~40x fast and every in-guest timeout expires early
# (measured 38x-46x, notes/re/gpt-clock-audit-2026-12-12.md; upstream
# reference mxtpasontop/psa_NAC-emulator commit cca5b766). The fix is one
# line in hw/timer/imx_gpt.c, carried as tools/patches/qemu-imx6-gpt-3mhz.patch
# and applied here at build time: imx6_gpt_clocks[2] CLK_IPG_HIGH ->
# CLK_HIGH_DIV (reference clock / 8 = 3 MHz), exactly what the kernel's
# "sched_clock: 32 bits at 3000kHz" assumes.
#
# Host-only: this script builds a private QEMU binary. It never touches
# firmware/, never writes the shipped images, and never runs QEMU. Running
# the built binary stays behind tools/qemu_gate.sh as always.
#
# Usage:
#   sh tools/build_qemu_gpt3mhz.sh                 # clone/configure/build
#   sh tools/build_qemu_gpt3mhz.sh --dry-run       # print the plan, do nothing
#
# Options (env fallback -> flag wins):
#   QEMU_SRC    source checkout  (default /tmp/qemu-gpt3mhz-src; --src)
#   QEMU_TAG    tag to build     (default: tag matching host
#                                 qemu-system-arm --version, e.g. v11.1.4,
#                                 falling back to v<major>.<minor>.0; --tag)
#   QEMU_DEST   output dir       (default $HOME/nac-qemu-gpt3mhz; --dest)
#   QEMU_JOBS   make -j          (default: hw.ncpu or nproc; --jobs)
#   QEMU_REPO_URL  clone source  (default QEMU gitlab; --repo-url)
#
# After a successful build the script prints the exact gated invocation
# for tools/bench_boot.py and tools/six_tile_witness.py.
set -eu

SELF_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
PATCH="$SELF_DIR/patches/qemu-imx6-gpt-3mhz.patch"

usage() {
    sed -n '2,32p' "$0"
}

DRY_RUN=0
SRC=${QEMU_SRC:-/tmp/qemu-gpt3mhz-src}
DEST=${QEMU_DEST:-$HOME/nac-qemu-gpt3mhz}
TAG=${QEMU_TAG:-}
JOBS=${QEMU_JOBS:-}
REPO_URL=${QEMU_REPO_URL:-https://gitlab.com/qemu-project/qemu.git}

while [ $# -gt 0 ]; do
    case $1 in
        --dry-run) DRY_RUN=1 ;;
        --src) [ $# -ge 2 ] || { echo "build_qemu_gpt3mhz: $1 needs a value" >&2; exit 2; }; SRC=$2; shift ;;
        --dest) [ $# -ge 2 ] || { echo "build_qemu_gpt3mhz: $1 needs a value" >&2; exit 2; }; DEST=$2; shift ;;
        --tag) [ $# -ge 2 ] || { echo "build_qemu_gpt3mhz: $1 needs a value" >&2; exit 2; }; TAG=$2; shift ;;
        --jobs) [ $# -ge 2 ] || { echo "build_qemu_gpt3mhz: $1 needs a value" >&2; exit 2; }; JOBS=$2; shift ;;
        --repo-url) [ $# -ge 2 ] || { echo "build_qemu_gpt3mhz: $1 needs a value" >&2; exit 2; }; REPO_URL=$2; shift ;;
        --help|-h) usage; exit 0 ;;
        *) echo "build_qemu_gpt3mhz: unknown option: $1" >&2; usage >&2; exit 2 ;;
    esac
    shift
done

if [ ! -f "$PATCH" ]; then
    echo "build_qemu_gpt3mhz: patch not found: $PATCH" >&2
    exit 1
fi

# Resolve the default tag from the host qemu-system-arm --version so the
# local build matches the binary the rest of the evidence was taken with.
if [ -z "$TAG" ]; then
    if HOST_BIN=$(command -v qemu-system-arm 2>/dev/null); then
        HOST_VER=$("$HOST_BIN" --version | head -n 1 \
            | sed 's/.*version \([0-9][0-9]*\.[0-9][0-9]*\(\.[0-9][0-9]*\)\{0,1\}\).*/\1/')
        case $HOST_VER in
            ''|*[!0-9.]*) HOST_VER= ;;
        esac
    fi
    if [ -n "${HOST_VER:-}" ]; then
        TAG="v$HOST_VER"
    else
        TAG=v11.1.0
        echo "build_qemu_gpt3mhz: host qemu-system-arm not found; defaulting to $TAG" >&2
    fi
fi

# Point releases can lag on the mirror; if the exact tag is missing fall
# back to the x.y.0 release of the same minor.
FALLBACK_TAG=
case $TAG in
    v[0-9]*.[0-9]*.[0-9]*)
        BASE=${TAG%.*}
        [ "$BASE" = "$TAG" ] || FALLBACK_TAG="$BASE.0"
        ;;
esac

if [ -z "$JOBS" ]; then
    if N=$(sysctl -n hw.ncpu 2>/dev/null); then JOBS=$N
    elif N=$(nproc 2>/dev/null); then JOBS=$N
    else JOBS=4
    fi
fi

BUILD_DIR="$SRC/build-arm"
BIN="$DEST/qemu-system-arm"

CLONE_CMD="git clone --depth 1 --branch $TAG $REPO_URL $SRC"
CHECKOUT_CMD="git -C $SRC fetch --depth 1 origin tag $TAG && git -C $SRC checkout -q $TAG"
APPLY_CMD="git -C $SRC apply $PATCH"
CONFIGURE_CMD="mkdir -p $BUILD_DIR && cd $BUILD_DIR && $SRC/configure --target-list=arm-softmmu"
MAKE_CMD="make -C $BUILD_DIR -j$JOBS qemu-system-arm"
INSTALL_CMD="mkdir -p $DEST && cp $BUILD_DIR/qemu-system-arm $BIN"

echo "build_qemu_gpt3mhz: plan"
echo "  src:     $SRC"
echo "  tag:     $TAG (fallback $FALLBACK_TAG)"
echo "  patch:   $PATCH"
echo "  dest:    $BIN"
echo "  jobs:    $JOBS"
echo "  steps:"
echo "    1. $CLONE_CMD   (or $CHECKOUT_CMD if $SRC already exists)"
echo "    2. $APPLY_CMD"
echo "    3. $CONFIGURE_CMD"
echo "    4. $MAKE_CMD"
echo "    5. $INSTALL_CMD"

print_invocation() {
    echo
    echo "Run it behind the gate (snapshot=on, never outside tools/qemu_gate.sh):"
    echo
    echo "  NAC_QEMU=\"$BIN\" sh tools/qemu_gate.sh \\"
    echo "      python3 tools/bench_boot.py --label gpt3mhz --env NAC_RT_SMP=4 --deadline 2400"
    echo
    echo "  NAC_QEMU=\"$BIN\" sh tools/qemu_gate.sh \\"
    echo "      python3 tools/six_tile_witness.py --mode combined --skip-build --headless"
}

if [ "$DRY_RUN" = 1 ]; then
    echo
    echo "build_qemu_gpt3mhz: dry-run, nothing was cloned, patched or built"
    print_invocation
    exit 0
fi

# 1. Source checkout: clone fresh, or reuse/fetch an existing one.
if [ -d "$SRC/.git" ]; then
    if git -C "$SRC" rev-parse -q --verify "refs/tags/$TAG" >/dev/null 2>&1; then
        git -C "$SRC" checkout -q "$TAG"
    else
        git -C "$SRC" fetch --depth 1 origin tag "$TAG"
        git -C "$SRC" checkout -q "$TAG"
    fi
else
    mkdir -p "$(dirname "$SRC")"
    if ! git clone --depth 1 --branch "$TAG" "$REPO_URL" "$SRC" 2>&1; then
        if [ -n "$FALLBACK_TAG" ]; then
            echo "build_qemu_gpt3mhz: tag $TAG not found; retrying with $FALLBACK_TAG" >&2
            git clone --depth 1 --branch "$FALLBACK_TAG" "$REPO_URL" "$SRC"
        else
            echo "build_qemu_gpt3mhz: clone of $REPO_URL at $TAG failed" >&2
            exit 1
        fi
    fi
fi

# 2. The one-line GPT fix. Idempotent: skip when already applied.
if git -C "$SRC" apply --check "$PATCH" 2>/dev/null; then
    git -C "$SRC" apply "$PATCH"
    echo "build_qemu_gpt3mhz: applied $PATCH"
else
    echo "build_qemu_gpt3mhz: patch already applied (or does not apply) in $SRC"
fi

# 3./4. Out-of-tree configure + build, arm-softmmu only.
mkdir -p "$BUILD_DIR"
if [ ! -x "$BUILD_DIR/config.status" ] && [ ! -f "$BUILD_DIR/Makefile" ]; then
    (cd "$BUILD_DIR" && "$SRC/configure" --target-list=arm-softmmu)
fi
make -C "$BUILD_DIR" -j"$JOBS" qemu-system-arm

# 5. Install the binary into the user-chosen output dir.
mkdir -p "$DEST"
cp "$BUILD_DIR/qemu-system-arm" "$BIN"

"$BIN" --version | head -n 1

print_invocation
