# MISTRAL VIBE CLOUD — handover note (2026-11-27)

> Paste §0 into Mistral Vibe Cloud. It is written for a cloud agent that has
> shell/git/python and possibly the REA MCP server, but may NOT have the macOS
> QEMU lane or the 13 GB firmware tree. §1–§5 are the detail it should read
> from the repo after cloning.

---

## §0 — Paste-ready prompt

```text
You are taking over a private, owner-authorized automotive preservation and
emulation project: a Peugeot/Citroën NAC Wave 4 infotainment head unit
(firmware 44.07.33.32_NAC-r0, Continental OVIP, ARM i.MX6, Qt 5.5, eglibc 2.18).
The owner owns the unit. The project runs the ORIGINAL firmware under QEMU so the
owner can study/preserve it, test UI and guest-script compatibility, and prepare
owner-authorized customizations without risking the car. This is not a service
that targets other people's devices or networks: do not attack, scan, or touch
anything that is not the owner's local artifacts (firmware, QEMU guest, the
owner's own unit under supervision).

Repository (PRIVATE): https://github.com/rootedetc/peugeot-nac-emulator
Clone with the credentials the owner gives you. Firmware is NOT in git.

READ FIRST, in this order:
  1. AGENTS.md
  2. GOALS.md                                  (canonical goals/DoD/rules)
  3. notes/STATUS-2026-11-27.md                (verified state, blockers, queue)
  4. notes/INDEX.md                            (current vs historical docs)
  5. notes/CLOUD-AI-HANDOVER-2026-11-27.md     (generic detail: commands, REA, traps)
  6. notes/UPSTREAM-WATCH-2026-11-27.md        (public projects we reuse/diff)
  7. lane docs named in notes/INDEX.md before touching that lane.

WHAT YOU ARE HERE TO DO (priority order). Some tasks need the QEMU runtime that
lives on the owner's Mac; if you cannot boot the emulator, do everything up to
the runtime step, commit it, and mark the runtime verification as pending for
the local agent. Never claim a runtime result you did not observe.

  P0  Boot-time and harness work that can be done statically/offline:
      analyse the boot path (notes/BOOT-SPEED-2026-11-25.md), prepare code
      changes/bench plan for the owner Mac; verify host checks pass.
  P1  ✅ MET 2026-11-27 — keep regression-green. USB device-model fault-injection
      milestone: the emulated test device drives the SHIPPED kernel's
      usb_serial_probe() to the designated code path inside the guest; the
      guest-side marker (NAC_USB_OVERFLOW_RAN) proves it. The descriptor
      generator lives in the private companion repo
      (../nac-exploit-lab/repos/psa-nac-usbserial-overflow/lab/gen_blob.py,
      located via NAC_LAB_DIR). Evidence: evidence/usb-overflow-emu/.
  P2  Exercise the update-package verifier: map swl-manager/libsecuUtils CMS
      path, MediaVersion.ini/HashList.ini parsing, and build package crafters
      (benign; the invalid official package is a safe oracle). Public analysis:
      https://github.com/Steprant/peugeot-nac-android-auto-fullscreen/issues/2
  P3  Real-UI breadth: Apps HOME return, status-line clock/temperature,
      Nav stack (navigationcore providers, GenKit persistence, NavKit NDS
      crash). These need runtime boots; do the static RE + code changes, mark
      runtime verification pending.
  P4  CarPlay feasibility (owner goal 7): write the reviewed feasibility note
      from notes/UPSTREAM-WATCH-2026-11-27.md §5 and our RE; do not attempt to
      replace Apple's licensed stack; design the phone-side test harness
      (orangecar or carplay-rs --simulate-iphone) as emulator tooling.
  Continuous: targeted RE with REA, tests, docs, evidence hygiene, board upkeep.

ENVIRONMENT / ASSETS
  - Python3, git, shell expected. Run `sh tools/check_host.sh` after changes
    (it needs no firmware/QEMU; it must pass).
  - Firmware: if `gh` is authenticated for the owner, fetch the private bundle:
        gh release download boot-assets -R rootedetc/peugeot-nac-emulator
        tools/fetch_boot_bundle.sh
    Otherwise the owner will provide the bundle tarball. The bundle contains
    rootfs-sd.img (1 GB ext4 rootfs), zImage, DTBs and the stock initramfs —
    enough for static RE and (on Linux) a loop-mounted rootfs:
        mkdir -p /tmp/nacroot && sudo mount -o loop,ro rootfs-sd.img /tmp/nacroot
    (if no sudo, use `debugfs`/`7z`/`virt-cat` or ask the owner for extracted
    binaries; never claim absence of a binary you could not read).
  - If QEMU + enough CPU are available on your host: `NAC_RT_MINIMAL=1 python3
    tools/prepare_rt.py`, then `--headless` witnesses; cloud sandboxes
    historically needed NAC_RT_SMP=4. If not, don't block: leave runtime
    verification pending.
  - REA (reverse-engineering MCP): get it ONLY from the official sources —
    https://github.com/morluto/rea or the npm package `rea-agents`. It is NOT
    pre-installed and Mistral Vibe is not in REA's supported-setup list, so
    connect it manually (full procedure in §1a below):
      * Node.js 22.x (>=22.23.4), 24.x (>=24.22.1) or 26.12.1+.
      * Install:  npm install --global rea-agents      (then `rea --help`)
        or run the server ad hoc:  npx -y rea-agents@latest mcp
      * Manual stdio registration in the agent's MCP config (absolute paths,
        `npm root -g` for the module root):
          {"mcpServers":{"rea":{"command":"/abs/node",
            "args":["/abs/node_modules/rea-agents/scripts/rea.mjs","mcp"]}}}
        (MCP Registry entry `io.github.morluto/rea` is the same server.)
      * Skill/instructions: `npx skills add morluto/rea --skill
        reverse-engineer-anything` or `rea setup --skill-client shared --skill`
        (installs under ~/.agents/skills); copy it to the client's skill
        directory if different, or read SKILL.md directly.
      * Native decompilation needs an analysis engine: install Ghidra 12.x + a
        supported JDK, then verify with `rea doctor --provider ghidra --json`
        and follow the printed remediation (Hopper/IDA/Kuna also work). Engine-
        free static ELF inspections work without it.
      * Use REA for targeted static questions (open_binary/analyze_function/
        decompile_all/search_strings/xrefs/trace_call_path). Record artifact
        SHA-256 + function addresses with every finding. If no engine can be
        installed, use the committed `decomp/` dumps plus `readelf`/`nm`/
        `objdump`, and mark decompilation-dependent questions pending.

NON-NEGOTIABLE RULES
  - vehicle_tested=false, installable=false. Never claim on-car, flashable or
    emulator-runtime proof you did not observe. QEMU is snapshot=on only.
  - Never write firmware/NAND/eMMC/SWL bytes; never modify shipped
    firmware/QML/binary files. Emulator-side shims only, documented and opt-in.
  - No fabricated evidence. Every claim needs an evidence path (markers/logs/
    PNG/dump) or a committed note with the exact observation. Label stalled or
    pending runs explicitly.
  - No fake renders: all UI pixels must come from shipped binaries/QML; mocks
    provide data/services only, never draw/replace a screen.
  - Do not reuse/derive Apple/CarPlay accessory identities or dumped dongle
    credentials; do not attempt to bypass Apple's MFi programme.
  - One QEMU at a time if you have one; never leave it running. Never force-push.
    Pull with --rebase before work; commit small and often; push main.

WORKING PROTOCOL
  1. `git pull --rebase`, read the board, then claim a task by editing its row in
     notes/STATUS-2026-11-27.md with your agent name and committing immediately.
  2. Work one lane at a time. Put evidence under `evidence/<short-label>/` with
     a NOTES.md (commands + observed output); record RE specs under `notes/re/`.
  3. Keep the capability table in STATUS current; update GOALS metrics only when
     a measurement changed.
  4. Prefer runtime tracing over decompilation when the runtime is available
     (D-Bus watcher, LD_PRELOAD spy `NAC_RT_STAT_SPY`, DLT); prefer REA for
     "what does this code do" questions. Timebox unknowns to ~90 minutes, then
     switch method or record the exact blocker.
  5. Update docs in place; do not create a new handoff note per session. Keep
     GOALS.md + notes/STATUS-<date>.md + notes/INDEX.md as the single truth.

DELIVERABLES PER WORK BLOCK
  1. Completed tasks with evidence paths/commands, or an honest blocked note
     with the exact reason and what you tried.
  2. Code/docs changes committed to main, host checks passing.
  3. Updated notes/STATUS-2026-11-27.md (capability table + task queue) and a
     short notes/HANDOVER-DELTA-<date>.md (what changed, what is pending,
     what to do next, new traps).
```

