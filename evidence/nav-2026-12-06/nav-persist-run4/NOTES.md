# Nav test-double observation run 4 — bogus base, false "anchor gone" (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; owner map image `readonly=on`.

## Purpose

Run 3's test-double loaded but never bound because its `/proc/self/maps`
lookup returned 0. Run 4 added a `dladdr()` fallback and repeated the
labelled store test.

## Observed — the base was wrong

```
NAC_TILE_NAV_CONF_STORE preload=/tmp/nac/libNacNavConfStore.so test_double=1
NAC_NAV_CONF_STORE LOAD test_double=1 fixture=DeviceSpecificAESKey key_bytes=16
NAC_NAV_CONF_STORE FALLBACK base=0x76e41e24 reason=dladdr
NAC_NAV_CONF_STORE READY base=0x76e41e24 holder=0x76e41e24 setter=0x5f43414e test_double=1
```

`dladdr()` on the pinned link address returned an unrelated object base
(`0x76e41e24`); the computed holder/setter (`0x5f43414e`) were not the
shipped addresses. The worker then called a bogus pointer. The console has
**no** `0x38f8b2cc` line in this run, but it also has repeated
`Segmentation fault` entries and the nav app died before bus ownership.

## Verdict

**No-claim.** The absence of the 0x38f8b2cc line is not evidence that the
store fixed the profile manager: the process crashed earlier at a pointer
the harness itself supplied. This is exactly why the REA note's verification
requires the *next* diagnostic, not just the missing anchor. The fix is to
select the module load bias with `dl_iterate_phdr` (run 5), not `dladdr`.

## Safety / integrity

Owner map READY `target=/media/nav/map ro=1 manifest_sha256=e15a0849...`;
SD rootfs `6c83c8b1...` with `snapshot=on`; owner image `0de6edd2...` with
`readonly=on`; no QEMU left (slot 3 released).

Evidence: `console-final.log`, `console-final-end.log`, `summary.json`,
`00-carousel.png/ppm`, `01-nav-died.png/ppm`, `01-nav-home.png/ppm`.
