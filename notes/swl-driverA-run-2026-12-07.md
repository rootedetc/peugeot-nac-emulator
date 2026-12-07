# SWL verifier driver A — one-slot run plan (U2 / U7 / U3)

**Branch:** `zeron/fleet-swl-run` · **worktree** `b7cbce/fleet-swl-run`
**Package:** P2 driver A (offline build; the LEAD runs the slot)
**Status of this note:** offline prep. No QEMU ran for this note; nothing below
is a runtime observation.
**Honesty invariants:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`.

Static source of truth for everything here:
[`re/swl-verifier-2026-12-07.md`](re/swl-verifier-2026-12-07.md) (§2 call sites,
§4.3 no PSA RootCA in `rootfs-sd.img`, §5 the official detached signature does
not cover its content, §6.3 the ordered 15-marker ladder, §10 U2/U3/U7).

---

## 1. What the run decides

| id | question | what one run answers |
|---|---|---|
| **U2** | Is the secure clock (`ERG_OVIP_SECURE_DATE_AND_TIME`) populated in the lane? | Ladder row 3 (`Failed to read secure date and time`) vs row 4 (`Retrieving Code Signing certificate from Media Version.`). The stock code returns **-1 before any CMS work** when `pkim_crlGetSecureTime` fails (`decomp/libsecuUtils.c:27791+`, `pkim_crlGetSecureTime` @ `0x377535bc`). |
| **U7** | Which §6.3 row fires **first** on the untouched official tree? | The first marker present, read top-down. This is the P2(b) verdict wording. |
| **U3** | Does shipped OpenSSL **1.0.2k** reject the official content the way 4.1.1 does? | The OpenSSL stack text immediately after `CMS_verify failed using flags 8256`: a chain error (`unable to get local issuer certificate` etc.) = the **anchor** half (U1); a content/digest error = the **signature** half (§5). |

## 2. The one-line gated command (for the lead)

**Read this as two commands, not three.** The `&&` chain below is the prepare_rt
build followed by the gated run; run it as ONE line only if the lead wants the
build inside the same grant. If the runtime was already built for this branch,
split it: run the `prepare_rt` part first (it may use the 2 build slots), then
the gated session alone. The gated session itself is:

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-swl-run && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py --run-dir /tmp/nac-swl-9
```

Prerequisite, once, before the slot (a full or minimal runtime build):

```sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py     # packs emulator-rt/guest/nac-swl-validate-probe
```

Or, with staging + integrity + readout + evidence in one command:

```sh
sh tools/swl_validate_run.sh run --go 9
```

(`sh tools/swl_validate_run.sh dry-run` prints the first form; `preflight --slot 9`
prints the host/asset checks; `ready` prints the READY line for the board.)

**Env contract actually in force**

| var | value | why |
|---|---|---|
| `NAC_QEMU_SLOTS=10` / `NAC_QEMU_SLOT_PREF=<slot>` | slot pin | ports shift by `100*(slot-1)` from `tools/qemu_slots.py`; the gate still enforces capacity |
| `NAC_RT_STREAM_PARK=0` | every lane except instant-boot | host port `+50` collision otherwise |
| `NAC_RT_SMP=1`, `NAC_RT_MEM=512M` | fleet brief | one light guest; no HMI stack runs in this lane |
| `NAC_RT_DLT=1` | default anyway | dlt-daemon up so the helper's `dlsOpenDLT()` attempt has a target |
| `--run-dir /tmp/nac-swl-9` | **short absolute** | QEMU opens `qmp.sock` with cwd=`firmware/`; unix socket paths cap at 104 bytes. The session refuses a dir whose `<dir>/qmp.sock` is longer |
| `NAC_SWL_VALIDATE_PROBE=1` | opt-in | the helper and `swl-probe.sh` do nothing without it |
| `NAC_SWL_MEDIA_PATH=/media/swl-pkg/001315031692686757` | package dir | what the stock code reads: `<dir>/MediaHeader/MediaVersion.ini`, `<dir>/Certificates/` |
| `NAC_SWL_CALLS=1` | default | one call; 2–3 only as a one-shot-init control |
| `NAC_SWL_DLT_PROBE=1` | default | best-effort `dlsOpenDLT()`; **UNVERIFIED** (see §4) |

**Staging (what touches the disk, and what does not)**

