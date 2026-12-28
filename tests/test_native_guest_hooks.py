"""Offline tests for the opt-in RAM-only native guest hook packager.

No QEMU, no firmware write, no network. Covers fail-closed path/size/symlink
validation, overlay packing, --prepare-only member listing, the guest runner
markers, and the systemd unit contract (run after NAC_FULLOS_REPORT_DONE).
"""
from __future__ import annotations

import gzip
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import native_guest_hooks as hooks  # noqa: E402
import stock_full_boot as stock  # noqa: E402

GUEST = REPO / "emulator-rt/guest/stock-overlay/user-hooks"
RUNNER = GUEST / "nac-user-hooks.sh"
UNIT = GUEST / "nac-user-hooks.service"
PACKAGER = REPO / "tools/native_guest_hooks.py"
EXAMPLES = GUEST / "examples"


def _cpio_map(raw: bytes) -> dict[str, bytes]:
    return {r["name"]: r["body"] for r in stock.cpio_parse(raw)
            if r["name"] != "TRAILER!!!"}


def _write_script(directory: Path, name: str, body: str = "echo ok\n") -> Path:
    path = directory / name
    path.write_text(body)
    path.chmod(0o755)
    return path


class SourceFilesPresent(unittest.TestCase):
    def test_guest_runner_and_unit_exist(self):
        self.assertTrue(RUNNER.is_file(), RUNNER)
        self.assertTrue(UNIT.is_file(), UNIT)
        self.assertTrue(PACKAGER.is_file(), PACKAGER)
        self.assertTrue(os.access(RUNNER, os.X_OK))

    def test_runner_contract_markers_and_ram_paths(self):
        text = RUNNER.read_text()
        for needle in (
            "NAC_USER_HOOK_BEGIN",
            "NAC_USER_HOOK_END",
            "NAC_USER_HOOKS_DONE",
            "NAC_FULLOS_REPORT_DONE",
            "/run/nac-user-hooks",
            "nac-report.service",
            "with-user-hooks",
        ):
            self.assertIn(needle, text, needle)
        self.assertNotIn("/mnt/root", text)
        self.assertIn("fail closed", text.lower())

    def test_unit_waits_for_report_and_is_opt_in(self):
        text = UNIT.read_text()
        self.assertIn("After=nac-report.service", text)
        self.assertIn("ConditionPathExists=/run/nac-full/with-user-hooks", text)
        self.assertIn("ExecStart=/bin/sh /run/nac-full/nac-user-hooks.sh", text)
        self.assertIn("WantedBy=nac-full-os.target", text)
        self.assertNotIn("WantedBy=multi-user.target", text)

    def test_guest_hook_scripts_avoid_busybox_command_v(self):
        # BusyBox v1.21.1 ash cannot see external commands via `command -v`;
        # it reported systemctl/journalctl absent and broke the report wait.
        paths = [
            RUNNER,
            EXAMPLES / "01-sem-diag-probe.sh",
            EXAMPLES / "02-dbus-hmi-snapshot.sh",
        ]
        for path in paths:
            text = path.read_text()
            for line in text.splitlines():
                stripped = line.strip()
                if not stripped or stripped.startswith("#"):
                    continue
                self.assertNotIn("command -v", stripped, f"{path}: {line}")
                # systemd 204 systemctl predates --value.
                self.assertNotIn("--value", stripped, f"{path}: {line}")
        runner = RUNNER.read_text()
        self.assertIn("find_cmd()", runner)
        self.assertIn('"$TIMEOUT_BIN" -t "$HOOK_TIMEOUT"', runner)

    def test_example_hooks_validate_and_stay_read_only(self):
        self.assertTrue(EXAMPLES.is_dir(), EXAMPLES)
        scripts = hooks.validate_hook_dir(EXAMPLES)
        names = [name for name, _ in scripts]
        self.assertEqual(names, ["01-sem-diag-probe.sh", "02-dbus-hmi-snapshot.sh"])
        bodies = {name: data.decode() for name, data in scripts}
        sem = bodies["01-sem-diag-probe.sh"]
        for needle in (
            "com.contiautomotive.ssw.sem",
            "SEMApplication",
            "ovip-sys-spy-semapplication.path",
            "ovip-core-ssw-semdaemon.service",
            "/tmp/.startSEMApplication",
            "/etc/sem.conf",
        ):
            self.assertIn(needle, sem, needle)
        for banned in ("reboot", "systemctl start", "systemctl restart",
                       "rm -", "mv ", "> /tmp/.startSEMApplication",
                       "touch /tmp/.startSEMApplication"):
            self.assertNotIn(banned, sem)
        dbus = bodies["02-dbus-hmi-snapshot.sh"]
        for needle in (
            "org.ovip.uifwk",
            "com.contiautomotive.Multimedia",
            "com.ovip.interHMI.Communication.RadioHMI",
            "com.ovip.hmi.ClimateService",
            "com.ovip.hmi.DriveService",
            "com.ovip.hmi.PhoneService",
            "com.ovip.interHMI.Communication.SettingsHMI",
            "com.ovip.carplay.CarPlayQtService",
            "com.ovip.hmi.internet.InternetDataService",
            "com.contiautomotive.WIFI.MgrService",
            "com.ovip.NavigationApplicationService.INavigation",
            "com.contiautomotive.DisplayManager",
            "NameHasOwner",
        ):
            self.assertIn(needle, dbus, needle)
        self.assertNotIn("org.freedesktop.DBus.RequestName", dbus)
        self.assertNotIn("org.freedesktop.DBus.ReleaseName", dbus)


