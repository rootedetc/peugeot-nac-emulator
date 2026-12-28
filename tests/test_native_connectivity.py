"""Offline tests for the native-stock connectivity mocks (Phone/BT + WiFi).

No QEMU, no firmware write, no network. Tests cover:
  * the saved phone-plugin and WiFi-manager provider sources and their hardware
    build recipes (the host WiFi recorder test runs the shared translation
    unit against the shipped contract; the phone provider contract is pinned
    from the source + host syntax check);
  * the opt-in connectivity overlay cpio: helpers, scripts, units/drop-ins,
    generated EnvironmentFile values and the hardware-only mask override
    (including preserving a gal-shim mask that unmasks wayland.service);
  * the wrapper scripts' real launch/ready/re-own behaviour against stub
    D-Bus/busybox commands;
  * the report/probe wiring and the launcher knob.
"""
from __future__ import annotations

import gzip
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import native_connectivity_mocks as mocks  # noqa: E402
import stock_full_boot as stock  # noqa: E402

CONN = REPO / "emulator-rt/guest/stock-overlay/connectivity"
SCRIPTS = CONN / "scripts"
LAUNCHER = REPO / "run-native-qemu.sh"


def _cpio_map(raw: bytes) -> dict[str, bytes]:
    return {r["name"]: r["body"] for r in stock.cpio_parse(raw)
            if r["name"] != "TRAILER!!!"}


def _synthetic_mask_cpio(mask: str) -> bytes:
    builder = stock.Builder()
    builder.add_file("nac-full/mask.list", mask.encode(), 0o644)
    return gzip.compress(builder.finish(), mtime=0)


