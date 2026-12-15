# W84 controlled FilterBlit comparison

Both runs used 464541b4319ca143e8a6977f85d804a2cf10a510 and the
[W83 probe](../w83-clip-abi-2026-12-15/probe.py) copied to each fresh
output directory. With NAC_ASSETS pointing to the local assets root,
the [W83 command](../w83-filter-damage-2026-12-15/command.sh) differed
only in output directory and NAC_STOCK_GAL_FILTER_DAMAGE (strict then 1).
No temporary shim patch. The click was (109,142). Timing was uncontrolled.

Run analyze.py with the strict and mode-1 raw directories in that order
from here. It reuses W83 decoded RGB measurements. frames.csv brackets each
capture with LCDIF CUR_BUF reads (0x45700000 page 0, 0x45c46000 page 1).
Equal addresses cannot exclude a flip and return between reads. filters.csv
pairs each logged destination with the preceding bounded damage in the same
locked call. Blank coordinates mean no bounded marker. bottom_byte is the
console byte offset of the destination bottom line. Markers precede stores.
The unmodified shim does not trace SetClipping or raw subrectangles.
The [W83 ABI trace](../w83-clip-abi-2026-12-15/calls.csv) provides separate
direct clip evidence, including event 44's partial centre damage.
Call numbers are local to each run.

## Further path

In the shipped plugin, 0x1615c–60 saves the engine through context+0x34.
The ordinary clip path loads that field at 0x56c4 before 0x5718.
The scaled path follows object+0x164 then context+0x34 at 0x67b0–d0,
moving r10 to r0 at 0x69d4 for 0x6a60. Thread-local lookup at creation
does not imply fresh per-thread lookup on each filter call.

The shipped GAL fallback passes the translated rectangle at sp+0xc8 via
outgoing sp+0x14 (0x3628a038–7c). The callee saves 36 bytes and reserves
124 more. It reads this pointer at sp+0xb4 into r11 (0x36288ed0) and
packs its corners for a two-word write at 0x12a8 (0x36289570–a0).
These ranges were checked against the shipped files identified on the board.
This establishes a concrete destination-window path. It does not settle
whether other hardware state also clips it. Next trace engine acquisition
and caller identity alongside SetClipping, ordinary Blit and FilterBlit,
then compare the clip-state programming for ordinary draws against this
filter path. Keep legitimate disjoint clips until ownership and scope are
established. No mode or default changed in this comparison.

## Results

Strict failed with input no-claim. All 31 page-zero destinations had bounded
markers. All 29 page-one destinations lacked them, consistent with the W83
page-zero clip. Control 1 showed LOADING on page 0 (14,112 lit centre pixels).
Control 2 switched to all black on page 1 before input, a 350,003-pixel
difference. Control 3, pointer probe and three post frames remained black.
W83 baseline had black centres for all ten input-window captures.

Mode 1 passed the P0 input witness. All 16 page-zero and 17 page-one
destinations had bounded markers. Call 21 narrowed [320,1600) to [320,1280)
on page 0, the same horizontal restriction as W83 event 44 on page 1.
No analogous partial centre marker appeared in strict. Pre/control/probe
frames matched across pages. Post frames on pages 0/1/0 had identical
centre hashes (7,175 lit pixels, Empty list). Independent RGB changes
against control 3 and probe 1 were 55,612 / 55,612 / 20,988 versus
55,619 / 55,619 / 20,988 in W83 mode 1. Each run had one press/release
at (1861,6471), zero QMP errors, zero invalid views and two HOME signals.
Neither showed six tiles. Different call counts preclude event-by-event
equivalence. The diagnostic exception remains experimental.

Slot 3 ran sequentially under the three-slot cap on 2026-12-15 UTC,
18:00:29–18:04:08 and 18:04:10–18:07:48 including hash checks.
No prepare_rt process was observed at preflight or three-second samples.
Live argv showed snapshot=on for both. Independent shasum -a 256 checks
before and after each run matched the W83 base. Each witness verified
descendant cleanup, the lock cleared after each run, and the final host
process check found no qemu-system-arm. Vehicle and installation flags
remain false.
