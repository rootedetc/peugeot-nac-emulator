#!/usr/bin/env python3
"""Build the real-time emulation payload:
- extract the 58 pinned jessie debs into emulator-rt/guest/mesa (Mesa softpipe + Xvfb)
- copy decrypted assets + guest scripts
- cross-compile libNacStreamBridge.so with zig against the firmware's glibc 2.18 ABI
- pack emulator-rt/images/rt.cpio.gz = earlyaudio initramfs + /nac overlay
"""
import fcntl
import io, json, os, re, shutil, stat, subprocess, sys, tarfile, hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EMU = ROOT / "emulator-rt"
REPO = ROOT / "repos/psa_NAC-emulator"
FW = ROOT / "firmware/w4-44.07.33.32"
DEBS = EMU / "debs"
GUEST = EMU / "guest"
IMG = EMU / "images"
ZIG = ROOT / "tools/zig/zig"

# Guest libs packed from the committed prebuilt tree (emulator-rt/guest/) that
# have a source build script in emulator-rt/guest-src/. prepare_rt used to pack
# them as-is, so any source knob added after the last manual build was silently
# inert in the image: climate-c 2026-12-09 proved NAC_MOCK_VEHICLE_SENSOR_RENAME
# inert because the packed libNacMockVehicle.so (81a6a32a...) predated the
# source implementation at nac_mock_vehicle.c:1794.
# (packed path under emulator-rt/guest, build script, source, marker, always)
GUEST_LIB_BUILDS = (
    # always: the run knobs of this lib are the experiment; never ship a
    # manual leftover (same treatment as libNacProfileMock.so).
    ("libNacMockVehicle.so", "build_mock_vehicle.sh", "nac_mock_vehicle.c",
     "NAC_MOCK_VEHICLE_SENSOR_RENAME", True),
    # rebuild-if-stale: only touch these when the packed .so lost a marker.
    ("libNacRadioMock.so", "build_nac_radio_mock.sh", "nac_radio_mock.c",
     "NAC_MOCK_RADIO_TRACE", False),
    ("libNacStatuslineForce.so", "build_statusline_force.sh",
     "nac_statusline_force.c", "NAC_STATUSLINE_FORCE_SECS", False),
    # no string literal in the source: the interposer symbol is the marker.
    ("libNacStrlenGuard.so", "build_strlen_guard.sh", "nac_strlen_guard.c",
     "strlen", False),
    ("services.d/libNacShmShow.so", "build_nac_shm_show.sh", "nac_shm_show.c",
     "NAC_SHMSHOW_NAME", False),
)

def data_archive(package: bytes):
    if not package.startswith(b'!<arch>\n'):
        raise ValueError('Invalid Debian ar archive')
    pos = 8
    while pos + 60 <= len(package):
        header = package[pos:pos + 60]
        size = int(header[48:58])
        if header[58:60] != b'`\n' or size < 0:
            raise ValueError('Invalid ar member header')
        name = header[:16].decode().strip().rstrip('/')
        if pos + 60 + size > len(package):
            raise ValueError('Truncated ar member')
        if name.startswith('data.tar'):
            return tarfile.open(fileobj=io.BytesIO(package[pos + 60:pos + 60 + size]))
        pos += 60 + size + (size % 2)
    raise ValueError('No data archive')

def extract_debs():
    mesa = GUEST / "mesa"
    if mesa.exists():
        shutil.rmtree(mesa)
    # The pinned package list is vendored in emulator-rt/debs so a checkout
    # without repos/ can still build (repos/psa_NAC-emulator is the upstream
    # source of this file).
    packages_file = REPO / "tools/render-packages.json"
    if not packages_file.is_file():
        packages_file = DEBS / "render-packages.json"
    packages = json.loads(packages_file.read_text())
    entries = {}
    for package in packages:
        file = DEBS / Path(package["Filename"]).name
        with data_archive(file.read_bytes()) as archive:
            for member in archive:
                name = member.name.removeprefix('./')
                if name.startswith('/') or '..' in name.split('/'):
                    raise ValueError(f'Unexpected path {name}')
                if member.isfile() and (name in ('usr/bin/Xvfb', 'usr/bin/xkbcomp') or
                                        name.startswith('usr/share/X11/xkb/')):
                    target = mesa / name.removeprefix('usr/')
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.extractfile(member).read())
                if '.so' not in os.path.basename(name):
                    continue
                if member.isfile() or member.islnk():
                    entries[name] = archive.extractfile(member).read()
                elif member.issym():
                    target = member.linkname
                    entries[name] = (target.lstrip('/') if target.startswith('/') else
                                     os.path.normpath(os.path.join(os.path.dirname(name), target)))
    def resolve(name, seen=None):
        seen = set() if seen is None else seen
        if name in seen or name not in entries:
            raise ValueError(f'Unresolved link {name}')
        seen.add(name)
        value = entries[name]
        return value if isinstance(value, bytes) else resolve(value, seen)
    count = 0
    for name in entries:
        filename = os.path.basename(name)
        if filename.endswith('_dri.so') and filename != 'swrast_dri.so':
            continue
        directory = mesa / ('dri' if filename.endswith('_dri.so') else 'lib')
        directory.mkdir(exist_ok=True)
        (directory / filename).write_bytes(resolve(name))
        count += 1
    print(f"mesa: {count} library names")

def build_hello():
    """Tiny ARM executable linked against the firmware libc, for ld.so sanity tests."""
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    src = EMU / "guest-src/hello.c"
    obj = EMU / "build/hello.o"
    obj.parent.mkdir(exist_ok=True)
    libdir = FW / "unpacked/rootfs-nand/ubifs-root/lib"
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-c",
          "-o", str(obj), str(src)]
    subprocess.run(cc, env=env, check=True, capture_output=True)
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "--entry", "_start",
          "--dynamic-linker", "/lib/ld-linux-armhf.so.3", "--image-base", "0x10000",
          "--allow-shlib-undefined",
          "-o", str(GUEST / "hello"), str(obj),
          str(libdir / "libc-2.18.so"), str(libdir / "libdl-2.18.so")]
    subprocess.run(ld, env=env, check=True, capture_output=True)
    print("hello built")

def build_qt_helper(source, executable):
    """Build a Qt helper with the firmware's custom _start, not a modern CRT."""
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    src = EMU / "guest-src" / source
    obj = EMU / "build" / (executable + ".o")
    obj.parent.mkdir(exist_ok=True)
    libdir = FW / "unpacked/rootfs-nand/ubifs-root/lib"
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-c",
          "-I", str(EMU / "guest-src"),
          "-o", str(obj), str(src)]
    subprocess.run(cc, env=env, check=True)
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "--entry", "_start",
          "--dynamic-linker", "/lib/ld-linux-armhf.so.3", "--image-base", "0x10000",
          "--allow-shlib-undefined",
          "-o", str(GUEST / executable), str(obj),
          str(libdir / "libc-2.18.so"), str(libdir / "libdl-2.18.so")]
    subprocess.run(ld, env=env, check=True)
    print(f"{executable} built")

def build_min_test():
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    src = EMU / "guest-src/min_test.c"
    obj = EMU / "build/min_test.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC", "-c",
          "-o", str(obj), str(src)]
    subprocess.run(cc, env=env, check=True, capture_output=True)
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(GUEST / "libMinTest.so"), str(obj)]
    subprocess.run(ld, env=env, check=True, capture_output=True)
    print("libMinTest built")

def build_logger():
    """Console logging backend so OVIP logger output (incl. Qt/QML warnings routed
    through libModuleTracer's qInstallMessageHandler) reaches stderr/console.
    Source is copied from the repo (read-only) into our payload."""
    src_repo = REPO / "guest-src/console_logger.c"
    src = EMU / "guest-src/console_logger.c"
    if src_repo.exists() and (not src.exists() or src.read_bytes() != src_repo.read_bytes()):
        shutil.copy(src_repo, src)
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/logger.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC", "-c",
          "-o", str(obj), str(src)]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("logger compile failed")
    outdir = GUEST / "logger"
    if not os.environ.get("NAC_RT_LOGGER"):
        # default: no console backend — the OEM backend dir stays bind-mounted
        # over by nothing (bind fails harmlessly) and the master starts as before
        if outdir.exists():
            shutil.rmtree(outdir)
        print("logger backend skipped (set NAC_RT_LOGGER=1 to include)")
        return
    outdir.mkdir(exist_ok=True)
    out = outdir / "libConsoleBackend.so"
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("logger link failed")
    print("logger backend built:", out)

