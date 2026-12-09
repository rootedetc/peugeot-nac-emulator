#!/bin/sh
# swl_validate_run2.sh - gated runner for the SWL verifier probe, RETRY4
# (extra.cmd delivery). Companion of tools/swl_validate_run.sh (retry1-3,
# initramfs-window entry).
#
# WHY A SECOND RUNNER
#   retry3 exited rc=5 `entry_line_not_accepted` with zero `NAC_SWL_` markers:
#   the probe line must land inside `Unpacking initramfs` -> `Switching root`
#   (3.05 s of guest time) and did not. retry4 boots the lane witnesses already
#   prove (rdinit=/bin/sh + the qemu_rt3 entry handshake) and posts the probe
#   through the extra.cmd mailbox afterwards
#   (tools/swl_validate_session2.py). This script owns everything around that
#   one session:
#
#     preflight  host/tree/asset checks; NEVER starts QEMU
#     rungate    checks the live lane env for the one-line gated command
#                (no GO in the env => exit 4, before a build is suggested)
#     build      prepare_rt IN THIS WORKTREE (2 gate slots during a build)
#     image      the read-only ext4 transport image from the shipped SWL tree
#     run        the granted session + integrity + readout + evidence JSON
#     readout    the §6.3 ladder classifier over a capture
#     dry-run    prints the exact one-line gated command (slot 9 placeholder)
#
# HARD RULES THIS SCRIPT ENFORCES
#   * No GO, no run: `run` needs --go <slot> or --wait-go (exit 4 otherwise).
#   * QEMU only inside tools/qemu_gate.sh. Nothing here starts QEMU directly.
#   * NOTHING under firmware/ is written: the SD image is opened snapshot=on by
#     qemu_rt3.qemu_argv (this script never passes NAC_RT_DISK_OVERLAY), the
#     package image is attached `readonly=on` by the session and mounted
#     `-o ro,noload` by the guest.
#   * No build is created inside the LEAD checkout: an `emulator-rt/images`
#     built here must belong to THIS worktree (rm.cpio sha256 is recorded).
#   * The SD image and the transport image are hashed before/after; a change,
#     or a lane QEMU left behind, fails the run closed (exit 6).
#   * Every log carries vehicle_tested=false installable=false.
#   * P2 stays no-claim unless the readout prints `ACCEPT row=`. Rows 12/15
#     only is inconclusive for U7 (DLT detail visibility, note §4.1).
#
# USAGE
#   sh tools/swl_validate_run2.sh preflight
#   sh tools/swl_validate_run2.sh rungate
#   sh tools/swl_validate_run2.sh build                     # prepare_rt, this tree
#   sh tools/swl_validate_run2.sh image                     # host only, no QEMU
#   sh tools/swl_validate_run2.sh run --go 9                # after the lead's GO
#   sh tools/swl_validate_run2.sh readout <evidence-dir>
#   sh tools/swl_validate_run2.sh dry-run                   # the exact gated line
#
# EXIT CODES
#   0 ok · 2 usage · 3 preflight failed · 4 no grant · 5 gate/QEMU abnormal ·
#   6 integrity failure (image changed / QEMU left behind) · 7 readout missing
set -u

SELF_DIR=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
ROOT=$(CDPATH='' cd -- "$SELF_DIR/.." && pwd)
LEAD_CHECKOUT=/Users/marko/Documents/peugeot
FWROOT=${NAC_SWL_FWROOT:-$ROOT/firmware/w4-44.07.33.32}
ROOTFS_SD=$FWROOT/emulator/images/rootfs-sd.img
SWL_ID=001315031692686757
GUEST_MOUNT=/media/swl-pkg
HELPER=emulator-rt/guest/nac-swl-validate-probe
PROBE_SH=emulator-rt/guest/swl-probe.sh
SESSION=tools/swl_validate_session2.py
RT=$ROOT/emulator-rt/images/rt.cpio.gz
LABEL=NAC_SWL_PKG
DEFAULT_RUN_DIR=/tmp/nac-swl-9e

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

swl_tree() { printf '%s/%s' "${SWL_EXTRACT:-$FWROOT/extract/SWL}" "$SWL_ID"; }

# The file list of a possibly-gzip'd cpio (prepare_rt packs rt.cpio.gz).
list_cpio() {
    case "$1" in
    *.gz) gzip -dc "$1" 2>/dev/null | cpio -it 2>/dev/null ;;
    *) cpio -it <"$1" 2>/dev/null ;;
    esac
}

