#!/bin/sh
# nav_strace_run.sh - gated runner for the B5 nav data-open observation.
#
# WHY
#   Board §7.11b: the real NDS dataset staged read-only at /media/nav/map does
#   NOT clear NavKitApp's rc=139; the crash anchor is libNavKit.NDS.so+0x38f8b2cc
#   (null ILocationStorage* dependency).  W10 §7 asks for the syscall-level
#   answer: did openat("/media/nav/map/ROOT.NDS") happen, with what result, who
#   populates the NRemoting registry slot 0 for ILocationStorage, and was
#   /run/navkit created.  This script is that run, under the fleet rules.
#
# HARD RULES THIS SCRIPT ENFORCES
#   * No GO, no run.  `run` needs `--go <1|2|3>` (an orchestrator grant the
#     operator passes through) or `--wait-go` (blocks until $NAC_GO_FILE holds
#     a `GO slot=<n>` line).  `ready` never runs anything.
#   * QEMU only through tools/qemu_gate.sh; snapshot=on stays the launcher's;
#     the map image is attached read-only by the owner wrapper itself.
#   * In-lane evidence only: SIX_EVIDENCE is forced under $PWD/evidence/ and the
#     script refuses to run with the lead checkout as cwd (§7.3 hygiene rule).
#   * The SD rootfs and the map transport image are hashed before/after and the
#     run fails closed if either changed.
#   * strace is absent from the SD rootfs (proved offline by
#     tools/nav_rootfs_probe.py).  The observation therefore rides an opt-in
#     LD_PRELOAD open/openat spy (emulator-rt/guest-src/nac_nav_open_spy.c),
#     built into the guest runtime.  No shipped byte is edited.
#
# USAGE
#   sh tools/nav_strace_run.sh ready
#   sh tools/nav_strace_run.sh preflight [--slot N]
#   sh tools/nav_strace_run.sh build          # spy + runtime (needs a grant too)
#   sh tools/nav_strace_run.sh run --go 2     # after the orchestrator says GO
#   sh tools/nav_strace_run.sh run --wait-go  # or wait for the mailbox line
#   sh tools/nav_strace_run.sh readout <evidence-dir>
#
# ENV
#   NAC_GO_FILE        grant mailbox (default ~/.nac-go/nav-strace.txt)
#   NAC_GO_WAIT_SECS   --wait-go poll budget (default 7200)
#   NAC_OWNER_MAP_DIR  owner map staging dir (default ~/nac-owner-map-w4)
#   NAV_STRACE_TAG     evidence subdir tag (default nav-strace-<utc>)
#   SIX_DEADLINE       witness deadline (default 2400, as W16 used)
#
# EXIT CODES
#   0 ok · 2 usage · 3 preflight failed · 4 no grant · 5 gate/QEMU abnormal ·
#   6 integrity failure (image changed / QEMU left behind) · 7 readout incomplete
set -u

SELF_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH='' cd -- "$SELF_DIR/.." && pwd)
LEAD_CHECKOUT=/Users/marko/Documents/peugeot

say() { printf '%s\n' "$*"; }
die() { code=$1; shift; say "NAV_STRACE_FAIL $*"; exit "$code"; }

sha256_of() {
    if command -v shasum >/dev/null 2>&1; then
        shasum -a 256 "$1" | awk '{print $1}'
    elif command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$1" | awk '{print $1}'
    else
        echo "unavailable"
    fi
}

qemu_count() {
    pgrep -f 'qemu-system-' 2>/dev/null | wc -l | tr -d ' '
}

# Only QEMUs started from THIS worktree are this lane's. Up to three lanes run
# concurrently (fleet rule), so a global pgrep after a good run would flag the
# other lanes' guests as a leak. The qemu_rt3 argv carries -kernel/-initrd
# paths under this worktree, so the ROOT prefix is the lane discriminator.
lane_qemu_pids() {
    pgrep -f 'qemu-system-' 2>/dev/null | while IFS= read -r p; do
        [ -n "$p" ] || continue
        # -ww: never truncate the argv to the terminal width; the -kernel path
        # that identifies this lane can be far into a long QEMU command line.
        cmd=$(ps -ww -o command= -p "$p" 2>/dev/null || true)
        case "$cmd" in
        *"$ROOT/"*) printf '%s\n' "$p" ;;
        esac
    done
}