def stage_aa_candidate():
    """Copy the *verified* AA fullscreen research candidate into the payload as
    /nac/aa-candidate/<rev>/ (guest RAM/tmpfs only).

    The bytes are read from the revision directory named in
    `emulator-rt/build/aa-candidate/.prepare-rt` — the canonical `r3` link is
    deliberately NOT followed, so a later re-stage cannot silently change what
    gets packed. Each file is re-hashed against the reviewed pins before it is
    copied (fail closed: a mismatch aborts the whole payload build), and the
    guest-visible tree only ever contains the four products plus a scope
    manifest. Nothing is unpacked/executed here; see tools/stage_aa_candidate.py.
    """
    stage_root = EMU / "build/aa-candidate"
    marker = stage_root / ".prepare-rt"
    if not marker.is_file():
        rmtree_if_present(GUEST / "aa-candidate")
        print("aa candidate: not staged (run tools/stage_aa_candidate.py); skipping")
        return
    values = dict(line.partition("=")[::2] for line in marker.read_text().splitlines()
                  if "=" in line)
    name, guest_path = values.get("revision", ""), values.get("guest_path", "")
    if (not re.fullmatch(r"r[0-9]+(-[0-9]+)?", name or "")
            or guest_path != "/nac/aa-candidate/" + name):
        raise SystemExit(f"aa candidate: broken {marker}")
    source = stage_root / name
    if not source.is_dir() or source.is_symlink():
        raise SystemExit(f"aa candidate: staged revision missing: {source}")
    if os.path.realpath(source) == os.path.realpath(GUEST / "aa-candidate" / name):
        raise SystemExit("aa candidate: prepare_rt must not stage in place")
    pins = {
        "aauto_geometry_and_crop.offline.so": (
            518940, "416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f"),
        "sidebars_with_native_focus.offline.so": (
            421304, "c206d418f8400df08b1781ece0f05619aa9f0421fd11d98e890b7467210e36cf"),
        "AAutoScreen.candidate.qml": (
            3237, "c12b2629b19e9f50df04c3f19612fb86da61cf4d971b282775349d506e0f5584"),
    }
    products = [(file, size, digest) for file, (size, digest) in pins.items()]
    products.append(("cfg.candidate", None, None))     # verified against the plan cfg below
    files = {}
    for file, size, digest in products:
        path = source / file
        if not path.is_file() or path.is_symlink():
            raise SystemExit(f"aa candidate: {file} missing from {source}")
        data = path.read_bytes()
        if size is not None and (len(data) != size or hashlib.sha256(data).hexdigest() != digest):
            raise SystemExit(f"aa candidate: {file} does not match its reviewed pin")
        files[file] = data
    cfg = files["cfg.candidate"]
    if (b"screenHeight=1080" not in cfg or b"heigthMargin=360" not in cfg
            or b"readFromFile=true" not in cfg):
        raise SystemExit("aa candidate: cfg.candidate is not the 1080p/360 margin plan profile")
    emu_manifest = json.loads((source / "manifest.emu.json").read_text())
    if (emu_manifest.get("no_vehicle_claim") is not True
            or emu_manifest.get("vehicle_tested") is not False):
        raise SystemExit("aa candidate: manifest.emu.json lost its no-vehicle claim")
    files["bundle_manifest.json"] = (source / "bundle_manifest.json").read_bytes()
    files["manifest.emu.json"] = (source / "manifest.emu.json").read_bytes()
    out = GUEST / "aa-candidate" / name
    rmtree_if_present(GUEST / "aa-candidate")
    out.mkdir(parents=True)
    for file, data in files.items():
        (out / file).write_bytes(data)
    print(f"aa candidate staged: {guest_path} ({len(files)} files, "
          f"no_vehicle_claim=true, cfg=1080p/360-margin)")


def rmtree_if_present(path: Path):
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)


def copy_payload():
    GUEST.mkdir(parents=True, exist_ok=True)
    assets = GUEST / "assets"
    assets.mkdir(exist_ok=True)
    stage_aa_candidate()
    staged = os.environ.get("NAC_RT_ASSETS_STAGED") == "1"
    if staged:
        # Minimal-boot-bundle mode (ASSETS.md / tools/make_boot_bundle.sh):
        # the small runtime tars and the pre-extracted Pixel/Pixel_hd art are
        # already in guest/assets, so the 800 MB universe tars are not needed.
        required = [
            assets / "readwrite-data.tar.gz",
            assets / "ui-app-data-resource.tar.gz",
            assets / "factory-welcome.png",
            assets / "factory-peugeot-welcome.png",
            assets / "pixel-ambiance" / "FOND_Utilitaires.png",
            assets / "pixel-whd" / "FOND_trame_whd.png",
        ]
        missing = [str(path.relative_to(ROOT)) for path in required if not path.exists()]
        if missing:
            raise SystemExit("NAC_RT_ASSETS_STAGED=1 but staged assets are missing: " + ", ".join(missing))
        print("assets: pre-extracted staged set (NAC_RT_ASSETS_STAGED=1)")
    else:
        fw = FW / "extract/SWL/001315031692686757/Firmware/AUTO"
        shutil.copy(fw / "1010110/NAC_B2/OVIP/readwrite-data.tar.gz", assets / "readwrite-data.tar.gz")
        shutil.copy(fw / "Universes/ui-app-data-resource.tar.gz", assets / "ui-app-data-resource.tar.gz")
        # The stock /opt welcome symlink points into a separate universe archive.
        # Copy the exact regular member, not the archive's unrelated trees/links.
        prefix = './media/datastore/ui/HMIResources/Universes/'
        for archive_name, relative, output in (
            ('ui-gm-wvga.tar.gz', 'GM/assets/images/animation/Opel/Welcome_Screen.png', 'factory-welcome.png'),
            ('ui-pixel-wvga.tar.gz', 'Pixel/assets/images/animation/Starting.png', 'factory-peugeot-welcome.png'),
        ):
            welcome = prefix + relative
            with tarfile.open(fw / 'Universes' / archive_name, 'r|gz') as archive:
                for member in archive:
                    if member.name == welcome and member.isfile() and member.size <= 1024 * 1024:
                        image = archive.extractfile(member).read()
                        if not image.startswith(b'\x89PNG\r\n\x1a\n'):
                            raise ValueError(f'Not a PNG: {welcome}')
                        (assets / output).write_bytes(image)
                        break
                else:
                    raise ValueError(f'Missing regular file: {welcome}')
        # Selective Pixel-universe staging for the opt-in carousel diagnostic. The
        # generic HMI asset archive ships no Universes tree at all, so the stock
        # MenuPopup_GeneralMenuLogic tiles and its trameAbiance background have no
        # source. Extract only the members the carousel references, as regular
        # files (tar hardlinks resolved from their common_util target); the
        # original archive is never touched.
        ambiance = GUEST / "assets/pixel-ambiance"
        ambiance.mkdir(exist_ok=True)
        prefix = './media/datastore/ui/HMIResources/Universes/Pixel/assets/images/ambiance_1/'
        keep = {prefix + 'common_util/FOND_Utilitaires.png': 'FOND_Utilitaires.png'}
        for name in ("Media", "Nav", "Climate", "Settings", "Phone", "Apps", "Drive",
                     "androidAuto", "carplay"):
            for variant in ("", "_click"):
                keep[f'{prefix}PP_secondary/COMMON_{name}{variant}.png'] = f'COMMON_{name}{variant}.png'
        found = set()
        with tarfile.open(fw / 'Universes' / 'ui-pixel-wvga.tar.gz', 'r|gz') as archive:
            for member in archive:
                if member.name in keep and member.isfile() and member.size <= 1024 * 1024:
                    (ambiance / keep[member.name]).write_bytes(archive.extractfile(member).read())
                    found.add(member.name)
        missing = set(keep) - found
        if missing:
            raise ValueError(f'Pixel universe members missing: {sorted(missing)}')
        print(f"pixel ambiance staged: {len(found)} files")
        # WHD universe art for the REAL status sidebars (NAC_RT_STATUSBAR_SHOW=1).
        # The HMI's own LWHDScreenUILogicZ5/RWHDScreenUILogicZ5 QML plus the
        # HMI_2121 background request image://ambiance/FOND_trame_whd; the generic
        # asset archive ships no Universes tree, so stage the exact members the
        # WHD frame + sidebars reference from the Pixel_hd universe archive. These
        # are the real stock pixels (not generated art).
        whd = GUEST / "assets/pixel-whd"
        if whd.exists():
            shutil.rmtree(whd)
        (whd / "PICTOS_tactile").mkdir(parents=True)
        whd_keep = {
            'ambiance_1/FOND_trame_whd.png': 'FOND_trame_whd.png',
            'ambiance_1/statusbar_WHD_1_click.png': 'statusbar_WHD_1_click.png',
            'ambiance_1/statusbar_WHD_2_click.png': 'statusbar_WHD_2_click.png',
            'ambiance_1/statusbar_WHD_3_click.png': 'statusbar_WHD_3_click.png',
            'ambiance_1/statusbar_WHD_4_click.png': 'statusbar_WHD_4_click.png',
            'ambiance_1/statusbar_WHD_5_click.png': 'statusbar_WHD_5_click.png',
            'ambiance_1/1305_Snow.png': '1305_Snow.png',
            'ambiance_1/FOND_SLIDER_Z5_CLIMATE.png': 'FOND_SLIDER_Z5_CLIMATE.png',
            'ambiance_1/PICTOS_tactile/0865_OnMap_Tiny.png': '0865_OnMap_Tiny.png',
            'ambiance_1/PICTOS_tactile/0038_Setting_little.png': 'PICTOS_tactile/0038_Setting_little.png',
            'ambiance_1/PICTOS_tactile/0917_Notification_Tiny.png': 'PICTOS_tactile/0917_Notification_Tiny.png',
            'ambiance_1/PICTOS_tactile/0917_Notification_Tiny_WhiteBg_vert.png':
                'PICTOS_tactile/0917_Notification_Tiny_WhiteBg_vert.png',
        }
        whd_prefix = './media/datastore/ui/HMIResources/Universes/Pixel_hd/assets/images/'
        whd_found = set()
        with tarfile.open(fw / 'Universes' / 'ui-pixel-hd.tar.gz', 'r|gz') as archive:
            for member in archive:
                if not member.isfile() or member.size > 4 * 1024 * 1024:
                    continue
                name = member.name
                if not name.startswith(whd_prefix):
                    continue
                relative = name[len(whd_prefix):]
                if relative not in whd_keep:
                    continue
                data = archive.extractfile(member).read()
                if not data.startswith(b'\x89PNG\r\n\x1a\n'):
                    raise ValueError(f'Not a PNG: {name}')
                (whd / whd_keep[relative]).write_bytes(data)
                whd_found.add(relative)
        # Optional (only some universes carry it at this path; the geoloc group
        # stays hidden when its art is absent, which is stock behaviour).
        whd_optional = {'ambiance_1/PICTOS_tactile/0865_OnMap_Tiny.png'}
        whd_missing = set(whd_keep) - whd_found - whd_optional
        if whd_missing:
            raise ValueError(f'Pixel_hd universe members missing: {sorted(whd_missing)}')
        print(f"whd universe art staged: {len(whd_found)} files")
    # Keep locally-owned overrides of the two guest launcher scripts. The
    # reference checkout in repos/psa_NAC-emulator is READ-ONLY source material;
    # this workspace's copies carry necessary emulator changes (D-Bus tracing
    # preload, real sidebar data services). Only seed them when missing, then
    # normalise below, so a rebuild cannot silently revert those changes.
    for name in ("hmi-start.sh", "software-display.sh"):
        dst = GUEST / name
        if not dst.exists():
            shutil.copy(REPO / "guest" / name, dst)
    # qt-probe is a repo-built diagnostic we don't ship; make it optional.
    # The regex collapses any previously grown guard chains, so repeated
    # prepare_rt.py runs are idempotent (the old str.replace appended one
    # "[ -x ] &&" per build).
    p = GUEST / "hmi-start.sh"
    text = p.read_text()
    text = re.sub(
        r'(?:\[ -x /tmp/nac/qt-probe \] && )+/tmp/nac/qt-probe -platform offscreen',
        '[ -x /tmp/nac/qt-probe ] && /tmp/nac/qt-probe -platform offscreen', text)
    # Optional OVIPLogger console-backend bind (NAC_RT_LOGGER=1); the default
    # keeps the OEM backends dir (the bind fails harmlessly).
    text = re.sub(
        r'(?:\[ -n "\$NAC_RT_LOGGER" \] && )+mount --bind /tmp/nac/logger /usr/lib/ovip/OVIPLogger/backends',
        '[ -n "$NAC_RT_LOGGER" ] && mount --bind /tmp/nac/logger /usr/lib/ovip/OVIPLogger/backends', text)
    p.write_text(text)
    shutil.copy(EMU / "guest/enter-guest-rt.sh", GUEST / "enter-guest.sh")
    # rt-start.sh lives next to this payload's guest dir already
    print("payload copied")

