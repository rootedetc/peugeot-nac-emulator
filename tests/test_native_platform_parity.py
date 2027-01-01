"""Offline Mac Cocoa / Linux SDL headed parity for the native launcher.

No QEMU boot: `--print-config` resolves defaults, and the launcher source is
checked for the headed VUC-sync auto-arm and Homebrew e2fsprogs PATH search.

Also pins the packaging scripts' launcher selection (NAC_LAUNCHER=rune|gpui)
and verifies the Rune `psa-nac-prepare-assets` CLI stays byte-identical to
the GPUI helper on the shared probes (spec §7, §8.2).
"""
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LAUNCHER = REPO / "run-native-qemu.sh"
BUILD = REPO / "tools/build_qemu_native.sh"
RUNE_PREPARE = REPO / "launcher-rune/target/release/psa-nac-prepare-assets"
GPUI_PREPARE = REPO / "launcher-rs/target/release/psa-nac-prepare-assets"


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("NAC_STOCK_", "NAC_NATIVE_", "NAC_GAL2D"))}
    env.pop("NAC_QEMU_GATE_HELD", None)
    env.update(extra)
    return env


def config(*args, **extra):
    res = subprocess.run(["sh", str(LAUNCHER), *args, "--print-config"],
                         cwd=str(REPO), env=clean_env(**extra),
                         capture_output=True, text=True, timeout=120)
    if res.returncode != 0:
        raise AssertionError("rc=%s stderr=%s" % (res.returncode, res.stderr))
    line = [ln for ln in res.stdout.splitlines()
            if ln.startswith("NAC_NATIVE_CONFIG ")]
    if len(line) != 1:
        raise AssertionError(res.stdout)
    return dict(part.split("=", 1) for part in line[0].split()[1:]), res.stdout


