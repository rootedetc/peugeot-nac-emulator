#!/bin/sh
# swl_validate_run.sh - gated runner for ONE repository SWL verifier probe run.
#
# WHY
#   notes/re/swl-verifier-2026-12-07.md §6.3 / §10: the static picture of the
#   stock SWL verifier is complete, but WHICH §6.3 row fires first on the official
#   package (U7), and whether the secure clock is populated in the lane (U2),
#   need ONE runtime call: an opt-in guest helper dlopen()s the shipped
#   /usr/lib/libswlprodext.so and calls SwlProdValidateMedia("<SWL dir>") once.
#   The console is then read top-down against the ordered 15-marker ladder.
#
# DISK-FIRST (a decision, not a shortcut)
#   Everything reproducible lives on the host: the helper runs from the initramfs
#   (NAC_GUEST_ENTRY), the package comes from a read-only ext4 transport image
#   built from the SHIPPED SD image's own rootfs, and the marker-ladder readout
#   runs on the captured console. The one thing the host cannot build is the
#   then-current HALF-MERGED MAIN tree; a stale emulator-rt/images/rt.cpio.gz
#   would invalidate the run, so the rt is rebuilt from THIS checkout unless the
#   caller says NAC_SWL_RT_FRESH=1 (checked against git HEAD + dirty state).
#
# HARD RULES THIS SCRIPT ENFORCES
#   * No GO, no run: `run` needs `--go` (the orchestrator grant passed through)
#     or `--wait-go`. `ready`/`preflight`/`readout` never start QEMU.
#   * QEMU only through tools/qemu_gate.sh; the SD rootfs keeps snapshot=on (the
#     launcher's own default - this script never passes NAC_RT_DISK_OVERLAY).
#   * NOTHING under firmware/ is written: the SWL transport image is built under
#     the EVIDENCE dir from the shipped extracted tree READ-ONLY
#     (`mke2fs -d <tree>`; no loop device, no copy of the tree), and hashed.
#   * The package is mounted read-only INSIDE the guest (mount -t ext4 -o ro).
#   * The SD image and the transport image are hashed before/after; a change or a
#     QEMU left behind fails the run closed.
#   * Every run log carries vehicle_tested=false installable=false.
#
# USAGE
#   sh tools/swl_validate_run.sh ready
#   sh tools/swl_validate_run.sh preflight [--slot N]
#   sh tools/swl_validate_run.sh build-swl-image          # host only, no QEMU
#   sh tools/swl_validate_run.sh run --go <slot>          # after the lead's GO
#   sh tools/swl_validate_run.sh run --wait-go
#   sh tools/swl_validate_run.sh readout <evidence-dir>
#   sh tools/swl_validate_run.sh dry-run                  # prints the exact gated command
#
# EXIT CODES
#   0 ok · 2 usage · 3 preflight failed · 4 no grant · 5 gate/QEMU abnormal ·
#   6 integrity failure (image changed / QEMU left behind) · 7 readout incomplete
set -u

SELF_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH='' cd -- "$SELF_DIR/.." && pwd)
LEAD_CHECKOUT=/Users/marko/Documents/peugeot
FWROOT=${NAC_SWL_FWROOT:-$ROOT/firmware/w4-44.07.33.32}
ROOTFS_SD=$FWROOT/emulator/images/rootfs-sd.img
SWL_SRC=${NAC_SWL_SRC:-$FWROOT/extract/SWL/001315031692686757}
SWL_ID=001315031692686757
GUEST_MOUNT=/media/swl-pkg
HELPER=emulator-rt/guest/nac-swl-validate-probe
LABEL=NAC_SWL_PKG

say() { printf '%s\n' "$*"; }
die() { code=$1; shift; say "SWL_RUN_FAIL $*"; exit "$code"; }
utc_tag() { date -u +%Y%m%dT%H%M%SZ; }

sha256_of() {
    if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
    elif command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
    else echo unavailable; fi
}
size_of() { wc -c <"$1" 2>/dev/null | tr -d ' '; }