def guest_lib_problems(guest=GUEST, entries=GUEST_LIB_BUILDS):
    """Packed guest libs whose source-implemented marker is absent.

    Also reports a marker the source no longer implements: after a rename the
    check would otherwise pass vacuously forever.
    """
    problems = []
    for lib, _script, source, marker, _always in entries:
        src = EMU / "guest-src" / source
        if not src.is_file():
            problems.append((lib, marker, f"source {source} missing"))
            continue
        if marker not in src.read_text(errors="replace"):
            problems.append((lib, marker, f"marker not implemented by {source}"))
            continue
        path = guest / lib
        if not path.is_file():
            problems.append((lib, marker, "packed lib missing"))
        elif marker.encode() not in path.read_bytes():
            problems.append((lib, marker, "packed lib lacks marker"))
    return problems

def check_guest_libs(guest=GUEST, entries=GUEST_LIB_BUILDS):
    """--check: report stale packed guest libs; 0 = fresh, 1 = stale.

    Offline only: reads the packed .so and the source, builds nothing, and
    needs no firmware (so it runs in any worktree).
    """
    problems = guest_lib_problems(guest, entries)
    for lib, marker, reason in problems:
        print(f"GUEST_LIB_STALE {lib}: {reason} (marker {marker})")
    if problems:
        print(f"guest libs: {len(entries)} checked, {len(problems)} stale "
              f"- run prepare_rt (or the lib's build script) before booting")
        return 1
    print(f"guest libs: {len(entries)} checked, all fresh")
    return 0

def build_guest_libs(guest=GUEST, entries=GUEST_LIB_BUILDS, run=None):
    """Rebuild packed guest libs from their build scripts before packing.

    always=True entries are rebuilt on every run (libNacProfileMock.so
    precedent); the rest only when their marker is absent, so a fresh tree
    keeps its exact bytes and behaviour.
    """
    run = subprocess.run if run is None else run
    for lib, script, source, marker, always in entries:
        src = EMU / "guest-src" / source
        if marker not in src.read_text(errors="replace"):
            raise SystemExit(f"guest lib table: {source} does not implement {marker}")
        path = guest / lib
        stale = not path.is_file() or marker.encode() not in path.read_bytes()
        if not (always or stale):
            continue
        r = run(["sh", str(EMU / "guest-src" / script)],
                capture_output=True, text=True)
        if r.returncode != 0:
            print(getattr(r, "stdout", "") or "")
            print(getattr(r, "stderr", "") or "")
            raise SystemExit(f"guest lib build failed: {lib} ({script})")
        if not path.is_file() or marker.encode() not in path.read_bytes():
            raise SystemExit(
                f"guest lib: {script} ran but {lib} still lacks {marker}")
        print(f"guest lib rebuilt ({'always' if always else 'stale'}): {lib}")

def build_bridge():
    # NAC_RT_MINIMAL compiles the in-guest crash reporter out. That variant must
    # NEVER replace the tracked full-build artifact: doing exactly that (02f5fe3)
    # left the committed binary different from a clean rebuild of the same
    # sources and silently removed the crash reporter from every later payload.
    # Minimal builds land in build/ only. Pack a fresh full bridge from there
    # too: the tracked copy can predate the ARM QString return ABI fix.
    #
    # NAC_BRIDGE_DIAG_MENU is the opt-in research build: it compiles the
    # bridge-painted payload menu / WHD shell back in and writes a SEPARATE
    # artifact (libNacStreamBridge.diag.so). The 1:1 artifact never receives
    # that code: without the flag the drawing translation units are #ifdef'd
    # out of the source, and the default output path is never touched by the
    # diag build.
    minimal = bool(os.environ.get("NAC_RT_MINIMAL"))
    diag = bool(os.environ.get("NAC_BRIDGE_DIAG_MENU"))
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    cc_base = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
               "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
               "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
               "-fPIC"]
    ld_base = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
               "--hash-style=both", "--allow-shlib-undefined"]

    def compile_link(obj, out, defines, label):
        cc = list(cc_base) + list(defines) + [
            "-c", "-o", str(obj), str(EMU / "guest-src/nac_stream_bridge.c")]
        r = subprocess.run(cc, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout); print(r.stderr)
            raise SystemExit(f"bridge compile failed ({label})")
        # NOTE: no -z now — lld's BIND_NOW output segfaults eglibc 2.18 ld.so
        # during relocation processing (verified in-guest: -z now => SIGSEGV,
        # lazy => OK)
        ld = list(ld_base) + ["-o", str(out), str(obj)]
        r = subprocess.run(ld, env=env, capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stdout); print(r.stderr)
            raise SystemExit(f"bridge link failed ({label})")
        print(f"bridge built ({label}):", out, out.stat().st_size, "bytes")
        return out

    # The 1:1 artifact (or the minimal diagnostic variant in build/).
    default_out = ((EMU / "build/libNacStreamBridge.minimal.so") if minimal
                   else (GUEST / "libNacStreamBridge.so"))
    default_defines = ["-DNAC_RT_MINIMAL"] if minimal else []
    compile_link(EMU / "build/bridge.o", default_out, default_defines, "default")
    # Keep the stock-lane helper copy in sync automatically: stock_full_boot
    # packs emulator-rt/guest/stock-overlay/helpers/, not the diagnostic tree.
    # Only the full default build may touch either tracked path.
    if not minimal:
        stock_copy = EMU / "guest/stock-overlay/helpers/libNacStreamBridge.so"
        if stock_copy.parent.is_dir():
            shutil.copyfile(default_out, stock_copy)

    if diag:
        diag_build = EMU / "build/libNacStreamBridge.diag.so"
        compile_link(EMU / "build/bridge.diag.o", diag_build,
                     ["-DNAC_BRIDGE_DIAG_MENU"], "diag")
        # The guest payload packs emulator-rt/guest/*; the diag artifact lives
        # beside the default one under a DIFFERENT name and is only selected by
        # an explicit NAC_RT_BRIDGE=diag in the guest lane.
        diag_guest = GUEST / "libNacStreamBridge.diag.so"
        shutil.copyfile(diag_build, diag_guest)
        print("NAC_BRIDGE_DIAG_MENU=1 artifact=" + str(diag_build) +
              " guest=" + str(diag_guest) +
              " note=diag-only-never-the-default-libNacStreamBridge.so")

    if minimal:
        return compile_link(EMU / "build/bridge.payload.o",
                            EMU / "build/libNacStreamBridge.payload.so",
                            [], "full diagnostic payload")
    return default_out


