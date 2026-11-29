# carplay-fleet-run1 — no boot: the lane looked for its images in this worktree

**When:** 2026-11-29 ~20:14, one gated slot (gate acquired pid 34048, released).
**Command:** `CARPLAY_EVIDENCE=evidence/carplay-fleet-run1 CARPLAY_DEADLINE=240 sh tools/qemu_gate.sh python3 -u tools/carplay_combined_witness.py`
**Verdict:** `CARPLAY WITNESS NO_CLAIM` — and this is **not** a guest result.

## What happened

The driver printed, before any QEMU argv was built:

```
[Errno 2] No such file or directory: '/…/worktree/b7cbce/fleet-carplay-profile/emulator-rt/images/.qemu-rt.lock'
Guest launcher exited (1); logs in /tmp/nac-visible-2g351pgp
```

`tools/qemu_rt3.py` opens its single-session lock at `RT / '.qemu-rt.lock'`
with `RT = ROOT / 'emulator-rt/images'`. `emulator-rt/images/` is gitignored
(`.gitignore`: `# --- built images (prepare_rt.py regenerates)`) and is only
created by `tools/prepare_rt.py`, which had never been run in this worktree.
On a fresh agent worktree the lane therefore dies with a bare `OSError`
**before** the guest is booted.

Proof the guest never started: `/tmp/nac-visible-2g351pgp/` holds only
`extra.cmd` — no `console.log`, no `qemu-stderr.log`, no `qmp.sock`;
`summary-guest-exit.json` has `app_pid_marker: false`,
`carplay_preload_marker: []`, and `console-guest-exit.log` /
`app-log-guest-exit.txt` are 0 bytes.

## So what this run does say

- It does **not** touch the CarPlay claim: no diagnostic `CAPP_*` line exists,
  and no `NAC_CARPLAY_PROFILE_APPLIED` was possible.
- Everything still known about the shim stands unchanged: the shared
  `falcon-apps/emulator-rt/images/rt.cpio.gz` (19:28) carries the shim and its
  build is byte-identical to this worktree's source
  (`libNacCarPlayProfile.so` sha256 `c907a56d…`, source `ff35eccc…`), so a
  rebuild was **not** what was missing — only the per-worktree `images/`
  directory the lock lives in.

## Fix (same branch)

`tools/qemu_rt3.py`: before opening the lock, create the images directory when
its parent exists, and if it cannot (no runtime built at all) raise a clear
`RuntimeError` naming `python3 tools/prepare_rt.py` instead of an `OSError`.
Locked by `tests/test_carplay_profile.py::MissingWorkspaceTest`.

**Next discriminating command** (needs a granted slot): run the same command
with the images directory present — either
`python3 tools/prepare_rt.py` in this worktree, or pointing the lane at the
already-built shared runtime — then read `CAPP_*` from the console.
