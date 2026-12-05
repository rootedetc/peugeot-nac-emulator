# evidence/home-emit-2026-12-04 — provenance for `notes/re/home-emit-2026-12-04.md`

**Lane:** `zeron/orch-home-emit` · **vehicle_tested=false · installable=false**
No QEMU was started for this evidence. Nothing under `firmware/` was written.

## What is here

| File | What it is | Produced by |
|---|---|---|
| `artifacts-and-addresses.txt` | SHA-256 pins of the shipped artifacts + the virtual-address map and object offsets used in the note | `shasum -a 256` / `readelf` over the read-only 44.07.33.32 rootfs |
| `dis/master.input-chain.asm` | objdump extracts: `forceInputNotification`, `triggerKeyboardCommand` (frame build), `triggerCommand` (`setSSWInput`/`triggerFilters` call sites), `triggerFilters` (filter loop, emit, return value), `SSWFilter::acceptInput`, `setSSWInput`, `CommandReader::readCommand` | `/usr/bin/objdump -d --arch-name=arm` (Apple LLVM 21.0.0) |
| `dis/client.dispatch.asm` | objdump extracts: `CommandManagerImpl::sltInputCmdReceived` (ClientId match), `inputCmdReceived` (emit), `ICommandManager::sgnInputCmdReceived`, `ClientId::match` | same |
| `run7-chain-excerpt.txt` | **Quoted, not produced here:** selected lines from commit `38262a6` (branch `zeron/f3-home-ssw`), files `evidence/ssw-run4-auto-filter_ret1-2026-12-01/console-final.log` and `evidence/ssw-run7-fallback-2026-12-01/console-final.log` | `git show 38262a6:<path>` (read-only) |

`dis/CommandManagerImpl.inputCmd.full.asm.txt` is the full dump of
`CommandManagerImpl::inputCmdReceived`/`sltInputCmdReceived` used to read the
client-side branch; the extracts in `dis/client.dispatch.asm` are the lines cited.

## Reading rules

* The `.asm` files are text derived from shipped bytes for analysis. Addresses are
  virtual addresses as linked in the named DSO; they are not file offsets.
* The runtime excerpt comes from an **unreviewed lane branch**; it is quoted only as
  corroboration of the static chain and is not a claim of this lane. No code from that
  branch was executed.
* `run7` is the only run that has both `filter_ret cmd=36 ret=1` and the clientbroker
  `sgnInputCmdReceived` bus signal; it still produced no new carousel
  `requestShow name=MenuPopup_GeneralMenuLogic.qml`, which is why the note keeps HOME
  as no-claim and defines the one-boot probe.