lane_qemu_count() { lane_qemu_pids | wc -l | tr -d ' '; }

utc_tag() { date -u +%Y%m%dT%H%M%SZ; }

OWNER_DIR=${NAC_OWNER_MAP_DIR:-$HOME/nac-owner-map-w4}
OWNER_QEMU=$OWNER_DIR/qemu-owner-map.sh
OWNER_IMG=$OWNER_DIR/nac-owner-map-w4.ext4
ROOTFS=$ROOT/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
SPY_SO=$ROOT/emulator-rt/guest/libNacNavOpenSpy.so
SPY_SRC=$ROOT/emulator-rt/guest-src/nac_nav_open_spy.c
RT_CPIO=$ROOT/emulator-rt/images/rt.cpio.gz

# ---------------------------------------------------------------- preflight --
# Usage: preflight <slot|0>
preflight() {
    slot=$1
    rc=0
    ok() { say "NAV_PREFLIGHT ok key=$1 value=$2"; }
    bad() { say "NAV_PREFLIGHT fail key=$1 value=$2"; rc=3; }

    here=$(CDPATH='' cd -- "$PWD" && pwd)
    if [ "$here" = "$LEAD_CHECKOUT" ]; then
        bad cwd lead_checkout_forbidden
    else
        say "NAV_PREFLIGHT host_class=$(uname -s)/$(uname -m) qemu=$(command -v qemu-system-arm || echo missing)"
        ok cwd "$here"
    fi
    say "NAV_PREFLIGHT target_slot=$slot"
    say "NAV_PREFLIGHT live_qemu=$(qemu_count)"
    for s in 1 2 3; do
        l=/tmp/nac-qemu-gate.lock.slot$s
        if [ -d "$l" ] && [ -f "$l/pid" ]; then
            p=$(cat "$l/pid" 2>/dev/null || true)
            if [ -n "${p:-}" ] && kill -0 "$p" 2>/dev/null; then
                say "NAV_PREFLIGHT slot_lock slot=$s pid=$p state=held"
            else
                say "NAV_PREFLIGHT slot_lock slot=$s pid=${p:-?} state=stale"
            fi
        fi
    done

    [ -x "$ROOT/tools/qemu_gate.sh" ] || bad gate_script missing
    [ -f "$ROOT/tools/six_tile_witness.py" ] || bad witness missing
    grep -q 'NAC_RT_OWNER_MAP' "$ROOT/tools/six_tile_witness.py" 2>/dev/null &&
        ok owner_map_hook present ||
        bad owner_map_hook "missing: needs 796fdf1+13cfbe2 (zeron/orch-nav-fdt)"
    grep -q 'NAC_RT_NAV_OPEN_SPY' "$ROOT/emulator-rt/guest/nac-tile-apps.sh" 2>/dev/null &&
        ok spy_hook present || bad spy_hook "missing in emulator-rt/guest/nac-tile-apps.sh"
    # The merge with the map-staging lane must keep the whole chain: the boot
    # script persists the switches, the evidence mode prints both the FDT
    # A/B/C counts and the spy log, and the classifier exists.
    grep -q 'nac_tile_diag_write' "$ROOT/emulator-rt/guest/hmi-start.sh" 2>/dev/null &&
        [ -f "$ROOT/emulator-rt/guest/nac-tile-diag-env.sh" ] &&
        ok spy_diag_env persisted || bad spy_diag_env "hmi-start.sh does not use the shared diag-env helper"
    grep -q 'nac_tile_diag_load' "$ROOT/emulator-rt/guest/nac-tile-apps.sh" 2>/dev/null &&
        ok spy_diag_reader present || bad spy_diag_reader "tile launcher does not load the shared diag env"
    grep -q 'NAC_RT_NAV_STACK_ALL' "$ROOT/emulator-rt/guest/nac-tile-diag-env.sh" 2>/dev/null &&
        grep -q 'nac_tile_diag_write' "$ROOT/emulator-rt/guest/hmi-start.sh" 2>/dev/null &&
        ok nav_stack_all_env persisted || bad nav_stack_all_env "missing from the shared diag-env helper"
    grep -q 'SIX_NAV_SPY' "$ROOT/emulator-rt/guest/nac-evidence.sh" 2>/dev/null &&
        ok spy_evidence present || bad spy_evidence "missing in nac-evidence.sh"
    grep -q 'SIX_NAV_FDT' "$ROOT/emulator-rt/guest/nac-evidence.sh" 2>/dev/null &&
        ok nav_fdt_evidence present || bad nav_fdt_evidence "missing in nac-evidence.sh"
    [ -f "$ROOT/tools/nav_strace_readout.py" ] &&
        ok readout "$ROOT/tools/nav_strace_readout.py" || bad readout missing
    [ -f "$ROOT/emulator-rt/guest/nac-owner-map.sh" ] &&
        ok owner_helper "$ROOT/emulator-rt/guest/nac-owner-map.sh" ||
        bad owner_helper "missing in emulator-rt/guest"
    [ -f "$SPY_SRC" ] && ok spy_source "$SPY_SRC" || bad spy_source missing
    if [ -f "$SPY_SO" ]; then
        ok spy_built "$(sha256_of "$SPY_SO")"
    else
        bad spy_built "missing: sh emulator-rt/guest-src/build_nav_open_spy.sh && NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py"
    fi
    # The host file above is not enough: the guest looks in the packed runtime.
    # A stale rt.cpio.gz silently launches the OLD launcher (the exact
    # spy_not_loaded failure), so require the shared helper and the launcher's
    # spy marker inside the archive the boot will actually use.
    if [ -f "$RT_CPIO" ] &&
       gzip -dc "$RT_CPIO" 2>/dev/null | grep -aq 'nac/nac-tile-diag-env.sh' &&
       gzip -dc "$RT_CPIO" 2>/dev/null | grep -aq 'NAC_TILE_NAV_SPY_MISSING'; then
        ok runtime_nav_spy_wiring current
    else
        bad runtime_nav_spy_wiring "rt.cpio.gz is missing or stale: run build before run"
    fi

    if [ -x "$OWNER_QEMU" ] && [ -f "$OWNER_IMG" ]; then
        ok owner_wrapper "$OWNER_QEMU"
        ok owner_image "$(sha256_of "$OWNER_IMG")"
        grep -q 'readonly=on' "$OWNER_QEMU" &&
            ok owner_image_readonly declared || bad owner_image_readonly "wrapper lacks readonly=on"
        # Hash the image the wrapper ACTUALLY attaches, not just the default
        # path: an owner dir with two images would otherwise pass the
        # before/after check on the wrong file.
        wrap_img=$(sed -n 's/.*file=\([^, ]*\).*/\1/p' "$OWNER_QEMU" 2>/dev/null | head -1)
        if [ -n "${wrap_img:-}" ] && [ "$wrap_img" = "$OWNER_IMG" ]; then
            ok owner_wrapper_image "$wrap_img"
        else
            bad owner_wrapper_image "${wrap_img:-none} != $OWNER_IMG"
        fi
    else
        bad owner_transport "$OWNER_QEMU or $OWNER_IMG missing"
    fi

    # The rule this lane must never break: the firmware SD stays snapshot=on.
    grep -q 'snapshot=on' "$ROOT/tools/qemu_rt3.py" 2>/dev/null &&
        ok rootfs_snapshot declared || bad rootfs_snapshot "snapshot=on missing in qemu_rt3.py"

    if [ -f "$ROOTFS" ]; then
        base=$(sha256_of "$ROOTFS")
        ok rootfs_sha256 "$base"
        python3 "$ROOT/tools/check_rootfs_image.py" >/dev/null 2>&1 &&
            ok rootfs_pinned ok || bad rootfs_pinned "check_rootfs_image.py != expected"
    else
        bad rootfs_image "$ROOTFS missing (restore the boot bundle first)"
    fi

    # strace probe (offline, read-only): decides strace vs the preload spy.
    if python3 "$ROOT/tools/nav_rootfs_probe.py" --no-hash --path /usr/bin/strace \
            >/dev/null 2>&1; then
        ok strace present
        say "NAV_PREFLIGHT mode=strace (launcher wiring not authored; the spy is the documented path)"
    else
        ok strace absent
        say "NAV_PREFLIGHT mode=spy reason=strace_absent"
    fi

    [ -n "${SIX_EVIDENCE:-}" ] && say "NAV_PREFLIGHT six_evidence_env $SIX_EVIDENCE"
    return "$rc"
}

