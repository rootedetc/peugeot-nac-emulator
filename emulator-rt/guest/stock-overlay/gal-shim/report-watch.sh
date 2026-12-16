#!/bin/sh
# Passive report-unit/timer observer (opt-in via NAC_STOCK_REPORT_TRACE=1,
# packed by build_gal_shim_overlay.py). Records why the stock report unit
# has or has not started: its unit state and execution result, the job queue
# id and ordering edges (After/Before/Requires/Wants/WantedBy/TriggeredBy),
# the systemd condition/assert gates that can prohibit a start
# (ConditionResult/Conditions/AssertResult/Asserts, LoadState/LoadError),
# the broker state that orders it (After=nac-broker.service), the HMI app
# unit that blocks the broker wait, and the status=127 lines in the HMI
# journal. Observation only: no unit is started, stopped or edited, no stock
# file is touched, and the extra fields are folded into the existing
# per-sample `systemctl show` calls (no new polling loop, no extra forks).
export PATH=/bin:/sbin:/usr/bin:/usr/sbin LC_ALL=C

# One marker line per property: drop empty properties and comma-join
# space-separated list values (After, Requires, Conditions, ...) so the
# parser's whitespace token split keeps the whole value in one token.
rw() {
    sed -e '/=$/d' -e 's/ /,/g' -e "s/^/$1 /"
}

echo "NAC_REPORTWATCH_FIELDS report=load,state,result,job,condition,exec,order,timestamps timer=state,result,job,trigger,condition broker=state,result,job,condition,exec,order hmi=state,result,job,exec"
for delay in 0 5 20 40 60; do
    sleep "$delay"
    read -r up rest < /proc/uptime
    echo "NAC_REPORTWATCH_SAMPLE uptime=$up"
    systemctl show -p LoadState -p LoadError -p FragmentPath \
        -p ActiveState -p SubState -p Result -p Job \
        -p ConditionResult -p Conditions -p AssertResult -p Asserts \
        -p ExecMainStatus -p NRestarts \
        -p After -p Before -p Requires -p Wants -p WantedBy -p TriggeredBy \
        -p ActiveEnterTimestampMonotonic -p InactiveEnterTimestampMonotonic \
        nac-report.service 2>/dev/null |
        rw NAC_REPORTWATCH_REPORT
    systemctl show -p LoadState -p LoadError -p ActiveState -p SubState \
        -p Result -p Job -p Unit -p Triggers \
        -p NextElapseUSecMonotonic -p NextElapseUSecRealtime -p LastTriggerUSec \
        -p ConditionResult -p Conditions -p AssertResult -p Asserts \
        nac-report.timer 2>/dev/null |
        rw NAC_REPORTWATCH_TIMER
    systemctl show -p LoadState -p LoadError -p ActiveState -p SubState \
        -p Result -p Job -p ConditionResult -p Conditions \
        -p AssertResult -p Asserts -p ExecMainStatus -p NRestarts \
        -p After -p Before -p Requires -p Wants -p WantedBy \
        -p ActiveEnterTimestampMonotonic \
        nac-broker.service 2>/dev/null |
        rw NAC_REPORTWATCH_BROKER
    systemctl show -p LoadState -p LoadError -p ActiveState -p SubState \
        -p Result -p Job -p ExecMainStatus -p NRestarts \
        -p ActiveEnterTimestampMonotonic \
        ovip-sys-hmi-uifwkappprocess.service 2>/dev/null |
        rw NAC_REPORTWATCH_HMIUNIT
    systemctl is-active multi-user.target 2>/dev/null | head -n 1 |
        sed 's/^/NAC_REPORTWATCH_MULTIUSER state=/'
    journalctl -u ovip-sys-hmi-uifwkappprocess.service --no-pager -n 50 2>/dev/null |
        grep -a 'status=127' | tail -n 3 | cut -c1-200 |
        sed 's/^/NAC_REPORTWATCH_JOURNAL /'
done
echo NAC_REPORTWATCH_DONE
