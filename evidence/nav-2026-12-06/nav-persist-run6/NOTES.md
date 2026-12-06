# Nav observation run 6 — labelled test-double inactive, `0x38f8b2cc` persists (no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; owner map image attached `readonly=on`. Branch
`zeron/orch-spec-nav-persist`.

## Purpose

Final attempt at the verdict's labelled test-double after run 4/5 showed that
`dladdr()` and `dl_iterate_phdr()` could return an unrelated base. This
build guards the fixed link VAs with `mincore()` on the holder page and a
check of the shipped holder vptr (`0x3a428cd0`) before calling the shipped
setter.

## Observed

```
NAC_TILE_NAV_PERSIST ready=1 wait=0s pas_pid=640 cache_pid=645 name=org.genivi.persistence.admin order=before-navkit
NAC_TILE_NAV_CONF_STORE preload=/tmp/nac/libNacNavConfStore.so test_double=1
NAC_NAV_CONF_STORE LOAD test_double=1 fixture=DeviceSpecificAESKey key_bytes=16
NAC_NAV_CONF_STORE WAIT base=0 reason=holder_page_unmapped        (NavKitApp)
NAC_NAV_CONF_STORE WAIT holder_vptr=0x76eb7e34 ...                (GenKit)
```

No `READY`, `HOLDER`, `GET` or `SET` marker was emitted: the guard refused to
bind, so the test-double was **inactive**. This is the safe outcome; the
holder page at the pinned link VA is not the module's holder in this
process, so calling the setter would have been another bogus-pointer crash.

The original failure is unchanged and appears 114 times in the console:

```
CRASH DETECTED with signal 11
  bt#2..bt#39 libNavKit.NDS.so() [0x38f8b2cc]
NAC_TILE_APP_LAUNCH tile=nav pid=4320 port=5757 bin=/usr/bin/ovip/Nav/NavigationApp
NAC_TILE_APP_EXIT tile=nav rc=139 secs=59
NO_NAVKIT_SOCKET
```

The real NavigationApp launched (bin fix proven), connected to the nav stream,
and died at `rc=139`; pixels 0. No map/guidance screen, no open/HOME claim.

## What is proven and what is not

- **Proven:** the persistence stack was up before NavKitApp/GenKit, PCL init
  was rc=0 for both, and `0x38f8b2cc` still occurred (run 2). The
  persistence-only branch of the verdict does not clear the crash.
- **Proven:** the launcher now resolves the real `NavigationApp` binary
  (`bin=/usr/bin/ovip/Nav/NavigationApp`) after the run-2 clobber fix.
- **Not proven:** whether a correctly bound test-double would clear the
  crash. The double never bound; run 6 is no-claim for that contract.
- **Not proven:** the module's runtime load base/holder VA used by the app's
  own crash path. The link-VA guard failed, so the next step is to capture
  the live `/proc/<pid>/maps` and holder word at the crash (or use a
  correctly-typed `dl_iterate_phdr` diagnostic) instead of assuming the
  link VA.

## Safety / integrity

| item | value |
|---|---|
| owner map READY | `target=/media/nav/map ro=1 manifest_sha256=e15a0849...` |
| SD rootfs sha256 | `6c83c8b1...` (`snapshot=on`, unchanged) |
| owner image sha256 | `0de6edd2...` (`readonly=on`) |
| runtime cpio sha256 | `13a4ce4b8bee53243f8e0b81242b39107afd1c1675984555435958d0d325c2b9` |
| test-double `.so` sha256 | `cdc36a492ec377ea21b40ee23306024d473fd01a8ba3a029fdd2ec7938d405a4` |
| QEMU left | none (slot 3 released) |

Evidence: `console-final.log`, `console-final-end.log`, `summary.json`,
`00-carousel.png/ppm`, `01-nav-died.png/ppm`, `01-nav-home.png/ppm`.

## Verdict

**No-claim.** Neither the stock persistence path nor the labelled
test-double (inactive) moved the failure past `0x38f8b2cc`. The next
observation must first resolve the live module base/holder, then bind the
fixture through the correct holder; do not treat an absent anchor as success.
