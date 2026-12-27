#!/bin/sh
# crash-extract.sh --- print the stock crashDump report(s) to the serial console.
#
# The stock recovery/crashDump writes /tmp/crash_reports/tmp/crash.<proc>-<sig>.*-full.tar.
# The run is disposable (QEMU snapshot), so the only way to keep the report is to
# print its member list and the small diagnostic members to the serial console.
# This is read-only: nothing is extracted to disk beyond what tar -O writes to
# stdout.
set -u
export PATH=/bin:/sbin:/usr/bin:/usr/sbin
export LANG=C LC_ALL=C

echo "NAC_FULLOS_CRASH_REPORT_BEGIN"
# Bounded wait for the stock crash tar. 20 x 1 s is the historical budget for
# the Xvfb/combined lane, where crashDump can still be writing. The GAL-shim /
# stock-wayland lane (marker /run/nac-full/with-gal-shim) has no crashDump
# writer and the measured Slot 3 report spent 26 s here for a report that is
# absent -> short budget. report.sh forwards NAC_FULLOS_CRASH_WAIT so the value
# is identical in both places; without it this file derives it from the marker,
# so a direct call still gets the right budget. No evidence row is dropped:
# NAC_FULLOS_CRASH_REPORT state=absent / file=... and the member dumps are
# unchanged.
crash_wait=${NAC_FULLOS_CRASH_WAIT:-}
case "$crash_wait" in
    '' | *[!0-9]*)
        crash_wait=20
        if [ -e /run/nac-full/with-gal-shim ]; then crash_wait=2; fi
        ;;
esac
i=0
while [ "$i" -lt "$crash_wait" ]; do
    set -- /tmp/crash_reports/tmp/crash.*-full.tar /tmp/crash_reports/crash.*-full.tar
    [ -e "$1" ] && break
    i=$((i + 1))
    sleep 1
done
echo "NAC_FULLOS_CRASH_REPORT_WAIT attempts=${i} budget=${crash_wait}s"
if [ ! -e /tmp/crash_reports ]; then
    echo "NAC_FULLOS_CRASH_REPORT state=absent"
    echo "NAC_FULLOS_CRASH_REPORT_END"
    exit 0
fi
ls -l /tmp/crash_reports 2>/dev/null
find /tmp /var /run /Data /media -name 'crash.*-full.tar' 2>/dev/null | head -n 20

for report in /tmp/crash_reports/tmp/crash.*-full.tar /tmp/crash_reports/crash.*-full.tar; do
    [ -f "$report" ] || continue
    echo "NAC_FULLOS_CRASH_REPORT file=$report"
    members=$(/bin/tar -tf "$report" 2>/dev/null | head -n 60)
    echo "NAC_FULLOS_CRASH_REPORT_MEMBERS_BEGIN file=$report"
    echo "$members"
    echo "NAC_FULLOS_CRASH_REPORT_MEMBERS_END"
    for member in $(echo "$members" | grep -aE '^(backtrace|bt|maps|info|cmdline|dmesg|syslog|log|thread|ps|proc|status|environ)' | head -n 20); do
        echo "NAC_FULLOS_CRASH_REPORT_MEMBER name=$member"
        /bin/tar -xOf "$report" "$member" 2>/dev/null | head -n 80
    done
done

echo "NAC_FULLOS_CRASH_REPORT_END"
exit 0