# ------------------------------------------------------------------- grant ---
mailbox_grant() {
    file=$1
    [ -f "$file" ] || return 1
    # last `GO slot=<n>` line wins; only the bare grant counts
    awk '/^GO slot=[1-3][ \t]*$/ { sub(/^GO slot=/, ""); sub(/[ \t]+$/, ""); line=$0 }
         END { if (line != "") print line }' "$file"
}

wait_grant() {
    file=${NAC_GO_FILE:-$HOME/.nac-go/nav-strace.txt}
    budget=${NAC_GO_WAIT_SECS:-7200}
    # progress goes to stderr: stdout is the captured slot number only
    printf '%s\n' "NAV_STRACE_WAIT_GO file=$file budget=${budget}s" >&2
    elapsed=0
    while [ "$elapsed" -lt "$budget" ]; do
        got=$(mailbox_grant "$file" || true)
        if [ -n "${got:-}" ]; then
            printf '%s\n' "NAV_STRACE_GRANT source=mailbox line=$got" >&2
            printf '%s\n' "${got#GO slot=}"
            return 0
        fi
        sleep 5
        elapsed=$((elapsed + 5))
    done
    printf '%s\n' "NAV_STRACE_NO_GO reason=mailbox_timeout file=$file" >&2
    return 1
}