* The package arrives as a **read-only ext4 transport image** built OUTSIDE
  `firmware/` from the shipped extracted tree: `mke2fs -q -t ext4 -b 4096 -m 0 -d
  <...>/extract/SWL -L NAC_SWL_PKG -E nodiscard,root_owner=0:0 <img> <blocks>`.
  No loop device, no root, no copy of the 4.3 GB tree. Verified offline on this
  host (mke2fs 1.47.2): a source-sized image formats cleanly in ~20–30 s.
  Image size comes from `du` of the **source dir** (never from the image file).
* SD rootfs: unchanged `qemu_rt3.qemu_argv` → `format=raw,snapshot=on`. This lane
  never sets `NAC_RT_DISK_OVERLAY`.
* In the guest, `emulator-rt/guest/swl-probe.sh` mounts it `-o ro,noload`, then
  re-reads `/proc/mounts` and **refuses to call the verifier** unless the mount
  line shows `ro` (`NAC_SWL_ENTRY_FAIL reason=transport_not_read_only`).
* Before/after SHA-256 of `rootfs-sd.img` and of the transport image; a change or
  a QEMU left behind fails the run closed (exit 6).

## 3. Reading the result

```sh
python3 tools/swl_validate_readout.py <evidence>/console.log --json <evidence>/readout.json
```

prints `SWL_LADDER row=… line=…` for every rung present, the complements, and
one **ACCEPT line**: `ACCEPT row=<n> marker='<text>' class=<class> id=<id>`.
The **first marker present, top-down** names the branch — never "any marker
found".

| first marker (row) | class | conclusion | P2(b) wording it supports |
|---|---|---|---|
| 1 `Invalid SWL Media: Media header not found:` | no-claim | mount/layout bug | *not a package verdict — rerun* |
| 2 `Failed to init Security Interface!` | no-claim | `secInit` fail (note: this string sits in `SwlProdValidateItem`, off the media path) | *harness finding, not a verdict* |
| **3** `Failed to read secure date and time` | answered | **U2: key unset**; verifier returns −1 before CMS | *"rejected before any signature processing because the secure clock is unset"* — **not** "invalid certificate" |
| **4** `Retrieving Code Signing certificate from Media Version.` | answered | **U2: populated**; read rows 5–11 next | combined with 11 below |
| 5 `SMIME_read_CMS()-> verification failed` / `No certificates found` | answered | package not S/MIME / no cert — contradicts static (§5 proved it IS multipart/signed) | re-examine before claiming |
| 6 `Number of certificates found in Media Version: ` | answered | CMS parsed; count must be 1 | — |
| 7 `Could NOT validate Common Name for CS!…` | answered | pre-CMS CN reject (§4.2) | crafted-leaf variant only |
| 8 `rootCA found: ` | answered | the `cafile` path from `openssl.cnf` was read — check whether the file exists | feeds U1/P2(a) |
| 9 `…CS CA Certificate not found!` | answered | package CA dir not usable | mount/contents check first |
| 10 ` CA Certificate for CS successfully found: ` | answered | about to `CMS_verify` | — |
| **11** `CMS_verify failed using flags 8256` | answered | **F5 on MediaVersion.ini** — the expected official outcome | *"the official package fails signature verification (`CMS_verify` flags 8256)"* + whichever stack line follows (chain = U1, digest = U3/§5) |
| 12 `MediaHeader verification status = 0` | answered | stage verdict, no branch visible | rerun with DLT visible |
| 13 `Checksum for HashList.ini does not match:` | answered | post-CMS hash stage (needs a CMS pass) | would contradict §5 — re-check |
| **14** `Media Header successfully validated!` | answered | **the only P2(a) marker** | if this fires on the untouched official tree, the static conclusion is wrong and must be re-derived |
| 15 `MediaHeader processing status = 1` | answered | end of processing, success value | no-claim on its own |

No ladder row at all: `inconclusive` (helper ran, no verdict captured) or
`no-run`; **never** a pass. Unreadable `MediaVersion.ini` ⇒ `harness`
(`media-file-missing`).

## 4. What this run cannot prove (read before claiming)