def build_afw_init():
    """Guest preload that runs the stock AFW extension qt_plugin_instance ctors
    inside ApplicationFwkCore so CallerReference et al. get registered with
    QtDBus (notes/RE-CALLERREF.md). -nostdlib .so linked against the guest's
    real libc/libdl; NEVER linked -z now."""
    out = GUEST / "libNacAfwInit.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/afw_init.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_afw_init.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-afw-init compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "lib/libdl.so.2", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-afw-init: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-afw-init link failed")
    print("libNacAfwInit built:", out, out.stat().st_size, "bytes")


def build_regreply():
    """Guest helper that forges the AFW onRegisterApplication delayed reply
    (notes/RE-REGDONE.md): -nostdlib .so linked against the guest's real
    libdbus-1.so.3/libc, preloaded into a sacrificial busybox; the constructor
    watches the system bus for NAC_REGREPLY_SECS and answers matching calls.
    Same ABI pattern as libNacDbusCall.so; NEVER linked -z now."""
    out = GUEST / "libNacRegReply.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/regreply.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_regreply.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-regreply compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "usr/lib/libdbus-1.so.3", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-regreply: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-regreply link failed")
    print("libNacRegReply built:", out, out.stat().st_size, "bytes")


def build_profile_provider():
    """Guest provider for the nav engine's ActiveUserProfileManager dependency.

    T-NAV-4: NavigationApp's shipped IActiveUserProfileManager stub throws
    std::__throw_bad_function_call when it cannot reach a provider, and the
    exception-less engine terminates (rc=134/139).  Data-only UDS provider;
    opt-in via NAC_RT_PROFILE_PROVIDER=1 (services.d/42-nav-profile-provider.sh).
    Contract: emulator-rt/guest-src/nac_profile_provider.h and
    tools/nav_profile_provider.py."""
    script = EMU / "guest-src/build_profile_provider.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-profile-provider build failed")
    print((r.stdout.strip().splitlines() or ["libNacProfileProvider built"])[-1])


def build_profile_mock():
    """Guest helper that owns com.ovip.afw.ProfileManagement and delivers the
    stock notifyClient() user-switch signal to the master's UserSwitchDetection
    plugin (notes/REAL-APPS.md: the real owner is an AFW extension that is not
    running while the debug AEC reply service stands in for ApplicationFwkCore).
    -nostdlib .so linked against the guest's real libdbus-1.so.3/libc."""
    out = GUEST / "libNacProfileMock.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/profile_mock.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_profile_mock.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-profile-mock compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "usr/lib/libdbus-1.so.3", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-profile-mock: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-profile-mock link failed")
    print("libNacProfileMock built:", out, out.stat().st_size, "bytes")


def build_mms_mock():
    """Media content provider stand-in for /usr/bin/mms: owns
    com.contiautomotive.Multimedia on the system bus so the shipped
    MediaAppFrameworkService -> IMediaServices chain answers from the
    stock proxy (see notes/data-providers-2026-11-29.md §A).
    -nostdlib .so linked against the guest's real libdbus-1.so.3/libc."""
    out = GUEST / "libNacMmsMock.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/mms_mock.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_mms_mock.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-mms-mock compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "usr/lib/libdbus-1.so.3", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-mms-mock: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-mms-mock link failed")
    print("libNacMmsMock built:", out, out.stat().st_size, "bytes")


def build_phone_mock():
    """Bluetooth phone-plugin stand-in for /usr/bin/PhonePluginBtWrapper.

    TelephonyService's plugin loader aggregates
    com.contiautomotive.PhonePlugin_BT into its own PhoneDeviceList; the
    shipped wrapper is not started by nac-tile-apps.sh, so the phone app only
    ever sees no-phone. This helper owns the plugin name and answers the
    shipped com.contiautomotive.PhonePlugin.* contract (pinned by
    tools/phone_service_contract.py and notes/re/
    phone-telephony-contract-2026-12-07.md §4). -nostdlib .so linked against
    the guest's real libdbus-1.so.3/libc. Built always (the .so is inert
    unless the launcher starts it via NAC_TILE_PHONE_MODE)."""
    script = EMU / "guest-src/build_phone_mock.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-phone-mock build failed")
    print((r.stdout.strip().splitlines() or ["libNacPhoneMock built"])[-1])


def build_crash():
    """Always-built crash reporter preload (independent of the bridge's
    NAC_RT_MINIMAL build mode): prints the SIGSEGV PC/LR/SP + mapped library."""
    out = GUEST / "libNacCrash.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/crash.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_crash.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-crash compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "lib/libdl.so.2", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-crash: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-crash link failed")
    print("libNacCrash built:", out, out.stat().st_size, "bytes")


def build_crash_fork():
    """Opt-in (NAC_CRASH_FORK=1) fork/clone interposer for the crash reporter:
    names a forked child so a crash report is attributable (B8, 2026-12-01).
    Never a default preload."""
    out = GUEST / "libNacCrashFork.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/crash_fork.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_crash_fork.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-crash-fork compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "lib/libdl.so.2", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-crash-fork: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-crash-fork link failed")
    print("libNacCrashFork built:", out, out.stat().st_size, "bytes")


def build_watchdog_guard():
    """Opt-in (NAC_RT_WATCHDOG_GUARD=1) kill() interposer against cross-process
    DistriDog watchdog kills (UPSTREAM-WATCH 2026-12-12 section 1.2), plus the
    opt-in NAC_RT_TIMEOUT_SCALE integer multiplier for the resolved
    ScreenInformation::setTimeout / DistriDog::start hooks. The .so is inert
    unless the env vars are set; never a default preload. Same -nostdlib
    glibc-2.18 ABI as libNacCrashFork.so; NEVER linked -z now."""
    out = GUEST / "libNacWatchdogGuard.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/watchdog_guard.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_watchdog_guard.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-watchdog-guard compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "lib/libdl.so.2", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-watchdog-guard: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-watchdog-guard link failed")
    print("libNacWatchdogGuard built:", out, out.stat().st_size, "bytes")


def build_dbus_call():
    """Guest helper that can send VARIANT-argument D-Bus methods (dbus-send 1.8
    cannot). Built as a -nostdlib shared object linked against the guest's real
    libdbus-1.so.3/libc and preloaded into busybox (constructor performs the call
    from NAC_DBUS_CALL and exits). Same ABI pattern as libNacStreamBridge.so."""
    out = GUEST / "libNacDbusCall.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/dbus_call.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_dbus_call.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-dbus-call compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "usr/lib/libdbus-1.so.3", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-dbus-call: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-dbus-call link failed")
    print("libNacDbusCall built:", out, out.stat().st_size, "bytes")


def build_home_trace():
    """Opt-in, inert-by-default trace of the stock HOME input-command path in
    the real UIFwkMasterProcess (ClientBroker::sltForceInputNotification ->
    HMIMaster::forceInputNotification -> CommandManager hooks).

    Every original is resolved with dlsym(RTLD_NEXT, ...) and only called when
    non-NULL, so a renamed symbol cannot break the master. Built like the other
    -nostdlib guest preloads (libc + libdl only); the master's stderr carries
    the NAC_HOME_TRACE lines into /tmp/nac-hmi-master.log."""
    out = GUEST / "libNacHomeTrace.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/home_trace.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_home_trace.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-home-trace compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "lib/libc.so.6", rootfs / "lib/libdl.so.2"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-home-trace: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-home-trace link failed")
    print("libNacHomeTrace built:", out, out.stat().st_size, "bytes")


