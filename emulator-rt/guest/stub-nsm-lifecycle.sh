#!/bin/sh
# stub-nsm-lifecycle.sh --- the ONE optional sidecar stub (S3, opt-in).
#
#   /nac-stock/stub-nsm-lifecycle.sh watch   (default action; observation only)
#
# WHY IT EXISTS (facts recorded in notes/REALTIME-EMU.md, stock-systemd lane):
# the stock generic life-cycle service (LUC manager; org.genivi.StartupController
# / NodeStateManager D-Bus interfaces) did not appear in the observed QEMU stock
# boots, and NodeStateManager (NSM) retries its "register with the life-cycle
# manager" step every RegistrationTime (default 5 s) until something answers.
# The exact repeated message was NOT captured in either log (boot-full.log and
# console.log both restart ~190-240 s after a reboot; console.log's last
# timestamp is 238 s), so nothing is guessed here: the sidecar only counts.
#
# WHY IT DOES NOT ANSWER AS THE LUC BY DEFAULT: a fabricated lifecycle reply can
# make the node state machine believe the vehicle-side start-up finished, and
# the shutdown/lifecycle semantics then run against a system with no vehicle.
# The safe default is observation. This script never calls the bus.
#
# Never started unless the sidecar runs with SIDECAR_STUB_NSM=1 (default 0).
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

case "${1:-watch}" in
    watch) ;;
    *)
        echo "stub-nsm-lifecycle: usage: $0 watch" >&2
        exit 2
        ;;
esac

# Input: the complete NSM log the sidecar left at /tmp/nac-stock/nsm.log.
# The journal is only used as a fallback.
log_path=${NAC_STOCK_NSM_LOG_DIR:-/tmp/nac-stock}/nsm.log
if [ ! -r "$log_path" ]; then
    /usr/bin/journalctl --no-pager -n 300 >/tmp/nac-stock/nsm-journal.txt 2>/dev/null
    log_path=/tmp/nac-stock/nsm-journal.txt
fi

count_registrations() {
    grep -a -i -c 'regist' "$log_path" 2>/dev/null || echo 0
}

baseline=$(count_registrations)
case "$baseline" in '' | *[!0-9]*) baseline=0 ;; esac
echo "NAC_STOCK_NSM_STUB_ENTER registration_lines=${baseline} log=${log_path}"

# Ten samples ~50 s of TCG time: enough to see the 5 s retry cadence without
# extending the lane's own deadline.
sample=0
while [ "$sample" -lt 10 ]; do
    sample=$((sample + 1))
    count=$(count_registrations)
    case "$count" in '' | *[!0-9]*) count=$baseline ;; esac
    if [ "$count" -gt "$baseline" ]; then
        echo "NAC_STOCK_NSM_RETRY sample=${sample} registration_lines=${count}" \
             "delta=$((count - baseline))"
        baseline=$count
    fi
    sleep 5
done
echo "NAC_STOCK_NSM_STUB_WATCH_DONE registration_lines=${baseline}"
exit 0
