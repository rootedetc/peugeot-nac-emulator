# W88 P0-1 + P0-3 combined witness runs on Slot 1 (branch rootedetc/w88-vuc-rtp-useron, rebased onto dev 0ee1d5a3).
# vehicle_tested=false, installable=false, installability_verified=false.
# All runs: gated Slot 1 only, snapshot=on, rootfs-sd.img SHA-256 before/after
# 6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d.
#
# run1: w87-proven stock lane env + NAC_STOCK_VUC_PERSIST=1 (P0-3) +
#       NAC_NATIVE_VUC_SYNC=1 (P0-1, VUC-synced QEMU via the new launcher
#       default $HOME/nac-qemu-native-vuc/qemu-system-arm, SHA-256
#       768e7664a0b6baa3df5dc547ec2d73a2f155ca052a0b0960cba4ea638e30a099).
#       Result: input verdict causal (sustained-causal, 34,631 px min diff;
#       click (109,142) on the lit stock sidebar menu icon opened the stock
#       menu list), rendering verdict rootfs-integrity-not-verified because
#       the launcher exit trap deleted the persist drive image inside $tmp
#       before the witness post-exit argv re-inspection (fail-closed, by
#       design). Fix: opt-in NAC_VUC_PERSIST_DIR in
#       tools/native_vuc_persist_hook.sh (witness untouched).
#
# run2: same env + NAC_VUC_PERSIST_DIR=/tmp/nac-vuc-persist-w88-p0-run2 so
#       the persist drive file outlives the launcher trap.

run_witness() {
  out=$1; persist_dir=$2
  mkdir -p "$out"
  env -u NAC_STOCK_GAL_FILTER_DAMAGE -u NAC_GAL_FILTER_DAMAGE \
    NAC_ASSETS=/Users/marko/Documents/peugeot \
    NAC_RT_STREAM_PARK=0 NAC_STOCK_AEC_TRACE=1 NAC_STOCK_GAL_TRACE=1 NAC_STOCK_HOME_CALL=1 \
    NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 \
    NAC_STOCK_GAL_SHIM=1 NAC_STOCK_GALCORE_STUB=1 NAC_STOCK_LVDS=1 \
    NAC_STOCK_INPUT=1 NAC_STOCK_MT_TOUCH=1 NAC_STOCK_HOME_PLUGIN=1 \
    NAC_STOCK_HOME_TRACE=1 NAC_STOCK_HOME_BUS=1 NAC_STOCK_HOME_RETRY=1 \
    NAC_STOCK_VUC_WATCH=1 NAC_STOCK_NSM_ADVANCE=0 NAC_STOCK_VUC_PERSIST=1 \
    NAC_VUC_PERSIST_DIR="$persist_dir" \
    NAC_NATIVE_VUC_SYNC=1 \
    sh tools/qemu_gate.sh python3 tools/native_p0_witness.py --out "$out/witness" \
      --deadline 360 --click-x 109 --click-y 142 > "$out/launcher.log" 2>&1
}

# run1 (no NAC_VUC_PERSIST_DIR): run_witness "$PWD/evidence/w88-p0-causal/run1" ""
# run2: run_witness "$PWD/evidence/w88-p0-causal/run2" /tmp/nac-vuc-persist-w88-p0-run2