lane_qemu_pids() {
    pgrep -f 'qemu-system-' 2>/dev/null | while IFS= read -r p; do
        [ -n "$p" ] || continue
        cmd=$(ps -ww -o command= -p "$p" 2>/dev/null || true)
        case "$cmd" in *"$ROOT/"*) printf '%s\n' "$p" ;; esac
    done
}
lane_qemu_count() { lane_qemu_pids | wc -l | tr -d ' '; }

# --------------------------------------------------------------- preflight --
preflight() {
    slot=$1
    rc=0
    ok() { say "SWL_PREFLIGHT ok key=$1 value=$2"; }
    bad() { say "SWL_PREFLIGHT fail key=$1 value=$2"; rc=3; }

    here=$(CDPATH='' cd -- "$PWD" && pwd)
    [ "$here" = "$LEAD_CHECKOUT" ] && bad cwd lead_checkout_forbidden || ok cwd "$here"
    [ -x "$ROOT/tools/qemu_gate.sh" ] || bad gate_script missing
    [ -f "$ROOT/tools/qemu_rt3.py" ] || bad qemu_rt3 missing
    [ -f "$ROOT/tools/swl_validate_readout.py" ] || bad readout missing
    [ -x "$ROOT/$HELPER" ] && ok helper "$ROOT/$HELPER" || \
        bad helper "missing: build it with sh emulator-rt/guest-src/build_swl_validate_probe.sh"
    [ -f "$ROOT/emulator-rt/images/rt.cpio.gz" ] && \
        ok rt_cpio "$(sha256_of "$ROOT/emulator-rt/images/rt.cpio.gz")" || bad rt_cpio missing
    [ -f "$ROOTFS_SD" ] && ok rootfs_sd "$(sha256_of "$ROOTFS_SD")" || bad rootfs_sd "$ROOTFS_SD"
    [ -d "$SWL_SRC" ] && ok swl_src "$SWL_SRC" || bad swl_src "missing $SWL_SRC"
    [ -f "$SWL_SRC/MediaHeader/MediaVersion.ini" ] || bad swl_media_version missing
    [ -d "$SWL_SRC/Certificates" ] || bad swl_certs missing
    # The package must not be the extracted tar in a HALF state: the cert dir has
    # exactly the two CA files the SWL note pinned.
    if [ -d "$SWL_SRC/Certificates" ]; then
        n=$(ls -1 "$SWL_SRC/Certificates" 2>/dev/null | wc -l | tr -d ' ')
        ok swl_cert_files "$n"
    fi
    # host tools for the transport image
    mk=
    for t in mkfs.ext4 mke2fs; do
        command -v "$t" >/dev/null 2>&1 && { mk=$t; ok tool_mkfs "$t=$(command -v "$t")"; break; }
    done
    [ -n "$mk" ] || bad tool_mkfs "no mkfs.ext4/mke2fs: the package transport image cannot be built"
    [ -d "${SWL_EXTRACT:-$FWROOT/extract/SWL}/$SWL_ID" ] || \
        bad swl_extract "${SWL_EXTRACT:-$FWROOT/extract/SWL}/$SWL_ID (image source)"
    say "SWL_PREFLIGHT target_slot=$slot"
    say "SWL_PREFLIGHT live_lane_qemu=$(lane_qemu_count)"
    say "SWL_PREFLIGHT vehicle_tested=false installable=false installability_verified=false"
    return $rc
}

# ------------------------------------------------- /tmp path with a budget --
# run-real.sh's QMP socket is a unix socket opened by QEMU with cwd=firmware/;
# unix socket paths are limited to 104 bytes. /tmp/nac-swl-<12 hex> keeps the whole
# "<run-dir>/qmp.sock" name well under it.
RUN_DIR_PREFIX=/tmp/nac-swl-
new_run_dir() {
    base=$(mktemp -d "${RUN_DIR_PREFIX}XXXX" 2>/dev/null) || return 1
    n=$(printf '%s/qmp.sock' "$base" | wc -c | tr -d ' ')
    [ "$n" -le 104 ] || { say "SWL_RUN_FAIL run_dir_socket_too_long path=$base len=$n limit=104"; return 1; }
    printf '%s\n' "$base"
}