class HeadedInteractiveParityTests(unittest.TestCase):
    def test_sdl_headed_matches_cocoa_interactive_defaults(self):
        cocoa, _ = config("--stock-ui", "--display", "cocoa")
        sdl, sdl_out = config("--stock-ui", "--display", "sdl")
        for key in ("gal_shim", "gal2d", "vcar", "hmi_apps", "vuc_inject",
                    "vuc_persist", "boot_splash", "net", "net_auto",
                    "audio_null", "tcg_watchdog"):
            self.assertEqual(cocoa[key], sdl[key], key)
        self.assertEqual(sdl["display"], "sdl")
        self.assertEqual(sdl["gal2d"], "1")
        self.assertEqual(sdl["boot_splash"], "1")
        self.assertEqual(sdl["net_auto"], "1")
        self.assertEqual(sdl["vuc_inject"], "1")
        self.assertIn("NAC_VUC_INJECT path=per-run", sdl_out)
        self.assertIn("NAC_NATIVE_NET nic=user,model=imx.enet,ipv4=on,ipv6=on", sdl_out)

    def test_headless_keeps_witness_safe_defaults(self):
        cfg, out = config("--stock-ui", "--headless")
        self.assertEqual(cfg["display"], "none")
        self.assertEqual(cfg["boot_splash"], "0")
        self.assertEqual(cfg["net"], "0")
        self.assertEqual(cfg["net_auto"], "0")
        self.assertEqual(cfg["fullscreen"], "0")
        self.assertEqual(cfg["radio_mock"], "0")
        self.assertEqual(cfg["connectivity_mocks"], "0")
        self.assertNotIn("NAC_NATIVE_NET ", out)

    def test_full_profile_composes_with_media_audio_and_snapshots(self):
        for backend in ("cocoa", "sdl"):
            for mode in ("--savevm", "--loadvm"):
                with self.subTest(backend=backend, mode=mode):
                    cfg, out = config("--full", "--display", backend, mode,
                                      "/tmp/nac-full", "--usb-mp3", "./music",
                                      "--nav-map", "./map.img", "--audio-live")
                    self.assertIn(f"{mode} /tmp/nac-full", out)
                    for feature in ("vcar", "hmi_apps", "connectivity_mocks",
                                    "radio_mock", "audio_live", "usb_mp3",
                                    "nav_map", "vuc_persist"):
                        self.assertEqual(cfg[feature], "1", feature)
                    self.assertEqual(cfg["display"], backend)

    def test_full_headless_and_scale_keep_witness_safe_defaults(self):
        for extra in (("--headless",), ("--display", "none"),
                      ("--headless", "--scale", "2")):
            with self.subTest(extra=extra):
                cfg, _ = config("--full", *extra)
                self.assertEqual(cfg["display"], "none")
                self.assertEqual(cfg["boot_splash"], "0")
                self.assertEqual(cfg["net"], "0")
                self.assertEqual(cfg["radio_mock"], "1")
                self.assertEqual(cfg["connectivity_mocks"], "1")

    def test_full_rejects_stock_os_and_incomplete_snapshot_flags(self):
        cases = (
            (["--full", "--stock-os", "--print-config"],
             "--full requires the stock UI lane"),
            (["--print-config", "--full", "--savevm"],
             "--savevm needs a snapshot directory"),
            (["--print-config", "--full", "--loadvm"],
             "--loadvm needs a snapshot directory"),
            (["--print-config", "--full", "--savevm", "--headless"],
             "--savevm needs a snapshot directory"),
            (["--print-config", "--full", "--savevm", "/tmp/a",
              "--loadvm", "/tmp/b"],
             "--savevm and --loadvm cannot be combined"),
            (["--print-config", "--full", "--usb-mp3", "--headless"],
             "--usb-mp3 needs a file or directory"),
            (["--print-config", "--full", "--nav-map", "--audio-live"],
             "--nav-map needs a read-only image file"),
            (["--full", "--headless", "--prepare-only",
              "--usb-mp3", "/no/such/nac-usb-mp3"],
             "--usb-mp3 path not found"),
            (["--full", "--headless", "--prepare-only",
              "--nav-map", "/no/such/nac-nav-map.img"],
             "--nav-map path not found"),
        )
        for args, needle in cases:
            with self.subTest(args=args):
                res = subprocess.run(["sh", str(LAUNCHER), *args],
                                     cwd=str(REPO), env=clean_env(),
                                     capture_output=True, text=True, timeout=60)
                self.assertEqual(res.returncode, 2, (args, res.stderr))
                self.assertIn(needle, res.stderr)

    def test_sdl_scale_fits_the_panel_without_renaming_the_backend(self):
        cfg, _ = config("--stock-ui", "--display", "sdl", "--scale", "2")
        self.assertEqual(cfg["display"], "sdl")
        self.assertEqual(cfg["scale"], "2")
        self.assertEqual(cfg["fullscreen"], "1")
        cfg, _ = config("--stock-ui", "--display", "sdl", "--scale", "2",
                        "--no-zoom-to-fit")
        self.assertEqual(cfg["fullscreen"], "0")
        cfg, _ = config("--stock-ui", "--display", "sdl")
        self.assertEqual(cfg["scale"], "1")
        self.assertEqual(cfg["fullscreen"], "0")

    def test_cocoa_scale_still_uses_zoom_to_fit(self):
        cfg, _ = config("--stock-ui", "--display", "cocoa", "--scale", "2")
        self.assertEqual(cfg["display"], "cocoa,zoom-to-fit=on")
        self.assertEqual(cfg["fullscreen"], "0")

    def test_launcher_auto_arms_vuc_sync_on_headed_cocoa_and_sdl(self):
        text = LAUNCHER.read_text()
        self.assertIn("cocoa|cocoa,*|sdl|sdl,*) headed_interactive=1", text)
        self.assertIn('echo "NAC_NATIVE_VUC_SYNC=1 source=$vuc_sync_source"',
                      text)
        self.assertNotIn('[ "$display" = cocoa ] && [ "$gal_shim" = 1 ]', text)
        self.assertIn("/opt/homebrew/opt/e2fsprogs/sbin", text)
        self.assertIn("/usr/local/opt/e2fsprogs/sbin", text)
        self.assertIn("-full-screen", text)

    def test_linux_build_prefers_sdl_when_available(self):
        text = BUILD.read_text()
        self.assertIn("--enable-sdl", text)
        self.assertIn("pkg-config --exists sdl2", text)
        self.assertIn("NAC_QEMU_HEADLESS_BUILD", text)
        self.assertIn("--enable-pa", text)
        self.assertIn("pkg-config --exists libpulse", text)
        self.assertIn("libpulse-dev", text)
        self.assertIn("libsdl2-dev", text)

    def test_macos_build_requires_cocoa_and_coreaudio(self):
        text = BUILD.read_text()
        self.assertIn("--enable-cocoa --enable-coreaudio", text)
        self.assertIn("CONFIG_AUDIO_COREAUDIO", text)
        self.assertIn("CONFIG_COCOA", text)

    def test_build_names_missing_meson_ninja_and_glib(self):
        text = BUILD.read_text()
        self.assertIn("missing build tool", text)
        self.assertIn("need meson", text)
        self.assertIn("need ninja", text)
        self.assertIn("pkg-config glib-2.0", text)
        self.assertIn("libglib2.0-dev", text)

    def test_radio_mock_cli_alias_matches_env(self):
        env_cfg, _ = config("--stock-ui", "--headless",
                            NAC_STOCK_RADIO_MOCK="1")
        flag_cfg, _ = config("--stock-ui", "--headless", "--radio-mock")
        self.assertEqual(env_cfg["radio_mock"], "1")
        self.assertEqual(flag_cfg["radio_mock"], "1")
        default, _ = config("--stock-ui", "--headless")
        self.assertEqual(default["radio_mock"], "0")

    def test_linux_and_macos_search_e2fsprogs_off_path(self):
        text = LAUNCHER.read_text()
        self.assertIn("/usr/sbin:/sbin:/usr/local/sbin", text)
        check = (REPO / "tools/check_host.sh").read_text()
        self.assertIn("/usr/sbin:/sbin:/usr/local/sbin", check)
        self.assertIn("/opt/homebrew/opt/e2fsprogs/sbin", check)

    def test_help_and_readme_cover_full_on_both_platforms(self):
        help_text = subprocess.run(
            ["sh", str(LAUNCHER), "--help"], cwd=str(REPO),
            env=clean_env(), capture_output=True, text=True, timeout=120)
        self.assertEqual(help_text.returncode, 0, help_text.stderr)
        readme = (REPO / "README.md").read_text()
        for blob in (help_text.stdout, readme):
            self.assertIn("--full", blob)
            self.assertIn("Cocoa", blob)
            self.assertIn("SDL2", blob)
            self.assertIn("PSA.NKS", blob)
        self.assertIn("--savevm", help_text.stdout)
        self.assertIn("--loadvm", help_text.stdout)
        self.assertIn("--scale", help_text.stdout)
        self.assertIn("libsdl2-dev", help_text.stdout)
        self.assertIn("libpulse-dev", help_text.stdout)

    def test_packages_ship_asset_preparation_helper(self):
        cases = (
            (
                "packaging/macos/build_dmg.sh",
                "$APP_MACOS/psa-nac-launcher",
                "$APP_MACOS/psa-nac-prepare-assets",
                'export NAC_PREPARE_BIN="$MACOS_DIR/psa-nac-prepare-assets"',
            ),
            (
                "packaging/linux/build_appimage.sh",
                "$APP_BIN/psa-nac-launcher",
                "$APP_BIN/psa-nac-prepare-assets",
                'export NAC_PREPARE_BIN="$HERE/usr/bin/psa-nac-prepare-assets"',
            ),
        )
        for relative, launcher_dest, prepare_dest, wrapper_export in cases:
            with self.subTest(package=relative):
                text = (REPO / relative).read_text()
                # NAC_LAUNCHER switch: rune (default) or gpui; both crates
                # resolve GUI + helper binaries from their target/release.
                self.assertIn('NAC_LAUNCHER="${NAC_LAUNCHER:-rune}"', text)
                self.assertIn(
                    'LAUNCHER_CRATE_DIR="$REPO_ROOT/launcher-rune"', text)
                self.assertIn(
                    'LAUNCHER_CRATE_DIR="$REPO_ROOT/launcher-rs"', text)
                self.assertIn(
                    'NATIVE_LAUNCHER_SRC="$LAUNCHER_CRATE_DIR/target/release/'
                    '$LAUNCHER_GUI_BIN"', text)
                self.assertIn(
                    'NATIVE_PREPARE_SRC="$LAUNCHER_CRATE_DIR/target/release/'
                    'psa-nac-prepare-assets"', text)
                # Artifact contract: the GUI binary is always installed as
                # psa-nac-launcher regardless of its crate binary name.
                self.assertIn(
                    f'cp "$NATIVE_LAUNCHER_SRC" "{launcher_dest}"', text)
                self.assertIn(
                    f'cp "$NATIVE_PREPARE_SRC" "{prepare_dest}"', text)
                self.assertIn(wrapper_export, text)

    def test_linux_appimage_desktop_exec_targets_a_real_executable(self):
        text = (REPO / "packaging/linux/build_appimage.sh").read_text()
        self.assertIn("Exec=psa-nac-emulator", text)
        # The desktop entry must resolve inside the AppDir: both the AppDir
        # root AppRun alias and the usr/bin wrapper are shipped.
        self.assertIn('ln -sf AppRun "$APPDIR/psa-nac-emulator"', text)
        self.assertIn('cat > "$APP_BIN/psa-nac-emulator"', text)
        self.assertIn('exec "$HERE/AppRun" "$@"', text)

    def test_headed_quick_button_launch_line_is_platform_specific(self):
        text = LAUNCHER.read_text()
        self.assertIn('/usr/bin/python3 tools/nac_quick_buttons.py', text)
        self.assertIn('python3 tools/nac_quick_buttons.py', text)
        self.assertIn('Linux Tk: install python3-tk', text)


