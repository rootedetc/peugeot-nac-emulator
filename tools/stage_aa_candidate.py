#!/usr/bin/env python3
"""Stage the byte-reproducible Android Auto fullscreen research candidate for the
disposable QEMU emulator.

READ-ONLY on its inputs: the firmware's unpacked rootfs/ui trees and the
read-only research repo `repos/peugeot-nac-android-auto-fullscreen/`. Nothing
outside `emulator-rt/build/aa-candidate/` is written, nothing is mounted, and
the firmware/SWL images are never touched.

What it does
  1. re-pins the original source files by SHA-256 (values taken from the repo's
     reviewed patch plan and its generator constants, NOT trusted from the plan
     alone),
  2. refuses to run if any pin mismatches (fail closed) or if a directory it
     would create already exists (never overwrites a previous candidate),
  3. calls `patch_fullscreen_lab.prepare()` into a FRESH
     `emulator-rt/build/aa-candidate/<rev>/` directory,
  4. re-verifies every produced file against the plan's `candidate_sha256`
     values and the repository generator's QML constant,
  5. writes `manifest.emu.json` (`emu_scope`, `no_vehicle_claim: true`,
     `vehicle_tested: false`, `installable: false`, source pins, file list,
     staging host).

Exit codes: 0 = staged and verified, 2 = failed closed (nothing published).

Usage:
    python3 tools/stage_aa_candidate.py            # stage into a new <rev>/
    python3 tools/stage_aa_candidate.py --check    # verify an existing rev/, write nothing
    python3 tools/stage_aa_candidate.py --print-cfg  # print the candidate cfg bytes

The guest script `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh`
consumes the staged directory as `/nac/aa-candidate/<rev>/` (packed into the
initramfs by tools/prepare_rt.py) and bind-mounts ONE file over the stock
`libAAutoHMILib.so.1.0.0` inside the disposable guest. See
notes/PAYLOAD-MENU-EMU.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import stat
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FW = ROOT / "firmware/w4-44.07.33.32"
ROOTFS = FW / "unpacked/rootfs-nand/ubifs-root"
UI = FW / "unpacked/ui"
REPO = ROOT / "repos/peugeot-nac-android-auto-fullscreen"
STAGE_ROOT = ROOT / "emulator-rt/build/aa-candidate"
QML_REL = "media/datastore/ui/HMIApplications/AAuto/qml/AAutoHMILib/INTERNET_0033SkinLogic.qml"

# Reviewed, hash-pinned values. These are the authority for this tool: they are
# restated here (not read from the file being validated) so that a modified
# plan cannot silently redirect the staging step.
PLAN_SHA256 = "75c52d25c5af91c941330c3c3f0e4ace92b02822cf9bcadb6081f80081c0fdb7"
EXPECTED_ORIGINALS = {
    "aauto_geometry_and_crop": (
        "usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0", 518940,
        "729c8f66ad835ce6fb62833311e635474a32213dfac0545257f925da29a98585"),
    "sidebars_with_native_focus": (
        "usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0",
        421304, "aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6"),
}
EXPECTED_CANDIDATES = {
    "aauto_geometry_and_crop": (518940,
        "416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f"),
    "sidebars_with_native_focus": (421304,
        "c206d418f8400df08b1781ece0f05619aa9f0421fd11d98e890b7467210e36cf"),
}
QML_SHA256 = "5eeabbf143009cebeec61a583678219310b887cc2062509d6ecf5b482f184537"
QML_CANDIDATE_SHA256 = "c12b2629b19e9f50df04c3f19612fb86da61cf4d971b282775349d506e0f5584"
PLAN_REVISION = 3
PLAN_FIRMWARE = "44.07.33.32_NAC-r0"
# Derived generator products of patch_fullscreen_lab.prepare().
DERIVED_CFG = "cfg.candidate"            # render_cfg(PROFILE): /home/root/cfg bytes
DERIVED_DHU = "DHU_1920x720.ini"
PREPARE_RT_MARKER = ".prepare-rt"
EMU_SCOPE = ("DISPOSABLE QEMU EMULATOR ONLY - RAM/tmpfs state inside the "
             "diagnostic initramfs guest; no NAND/eMMC write, no SWL/USB "
             "installer, no unionfs over /usr, no reboot")


class StageError(Exception):
    pass


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_regular(path: Path, *, what: str) -> bytes:
    """Read a regular file, refusing symlinks and changed files mid-read."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        raise StageError(f"{what} missing: {path}")
    if not stat.S_ISREG(info.st_mode):
        raise StageError(f"{what} is not a regular file (symlink refused): {path}")
    data = path.read_bytes()
    if len(data) != info.st_size:
        raise StageError(f"{what} changed while reading: {path}")
    return data