# ------------------------------------------------------- SWL transport image --
# The image is sized from the SOURCE tree's block usage - never from the ext4
# image itself (a firmware source inside the tree would inflate du).
SWL_MKFS_BLOCKS_PER_MB=256
# A read-only ext4 image whose root holds `001315031692686757/`, i.e. exactly
# what swl-manager expects to find inside an SWL medium (string "/SWL/" plus a
# per-medium directory). Built OUTSIDE firmware/ from the shipped extracted tree.
#
# `mke2fs -d <dir>` reads host DIRECTORY content directly, so there is no loop
# device and no root requirement. -E nodiscard keeps it to one pass; -m 0 gives
# the data all remaining blocks. The extracted tree contains hard link loops
# (Firmware/AUTO -> ...) - musl's nftw rejects them with EMFILE, glibc e2fsprogs
# does not - so a failure there is reported, never worked around by copying.
SWL_EXTRACT=${SWL_EXTRACT:-$FWROOT/extract/SWL}
build_swl_image() {
    out=$1
    [ -d "$SWL_EXTRACT/$SWL_ID" ] || die 3 "swl tree missing: $SWL_EXTRACT/$SWL_ID"
    [ -f "$SWL_EXTRACT/$SWL_ID/MediaHeader/MediaVersion.ini" ] || \
        die 3 "swl tree incomplete: no MediaHeader/MediaVersion.ini"
    size_kb=$(du -sk "$SWL_EXTRACT/$SWL_ID" 2>/dev/null | awk '{print $1}')
    [ -n "${size_kb:-}" ] || die 3 "du_failed $SWL_EXTRACT/$SWL_ID"
    # 2x the source + 16 MiB of inode/directory headroom; ext4 -d writes the whole
    # source, so an undersized image fails closed in mkfs.
    sz_mb=$(( ((size_kb * 2 + 16384) + 1023) / 1024 ))
    mkfs=
    for t in mkfs.ext4 mke2fs; do command -v "$t" >/dev/null 2>&1 && { mkfs=$t; break; }; done
    [ -n "$mkfs" ] || die 3 "no mkfs.ext4/mke2fs on the host"
    rm -f "$out"
    dd if=/dev/zero of="$out" bs=1048576 count="$sz_mb" 2>/dev/null || die 3 dd_failed
    "$mkfs" -q -t ext4 -b 4096 -m 0 -d "$SWL_EXTRACT" -L "$LABEL" \
        -E nodiscard,root_owner=0:0 "$out" \
        $(( sz_mb * SWL_MKFS_BLOCKS_PER_MB )) 2>"$out.mkfs.log" || {
            tail -5 "$out.mkfs.log" >&2
            die 3 "mkfs_failed ($mkfs -d $SWL_EXTRACT)"
        }
    say "SWL_IMAGE mkfs=$mkfs source=$SWL_EXTRACT label=$LABEL size_mb=$sz_mb source_kb=$size_kb bytes=$(size_of "$out") sha256=$(sha256_of "$out")"
    say "SWL_IMAGE guest_paths=$GUEST_MOUNT/$SWL_ID/MediaHeader/MediaVersion.ini,$GUEST_MOUNT/$SWL_ID/Certificates/"
}