# The transport image of THIS worktree's evidence lane. Kept under /tmp on
# purpose: it is 4.3 GB of readable package data, not an artifact to commit.
image_path() {
    printf '%s' "${NAC_SWL_PKG_IMAGE:-$ROOT/emulator-rt/images/swl-pkg.ext4}"
}

# --------------------------------------------------------------- preflight --
preflight() {
    rc=0
    ok() { say "SWL_PREFLIGHT ok key=$1 value=$2"; }
    bad() { say "SWL_PREFLIGHT fail key=$1 value=$2"; rc=3; }

    here=$(CDPATH='' cd -- "$PWD" && pwd)
    [ "$here" = "$LEAD_CHECKOUT" ] && bad cwd lead_checkout_forbidden || ok cwd "$here"
    [ -x "$ROOT/tools/qemu_gate.sh" ] || bad gate_script missing
    [ -f "$ROOT/tools/qemu_rt3.py" ] || bad qemu_rt3 missing
    [ -f "$ROOT/$SESSION" ] || bad session "missing $SESSION"
    [ -f "$ROOT/tools/swl_validate_readout.py" ] || bad readout missing
    [ -f "$ROOT/$PROBE_SH" ] || bad probe_script "missing $PROBE_SH"
    if [ -f "$ROOT/$PROBE_SH" ]; then
        # The retry4 probe must keep its fail-closed mount check and its
        # re-delivery guard; a silently reverted script would waste the slot.
        grep -q 'transport_not_read_only' "$ROOT/$PROBE_SH" && \
            ok probe_ro_check present || bad probe_ro_check missing
        grep -q 'NAC_SWL_ENTRY_REDELIVER' "$ROOT/$PROBE_SH" && \
            ok probe_redeliver_guard present || bad probe_redeliver_guard missing
        sh -n "$ROOT/$PROBE_SH" 2>/dev/null && ok probe_syntax ok || \
            bad probe_syntax "sh -n failed"
    fi
    [ -x "$ROOT/$HELPER" ] && ok helper "$ROOT/$HELPER" || \
        bad helper "missing: build it with sh emulator-rt/guest-src/build_swl_validate_probe.sh"
    # The runtime must be THIS worktree's build and must carry the probe.
    if [ -f "$RT" ]; then
        ok rt_cpio "$(sha256_of "$RT")"
        # The cpio is compressed: a plain grep proves nothing. List it.
        if list_cpio "$RT" | grep -qx 'nac/swl-probe.sh'; then
            ok rt_has_probe nac/swl-probe.sh
        else
            bad rt_has_probe "rt.cpio.gz lacks nac/swl-probe.sh: run build"
        fi
        now=$(date +%s)
        rt_age=$(( now - $(stat -f %m "$RT" 2>/dev/null || echo "$now") ))
        sh_age=$(( now - $(stat -f %m "$ROOT/$PROBE_SH" 2>/dev/null || echo "$now") ))
        # rt_age <= sh_age means rt.cpio.gz is at least as new as the probe
        # source; the previous [ sh_age -le rt_age ] was inverted and failed
        # exactly when the runtime was fresh.
        [ "$rt_age" -le "$sh_age" ] && ok rt_newer_than_probe yes || \
            bad rt_newer_than_probe "swl-probe.sh changed after rt.cpio.gz: run build"
    else
        bad rt_cpio "missing $RT: run '$0 build' in this worktree"
    fi
    [ -f "$ROOTFS_SD" ] && ok rootfs_sd "$(sha256_of "$ROOTFS_SD")" || bad rootfs_sd "$ROOTFS_SD"
    # qemu_rt3 boots IMG/board-rt.dtb (firmware/<ver>/emulator/images); the
    # check used to drop the images/ component and failed on a present file.
    [ -f "$FWROOT/emulator/images/board-rt.dtb" ] && ok dtb board-rt.dtb || \
        bad dtb "$FWROOT/emulator/images/board-rt.dtb"
    tree=$(swl_tree)
    [ -d "$tree" ] && ok swl_src "$tree" || bad swl_src "missing $tree"
    [ -f "$tree/MediaHeader/MediaVersion.ini" ] || bad swl_media_version missing
    [ -d "$tree/Certificates" ] || bad swl_certs missing
    if [ -d "$tree/Certificates" ]; then
        n=$(ls -1 "$tree/Certificates" 2>/dev/null | wc -l | tr -d ' ')
        ok swl_cert_files "$n"
    fi
    img=$(image_path)
    if [ -s "$img" ]; then
        ok pkg_image "$img bytes=$(size_of "$img")"
    else
        say "SWL_PREFLIGHT warn key=pkg_image value=missing:$img (run 'image')"
    fi
    for t in mkfs.ext4 mke2fs; do
        command -v "$t" >/dev/null 2>&1 && { ok tool_mkfs "$t=$(command -v "$t")"; break; }
    done
    command -v qemu-system-arm >/dev/null 2>&1 && ok qemu "$(command -v qemu-system-arm)"
    # A worktree shares ./firmware with the repo and has no images/ of its own:
    # say exactly what a missing asset means for THIS run instead of implying
    # the run cannot happen.
    [ -d "$ROOT/firmware" ] || say "SWL_PREFLIGHT note firmware/ is not linked into this worktree: board-rt.dtb, zImage and rootfs-sd.img are read through it; link it (ln -s <lead>/firmware firmware) before the slot"
    [ -d "$ROOT/emulator-rt/images" ] || say "SWL_PREFLIGHT note emulator-rt/images is not built in THIS worktree: run 'build' here (a build from another worktree is the wrong overlay)"
    say "SWL_PREFLIGHT live_lane_qemu=$(lane_qemu_count)"
    say "SWL_PREFLIGHT vehicle_tested=false installable=false installability_verified=false"
    return $rc
}