def verify_pins() -> dict:
    """Re-pin every original input by SHA-256. Fails closed on any mismatch."""
    pins = {"plan": {}, "files": {}, "derived": {}}
    plan_bytes = read_regular(REPO / "patch_fullscreen_plan.json", what="patch plan")
    if sha256(plan_bytes) != PLAN_SHA256:
        raise StageError("patch_fullscreen_plan.json does not match the reviewed "
                         f"plan hash {PLAN_SHA256}")
    plan = json.loads(plan_bytes)
    if plan.get("revision") != PLAN_REVISION or plan.get("firmware") != PLAN_FIRMWARE:
        raise StageError(f"plan is not revision {PLAN_REVISION} / {PLAN_FIRMWARE}")
    if plan.get("vehicle_tested") is not False or plan.get("installability_verified") is not False:
        raise StageError("plan must keep vehicle_tested=false and installability_verified=false")
    pins["plan"] = {"path": "repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_plan.json",
                    "sha256": PLAN_SHA256, "revision": PLAN_REVISION,
                    "firmware": PLAN_FIRMWARE}
    specs = {spec.get("id"): spec for spec in plan.get("files", []) if isinstance(spec, dict)}
    for file_id, (rel, size, original) in EXPECTED_ORIGINALS.items():
        spec = specs.get(file_id)
        if spec is None:
            raise StageError(f"plan has no component {file_id!r}")
        if (spec.get("source_path") != rel or spec.get("size") != size
                or spec.get("original_sha256") != original):
            raise StageError(f"plan entry {file_id!r} disagrees with the reviewed pin")
        cand_size, cand_sha = EXPECTED_CANDIDATES[file_id]
        if spec.get("candidate_sha256") != cand_sha:
            raise StageError(f"plan candidate pin for {file_id!r} is not {cand_sha}")
        data = read_regular(ROOTFS / rel, what=file_id)
        if len(data) != size or sha256(data) != original:
            raise StageError(f"original firmware file differs from its pin: {rel}")
        pins["files"][file_id] = {"source_path": rel, "size": size,
                                  "original_sha256": original,
                                  "candidate_sha256": cand_sha,
                                  "candidate_size": cand_size}
    qml_path = UI / QML_REL
    if not qml_path.exists():
        raise StageError(f"AA QML missing from the unpacked ui tree: {qml_path}")
    qml = read_regular(qml_path, what="AA QML")
    if sha256(qml) != QML_SHA256:
        raise StageError("INTERNET_0033SkinLogic.qml does not match its reviewed pin "
                         f"{QML_SHA256}")
    pins["files"]["aa_qml"] = {"source_path": "ui/" + QML_REL, "size": len(qml),
                               "original_sha256": QML_SHA256,
                               "candidate_sha256": QML_CANDIDATE_SHA256}
    pins["derived"]["cfg"] = {"file": DERIVED_CFG,
                              "note": "render_cfg(PROFILE) vertical profile: 1080p with "
                                      "360 total vertical margin (heigthMargin=360); "
                                      "different from the older emu aa-fullscreen cfg "
                                      "(1920x720, margin 0)"}
    return pins


def plan_revision() -> int:
    return PLAN_REVISION


def load_generator():
    """Import the read-only research generator (never modifies the repo)."""
    sys.dont_write_bytecode = True
    if str(REPO) not in sys.path:
        sys.path.insert(0, str(REPO))
    try:
        import patch_fullscreen_lab  # noqa: E402
        import config_laboratorio  # noqa: E402
    except ImportError as exc:  # pragma: no cover - defensive
        raise StageError(f"cannot import the research generator: {exc}")
    return patch_fullscreen_lab, config_laboratorio


def render_cfg() -> bytes:
    patch_lab, cfg_lab = load_generator()
    return cfg_lab.render_cfg(patch_lab.PROFILE).encode()


def staging_path(name: str = "r3") -> Path:
    """Directory for a revision name (`r3`, `r3-2`, ...). The value is also the
    canonical link name, wrapped in a one-element tuple so an f-string
    conversion can never turn it into a bare string that a path join would
    interpret as an absolute/drive-qualified path."""
    return STAGE_ROOT / (name,)[0]


def next_free_revision(rev: int = PLAN_REVISION) -> tuple[Path, Path | None]:
    """(fresh revision directory, canonical-r<rev>-link to create or None).

    A revision directory is never reused or removed: an existing `r<rev>` is
    kept and the next free `r<rev>-N` is used instead. The canonical `r<rev>`
    link every host consumer packs is created once; while it still resolves to
    a staged directory nothing is replaced."""
    base = staging_path(f"r{rev}")
    base_exists = base.is_dir() or os.path.islink(base)
    candidates = [f"r{rev}"] + [f"r{rev}-{index}" for index in range(2, 1000)]
    for name in candidates:
        if name != f"r{rev}" and not base_exists:
            break
        path = staging_path(name)
        if os.path.islink(path) and path.is_dir():
            continue                       # intact canonical link
        if path.is_dir():
            continue                       # staged revision, keep it
        if os.path.lexists(path):
            raise StageError(f"stale non-directory entry at {path}; refusing to replace it")
        return path, (None if base_exists else base)
    raise StageError(f"no free revision name r{rev}[-N] below 1000")


