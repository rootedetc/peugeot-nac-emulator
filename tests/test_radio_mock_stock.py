"""Offline tests for the opt-in stock radio mock (brsCore D-Bus replacement)."""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RADIO_HOOK = ROOT / "emulator-rt/guest/stock-overlay/scripts/mocks/30-radio-audio.sh"
RADIO_SRC = ROOT / "emulator-rt/guest-src/nac_radio_mock.c"
RADIO_BUILD = ROOT / "emulator-rt/guest-src/build_nac_radio_mock.sh"
LAUNCHER = ROOT / "run-native-qemu.sh"


def _assets_root() -> Path | None:
    for cand in (os.environ.get("NAC_ASSETS"), str(ROOT)):
        if not cand:
            continue
        p = Path(cand)
        if (p / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root").is_dir():
            return p
    return None


class RadioMockStockTests(unittest.TestCase):
    def test_shell_syntax(self) -> None:
        for script in (RADIO_HOOK, RADIO_BUILD, LAUNCHER):
            res = subprocess.run(["sh", "-n", str(script)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"{script}: {res.stderr}")

    def test_hook_disabled_by_default(self) -> None:
        res = subprocess.run(
            ["sh", "-c", f". '{RADIO_HOOK}'"],
            capture_output=True, text=True,
            env={"PATH": os.environ.get("PATH", "/usr/bin:/bin")},
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("NAC_MOCK_RADIO_SKIPPED reason=disabled", res.stdout)
        self.assertIn("NAC_MOCK_AUDIO_SKIPPED reason=disabled", res.stdout)

    def test_stock_only_mode_skips_duplicate_audio_daemons(self) -> None:
        text = RADIO_HOOK.read_text(encoding="utf-8")
        self.assertIn('NAC_RADIO_MOCK_ONLY=0', text)
        self.assertIn('[ "${NAC_STOCK_RADIO_MOCK:-0}" = "1" ] || [ -e /run/nac-full/with-radio-mock ]', text)
        self.assertIn('echo NAC_MOCK_AUDIO_SKIPPED reason=stock-systemd-owned', text)
        self.assertIn('mode=stock-only', text)
        # Ensure stock-only mode returns right after starting libNacRadioMock.so
        # (never falls through to launching RadioApp/AudioApp).
        idx_skip = text.index('echo NAC_MOCK_AUDIO_SKIPPED reason=stock-systemd-owned')
        idx_pa = text.index('NAC_MOCK_AUDIO_PULSE_START')
        idx_mock = text.index('NAC_MOCK_RADIO_START pid=$radio_pid')
        idx_ret = text.index('if [ "$NAC_RADIO_MOCK_ONLY" = "1" ]; then\n    return 0')
        self.assertLess(idx_skip, idx_pa)
        self.assertLess(idx_pa, idx_mock)
        self.assertLess(idx_mock, idx_ret)

    def test_mock_claims_all_seven_shipped_brscore_dbus_names(self) -> None:
        src = RADIO_SRC.read_text(encoding="utf-8")
        expected = {
            "com.continental_corporation.DBus.radioservices.RadioMessageService",
            "com.continental_corporation.DBus.radioservices.HwModule",
            "com.continental_corporation.DBus.radioservices.TMCService",
            "com.continental_corporation.DBus.radioservices.AudioSource",
            "com.continental_corporation.DBus.radioservices.LifeCycleConsumer",
            "com.continental_corporation.DBus.radioservices.ModuleLoader",
            "com.continental_corporation.DBus.radioservices.ProfileManagerConsumer",
        }
        for name in expected:
            self.assertIn(f'"{name}"', src, f"missing D-Bus name in nac_radio_mock.c: {name}")

        assets = _assets_root()
        if assets is not None:
            svc_dir = (
                assets
                / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
                / "usr/share/dbus-1/system-services"
            )
            shipped = set()
            for f in sorted(svc_dir.glob("*.service")):
                body = f.read_text(encoding="utf-8", errors="replace")
                if "SystemdService=brs-amfmcore.service" in body:
                    m = re.search(r"^Name=(.+)$", body, re.M)
                    if m:
                        shipped.add(m.group(1).strip())
            self.assertEqual(shipped, expected)

    def test_launcher_rejects_bad_radio_mock_value(self) -> None:
        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-os", "--headless", "--print-config"],
            capture_output=True, text=True,
            env=dict(os.environ, NAC_STOCK_RADIO_MOCK="yes"),
        )
        self.assertEqual(res.returncode, 2)
        self.assertIn("NAC_STOCK_RADIO_MOCK must be 0 or 1", res.stderr)

    def test_prepare_only_packs_radio_mock_overlay_when_enabled(self) -> None:
        assets = _assets_root()
        if assets is None:
            self.skipTest("NAC_ASSETS firmware tree absent")
        if not (assets / "emulator-rt/images/rt-stock-full.cpio.gz").is_file():
            self.skipTest("rt-stock-full.cpio.gz absent")
        if not shutil.which("cpio") or not shutil.which("gzip"):
            self.skipTest("cpio/gzip unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(
                os.environ,
                NAC_ASSETS=str(assets),
                NAC_STOCK_RADIO_MOCK="1",
                NAC_STOCK_VUC_PERSIST="0",
                TMPDIR=tmp,
            )
            res = subprocess.run(
                ["sh", str(LAUNCHER), "--stock-os", "--headless", "--prepare-only"],
                capture_output=True, text=True, env=env, timeout=180,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("NAC_STOCK_RADIO_MOCK_OVERLAY cpio=", res.stdout)
            m = re.search(r"NAC_STOCK_RADIO_MOCK_OVERLAY cpio=(\S+)", res.stdout)
            self.assertIsNotNone(m)
            cpio_gz = Path(m.group(1))
            if cpio_gz.is_file():
                gz = subprocess.run(["gzip", "-dc", str(cpio_gz)], capture_output=True)
                listing = subprocess.run(
                    ["cpio", "-it"], input=gz.stdout, capture_output=True,
                ).stdout.decode("utf-8", "replace")
                self.assertIn("nac-full/helpers/libNacRadioMock.so", listing)
                self.assertIn("nac-full/with-radio-mock", listing)


if __name__ == "__main__":
    unittest.main()
