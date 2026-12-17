# AGENTS.md — instructions for AI agents working in this repo

**Read in this order before doing anything:**

1. `GOALS.md` — canonical goals, Definition of Done, operating rules
   (monorepo now, research material already split out), lanes.
2. `notes/STATUS-2026-12-14.md` — **current board**: verified results and
   remaining checks.
3. `notes/INDEX.md` — which notes are current vs historical.
4. `notes/FLEET-BRIEF-2026-11-29.md` — hard rules for parallel agents: gate
   slots, port discipline, capacity, evidence rules.
5. `notes/STATUS-2026-12-12.md`, `notes/STATUS-2026-12-11.md`,
   `notes/STATUS-2026-12-10.md`, `notes/STATUS-2026-12-09.md`,
   `notes/STATUS-2026-12-08.md`, `notes/STATUS-2026-12-07.md`,
   `notes/STATUS-2026-12-06.md`, `notes/STATUS-2026-11-29.md`,
   `notes/STATUS-2026-11-28.md` and
   `notes/CLOUD-AI-HANDOVER-2026-11-27.md` — earlier boards/handovers, for
   detail and traps (not for planning).

Do not open REPORT.md, notes/EXPLOIT-AND-PAYLOADS.md, or the nac-exploit-lab
repo unless the task explicitly requires it.

**Non-negotiables:** `vehicle_tested=false`, `installable=false`; QEMU
`snapshot=on` only; never write firmware/NAND/eMMC/SWL; never fake renders or
evidence; no edits to shipped firmware/QML/binary bytes; **QEMU only through
`tools/qemu_gate.sh`** — up to ten at once on the owner Mac (24 GiB / 10
cores; host-class verified 2026-12-06) with `NAC_QEMU_SLOTS=10` +
`NAC_QEMU_SLOT_PREF=1|..|10` (ports shift by 100/slot from
`tools/qemu_slots.py`); 2 slots during a `prepare_rt` build; the old 3-slot
cap was the 4 GiB cloud sandbox, not this host;
never outside the gate, and leave none running; `git pull --rebase`, small
commits, never force-push.

Scoped exception to "`snapshot=on` only", added 2026-11-28 for the instant-boot
lane only (design review 7b015b5, `notes/instant-boot-2026-11-28.md`): the
`--snapshot`/`--resume` path boots the SD slot from
`emulator-rt/images/nac-instant.qcow2`, a gitignored overlay whose *backing
file* is the read-only firmware `rootfs-sd.img`. QEMU opens backing files
read-only, so the firmware image is still never written — the rule's intent —
and every run records the base sha256 before/after as evidence
(`evidence/instant-boot-*/instant-*.json`). All other lanes keep `snapshot=on`.

**Quick commands:** `sh tools/check_host.sh` (host checks) ·
`NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=1 sh tools/qemu_gate.sh <cmd>` (gated run) ·
`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (build the guest runtime) ·
`sh tools/qemu_gate.sh ./run-real.sh --scale 2` (interactive) ·
`sh tools/qemu_gate.sh python3 tools/bench_boot.py --label <name> --env NAC_RT_SMP=4 --deadline 2400`
(boot benchmark) · witness/stock-lane references in `notes/INDEX.md`.

**Documentation rule:** current truth lives only in `GOALS.md` +
`notes/STATUS-<date>.md` + `notes/INDEX.md`. If you change behaviour, update the
capability table/evidence, not a new handoff note.