# ------------------------------------------------------------------- build ---
do_build() {
    say "NAV_STRACE_BUILD begin"
    sh "$ROOT/emulator-rt/guest-src/build_nav_open_spy.sh" || die 3 "spy build failed"
    NAC_RT_MINIMAL=1 python3 "$ROOT/tools/prepare_rt.py" || die 3 "prepare_rt failed"
    say "NAV_STRACE_BUILD done spy_sha256=$(sha256_of "$SPY_SO")"
}

# --------------------------------------------------------------------- run ---
do_run() {
    slot=$1
    case "$slot" in 1|2|3) : ;; *) die 2 "bad slot '$slot'" ;; esac

    say "NAV_STRACE_PREFLIGHT begin"
    preflight "$slot" || die 3 "preflight failed (see NAV_PREFLIGHT fail lines)"
    say "NAV_STRACE_PREFLIGHT done"

    tag=${NAV_STRACE_TAG:-nav-strace-$(utc_tag)}
    ev=$ROOT/evidence/nav-2026-12-06/$tag
    case "$ev" in "$ROOT"/evidence/*) : ;; *) die 2 "evidence dir escaped the repo: $ev" ;; esac
    mkdir -p "$ev" || die 3 "cannot create $ev"

    rootfs_before=$(sha256_of "$ROOTFS")
    owner_before=$(sha256_of "$OWNER_IMG")
    started=$(utc_tag)
    # Effective values: the subshell below applies them to the guest command,
    # and run.json must record what actually ran (not a hardcoded guess).
    nav_stack_all=${NAC_RT_NAV_STACK_ALL:-1}
    nav_wait=${NAC_RT_NAV_WAIT_SECS:-60}
    spy_registry=${NAC_RT_NAV_SPY_REGISTRY:-1}
    boot_retries=${SIX_BOOT_RETRIES:-2}
    say "NAV_STRACE_RUN tag=$tag slot=$slot evidence=$ev started=$started"
    say "NAV_STRACE_RUN rootfs_before=$rootfs_before owner_image_before=$owner_before"

    # Exact fleet env for this lane (board §7.2 row 3 / §7.11b step 5) plus the
    # opt-in open spy.  NAC_QEMU_SLOT_PREF pins the granted slot; the gate still
    # enforces capacity and exports NAC_QEMU_SLOT for the port base.
    (
        cd "$ROOT" || exit 1
        SIX_TILES=nav \
        SIX_EVIDENCE="$ev" \
        SIX_DEADLINE="${SIX_DEADLINE:-2400}" \
        SIX_DIAG=1 \
        SIX_TILE_RETRIES="${SIX_TILE_RETRIES:-1}" \
        SIX_BOOT_RETRIES="$boot_retries" \
        NAC_QEMU="$OWNER_QEMU" \
        NAC_QEMU_SLOTS=3 \
        NAC_QEMU_SLOT_PREF="$slot" \
        NAC_RT_NAV_FDT=1 \
        NAC_RT_NAV_STACK_ALL="$nav_stack_all" \
        NAC_RT_NAV_WAIT_SECS="$nav_wait" \
        NAC_RT_NAVCORE_MOCK=1 \
        NAC_RT_NAVCORE_MOCK_TRACE=1 \
        NAC_RT_NAV_OPEN_SPY=1 \
        NAC_RT_NAV_SPY_REGISTRY="$spy_registry" \
        NAC_RT_STREAM_PARK=0 \
        NAC_RT_SMP=1 \
        NAC_RT_OWNER_MAP=1 \
        NAC_RT_DBUS_TRACE=1 \
            sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
    )
    run_rc=$?
    ended=$(utc_tag)
    say "NAV_STRACE_RUN_RC rc=$run_rc"

    rootfs_after=$(sha256_of "$ROOTFS")
    owner_after=$(sha256_of "$OWNER_IMG")
    global_left=$(qemu_count)
    left=$(lane_qemu_count)
    lock=/tmp/nac-qemu-gate.lock.slot$slot
    lock_state=released
    [ -d "$lock" ] && lock_state=held

    say "NAV_STRACE_INTEGRITY rootfs_after=$rootfs_after owner_image_after=$owner_after"
    say "NAV_STRACE_INTEGRITY lane_qemu_left=$left global_qemu=$global_left slot_lock=$lock_state"

    console=$ev/console-final.log
    [ -f "$console" ] || console=$ev/console.log
    [ -f "$console" ] || console=$ev/console-owner-map-refused-end.log
    readout_rc=1
    if [ -f "$console" ]; then
        python3 "$ROOT/tools/nav_strace_readout.py" "$console" \
            --spy "$ev/nav-open-spy.log" --json "$ev/readout.json" \
            > "$ev/READOUT.txt" 2>&1
        readout_rc=$?
        cat "$ev/READOUT.txt"
    else
        say "NAV_STRACE_READOUT_MISSING console log not found under $ev"
    fi

python3 - "$ev/run.json" <<PY
import json, sys
data = {
  "tag": "$tag", "slot": $slot, "started": "$started", "ended": "$ended",
  "gate_run_rc": $run_rc, "readout_rc": $readout_rc,
  "rootfs_before": "$rootfs_before", "rootfs_after": "$rootfs_after",
  "rootfs_unchanged": "$rootfs_before" == "$rootfs_after",
  "owner_image_before": "$owner_before", "owner_image_after": "$owner_after",
  "owner_image_unchanged": "$owner_before" == "$owner_after",
  "qemu_left": $left, "qemu_left_global": $global_left,
  "slot_lock": "$lock_state",
  "env": {"SIX_TILES": "nav", "NAC_RT_NAV_FDT": "1",
          "NAC_RT_NAV_STACK_ALL": "$nav_stack_all",
          "NAC_RT_NAV_WAIT_SECS": "$nav_wait",
          "NAC_RT_NAVCORE_MOCK": "1",
          "NAC_RT_NAVCORE_MOCK_TRACE": "1",
          "NAC_RT_NAV_OPEN_SPY": "1",
          "NAC_RT_NAV_SPY_REGISTRY": "$spy_registry",
          "NAC_RT_STREAM_PARK": "0",
          "SIX_BOOT_RETRIES": "$boot_retries", "NAC_RT_SMP": "1",
          "NAC_RT_OWNER_MAP": "1",
          "NAC_QEMU_SLOTS": "3", "NAC_QEMU_SLOT_PREF": "$slot"},
  "vehicle_tested": False, "installable": False
}
with open(sys.argv[1], "w") as out:
    json.dump(data, out, indent=2)
    out.write("\\n")
PY
    say "NAV_STRACE_RUN_JSON $ev/run.json"

    [ "$rootfs_after" = "$rootfs_before" ] || die 6 "rootfs-sd.img changed"
    [ "$owner_after" = "$owner_before" ] || die 6 "owner map image changed"
    [ "$left" = "0" ] || die 6 "lane QEMU left behind (count=$left)"
    [ "$lock_state" = "released" ] || die 6 "slot lock left behind ($lock)"
    [ "$readout_rc" = "0" ] || exit 7
    return 0
}

# ------------------------------------------------------------------ readout --
do_readout() {
    dir=$1
    [ -d "$dir" ] || die 2 "no evidence dir $dir"
    console=$dir/console-final.log
    [ -f "$console" ] || console=$dir/console.log
    [ -f "$console" ] || die 2 "no console log under $dir"
    python3 "$ROOT/tools/nav_strace_readout.py" "$console" \
        --spy "$dir/nav-open-spy.log" --json "$dir/readout.json"
}

# --------------------------------------------------------------------- main --
mode=${1:-}
case "$mode" in
ready)
    say "READY nav-strace cmd=\"sh tools/nav_strace_run.sh run --go <slot>\" eta=45 slot=needed"
    preflight 0 || true
    say "NAV_STRACE_READY note=no-QEMU-sent waiting_for=GO slot=<n>"
    ;;
preflight)
    slot=0
    [ "${2:-}" = "--slot" ] && slot=${3:-0}
    preflight "$slot"
    ;;
build)
    if [ "${2:-}" = "--go" ]; then
        grant=${3:-}
    else
        grant=$(wait_grant) || exit 4
    fi
    case "${grant:-}" in 1|2|3) : ;; *) die 4 "build needs an explicit GO slot" ;; esac
    say "NAV_STRACE_GRANT slot=$grant purpose=build"
    do_build
    ;;
run)
    grant=
    go=
    want_wait=0
    shift || true
    while [ "$#" -gt 0 ]; do
        case "$1" in
        --go) go=${2:-}; shift 2 ;;
        --wait-go) want_wait=1; shift ;;
        *) die 2 "unknown argument '$1'" ;;
        esac
    done
    if [ "$want_wait" = 1 ]; then
        grant=$(wait_grant) || exit 4
    fi
    if [ -n "${go:-}" ]; then
        case "$go" in 1|2|3) : ;; *) die 2 "bad --go slot '$go'" ;; esac
        if [ -n "${grant:-}" ] && [ "$grant" != "$go" ]; then
            die 4 "mailbox grant slot=$grant disagrees with --go $go"
        fi
        grant=$go
    fi
    if [ -z "${grant:-}" ]; then
        say "NAV_STRACE_NO_GO reason=no_grant"
        say "READY nav-strace cmd=\"sh tools/nav_strace_run.sh run --go <slot>\" eta=45 slot=needed"
        exit 4
    fi
    say "NAV_STRACE_GRANT slot=$grant source=$( [ "$want_wait" = 1 ] && echo mailbox || echo cli )"
    do_run "$grant"
    ;;
readout)
    do_readout "${2:-}"
    ;;
*)
    say "usage: sh tools/nav_strace_run.sh ready|preflight [--slot N]|build [--go N]|run --go N|--wait-go|readout <dir>"
    exit 2
    ;;
esac
