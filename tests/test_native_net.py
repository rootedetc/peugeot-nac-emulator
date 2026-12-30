"""Offline tests for native Ethernet in the launcher (--net / NAC_NATIVE_NET=1).

No QEMU boot, no guest, no firmware bytes: every case goes through
``run-native-qemu.sh``'s two offline exits only -- ``--print-config`` (no gate,
no asset scan, no boot) and ``NAC_NATIVE_PRINT_ARGV=1`` (assembles the argv and
stops). For the argv cases the launcher's inputs are stubs in a temp dir
(board-rt.dtb, zImage, the base initrd, zig, dtc, cpio, gzip and a fake
``qemu-system-arm``), so the assertions are about the command line this repo
builds, never about a machine.

What is pinned here:

* the default lane still carries exactly ``-nic none`` (byte-identical argv for
  every existing lane, no netdev, no peer),
* ``--net`` / ``NAC_NATIVE_NET=1`` binds QEMU's only sabrelite NIC model
  (``imx.enet``) to user-mode networking with both IPv4 and IPv6 explicitly on,
  so the guest's eth0 gets 10.0.2.15/24 and an uplink,
* ``NAC_NATIVE_NET_HOSTFWD`` adds host->guest TCP forwards and refuses UDP
  (slirp cannot forward it; mDNS 5353 stays guest-side),
* the resolved lane reports ``net=0|1`` and the NIC spec, and invalid values
  fail closed before any asset work,
* a QEMU built without libslirp (this repo's pinned binary) is reported as
  ``available=0`` for the argv witness and otherwise fails closed with the
  rebuild hint instead of QEMU's terse parser error.
"""
import os
import stat
import subprocess
import tempfile
import textwrap
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
LAUNCHER = REPO / "run-native-qemu.sh"
PREPARE_SH = REPO / "emulator-rt/guest/stock-overlay/prepare.sh"
NET_SH = REPO / "emulator-rt/guest/stock-overlay/net.sh"

NIC_NONE = "NAC_NATIVE_ARGV_NIC -nic none"
NIC_NET = "NAC_NATIVE_ARGV_NIC -nic user,model=imx.enet,ipv4=on,ipv6=on"

# A QEMU stub: `-netdev help` answers the back-end list, everything else is
# accepted silently. `user` present or absent pins the slirp verdict.
QEMU_STUB = """#!/bin/sh
for a in "$@"; do
    if [ "$a" = help ] && [ "$prev" = -netdev ]; then
        printf '%s\\n' __BACKENDS__
        exit 0
    fi
    prev=$a
done
exit 0
"""


def launcher_env(**extra):
    """The launcher's environment without inherited lane knobs."""
    env = {k: v for k, v in os.environ.items()
           if not k.startswith(("NAC_NATIVE_", "NAC_STOCK_"))
           and k not in ("NAC_QEMU", "NAC_ASSETS", "NAC_QEMU_GATE_HELD")}
    env.update(extra)
    return env


def print_config(*args, env_extra=None):
    env = launcher_env(NAC_NATIVE_DISPLAY="none")
    if env_extra:
        env.update(env_extra)
    return subprocess.run(["sh", str(LAUNCHER), *args, "--print-config"],
                          cwd=str(REPO), env=env, capture_output=True,
                          text=True, timeout=120)