class OverlayContents(unittest.TestCase):
    def test_overlay_packs_helpers_scripts_units_and_env(self):
        env = {"NAC_STOCK_PHONE_MOCK_MODE": "no-phone"}
        raw = mocks.overlay(b"PHONE", b"WIFI", env=env, base_mask="# base\n")
        files = _cpio_map(raw)
        for name in (
            "nac-full/helpers/libNacPhoneMock.so",
            "nac-full/helpers/libNacWifiMock.so",
            "nac-full/scripts/nac-phone-mock.sh",
            "nac-full/scripts/nac-wifi-mock.sh",
            "nac-full/scripts/wait-connectivity-provider.sh",
            "nac-full/scripts/connectivity-probe.sh",
            "nac-full/scripts/phone.env",
            "nac-full/scripts/wifi.env",
            "nac-full/scripts/with-connectivity-mocks",
            "nac-full/run/systemd/system/nac-mock-phone.service",
            "nac-full/run/systemd/system/nac-mock-wifi.service",
            "nac-full/run/systemd/system/nac-connectivity-apps.service",
            "nac-full/scripts/start-connectivity-apps.sh",
            "nac-full/scripts/seed-connectivity-features.sh",
            "nac-full/run/systemd/system/nac-full-os.target.wants/nac-connectivity-apps.service",
            "nac-full/run/systemd/system/ovip-sys-conn-phone-app.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/ovip-sys-conn-internet-app.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/ovip-sys-conn-carplayapplication.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/oip-pi-telephonyservice.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/hfc.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/oip-pi-mirrorlink.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/ovip-sys-mirrorlink.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/ovip-sys-brw-webbrowser.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/oip-pi-androidauto.service.d/zz-nac-connectivity.conf",
            "nac-full/run/systemd/system/ovip-sys-connsrv-androidauto.service.d/zz-nac-connectivity.conf",
            "nac-full/mask.list",
        ):
            self.assertIn(name, files, name)
        self.assertEqual(files["nac-full/helpers/libNacPhoneMock.so"], b"PHONE")
        self.assertEqual(files["nac-full/helpers/libNacWifiMock.so"], b"WIFI")
        phone_env = files["nac-full/scripts/phone.env"].decode()
        self.assertIn("NAC_PHONE_MOCK_MODE=no-phone\n", phone_env)
        self.assertIn("NAC_PHONE_MOCK_SO=/tmp/nac/libNacPhoneMock.so\n", phone_env)
        wifi_env = files["nac-full/scripts/wifi.env"].decode()
        self.assertIn("NAC_WIFI_MOCK=1\n", wifi_env)
        self.assertIn("NAC_WIFI_MOCK_REOWN=1\n", wifi_env)
        self.assertIn(
            "NAC_WIFI_MOCK_REOWN_APP_NAME=com.ovip.hmi.internet.InternetDataService\n",
            wifi_env)

    def test_final_mask_follows_persist_member_in_concatenated_archive(self):
        persist_mask = "# persistence and Wayland units unmasked\n"
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "combined.cpio.gz"
            archive.write_bytes(
                _synthetic_mask_cpio("Data-mnt-wt.service\nwayland.service\n")
                + _synthetic_mask_cpio(persist_mask))
            mask = mocks.mask_text([archive], env={})
        self.assertIn(persist_mask, mask)
        self.assertNotIn("Data-mnt-wt.service", mask)
        self.assertNotIn("wayland.service", mask)
        self.assertIn("connman.service", mask)
        self.assertIn("bluetooth.service", mask)

    def test_env_knobs_are_validated_and_forwarded(self):
        env = {
            "NAC_STOCK_PHONE_MOCK_MODE": "paired",
            "NAC_STOCK_PHONE_MOCK_NAME": "Fixture Phone",
            "NAC_STOCK_PHONE_MOCK_DEVICE_CONNECTION": "3",
            "NAC_STOCK_PHONE_MOCK_ACTIVATION": "1",
            "NAC_STOCK_WIFI_MOCK_REOWN": "0",
            "NAC_STOCK_WIFI_MOCK_READY_CODE": "24",
        }
        phone = mocks.phone_env(env).decode()
        self.assertIn("NAC_PHONE_MOCK_NAME=Fixture Phone\n", phone)
        self.assertIn("NAC_PHONE_MOCK_DEVICE_CONNECTION=3\n", phone)
        paired_default = mocks.phone_env(
            {"NAC_STOCK_PHONE_MOCK_MODE": "paired"}).decode()
        self.assertIn("NAC_PHONE_MOCK_DEVICE_CONNECTION=3\n", paired_default)
        self.assertIn("NAC_PHONE_MOCK_ACTIVATION=1\n", phone)
        wifi = mocks.wifi_env(env).decode()
        self.assertIn("NAC_WIFI_MOCK_REOWN=0\n", wifi)
        self.assertIn("NAC_WIFI_MOCK_READY_CODE=24\n", wifi)
        for bad in (
            {"NAC_STOCK_PHONE_MOCK_MODE": "off"},
            {"NAC_STOCK_PHONE_MOCK_WAIT": "0"},
            {"NAC_STOCK_PHONE_MOCK_DEVICE_CONNECTION": "256"},
            {"NAC_STOCK_WIFI_MOCK_REOWN": "yes"},
            {"NAC_STOCK_WIFI_MOCK_WAIT": "1801"},
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(SystemExit):
                    mocks.render_env(bad)

    def test_hardware_only_masks_and_gal_shim_preservation(self):
        base = mocks.base_mask_text([Path(
            REPO / "emulator-rt/guest/stock-overlay/mask.list")])
        self.assertIn("\nwayland.service\n", base + "\n")
        # Synthetic gal-shim mask: wayland.service removed, as the real overlay
        # does so winston can own /dev/fb0.
        gal_mask = "\n".join(
            line for line in base.splitlines()
            if line.strip() != "wayland.service") + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            base_initrd = Path(tmp) / "base.cpio.gz"
            gal_initrd = Path(tmp) / "gal.cpio.gz"
            base_initrd.write_bytes(_synthetic_mask_cpio(base))
            gal_initrd.write_bytes(_synthetic_mask_cpio(gal_mask))
            text = mocks.mask_text([base_initrd, gal_initrd], env={})
            units = {line.strip() for line in text.splitlines()
                     if line.strip() and not line.startswith("#")}
            self.assertNotIn("wayland.service", units)
            for unit in ("connman.service", "wifi.service",
                         "csr_powerup.service", "bluetooth.service",
                         "conn_recovery@.service"):
                self.assertIn(unit, units, unit)
            self.assertEqual(text.count("\nconnman.service\n"), 1)
            # A virtual HCI responder keeps the real BT unit unmasked.
            bt_text = mocks.mask_text([base_initrd, gal_initrd],
                                      env={"NAC_NATIVE_BT_HCI": "1"})
            bt_units = {line.strip() for line in bt_text.splitlines()
                        if line.strip() and not line.startswith("#")}
            self.assertNotIn("bluetooth.service", bt_units)
            self.assertIn("connman.service", bt_units)

    def test_overlay_scripts_are_syntax_clean_and_dropins_have_no_execstart(self):
        for script in sorted(SCRIPTS.glob("*.sh")):
            proc = subprocess.run(["/bin/sh", "-n", str(script)],
                                  capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, f"{script.name}: {proc.stderr}")
        for conf in sorted((CONN / "run/systemd/system").rglob("*.conf")):
            text = conf.read_text()
            self.assertNotIn("ExecStart=", text, conf.name)
            self.assertNotIn("User=", text, conf.name)
        # Phone/internet app drop-ins order the mocks and relax only TCG limits.
        phone = (CONN / "run/systemd/system/"
                 "ovip-sys-conn-phone-app.service.d/zz-nac-connectivity.conf").read_text()
        self.assertIn("Wants=nac-mock-phone.service oip-pi-telephonyservice.service", phone)
        self.assertIn("After=nac-mock-phone.service oip-pi-telephonyservice.service", phone)
        internet = (CONN / "run/systemd/system/"
                    "ovip-sys-conn-internet-app.service.d/zz-nac-connectivity.conf").read_text()
        self.assertIn("Wants=nac-mock-wifi.service", internet)
        self.assertIn("After=nac-mock-wifi.service", internet)
        carplay = (CONN / "run/systemd/system/"
                   "ovip-sys-conn-carplayapplication.service.d/"
                   "zz-nac-connectivity.conf").read_text()
        self.assertIn("Wants=nac-carplay-dipo.service oip-pi-dipo.service",
                      carplay)
        self.assertIn(
            "After=nac-carplay-dipo.service oip-pi-dipo.service "
            "ovip-sys-hmi-uifwkmasterprocess.service "
            "ovip-sys-hmi-uifwkappprocess.service nac-broker.service",
            carplay)
        probe = (SCRIPTS / "connectivity-probe.sh").read_text()
        self.assertIn("NAC_CONNECTIVITY_INTERNET ", probe)
        self.assertIn("NAC_CONNECTIVITY_INTERNET_DLT ", probe)
        self.assertIn("com.ovip.hmi.internet.InternetDataService", probe)
        self.assertIn("com.wifiapp.service.dbus", probe)
        start = (SCRIPTS / "start-connectivity-apps.sh").read_text()
        self.assertIn("ovip-sys-conn-carplayapplication.service", start)
        self.assertIn("oip-pi-mirrorlink.service", start)
        self.assertIn("ovip-sys-brw-webbrowser.service", start)
        self.assertIn("oip-pi-androidauto.service", start)
        self.assertIn("seed-connectivity-features.sh", start)
        self.assertIn("UIFWK_NAME=com.ovip.uifwk.internalApplicationService", start)
        seed = (SCRIPTS / "seed-connectivity-features.sh").read_text()
        for key in (
            "ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000",
            "ERG_OVIP_EEN_BTEL_AAP_ON_OFF_000",
            "ERG_DUZ_BTEL_DIAG_ML_ON_OFF_000",
            "ERG_OVIP_BZ3_BTEL_ATT_DG_INTERNET_000",
        ):
            self.assertIn(key, seed, key)
        self.assertIn("reason=already_seeded", seed)
        self.assertIn("NAC_CONNECTIVITY_APPS_STAGGER_S", start)
        probe = (SCRIPTS / "connectivity-probe.sh").read_text()
        self.assertIn("com.contiautomotive.MirrorLink", probe)
        self.assertIn("GetPhoneName", probe)
        self.assertIn("GetBattery", probe)
        self.assertIn("NAC_CONNECTIVITY_PHONE_CALL", probe)
        conn_apps = (CONN / "run/systemd/system/"
                     "nac-connectivity-apps.service").read_text()
        after_lines = [line for line in conn_apps.splitlines()
                       if line.startswith("After=")]
        self.assertTrue(after_lines)
        self.assertIn("nac-broker.service", after_lines[0].split("=", 1)[1].split())
        self.assertIn("Before=nac-report.service", conn_apps)
        # Verify no ordering cycle back from nac-broker.service.
        broker_unit = (REPO / "emulator-rt/guest/stock-overlay/run/systemd/"
                       "system/nac-broker.service").read_text()
        for forbidden in ("nac-connectivity-apps.service",
                          "ovip-sys-conn-internet-app.service",
                          "ovip-sys-conn-carplayapplication.service",
                          "ovip-sys-conn-phone-app.service"):
            self.assertNotIn(forbidden, broker_unit)

    def test_carplay_and_connectivity_ordering_has_no_cycles(self):
        # Build directed edges (earlier -> later) from every relevant unit
        # file and overlay drop-in (including the generated S3 drop-in).
        overlay_sys = REPO / "emulator-rt/guest/stock-overlay/run/systemd/system"
        conn_sys = CONN / "run/systemd/system"
        unit_files = [
            ("ovip-sys-conn-carplayapplication.service",
             (overlay_sys / "ovip-sys-conn-carplayapplication.service").read_text()),
            ("ovip-sys-conn-carplayapplication.service",
             (overlay_sys / "ovip-sys-conn-carplayapplication.service.d/zz-nac-qemu.conf").read_text()),
            ("ovip-sys-conn-carplayapplication.service",
             (conn_sys / "ovip-sys-conn-carplayapplication.service.d/zz-nac-connectivity.conf").read_text()),
            ("nac-carplay-dipo.service",
             (overlay_sys / "nac-carplay-dipo.service").read_text()),
            ("oip-pi-dipo.service",
             (overlay_sys / "oip-pi-dipo.service.d/zz-nac-qemu.conf").read_text()),
            ("nac-broker.service",
             (overlay_sys / "nac-broker.service").read_text()),
            ("nac-connectivity-apps.service",
             (conn_sys / "nac-connectivity-apps.service").read_text()),
            ("nac-report.service",
             (overlay_sys / "nac-report.service").read_text()),
            ("nac-mock-wifi.service",
             (conn_sys / "nac-mock-wifi.service").read_text()),
            ("ovip-sys-conn-internet-app.service",
             (conn_sys / "ovip-sys-conn-internet-app.service.d/zz-nac-connectivity.conf").read_text()),
        ]
        # Include the generated zz-s3.conf bytes from stock_full_boot.
        from unittest.mock import Mock
        builder = Mock()
        stock.add_carplay_unit(builder, {
            "NAC_FULLOS_CARPLAY_UNIT": "1",
            "NAC_FULLOS_CARPLAY_S3": "1",
        })
        for call in builder.add_file.call_args_list:
            if call.args[0].endswith("zz-s3.conf"):
                unit_files.append(("ovip-sys-conn-carplayapplication.service",
                                   call.args[1].decode()))
        for app_unit in ("ovip-sys-hmi-uifwkmasterprocess.service",
                         "ovip-sys-hmi-uifwkappprocess.service"):
            dropin = overlay_sys / f"{app_unit}.d/zz-nac-qemu.conf"
            if dropin.is_file():
                unit_files.append((app_unit, dropin.read_text()))

        edges: dict[str, set[str]] = {}
        for unit, text in unit_files:
            section = ""
            for raw in text.splitlines():
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if line.startswith("[") and line.endswith("]"):
                    section = line[1:-1]
                    continue
                if section != "Unit" or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                targets = val.split()
                if key == "After":
                    for earlier in targets:
                        edges.setdefault(earlier, set()).add(unit)
                elif key == "Before":
                    for later in targets:
                        edges.setdefault(unit, set()).add(later)

        # CarPlay must depend on DIPO + master + UIAP + broker.
        carplay_before = {u for u, later in edges.items()
                          if "ovip-sys-conn-carplayapplication.service" in later}
        for req in ("nac-carplay-dipo.service",
                    "oip-pi-dipo.service",
                    "ovip-sys-hmi-uifwkmasterprocess.service",
                    "ovip-sys-hmi-uifwkappprocess.service",
                    "nac-broker.service"):
            self.assertIn(req, carplay_before)

        # DFS cycle check across the entire collected graph.
        state: dict[str, int] = {}

        def dfs(node: str, trail: list[str]) -> None:
            st = state.get(node, 0)
            if st == 1:
                self.fail(f"systemd ordering cycle: {' -> '.join(trail + [node])}")
            if st == 2:
                return
            state[node] = 1
            for nxt in sorted(edges.get(node, ())):
                dfs(nxt, trail + [node])
            state[node] = 2

        for node in sorted(edges):
            dfs(node, [])

    def test_report_runs_the_probe_and_reports_names(self):
        report = (REPO / "emulator-rt/guest/stock-overlay/report.sh").read_text()
        self.assertIn("/run/nac-full/connectivity-probe.sh", report)
        for name in ("com.contiautomotive.PhonePlugin_BT",
                     "com.contiautomotive.TelephonyService",
                     "com.ovip.hmi.PhoneService",
                     "com.contiautomotive.WIFI.MgrService",
                     "com.wifiapp.service.dbus"):
            self.assertIn(f"bus_check {name}", report)
        for unit in ("nac-mock-phone.service", "nac-mock-wifi.service",
                     "ovip-sys-conn-phone-app.service",
                     "ovip-sys-conn-internet-app.service",
                     "oip-pi-telephonyservice.service"):
            self.assertIn(unit, report)
        # The launcher appends the connectivity overlay last so its mask.list
        # wins over the persist cpio's mask.list copy (which otherwise removes
        # the hardware-only masks again).
        launcher = LAUNCHER.read_text()
        self.assertIn('cat "$tmp/boot.img" "$connectivity_cpio"', launcher)
        self.assertLess(launcher.index('if [ -n "$vuc_cpio" ]'),
                        launcher.index('if [ -n "$connectivity_cpio" ]'))


class ProviderSourceContract(unittest.TestCase):
    def test_phone_provider_contract_pins(self):
        src = (REPO / "emulator-rt/guest-src/nac_phone_mock.c").read_text()
        for token in (
            "#define PHONE_NAME \"com.contiautomotive.PhonePlugin_BT\"",
            "#define PHONE_PATH \"/com/contiautomotive/PhonePlugin_BT/PPObject\"",
            "com.contiautomotive.PhonePlugin.Plugin",
            "com.contiautomotive.PhonePlugin.Phone",
            "com.contiautomotive.PhonePlugin.Audio",
            "com.contiautomotive.PhonePlugin.BasicCall",
            "com.contiautomotive.PhonePlugin.ThreeWayCall",
            "com.contiautomotive.PhonePlugin.Apple",
            "NAC_PHONE_MOCK_NAME_OWNED",
            "NAC_PHONE_MOCK_SET_ACTIVATION",
        ):
            self.assertIn(token, src)
        for member in ("SetActivation", "GetActivation", "GetDeviceConnection",
                       "GetPhoneName", "GetBattery", "GetSignalStrength",
                       "GetOperatorName", "GetSubscriber", "GetAll"):
            self.assertIn(f'cstreq(member, "{member}")', src, member)
        self.assertIn('cstreq(mode, "paired")', src)
        self.assertIn("g_paired = active ? 1 : 0;", src)
        self.assertIn("NAC_PHONE_MOCK_BATTERY", src)
        self.assertIn("NAC_PHONE_MOCK_SIGNAL", src)
        self.assertIn("NAC_PHONE_MOCK_PROMOTE", src)
        self.assertIn("k_device_connection_inactive", src)
        self.assertIn("k_device_connection_connected = 3", src)
        # 1 Hz re-announce of an unchanged connected value stormed the bus
        # and made TelephonyService skip GetPhoneName.
        self.assertNotIn("g_client_seen && tick % 5", src)
        self.assertIn('announce_plugin_state(conn, "connect"', src)
        self.assertIn("if (g_paired && !g_promoted)", src)
        self.assertIn('emit_signal_int(conn, IFACE_PLUGIN, "ActivationChanged"', src)
        code = src.split("*/", 1)[1]
        for banned in ("PhoneApplication", "system(", "execv", "fork("):
            self.assertNotIn(banned, code)

    def test_wifi_provider_contract_pins(self):
        src = (REPO / "emulator-rt/guest-src/nac_wifi_mock.c").read_text()
        for token in (
            "#define WIFI_NAME \"com.contiautomotive.WIFI.MgrService\"",
            "#define WIFI_PATH \"/com/contiautomotive/WIFI/WIFIObject\"",
            "#define WIFI_IFACE \"com.contiautomotive.WIFIManager\"",
            "{ \"GetStatus\",",
            "{ \"Enable\",",
            "{ \"Disable\",",
            "{ \"DiagnosticsRead\",",
            "{ \"GetVersion\",",
            "{ \"ApReadConfig\",",
            "NAC_WIFI_MOCK_NAME_OWNED",
        ):
            self.assertIn(token, src)
        code = src.split("*/", 1)[1]
        for banned in ("InternetApplication", "system(", "execv", "fork("):
            self.assertNotIn(banned, code)

    def test_host_wifi_recorder_suite_passes(self):
        proc = subprocess.run(["sh", str(REPO / "tests/test_wifi_mock.sh")],
                              cwd=str(REPO), capture_output=True, text=True,
                              timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("checks passed", proc.stdout)

    def test_host_phone_recorder_suite_passes(self):
        proc = subprocess.run(["sh", str(REPO / "tests/test_phone_mock.sh")],
                              cwd=str(REPO), capture_output=True, text=True,
                              timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("checks passed", proc.stdout)

    def test_guest_sources_host_syntax_check(self):
        for script in ("build_phone_mock.sh", "build_wifi_mock.sh"):
            proc = subprocess.run(
                ["sh", str(REPO / "emulator-rt/guest-src" / script), "hostcheck"],
                cwd=str(REPO), capture_output=True, text=True, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn("host syntax check OK", proc.stdout)


class WrapperBehaviour(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.bin = self.dir / "bin"
        self.bin.mkdir()

    def _stub(self, name, body):
        path = self.bin / name
        path.write_text("#!/bin/sh\n" + body)
        path.chmod(0o755)
        return path

    def _env(self, **extra):
        env = dict(os.environ)
        env["PATH"] = f"{self.bin}:/usr/bin:/bin"
        env["DBUS_SYSTEM_BUS_ADDRESS"] = "unix:path=/run/dbus/system_bus_socket"
        env.update(extra)
        return env

    def test_phone_wrapper_waits_for_name_and_reports_ready(self):
        flag = self.dir / "started"
        self._stub("dbus-send",
                   f"if [ -e {flag} ]; then\n"
                   "  echo 'method return'; echo ' boolean true'\n"
                   "else\n"
                   "  echo 'method return'; echo ' boolean false'\n"
                   "fi\n")
        self._stub("busybox", f": >{flag}\nsleep 0.2\nexit 0\n")
        (self.dir / "phone.so").write_bytes(b"x")
        proc = subprocess.run(
            ["/bin/sh", str(SCRIPTS / "nac-phone-mock.sh")],
            env=self._env(NAC_PHONE_MOCK_SO=str(self.dir / "phone.so"),
                          NAC_PHONE_MOCK_BUSYBOX=str(self.bin / "busybox"),
                          NAC_PHONE_MOCK_DBUSSEND=str(self.bin / "dbus-send"),
                          NAC_PHONE_MOCK_WAIT="3", NAC_PHONE_MOCK_MODE="paired"),
            capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NAC_MOCK_PHONE_START", proc.stdout)
        self.assertIn("NAC_MOCK_PHONE_READY name=com.contiautomotive.PhonePlugin_BT",
                      proc.stdout)

    def test_phone_wrapper_stands_down_when_already_owned(self):
        self._stub("dbus-send", "echo 'method return'\necho ' boolean true'\n")
        (self.dir / "phone.so").write_bytes(b"x")
        proc = subprocess.run(
            ["/bin/sh", str(SCRIPTS / "nac-phone-mock.sh")],
            env=self._env(NAC_PHONE_MOCK_SO=str(self.dir / "phone.so"),
                          NAC_PHONE_MOCK_DBUSSEND=str(self.bin / "dbus-send")),
            capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NAC_MOCK_PHONE=already_owned", proc.stdout)

    def test_wifi_wrapper_reowns_after_app_name_owned(self):
        flag = self.dir / "started"
        self._stub("dbus-send",
                   f"if [ -e {flag} ]; then\n"
                   "  echo 'method return'; echo ' boolean true'\n"
                   "else\n"
                   "  echo 'method return'; echo ' boolean false'\n"
                   "fi\n")
        # First mock process touches the flag and stays alive until killed; the
        # relaunched one exits quickly so the wrapper can finish the test.
        count = self.dir / "busybox.calls"
        self._stub("busybox",
                   f"echo x >>{count}\n"
                   f": >{flag}\n"
                   f"n=$(wc -l <{count})\n"
                   "if [ \"$n\" -lt 2 ]; then sleep 2; else sleep 0.2; fi\n"
                   "exit 0\n")
        (self.dir / "wifi.so").write_bytes(b"x")
        proc = subprocess.run(
            ["/bin/sh", str(SCRIPTS / "nac-wifi-mock.sh")],
            env=self._env(NAC_WIFI_MOCK_SO=str(self.dir / "wifi.so"),
                          NAC_WIFI_MOCK_BUSYBOX=str(self.bin / "busybox"),
                          NAC_WIFI_MOCK_DBUSSEND=str(self.bin / "dbus-send"),
                          NAC_WIFI_MOCK_WAIT="3", NAC_WIFI_MOCK_REOWN="1",
                          NAC_WIFI_MOCK_REOWN_SETTLE="0"),
            capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NAC_MOCK_WIFI_READY name=com.contiautomotive.WIFI.MgrService",
                      proc.stdout)
        self.assertIn("NAC_MOCK_WIFI_REOWN=done", proc.stdout)
        self.assertEqual(proc.stdout.count("NAC_MOCK_WIFI_START"), 2, proc.stdout)
        self.assertEqual(len(count.read_text().splitlines()), 2)

    def test_wifi_wrapper_no_reown_control_and_no_binary(self):
        self._stub("dbus-send", "echo 'method return'\necho ' boolean true'\n")
        proc = subprocess.run(
            ["/bin/sh", str(SCRIPTS / "nac-wifi-mock.sh")],
            env=self._env(NAC_WIFI_MOCK_SO=str(self.dir / "missing.so")),
            capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NAC_MOCK_WIFI=no_binary", proc.stdout)

    def test_wait_phone_plugin_owner_true_false(self):
        for rc, want in ((0, "owner=1"), (1, "owner=0")):
            if rc == 0:
                self._stub("dbus-send", "echo 'method return'\necho ' boolean true'\n")
            else:
                self._stub("dbus-send", "echo 'method return'\necho ' boolean false'\n")
            proc = subprocess.run(
                ["/bin/sh", str(SCRIPTS / "wait-connectivity-provider.sh")],
                env=self._env(NAC_CONNECTIVITY_PROVIDER_DBUSSEND=str(self.bin / "dbus-send"),
                              NAC_CONNECTIVITY_PROVIDER_WAIT="1"),
                capture_output=True, text=True, timeout=20)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertIn(want, proc.stdout)

    def test_start_connectivity_apps_waits_for_both_master_and_uifwk(self):
        log = self.dir / "systemctl.log"
        systemctl = self._stub("systemctl", f'printf "%s\\n" "$*" >>{log}\n')
        # Case 1: master=1, uifwk=0 -> must NOT start any app unit.
        dbus_master_only = self._stub(
            "dbus-send",
            'case "$*" in\n'
            '  *"string:org.ovip.uifwk"*) echo " boolean true" ;;\n'
            '  *) echo " boolean false" ;;\n'
            'esac\n')
        proc = subprocess.run(
            ["/bin/sh", str(SCRIPTS / "start-connectivity-apps.sh")],
            env=self._env(NAC_CONNECTIVITY_DBUSSEND=str(dbus_master_only),
                          NAC_CONNECTIVITY_SYSTEMCTL=str(systemctl),
                          NAC_CONNECTIVITY_APPS_WAIT="1"),
            capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NAC_CONNECTIVITY_APPS_READY wait=1s master=1 uifwk=0",
                      proc.stdout)
        self.assertIn("NAC_CONNECTIVITY_APPS_SKIP reason=hmi_not_ready",
                      proc.stdout)
        self.assertFalse(log.exists(), "must not start apps before uifwk=1")

        # Case 2: master=1, uifwk=1 -> starts all three units in order.
        dbus_both = self._stub("dbus-send", 'echo " boolean true"\n')
        proc = subprocess.run(
            ["/bin/sh", str(SCRIPTS / "start-connectivity-apps.sh")],
            env=self._env(NAC_CONNECTIVITY_DBUSSEND=str(dbus_both),
                          NAC_CONNECTIVITY_SYSTEMCTL=str(systemctl),
                          NAC_CONNECTIVITY_APPS_WAIT="2",
                          NAC_CONNECTIVITY_APPS_STAGGER_S="0"),
            capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NAC_CONNECTIVITY_APPS_READY wait=0s master=1 uifwk=1",
                      proc.stdout)
        self.assertEqual(
            log.read_text().splitlines(),
            [
                "--no-block start ovip-sys-conn-phone-app.service",
                "--no-block start ovip-sys-conn-internet-app.service",
                "--no-block start ovip-sys-conn-carplayapplication.service",
                "--no-block start oip-pi-mirrorlink.service",
                "--no-block start ovip-sys-mirrorlink.service",
                "--no-block start ovip-sys-brw-webbrowser.service",
                "--no-block start oip-pi-androidauto.service",
                "--no-block start ovip-sys-connsrv-androidauto.service",
            ])

    def test_seed_connectivity_skips_live_rewrite_after_boot_seed(self):
        mark = self.dir / "nac-pcl-seeded-ovip-sys-conn-internet-app"
        mark.write_text("")
        proc = subprocess.run(
            ["/bin/sh", str(SCRIPTS / "seed-connectivity-features.sh")],
            env=self._env(
                NAC_CONNECTIVITY_PCL_MARK=str(mark),
                NAC_CONNECTIVITY_PCL_MOUNT=str(self.dir),
                NAC_CONNECTIVITY_PCL_SEEDER=str(self.dir / "missing.so"),
            ),
            capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn(
            "NAC_CONNECTIVITY_PCL_SKIP reason=already_seeded "
            "app=ovip-sys-conn-internet-app",
            proc.stdout)
        self.assertIn("NAC_CONNECTIVITY_PCL_DONE app=ovip-sys-conn-internet-app",
                      proc.stdout)
        self.assertNotIn("NAC_PCL_SEED_INIT", proc.stdout)

    def test_projection_events_with_internet_owner(self):
        dbus = self._stub("dbus-send",
                          'case "$*" in *GetConnectionUnixProcessID*) echo " uint32 42" ;; esac\n')
        systemctl = self._stub("systemctl", 'echo "MainPID=42"\n')
        events = ["CCarPlayConnectionManager::sltDeviceAdded",
                  "CarPlayDataService::sltDevicePluggedIn",
                  "InternetHMIBLAdaptor::sltCarPlayConnectionEnabled",
                  "InternetApiLowerLayerOvip::requestCarplayScreen",
                  "InternetHMIBLAdaptor::sltCarPlayConnectionDisabled"]
        (self.dir / "startup.dlt").write_bytes(
            b"\x00".join((event + "() private-data").encode() for event in events))
        env = self._env(NAC_CONNECTIVITY_DBUSSEND=str(dbus),
                        NAC_CONNECTIVITY_SYSTEMCTL=str(systemctl),
                        NAC_CONNECTIVITY_DLT_DIR=str(self.dir))
        proc = subprocess.run(["/bin/sh", str(SCRIPTS / "connectivity-probe.sh")],
                              env=env, capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("ids_pid=42", proc.stdout)
        self.assertNotIn("private-data", proc.stdout)
        prefix = "NAC_CONNECTIVITY_PROJECTION_DLT "
        self.assertEqual([line[len(prefix):] for line in proc.stdout.splitlines()
                          if line.startswith(prefix)], events)

    def test_internet_dlt_extracts_text_without_strings(self):
        # Deliberately omit strings from PATH and put the DLT message well
        # past the 200-byte console limit on a single binary line.
        for command in ("awk", "cut", "grep", "head", "ls", "sed", "tail", "tr"):
            path = shutil.which(command)
            self.assertIsNotNone(path, command)
            (self.bin / command).symlink_to(path)
        dbus = self._stub(
            "dbus-send",
            'case "$*" in\n'
            '  *GetConnectionUnixProcessID*com.wifiapp.service.dbus) echo " uint32 42" ;;\n'
            '  *NameHasOwner*) echo " boolean false" ;;\n'
            'esac\n')
        systemctl = self._stub("systemctl", 'echo "MainPID=42"\n')
        dlt = self.dir / "startup.dlt"
        dlt.write_bytes(b"x" * 240 + b"\x00\xffCWifiAppLogicMain::onContextChanged : 3\x00")
        env = self._env(PATH=str(self.bin), NAC_CONNECTIVITY_DBUSSEND=str(dbus),
                        NAC_CONNECTIVITY_SYSTEMCTL=str(systemctl),
                        NAC_CONNECTIVITY_DLT_DIR=str(self.dir))
        proc = subprocess.run(["/bin/sh", str(SCRIPTS / "connectivity-probe.sh")],
                              env=env, capture_output=True, text=True, timeout=20)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("NAC_CONNECTIVITY_INTERNET main=42 ids_pid=0 wifiapp_pid=42", proc.stdout)
        self.assertIn("NAC_CONNECTIVITY_INTERNET_DLT CWifiAppLogicMain::onContextChanged : 3",
                      proc.stdout)


class WitnessParser(unittest.TestCase):
    def _good_console(self):
        lines = ["NAC_FULLOS_FAILED_COUNT n=0"]
        for name in (
            "com.contiautomotive.PhonePlugin_BT",
            "com.contiautomotive.TelephonyService",
            "com.ovip.hmi.PhoneService",
            "com.contiautomotive.WIFI.MgrService",
            "net.connman",
            "com.ovip.hmi.internet.InternetDataService",
            "com.ovip.carplay.CarPlayQtService",
        ):
            lines.append(f"NAC_FULLOS_NAME name={name} owner=1")
        for unit in (
            "ovip-sys-conn-phone-app.service",
            "ovip-sys-conn-internet-app.service",
            "ovip-sys-conn-carplayapplication.service",
            "nac-mock-phone.service",
            "nac-mock-wifi.service",
        ):
            lines.append(f"NAC_FULLOS_UNIT unit={unit} active=active sub=running")
        lines += [
            "NAC_PHONE_MOCK_NAME_OWNED name=com.contiautomotive.PhonePlugin_BT",
            "NAC_PHONE_MOCK_MODE mode=paired",
            "NAC_PHONE_MOCK_CALL n=1 iface=com.contiautomotive.PhonePlugin.Plugin member=GetPhoneName",
            "NAC_PHONE_MOCK_REPLY n=1 member=GetPhoneName kind=string",
            "NAC_WIFI_MOCK_NAME_OWNED name=com.contiautomotive.WIFI.MgrService",
            "NAC_WIFI_MOCK_CALL n=1 member=GetStatus sig= args=- nargs=0",
            "NAC_WIFI_MOCK_REPLY n=1 member=GetStatus out=a{sv}",
            "NAC_MOCK_WIFI_REOWN=done",
            "NAC_CARPLAY_DIPO_DONE ok=1 app=ovip-sys-conn-carplay",
            "NAC_CONNECTIVITY_BEGIN",
            "NAC_CONNECTIVITY_TELEPHONY_CALL method=GetPhoneDeviceList rc=0",
            "NAC_CONNECTIVITY_WIFI_CALL method=GetStatus rc=0",
            "NAC_CONNECTIVITY_END",
            "NAC_FULLOS_REPORT_DONE",
        ]
        return "\n".join(lines) + "\n"

    def test_combined_witness_requires_matching_drive_owner(self):
        import native_connectivity_witness as witness
        console = self._good_console()
        missing = witness.analyse(console, drive_required=True)
        self.assertFalse(missing["pass"])
        self.assertIsNone(missing["markers"]["drive_owner_match"])
        self.assertIn("DriveService owner PID was not sampled", missing["problems"])
        console += ("NAC_CONNECTIVITY_DRIVE name=com.ovip.hmi.DriveService "
                    "main=42 owner_pid=42 match=1\n")
        self.assertTrue(witness.analyse(console, drive_required=True)["pass"])
        mismatch = witness.analyse(console.replace("match=1", "match=0"),
                                   drive_required=True)
        self.assertFalse(mismatch["markers"]["drive_owner_match"])
        self.assertIn("DriveService owner PID did not match the shipped unit",
                      mismatch["problems"])
        self.assertFalse(witness.analyse(console.replace("DIPO_DONE ok=1",
                                                         "DIPO_DONE ok=0"),
                                         drive_required=True)["pass"])

    def test_analysis_pass_and_failure_discriminators(self):
        import native_connectivity_witness as witness
        good = witness.analyse(self._good_console())
        self.assertTrue(good["pass"], good["problems"])
        self.assertEqual(good["failed_count"], 0)
        self.assertEqual(good["markers"]["phone_calls"], 1)
        self.assertTrue(good["markers"]["wifi_get_status"])
        # Each missing signal is a named problem, never a pass.
        cases = {
            "failed unit": self._good_console().replace(
                "NAC_FULLOS_FAILED_COUNT n=0",
                "NAC_FULLOS_FAILED unit=nac-broker.service load=loaded active=failed sub=failed\n"
                "NAC_FULLOS_FAILED_COUNT n=1"),
            "missing phone owner": self._good_console().replace(
                "NAC_FULLOS_NAME name=com.ovip.hmi.PhoneService owner=1",
                "NAC_FULLOS_NAME name=com.ovip.hmi.PhoneService owner=0"),
            "missing app unit": self._good_console().replace(
                "NAC_FULLOS_UNIT unit=ovip-sys-conn-internet-app.service active=active sub=running",
                "NAC_FULLOS_UNIT unit=ovip-sys-conn-internet-app.service active=inactive sub=dead"),
            "no GetStatus call": self._good_console().replace(
                "member=GetStatus sig=", "member=Other sig="),
            "no reown": self._good_console().replace(
                "NAC_MOCK_WIFI_REOWN=done\n", ""),
            "no report": self._good_console().replace(
                "NAC_FULLOS_REPORT_DONE", ""),
            "crash": self._good_console() + "NAC_FULLOS_CRASH_REPORT file=/tmp/crash.tar\n",
        }
        for label, text in cases.items():
            with self.subTest(case=label):
                got = witness.analyse(text)
                self.assertFalse(got["pass"], label)
                self.assertTrue(got["problems"], label)

    def test_carplay_s3_s5_baseline_fields(self):
        import native_connectivity_witness as witness
        base = self._good_console()
        # Backward compatible: without optional owner/transition markers, pass holds
        res = witness.analyse(base)
        self.assertTrue(res["pass"])
        cb = res["carplay_baseline"]
        self.assertEqual(cb["carplay_service_owner"], "1")
        self.assertTrue(cb["dipo_pcl"]["ok"])
        self.assertIsNone(cb["owner"]["match"])
        for svc in (
            "com.ovip.hmi.internet.InternetDataService",
            "com.contiautomotive.WIFI.MgrService",
            "com.contiautomotive.TelephonyService",
            "com.contiautomotive.PhonePlugin_BT",
            "com.ovip.carplay.CarPlayQtService",
        ):
            self.assertEqual(cb["service_ownership"][svc], "1")
        self.assertFalse(witness.analyse(base, carplay_owner_required=True)["pass"])

        # With full S3/S5 baseline markers
        rich = base + "\n".join([
            "CPS3_OWNER main=123 owner_pid=123 match=1 mapped=1 iface=eth0",
            "NAC_CARPLAY_DIPO_DONE ok=1 app=ovip-sys-conn-carplay state=seeded",
            "CPS3_DEVICE_LIST seq=1 count=1 action=added",
            "CPS3_TRANSPORT selected=wifi iface=eth0",
        ]) + "\n"
        rich_res = witness.analyse(rich, carplay_owner_required=True)
        self.assertTrue(rich_res["pass"], rich_res["problems"])
        rcb = rich_res["carplay_baseline"]
        self.assertEqual(rcb["owner"]["main_pid"], "123")
        self.assertEqual(rcb["owner"]["owner_pid"], "123")
        self.assertTrue(rcb["owner"]["match"])
        self.assertTrue(rcb["owner"]["mapped"])
        self.assertEqual(rcb["owner"]["iface"], "eth0")
        self.assertEqual(rcb["dipo_pcl"]["state"], "seeded")
        self.assertEqual(len(rcb["device_list_transitions"]), 1)
        self.assertEqual(len(rcb["transport_selection"]), 1)

    def test_cli_require_carplay_owner_and_baseline_json(self):
        import contextlib
        import io
        import json
        import native_connectivity_witness as witness

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            console = root / "console.log"
            out_fail = root / "out_fail"
            out_pass = root / "out_pass"
            console.write_text(self._good_console())

            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_fail = witness.main([
                    "--from-console", str(console),
                    "--out", str(out_fail),
                    "--require-carplay-owner",
                ])
            self.assertEqual(rc_fail, 1)
            fail_summary = json.loads((out_fail / "summary.json").read_text())
            self.assertFalse(fail_summary["pass"])
            self.assertIn("carplay_baseline", fail_summary)
            self.assertIn("carplay_baseline", json.loads(buf.getvalue()))

            console.write_text(
                self._good_console()
                + "CPS3_OWNER main=123 owner_pid=123 match=1 mapped=1 iface=eth0\n"
            )
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_pass = witness.main([
                    "--from-console", str(console),
                    "--out", str(out_pass),
                    "--require-carplay-owner",
                ])
            self.assertEqual(rc_pass, 0)
            pass_summary = json.loads((out_pass / "summary.json").read_text())
            self.assertTrue(pass_summary["pass"])
            self.assertTrue(pass_summary["carplay_baseline"]["owner"]["match"])

    def test_real_slot6_cps3_pid_owner_marker(self):
        import native_connectivity_witness as witness
        console = (
            self._good_console()
            + "NAC_CARPLAY_DIPO_DONE ok=1 app=ovip-sys-conn-carplay "
            "key=ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 value=01\n"
            + "CPS3_PID main=3609 owner=3609 mapped=1 iface=1\n"
            + "NAC_MOCK_WIFI_READY name=com.contiautomotive.WIFI.MgrService pid=1806 wait=0s\n"
        )
        res = witness.analyse(console, carplay_owner_required=True)
        self.assertTrue(res["pass"], res["problems"])
        owner = res["carplay_baseline"]["owner"]
        self.assertEqual(owner["main_pid"], "3609")
        self.assertEqual(owner["owner_pid"], "3609")
        self.assertTrue(owner["match"])
        self.assertTrue(owner["mapped"])
        self.assertEqual(owner["iface"], "1")
        self.assertFalse(res["vehicle_tested"])
        self.assertFalse(res["installable"])


class LauncherKnob(unittest.TestCase):
    def _config(self, env_extra=None):
        env = {k: v for k, v in os.environ.items()
               if not k.startswith(("NAC_NATIVE_", "NAC_STOCK_"))}
        env["NAC_ASSETS"] = str(REPO)
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            ["sh", str(LAUNCHER), "--stock-os", "--headless", "--print-config"],
            cwd=str(REPO), env=env, capture_output=True, text=True, timeout=120)

    def test_print_config_reports_the_knob(self):
        for value, want in (("0", "connectivity_mocks=0"),
                            ("1", "connectivity_mocks=1")):
            res = self._config({"NAC_STOCK_CONNECTIVITY_MOCKS": value})
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn(want, res.stdout)
        res = self._config({"NAC_STOCK_CONNECTIVITY_MOCKS": "2"})
        self.assertEqual(res.returncode, 2)
        self.assertIn("must be 0 or 1", res.stderr)

    def test_default_is_inert(self):
        res = self._config()
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("connectivity_mocks=0", res.stdout)
        self.assertNotIn("NAC_NATIVE_VUC_SYNC=1 source=connectivity", res.stderr)

    def test_headless_connectivity_defaults_to_the_stock_lifecycle_input(self):
        env = {"NAC_STOCK_CONNECTIVITY_MOCKS": "1"}
        res = self._config(env)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("display=none", res.stdout)
        self.assertIn("NAC_NATIVE_VUC_SYNC=1 source=connectivity", res.stderr)
        self.assertIn("vuc_inject=1", res.stdout)

        res = self._config(dict(env, NAC_NATIVE_VUC_SYNC="0"))
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertNotIn("NAC_NATIVE_VUC_SYNC=1 source=connectivity", res.stderr)
        self.assertIn("vuc_inject=0", res.stdout)


if __name__ == "__main__":
    unittest.main()
