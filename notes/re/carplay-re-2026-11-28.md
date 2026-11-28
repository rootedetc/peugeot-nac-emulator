# CarPlay stack RE — shipped-tree static pass (2026-11-28)

**Branch:** `zeron/falcon-carplay-re` · **Scope:** static RE of the shipped
CarPlay stack in `firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`
(read-only). No QEMU, no firmware edits, `vehicle_tested=false`,
`installable=false`. Work in progress — this note is filled in incrementally;
each commit is self-consistent with what is written at that point.

**Prior work consulted (not re-derived):**
`notes/CARPLAY-FEASIBILITY-2026-11-27.md` (§1 findings, §2 verdicts),
`notes/re/carplay-service-provider.md` (D-Bus owner hunt, 2026-11-28 lane),
`notes/carplay-research-2026-11-28.md` (public-projects scan; present on the
parent branch as commit `415a892`, not in this worktree's working tree).

## Artifact table (verified this session)

All paths relative to
`firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/`. All are ELF
32-bit LSB ARM EABI5, dynamically linked, **stripped** (verified with
`file`). Sizes and SHA-256 computed fresh from the unpacked tree.

| artifact | size (B) | SHA-256 | ELF type |
|---|---|---|---|
| `usr/share/ovip/CarPlayApplication/CarPlayApplication` | 183,012 | `22e7f9f75b8d8bfd40d20ce06943e6f7c21c7fb2e406ee396605a131f27474d0` | ELF 32-bit ARM executable (PIE? see §1), stripped |
| `usr/lib/ovip/Conn/libCarPlayAL.so.1.0.0` | 1,374,068 | `d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377` | ELF 32-bit ARM shared object, stripped |
| `usr/lib/libcarplayapi.so.1.0.0` | 31,216 | `43aa73795bf03755079f282d480c8ccfee6d9749148308c1e67f5e02520c5a5b` (differs from 2026-11-27 note's `…48300c…` in one byte of the digest string — flagged in §1) | ELF 32-bit ARM shared object, stripped |
| `usr/lib/ovip/AppFwk/Domains/libCarPlayQtService.so` | 97,444 | `a323e24b5acc316739b356d759afb5e1dee0be632633b1437e2731c1dd3a26a6` | ELF 32-bit ARM shared object, stripped |
| `usr/lib/ovip/AppFwk/Domains/libCarPlayDBusSvcAdaptorPlugin.so` | 52,116 | `f4d4c827c10e881ef5470afce5177e5f553dc9a653a2da5a10eee2e6f5e68bef` | ELF 32-bit ARM shared object, stripped |
| `usr/lib/ovip/AppFwk/Domains/libCarPlayAppFwkService.so` | 455,368 | `e7e46e0bbcca0e2849e490c009cb03149baadb11cb0e63a258f1b23ccd0b1d2a` | ELF 32-bit ARM shared object, stripped |
| `usr/lib/libiap.so` | 110,312 | `333193f1fa1546dc524bebdb438c00e7abc5d73a444283244c28907fc2bfcf2a` | ELF 32-bit ARM shared object, stripped |
| `usr/share/ovip/CarPlayHMILib/libCarPlayHMILib.so.1.0.0` | 546,588 | `6841e16cdba3536285cbc9f2ebaaed29dffe1567aa2b7b9b72217464b6288245` | ELF 32-bit ARM shared object, stripped |
| `usr/lib/cinemo/libNmeCarPlay.so` | 1,039,160 | `35d2cef724429e68bb7bc296d06d718cbb8ef5ae6d89039ea1ade21f34f65dd7` | ELF 32-bit ARM shared object, stripped |
| `usr/bin/carplay_ncm.sh` | 760 | `3ef4fa60fca8bf9df70e7f1d0e3b007c8902963cedf6d17e3fc4ad71d2c29cf0` | POSIX shell script |
| `etc/modprobe.d/carplay_ncm.conf` | 595 | `0d91eb4b0f3299a079e17a1846ca2b0d53fe76eb53f761b1a47938fe18705479` | modprobe config |

Symlinked variants (same inode/content): `libCarPlayAL.so{,.1,.1.0}`,
`libcarplayapi.so{,.1,.1.0}`, `libCarPlayHMILib.so{,.1,.1.0}`.

Support/config files (text, hashed):

| file | role |
|---|---|
| `usr/share/dbus-1/system-services/com.ovip.carplay.CarPlayQtService.service` | D-Bus activation stub → `SystemdService=ovip-sys-conn-carplayapplication.service`, `Exec=/bin/false` (placeholder) |
| `usr/share/ovip/AppFwk/Conn/CarPlayQtService.xml` | Qt Mobility SFW descriptor: bus name/object path/interface 1.1 |
| `usr/share/ovip/AppFwk/Conn/CarPlayService.xml` | SFW descriptor for the Conn-side service (contents: §2) |
| `usr/share/ovip/AppFwk/InstalledApplications/CarPlayApplication.xml` | AppFwk application registration (contents: §2) |
| `etc/systemd/system/ovip-sys-conn-carplayapplication.service` | systemd unit (contents: §2) |
| `etc/systemd/system/ovip-sys-conn-carplayapplication.service.d/restrict.conf` | hardening drop-in |
| `etc/systemd/system/unfocussed.target.wants/ovip-sys-conn-carplayapplication.service` | WantedBy=unfocussed.target |
| `etc/dbus-1/system.d.closed/com.ovip.carplay.CarPlayQtService.conf` | D-Bus policy |
| `etc/systemd/system/cgroups/config/{audio,udev-boost,sk-boost,Z0-boost}-carplay*` | cgroup boost profiles (4) |
| `usr/share/ovip/CarPlayApplication/CarPlayApplication` QML plugins | `usr/lib/qt5/qml/CarPlayApi/`, `CarPlayApiTest/` (declarative plugins) |

## Findings plan (to fill)

- §1 Artifact table — done above (hashes verified fresh; one digest-string
  discrepancy vs the 2026-11-27 note flagged at `libcarplayapi.so.1.0.0`).
- §2 D-Bus & service topology — fill from `carplay-service-provider.md` +
  fresh checks (unit ExecStart, CarPlayService.xml, app XML, policy conf).
- §3 Transport/auth — g_ffs/NCM, iAP2/MFi strings, wireless bootstrap
  presence/absence; pin strings + offsets.
- §4 Screen types — 7SD/7HD selection machinery; where a patch would sit.
- §5 Verdict — phone-side harness / U2W dongle feasibility; patch surface.
- §6 Unknowns + minimal runtime experiments.

Evidence IDs / Ghidra addresses are cited inline as they are produced.
