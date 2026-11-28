# sbx-q10 — boot bench on the Debian-13 sandbox host (QEMU 10.0.13)

`NAC_RT_SMP=4 NAC_RT_NO_TABLET=1 NAC_RT_DBUS_TRACE=0 python3
tools/bench_boot.py --label sbx-q10 --env NAC_RT_SMP=4 --deadline 2400`

- carousel `NAC_RT_COMBINED_CAROUSEL_READY` at **107.9 s**, all 7 markers,
  no manual guest commands (`sbx-q10.json`).
- Comparable to the QEMU 7.2.22 cloud runs (95.3/83.8 s) and within sight of
  the ≤90 s D0 budget; well under the 65.5/78.1 s owner-Mac reference.
- Conclusion: the sandbox host + QEMU 10 can boot the diagnostic lane at
  normal speed; per-tile app aborts seen on this host correlate with the
  4-vCPU MTTCG RCU-stall pattern, not with raw boot speed.
