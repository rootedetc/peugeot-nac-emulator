# Nav test-double observation run 5 — phdr base also wrong (no-claim)

Same harness as run 4, with `dl_iterate_phdr()` replacing `dladdr()`. The
callback matched an object named `libNavKit.NDS.so` but returned a base of
`0x76e37e1c`, i.e. not the pinned link VA. The holder/setter arithmetic again
produced `0x5f43414e`, the worker called an unrelated pointer, and the app
died early (`no stream connect marker` / `Segmentation fault`), not at the
real engine site. `0x38f8b2cc` is absent, but that is **not** a fix signal.

`vehicle_tested=false`, `installable=false`; `snapshot=on`, owner map
`readonly=on`, no QEMU left. Evidence: `console-final*.log`, `summary.json`,
PNGs. Run 6 uses the safe `mincore` + holder-vptr guard; this run is
preserved as a labelled inactive attempt.