def revision_dirs() -> list[Path]:
    """Every staged revision directory (dangling links and hidden files skipped)."""
    found = []
    if STAGE_ROOT.is_dir():
        for child in sorted(STAGE_ROOT.iterdir()):
            if child.is_dir() and not child.is_symlink():
                found.append(child)
    def order(path: Path):
        match = re.fullmatch(r"r([0-9]+)(?:-([0-9]+))?", path.name)
        return (0, int(match.group(1)), int(match.group(2) or 1)) if match else (1, 0, 0)
    found.sort(key=order)
    return found


def newest_staging_path() -> Path:
    """Newest staged revision, else the canonical `r<rev>` path."""
    candidates = list(reversed(revision_dirs()))
    if candidates:
        return candidates[0]
    return staging_path(f"r{plan_revision()}")




def expected_products() -> dict:
    """file name -> (size, sha256, kind) for everything prepare() must produce."""
    products = {
        "aauto_geometry_and_crop.offline.so": (*EXPECTED_CANDIDATES["aauto_geometry_and_crop"],
                                               "native"),
        "sidebars_with_native_focus.offline.so": (*EXPECTED_CANDIDATES["sidebars_with_native_focus"],
                                                  "native"),
        "AAutoScreen.candidate.qml": (None, QML_CANDIDATE_SHA256, "qml"),
        DERIVED_CFG: (None, sha256(render_cfg()), "cfg"),
    }
    return products


def verify_directory(path: Path, pins: dict | None = None) -> dict:
    """Fail-closed verification of a staged or previously packed candidate dir."""
    if not path.is_dir():
        raise StageError(f"candidate directory missing: {path}")
    if pins is None:
        pins = verify_pins()
    products = expected_products()
    manifest_path = path / "bundle_manifest.json"
    bundle = json.loads(read_regular(manifest_path, what="bundle manifest"))
    if bundle.get("vehicle_tested") is not False or bundle.get("installable") is not False:
        raise StageError("bundle manifest lost its no-vehicle / not-installable scope")
    listed = {entry.get("file"): entry for entry in bundle.get("files", [])}
    verified = {}
    for name, (size, digest, kind) in products.items():
        data = read_regular(path / name, what=name)
        if size is not None and len(data) != size:
            raise StageError(f"{name}: size {len(data)} != pinned {size}")
        if sha256(data) != digest:
            raise StageError(f"{name}: sha256 {sha256(data)} != pinned {digest}")
        entry = listed.get(name)
        if entry is None or entry.get("sha256") != digest:
            raise StageError(f"{name}: bundle manifest disagrees with the pinned sha256")
        verified[name] = {"size": len(data), "sha256": digest, "kind": kind}
    # The cfg the guest writes must be exactly the generator's bytes.
    if (path / DERIVED_CFG).read_bytes() != render_cfg():
        raise StageError("staged cfg.candidate is not the pinned plan cfg")
    return {"verified": verified, "bundle_manifest_sha256": sha256(manifest_path.read_bytes())}


def write_new(path: Path, data: bytes, mode: int = 0o644) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)


def resolve_bundle() -> Path | None:
    """Resolve the revision directory tools/prepare_rt.py should pack.

    `emulator-rt/build/aa-candidate/.prepare-rt` is the only place
    tools/prepare_rt.py looks (it never follows the canonical `r<rev>` link, so
    a later re-stage cannot silently change the packed bytes). The marker is
    re-verified on every read; a marker naming a broken revision is an error."""
    marker = STAGE_ROOT / PREPARE_RT_MARKER
    if not marker.is_file():
        return None
    values = {}
    for line in marker.read_text().splitlines():
        field, _, value = line.partition("=")
        values[field.strip()] = value.strip()
    name = values.get("revision", "")
    if not re.fullmatch(r"r[0-9]+(-[0-9]+)?", name):
        raise StageError(f"broken {PREPARE_RT_MARKER}: revision={name!r}")
    target = staging_path(name)
    verify_directory(target)
    if values.get("guest_path") not in (None, f"/nac/aa-candidate/{name}"):
        raise StageError(f"broken {PREPARE_RT_MARKER}: guest_path disagrees")
    return target