# ----------------------------------------------------------------- rungate --
# What a lane may NOT do from here: start QEMU without the gate, or start it
# without the slot the lead granted. The lead runs the session INSIDE the gate,
# so this only checks the env it will see (GO is the lead's own act).
rungate() {
    missing=
    for v in NAC_QEMU_SLOTS; do
        eval "val=\${$v:-}"
        [ -n "$val" ] || missing="$missing $v"
    done
    if [ -n "$missing" ]; then
        die 4 "no GO in this env (missing:$missing); the lead runs the session inside sh tools/qemu_gate.sh"
    fi
    case "${NAC_QEMU_SLOTS:-}" in
    ''|*[!0-9]*) die 2 "NAC_QEMU_SLOTS must be a number" ;;
    esac
    slot=${NAC_QEMU_SLOT_PREF:-${NAC_QEMU_SLOT:-}}
    case "$slot" in
    ''|*[!0-9]*) die 2 "slot must be NAC_QEMU_SLOT_PREF=1..10 (got '${slot}')" ;;
    esac
    [ "$slot" -ge 1 ] && [ "$slot" -le 10 ] || die 2 "slot out of range: $slot"
    [ "${NAC_RT_STREAM_PARK:-0}" = "0" ] || die 2 "every lane except fleet-instant sets NAC_RT_STREAM_PARK=0"
    say "SWL_RUNGATE ok slot=$slot slots=$NAC_QEMU_SLOTS stream_park=${NAC_RT_STREAM_PARK:-0}"
    say "SWL_RUNGATE next: run the one-line gated command printed by '$0 dry-run'"
    return 0
}

# ------------------------------------------------------------------ build --
build() {
    [ -f "$ROOT/tools/prepare_rt.py" ] || die 3 "prepare_rt.py missing"
    [ "$(CDPATH='' cd -- "$PWD" && pwd)" = "$LEAD_CHECKOUT" ] && \
        die 3 "refusing to build inside the LEAD checkout: run this from the worktree"
    say "SWL_BUILD begin worktree=$ROOT (occupies 2 gate slots while it runs)"
    ( cd "$ROOT" && NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py ) || \
        die 3 "prepare_rt failed"
    [ -f "$RT" ] || die 3 "prepare_rt did not produce $RT"
    list_cpio "$RT" | grep -qx 'nac/swl-probe.sh' || \
        die 3 "rt.cpio.gz lacks nac/swl-probe.sh after the build"
    say "SWL_BUILD rt_cpio sha256=$(sha256_of "$RT") bytes=$(size_of "$RT")"
}