---

## §1 — Where to start on day 1 (recommended order)

1. `sh tools/check_host.sh` — establishes a green baseline (no firmware needed).
2. Read `notes/STATUS-2026-11-27.md` blockers and pick a task that does **not**
   require a boot, e.g.:
   - **T-RE-1** RCT resource-installation JSON schema from `pers_admin_svc`
     (mount the rootfs image; binary at `/usr/bin/pers_admin_svc`; exported
     symbols `persAdmCfgRctRead`, `persAdmCfgRctGetResourcesList`, plus JSON
     strings `resource-table-cfg.itz`, `custom_name`, `responsible`,
     `shared_public`, `install` rules). Deliverable: `notes/re/` spec + a
     synthetic install fixture that the local agent can test.
   - **T-EXPLOIT-1 (done 2026-11-27)** — QEMU USB test-device model: the
     device model, descriptor handling and byte-parity tests are complete;
     the runtime marker was proven in the emulator (`evidence/usb-overflow-emu/`,
     `tests/test_usb_overflow_blob.py`). Reference material lives in the
     private companion repo.
   - **T-VERIFY-1 static map** — locate `CMS_verify` call sites in
     `swl-manager`/`libsecuUtils.so` on the mounted rootfs, verify the public
     addresses (`0x3776f468` worker, `0x3776f874` verify) and the
     `MediaVersion.ini`/`HashList.ini` parsers; write the map + crafters plan.
   - **T-STATUS-1 static RE** — status-bar group item attach/window path and
     the 800×55 centre status-bar screen; produce the QML/bridge map for the
     pending reparent fix (`emulator-rt/guest-src/nac_hmi_trace.h`,
     `nac_statusline_shm.c`).
   - **T-CARPLAY-1** — CarPlay feasibility note from §5 of the upstream watch
     + firmware inventory (`libCarPlayAL.so`, CarPlay app/service, renderer
     separability). Do not attempt stack replacement.