1. **DLT detail visibility is UNVERIFIED.** Rows 1–11 are `dlt_user_log_write_*`
   macros (`SWL:PDXT: …`, `[SecuIF] …`). In the helper's process nothing has
   initialised the DLT client the way `swl-manager` does at its own startup;
   the helper's best-effort `dlsOpenDLT()` is **not proven** to make the packet
   macros emit. Rows 12 and 15 are `SwlProdPrintOnUART` → `printf` on the
   helper's stdout and are always visible. So:
   * a visible row 3/4…11 ⇒ **positive** evidence of that branch;
   * absence of those rows with only rows 12/15 visible ⇒ **inconclusive for
     U7**, not "the branch was not taken".
   If the run lands there, the next discriminator is a guest **DLT instrument**
   (libdlt preload that registers `SWL` as a reader the way `swl-manager` does,
   or `dlt-receive` against the daemon) — not a second blind call.
2. **The stock `pExt:` verdict lines are the helper's capture.** They are the
   shipped function's own `printf`, printed inside our driver process; they are
   labelled as stock text, and the helper's numeric return (`NAC_SWL_HELPER_CALL
   rc=`) is labelled helper output. `SwlProdValidateMedia` has no exit-code
   oracle (§6.4).
3. **No successful verify is expected.** `installable=false` stands regardless of
   any marker: the official content does not match its detached digest (§5) and
   the PSA RootCA is absent from `rootfs-sd.img` (§4.3).

## 5. What each outcome means for P2(a)

P2(a) is "drive the stock update path with a **valid** official package". The
one-slot run is P2(b) (the broken official package). It *bounds* P2(a):

* **Row 11 with a chain error** (`unable to get local issuer certificate`,
  `error:19`/`error:20`-class text): the chain failed at the missing PSA anchor —
  P2(a) is unreachable in the stock lane for the **anchor** reason (§4.3). The
  only path left is variant **F** (our own anchor), which proves the verifier's
  logic and never the official package.
* **Row 11 with a digest/content error** (`PKCS7_signatureVerify:digest
  failure`/`content verify error`): the content does not match its signature —
  P2(a) is unreachable for the **signature** reason (§5), independently of the
  anchor. This is also the direct answer to **U3**: 1.0.2k behaves like 4.1.1.
* **Row 8 present but no row 10**: the anchor path was read and the package CA was
  not usable — P2(a) is blocked earlier than crypto.
* **Row 14** (success) would mean the static picture is wrong: stop, re-derive,
  and say so before anything else is claimed.
* **Rows 12/15 only** (no DLT detail): P2(a) stays exactly as stated in the
  static note — unreachable for two independently proven reasons — and this run
  adds no runtime evidence either way. Record it as no-claim for U7.

## 6. Files (this package)

| file | role |
|---|---|
| `emulator-rt/guest-src/nac_swl_validate_probe.c` | helper: `dlopen` + one `SwlProdValidateMedia` call, `NAC_SWL_HELPER_*` markers |
| `emulator-rt/guest-src/build_swl_validate_probe.sh` | zig arm-linux 2.18 `-nostdlib` build (+ `hostcheck`) |
| `emulator-rt/guest/nac-swl-validate-probe` | the built guest binary (packed into `/nac`) |
| `emulator-rt/guest/swl-probe.sh` | guest entry: read-only mount check, one call, `NAC_SWL_ENTRY_*` |
| `tools/swl_validate_session.py` | the gated session (paced entry, end-marker wait, own QEMU only) |
| `tools/swl_validate_run.sh` | staging, transport image, hashes, evidence, readout, READY/preflight |
| `tools/swl_validate_readout.py` | §6.3 ladder classifier + ACCEPT line |
| `tests/test_swl_validate_readout.py` | 29 offline tests (synthetic logs + wiring) |
| `tools/re_elf.py`, `tests/test_re_elf.py` | ELF32 header-index fix + regression (SWL note §9 caveat) |
| `tools/prepare_rt.py` | `build_swl_validate_probe()` wired into the build |

---

## 7. retry3 — the entry mechanism (offline analysis, 2026-12-07)

Offline work only: **no QEMU ran for this section.** Everything below is read
from the retry1/retry2 consoles (`/tmp/nac-swl-9`, `/tmp/nac-swl-9b`,
`/tmp/nac-swl-9c`) and the source.

### 7.1 Root cause of the retry2 miss (`no_end_marker rc=5`)

The board recorded "the one-shot write must be qemu_rt3's chunked
echo-paced `send_guest_entry`". The consoles say that is *half* the story.
There were **two independent defects**, and the second is the one that moved
the entry outside the window:

1. **This lane never prints a `/ # ` prompt, and never could.**
   `qemu_rt3.boot()` appends `rdinit=/bin/sh` for the diagnostic lane
   (`tools/qemu_rt3.py:999`). `swl_validate_session.py` calls
   `qemu_rt3.qemu_argv()` **raw** and never adds it, so the *stock firmware
   initramfs* runs its own `/init` → earlyaudio → `switch_root` → systemd
   (PID 1) → `early-init.sh`. There is no interactive shell in this lane at
   all. Confirmation: `/ # ` occurs **0 times** in all three consoles, while
   `Unpacking initramfs` and `Switching root` occur 3× each.

