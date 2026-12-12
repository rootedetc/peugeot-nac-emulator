# RE note — GPT clock audit (2026-12-12)

Lane: `zeron/dec12-wave48-gpt-clock-audit`. Offline audit: **no QEMU was run**,
no firmware/QML/binary bytes were touched. All evidence quoted from logs and
JSON already committed under `evidence/`.

`vehicle_tested=false` · `installable=false` · `installability_verified=false`

---

## 1. Verdict

**Our emulator setup IS affected by the GPT clock bug** found upstream in
`mxtpasontop/psa_NAC-emulator` (commit `cca5b766`, summarised in
`notes/UPSTREAM-WATCH-2026-12-12.md` §1.2):

> the vendor kernel drives the i.MX6 GPT from clock source 2 but assumes
> 3 MHz; QEMU ran it at 66 MHz, so guest time ran 13–96x fast, timer
> interrupts flooded the guest, firmware timeouts expired early.

We run the same combination they do: **the Wave-4 vendor kernel
(`3.10.53.270d5480c20d4e6177e8a5b65b6e92b5d05fb7b5-rt56`) on QEMU's
`-M sabrelite` (`fsl-imx6`) with QEMU 11.1.3** (`tools/qemu_rt3.py:362`,
version string recorded in every `evidence/boot-bench/*.json`
`host.qemu_version`). Not `-M virt`, not a mainline kernel — the exact
affected pairing. Measured guest-clock skew on our own 2026-12-12 evidence:
**38x–46x fast**, inside upstream's 13–96x band and ~2x above the naive
66 MHz/3 MHz = 22x theory.

## 2. Evidence from our own logs

### 2.1 The vendor kernel's own GPT check fires and fails (both lanes, every boot)

`evidence/nav-mapupdate-2026-12-12-slot8/console-app-timeout.log:47-60`
(identical lines in `evidence/g7-astra-settings-2026-12-12-slot1/console-final.log:47-60`):

```
[    0.000000] GPT::CR/PR [real = 00000000/00000000 // expected = 00000349/00000000]
[    0.000000]  -- adjusting timer --
[    0.000000]  ??? [CR_CLKSRC = 0x00000000]
[    0.000000] unsupported boot GPT-freq - cannot adjust timestamps
...
[    0.000000] sched_clock: 32 bits at 3000kHz, resolution 333ns, wraps every 1431655ms
[    1.652788] Switching to clocksource mxc_timer1
```

Three facts in four lines:

1. The vendor kernel **expects to find GPT1 CR=`0x349` / PR=0** programmed by
   the bootloader at hand-off and adjusts its tick rate from it.
2. It **reads CR=`0x00000000`** in our setup, so the adjustment aborts —
   timestamps then run at the raw rate QEMU feeds the GPT.
3. The kernel's assumed rate is **3000 kHz (3 MHz)**, exactly upstream's
   number; the clocksource is the GPT itself (`mxc_timer1`).

