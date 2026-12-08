# macOS G2 batch — witness bypassed

The six boot runs used worktrees `g2-w1`–`g2-w6` at `ef93f001`. All six reached
guest entry and reported `NAC_MASTER_WAIT owned=1 ... attempt=1`. The macOS
launcher ran the generic headless viewer instead of the G2 observer. The six
orphaned QEMU processes were terminated after identifying this, and the
witness wrappers wrote the following reports. These are harness no-claims.

| Tile | Ownership wait (guest log) | `NAC_RT_COMBINED_CAROUSEL_READY` seen | Tag | Commands sent |
|---|---:|---|---|---:|
| Media | 30 s | No | `guest-exit` | 0 |
| Phone | 40 s | Yes | `guest-exit` | 0 |
| Settings | 32 s | Yes | `guest-exit` | 0 |
| Drive | 27 s | Yes | `guest-exit` | 0 |
| Apps | 22 s | Yes | `guest-exit` | 0 |
| Navigation | 32 s | Yes | `guest-exit` | 0 |

Source files on the run host: `/tmp/g2-<tile>-<slot>/g2-verdicts.json` and
`console-guest-exit.log` in the same directory (`nav` for Navigation).
The ownership waits are the guest's own markers, not cold-boot measurements.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