def run_prepare(binary, *args):
    return subprocess.run([str(binary), *args], cwd=str(REPO),
                          capture_output=True, text=True, timeout=120)


def prepare_built(path):
    return path.is_file() and os.access(path, os.X_OK)


@unittest.skipUnless(prepare_built(RUNE_PREPARE) and prepare_built(GPUI_PREPARE),
                     "launcher release binaries not built "
                     "(cargo build --release in launcher-rune/ and launcher-rs/)")
class RunePrepareAssetsCliParityTests(unittest.TestCase):
    """The Rune psa-nac-prepare-assets must stay byte-identical to the GPUI
    helper on the shared CLI probes (spec §8.2; WP3 verified 7 invocations,
    exit codes 0/1/2 included). Skipped when the release binaries are absent."""

    def assert_same(self, *args):
        rune = run_prepare(RUNE_PREPARE, *args)
        gpui = run_prepare(GPUI_PREPARE, *args)
        self.assertEqual(rune.returncode, gpui.returncode, args)
        self.assertEqual(rune.stdout, gpui.stdout, args)
        self.assertEqual(rune.stderr, gpui.stderr, args)
        return rune

    def test_help_byte_identical(self):
        res = self.assert_same("--help")
        self.assertEqual(res.returncode, 0)
        self.assertIn("psa-nac-prepare-assets probe", res.stdout)

    def test_bogus_command_rejected_identically(self):
        res = self.assert_same("bogus-command")
        self.assertEqual(res.returncode, 2)

    def test_probe_and_validate_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty-assets"
            empty.mkdir()
            for args in (("probe", "--source", str(empty), "--json"),
                         ("probe", "--source", str(empty)),
                         ("validate", "--assets", str(empty), "--json"),
                         ("validate", "--assets", str(empty))):
                with self.subTest(args=args):
                    res = self.assert_same(*args)
                    self.assertEqual(res.returncode, 1)

    def test_online_status_byte_identical(self):
        with tempfile.TemporaryDirectory() as tmp:
            res = self.assert_same("online-status", "--base", tmp, "--json")
            self.assertEqual(res.returncode, 0)
            self.assertIn('"firmware_dir"', res.stdout)


if __name__ == "__main__":
    unittest.main()