3. Commit small; update the board; keep evidence honest.

## §1a — Getting REA (reverse-engineering MCP) in Mistral Vibe Cloud

REA is **not pre-installed**. Official sources only: <https://github.com/morluto/rea>
(MIT) and the npm package `rea-agents`. The skill bundle names
`rea-agents@6.10.1`; prefer `@latest` unless pinning for reproducibility.

### 1. Prerequisites
- **Node.js**: 22.x (>=22.23.4), 24.x (>=24.22.1) or 26.12.1+ (23/25/earlier
  26.x are unsupported). `npm` comes with the runtime; REA never upgrades
  Node/npm.
- **Linux owned-process prerequisite** (native/provider work only): a
  procps-compatible `ps` at `/bin/ps`, `/usr/bin/ps` or
  `/run/current-system/sw/bin/ps` (`apt install procps` / `dnf install procps-ng`).
- **Native analysis engine**: Ghidra 12.x + a supported JDK for decompilation
  (Hopper is commercial macOS/x86_64-Linux; IDA/Kuna also work if present).
  Engine-free static ELF inventory works without one.
- Skill installation needs no engine; it only installs instructions.

### 2. Install / connect (Mistral Vibe is not a `rea setup` supported client)
```bash
npm install --global rea-agents
rea --version
rea doctor --json            # shows detected clients/providers
```
Add this stdio server to the agent's MCP configuration (absolute paths;
`npm root -g` prints the global module root):

```json
{
  "mcpServers": {
    "rea": {
      "command": "/absolute/path/to/node",
      "args": ["/absolute/path/to/node_modules/rea-agents/scripts/rea.mjs", "mcp"]
    }
  }
}
```

- MCP Registry alternative: entry `io.github.morluto/rea` (npm `rea-agents`)
  launches the same server.
- Package-runner alternative: `npx -y rea-agents@latest mcp` (in config:
  `"command":"npx","args":["-y","rea-agents@latest","mcp"]` only if the client
  resolves `npx` reliably; absolute paths are safer).
