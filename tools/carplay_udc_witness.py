#!/usr/bin/env python3
"""Verify one standalone capture from a manually invoked guest probe.

Run `sh carplay_udc_probe.sh 15 > /tmp/udc.log` in the guest, switching
controller zero through the normal external mechanism during the delay.
Copy the log out and run `python3 tools/carplay_udc_witness.py udc.log`.
Missing legacy sysfs attributes remain unknown. A configured UDC witnesses
guest-side enumeration only. NCM traffic and CarPlay require separate proof.
"""
import argparse
import json
import re
from pathlib import Path

SAMPLE = re.compile(
    r"NAC_UDC (before|after) ci_hdrc\.0 role=(host|device|gadget|\?) "
    r"udc=(yes|no|\?) modules=(g_ffs|g_ncm|both|none|\?) "
    r"bound=(g_ffs|g_ncm|\?) "
    r"state=(configured|addressed|default|powered|suspended|detached|\?)"
    r"(?: speed=(low-speed|full-speed|high-speed|super-speed|unknown))?"
)


def verify(log):
    result = dict(verdict="inconclusive", vehicle_tested=False,
                  installable=False, installability_verified=False)
    samples = [SAMPLE.fullmatch(line) for line in log.splitlines()]
    if len(samples) != 2 or not all(samples):
        return result
    before, after = samples
    if before[1] != "before" or after[1] != "after":
        return result
    _, role, udc, modules, bound, state, speed = after.groups()
    result.update(initial_role=before[2], final_role=role, udc=udc,
                  modules=modules, bound=bound, state=state, current_speed=speed)
    if before[2] != "host" or before[6] == "configured":
        return result
    if udc == "no" and bound == state == "?":
        result["verdict"] = "absent"
    elif (role in ("device", "gadget") and udc == "yes"
          and bound != "?" and modules in (bound, "both")
          and state == "configured"):
        result["verdict"] = "pass"
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    report = verify(parser.parse_args().log.read_text(errors="replace"))
    print(json.dumps(report, sort_keys=True))
    raise SystemExit({"pass": 0, "absent": 1, "inconclusive": 2}[report["verdict"]])