class Validation(unittest.TestCase):
    def test_opt_in_required(self):
        with self.assertRaises(hooks.HookError):
            hooks.resolve_hook_dir(None, env={})

    def test_env_hook_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            resolved = hooks.resolve_hook_dir(None, env={"NAC_GUEST_HOOK_DIR": tmp})
            self.assertEqual(resolved, Path(tmp).resolve())

    def test_rejects_missing_dir(self):
        with self.assertRaises(hooks.HookError):
            hooks.resolve_hook_dir(Path("/no/such/nac-user-hooks-dir"), env={})

    def test_rejects_symlink_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            real = Path(tmp) / "real"
            real.mkdir()
            link = Path(tmp) / "link"
            link.symlink_to(real)
            with self.assertRaises(hooks.HookError):
                hooks.resolve_hook_dir(link, env={})

    def test_accepts_simple_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_script(Path(tmp), "hello.sh", "echo hello\n")
            scripts = hooks.validate_hook_dir(Path(tmp))
            self.assertEqual([n for n, _ in scripts], ["hello.sh"])

    def test_rejects_empty_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_non_sh_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_script(Path(tmp), "hello.txt")
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_dotfile_and_path_chars(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_script(Path(tmp), ".hidden.sh")
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_symlink_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = _write_script(Path(tmp), "real.sh")
            (Path(tmp) / "alias.sh").symlink_to(target)
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_subdirectory(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "nested").mkdir()
            _write_script(Path(tmp), "ok.sh")
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "empty.sh").write_bytes(b"")
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_oversize_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "big.sh").write_bytes(b"x" * (hooks.MAX_BYTES + 1))
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_nul_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "nul.sh").write_bytes(b"echo\0oops\n")
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_rejects_too_many_scripts(self):
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(hooks.MAX_COUNT + 1):
                _write_script(Path(tmp), f"h{i:02d}.sh")
            with self.assertRaises(hooks.HookError):
                hooks.validate_hook_dir(Path(tmp))

    def test_timeout_bounds(self):
        self.assertEqual(hooks.parse_timeout(None), hooks.TIMEOUT_DEFAULT)
        self.assertEqual(hooks.parse_timeout("12"), 12)
        with self.assertRaises(hooks.HookError):
            hooks.parse_timeout("0")
        with self.assertRaises(hooks.HookError):
            hooks.parse_timeout("301")
        with self.assertRaises(hooks.HookError):
            hooks.parse_timeout("nope")


