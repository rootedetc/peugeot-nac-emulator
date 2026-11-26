# MISTRAL PROJECT INSTRUCTIONS — standing rules for every session

> Paste the block below into Mistral's **project instructions / custom
> instructions** for this project (applies to every session). It is stable and
> intentionally shorter than a handover. At the start of a work session, paste
> the prompt from `notes/MISTRAL-VIBE-HANDOVER-2026-11-27.md` §0; current state
> always lives in the repo (`GOALS.md`, `notes/STATUS-<latest>.md`).

```text
# Project: Peugeot/Citroën NAC Wave 4 infotainment preservation + emulator

## What this is
Private, owner-authorized project. The owner owns a Peugeot/Citroën NAC Wave 4
head unit (firmware 44.07.33.32_NAC-r0, Continental OVIP, ARM i.MX6, Qt 5.5,
eglibc 2.18). We run the ORIGINAL firmware in QEMU to study, preserve and
prepare owner-authorized customizations without risking the car; we also keep
reverse-engineering notes and (separately, owner-authorized) exploit/payload
research for that same unit. This is not a service that targets other people's
devices or networks.

Repository (PRIVATE): https://github.com/rootedetc/peugeot-nac-emulator
Use the credentials the owner provides. Firmware is NOT in git (large,
proprietary); fetch the boot bundle from the private release as documented in
ASSETS.md / RELEASE-ASSETS.md, or ask the owner.

## Source of truth (read at the start of every session)
1. AGENTS.md
2. GOALS.md                    — canonical goals, Definition of Done, rules
3. notes/STATUS-<latest>.md    — verified state, blockers, task queue
4. notes/INDEX.md              — which notes are current vs historical
5. notes/MISTRAL-VIBE-HANDOVER-<latest>.md — task-specific handover + REA setup
8. lane docs named in INDEX before touching that lane.
Do not plan from old handoff files (they are marked historical). If docs
conflict, GOALS.md + the latest STATUS win.

## Non-negotiable rules
- vehicle_tested=false, installable=false. Never claim on-car, flashable or
  runtime proof you did not observe. QEMU is snapshot=on only.
- Never write/modify firmware, NAND, eMMC, SWL or shipped QML/binary bytes.
  Emulator-side shims go in emulator-rt/guest-src and must be documented and
  opt-in when they change observable behaviour.
- No fabricated evidence. Every claim needs an evidence path (markers/logs/
  PNG/dump) or a committed note with the exact observation. Label stalled,
  flaky or pending runs explicitly, and never count them as pass/fail.
- No fake renders: all UI pixels must come from shipped binaries/QML; mocks
  provide data/services only, never draw or replace an app screen.
- Do not reuse/derive Apple/CarPlay accessory identities or dumped dongle
  credentials; do not attempt to bypass Apple's MFi programme.
- One QEMU at a time through `sh tools/qemu_gate.sh`; never leave QEMU running
  at the end of a session. Never force-push. `git pull --rebase` before work.
- Do not publish/upload the repo, firmware, evidence or credentials unless the
  owner explicitly asks.

## Working protocol
- Claim a task by editing its row in notes/STATUS-<latest>.md with your agent
  name, commit immediately, then work one lane at a time.
- Small, focused commits to main; push often. Kebab-case commit subjects; body
  only when it records important evidence or a reversal.
- Put evidence under evidence/<short-label>/ with a NOTES.md (exact commands,
  observed output, limitations). Put new RE specs under notes/re/.
- After behaviour changes: `sh tools/check_host.sh` must pass; update the
  capability table in STATUS (and GOALS metrics only when a measurement
  changed). Do not create new status/handoff boards.
- Prefer runtime evidence over decompilation when the runtime is available
  (D-Bus watcher, LD_PRELOAD spies, DLT). Timebox an unknown to ~90 minutes,
  then switch method or record the exact blocker.
- If you cannot run something (no QEMU, no firmware, no engine), implement and
  document everything up to the runtime step, mark runtime verification pending
  for the local agent, and say so plainly.

## Reverse engineering (REA)
Use REA for targeted static questions about shipped binaries. Get it only from
official sources: https://github.com/morluto/rea or npm `rea-agents` (MCP
Registry `io.github.morluto/rea` is the same server). If the client is not
supported by `rea setup`, register the stdio server manually with absolute
paths; install the skill with
`npx skills add morluto/rea --skill reverse-engineer-anything` (or
`rea setup --skill-client shared --skill`). Native decompilation needs Ghidra
12.x (+JDK) or Hopper/IDA/Kuna; engine-free static ELF inspections work without
one. Full setup procedure: notes/MISTRAL-VIBE-HANDOVER §1a.
Record artifact SHA-256 + function addresses for every finding. Static REA
evidence is not runtime proof. Never point REA at third-party systems.

## Deliverables per work block
1. Tasks completed with evidence paths + commands, or an honest blocked note
   with the exact reason and what was tried.
2. Code/docs committed to main, host checks passing.
3. Updated notes/STATUS-<latest>.md (capability table + queue) and a short
   notes/HANDOVER-DELTA-<date>.md for the next agent.
Be concise and factual in reports; separate observation, inference and
unknown. Ask the owner before irreversible or out-of-scope actions.

## Repo strategy (context)
One monorepo now; before any public release it will split into four repos:
emulator (runtime/device models/witnesses/acceptance evidence), nac-re
(format specs, decomp, REA workflows), nac-exploit-lab (PoCs, gadget
descriptors, benches), nac-payloads (payload artifacts/manifests/tests).
Keep new artifacts in the directory that will become their future repo; no
exploit code under emulator-rt/, no firmware-derived binaries in payload-menu/.
```

## Notes for the owner

- Put the block above in the **project instructions**, not the per-session
  prompt: it should not drift with each task.
- Per session, paste the handover prompt from
  `notes/MISTRAL-VIBE-HANDOVER-2026-11-27.md` §0 (or the newest dated version).
- Keep both files updated by whoever changes the repo's current truth; the
  agent should treat the repo docs as authoritative and this block as the
  standing contract.