class NetLaneConfigTests(unittest.TestCase):
    """--print-config resolves the lane without the gate or an asset scan."""

    def test_default_reports_net_0_and_no_nic_line(self):
        res = print_config("--headless")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertRegex(res.stdout, r"\bnet=0\b")
        self.assertNotIn("NAC_NATIVE_NET ", res.stdout)

    def test_gles_enables_ipv4_host_alias(self):
        args = ("--stock-ui", "--headless", "--net")
        for extra in (("--gles-bridge",), ()):
            res = print_config(*args, *extra)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("ipv4=on,ipv6=on", res.stdout)
            self.assertEqual(res.stdout.count("ipv4=on"), 1)

    def test_minimal_stock_lane_reports_net_0(self):
        res = print_config("--stock-os", "--headless")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertRegex(res.stdout, r"\bnet=0\b")
        self.assertNotIn("NAC_NATIVE_NET ", res.stdout)

    def test_full_lane_arms_the_nic_by_itself(self):
        """The bare interactive lane needs no --net: it gets the slirp peer."""
        res = print_config(env_extra={"NAC_NATIVE_DISPLAY": "",
                                      "DISPLAY": ":0",
                                      "WAYLAND_DISPLAY": ""})
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertRegex(res.stdout, r"\bnet=1\b")
        self.assertRegex(res.stdout, r"\bnet_auto=1\b")
        self.assertIn("NAC_NATIVE_NET nic=user,model=imx.enet,ipv4=on,ipv6=on", res.stdout)
        self.assertIn("auto=1", res.stdout)

    def test_full_lane_opt_outs_are_explicit(self):
        env = {"NAC_NATIVE_DISPLAY": "", "DISPLAY": ":0",
               "WAYLAND_DISPLAY": ""}
        # --no-net and NAC_NATIVE_NET=0 keep `-nic none`
        res = print_config("--no-net", env_extra=env)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertRegex(res.stdout, r"\bnet=0\b")
        self.assertRegex(res.stdout, r"\bnet_auto=0\b")
        self.assertNotIn("NAC_NATIVE_NET ", res.stdout)
        res = print_config(env_extra={**env, "NAC_NATIVE_NET": "0"})
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertRegex(res.stdout, r"\bnet=0\b")
        self.assertRegex(res.stdout, r"\bnet_auto=0\b")
        # an explicit --net on a minimal lane is still exactly one NIC
        res = print_config("--stock-os", "--net")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NAC_NATIVE_NET nic=user,model=imx.enet,ipv4=on,ipv6=on",
                      res.stdout)
        self.assertRegex(res.stdout, r"\bnet_auto=0\b")

    def test_net_flag_and_env_report_net_1(self):
        for args, extra in ((("--net",), None),
                            ((), {"NAC_NATIVE_NET": "1"})):
            res = print_config("--headless", *args, env_extra=extra)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertRegex(res.stdout, r"\bnet=1\b")
            self.assertIn("NAC_NATIVE_NET nic=user,model=imx.enet,ipv4=on,ipv6=on ", res.stdout)

    def test_net_lane_explicitly_enables_ipv4_alongside_ipv6(self):
        """QEMU 11.1.4 slirp drops all IPv4 traffic when only ipv6=on is set."""
        res = print_config("--stock-os", "--net")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("nic=user,model=imx.enet,ipv4=on,ipv6=on", res.stdout)
        self.assertIn("ipv4=on,ipv6=on", res.stdout)

    def test_hostfwd_entries_are_appended_in_order(self):
        for spec in ("tcp::5555-:5555 tcp::2222-:22",
                     "tcp::5555-:5555,tcp::2222-:22"):
            res = print_config("--headless", "--net",
                               env_extra={"NAC_NATIVE_NET_HOSTFWD": spec})
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("hostfwd=tcp::5555-:5555,hostfwd=tcp::2222-:22",
                          res.stdout)

    def test_hostfwd_accepts_a_bound_host_address(self):
        res = print_config("--headless", "--net",
                           env_extra={"NAC_NATIVE_NET_HOSTFWD":
                                      "tcp:127.0.0.1:7000-:7000"})
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("hostfwd=tcp:127.0.0.1:7000-:7000", res.stdout)

    def test_udp_hostfwd_is_refused_with_the_mdns_reason(self):
        res = print_config("--headless", "--net",
                           env_extra={"NAC_NATIVE_NET_HOSTFWD":
                                      "udp::5353-:5353"})
        self.assertEqual(res.returncode, 2)
        self.assertIn("cannot forward UDP", res.stderr)
        self.assertIn("UDP 5353", res.stderr)

    def test_non_tcp_hostfwd_is_refused(self):
        res = print_config("--headless", "--net",
                           env_extra={"NAC_NATIVE_NET_HOSTFWD": "sctp::1-:1"})
        self.assertEqual(res.returncode, 2)
        self.assertIn("needs tcp: entries", res.stderr)

    def test_invalid_net_value_is_refused(self):
        for value in ("2", "on", "-1"):
            res = print_config("--headless", env_extra={"NAC_NATIVE_NET": value})
            self.assertEqual(res.returncode, 2, value)
            self.assertIn("NAC_NATIVE_NET must be 0 or 1", res.stderr)

    def test_unknown_backend_is_refused(self):
        res = print_config("--headless", "--net",
                           env_extra={"NAC_NATIVE_NET_BACKEND": "tap"})
        self.assertEqual(res.returncode, 2)
        self.assertIn("NAC_NATIVE_NET_BACKEND must be user", res.stderr)


