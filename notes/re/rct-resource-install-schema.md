# RCT resource-installation schema (pers_admin) — T-RE-1 spec

**Session:** vibe-cloud 2026-11-27 · **Scope:** the JSON resource-installation
format consumed by the shipped Persistence Administrator, recovered from the
shipped firmware files + `persadmin_tool`/`pers_admin_svc`/decomp evidence.
All findings static; installation itself is a runtime step (pending).

## 1. Where the format lives

- `/usr/bin/persadmin_tool` (24 264 B, SHA-256
  `9eb5b199e776000605aa0bee4af22ebf7d6f2b1432c8b78f2f0de9047b7fe1bb`),
  v3.1.2.0 (help text, "modified by IIE 20140331"). `-c install -p <tar.gz>`
  calls `persAdminResourceConfigAdd(<path>)`.
- Shipped installation documents:
  `/usr/share/ovip/Si/configurableDefaultData-factory-settings-nac-eu-{hd,sd}.json_{NAND-eMMC,eMMC-only}`
  (137/136 resources per variant). SHA-256s:
  - hd NAND-eMMC `8bea07633506e16e6104f407ba2bcf88d53b1fc0ba92a40ccff5e14f6c0cafef`
  - hd eMMC-only `1b79a583f86182b96160e1c35eb7ac8b116885c85fb6f9776ab25ba8f99e43f2`
  - sd NAND-eMMC `40c0a39ee14ec4f6119c3fa24782ff65f9acc1314c4593f1f025ae8c0ea1827e`
  - sd eMMC-only `f628db8dad17ac60cfff59f38c8d7ec3216c36a70c178577911cd08aa5584b3b`
- Parsing code: `decomp/persadmin-all.c` (`pas_conf_configureDataForApplications`
  and the `pas_resDef_installationFolder*` family; DLT context strings name
  every sub-path). `pers_admin_svc` serves the same via D-Bus.

## 2. Document schema (validated against all 4 shipped files)

```json
{
  "config_appl": "<application unit name, or \"shared\">",
  "version": "<string, e.g. \"0.1.0\">",
  "resources": {
    "<ResourceID>": { "size": "<decimal byte count as string>",
                     "data":  "<hex payload, 2*size chars>" }
  }
}
```

Observations from the shipped set (all 4 variants):
- top-level keys are exactly `config_appl`, `version`, `resources`
  (shipped values: `shared`, `0.1.0`);
- every resource object has exactly `size` + `data`;
- sizes are small (125×1B, 11×2B, 1×16B in the SD eMMC-only variant) and
  hold boolean/flag-style `01` guest scripts — the factory "configurable default"
  set (dealer settings), consistent with `persadmin_tool -rt ConfigDefault`;
- `ResourceID` naming follows the `ERG_*` convention also seen in
  `libsecuUtils.so` (`ERG_OIP_SECURITY_CRYPTOKEY`,
  `ERG_OVIP_SECURE_DATE_AND_TIME`).

Context taxonomy from the decompiled installer (`pas_resDef_*` + tool help):
data scopes are **application / user(1..4) / seat(1..4) / public /
shared_group_* / shared_public**, and the installer walks an installation
**tar.gz** whose entries are these JSON documents (the tool's own example
tar is `OVIP_PSA_ALL_ResourceInstallation_<date>.tar.gz`). The exact
in-tar directory layout (per-app folders vs flat `<app>.json`) is the one
part not fully recovered statically — runtime step 2 below resolves it by
inspecting a real install's DLT trace (`pas_resDef_installationFolder*`
log contexts).

## 3. Tooling (committed)

- `tools/resource_install_fixture.py` — build (JSON + optional `<app>.json`
  tar.gz wrapper) and validate; `validate` checks top keys, value keys,
  hex, and `size == len(data)/2`.
- `tests/test_resource_install_fixture.py` — builder/validator conformance
  (incl. negative cases) + an optional check that validates all 4 shipped
  documents when the rootfs image is staged (skipped otherwise; observed
  green offline in this session with the image present).

## 4. Runtime verification steps (pending, local agent)

1. Boot the stock lane; `persadmin_tool -h` on the guest console to confirm
   the command set as shipped (help text above is from the static binary).
2. Build a minimal fixture: `python3 tools/resource_install_fixture.py build
   --app <unit> --resource ERG_EXAMPLE_DEMO=01 --out /tmp/f.json --tar
   /tmp/f.tar.gz`, transfer into the guest (existing sidecar channel), run
   `persadmin_tool -c install -p /tmp/f.tar.gz`, and observe the DLT
   `pas_conf_*`/`pas_resDef_*` trace + the resulting RCT row (the
   `NAC_RT_STAT_SPY` path already captures PCL's DB writes).
3. Record the in-tar layout from the trace, then update §2 of this note.

Safety: guest-side only, snapshot=on, no shipped bytes modified; the fixture
only creates new resource keys (our own), never rewrites existing ones.