We already *tried* to satisfy this check: `tools/qemu_rt3.py:364` seeds the
GPT1 control register with `-device loader,addr=0x02098000,data=0x349,data-len=4`
(`0x02098000` = i.MX6 GPT1 base; `0x349` = the kernel's own expected value).
It does not work because a generic `loader` write executes once at machine
init, **before** QEMU's initial device reset clears CR — the kernel's
`real = 00000000` print is the direct proof. No QEMU-arg spelling of the
generic loader re-applies an MMIO write after reset.

### 2.2 Measured skew: guest kernel time vs host wall clock

`NAC_RT_NET_READY` is a stable early marker measurable in both time bases:

| Run (2026-12-12) | guest kernel ts at NET_READY | wall seconds (bench) | skew |
|---|---|---|---|
| slot 8 nav `console-app-timeout.log:450` | 1000.759 s | 20.1–27.0 s (25 bench runs, `evidence/boot-bench/*.json`) | **37x–50x** |
| slot 1 settings `console-final.log:440` | 1202.069 s | same 20.1–27.0 s band | **45x–60x** (45.9x at 26.2 s) |

Reproduce both rows offline with the new tool (no QEMU):

```
/usr/bin/python3 tools/guest_clock_skew.py \
  --console evidence/nav-mapupdate-2026-12-12-slot8/console-app-timeout.log \
  --bench evidence/boot-bench/apps-master-a.json --json
# {"ratio": 38.2, "marker_guest_kernel_ts_s": 1000.759, "marker_wall_s": 26.2, ...}
```

(`falcon-base-smp4-r1.json` reports NET_READY at 552.3 s *wall* — a host-load
outlier that weakens the wall anchor itself; it is excluded, and it is a
reminder that bench wall numbers need the same scepticism.)

### 2.3 The two guest symptoms upstream described, in our logs

- **Timer-IRQ storm / hrtimer pressure**: `console-app-timeout.log:453`,
  one second (guest) after NET_READY: `[ 1007.084712] hrtimer: interrupt took
  5632000 ns`.
- **DLT flood**: `app-logs/nav.log:173-189`, dozens of
  `[ 1770.0xx021]~DLT~ 4265~WARNING ~Storing message to history buffer failed!`
  and `Buffer full! Messages will be discarded.` (line 154) — the console
  sink drowning exactly as upstream reported.
- **Two time sources disagreeing inside one boot**: the same slot-8 run's
  console kernel series tops out at **1776.748 s** while the app's DLT series
  in `app-logs/nav.log` reaches **2759.392 s**. The kernel monotonic clock
  (GPT-derived, 38–50x fast) and the userspace clock (set once from the host
  via `NAC_RT_EPOCH`, `tools/qemu_rt3.py:1639-1643`) diverge by ~1000 s over
  the same wall period. Any log correlation that mixes the two bases is off
  by minutes.

### 2.4 Why this matters functionally

- Every in-guest timeout measured in guest seconds expires **~40x early** in
  wall time: LUC 100 s session timeouts, DistriDog watchdog windows, systemd
  job timeouts, firmware boot-stage deadlines.
- The 2026-12-12 nav app failure (`nav-mapupdate-2026-12-12-slot8`,
  `"app timeout pixels=0"`) is consistent with firmware-side timeouts
  expiring before NavigationApp finishes init under TCG — the clock bug is a
  candidate root cause and must be excluded before re-diagnosing the lane.
- Boot-bench *wall* seconds (the stage-1 45 s budget in
  `evidence/acceptance-report-2026-12-12-wave46`) are honest host-clock
  numbers and are NOT invalidated. But after a clock fix the guest stops
  burning wall time on the timer storm, so the whole bench table
  (stage-1 54.9–189.6 s across 25 runs) must be re-baselined — upstream saw
  Radio boot drop from ~10 min to 3.5 min wall once the clock was right.
- Not affected: screen captures, pixel verdicts, D-Bus traces, persistence
  content — anything not time-derived.

## 3. Why a DTB or boot-arg fix is not available

- The 3 MHz assumption is compiled into the vendor kernel's mxc-GPT/sched
  clock code (`sched_clock: 32 bits at 3000kHz`); the i.MX6 GPT rate comes
  from the CCM clock tree, and neither `board-rt.dtb` nor `board-headless.dtb`
  carries an override knob for it.
- The DTBs are firmware-derived artifacts (`firmware/w4-44.07.33.32/emulator/
  images/`); editing their bytes is out of bounds by the same rule as shipped
  firmware.
- `-icount` does not change the tick *rate* mismatch; there is no QEMU-arg
  spelling that re-applies an MMIO write after reset (see §2.1). A kernel
  boot-arg cannot override the clocksource rate either.

So the clean fix lives in the emulator, not in the guest.

## 4. Recommended fix (ordered)

1. **Build a local QEMU with the GPT clock fix** (upstream-proven,
   `mxtpasontop` commit `cca5b766`): map the imx6 GPT clock source to 3 MHz so
   QEMU's counter ticks at the rate the kernel assumes. Scope it as its own
   gated lane: build (host-only), then one `qemu_gate.sh` verification boot
   asserting (a) the boot line still reads `sched_clock: 32 bits at 3000kHz`,
   (b) `tools/guest_clock_skew.py` ratio ≈ 1 on the fresh console, (c) the
   `GPT::CR/PR ... unsupported boot GPT-freq` line is either gone or harmless
   with a correct rate. Reference implementation: their
   `tools/build_qemu_fb.sh`; adopt the GPT patch only — **do not** blindly
   adopt their IPU1/LCDIF patch (§1.2), our display path is host-composited
   by design.
2. **After the fix, re-run `tools/bench_boot.py`** (at least the
   `falcon-base-smp4` config) and re-baseline the stage-1 budget in
   `evidence/acceptance-report-*`; expect a large wall-time drop.
3. **Re-open the failed 2026-12-12 lanes** (nav mapupdate app timeout,
   g7-astra settings HOME fail-closed) after the fix; treat the current
   verdicts as provisional for anything timeout-sensitive.
4. **Until the fix lands**, quote guest kernel/DLT timestamps only with a
   stated skew factor (measure it per-run with
   `tools/guest_clock_skew.py`) and never mix kernel-ts with DLT-ts or wall
   time in one correlation.

## 5. What this audit shipped

- `tools/guest_clock_skew.py` — offline guest/wall skew measurement from an
  existing console log + bench JSON pair (print-only, never writes into
  `evidence/`).
- `tools/test_guest_clock_skew.py` — host-only unit tests (14 checks,
  `PASS 14/14`), including a CLI end-to-end run on temp fixtures.
- `tools/build_qemu_gpt3mhz.sh` + `tools/patches/qemu-imx6-gpt-3mhz.patch`
  (2026-12-12 wave50 lane) — opt-in, reproducible host build of the §4.1 fix:
  clones QEMU at the tag matching host `qemu-system-arm --version` (or
  `QEMU_TAG`), applies the one-line `hw/timer/imx_gpt.c` GPT fix
  (`imx6_gpt_clocks[2]` `CLK_IPG_HIGH` → `CLK_HIGH_DIV`, 3 MHz — patch
  verified to apply to QEMU v11.1.0), configures `--target-list=arm-softmmu`,
  builds into `$HOME/nac-qemu-gpt3mhz/` by default and prints the exact
  gated `NAC_QEMU=...` invocations for `bench_boot.py` /
  `six_tile_witness.py`. `--dry-run` prints the plan without cloning or
  compiling. Host-only: never runs QEMU, never touches firmware/;
  `tests/test_qemu_gpt3mhz_builder.py` (13 checks, all passing) pins the
  syntax, dry-run behaviour, patch content and the no-firmware-edit rule.
  The gated verification boot of §4.1 (skew ≈ 1, `sched_clock` line intact)
  is still pending — run it through `tools/qemu_gate.sh` once built.

## 6. Related upstream findings parked for later lanes (from the same watch)

Read in `notes/UPSTREAM-WATCH-2026-12-12.md` §1.2, not re-derived here:

- **Nav autostart via `unfocussed.target`** — independent datapoint for our
  NavigationApp open pipeline; apply *after* the clock fix so the unit's own
  timeouts mean wall time.
- **`CPersistence::CKey::getFilePath` returns uninitialised `char*`** unless
  the caller clears the buffers — audit our Settings/g2-persistence paths for
  the same crash class (2026-12-12 slot-1 HOME fail-closed includes one
  `NAC_RT_CRASH sig=` line; worth a look through this lens).
- **LUC `StartUnit` on the private bus** (`nac-unitd` shape) — matches our
  app-opening needs in G2.
- **DistriDog watchdog kill refusal** from `libZoneManagement` — relevant to
  long-boot stability under TCG, which the timer storm currently worsens.

## 7. Evidence index

| Claim | File:line |
|---|---|
| sabrelite + vendor zImage + 0x349 loader seed | `tools/qemu_rt3.py:362-364` |
| kernel GPT check fails, 3 MHz sched clock | `evidence/nav-mapupdate-2026-12-12-slot8/console-app-timeout.log:47-60`, `evidence/g7-astra-settings-2026-12-12-slot1/console-final.log:47-50` |
| NET_READY guest ts 1000.759 s / 1202.069 s | `console-app-timeout.log:450`, `console-final.log:440` |
| NET_READY wall 20.1–27.0 s | `evidence/boot-bench/*.json` `markers.NAC_RT_NET_READY` (25 runs) |
| hrtimer pressure | `console-app-timeout.log:453` |
| DLT flood + buffer full | `app-logs/nav.log:154,173-189` |
| kernel-vs-DLT divergence (1776.7 vs 2759.4 s) | `console-app-timeout.log` vs `app-logs/nav.log` (same run) |
| guest epoch set once from host | `tools/qemu_rt3.py:1639-1643` |
| QEMU 11.1.3 | `evidence/boot-bench/apps-master-a.json` `host.qemu_version` |