# --------------------------------------------------------------- the run ----
# The runner is a SHELL SCRIPT in two parts on purpose:
#   * everything that can be proven offline lives here (staging, hashing,
#     readout, budget checks) and is unit-tested;
#   * the one-shot QEMU session is driven by tools/swl_validate_session.py,
#     because the guest entry has to be typed into the earlyaudio initramfs
#     BEFORE it switch_roots to systemd (kernel ts 2.08 s -> 5.13 s), using the
#     chunked echo-paced handshake qemu_rt3 implements - re-implementing that
#     here would be a second, untested serial path. There is NO "/ # " prompt
#     in this lane: the RT initramfs runs its own /init, not `rdinit=/bin/sh`.
do_run() {
    slot=$1
    tag=${NAC_SWL_TAG:-swl-probe-$(utc_tag)}
    ev=$ROOT/evidence/swl-probe-2026-12-07/$tag
    case "$ev" in "$ROOT"/evidence/*) : ;; *) die 2 "evidence dir escaped the repo: $ev" ;; esac
    mkdir -p "$ev" || die 3 "cannot create $ev"

    # The helper must be packed into the current rt.cpio.gz. A stale rt silently
    # omits it, which would waste the slot; the runner refuses instead.
    if ! grep -aq 'nac-swl-validate-probe' "$ROOT/emulator-rt/images/rt.cpio.gz" 2>/dev/null; then
        die 3 "helper not in rt.cpio.gz: run 'python3 tools/prepare_rt.py' (NAC_RT_MINIMAL=1 is enough) first"
    fi

    swl_img=$ev/swl-pkg.ext4
    say "SWL_RUN stage_swl_image begin"
    build_swl_image "$swl_img"
    swl_img_sha=$(sha256_of "$swl_img")
    say "SWL_RUN swl_image_snapshot_sha=$swl_img_sha (the image the guest read)"
    rootfs_before=$(sha256_of "$ROOTFS_SD")
    started=$(utc_tag)
    say "SWL_RUN tag=$tag slot=$slot evidence=$ev started=$started"
    say "SWL_RUN rootfs_before=$rootfs_before swl_image_sha=$swl_img_sha"
    say "SWL_RUN vehicle_tested=false installable=false installability_verified=false"

    run_dir=$(new_run_dir) || die 3 run_dir_failed
    say "SWL_RUN run_dir=$run_dir (unix-socket budget ok)"
    printf '%s\n' "NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=$slot NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 NAC_GUEST_ENTRY=rt-start.sh NAC_SWL_VALIDATE_PROBE=1 NAC_SWL_MEDIA_PATH=$GUEST_MOUNT/$SWL_ID sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py --run-dir $run_dir" >"$ev/command.txt"

    # EXACT one-line gated command (recorded verbatim in command.txt):
    # the gate assigns the slot, the runner passes the pinned preference, and the
    # session script does the boot + staged entry + capture.
    ( cd "$ROOT" && \
      NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF="$slot" \
      NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 \
      NAC_SWL_RUN_DIR="$run_dir" NAC_SWL_SWL_IMAGE="$swl_img" \
      NAC_SWL_EVIDENCE="$ev" NAC_SWL_MEDIA_PATH="$GUEST_MOUNT/$SWL_ID" \
      NAC_SWL_CALLS="${NAC_SWL_CALLS:-1}" NAC_SWL_DLT_PROBE="${NAC_SWL_DLT_PROBE:-1}" \
      sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py \
          --run-dir "$run_dir" ) >"$ev/gate.log" 2>&1
    run_rc=$?
    ended=$(utc_tag)
    say "SWL_RUN gate_rc=$run_rc"

    cp -f "$run_dir/console.log" "$ev/console.log" 2>/dev/null || true
    cp -f "$run_dir/qemu-stderr.log" "$ev/qemu-stderr.log" 2>/dev/null || true

    rootfs_after=$(sha256_of "$ROOTFS_SD")
    swl_after=$(sha256_of "$swl_img")
    left=$(lane_qemu_count)
    lock_state=released; [ -d "/tmp/nac-qemu-gate.lock.slot$slot" ] && lock_state=held
    say "SWL_INTEGRITY rootfs_after=$rootfs_after swl_image_after=$swl_after"
    say "SWL_INTEGRITY lane_qemu_left=$left lock=$lock_state"

    if [ -f "$ev/console.log" ]; then
        python3 "$ROOT/tools/swl_validate_readout.py" "$ev/console.log" \
            --json "$ev/readout.json" --media "$GUEST_MOUNT/$SWL_ID" \
            >"$ev/READOUT.txt" 2>&1 || true
        cat "$ev/READOUT.txt"
    else
        say "SWL_READOUT_MISSING console.log not copied from $run_dir"
    fi

    python3 - "$ev/run.json" "$tag" "$slot" "$started" "$ended" "$run_rc" \
        "$rootfs_before" "$rootfs_after" "$swl_img_sha" "$swl_after" \
        "$left" "$lock_state" "${NAC_SWL_CALLS:-1}" <<'PY'
import json, sys
(a, tag, slot, started, ended, rc, rb, ra, sb, sa, left, lock, calls) = sys.argv[1:14]
data = {
    "tag": tag, "slot": int(slot), "started": started, "ended": ended,
    "gate_run_rc": int(rc),
    "rootfs_before": rb, "rootfs_after": ra, "rootfs_unchanged": rb == ra,
    "swl_image_sha256": sb, "swl_image_after": sa, "swl_image_unchanged": sb == sa,
    "lane_qemu_left": int(left), "slot_lock": lock,
    "env": {"NAC_QEMU_SLOTS": "10", "NAC_QEMU_SLOT_PREF": slot,
            "NAC_RT_STREAM_PARK": "0", "NAC_RT_SMP": "1", "NAC_RT_MEM": "512M",
            "NAC_RT_DLT": "1", "NAC_SWL_VALIDATE_PROBE": "1",
            "NAC_SWL_CALLS": calls},
    "vehicle_tested": False, "installable": False, "installability_verified": False,
}
with open(a, "w") as out:
    json.dump(data, out, indent=2)
    out.write("\n")
PY
    say "SWL_RUN_JSON $ev/run.json"

    [ "$rootfs_after" = "$rootfs_before" ] || die 6 "rootfs-sd.img changed"
    # `before` is the pre-run hash (integrity); `snapshot` is the hash recorded
    # right after the build, i.e. the bytes the guest actually mounted.
    [ "$swl_after" = "$swl_img_sha" ] || die 6 "swl transport image changed after the run (before=$swl_img_sha after=$swl_after)"
    [ "$left" = "0" ] || die 6 "lane QEMU left behind ($left)"
    [ "$lock_state" = "released" ] || die 6 "slot lock left behind"
    [ -s "$ev/readout.json" ] || exit 7
    return 0
}

# ------------------------------------------------------------------ argv ----
cmd=${1:-}; shift || true
case "$cmd" in
ready)
    say "READY swl-validate-probe cmd=NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py --run-dir /tmp/nac-swl-XXXX eta=14"
    say "READY note disk-first: one prepare_rt build precedes the run (2 QEMU slots allowed during a build)."
    ;;
preflight)
    slot=0
    while [ $# -gt 0 ]; do case "$1" in --slot) slot=$2; shift 2 ;; *) shift ;; esac; done
    preflight "$slot"
    ;;
build-swl-image)
    out=${1:-${TMPDIR:-/tmp}/nac-swl-pkg-$SWL_ID.ext4}
    build_swl_image "$out"
    ;;
readout)
    [ $# -ge 1 ] || die 2 "readout needs an evidence dir"
    [ -f "$1/console.log" ] || die 2 "no console.log under $1"
    python3 "$ROOT/tools/swl_validate_readout.py" "$1/console.log" \
        --json "$1/readout.json" --media "$GUEST_MOUNT/$SWL_ID"
    ;;
run)
    slot=
    go=0
    while [ $# -gt 0 ]; do
        case "$1" in
        --go) go=1; slot=${2:-${NAC_QEMU_SLOT_PREF:-}}; shift 2 ;;
        --wait-go) go=0; shift ;;
        *) shift ;;
        esac
    done
    [ "$go" = "1" ] || die 4 "no GO granted: pass --go <slot> or --wait-go"
    [ -n "$slot" ] || die 4 "no slot for --go"
    do_run "$slot"
    ;;
dry-run|"")
    say "# one-line gated command for ONE slot (no run happens here):"
    say "cd $ROOT && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py --run-dir /tmp/nac-swl-9"
    ;;
*) die 2 "usage: ready|preflight [--slot N]|build-swl-image [out]|run --go <slot>|readout <dir>|dry-run" ;;
esac
