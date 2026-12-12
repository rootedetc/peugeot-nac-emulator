#!/bin/sh
# Passive report-unit/timer observer (opt-in via NAC_STOCK_REPORT_TRACE=1,
# packed by build_gal_shim_overlay.py). Records why the stock report unit
# has or has not started: its unit state, the broker state that orders it
# (After=nac-broker.service), the HMI app unit that blocks the broker wait,
# and the status=127 lines in the HMI journal. Observation only: no unit is
# started, stopped or edited, no stock file is touched.
export PATH=/bin:/sbin:/usr/bin:/usr/sbin LC_ALL=C
for delay in 0 5 20 40 60; do
    sleep "$delay"
    read -r up rest < /proc/uptime
    echo "NAC_REPORTWATCH_SAMPLE uptime=$up"
    systemctl show -p ActiveState -p SubState -p Result \
        nac-report.service 2>/dev/null | sed 's/^/NAC_REPORTWATCH_REPORT /'
    systemctl show -p ActiveState -p SubState -p Result \
        nac-report.timer 2>/dev/null | sed 's/^/NAC_REPORTWATCH_TIMER /'
    systemctl show -p ActiveState -p SubState -p Result \
        nac-broker.service 2>/dev/null | sed 's/^/NAC_REPORTWATCH_BROKER /'
    systemctl show -p ActiveState -p SubState -p Result \
        ovip-sys-hmi-uifwkappprocess.service 2>/dev/null |
        sed 's/^/NAC_REPORTWATCH_HMIUNIT /'
    systemctl is-active multi-user.target 2>/dev/null | head -n 1 |
        sed 's/^/NAC_REPORTWATCH_MULTIUSER state=/'
    journalctl -u ovip-sys-hmi-uifwkappprocess.service --no-pager -n 50 2>/dev/null |
        grep -a 'status=127' | tail -n 3 | cut -c1-200 |
        sed 's/^/NAC_REPORTWATCH_JOURNAL /'
done
echo NAC_REPORTWATCH_DONE