class OverlayPacking(unittest.TestCase):
    def test_overlay_members_and_modes(self):
        raw = hooks.overlay([("alpha.sh", b"echo a\n"), ("beta.sh", b"echo b\n")], 15)
        files = {r["name"]: r for r in stock.cpio_parse(raw) if r["name"] != "TRAILER!!!"}
        for name in (
            "nac-full/scripts/nac-user-hooks.sh",
            "nac-full/scripts/user-hooks.env",
            "nac-full/scripts/with-user-hooks",
            "nac-full/scripts/user-hooks/alpha.sh",
            "nac-full/scripts/user-hooks/beta.sh",
            "nac-full/run/systemd/system/nac-user-hooks.service",
            "nac-full/run/systemd/system/nac-full-os.target.wants/nac-user-hooks.service",
        ):
            self.assertIn(name, files, name)
        self.assertEqual(files["nac-full/scripts/user-hooks/alpha.sh"]["body"], b"echo a\n")
        env = files["nac-full/scripts/user-hooks.env"]["body"].decode()
        self.assertIn("NAC_USER_HOOK_TIMEOUT=15\n", env)
        self.assertEqual(files["nac-full/scripts/with-user-hooks"]["body"], b"1\n")
        runner_mode = files["nac-full/scripts/nac-user-hooks.sh"]["mode"]
        self.assertTrue(runner_mode & stat.S_IXUSR)
        link = files["nac-full/run/systemd/system/nac-full-os.target.wants/nac-user-hooks.service"]
        self.assertTrue(stat.S_ISLNK(link["mode"]))
        self.assertEqual(link["body"], b"../nac-user-hooks.service")

    def test_pack_round_trip_gzip(self):
        with tempfile.TemporaryDirectory() as tmp:
            hook_dir = Path(tmp) / "hooks"
            hook_dir.mkdir()
            _write_script(hook_dir, "one.sh", "echo one\n")
            raw, scripts = hooks.pack(hook_dir, 20)
            self.assertEqual(scripts[0][0], "one.sh")
            gz = gzip.compress(raw, mtime=0)
            self.assertEqual(gzip.decompress(gz), raw)
            names = hooks.member_names(raw)
            self.assertIn("nac-full/scripts/user-hooks/one.sh", names)


