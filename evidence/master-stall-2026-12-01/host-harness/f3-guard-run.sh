#!/bin/sh
# Host harness around the REAL guard snippet extracted from hmi-start.sh.
# Guest-only bits are stubbed: dbus-send answers NameHasOwner from F3_OWNED,
# pidof from F3_PIDOF, sleep returns at once. Nothing is faked on a bus: there
# is no bus, so every probe is a local decision table.
PATH=/tmp/f3-stub:$PATH
rm -f /tmp/nac-profile-mock.pid /tmp/nac-mock-vehicle.pid \
      /tmp/nac-master-watch.running /tmp/nac-watch-alive.*
/bin/sleep 30 & m1=$! ; echo $m1 >/tmp/nac-profile-mock.pid
/bin/sleep 30 & m2=$! ; echo $m2 >/tmp/nac-mock-vehicle.pid
start_profile_mock() { /bin/sleep 30 & echo $! >/tmp/nac-profile-mock.pid; echo STUB_START_PROFILE_MOCK; }
start_native() { /bin/sleep 30 >/tmp/nac-hmi-master.log 2>&1 & echo $! >/tmp/nac-hmi-master.pid; }
. /tmp/f3-guard-snip.sh
NAC_RT_MODE=combined NAC_MASTER_BUS_WAIT_SECS=0 NAC_MASTER_OWN_WAIT_SECS=1 \
  NAC_MASTER_LIVENESS_SECS=1 start_master_guarded
echo "VERDICT_RC=$?"
sleep 2
kill $m1 $m2 2>/dev/null