class NetLaneArgvTests(unittest.TestCase):
    """The assembled command line, via the offline NAC_NATIVE_PRINT_ARGV exit."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.assets = self.dir / "assets"
        self.stub = self.dir / "stub"
        img = self.assets / "firmware/w4-44.07.33.32/emulator/images"
        for path in (img, self.assets / "emulator-rt/images",
                     self.assets / "tools/zig", self.stub):
            path.mkdir(parents=True, exist_ok=True)
        for name in ("board-rt.dtb", "zImage", "rootfs-sd.img"):
            (img / name).write_text("x")
        (self.assets / "emulator-rt/images/rt-stock-full.cpio.gz").write_text("x")
        # zig writes whatever -o names (the fb0 bridge object/library).
        zig = self.assets / "tools/zig/zig"
        zig.write_text(textwrap.dedent("""\
            #!/bin/sh
            out=
            prev=
            for a in "$@"; do
                if [ "$prev" = -o ]; then out=$a; fi
                prev=$a
            done
            [ -n "$out" ] && printf ELF > "$out"
            exit 0
            """))
        zig.chmod(0o755)
        # dtc is only asked for a .dts/.dtb the print lane never reads.
        (self.stub / "dtc").write_text("#!/bin/sh\nexit 0\n")
        (self.stub / "cpio").write_text(
            "#!/bin/sh\ncase \"$*\" in *-it*) cat ;; *) cat >/dev/null ;; esac\n")
        (self.stub / "gzip").write_text(textwrap.dedent("""\
            #!/bin/sh
            while [ "$#" -gt 0 ]; do
                case "$1" in
                    --) shift; break ;;
                    -) break ;;
                    -*) shift ;;
                    *) break ;;
                esac
            done
            exec cat "$@"
            """))
        for name in ("dtc", "cpio", "gzip"):
            (self.stub / name).chmod(0o755)

    def _qemu(self, backends):
        qemu = self.dir / "qemu-system-arm"
        qemu.write_text(QEMU_STUB.replace("__BACKENDS__", backends))
        qemu.chmod(0o755)
        return qemu

    def _run(self, args=("--stock-os", "--headless"), backends="user\ntap\n",
             **extra):
        env = launcher_env(
            PATH=f"{self.stub}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            NAC_ASSETS=str(self.assets),
            NAC_QEMU=str(self._qemu(backends)),
            NAC_QEMU_GATE_HELD="1",
            NAC_NATIVE_PRINT_ARGV="1",
            NAC_NATIVE_DISPLAY="none")
        env.update(extra)
        return subprocess.run(["sh", str(LAUNCHER), *args],
                              cwd=str(REPO), env=env, capture_output=True,
                              text=True, timeout=300)

    def test_default_lane_keeps_nic_none(self):
        res = self._run(["--stock-os", "--headless"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(NIC_NONE, res.stdout)
        self.assertNotIn("user,model=imx.enet", res.stdout)
        # Nothing else may carry a -nic: one NIC selection per boot.
        argv_bytes = res.stdout
        self.assertEqual(argv_bytes.count("NAC_NATIVE_ARGV_NIC "), 1)

    def test_headless_full_lane_keeps_nic_none(self):
        """A headless full lane never invents a netdev (smoke/test byte parity)."""
        res = subprocess.run(["sh", str(LAUNCHER), "--headless",
                              "--print-config"], cwd=str(REPO),
                             env=launcher_env(NAC_NATIVE_DISPLAY="none"),
                             capture_output=True, text=True, timeout=120)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertRegex(res.stdout, r"\bnet=0\b")
        self.assertRegex(res.stdout, r"\bnet_auto=0\b")

    def test_net_lane_binds_imx_enet(self):
        res = self._run(["--stock-os", "--headless", "--net"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(NIC_NET, res.stdout)
        self.assertNotIn(NIC_NONE, res.stdout)
        # The back end exists in this stub, so no available=0 verdict.
        self.assertNotIn("available=0", res.stderr)

    def test_net_lane_carries_hostfwd(self):
        res = self._run(["--stock-os", "--headless", "--net"],
                        NAC_NATIVE_NET_HOSTFWD="tcp::5555-:5555")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NIC -nic user,model=imx.enet,ipv4=on,ipv6=on,hostfwd=tcp::5555-:5555",
                      res.stdout)

    def test_missing_slirp_fails_closed_with_the_rebuild_hint(self):
        env_extra = dict(NAC_NATIVE_NET="1")
        qemu = self._qemu("tap\nsocket\n")
        env = launcher_env(
            PATH=f"{self.stub}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            NAC_ASSETS=str(self.assets), NAC_QEMU=str(qemu),
            NAC_QEMU_GATE_HELD="1", NAC_NATIVE_DISPLAY="none", **env_extra)
        res = subprocess.run(["sh", str(LAUNCHER), "--stock-os", "--headless"],
                             cwd=str(REPO), env=env, capture_output=True,
                             text=True, timeout=300)
        self.assertEqual(res.returncode, 2)
        self.assertIn("no 'user' network backend", res.stderr)
        self.assertIn("libslirp", res.stderr)

    def test_missing_slirp_still_prints_argv_for_the_witness(self):
        res = self._run(["--stock-os", "--headless", "--net"],
                        backends="tap\nsocket\n")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn(NIC_NET, res.stdout)
        self.assertIn("available=0", res.stderr)

    def test_missing_slirp_degrades_the_automatic_default(self):
        """A QEMU without libslirp still boots the full lane, minus the NIC.

        The degrade branch only runs on a real interactive boot (it probes the
        pinned binary), so this pins the contract in the launcher text: the
        automatic default is marked, never fatal, and an explicit --net keeps
        the fail-closed hint above.
        """
        text = LAUNCHER.read_text()
        self.assertIn('net_auto=1', text)
        self.assertIn('state=skipped reason=no-$net_backend-backend', text)


class NetLaneStructureTests(unittest.TestCase):
    """The launcher must never carry two NIC selections or a stray -nic none."""

    def test_final_command_uses_the_resolved_spec(self):
        text = LAUNCHER.read_text()
        self.assertIn('-nic "$net_nic_spec"', text)
        self.assertNotIn("-nic none \"$@\"", text)
        # Default spec is still the literal `none`.
        self.assertIn("net_nic_spec=none", text)

    def test_script_parses(self):
        proc = subprocess.run(["sh", "-n", str(LAUNCHER)],
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


class GuestSlirpEgressTests(unittest.TestCase):
    """Offline checks for SLIRP default route and DNS resolver in guest overlay."""

    def _run_egress_block(self, script_path: Path, *, sbin_ip_rc=0,
                          busybox_ip_rc=0, sbin_route_rc=0,
                          busybox_route_rc=0, route_del_rc=0,
                          dangling_var_run=False):
        text = script_path.read_text()
        if script_path == PREPARE_SH:
            start = text.index("eth_rc=$?")
            end = text.index("# ---- stock system bus")
            block = "eth_rc=0\n" + text[start + len("eth_rc=$?"):end]
        else:
            start = text.index("route_rc=1")
            end = text.index("exit 0", start)
            block = "i=0\n" + text[start:end]

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sbin = root / "sbin"
            bin_ = root / "bin"
            var = root / "var"
            var_run = var / "run"
            log = root / "calls.log"
            sbin.mkdir()
            bin_.mkdir()
            if dangling_var_run:
                var.mkdir()
                var_run.symlink_to("volatile/run")

            def write_stub(path: Path, body: str):
                path.write_text("#!/bin/sh\n" + body)
                path.chmod(0o755)

            write_stub(sbin / "ip",
                       f'echo "sbin/ip $*" >> "{log}"\nexit {sbin_ip_rc}\n')
            write_stub(sbin / "route",
                       f'echo "sbin/route $*" >> "{log}"\n'
                       f'if [ "$1" = del ]; then exit {route_del_rc}; fi\n'
                       f'exit {sbin_route_rc}\n')
            write_stub(bin_ / "busybox",
                       f'cmd="$1"; shift\n'
                       f'echo "busybox/$cmd $*" >> "{log}"\n'
                       f'case "$cmd" in\n'
                       f'  ip) exit {busybox_ip_rc} ;;\n'
                       f'  route) [ "$1" = del ] && exit {route_del_rc}; exit {busybox_route_rc} ;;\n'
                       f'  *) exit 1 ;;\n'
                       f'esac\n')

            rewritten = (block
                         .replace("/sbin/ip", str(sbin / "ip"))
                         .replace("/sbin/route", str(sbin / "route"))
                         .replace("/bin/busybox", str(bin_ / "busybox"))
                         .replace("/var/run", str(var_run))
                         .replace("/var/$var_run_target", f"{var}/$var_run_target"))
            # Use restrictive umask to prove explicit chmod 0644.
            res = subprocess.run(["sh", "-c", f"set -u\numask 077\n{rewritten}"],
                                 capture_output=True, text=True, timeout=30)
            calls = log.read_text().splitlines() if log.exists() else []
            resolv = var_run / "resolv.conf"
            resolv_text = resolv.read_text() if resolv.exists() else None
            resolv_mode = stat.S_IMODE(resolv.stat().st_mode) if resolv.exists() else None
            return res, calls, resolv_text, resolv_mode

    def test_guest_scripts_parse(self):
        for script in (PREPARE_SH, NET_SH):
            with self.subTest(script=script.name):
                proc = subprocess.run(["sh", "-n", str(script)],
                                      capture_output=True, text=True)
                self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_stage_compat_overlay_refreshes_prepare_and_net(self):
        compat = (REPO / "tools/stage_compat_overlay.py").read_text()
        self.assertIn('("prepare.sh", "scripts/prepare.sh")', compat)
        self.assertIn('("net.sh", "scripts/net.sh")', compat)

    def test_guest_scripts_preserve_markers_and_configure_route_and_dns(self):
        prep = PREPARE_SH.read_text()
        self.assertIn('NAC_FULLOS_PREPARE_NET eth0_rc=$eth_rc host=10.0.2.2', prep)
        net = NET_SH.read_text()
        self.assertIn('NAC_FULLOS_NET_READY iface=eth0 addr=10.0.2.15 gateway=10.0.2.2 waited=${i}s', net)

        for script in (PREPARE_SH, NET_SH):
            text = script.read_text()
            with self.subTest(script=script.name):
                self.assertIn("/sbin/ip route replace default via 10.0.2.2 dev eth0", text)
                self.assertIn("/bin/busybox ip route replace default via 10.0.2.2 dev eth0", text)
                self.assertIn("/sbin/route del default", text)
                self.assertIn("/bin/busybox route del default", text)
                self.assertIn("/sbin/route add default gw 10.0.2.2 dev eth0", text)
                self.assertIn("/bin/busybox route add default gw 10.0.2.2 dev eth0", text)
                self.assertIn("mkdir -p /var/run", text)
                self.assertIn("nameserver 10.0.2.3\\n", text)
                self.assertIn("chmod 0644 /var/run/resolv.conf", text)

    def test_ip_route_replace_succeeds_and_writes_resolv_conf_0644(self):
        for script in (PREPARE_SH, NET_SH):
            with self.subTest(script=script.name):
                res, calls, resolv_text, resolv_mode = self._run_egress_block(script)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(calls, ["sbin/ip route replace default via 10.0.2.2 dev eth0"])
                self.assertEqual(resolv_text, "nameserver 10.0.2.3\n")
                self.assertEqual(resolv_mode, 0o644)
                self.assertIn("route_rc=0 dns_rc=0", res.stdout)

    def test_busybox_ip_fallback(self):
        for script in (PREPARE_SH, NET_SH):
            with self.subTest(script=script.name):
                res, calls, resolv_text, resolv_mode = self._run_egress_block(
                    script, sbin_ip_rc=127, busybox_ip_rc=0)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(calls, [
                    "sbin/ip route replace default via 10.0.2.2 dev eth0",
                    "busybox/ip route replace default via 10.0.2.2 dev eth0",
                ])
                self.assertEqual(resolv_text, "nameserver 10.0.2.3\n")
                self.assertEqual(resolv_mode, 0o644)
                self.assertIn("route_rc=0 dns_rc=0", res.stdout)

    def test_route_fallback_is_idempotent_when_del_fails(self):
        for script in (PREPARE_SH, NET_SH):
            with self.subTest(script=script.name):
                res, calls, resolv_text, resolv_mode = self._run_egress_block(
                    script, sbin_ip_rc=1, busybox_ip_rc=1,
                    sbin_route_rc=1, busybox_route_rc=0, route_del_rc=1)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(calls, [
                    "sbin/ip route replace default via 10.0.2.2 dev eth0",
                    "busybox/ip route replace default via 10.0.2.2 dev eth0",
                    "sbin/route del default",
                    "busybox/route del default",
                    "sbin/route add default gw 10.0.2.2 dev eth0",
                    "busybox/route add default gw 10.0.2.2 dev eth0",
                ])
                self.assertEqual(resolv_text, "nameserver 10.0.2.3\n")
                self.assertEqual(resolv_mode, 0o644)
                self.assertIn("route_rc=0 dns_rc=0", res.stdout)

    def test_dangling_var_run_symlink_is_resolved_before_writing_resolv(self):
        """Stock readwrite-data.tar.gz extracts ./var/run -> volatile/run."""
        for script in (PREPARE_SH, NET_SH):
            with self.subTest(script=script.name):
                res, _, resolv_text, resolv_mode = self._run_egress_block(
                    script, dangling_var_run=True)
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(resolv_text, "nameserver 10.0.2.3\n")
                self.assertEqual(resolv_mode, 0o644)
                self.assertIn("route_rc=0 dns_rc=0", res.stdout)


if __name__ == "__main__":
    unittest.main()
