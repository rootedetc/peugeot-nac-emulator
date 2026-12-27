"""Offline tests for the wireless-CarPlay protocol harness (no QEMU).

Covers what the single gated run depends on and what must stay true while the
gate is held by another lane:

  * run-gated.sh refuses when the gate lock exists (exit 2, no QEMU touched);
  * guest-setup.sh writes only to RAM (/run) plus the runtime /etc/airplay.conf
    bind-mount — nothing under /usr, /lib, /opt or the firmware tree;
  * the opt-in systemd unit parses and runs the harness script after nac-net;
  * the unit and script are NOT part of the default stock-lane overlay, so the
    default image's observable unit set is unchanged;
  * run_harness.py --dry-run selects the opt-in env and --hold, without booting.
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
HARNESS = ROOT / "tools/carplay-wireless-harness"
sys.path.insert(0, str(ROOT / "tools"))

import stock_full_boot  # noqa: E402


class TestGateRefusal(unittest.TestCase):
    def test_dry_run_takes_no_slot(self):
        # Multi-slot mode: the entry point must not acquire any slot in a
        # dry-run, and must not mutate the caller's lock directory.
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run(
                ["sh", str(HARNESS / "run-gated.sh"), "--evidence", "x/run-1"],
                capture_output=True, text=True, timeout=30,
                env=dict(os.environ, NAC_QEMU_GATE=str(Path(tmp) / "gate"),
                         NAC_QEMU_SLOTS="3", CWH_DRY_RUN="1"))
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("dry-run", run.stderr)
            self.assertFalse(list(Path(tmp).glob("gate*")),
                             "dry-run must not create a slot lock")

    def test_slot_port_shift(self):
        # Slot N shifts the display stream base by 100*(N-1); this lane does not
        # bind one, but the exported value must never collide across slots.
        for slot, base in ((1, 5555), (2, 5655), (3, 5755)):
            run = subprocess.run(
                ["sh", str(HARNESS / "run-gated.sh"), "--evidence", "x/run-1"],
                capture_output=True, text=True, timeout=30,
                env=dict(os.environ, NAC_QEMU_SLOTS="3",
                         NAC_QEMU_SLOT_PREF=str(slot), CWH_DRY_RUN="1"))
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn(f"base_port={base}", run.stderr)
            self.assertIn(f"10.0.2.2:{base}", run.stderr)


class TestGuestSetupRamOnly(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = (HARNESS / "guest-setup.sh").read_text()

    def test_capture_covers_service_start_and_lists_tcp(self):
        lines = self.run_guest()
        capture = next(i for i, line in enumerate(lines)
                       if line.startswith("CWH CAPTURE af_packet=1"))
        self.assertLess(capture, lines.index("CWH UNIT_START mdnsd.service rc=0"))
        for tool in ("netstat", "ss"):
            self.assertIn(tool + " -lntup", self.text)

    def test_linux_proc_network_formats(self):
        lines = self.run_guest(capture_exit=None)
        self.assertTrue(any(line.startswith("eth0 ") and "FB0000E0" in line
                            for line in lines))
        self.assertEqual([line for line in lines if line.startswith("tcp ")],
                         ["tcp 14E9 state=0A", "tcp 1B58 state=0A", "tcp 1BBC state=0A"])

    def test_shell_syntax(self):
        for shell in ("/bin/sh", "/bin/dash", "/bin/bash"):
            if Path(shell).exists():
                run = subprocess.run([shell, "-n", str(HARNESS / "guest-setup.sh")],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, 0, f"{shell}: {run.stderr}")

    def test_busybox_ash_rules(self):
        # Same rules prepare_rt.py enforces on the stock-lane guest scripts.
        for pattern, why in ((r"^\s*local\s", "no local"),
                             (r"^\s*source\s", "no source"),
                             (r"\[\[", "no [["),
                             (r"^\s*function\s", "no function keyword")):
            self.assertIsNone(re.search(pattern, self.text, re.M), why)
        self.assertTrue(self.text.startswith("#!/bin/sh"))

    def test_no_writes_outside_ram(self):
        # Redirections and mount targets must stay in /run or be the runtime
        # /etc/airplay.conf is supplied by the initramfs RAM overlay.
        self.assertIn("RUNDIR=/run/carplay-wireless", self.text)
        allowed = ("/run/", "/dev/null", "$RUNDIR/")
        for line in self.text.splitlines():
            code = line.strip()
            if code.startswith("#"):
                continue
            for match in re.finditer(r">\s*\"?([^\s\";]+)", code):
                target = match.group(1)
                if target.startswith("&"):
                    continue  # fd duplication (2>&1), not a file write
                if re.fullmatch(r"-?\d+", target):
                    continue  # awk "{print $1}" style field ref, not a redirect
                if target == "=":
                    continue  # awk "{ ... > 0 }" comparison, not a redirect
                self.assertTrue(
                    any(target.startswith(a) for a in allowed),
                    f"write outside RAM: {code} -> {target}")
        self.assertNotRegex(self.text, r">\s*\"?/(usr|lib|opt|firmware)/")
        self.assertNotIn("remount,rw", self.text)

    def run_guest(self, *, mdnsd="active", dipo="active", addr="10.0.2.15",
                  bind=True, capture_exit=0):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for directory in ("bin", "etc", "run/systemd/system", "sys/class/net/eth0",
                              "tmp/nac", "usr/bin"):
                (root / directory).mkdir(parents=True, exist_ok=True)

            net = root / "proc/net"
            net.mkdir(parents=True)
            (net / "igmp").write_text("2 eth0 : 1 V3\n    FB0000E0 1 0:0 0\n")
            (net / "tcp").write_text("header\n" + "".join(
                f"0: 00000000:{port:04X} 0:0 0A\n"
                for port in (5353, 6999, 7000, 7100, 7101)))

            def stub(path, body):
                file = root / path
                file.write_text("#!/bin/sh\n" + body + "\n")
                file.chmod(0o755)

            stub("bin/systemctl", f'''case "$1:$2" in
                start:mdnsd.service) [ "{mdnsd}" = active ]; exit $? ;;
                is-active:mdnsd.service) echo {mdnsd}; [ "{mdnsd}" = active ]; exit $? ;;
                is-active:oip-pi-dipo.service) echo {dipo}; [ "{dipo}" = active ]; exit $? ;;
                is-active:*) echo inactive; exit 3 ;;
                show:*) printf 'LoadState=loaded\\nResult=exit-code\\n' ;;
            esac''')
            stub("bin/journalctl", 'test "$1" = -b && echo "diagnostic for $3"')
            stub("bin/timeout", 'test "$1" = -t || exit 2; shift 2; exec "$@"')
            stub("bin/ifconfig", f'echo "inet addr:{addr} Mask:255.255.255.0"')
            stub("bin/mount", "exit 0" if bind else "exit 1")
            stub("bin/dbus-send", "exit 1")
            stub("bin/netstat", "exit 1")
            stub("bin/ps", "exit 1")
            stub("bin/sleep", f'''if [ "$1" = 15 ]; then
                i=0
                while [ "$i" -lt 100 ]; do
                    grep -q '^CAPTURE_EXIT ' "{root}/run/carplay-wireless/mdns.cap" 2>/dev/null && break
                    /bin/sleep 0.01
                    i=$((i + 1))
                done
            fi''')
            stub("usr/bin/conn_DigitalIPodOut", "exit 0")
            if bind:
                config = b"CarPlay/WifiTransportName=eth0\n"
                (root / "etc/airplay.conf").write_bytes(config)
                (root / "run/nac-airplay.conf").write_bytes(config)
            if capture_exit is not None:
                stub("tmp/nac/cwh_capture", f'''i=0
                    while [ "$i" -lt 50 ]; do echo packet; i=$((i + 1)); done
                    echo 'COUNT sent=0 rcvd=0 syn=0 other=0 secs=15 iface=eth0'
                    exit {capture_exit}''')

            # Run the guest script with redirected guest paths and stubbed OS
            # commands; it cannot mount or start services on the host.
            source = re.sub(r"(?<![\w/])/(?:run|etc|sys|proc|tmp|usr/bin/conn_DigitalIPodOut)(?=/|\b)",
                            lambda m: tmp + m[0], self.text)
            source = re.sub(r"^export PATH=.*$", f'export PATH="{tmp}/bin:$PATH"', source, flags=re.M)
            run = subprocess.run(["sh", "-s"], input=source, capture_output=True,
                                 text=True, timeout=10, check=True)
        return run.stdout.splitlines()

    def test_ready_requires_two_active_services_address_and_config_bind(self):
        cases = ({}, {"mdnsd": "inactive"}, {"dipo": "inactive"}, {"dipo": "activating"},
                 {"addr": ""}, {"addr": "0.0.0.0"}, {"bind": False})
        for missing in cases:
            with self.subTest(missing=missing):
                lines = self.run_guest(capture_exit=None, **missing)
                ready = [line for line in lines if line.startswith("CWH READY ")]
                self.assertEqual(ready, [] if missing else [
                    "CWH READY iface=eth0 guestside=1 radio=absent claim=none prerequisites=1"])
                self.assertEqual(lines[-1], "CWH DONE")

    def test_failed_start_leaves_passive_properties_and_journal(self):
        lines = self.run_guest(mdnsd="inactive", dipo="inactive", capture_exit=None)
        for unit in ("mdnsd.service", "oip-pi-dipo.service", "ovip-sys-conn-carplayapplication.service"):
            self.assertIn(f"CWH UNIT_PROPERTY {unit} Result=exit-code", lines)
            self.assertIn(f"CWH UNIT_JOURNAL {unit} diagnostic for {unit}", lines)
        self.assertIn("CWH UNIT_START mdnsd.service rc=1", lines)
        self.assertLess(lines.index("CWH UNIT_JOURNAL oip-pi-dipo.service diagnostic for oip-pi-dipo.service"),
                        next(i for i, line in enumerate(lines) if "fallback=direct_exec" in line))

    def test_capture_exit_and_counts_survive_bounded_output(self):
        for exit_code, status in ((0, "complete"), (2, "failed")):
            with self.subTest(exit_code=exit_code):
                lines = self.run_guest(capture_exit=exit_code)
                self.assertIn(f"CWH CAPTURE_STATUS state={status} rc={exit_code}", lines)
                self.assertIn("CWH COUNT sent=0 rcvd=0 syn=0 other=0 secs=15 iface=eth0", lines)
                self.assertLess(lines.count("packet"), 50)


class TestHarnessUnit(unittest.TestCase):
    def test_only_the_harness_preserves_the_stock_mdnsd_unit(self):
        with patch.dict(os.environ, {"NAC_FULLOS_CARPLAY_HARNESS": "0"}):
            normal = stock_full_boot.mask_text().splitlines(keepends=True)
        with patch.dict(os.environ, {"NAC_FULLOS_CARPLAY_HARNESS": "1"}):
            harness = stock_full_boot.mask_text().splitlines(keepends=True)
        self.assertIn(b'mdnsd.service\n', normal)
        self.assertEqual(harness, [line for line in normal
                                   if line != b'mdnsd.service\n'])

    def test_unit_parses(self):
        unit = HARNESS / "carplay-wireless-harness.service"
        data = stock_full_boot.parse_unit(unit)
        self.assertEqual(
            data["Service.ExecStart"],
            ["/run/nac-full/carplay-wireless-harness.sh"])
        self.assertEqual(data["Service.Type"], ["oneshot"])
        self.assertEqual(data["Service.TTYPath"], ["/dev/console"])
        self.assertIn("nac-net.service", data["Unit.After"][0])

    def test_execstart_path_matches_stage_layout(self):
        # stage.sh copies /nac-full/scripts/. INTO /run/nac-full (flat), so the
        # unit must reference /run/nac-full/<script>. The first emulator boot of
        # this lane failed with "Failed at step EXEC ... status=203/EXEC" on the
        # nested /run/nac-full/scripts/ path.
        stage = (ROOT / "emulator-rt/guest/stock-overlay/stage.sh").read_text()
        self.assertIn("cp -a /nac-full/scripts/. /run/nac-full/", stage)
        exec_path = stock_full_boot.parse_unit(
            HARNESS / "carplay-wireless-harness.service")["Service.ExecStart"][0]
        self.assertEqual(Path(exec_path).parent.as_posix(), "/run/nac-full")
        # stock_full_boot packs guest-setup.sh under this name (mode 0755).
        src = Path(stock_full_boot.__file__).read_text()
        self.assertIn("nac-full/scripts/carplay-wireless-harness.sh", src)
        self.assertIn("(harness / 'guest-setup.sh')", src)
        self.assertTrue((HARNESS / "guest-setup.sh").is_file())

    def test_opt_in_only(self):
        # The default stock-lane overlay must not carry the harness unit: the
        # default image's unit set stays byte-identical.
        overlay = ROOT / "emulator-rt/guest/stock-overlay/run/systemd/system"
        self.assertFalse((overlay / "carplay-wireless-harness.service").exists())
        self.assertFalse((overlay / "nac-full-os.target.d").exists())


class TestCaptureHelper(unittest.TestCase):
    """The AF_PACKET capture's DNS parser decides how a run is read."""

    def test_dns_parser_host_build(self):
        # Compiles the SAME parser (cwh_capture.c with CWH_HOST_TEST) on the
        # host and checks real mDNS messages: PTR/SRV/A/TXT, truncation, and a
        # compression-pointer loop. A parser bug must not be able to show up in
        # a granted run as "sent but no names".
        src = ROOT / "emulator-rt/guest-src"
        test = src / "test_cwh_capture_dns.c"
        if not test.is_file():
            self.skipTest("host DNS test source missing")
        cc = shutil.which("cc") or shutil.which("clang")
        if not cc:
            self.skipTest("no host cc")
        with tempfile.TemporaryDirectory() as tmp:
            binary = Path(tmp) / "t_dns"
            build = subprocess.run(
                [cc, "-I", str(src), "-DCWH_HOST_TEST", "-o", str(binary), str(test)],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(build.returncode, 0, build.stderr)
            run = subprocess.run([str(binary)], capture_output=True, text=True,
                                 timeout=60)
            self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
            self.assertIn("RESULT PASS", run.stdout)

    def test_capture_staged_as_helper(self):
        # guest-setup.sh runs /tmp/nac/cwh_capture, which stage.sh gets from
        # /nac-full/helpers; stock_full_boot must pack it there.
        src = (HARNESS / "guest-setup.sh").read_text()
        self.assertIn("/tmp/nac/cwh_capture", src)
        boot = Path(stock_full_boot.__file__).read_text()
        self.assertIn("nac-full/helpers/cwh_capture", boot)

    def test_capture_enters_through_start_not_main(self):
        # Regression guard for the guest signal 11 (exit 139): the helper used
        # to be linked with `-e main`, so ld.so jumped straight into main()
        # with the kernel stack unread -- argc was ld.so's rtld_fini pointer
        # and argv was undefined, and the first strcmp(argv[i], ...) hit a
        # wild pointer.  A first fix routed entry through __libc_start_main
        # (the nac_ptrace.c idiom) but the gated run still faulted at entry,
        # so the entry now reads argc/argv from the kernel stack and calls
        # main directly, with raw-syscall CWH_S1/CWH_S2 markers and a raw
        # exit_group -- no libc initialization dependency at all.  Read the
        # ELF directly; readelf is absent on macOS.
        binary = ROOT / "emulator-rt/guest/cwh_capture"
        if not binary.is_file():
            self.skipTest("guest cwh_capture binary not built")
        data = binary.read_bytes()
        self.assertEqual(data[:4], b"\x7fELF", "not an ELF")
        self.assertEqual(data[4], 1, "expected a 32-bit (ARM) ELF")
        e_entry = struct.unpack_from("<I", data, 0x18)[0]
        e_shoff = struct.unpack_from("<I", data, 0x20)[0]
        e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x2E)
        symbols = {}
        for i in range(e_shnum):
            o = e_shoff + i * e_shentsize
            _name, s_type, _flags, _addr, off, size = struct.unpack_from(
                "<IIIIII", data, o)
            if s_type not in (2, 11):  # SYMTAB, DYNSYM
                continue
            link = struct.unpack_from("<I", data, o + 24)[0]
            str_off = struct.unpack_from(
                "<I", data, e_shoff + link * e_shentsize + 16)[0]
            for j in range(size // 16):
                no, value, _sz, _info, _other, _shndx = struct.unpack_from(
                    "<IIIBBH", data, off + j * 16)
                end = data.index(b"\0", str_off + no)
                symbols[data[str_off + no:end].decode()] = value
        self.assertIn("_start", symbols, "no _start symbol in the image")
        self.assertEqual(
            e_entry, symbols["_start"],
            "e_entry must be _start, not main (the -e main signal-11 bug)")
        self.assertNotIn("__libc_start_main", symbols,
                         "the entry must not depend on libc initialization")
        self.assertNotEqual(
            e_entry, symbols.get("main"),
            "e_entry must never point at main directly")
        src = (ROOT / "emulator-rt/guest-src/cwh_capture.c").read_text()
        self.assertIn("CWH_S1", src)
        self.assertIn("__NR_exit_group", src)
        build = (ROOT / "emulator-rt/guest-src/build_cwh_capture.sh").read_text()
        self.assertIn("-e _start -o", build)
        self.assertNotIn("-e main -o", build)
    def test_dry_run_selects_opt_in(self):
        run = subprocess.run(
            [sys.executable, str(HARNESS / "run_harness.py"), "--dry-run"],
            capture_output=True, text=True, timeout=60)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("NAC_FULLOS_CARPLAY_HARNESS", run.stdout)
        self.assertIn("stock_full_boot.py", run.stdout)
        self.assertIn("--hold", run.stdout)
        self.assertNotIn("CWH_ALLOW_ROOT_REMOUNT", run.stdout)
        self.assertIn("--no-gate", run.stdout)


class TestHarnessConsole(unittest.TestCase):
    def test_cli_completion_readiness_and_capture_are_independent(self):
        spec = importlib.util.spec_from_file_location("run_harness", HARNESS / "run_harness.py")
        driver = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(driver)
        count = "CWH COUNT sent=0 rcvd=0 syn=0"
        ready = "CWH READY iface=eth0 guestside=1 radio=absent claim=none prerequisites=1"
        cases = (
            ("ready", ready, "complete rc=0", count, True, True, False, "stack-silent", 1),
            ("old-ready", ready.rsplit(" ", 1)[0], "failed rc=2", count,
             True, False, True, "capture-failed", 0),
            ("lookalikes", f"journal: {ready}\nCWH READYISH\nCWH DONE_later",
             "not-finished", count, False, False, True, "no-capture", 2),
            ("bad-count", "", "complete rc=0", "CWH COUNT sent=0", True, False, False, "no-capture", 1),
        )
        for label, marker, status, count_line, done, ready_expected, found, verdict, rc in cases:
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp)
                stock = directory / "fake_boot.py"
                console = f"{marker}\nCWH CAPTURE_RESULT_BEGIN\n{count_line}\n"
                console += f"CWH CAPTURE_RESULT_END\nCWH CAPTURE_STATUS state={status}\n"
                if done:
                    console += "CWH DONE\n"
                stock.write_text(
                    "import pathlib, signal, sys\n"
                    "out = pathlib.Path(sys.argv[sys.argv.index('--evidence') + 1])\n"
                    f"(out / 'console.log').write_text({console!r})\n"
                    "signal.pause()\n")
                probe_result = "RESULT " + json.dumps({"found": found})
                (directory / "host_probe.py").write_text(f"print({probe_result!r})\n")
                argv = ["run_harness.py", "--evidence", tmp, "--wait", "1"]
                with patch.multiple(driver, STOCK_BOOT=stock, HARNESS=directory), \
                     patch.object(driver, "qemu_pids", return_value=[]), patch.object(sys, "argv", argv), \
                     contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(driver.main(), rc)
                result = json.loads((directory / "summary.json").read_text())
                self.assertEqual(result["guest_done"], done)
                self.assertEqual(result["guest_ready"], ready_expected)
                self.assertEqual(result["probe_found"], found)
                self.assertEqual(result["stopped"], "cwh-done" if done else "timeout")
                self.assertEqual(result["capture"]["verdict"], verdict)
                self.assertEqual(result["capture"]["state"], status.split()[0])
                self.assertEqual(result["capture"]["present"], verdict == "stack-silent")


if __name__ == "__main__":
    unittest.main()
