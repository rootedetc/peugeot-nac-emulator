# AGENTS.md — instructions for AI agents working in this repo

**Read in this order before doing anything:**

1. `GOALS.md` — canonical goals, Definition of Done, operating rules
   (monorepo now, research material already split out), lanes.
2. `notes/STATUS-2026-11-27.md` — verified state, blockers B1–B6, task queue
   (claim tasks there by editing the row + committing).
3. `notes/INDEX.md` — which notes are current vs historical.
4. `notes/CLOUD-AI-HANDOVER-2026-11-27.md` — full handover, commands, REA usage,
   traps, and the definition of done for the current work block; Mistral Vibe
   Cloud users start from `notes/MISTRAL-VIBE-HANDOVER-2026-11-27.md`;
   standing per-session rules for Mistral: `notes/MISTRAL-PROJECT-INSTRUCTIONS.md`.

Do not open REPORT.md, notes/EXPLOIT-AND-PAYLOADS.md, or the nac-exploit-lab
repo unless the task explicitly requires it.

**Non-negotiables:** `vehicle_tested=false`, `installable=false`; QEMU
`snapshot=on` only; never write firmware/NAND/eMMC/SWL; never fake renders or
evidence; no edits to shipped firmware/QML/binary bytes; one QEMU at a time via
`tools/qemu_gate.sh`; leave no QEMU running; `git pull --rebase`, small commits,
never force-push.

Scoped exception to "`snapshot=on` only", added 2026-11-28 for the instant-boot
lane only (design review 7b015b5, `notes/instant-boot-2026-11-28.md`): the
`--snapshot`/`--resume` path boots the SD slot from
`emulator-rt/images/nac-instant.qcow2`, a gitignored overlay whose *backing
file* is the read-only firmware `rootfs-sd.img`. QEMU opens backing files
read-only, so the firmware image is still never written — the rule's intent —
and every run records the base sha256 before/after as evidence
(`evidence/instant-boot-*/instant-*.json`). All other lanes keep `snapshot=on`.

**Quick commands:** `sh tools/check_host.sh` (host checks) ·
`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` (build the guest runtime) ·
`./run-real.sh --scale 2` (interactive) ·
`python3 tools/bench_boot.py --label <name> --env NAC_RT_SMP=4 --deadline 2400`
(boot benchmark) · full witness/stock-lane commands in the handover §2.

**Documentation rule:** current truth lives only in `GOALS.md` +
`notes/STATUS-<date>.md` + `notes/INDEX.md`. If you change behaviour, update the
capability table/evidence, not a new handoff note.