2. **The "blind" fallback was not blind, and it ran after the window.**
   The old flow was: wait up to `--entry-timeout 180` s for the prompt →
   `time.sleep(15)` → *then* type. So the entry was committed **≈195 s of host
   wall** after QEMU start. Retry2's console shows the echo landing at kernel
   ts ≈97–102 s, long after `[early Audio] Switching root` at 5.13 s: the bytes
   went into the systemd console. The emulated tty swallows most of a long line
   when nothing is reading it, so only the first 8 bytes (`NAC_SWL_C`) survived
   — exactly the single `NAC_SWL_` hit the board counted.

The window the entry must land in, from the same console (kernel timestamps):

| kernel ts | event |
|---|---|
| 2.08 s | `Unpacking initramfs...` (earliest reliable mark) |
| 4.31 s | `[early Audio] Prepare+Init eMMC-Card` |
| 4.57 s | `[early Audio] Mounting final rootfs` |
| 4.85 s | `[early Audio] Moving filesystem` |
| **5.13 s** | **`[early Audio] Switching root (init:/sbin/init)` — window closed** |

So the window is **≈3.05 s of guest time**, of which earlyaudio spends the last
0.82 s mounting and moving the rootfs.

### 7.2 The fix (`tools/swl_validate_session.py`)

The session now uses the diagnostic lane's mechanism exactly, with the pacing
corrected for this lane's window:

* **boot mark** = `Unpacking initramfs` (a `/ # ` prompt is still accepted, for
  a shell that prints one). No mark within `--entry-timeout` ⇒ **rc=5,
  `reason=no_boot_mark`** (or `boot_window_missed_switch_root_before_mark`) and
  **nothing is typed**.
* **type at once**: `ENTRY_START_DELAY = 0.5` s replaces the old `sleep(15)`,
  and the entry no longer waits for a prompt that cannot appear.
* **chunked + echo-paced**: `ENTRY_CHUNK = 16` bytes per write, the next chunk
  only after the console echoed the previous one (`ENTRY_ECHO_TIMEOUT = 10` s);
  a stalled echo cancels the partial line (`^C`, newline) and re-types once
  (`ENTRY_ATTEMPTS = 2`; `swl-probe.sh` is idempotent).
* **pace**: `SWL_ENTRY_PACE = 0.01` s/byte. The witness lane's 0.03 s/byte
  needs **5.5 s** for the 184-byte line and cannot fit a 3.05 s window; the
  emulated UART is 115200 baud (≈87 µs/byte), so 0.01 still has a >10× margin.
  Retry2 proved the bytes that *did* land arrived intact (`NAC_SWL_C` echoed
  cleanly) — the loss was the window, not corruption.
* **hard fail, never a guess**: only `NAC_SWL_*_END` is a pass. A `switch_root`
  or a silent console ⇒ **rc=5** with `reason=no_end_marker`,
  `helper_or_entry_failure`, `entry_line_not_accepted` or `serial_pipe_down`.
* the old bounded `SHELL_PROMPT` re-type after a failure is **gone** — it could
  only ever fire after the window had closed.

### 7.3 Offline tests

`tests/test_swl_session_entry.py` — 13 tests, no QEMU, driving the real
`Console` / `type_entry` code against a simulated guest timeline (fast and slow
earlyaudio, a window that closes mid-line, a missing boot mark, a silent
helper). `tests/test_swl_validate_readout.py` is updated for the new constants.
Run them with:

```sh
python3 -m unittest tests.test_swl_session_entry tests.test_swl_validate_readout -v
```

### 7.4 retry3 — the one-line gated command (for the LEAD)