- Restart/reconnect the client after editing MCP config, then verify the tools
  are actually exposed (list tools / call `binary_session`). A registration or
  skill alone does not prove the tools reached the model.
- Native Ghidra first import can take minutes: allow at least 450 s per tool
  call where the client has a timeout, and page `decompile_all` with
  limit/resume for large batches.

### 3. Install the investigation skill ("REA skills")
```bash
npx skills add morluto/rea --skill reverse-engineer-anything
# or from an installed REA (bundled, matching skill):
rea setup --skill-client shared --skill
```
This places `reverse-engineer-anything` under `~/.agents/skills/`. If the
client uses another skill directory, copy it there or have the agent read
`~/.agents/skills/reverse-engineer-anything/SKILL.md` plus its `references/`.
Use the connected server's actual tool list; do not guess schemas from the skill.

### 4. Analysis engine on Linux
1. Install a JDK supported by your Ghidra release (e.g. JDK 21) and Ghidra 12.2
   (`ghidra_12.2_PUBLIC_*.zip` from GitHub releases), unpack to
   `/opt/ghidra_12.2_PUBLIC`.
2. Point REA at it: run `rea doctor --provider ghidra --json` (or
   `rea setup --dry-run`) and apply the remediation it prints, using the exact
   setting key it names (e.g. `rea config --set <key>=/opt/ghidra_12.2_PUBLIC`).
   Rerun doctor until the provider check passes.
3. If Java/Ghidra cannot be installed on the host, stay with engine-free static
   inspections (`inspect_binary_layout`, `inspect_elf_notes`,
   `inspect_elf_dependencies`, `inspect_native_exports`,
   `inspect_binary_hardening`, `search_bytes`/`read_bytes` where supported),
   the committed `decomp/` dumps and `readelf`/`nm`/`objdump`; mark
   decompilation-dependent questions pending.

### 5. Scope and safety
REA reads only the targets you select and does not execute them unless you use
an explicit runtime tool. Point it at the owner's local artifacts only. Follow
its disclaimer: lawful research on software you own or are authorized to
examine.

## §2 — Known traps (see the generic handover for the full list)

- Don't fake a `snprintf`-style "results" section in notes; if you can't run it,
  say pending.
- `systemd --user` segfaults; the systemd1 shim is the replacement.
- Host-sent fake `sgnShowMainScreen` is ignored by apps (sender filter).
- W1 internal-app broker re-registration races the tile router (`NAC_W1_ONCE=1`).
- `mmc0 CMD5 -110` is known kernel SDIO probe noise, not necessarily a QEMU bug.
- Never call arbitrary QML vtable slots for group dumps (slot 2 crashes HMI).
- Don't reuse CarPlay dongle identities from public projects; MFi bypass is out
  of scope and legally/ethically hazardous.

## §3 — CarPlay (owner goal 7) in one paragraph

CarPlay's car side needs an MFi authentication coprocessor + Apple's licensed
Communication plug-in; **updating the NAC's CarPlay stack from public artifacts
is not achievable**. Realistic levers, all recorded in GOALS.md P5 and the
upstream watch §5: (a) a CarPlay dongle in front of the unit for wireless/modern
features (`catplay` README claims NAC W4 compatibility — unverified); (b) a
phone-side harness in the emulator (`orangecar`, `carplay-rs --simulate-iphone`)
to test USB/iAP2/NCM/AirPlay and measure latency without Apple keys; (c)
widescreen/wireless only if firmware RE shows a separable renderer; (d)
efficiency in our own emulator/host code. CarPlay Ultra is out of scope
(wireless-only automaker programme; no public real-phone implementation).

## §4 — Definition of done for the cloud block

- At least two P0/P1/P2 tasks moved forward with committed evidence/specs, and
  host checks passing.
- Board (`STATUS`) and any RE spec updated; runtime-pending items clearly
  labelled for the local agent.
- No fabricated results, no firmware writes, no force-push, no leaked secrets,
  no reused MFi/dongle identities.

## §5 — Model choice note for the owner

This handover is model-agnostic; the same prompt works on Mistral Large 4 or a
GLM 5.3-class model. The work is long-horizon tool-use + careful evidence
discipline rather than one-shot coding, so prioritise reliable tool calling,
long-context document reading and no-fabrication behaviour over benchmark
scores. See the owner-facing recommendation in the chat message that accompanied
this file.