def build_runup_hold():
    """Opt-in HMI timing shim: defer CHMIInternalApplicationMain::
    setRunupComplete by NAC_RT_RUNUP_HOLD_SECS so HMIMaster[+0x1c9] stays 0
    for the launched app's sltAlive (the stock notifyAlive show branch).
    Inert unless NAC_RT_RUNUP_HOLD=1; one helper thread, one original call."""
    out = GUEST / "libNacRunupHold.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/runup_hold.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_runup_hold.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-runup-hold compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "lib/libc.so.6", rootfs / "lib/libpthread.so.0",
            rootfs / "lib/libdl.so.2"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-runup-hold: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-runup-hold link failed")
    print("libNacRunupHold built:", out, out.stat().st_size, "bytes")
    # The stock-lane initrd packs stock-overlay/helpers/, so keep a copy there
    # (the stock sidecar's opt-in NAC_RT_RUNUP_HOLD preload needs it).
    stock_copy = EMU / "guest/stock-overlay/helpers/libNacRunupHold.so"
    if stock_copy.parent.is_dir():
        shutil.copyfile(out, stock_copy)


def build_hmi_register():
    """HMI preload that traces the stock QSF lookups (opt-in) and can print the
    process maps. It is preloaded into HMIInternalApplication by the display
    variant. It had no builder in the tree, which is how the stale-helper class
    of bug could hide a source change; build it here like libNacDbusCall.so."""
    out = GUEST / "libNacHmiRegister.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/hmi_register.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_hmi_register.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-hmi-register compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    # dlsym lives in libdl on glibc 2.18; keep the DT_NEEDED entry the shipped
    # artifact had instead of relying on the host process having loaded it.
    libs = [rootfs / "usr/lib/libdbus-1.so.3", rootfs / "lib/libc.so.6",
            rootfs / "lib/libdl.so.2"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-hmi-register: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-hmi-register link failed")
    print("libNacHmiRegister built:", out, out.stat().st_size, "bytes")


def build_navcore_mock():
    """Data-only provider for org.genivi.navigationcore.* (lane-re 2026-11-28)
    and com.tomtom.mapupdate.MapUpdate (notes/re/nav-mapstatus-crash-2026-12-12.md).

    Same -nostdlib/glibc-2.18 ABI as libNacDbusCall.so.  Opt-in at runtime via
    NAC_RT_NAVCORE_MOCK=1 (services.d/41-navcore-mock.sh); the helper itself
    no-ops unless NAC_NAVCORE_MOCK=1.  Contract: tools/navcore_mock_spec.py."""
    out = GUEST / "libNacNavcoreMock.so"
    env = dict(os.environ)
    env["ZIG_CACHE_DIR"] = "/tmp/zig-cache"
    env["ZIG_GLOBAL_CACHE_DIR"] = "/tmp/zig-global-cache"
    env["TMPDIR"] = "/tmp"
    obj = EMU / "build/navcore_mock.o"
    obj.parent.mkdir(exist_ok=True)
    cc = [str(ZIG), "cc", "-target", "arm-linux.3.10.0-gnueabihf.2.18",
          "-mcpu=cortex_a9", "-Os", "-fno-stack-protector", "-nostdlib",
          "-fno-unwind-tables", "-fno-asynchronous-unwind-tables", "-fPIC",
          "-c", "-o", str(obj), str(EMU / "guest-src/nac_navcore_mock.c")]
    r = subprocess.run(cc, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-navcore-mock compile failed")
    rootfs = FW / "unpacked/rootfs-nand/ubifs-root"
    libs = [rootfs / "usr/lib/libdbus-1.so.3", rootfs / "lib/libc.so.6"]
    for lib in libs:
        if not lib.exists():
            raise SystemExit(f"nac-navcore-mock: missing host copy of guest lib {lib}")
    ld = [str(ZIG), "ld.lld", "-m", "armelf_linux_eabi", "-shared",
          "--hash-style=both", "--allow-shlib-undefined",
          "-o", str(out), str(obj)] + [str(lib) for lib in libs]
    r = subprocess.run(ld, env=env, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-navcore-mock link failed")
    print("libNacNavcoreMock built:", out, out.stat().st_size, "bytes")

def build_pcl_seed():
    """Guest helper that writes persistence keys via the real PCL client.

    Data-only: the RCT row (tools/make_rct_fixture.py) declares the resource,
    pclKeyWriteData() writes the payload. Opt-in via NAC_RT_PCL_FIXTURE=1 +
    services.d/17-pcl-fixture.sh. Contract: tools/pcl_fixture_spec.py.
    """
    script = EMU / "guest-src/build_pcl_seed.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("pcl seed build failed")
    print((r.stdout.strip().splitlines() or ["libNacPclSeed built"])[-1])


def build_b9_rct():
    """Regenerate emulator-rt/guest/assets/rct-factory-settings-b9.itz.

    Fail closed: a fixture that does not carry the three profile-name rows for
    the Settings unit aborts the payload build instead of shipping a file that
    would leave the seeded name unreadable. Data only (a copy of the packed
    factory RCT plus three declared rows); no shipped byte is touched.
    """
    tool = ROOT / "tools" / "settings_b9_rct_fixture.py"  # 2026-12-07 lead fix: the tool lives in OUR tools/, not the vendored upstream
    r = subprocess.run([sys.executable, str(tool)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("b9 settings RCT fixture failed")
    print((r.stdout.strip().splitlines() or ["b9 settings RCT built"])[-1])


def build_ice_rct():
    """Regenerate emulator-rt/guest/assets/rct-factory-drive-ice.itz.

    ICE-mode (opt-in NAC_RT_PCL_ICE=1): declaration-only RCT for the Drive
    unit carrying the two proven energy telecoding keys (tools/
    ice_pcl_fixture.py; notes/re/ice-mode-config-2026-12-10.md). No payload is
    stored: values, if the operator supplies bytes, are written at runtime
    through the real PCL seeder. Needs no firmware tree (declaration only).
    """
    tool = ROOT / "tools" / "ice_pcl_fixture.py"
    out = EMU / "guest" / "assets" / "rct-factory-drive-ice.itz"
    r = subprocess.run([sys.executable, str(tool), "--rct-out", str(out)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("ice-mode drive RCT fixture failed")
    print((r.stdout.strip().splitlines() or ["ice drive RCT built"])[-1])


def build_climate_cfg_rct():
    """Regenerate emulator-rt/guest/assets/rct-factory-climate-cfg.itz.

    G4 climate CFG gates: declaration-only RCT for the Climate unit carrying
    the two Wave 4 keys the shipped ST_CLIM_TYPING_CFG / ST_CLIM_AC_MAX_CFG
    getters read (tools/climate_cfg_rct_fixture.py; notes/re/
    climate-cfg-values-2026-12-11.md). The values keep coming from
    pcl-climate.txt through the real PCL seeder; this only makes
    pclKeyWriteData accept them. Needs no firmware tree (the base rows are the
    committed rct-factory-climate.itz).
    """
    tool = ROOT / "tools" / "climate_cfg_rct_fixture.py"
    r = subprocess.run([sys.executable, str(tool)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("climate cfg RCT fixture failed")
    print((r.stdout.strip().splitlines() or ["climate cfg RCT built"])[-1])


def record(name, data=b'', mode=stat.S_IFREG | 0o755, inode=1):
    name = name.encode() + b'\0'
    fields = [inode, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(name), 0]
    result = b'070701' + ''.join(f'{value:08x}' for value in fields).encode() + name
    result += b'\0' * (-len(result) % 4)
    result += data + b'\0' * (-len(data) % 4)
    return result

BUSYBOX = (FW / "unpacked/rootfs-nand/ubifs-root/bin/busybox").read_bytes()
APPLETS = ["sh", "mount", "umount", "cp", "chroot", "modprobe", "insmod", "ls", "cat",
           "test", "mkdir", "echo", "sleep", "grep", "sed", "awk", "dmesg", "ps", "kill", "head", "tail"]

def pack_initrd(bridge=None):
    import gzip
    IMG.mkdir(parents=True, exist_ok=True)
    original = (FW / "emulator/images/earlyaudio-dynamic-emmc.cpio").read_bytes()
    # the kernel stops at the first TRAILER!!! record; cut it so our overlay is seen
    ti = original.rfind(b'TRAILER!!!')
    if ti >= 110:
        original = original[:ti - 110]
    overlay = bytearray(record('nac', mode=stat.S_IFDIR | 0o755))
    # initramfs shell: the base cpio has no /bin; supply busybox + applet links
    overlay.extend(record('bin', mode=stat.S_IFDIR | 0o755, inode=1000))
    overlay.extend(record('bin/busybox', BUSYBOX, inode=1001))
    for i, app in enumerate(APPLETS):
        overlay.extend(record('bin/' + app, b'busybox',
                              mode=stat.S_IFLNK | 0o777, inode=1002 + i))
    for inode, path in enumerate(sorted(GUEST.rglob('*')), 2):
        relative = path.relative_to(GUEST).as_posix()
        if relative == 'stock-overlay' or relative.startswith('stock-overlay/'):
            # W5's entire-OS overlay is packed by tools/stock_full_boot.py into
            # its own rt-stock-full.cpio.gz. It contains symlinks the diagnostic
            # newc packer cannot represent (and should never ship here).
            continue
        if path.suffix in ('.idb', '.i64', '.id0', '.id1', '.id2', '.nam', '.til', '.o'):
            continue
        if path.is_symlink():
            raise ValueError(f'Payload symlinks not supported: {path}')
        name = 'nac/' + relative
        if path.is_dir():
            overlay.extend(record(name, mode=stat.S_IFDIR | 0o755, inode=inode))
        else:
            source = bridge if relative == 'libNacStreamBridge.so' and bridge else path
            data = source.read_bytes()
            if path.suffix in ('.sh', '.conf', '.xml'):
                data = data.replace(b'\r\n', b'\n')
            overlay.extend(record(name, data, inode=inode))
    overlay.extend(record('TRAILER!!!', mode=0))
    out = IMG / "rt.cpio.gz"
    staged = IMG / 'rt.cpio.gz.building'
    staged.write_bytes(gzip.compress(original + bytes(overlay), mtime=0))
    staged.replace(out)
    print(f"packed {out}: {out.stat().st_size:,} bytes")

# ---------------------------------------------------------------- stock lane (S0)
# The stock-systemd lane boots the REAL firmware initramfs (so the stock
# /sbin/init, early-init and systemd 204 run) and overlays only our own
# /nac-stock files on it. It is a separate image, emulator-rt/images/
# rt-stock.cpio.gz; the diagnostic lane's rt.cpio.gz is untouched by this.
STOCK_DIR = GUEST / "stock-initrd"
# (guest path, source, is_owned_executable). /nac-stock/init is LAST on purpose:
# the kernel unpacks in archive order, so the last member of a path owns it.
STOCK_FILES = (
    ("nac-stock/init.sh", STOCK_DIR / "init.sh", True),
    ("nac-stock/stock-sidecar.sh", GUEST / "stock-sidecar.sh", True),
    ("nac-stock/systemd-catchup.sh", GUEST / "systemd-catchup.sh", True),
    ("nac-stock/stub-nsm-lifecycle.sh", GUEST / "stub-nsm-lifecycle.sh", True),
    ("nac-stock/stock-sidecar.conf", GUEST / "stock-sidecar.conf", False),
    # Opt-in run-up shim for the stock HMI (NAC_RT_RUNUP_HOLD=1): the sidecar
    # preloads it; without the file in this archive the env would silently do
    # nothing.
    ("nac-stock/libNacRunupHold.so", GUEST / "libNacRunupHold.so", False),
    ("nac-stock/init", STOCK_DIR / "init", True),
)
STOCK_SCRIPTS = ("init", "init.sh", "stock-sidecar.sh", "systemd-catchup.sh",
                 "stub-nsm-lifecycle.sh", "stock-sidecar.conf")
TRAILER = b"TRAILER!!!"


def check_stock_scripts():
    """Static smoke check of the lane's shell scripts (fail closed).

    The guest may not exist while the emulator lock is held, so every guest
    edit fails here instead of at boot. `sh -n` runs with PATH=/usr/bin:/bin
    (macOS /bin/sh is bash, job-control messages otherwise leak into stderr)
    plus dash and bash when present; the pure-busybox-ash rules are checked
    textually: no `local`, no `source`, no arrays, no `[[`, files begin with
    `#!/bin/sh` or `#!/bin/busybox ash`, and the tests here have no `test -a`/`-o`
    which busybox would not evaluate as intended.
    """
    scripts = [(STOCK_DIR / name if name in ("init", "init.sh") else GUEST / name, name)
               for name in STOCK_SCRIPTS]
    scripts = [(path, name) for path, name in scripts if path.suffix != ".conf"]
    errors = []
    dash = "/bin/dash" if os.access("/bin/dash", os.X_OK) else None
    shells = [sh for sh in [shutil.which("sh", path="/usr/bin:/bin"), dash,
                            shutil.which("bash", path="/usr/bin:/bin")] if sh]
    for path, name in scripts:
        if not path.is_file():
            errors.append(f"{name}: missing")
            continue
        text = path.read_text()
        if not text.startswith(("#!/bin/sh", "#!/bin/busybox ash")):
            errors.append(f"{name}: wrong shebang (need /bin/sh or /bin/busybox ash)")
        for pattern, why in ((r"^\s*local\s", "no `local`"),
                             (r"^\s*source\s", "no `source` (use .)"),
                             (r"\[\[", "no `[[`"),
                             (r"^\s*function\s", "no `function` keyword"),
                             (r"test\s+.*\s-[ao]\s", "no test -a/-o")):
            if re.search(pattern, text, re.M):
                errors.append(f"{name}: busybox-ash rule violated: {why}")
        for shell in shells:
            run = subprocess.run([shell, "-n", str(path)], capture_output=True,
                                 env=dict(os.environ, PATH="/usr/bin:/bin"), text=True)
            if run.returncode != 0:
                errors.append(f"{name}: `{shell} -n` failed: {run.stderr.strip()[:300]}")
    conf = GUEST / "stock-sidecar.conf"
    if conf.is_file() and shells:
        # Sourcing the conf is what the guest does; it must define every name
        # the guest scripts expand, and each list must be one line of words.
        run = subprocess.run([shells[0], "-c", '. "$1" || exit 1; '
                              'for v in "$NAC_STOCK_WATCH_UNITS" "$NAC_STOCK_STACK_UNITS" '
                              '"$NAC_STOCK_IMPOSSIBLE_PATHS"; do '
                              'case "$v" in *" ") : ;; esac; done; '
                              'printf "%s\\n" "$NAC_STOCK_WATCH_IS_ACTIVE"',
                              "sh", str(conf)], capture_output=True,
                             env=dict(os.environ, PATH="/usr/bin:/bin"), text=True)
        if run.returncode != 0:
            errors.append(f"stock-sidecar.conf: sourcing failed: {run.stderr.strip()[:300]}")
        if not run.stdout.strip():
            errors.append("stock-sidecar.conf: NAC_STOCK_WATCH_IS_ACTIVE is empty")
    if errors:
        raise SystemExit("stock lane scripts: " + "; ".join(errors))
    print(f"stock lane scripts: smoke check OK ({len(scripts)} scripts)")


def pack_stock_initrd():
    """Pack emulator-rt/images/rt-stock.cpio.gz for the stock-systemd lane.

    Byte-for-byte the firmware initramfs, TRAILER included, followed by our
    overlay; its sha256 is written next to the image (rt-stock.cpio.sha256) so a
    container whose initramfs is no longer the one the docs describe is noticed.
    tools/rt_stock_witness.py re-verifies the pinned sha256 and the record layout.

    The firmware initramfs is used WHOLE: its last record (TRAILER!!!) is
    asserted to be a real newc trailer but is NOT cut. Its trailing padding is
    all NUL bytes, so unpacking it as a zero-size, mode-0 file member is the
    same operation the kernel already does for that padding, and every record
    after it (the overlay) is unpacked normally. The diagnostic lane's
    pack_initrd() has to cut the trailer because it appends a full record
    stream; this image does not.

    Overlay: /nac-stock/init is placed LAST so the kernel applies it last and
    /init is owned by this lane (the firmware initramfs' own /init is a busybox
    shell script whose rescue path is `exec ash`); /sbin/init is not overlaid.
    Firmware artifacts are READ ONLY here; nothing under firmware/ is written.

    Firmware artifacts are READ ONLY here; nothing under firmware/ is written.
    """
    import gzip
    import hashlib
    check_stock_scripts()
    IMG.mkdir(parents=True, exist_ok=True)
    source = FW / "emulator/images/earlyaudio-dynamic-emmc.cpio"
    original = source.read_bytes()
    trailer = original.rfind(TRAILER)
    if trailer < 110:
        raise SystemExit("stock initramfs: no TRAILER!!! record found")
    # A cpio newc header is "070701" + 13 eight-digit fields + a NUL-terminated
    # name; assert the trailer really is the name of that last record and not a
    # coincidence inside a file's data.
    start = trailer - 110
    if original[start:start + 6] != b"070701":
        raise SystemExit("stock initramfs: TRAILER!!! is not preceded by a newc header")
    sizes = [int(original[start + 6 + i * 8:start + 6 + (i + 1) * 8], 16) for i in range(13)]
    if sizes[11] != len(TRAILER) + 1 or original[trailer:trailer + len(TRAILER) + 1] != TRAILER + b"\0":
        raise SystemExit("stock initramfs: TRAILER!!! record is malformed")
    digest = hashlib.sha256(original).hexdigest()
    pin_file = IMG / "rt-stock.cpio.sha256"
    pin_file.write_text(f"{digest}  {source.name}\n")
    overlay = bytearray(record("nac-stock", mode=stat.S_IFDIR | 0o755, inode=4000))
    inode = 4001
    for guest_path, path, executable in STOCK_FILES:
        if not path.is_file():
            raise SystemExit(f"stock initramfs: missing {path}")
        data = path.read_bytes().replace(b"\r\n", b"\n")
        if executable:
            data = data if data.startswith(b"#!") else b"#!/bin/sh\n" + data
        mode = stat.S_IFREG | (0o755 if executable else 0o644)
        overlay.extend(record(guest_path, data, mode=mode, inode=inode))
        inode += 1
    # Zero padding AFTER the original layers so the next record starts on a
    # 4-byte boundary (it does anyway) and, more importantly, so no reader that
    # scans past the trailer ever lands on the firmware's own padding bytes.
    original_padded = original + b"\0" * ((-len(original)) % 4)
    overlay.extend(record(TRAILER.decode(), mode=0, inode=inode))
    out = IMG / "rt-stock.cpio.gz"
    staged = IMG / "rt-stock.cpio.gz.building"
    staged.write_bytes(gzip.compress(original_padded + bytes(overlay), mtime=0))
    staged.replace(out)
    print(f"stock initrd: {len(original):,} firmware bytes (sha256 {digest[:16]}...) + "
          f"{len(overlay):,} overlay bytes -> {out} ({out.stat().st_size:,} bytes)")


def build_x11_grab():
    """Opt-in Xvfb root-window grab preload (diagnostic status-bar path)."""
    script = EMU / "guest-src/build_x11_grab.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("x11 grab build failed")
    print((r.stdout.strip().splitlines() or ["libNacX11Grab built"])[-1])


def build_systemd_shim():
    """Minimal systemd1 Manager shim so the stock NSC can start LUC units."""
    script = EMU / "guest-src/build_systemd_shim.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("systemd shim build failed")
    print((r.stdout.strip().splitlines() or ["libNacSystemdShim built"])[-1])


def build_stat_spy():
    """Opt-in diagnostic LD_PRELOAD that logs PCL stat/fopen candidate paths."""
    script = EMU / "guest-src/build_stat_spy.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("stat spy build failed")
    print((r.stdout.strip().splitlines() or ["libNacStatSpy built"])[-1])


def build_ckey_guard():
    """Opt-in CPersistence::CKey::getFilePath output-clearing preload.

    Builds libNacCkeyGuard.so via guest-src/build_ckey_guard.sh. Zeroes the
    shipped getFilePath out-slots (*path, *size, *handle) before
    forwarding to RTLD_NEXT, so the trap in
    notes/UPSTREAM-WATCH-2026-12-12.md §1.2 (uninitialised char* output
    buffers crashing Settings) degrades to a deterministic empty answer.
    Observe-and-forward only; nothing preloads it unless
    NAC_RT_CKEY_GUARD=1, and the shim itself is a pure pass-through when the
    gate is off.
    """
    script = EMU / "guest-src/build_ckey_guard.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("ckey guard build failed")
    print((r.stdout.strip().splitlines() or ["libNacCkeyGuard built"])[-1])


def build_cas_seed():
    """Opt-in Media CAS open observer (the open-trigger discriminator).

    Interposes MMS_DB_open_database and prints the accept line
    NAC_CAS_SEED open_req=<path>. Observe-and-forward only; nothing preloads
    it unless NAC_TILE_MEDIA_CAS=1. Plan:
    notes/media-open-trigger-run-2026-12-07.md.
    """
    script = EMU / "guest-src/build_cas_seed.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("cas seed observer build failed")
    print((r.stdout.strip().splitlines() or ["libNacCasSeed built"])[-1])


def build_mms_index():
    """Opt-in observer for the shipped jukebox indexer (stock-writer branch).

    Interposes MMS_DB_open_database, open/open64 and opendir in the indexer
    process and prints NAC_MMS_INDEX_* markers. Observe-and-forward only;
    nothing preloads it unless NAC_TILE_MMS_INDEX=1. RE + plan:
    notes/re/media-stockwriter-2026-12-07.md.
    """
    script = EMU / "guest-src/build_mms_index.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("mms index observer build failed")
    print((r.stdout.strip().splitlines() or ["libNacMmsIndex built"])[-1])


def stage_media_jukebox_fixture():
    """Pack the minimal jukebox TREE the shipped indexer scans.

    tools/media_jukebox_fixture.py writes emulator-rt/guest/assets/media-jukebox/
    (the tree + manifest), which pack_initrd() picks up as
    /nac/assets/media-jukebox/. Data only: no DB is written here, because the
    DB must come from the real writer (notes/re/media-stockwriter-2026-12-07.md
    §5.3). A failed build is fatal: a run with the switch on and no tree would
    measure a missing input, not the writer.
    """
    import sys  # noqa: PLC0415 - local to the fixture staging step

    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import media_jukebox_fixture  # noqa: PLC0415 - tools/media_jukebox_fixture.py

    dest = GUEST / "assets" / "media-jukebox"
    dest.mkdir(parents=True, exist_ok=True)
    n = int(os.environ.get("NAC_MEDIA_JBX_FILES", "3"))
    facts = media_jukebox_fixture.build_tree(str(dest), files=n)
    media_jukebox_fixture.check_tree(str(dest), expect_files=n)
    print(f"NAC_MEDIA_JUKEBOX_TREE_PACKED path={dest} files={facts['files']} "
          f"tree_sha256={facts['tree_sha256'][:16]}")
    # Wave 3F (2026-12-18) 3-vs-7 browsing-row differential: pack a SECOND
    # tree next to the primary one when NAC_MEDIA_JBX_ALT_FILES is set, so
    # one built initrd can run both A/B legs -- the guest stages whichever
    # tree NAC_TILE_MEDIA_JBX_SRC names (both carry their own manifest).
    # Data only, same builder; the primary tree is untouched.
    alt = os.environ.get("NAC_MEDIA_JBX_ALT_FILES", "").strip()
    if alt:
        alt_n = int(alt)
        alt_dest = GUEST / "assets" / "media-jukebox-alt"
        alt_dest.mkdir(parents=True, exist_ok=True)
        alt_facts = media_jukebox_fixture.build_tree(str(alt_dest), files=alt_n)
        media_jukebox_fixture.check_tree(str(alt_dest), expect_files=alt_n)
        print(f"NAC_MEDIA_JUKEBOX_ALT_TREE_PACKED path={alt_dest} "
              f"files={alt_facts['files']} "
              f"tree_sha256={alt_facts['tree_sha256'][:16]}")


def stage_media_cas_fixture():
    """Pack the data-only CAS fixture the Media reader opens.

    tools/media_cas_fixture.py writes emulator-rt/guest/assets/media-cas/
    jukebox.db (+ a rows manifest), which pack_initrd() picks up as
    /nac/assets/media-cas/. The guest launcher copies it to
    /var/lib/mms/<device>.db before MediaApp starts. A failed build is fatal:
    a run with the switch on and no fixture would measure a missing file, not
    the open trigger.
    """
    import sys  # noqa: PLC0415 - local to the fixture staging step

    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import media_cas_fixture  # noqa: PLC0415 - tools/media_cas_fixture.py

    dest = GUEST / "assets" / "media-cas"
    dest.mkdir(parents=True, exist_ok=True)
    db = dest / "jukebox.db"
    rows = int(os.environ.get("NAC_MEDIA_CAS_TRACKS", "7"))
    n = media_cas_fixture.build_db(str(db), tracks=rows)
    facts = media_cas_fixture.check_db(str(db), expect_tracks=n)
    (dest / "jukebox.manifest.txt").write_text(
        "NAC_MEDIA_CAS_MANIFEST 1\n"
        f"rows={facts['rows']}\n"
        f"version={facts['schema_version']}\n"
        f"sha256={facts['sha256']}\n"
        f"root={facts['root']}\n")
    print(f"NAC_MEDIA_CAS_FIXTURE_PACKED path={db} rows={facts['rows']} "
          f"sha256={facts['sha256'][:16]}")


def build_nav_open_spy():
    """Opt-in nav open/openat spy (B5 / NDS dataset question, W10 §7).

    Only preloaded when NAC_RT_NAV_OPEN_SPY=1, so default boots are unchanged.
    Report: tools/nav_strace_readout.py; plan: notes/nav-strace-prep-2026-12-06.md.
    """
    script = EMU / "guest-src/build_nav_open_spy.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nav open spy build failed")
    print((r.stdout.strip().splitlines() or ["libNacNavOpenSpy built"])[-1])


def build_swl_validate_probe():
    """Opt-in SWL verifier driver helper (P2 U2/U7 discriminator, one slot).

    A guest binary that dlopen()s the SHIPPED /usr/lib/libswlprodext.so and calls
    SwlProdValidateMedia() once; only ever executed when NAC_SWL_VALIDATE_PROBE=1
    (emulator-rt/guest/swl-probe.sh). Packed as a normal guest/ file.
    Report: tools/swl_validate_readout.py; plan: notes/swl-driverA-run-2026-12-07.md.
    """
    script = EMU / "guest-src/build_swl_validate_probe.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("swl validate probe build failed")
    print((r.stdout.strip().splitlines() or ["nac-swl-validate-probe built"])[-1])


def build_wifi_mock():
    """Typed com.contiautomotive.WIFI.MgrService owner (G6 / Internet panel).

    InternetApplication's WiFi layer (libAfwWifiFrameworkService.so) is fed by
    this bus name; the shipped owner usr/sbin/wifimgr needs the CSR/unifi1
    hardware and never owns the name in QEMU. This .so owns the same triple and
    answers with the typed replies the client decodes (see
    notes/re/wifi-mgrservice-contract-2026-12-07.md). It is INERT unless
    NAC_WIFI_MOCK=1 and only ever preloaded into a sacrificial `busybox sleep`
    (emulator-rt/guest/services.d/41-wifi-mock.sh).
    Offline test: tests/test_wifi_mock.sh. Plan: notes/wifi-mock-run-2026-12-07.md.
    """
    script = EMU / "guest-src/build_wifi_mock.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nac-wifi-mock build failed")
    print((r.stdout.strip().splitlines() or ["libNacWifiMock built"])[-1])


def build_master_gate_probe():
    """Opt-in read-only observer of the master-own gate f5/f6/f7 (B8, 2026-12-07)."""
    script = EMU / "guest-src/build_master_gate_probe.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("master gate probe build failed")
    print((r.stdout.strip().splitlines() or ["libNacMasterGateProbe built"])[-1])


def build_profile_provider_multi():
    """Opt-in multi-client ProfileManagement provider (B8, 2026-12-07)."""
    script = EMU / "guest-src/build_profile_provider_multi.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("profile provider multi build failed")
    print((r.stdout.strip().splitlines() or ["libNacProfileProviderMulti built"])[-1])


def build_nav_holder_bind():
    """Opt-in runtime resolver for the libNavKit load base and the live
    IActiveUserProfileManager holder (merged REA verdict 2026-12-06).

    The previous test-double assumed the link VAs were the runtime VAs and was
    never bound.  This preload resolves the base from /proc/self/maps, checks
    the shipped getter/setter opcodes, then binds a labelled fixture through
    the live holder.  Diagnostic only; no shipped byte is edited."""
    script = EMU / "guest-src/build_nav_holder_bind.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("nav holder bind build failed")
    print((r.stdout.strip().splitlines() or ["libNacNavHolderBind built"])[-1])


def build_pcl_spy():
    """Opt-in diagnostic LD_PRELOAD that logs the real pclInitLibrary result."""
    script = EMU / "guest-src/build_pcl_spy.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("pcl spy build failed")
    print((r.stdout.strip().splitlines() or ["libNacPclSpy built"])[-1])


def build_carplay_profile():
    """Opt-in LD_PRELOAD that applies a NAC_CARPLAY_PROFILE display profile
    inside the shipped CarPlayApplication (T-CARPLAY-7; runtime shim only,
    no firmware bytes touched)."""
    script = EMU / "guest-src/build_carplay_profile.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("carplay profile shim build failed")
    print((r.stdout.strip().splitlines() or ["libNacCarPlayProfile built"])[-1])


def build_dbus_watch():
    """Passive diagnostic D-Bus signal watcher (LUC/show visibility)."""
    script = EMU / "guest-src/build_dbus_watch.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("dbus watch build failed")
    print((r.stdout.strip().splitlines() or ["libNacDbusWatch built"])[-1])


def build_luc_seed():
    """Helper that persists a LUC through the stock NSC registration API."""
    script = EMU / "guest-src/build_luc_seed.sh"
    r = subprocess.run(["sh", str(script)], capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout); print(r.stderr)
        raise SystemExit("luc seed helper build failed")
    print((r.stdout.strip().splitlines() or ["libNacLucSeed built"])[-1])


def sync_stock_helpers():
    """Keep the stock lane's helper copies identical to the guest payload.

    stock_full_boot packs stock-overlay/helpers/, and stage.sh copies /nac/ into
    /tmp/nac first and the helpers tree over it, so a helper that exists in both
    places is won by the helpers copy. That copy is tracked in git and is not
    rebuilt by anything else, so it silently pinned the pre-540c07b vehicle mock
    (every-30 s CarInfo SetTime, console flood) while the payload carried the fix.
    Copy each built guest .so over its helpers counterpart instead of drifting."""
    helpers = EMU / "guest/stock-overlay/helpers"
    if not helpers.is_dir():
        return
    for src in sorted(GUEST.glob("*.so")):
        dst = helpers / src.name
        if dst.is_file() and dst.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dst)
            print("stock helper synced:", dst.name, src.stat().st_size, "bytes")


def run_all():
    extract_debs()
    copy_payload()
    payload_bridge = build_bridge()
    build_dbus_call()
    build_guest_libs()
    build_home_trace()
    build_runup_hold()
    build_hmi_register()
    build_navcore_mock()
    build_afw_init()
    build_regreply()
    build_profile_mock()
    build_profile_provider()
    build_master_gate_probe()
    build_profile_provider_multi()
    build_mms_mock()
    build_phone_mock()
    build_crash()
    build_crash_fork()
    build_watchdog_guard()
    build_x11_grab()
    build_systemd_shim()
    build_luc_seed()
    build_dbus_watch()
    build_stat_spy()
    build_ckey_guard()
    build_cas_seed()
    stage_media_cas_fixture()
    build_mms_index()
    stage_media_jukebox_fixture()
    build_nav_open_spy()
    build_nav_holder_bind()
    build_wifi_mock()
    build_swl_validate_probe()
    build_pcl_spy()
    build_carplay_profile()
    build_pcl_seed()
    # B9 (G7): the declared settings RCT is a *data* fixture generated on the
    # host (tools/settings_b9_rct_fixture.py -> guest/assets/
    # rct-factory-settings-b9.itz), because the shipped guest has no python3.
    # It is packed with guest/assets like every other fixture and only staged
    # for the Settings unit under NAC_RT_PCL_PROFILE_NAMES=1.
    build_b9_rct()
    # ICE-mode (opt-in NAC_RT_PCL_ICE=1): regenerate the Drive-unit
    # declaration RCT alongside the B9 one (see build_ice_rct).
    build_ice_rct()
    # G4 climate CFG gates: regenerate the Climate-unit declaration RCT
    # (two Wave 4 rows on top of the committed factory climate RCT; see
    # build_climate_cfg_rct).
    build_climate_cfg_rct()
    build_logger()
    build_hello()
    build_qt_helper('qt_render_probe.c', 'qt-render-probe')
    build_qt_helper('portal_render.c', 'portal-render')
    # r20: one-shot fontconfig first-run serialiser for the combined lane.
    build_qt_helper('font_prewarm.c', 'font-prewarm')
    build_min_test()
    sync_stock_helpers()
    pack_initrd(payload_bridge)
    pack_stock_initrd()
    print("RT payload ready (diagnostic rt.cpio.gz + stock-lane rt-stock.cpio.gz)")


if __name__ == '__main__':
    import sys
    # Offline staleness audit of the packed guest libs (no build, no pack, no
    # firmware): exits 1 when a source-implemented marker is missing from the
    # packed .so, which is how climate-c's inert SENSOR_RENAME would have been
    # caught before a boot.
    if '--check' in sys.argv:
        raise SystemExit(check_guest_libs())
    # Parallel workstreams may all rebuild the guest; serialize the whole
    # build/pack so two Zig/cpio runs cannot race the same output tree.
    IMG.mkdir(parents=True, exist_ok=True)
    with (IMG / '.prepare.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        # Compile-only path for the 1:1/diag bridge contract checks. It never
        # repacks rt.cpio.gz; the research launchers still require a full
        # prepare_rt.py run before booting.
        if '--bridge-only' in sys.argv:
            build_bridge()
            print('bridge-only build done (payload NOT repacked; run without '
                  '--bridge-only before booting)')
            raise SystemExit(0)
        run_all()