The `SIX`/diagnostic lanes and this session are the same image, so **run the
runtime build once in THIS worktree first** (a `rt.cpio.gz` built in another
worktree is the wrong overlay):

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-swl-entry && NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

(`prepare_rt` is a build, not a QEMU run; per `AGENTS.md` treat it as occupying
**2 gate slots** while it runs.)

Then the slot (replace `<slot>` with the granted slot; ports shift by
`100*(slot-1)`):

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-swl-entry && rm -rf /tmp/nac-swl-9d && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=<slot> NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u tools/swl_validate_session.py --run-dir /tmp/nac-swl-9d
```

`rm -rf /tmp/nac-swl-9d` is in the line because the session refuses a non-fresh
run dir (`run_dir_not_fresh`) and this name will be reused by a retry4. Delete
its console **only** after the lead has read it.

`/tmp/nac-swl-9d` is a **short absolute** run dir: QEMU opens `qmp.sock` with
`cwd=firmware/`, and unix-socket paths cap at 104 bytes
(`/tmp/nac-swl-9d/qmp.sock` = 24 bytes; the session refuses a longer one with
`unix_socket_path_too_long`). It must also be **fresh** — delete a stale one
first (`run_dir_not_fresh` otherwise).

### 7.5 Preflight checklist (before the slot)

| # | check | why |
|---|---|---|
| 1 | `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` **in this worktree** | `rt.cpio.gz` must carry **this** branch's `/nac/swl-probe.sh` + `nac-swl-validate-probe`; a build from another worktree silently runs the old probe |
| 2 | `--run-dir` short AND fresh | 104-byte unix-socket cap; `run_dir_not_fresh` if `console.log`/`qmp.sock`/`qemu-stderr.log` already exist |
| 3 | SWL transport image present under `SWL_EXTRACT` (`MediaHeader/MediaVersion.ini`) | `swl-probe.sh` refuses to call the verifier without a read-only mount |
| 4 | `NAC_RT_DLT=1` | dlt-daemon up, so the helper's `dlsOpenDLT()` has a target |
| 5 | host SHA-256 of `rootfs-sd.img` recorded before/after | the lane is `snapshot=on`; a change fails the run closed |
| 6 | read the result with `tools/swl_validate_readout.py` | **only an `ACCEPT row=` line is a verdict** |

### 7.6 What retry3 can and cannot claim

* **Win condition:** a console with `NAC_SWL_ENTRY_END helper_rc=<n>` ⇒ the
  session rc=0, and the readout can name the first ladder row.
* **Still no-claim on:** `no_end_marker`, `no_boot_mark`,
  `entry_line_not_accepted`, or rows 12/15 only (DLT detail not visible —
  §4.1). **P2 stays no-claim until an `ACCEPT row=` line exists.**
* **Not a P2(a) pass under any outcome**: `installable=false` and
  `vehicle_tested=false` stand (§4.3, §5).

---

## 8. retry4 — the extra.cmd-delivery variant (offline analysis, 2026-12-07)

Offline work only: **no QEMU ran for this section.** Everything below is read
from the retry3 console (`/tmp/nac-swl-9d`), `tools/qemu_rt3.py`,
`tools/six_tile_witness.py` and `emulator-rt/guest/*`.

### 8.1 What retry3 actually produced (the motivating observation)

* `SWL_SESSION_BOOT_MARK seen=1`, line typed in 16-byte echo-paced chunks,
  then `entry_line_not_accepted` → rc=5.
* `grep -c NAC_SWL_ /tmp/nac-swl-9d/console.log` = **0**: no marker of ours
  (not even `NAC_SWL_ENTRY_BEGIN`, which the initramfs shell would have printed
  had the line executed) reached the console.
* Window in the same console: `Unpacking initramfs` at kernel ts **1.77 s**,
  `[early Audio] Switching root` at **5.18 s**. The earlyaudio `switch_root`
  ends the window; nothing typed after it can reach a shell.
* Both boot attempts repeated it, so this is not a one-off UART hiccup.

### 8.2 The discriminator: use the lane that is already proven

`tools/qemu_rt3.py`'s diagnostic lane (`rdinit=/bin/sh`) is the boot every
`six_tile_witness` run uses and proves: initramfs shell → `send_guest_entry`
(short probe newline, export preamble with per-name verification, echo-paced
line, guest marker) → `rt-start.sh`. Once the guest is up, the shell keeps
polling `run_dir/extra.cmd` (`qemu_rt3._watch_extra`) and delivers every
change as `chroot /mnt/root /bin/sh -c '<text>'` — i.e. against the REAL
firmware rootfs, which is where `libswlprodext.so` lives.

The FLEET-BRIEF trap ("the guest shell stops consuming extra.cmd after the
tile start") is a **tile-start** trap. retry4 starts no tile; the mailbox
command is a single ~450-byte line (the mailbox truncates long one-liners),
and the session proves the mailbox is alive with its own marker BEFORE the
probe is posted.

### 8.3 The session (`tools/swl_validate_session2.py`)

Stages, each with a console line of its own:

| stage | marker | meaning |
|---|---|---|
| boot | `SWL_SESSION_BOOT_MARK` | `rdinit=/bin/sh` prompt (`qemu_rt3.SHELL_PROMPT`) |
| entry | qemu_rt3's own `guest entry: … guest confirmed the entry` | `rt-start.sh` reported a guest marker |
| mailbox | `NAC_SWL_SESSION_READY rc=0 slot=<n>` | the SHELL printed it: the mailbox is consumed |
| delivered | `NAC_SWL_SESSION_BEGIN stage=probe delivered=<dir> media=<m>` | the guest FOUND `swl-probe.sh` and is running it |
| result | `NAC_SWL_ENTRY_END helper_rc=<n> mount_ro=<0\|1>` | the probe finished; the readout classifies |

Fail-closed reasons (all rc=5, all printed by the host): `no_initramfs_prompt`,
`guest_entry_not_confirmed`, `mailbox_no_answer`, `probe_not_started`,
`probe_delivery_timeout`, `mailbox_write_not_consumed`, `probe_failure`,
`no_end_marker`, `serial_pipe_down:*`. **A probe FAIL line is decided BEFORE
the END line** — `swl-probe.sh` prints its own `END helper_rc=none` after
every FAIL, so "END present" alone would be a false pass.

Two safety properties the guest side carries:

* **re-delivery guard**: the mailbox re-delivers a command whose text
  changed; `swl-probe.sh` writes `/tmp/nac-swl-probe.running` (tmpfs) and a
  second run prints `NAC_SWL_ENTRY_REDELIVER` instead of calling
  `SwlProdValidateMedia` twice;
* **read-only mount, unchanged**: `mount -t ext4 -o ro,noload`, then
  `/proc/mounts` must show `ro`, else `NAC_SWL_ENTRY_FAIL
  reason=transport_not_read_only`. New: `NAC_SWL_ENTRY_MEDIA` records the
  `MediaVersion.ini` byte size + sha256 read through that mount (evidence
  only), and `NAC_SWL_MEDIA_DEVICE` is an optional device HINT (inside the
  chroot udev is not running, so `blkid -L` can find nothing) that only skips
  the label scan.

Package transport in this lane: the image is attached to QEMU user-mode as
`-drive file=<img>,if=none,id=swlpkg,format=raw,readonly=on` +
`-device virtio-blk-device,drive=swlpkg` (guest `/dev/vda`). QEMU refuses
writes and the guest mounts it `ro` — two independent locks. The SD image
still comes from `qemu_rt3.qemu_argv` (`format=raw,snapshot=on`); the file
never builds a drive of its own.

### 8.4 Slot ports (a bug this variant would otherwise inherit)

`qemu_slots.env_for_slot()` names only the HMI port. The combined lane also
reads `NAC_RT_PORTS` and `NAC_RT_MODE`; without them a slot-9 assignment still
binds slot 1's 5555/5556. `swl_validate_session2.lane_env()` now sets
`NAC_RT_MODE=combined`, `NAC_RT_PORT`, `NAC_RT_PORTS=<hmi>,<hmi+1>` and
`NAC_TILE_PORT_BASE` from the resolved slot (slot 9 → 6355/6356), and slot 0
keeps the legacy ports.

### 8.5 Offline tests

```sh
python3 -m unittest tests.test_swl_session_extra_cmd \
                   tests.test_swl_session_entry \
                   tests.test_swl_validate_readout -v
```

`tests/test_swl_session_extra_cmd.py` (36 tests) drives the REAL
`ProbeDelivery` state machine, the REAL `probe_command` text and the REAL
runner script against a **simulated extra.cmd consumption timeline**:

* happy timeline: READY → BEGIN → END, rc=0, and the readout on that console
  prints `ACCEPT row=12` (no-claim wording, `vehicle_tested=false`);
* the FLEET-BRIEF trap (`consume=False`) → `mailbox_no_answer`, probe never
  started;
* truncated mailbox (liveness answers, probe command lost) →
  `probe_delivery_timeout`;
* `probe_not_found` → `probe_not_started`; silent probe → `no_end_marker`;
  failing probe → `probe_failure` even though its END line is present;
* a stale END printed before the probe post never counts;
* re-delivery of the probe text does not start a second probe;
* the command text is one line, has no single quotes (the mailbox re-quotes),
  passes `sh -n` in its wrapped form, and stays under the 1015-byte budget;
* the boot argv carries `rdinit=/bin/sh` and keeps `snapshot=on` on the SD
  image; the package drive is `readonly=on`;
* slot 9 never falls back to 5555/5556; slot 0 keeps the legacy ports;
* the runner refuses without a GO (exit 4), rejects stream park, prints the
  exact one-liner, and never starts QEMU outside the gate.

### 8.6 retry4 — the one-line gated command (for the LEAD)

Prerequisites, once, **in this worktree** (a `rt.cpio.gz` built elsewhere is
the wrong overlay):

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-swl-extra
ln -s /Users/marko/Documents/peugeot/firmware firmware   # if not linked yet
sh tools/swl_validate_run2.sh build                      # prepare_rt, 2 gate slots
sh tools/swl_validate_run2.sh image                      # host only, ~4.3 GB under emulator-rt/images
sh tools/swl_validate_run2.sh preflight                  # every `ok`, no QEMU
```

Then the slot (replace the slot in `NAC_QEMU_SLOT_PREF` and the run dir if
the granted slot is not 9):

```sh
cd /Users/marko/.local/share/opencode/worktree/b7cbce/fleet-swl-extra && rm -rf /tmp/nac-swl-9e && NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=9 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u tools/swl_validate_session2.py --run-dir /tmp/nac-swl-9e
```

`rm -rf /tmp/nac-swl-9e` is in the line because the session refuses a
non-fresh run dir (`run_dir_not_fresh`); delete an old console only after the
lead has read it. `/tmp/nac-swl-9e/qmp.sock` is 24 bytes, far under the
104-byte unix-socket cap.

### 8.7 What retry4 can and cannot claim

* **Win condition:** console shows `NAC_SWL_SESSION_BEGIN` and
  `NAC_SWL_ENTRY_END helper_rc=<n>` ⇒ session rc=0 ⇒ the readout prints
  `ACCEPT row=<n>`. Only then may the ladder branch be quoted.
* **No-claim on:** every `SWL_SESSION_FAIL` reason in §8.3, and rows 12/15/13
  only (DLT detail invisible in the helper's process — §4.1). **P2 stays
  no-claim until an `ACCEPT row=` line exists.**
* **Unverified in this package:** that the guest shell keeps polling
  `extra.cmd` AFTER `rt-start.sh` returns in THIS lane (observed only through
  the witness lanes, which start tiles; the liveness marker is exactly the
  runtime answer to that question — a missing `NAC_SWL_SESSION_READY` is the
  observation, not a guess); that `virtio-blk-device` binds to an enabled
  driver in the stock kernel (a missing `/dev/vda` shows up as
  `NAC_SWL_ENTRY_FAIL reason=transport_image_not_found` or
  `transport_not_read_only`, never as a verdict); and DLT detail visibility
  (§4.1).
* **Not a P2(a) pass under any outcome**: `installable=false` and
  `vehicle_tested=false` stand.

### 8.8 Known grant/lane conflict (read before running 8.6)

The fleet grant for this lane is `NAC_RT_SMP=1`. `qemu_rt3.qemu_argv()` always
appends `-nic user,model=imx.enet` and (with `NAC_RT_STREAM_PARK=0`) its
hostfwd; QEMU's slirp hostfwd requires at least two guest CPUs, so `-smp 1`
is **expected** to abort QEMU before the guest starts on this host. The 8.6
line is kept byte-identical to the grant (the lead owns the slot env) and is
marked **UNVERIFIED**: if QEMU refuses to start, the fallback is
`NAC_RT_SMP=2` (or leaving `NAC_RT_STREAM_PARK` at its default). Either way a
refusal is a harness outcome, not a verdict.