class Cli(unittest.TestCase):
    def _run(self, args, env=None, check=False):
        merged = os.environ.copy()
        merged.pop("NAC_GUEST_HOOK_DIR", None)
        merged.pop("NAC_GUEST_HOOK_TIMEOUT", None)
        if env:
            merged.update(env)
        return subprocess.run(
            [sys.executable, str(PACKAGER), *args],
            cwd=REPO, env=merged, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=check,
        )

    def test_cli_refuses_without_hook_dir(self):
        proc = self._run(["--validate-only"])
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("opt-in required", proc.stderr + proc.stdout)

    def test_cli_validate_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_script(Path(tmp), "cli.sh")
            proc = self._run(["--validate-only", "--hook-dir", tmp])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("NAC_USER_HOOKS_VALID n=1", proc.stdout)
            self.assertIn("NAC_USER_HOOKS_SCRIPT name=cli.sh", proc.stdout)

    def test_cli_validate_example_hooks(self):
        proc = self._run([
            "--validate-only",
            "--hook-dir",
            str(EXAMPLES),
        ])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("NAC_USER_HOOKS_VALID n=2", proc.stdout)
        self.assertIn("NAC_USER_HOOKS_SCRIPT name=01-sem-diag-probe.sh",
                      proc.stdout)
        self.assertIn("NAC_USER_HOOKS_SCRIPT name=02-dbus-hmi-snapshot.sh",
                      proc.stdout)

    def test_cli_prepare_only_lists_members(self):
        with tempfile.TemporaryDirectory() as tmp:
            hook_dir = Path(tmp) / "hooks"
            hook_dir.mkdir()
            _write_script(hook_dir, "prep.sh", "echo prep\n")
            out = Path(tmp) / "hooks.cpio.gz"
            proc = self._run([
                "--prepare-only", "--hook-dir", str(hook_dir),
                "--overlay-out", str(out), "--timeout", "9",
            ])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(out.is_file())
            self.assertIn("prepare_only=1", proc.stdout)
            self.assertIn("NAC_USER_HOOKS_MEMBER nac-full/scripts/nac-user-hooks.sh",
                          proc.stdout)
            self.assertIn("NAC_USER_HOOKS_MEMBER nac-full/scripts/user-hooks/prep.sh",
                          proc.stdout)
            raw = gzip.decompress(out.read_bytes())
            files = _cpio_map(raw)
            self.assertEqual(files["nac-full/scripts/user-hooks/prep.sh"], b"echo prep\n")
            self.assertIn(b"NAC_USER_HOOK_TIMEOUT=9\n",
                          files["nac-full/scripts/user-hooks.env"])

    def test_cli_rejects_symlink_via_validate(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = _write_script(Path(tmp), "real.sh")
            (Path(tmp) / "link.sh").symlink_to(target.name)
            proc = self._run(["--validate-only", "--hook-dir", tmp])
            self.assertNotEqual(proc.returncode, 0)


class GuestRunner(unittest.TestCase):
    def _stage(self, tmp: Path, scripts: dict[str, str]) -> tuple[Path, Path, Path]:
        src = tmp / "src"
        dst = tmp / "dst"
        marker_dir = tmp / "nac-full"
        src.mkdir()
        marker_dir.mkdir()
        (marker_dir / "with-user-hooks").write_text("1\n")
        (marker_dir / "user-hooks.env").write_text(
            "NAC_USER_HOOK_TIMEOUT=5\nNAC_USER_HOOK_REPORT_WAIT=2\n"
        )
        for name, body in scripts.items():
            _write_script(src, name, body)
        return src, dst, marker_dir

    def _run_guest(self, src: Path, dst: Path, marker_dir: Path, extra=None,
                   runner: Path | None = None):
        env = os.environ.copy()
        env.update({
            "NAC_USER_HOOKS_SRC": str(src),
            "NAC_USER_HOOKS_DST": str(dst),
            "NAC_USER_HOOKS_ENV": str(marker_dir / "user-hooks.env"),
            "NAC_USER_HOOKS_MARKER": str(marker_dir / "with-user-hooks"),
            "NAC_USER_HOOKS_ASSUME_REPORT_DONE": "1",
            "NAC_USER_HOOKS_ALLOW_TEST_DST": "1",
            "NAC_USER_HOOKS_NO_CONSOLE": "1",
            "NAC_USER_HOOKS_KEEP_PATH": "1",
            "NAC_USER_HOOK_TIMEOUT_BIN": "/usr/bin/timeout",
        })
        if extra:
            env.update(extra)
        return subprocess.run(
            ["/bin/sh", str(runner or RUNNER)],
            env=env, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )

    def test_runner_executes_scripts_and_emits_markers(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {
                "a_ok.sh": "echo ran-a\nexit 0\n",
                "b_fail.sh": "echo ran-b\nexit 7\n",
            })
            proc = self._run_guest(src, dst, marker)
            out = proc.stdout + proc.stderr
            self.assertIn("NAC_USER_HOOKS_REPORT ready=1 source=assume", out)
            self.assertIn("NAC_USER_HOOK_BEGIN name=a_ok.sh timeout=5", out)
            self.assertIn("NAC_USER_HOOK_END name=a_ok.sh rc=0", out)
            self.assertIn("NAC_USER_HOOK_BEGIN name=b_fail.sh timeout=5", out)
            self.assertIn("NAC_USER_HOOK_END name=b_fail.sh rc=7", out)
            self.assertIn("NAC_USER_HOOKS_DONE n=2 fail=1", out)
            self.assertEqual(proc.returncode, 1)
            self.assertTrue((dst / "a_ok.sh").is_file())

    def test_runner_success_exit_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"ok.sh": "exit 0\n"})
            proc = self._run_guest(src, dst, marker)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("NAC_USER_HOOK_END name=ok.sh rc=0", proc.stdout)
            self.assertIn("NAC_USER_HOOKS_DONE n=1 fail=0", proc.stdout)

    def test_runner_timeout_is_nonzero(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"slow.sh": "sleep 8\n"})
            (marker / "user-hooks.env").write_text(
                "NAC_USER_HOOK_TIMEOUT=1\nNAC_USER_HOOK_REPORT_WAIT=2\n"
            )
            proc = self._run_guest(src, dst, marker)
            out = proc.stdout + proc.stderr
            self.assertIn("NAC_USER_HOOK_BEGIN name=slow.sh timeout=1", out)
            self.assertRegex(out, r"NAC_USER_HOOK_END name=slow.sh rc=[1-9]")
            self.assertNotEqual(proc.returncode, 0)

    def test_runner_refuses_missing_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"ok.sh": "exit 0\n"})
            (marker / "with-user-hooks").unlink()
            proc = self._run_guest(src, dst, marker)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("NAC_USER_HOOKS_FAIL reason=missing_opt_in_marker",
                          proc.stdout + proc.stderr)

    def test_runner_refuses_symlink_script(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"real.sh": "exit 0\n"})
            (src / "alias.sh").symlink_to(src / "real.sh")
            proc = self._run_guest(src, dst, marker)
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("symlink:alias.sh", proc.stdout + proc.stderr)

    def test_runner_refuses_non_ram_dst_without_test_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"ok.sh": "exit 0\n"})
            proc = self._run_guest(src, dst, marker, extra={
                "NAC_USER_HOOKS_ALLOW_TEST_DST": "0",
            })
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("dst_not_ram", proc.stdout + proc.stderr)

    def test_runner_waits_until_report_active(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"ok.sh": "exit 0\n"})
            bindir = tmp_path / "bin"
            bindir.mkdir()
            stub = bindir / "systemctl"
            stub.write_text(
                "#!/bin/sh\n"
                '[ "$*" = "is-active nac-report.service" ] || exit 1\n'
                "echo active\n"
            )
            stub.chmod(0o755)
            proc = self._run_guest(src, dst, marker, extra={
                "NAC_USER_HOOKS_ASSUME_REPORT_DONE": "0",
                "PATH": f"{bindir}:/usr/bin:/bin",
            })
            out = proc.stdout + proc.stderr
            self.assertEqual(proc.returncode, 0, out)
            self.assertIn("source=nac-report.service state=active", out)

    def test_runner_wait_works_when_command_v_cannot_see_externals(self):
        # Reproduce the shipped BusyBox v1.21.1 ash behavior: `command -v`
        # returns 127 even though systemctl exists and is executable. The
        # runner must still query nac-report.service and emit REPORT + END.
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"ok.sh": "exit 0\n"})
            blind = tmp_path / "runner-blind-command.sh"
            blind.write_text("command() { return 127; }\n" + RUNNER.read_text())
            bindir = tmp_path / "bin"
            bindir.mkdir()
            stub = bindir / "systemctl"
            stub.write_text(
                "#!/bin/sh\n"
                '[ "$*" = "is-active nac-report.service" ] || exit 1\n'
                "echo active\n"
            )
            stub.chmod(0o755)
            proc = self._run_guest(src, dst, marker, runner=blind, extra={
                "NAC_USER_HOOKS_ASSUME_REPORT_DONE": "0",
                "PATH": f"{bindir}:/usr/bin:/bin",
            })
            out = proc.stdout + proc.stderr
            self.assertEqual(proc.returncode, 0, out)
            self.assertIn("NAC_USER_HOOKS_REPORT ready=1 "
                          "source=nac-report.service state=active", out)
            self.assertIn("NAC_USER_HOOK_END name=ok.sh rc=0", out)
            self.assertIn("NAC_USER_HOOKS_DONE n=1 fail=0", out)

    def test_runner_uses_guest_busybox_timeout_dash_t_syntax(self):
        # BusyBox v1.21.1 timeout only accepts `-t SECS PROG`; a positional
        # SECS is treated as the program name (rc 127). Use a strict shim that
        # emulates that guest syntax over GNU timeout for the host test.
        host_timeout = shutil.which("timeout") or "/usr/bin/timeout"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"ok.sh": "exit 0\n"})
            bindir = tmp_path / "bin"
            bindir.mkdir()
            shim = bindir / "timeout"
            shim.write_text(
                "#!/bin/sh\n"
                "secs=\n"
                'while [ "$#" -gt 0 ]; do\n'
                '    case "$1" in\n'
                "        -t) secs=$2; shift 2 ;;\n"
                "        -s) shift 2 ;;\n"
                "        *) break ;;\n"
                "    esac\n"
                "done\n"
                'if [ -z "$secs" ]; then\n'
                '    exec "$@"\n'
                "fi\n"
                f'exec {host_timeout} "$secs" "$@"\n'
            )
            shim.chmod(0o755)
            proc = self._run_guest(src, dst, marker, extra={
                "NAC_USER_HOOK_TIMEOUT_BIN": str(shim),
            })
            out = proc.stdout + proc.stderr
            self.assertEqual(proc.returncode, 0, out)
            self.assertIn("NAC_USER_HOOK_BEGIN name=ok.sh timeout=5", out)
            self.assertIn("NAC_USER_HOOK_END name=ok.sh rc=0", out)
            self.assertIn("NAC_USER_HOOKS_DONE n=1 fail=0", out)

    def test_runner_fail_closed_when_report_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src, dst, marker = self._stage(tmp_path, {"ok.sh": "exit 0\n"})
            bindir = tmp_path / "bin"
            bindir.mkdir()
            stub = bindir / "systemctl"
            stub.write_text("#!/bin/sh\necho failed\nexit 3\n")
            stub.chmod(0o755)
            proc = self._run_guest(src, dst, marker, extra={
                "NAC_USER_HOOKS_ASSUME_REPORT_DONE": "0",
                "PATH": f"{bindir}:/usr/bin:/bin",
            })
            self.assertNotEqual(proc.returncode, 0)
            self.assertIn("report_failed", proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