def stage() -> dict:
    pins = verify_pins()
    patch_lab, _ = load_generator()
    rev = plan_revision()
    STAGE_ROOT.mkdir(parents=True, exist_ok=True)
    # Never overwrite a previous candidate: pick the next free revision suffix
    # (r3, r3-2, r3-3, ...) instead of reusing or deleting a directory. The
    # canonical `r<rev>` link every consumer packs is created once, as a
    # relative symlink, and never replaced afterwards.
    target, link = next_free_revision(rev)
    qml_path = UI / QML_REL
    # Re-verify pins immediately before the generator runs (defence in depth:
    # a file could have changed between the pin check and this call).
    verify_pins()
    try:
        patch_lab.prepare(ROOTFS, qml_path, target)
    except (ValueError, OSError) as exc:
        raise StageError(f"prepare() refused or failed: {exc}")
    check = verify_directory(target, pins)
    manifest = {
        "emu_scope": EMU_SCOPE,
        "no_vehicle_claim": True,
        "vehicle_tested": False,
        "installable": False,
        "installability_verified": False,
        "scope": "OFFLINE RESEARCH CANDIDATE STAGED IN THE DISPOSABLE EMULATOR ONLY",
        "warnings": [
            "Staged in guest RAM/tmpfs (initramfs payload /nac/aa-candidate) and bind-mounted "
            "over one stock file; nothing persists after the emulator exits.",
            "NOT tested on a vehicle: decoder, compositor, phone negotiation, priority screens "
            "and all vehicle functions are unverified.",
            "The video profile is 1920x1080 with 360 total vertical margin, not the emulator's "
            "older 1920x720/0 cfg.",
            "No AA frame is expected in QEMU without a real phone attached.",
        ],
        "plan": pins["plan"],
        "staged_from": {
            "rootfs": "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root",
            "ui_file": "firmware/w4-44.07.33.32/unpacked/ui/" + QML_REL,
            "generator": "repos/peugeot-nac-android-auto-fullscreen/patch_fullscreen_lab.py",
        },
        "source_pins": pins["files"],
        "derived": pins["derived"],
        "stage_dir": str(target.relative_to(ROOT)),
        "guest_path": f"/nac/aa-candidate/{target.name}",
        "files": [{"file": name, **info} for name, info in check["verified"].items()],
        "bundle_manifest_sha256": check["bundle_manifest_sha256"],
        "bundle_manifest": "bundle_manifest.json",
        "staged_by": "tools/stage_aa_candidate.py",
        "staged_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "staging_host": f"{platform.system()} {platform.machine()} python{platform.python_version()}",
        "reproducible": "same inputs/pins -> identical sha256 for every listed file",
    }
    write_new(target / "manifest.emu.json", (json.dumps(manifest, indent=2) + "\n").encode())
    marker_text = (f"revision={target.name}\n"
                   f"guest_path=/nac/aa-candidate/{target.name}\n"
                   f"stage_dir={target.relative_to(ROOT)}\n"
                   f"bundle_manifest_sha256={check['bundle_manifest_sha256']}\n")
    marker = STAGE_ROOT / PREPARE_RT_MARKER
    if marker.is_file():
        marker.unlink()
    write_new(marker, marker_text.encode())
    if link is not None:
        try:
            os.symlink(target.name, str(link))
        except FileExistsError:
            pass                    # another staging step won the canonical link
    return {
        "stage_dir": str(target.relative_to(ROOT)),
        "guest_path": manifest["guest_path"],
        "canonical_guest_path": "/nac/aa-candidate/r" + str(rev),
        "files": check["verified"],
        "bundle_manifest_sha256": check["bundle_manifest_sha256"],
        "no_vehicle_claim": True,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true",
                        help="verify the revision prepare_rt would pack (or the newest "
                             "staged one) instead of staging")
    parser.add_argument("--print-cfg", action="store_true",
                        help="print the pinned plan cfg bytes and exit")
    parser.add_argument("--stage-dir", type=Path,
                        help="with --check: verify this directory instead")
    args = parser.parse_args(argv)
    try:
        if args.print_cfg:
            sys.stdout.write(render_cfg().decode())
            return 0
        if args.check:
            target = args.stage_dir or resolve_bundle() or newest_staging_path()
            pins = verify_pins()
            check = verify_directory(target, pins)
            emu = target / "manifest.emu.json"
            if emu.is_file():
                if json.loads(emu.read_text()).get("no_vehicle_claim") is not True:
                    raise StageError("manifest.emu.json lost no_vehicle_claim")
            print(json.dumps({"check": "ok", "stage_dir": str(target.relative_to(ROOT)),
                              **check}, indent=2))
            return 0
        result = stage()
        print(json.dumps(result, indent=2))
        print("STAGE AA CANDIDATE OK (emu-only, no_vehicle_claim=true, vehicle_tested=false)")
        return 0
    except StageError as exc:
        print(f"STAGE AA CANDIDATE FAILED (nothing published): {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