# ------------------------------------------------------- transport image ---
# Size from the SOURCE tree (never from an existing image); `mke2fs -d` reads
# the host directory directly, so there is no loop device and no root.
build_swl_image() {
    out=$1
    tree=$(swl_tree)
    [ -d "$tree" ] || die 3 "swl tree missing: $tree"
    [ -f "$tree/MediaHeader/MediaVersion.ini" ] || \
        die 3 "swl tree incomplete: no MediaHeader/MediaVersion.ini"
    # The guest media path is /media/swl-pkg/<SWL_ID>/…, so the image must
    # carry the SWL id as its top directory: mke2fs -d reads the id's PARENT
    # (the extract/SWL dir contains exactly this one id).
    src=$(dirname "$tree")
    size_kb=$(du -sk "$src" 2>/dev/null | awk '{print $1}')
    [ -n "${size_kb:-}" ] || die 3 "du_failed $src"
    sz_mb=$(( ((size_kb * 2 + 16384) + 1023) / 1024 ))
    mkfs=
    for t in mkfs.ext4 mke2fs; do command -v "$t" >/dev/null 2>&1 && { mkfs=$t; break; }; done
    [ -n "$mkfs" ] || die 3 "no mkfs.ext4/mke2fs on the host"
    rm -f "$out"
    dd if=/dev/zero of="$out" bs=1048576 count="$sz_mb" 2>/dev/null || die 3 dd_failed
    # Feature set the shipped 3.10 ext4 understands: mke2fs 1.47 turns on
    # metadata_csum (and with it the incompat csum_seed 0x2000) and 64bit by
    # default; the guest kernel mounts neither (2026-12-09 run C:
    # "Couldn't mount because of unsupported optional features (2000)").
    "$mkfs" -q -t ext4 -b 4096 -m 0 -d "$src" -L "$LABEL" \
        -O ^metadata_csum,^64bit,^large_dir \
        -E nodiscard,root_owner=0:0 "$out" $(( sz_mb * 256 )) 2>"$out.mkfs.log" || {
            tail -5 "$out.mkfs.log" >&2
            die 3 "mkfs_failed ($mkfs -d $src)"
        }
    say "SWL_IMAGE mkfs=$mkfs source=$src label=$LABEL size_mb=$sz_mb source_kb=$size_kb bytes=$(size_of "$out") sha256=$(sha256_of "$out")"
    say "SWL_IMAGE guest_paths=$GUEST_MOUNT/$SWL_ID/MediaHeader/MediaVersion.ini,$GUEST_MOUNT/$SWL_ID/Certificates/"
    # The image must be readable read-only after the build; it never is written.
    command -v debugfs >/dev/null 2>&1 && {
        debugfs -R "ls -l /$SWL_ID/MediaHeader" "$out" 2>/dev/null | \
            grep -q MediaVersion.ini && say "SWL_IMAGE verify media_version=present" || \
            say "SWL_IMAGE verify media_version=NOT-CONFIRMED"
    }
}

# -------------------------------------------------------------------- run --
do_run() {
    slot=$1
    tag=${NAC_SWL_TAG:-swl-extra-$(utc_tag)}
    ev=$ROOT/evidence/swl-probe-2026-12-07/$tag
    case "$ev" in "$ROOT"/evidence/*) : ;; *) die 2 "evidence dir escaped the repo: $ev" ;; esac
    mkdir -p "$ev" || die 3 "cannot create $ev"

    img=$(image_path)
    if [ ! -s "$img" ]; then
        say "SWL_RUN stage_pkg_image begin path=$img"
        build_swl_image "$img"
    fi
    img_sha=$(sha256_of "$img")
    rootfs_before=$(sha256_of "$ROOTFS_SD")
    rt_sha=$(sha256_of "$RT")
    started=$(utc_tag)
    say "SWL_RUN tag=$tag slot=$slot evidence=$ev started=$started"
    say "SWL_RUN rootfs_before=$rootfs_before pkg_image_sha=$img_sha rt_cpio_sha=$rt_sha"
    say "SWL_RUN vehicle_tested=false installable=false installability_verified=false"

    run_dir=${NAC_SWL_RUN_DIR:-$DEFAULT_RUN_DIR}
    n=$(printf '%s/qmp.sock' "$run_dir" | wc -c | tr -d ' ')
    [ "$n" -le 104 ] || die 3 "run_dir_socket_too_long path=$run_dir len=$n limit=104"
    [ ! -e "$run_dir/console.log" ] || die 3 "run_dir not fresh: $run_dir/console.log exists"

    cmd="NAC_QEMU_SLOTS=${NAC_QEMU_SLOTS:-10} NAC_QEMU_SLOT_PREF=$slot NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u $SESSION --run-dir $run_dir --pkg-image $img"
    printf '%s\n' "$cmd" >"$ev/command.txt"
    ( cd "$ROOT" && \
      NAC_QEMU_SLOTS="${NAC_QEMU_SLOTS:-10}" NAC_QEMU_SLOT_PREF="$slot" \
      NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 \
      NAC_SWL_PKG_IMAGE="$img" NAC_SWL_CALLS="${NAC_SWL_CALLS:-1}" \
      NAC_SWL_DLT_PROBE="${NAC_SWL_DLT_PROBE:-1}" NAC_SWL_MEDIA_PATH="$GUEST_MOUNT/$SWL_ID" \
      sh tools/qemu_gate.sh python3 -u "$SESSION" --run-dir "$run_dir" \
          --pkg-image "$img" ) >"$ev/gate.log" 2>&1
    run_rc=$?
    ended=$(utc_tag)
    say "SWL_RUN gate_rc=$run_rc"

    cp -f "$run_dir/console.log" "$ev/console.log" 2>/dev/null || true
    cp -f "$run_dir/qemu-stderr.log" "$ev/qemu-stderr.log" 2>/dev/null || true
    cp -f "$run_dir/extra.cmd" "$ev/extra.cmd" 2>/dev/null || true

    rootfs_after=$(sha256_of "$ROOTFS_SD")
    img_after=$(sha256_of "$img")
    left=$(lane_qemu_count)
    lock_state=released; [ -d "/tmp/nac-qemu-gate.lock.slot$slot" ] && lock_state=held
    say "SWL_INTEGRITY rootfs_after=$rootfs_after pkg_image_after=$img_after"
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
        "$rootfs_before" "$rootfs_after" "$img_sha" "$img_after" \
        "$left" "$lock_state" "$rt_sha" "$(grep -c 'NAC_SWL_SESSION_FAIL' "$ev/console.log" 2>/dev/null || echo 0)" <<'PY'
import json, sys
(a, tag, slot, started, ended, rc, rb, ra, sb, sa, left, lock, rtsha, fails) = sys.argv[1:15]
data = {
    "tag": tag, "slot": int(slot), "started": started, "ended": ended,
    "gate_run_rc": int(rc),
    "mode": "extra_cmd",
    "rootfs_before": rb, "rootfs_after": ra, "rootfs_unchanged": rb == ra,
    "pkg_image_sha256": sb, "pkg_image_after": sa, "pkg_image_unchanged": sb == sa,
    "rt_cpio_sha256": rtsha,
    "lane_qemu_left": int(left), "slot_lock": lock,
    "session_fail_lines": int(fails),
    "env": {"NAC_QEMU_SLOTS": "10", "NAC_QEMU_SLOT_PREF": slot,
            "NAC_RT_STREAM_PARK": "0", "NAC_RT_SMP": "1", "NAC_RT_MEM": "512M",
            "NAC_RT_DLT": "1"},
    "vehicle_tested": False, "installable": False, "installability_verified": False,
}
with open(a, "w") as out:
    json.dump(data, out, indent=2)
    out.write("\n")
PY
    say "SWL_RUN_JSON $ev/run.json"

    [ "$rootfs_after" = "$rootfs_before" ] || die 6 "rootfs-sd.img changed"
    [ "$img_after" = "$img_sha" ] || die 6 "pkg image changed after the run (before=$img_sha after=$img_after)"
    [ "$left" = "0" ] || die 6 "lane QEMU left behind ($left)"
    [ "$lock_state" = "released" ] || die 6 "slot lock left behind"
    [ -s "$ev/readout.json" ] || exit 7
    accept=$(grep -m1 '^ACCEPT ' "$ev/READOUT.txt" 2>/dev/null || true)
    say "SWL_RUN verdict=${accept:-ACCEPT missing}"
    case "$accept" in
    *"row=12"*|*"row=15"*|*"row=13"*) \
        say "SWL_RUN note=rows 12/15 only are inconclusive for U7 (DLT detail, plan §4.1)" ;;
    esac
    return 0
}

# ------------------------------------------------------------------ argv ----
cmd=${1:-}; shift || true
case "$cmd" in
preflight) preflight ;;
rungate) rungate ;;
build) build ;;
image) build_swl_image "$(image_path)" ;;
readout)
    [ $# -ge 1 ] || die 2 "readout needs an evidence dir"
    [ -f "$1/console.log" ] || die 2 "no console.log under $1"
    python3 "$ROOT/tools/swl_validate_readout.py" "$1/console.log" \
        --json "$1/readout.json" --media "$GUEST_MOUNT/$SWL_ID"
    ;;
run)
    slot=; go=0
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
    say "# one-line gated command for ONE slot (slot 9 placeholder; no run happens here):"
    say "cd $ROOT && rm -rf $DEFAULT_RUN_DIR && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u tools/swl_validate_session2.py --run-dir $DEFAULT_RUN_DIR"
    say "# prerequisite, once, IN THIS WORKTREE (2 gate slots while it runs):"
    say "cd $ROOT && sh tools/swl_validate_run2.sh build"
    say "# prerequisite, once, host only: the read-only package image"
    say "cd $ROOT && sh tools/swl_validate_run2.sh image"
    ;;
*) die 2 "usage: preflight|rungate|build|image|run --go <slot>|readout <dir>|dry-run" ;;
esac
