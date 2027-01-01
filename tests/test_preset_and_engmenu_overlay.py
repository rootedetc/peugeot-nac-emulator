"""Offline unit tests for vehicle preset, engineering mode, and stage.sh eng-menu."""
import gzip
import json
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import native_virtual_car_probe as vcar  # noqa: E402
import overlay_cache  # noqa: E402
import vehicle_presets as vp  # noqa: E402

STAGE_SH = REPO / "emulator-rt/guest/stock-overlay/stage.sh"
ENG_MARKER = "nac-full/with-eng-menu"
SEM_DAEMON_DROPIN = (
    "nac-full/run/systemd/system/ovip-core-ssw-semdaemon.service.d/90-nac-engmenu.conf"
)
SEM_APP_DROPIN = (
    "nac-full/run/systemd/system/ovip-sys-spy-semapplication.service.d/90-nac-engmenu.conf"
)
DIAG_APP = "ovip-core-ssw-diag-telecoding"
DRIVE_APP = "ovip-sys-veh-drive-app"


def _parse_overlay_members(raw):
    return {entry["name"]: entry["body"] for entry in vcar.stock.cpio_parse(raw)}


def _parse_txt(body):
    rows = {}
    for line in body.decode().splitlines():
        if line.strip():
            key, val = line.split("\t", 1)
            rows[key] = bytes.fromhex(val)
    return rows


def _read_itz_keys(body):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "table.itz"
        path.write_bytes(body)
        con = sqlite3.connect(str(path))
        try:
            return {row[0] for row in con.execute("SELECT ResourceID FROM LocalDB")}
        finally:
            con.close()


def _extract_eng_menu_block(stage_text):
    match = re.search(
        r"(?ms)^(    )if \$BB test -e /nac-full/with-eng-menu; then\n.*?\n\1fi$",
        stage_text,
    )
    if not match:
        raise AssertionError("with-eng-menu block not found in stage.sh")
    return match.group(0)


class TestPresetAndEngMenuOverlay(unittest.TestCase):
    def _clean_env(self, **overrides):
        env = dict(os.environ)
        env.pop("NAC_CAR_PRESET", None)
        env.pop("NAC_ENGINEERING_MODE", None)
        env.update(overrides)
        return env

    def test_ds_phev_4wd_preset_seeds_drive_and_diag_telecoding(self):
        expected = vp.resolve_coding("ds/phev-4wd")
        self.assertTrue(expected)
        with patch.dict(os.environ, self._clean_env(NAC_CAR_PRESET="ds/phev-4wd"), clear=True):
            members = _parse_overlay_members(vcar.overlay())

        drive_txt = _parse_txt(members[f"nac-full/scripts/vcar/{DRIVE_APP}.txt"])
        drive_itz_keys = _read_itz_keys(members[f"nac-full/scripts/vcar/{DRIVE_APP}.itz"])
        diag_txt = _parse_txt(members[f"nac-full/scripts/vcar/{DIAG_APP}.txt"])
        diag_itz_keys = _read_itz_keys(members[f"nac-full/scripts/vcar/{DIAG_APP}.itz"])

        for key, value in expected.items():
            self.assertEqual(drive_txt.get(key), value, f"drive .txt missing/wrong {key}")
            self.assertIn(key, drive_itz_keys, f"drive .itz missing {key}")
            self.assertEqual(diag_txt.get(key), value, f"diag .txt missing/wrong {key}")
            self.assertIn(key, diag_itz_keys, f"diag .itz missing {key}")

        self.assertEqual(diag_txt, expected)
        self.assertNotIn(ENG_MARKER, members)
        self.assertNotIn(SEM_DAEMON_DROPIN, members)
        self.assertNotIn(SEM_APP_DROPIN, members)

    def test_engineering_mode_packs_dropins_and_telecoding_key(self):
        with patch.dict(os.environ, self._clean_env(NAC_ENGINEERING_MODE="1"), clear=True):
            members = _parse_overlay_members(vcar.overlay())

        self.assertEqual(members[ENG_MARKER], b"1\n")
        self.assertEqual(
            members[SEM_DAEMON_DROPIN],
            b"[Unit]\nWants=ovip-sys-spy-semapplication.path\n"
            b"After=ovip-sys-spy-semapplication.path\n",
        )
        self.assertEqual(
            members[SEM_APP_DROPIN],
            b"[Unit]\nAfter=wayland.service ovip-sys-hmi-uifwkmasterprocess.service\n",
        )

        diag_txt = _parse_txt(members[f"nac-full/scripts/vcar/{DIAG_APP}.txt"])
        diag_itz_keys = _read_itz_keys(members[f"nac-full/scripts/vcar/{DIAG_APP}.itz"])
        self.assertEqual(diag_txt.get(vp.KEY_ENGINEERING_MODE), b"\x01")
        self.assertIn(vp.KEY_ENGINEERING_MODE, diag_itz_keys)

        drive_txt = _parse_txt(members[f"nac-full/scripts/vcar/{DRIVE_APP}.txt"])
        self.assertNotIn(vp.KEY_ENGINEERING_MODE, drive_txt)

    def test_default_omits_eng_menu_and_diag_telecoding(self):
        with patch.dict(os.environ, self._clean_env(NAC_ENGINEERING_MODE="0"), clear=True):
            members = _parse_overlay_members(vcar.overlay())

        self.assertNotIn(ENG_MARKER, members)
        self.assertNotIn(SEM_DAEMON_DROPIN, members)
        self.assertNotIn(SEM_APP_DROPIN, members)
        self.assertNotIn(f"nac-full/scripts/vcar/{DIAG_APP}.itz", members)
        self.assertNotIn(f"nac-full/scripts/vcar/{DIAG_APP}.txt", members)

        # Also check truly unset NAC_ENGINEERING_MODE and NAC_CAR_PRESET.
        with patch.dict(os.environ, self._clean_env(), clear=True):
            members_unset = _parse_overlay_members(vcar.overlay())
        self.assertNotIn(ENG_MARKER, members_unset)
        self.assertNotIn(SEM_DAEMON_DROPIN, members_unset)
        self.assertNotIn(SEM_APP_DROPIN, members_unset)
        self.assertNotIn(f"nac-full/scripts/vcar/{DIAG_APP}.itz", members_unset)
        self.assertNotIn(f"nac-full/scripts/vcar/{DIAG_APP}.txt", members_unset)

    def test_invalid_engineering_mode_raises(self):
        with self.assertRaises(ValueError):
            vcar.engineering_mode({"NAC_ENGINEERING_MODE": "yes"})

    def test_build_overlay_file_cache_key_changes_with_preset_and_eng_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp) / "cache"
            out = Path(tmp) / "vcar.cpio.gz"
            keys = {}
            scenarios = {
                "default": {},
                "preset": {"NAC_CAR_PRESET": "ds/phev-4wd"},
                "eng": {"NAC_ENGINEERING_MODE": "1"},
                "both": {"NAC_CAR_PRESET": "ds/phev-4wd", "NAC_ENGINEERING_MODE": "1"},
            }
            orig_cached_bytes = overlay_cache.cached_bytes

            def _capture(name, material, out_path, builder, **kwargs):
                res = orig_cached_bytes(name, material, out_path, builder, **kwargs)
                keys[current_label] = res["key"]
                return res

            with (
                patch.dict(
                    os.environ,
                    {
                        "NAC_OVERLAY_CACHE_DIR": str(cache_dir),
                        "NAC_BUILD_CACHE": "1",
                    },
                ),
                patch.object(vcar, "overlay", return_value=b"stub-cpio"),
                patch.object(overlay_cache, "cached_bytes", side_effect=_capture),
            ):
                for current_label, env in scenarios.items():
                    vcar.build_overlay_file(out, env=env)
                    self.assertEqual(gzip.decompress(out.read_bytes()), b"stub-cpio")

            self.assertEqual(len(set(keys.values())), len(scenarios), keys)

            meta_files = sorted(cache_dir.glob("vcar-overlay-*/meta.json"))
            self.assertEqual(len(meta_files), len(scenarios))
            stored_keys = {json.loads(p.read_text())["key"] for p in meta_files}
            self.assertEqual(stored_keys, set(keys.values()))

    def test_stage_sh_syntax_and_with_eng_menu_block(self):
        syntax = subprocess.run(
            ["sh", "-n", str(STAGE_SH)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(syntax.returncode, 0, syntax.stderr)

        block = _extract_eng_menu_block(STAGE_SH.read_text())
        unit_content = (
            "[Unit]\n"
            "Description=SEM Application\n"
            "After=unfocussed.target\n"
            "After=wayland.service\n"
            "After=unfocussed.target extra.target\n"
            "\n"
            "[Service]\n"
            "ExecStart=/usr/bin/SEMApplication\n"
        )
        expected_after_strip = (
            "[Unit]\n"
            "Description=SEM Application\n"
            "After=wayland.service\n"
            "After=unfocussed.target extra.target\n"
            "\n"
            "[Service]\n"
            "ExecStart=/usr/bin/SEMApplication\n"
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            marker = root / "nac-full/with-eng-menu"
            sem_unit = root / "run/nac-etc-systemd/ovip-sys-spy-semapplication.service"
            sem_unit.parent.mkdir(parents=True)
            marker.parent.mkdir(parents=True)

            patched_block = (
                block.replace("/nac-full/with-eng-menu", str(marker))
                .replace(
                    "/run/nac-etc-systemd/ovip-sys-spy-semapplication.service",
                    str(sem_unit),
                )
            )
            script = "set -eu\nBB=\n" + patched_block + "\n"

            # Without marker: untouched.
            sem_unit.write_text(unit_content)
            res_off = subprocess.run(
                ["sh", "-c", script], capture_output=True, text=True, check=False
            )
            self.assertEqual(res_off.returncode, 0, res_off.stderr)
            self.assertEqual(sem_unit.read_text(), unit_content)
            self.assertNotIn("NAC_ENG_MENU_STAGE", res_off.stdout)

            # With marker and unit present: exact After=unfocussed.target stripped.
            marker.write_text("1\n")
            res_on = subprocess.run(
                ["sh", "-c", script], capture_output=True, text=True, check=False
            )
            self.assertEqual(res_on.returncode, 0, res_on.stderr)
            self.assertEqual(sem_unit.read_text(), expected_after_strip)
            self.assertIn("NAC_ENG_MENU_STAGE semapplication=unfocussed_stripped", res_on.stdout)

            # With marker and unit absent: exits 0 without error.
            sem_unit.unlink()
            res_missing = subprocess.run(
                ["sh", "-c", script], capture_output=True, text=True, check=False
            )
            self.assertEqual(res_missing.returncode, 0, res_missing.stderr)
            self.assertNotIn("NAC_ENG_MENU_STAGE", res_missing.stdout)

    def test_build_overlay_file_propagates_custom_env_and_diag_ordering(self):
        with tempfile.TemporaryDirectory() as tmp:
            cache_dir = Path(tmp) / "cache"
            out = Path(tmp) / "vcar.cpio.gz"
            custom = {"NAC_CAR_PRESET": "opel/electric", "NAC_ENGINEERING_MODE": "1"}
            with patch.dict(
                os.environ,
                {"NAC_OVERLAY_CACHE_DIR": str(cache_dir), "NAC_BUILD_CACHE": "1"},
                clear=True,
            ):
                vcar.build_overlay_file(out, env=custom)
            members = _parse_overlay_members(gzip.decompress(out.read_bytes()))
            self.assertIn("nac-full/with-eng-menu", members)
            dropin_path = (
                "nac-full/run/systemd/system/vcar-calibration.service.d/"
                "zz-diag-telecoding.conf"
            )
            self.assertIn(dropin_path, members)
            self.assertIn(
                "Before=ovip-core-ssw-diag-telecoding.service",
                members[dropin_path].decode(),
            )
            diag_txt = members[f"nac-full/scripts/vcar/{vcar.DIAG_TELECODING_APP}.txt"].decode()
            self.assertIn("ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000\t04", diag_txt)
            self.assertIn("ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000\t07", diag_txt)
            self.assertIn("ERG_OVIP_DTR_BTEL_ENGINEERING_MODE_000\t01", diag_txt)

    def test_vuc_bridge_respects_nac_vuc_strict_env(self):
        import native_vuc_rtp as rtp
        with tempfile.TemporaryDirectory() as tmp:
            tx = Path(tmp) / "tx.hex"
            allowed = bytes.fromhex("42 01 03 64 08 00 00 00 00 00 00 00 00")
            disallowed = bytes.fromhex("42 01 02 68 08 00 00 00 00 00 00 00 00")
            tx.write_text(
                rtp.record_frame(0, 1, rtp.can_channel_payload(allowed)).hex() + "\n"
                + rtp.record_frame(1, 1, rtp.can_channel_payload(disallowed)).hex() + "\n"
            )
            with patch.dict(os.environ, {"NAC_VUC_STRICT": "1"}):
                b = rtp.VucBridge(tx_capture=tx)
                self.assertEqual([cid for cid, _ in b.poll_tx()], [0x364])
                self.assertEqual(b.refused_count, 1)
            with patch.dict(os.environ, {"NAC_VUC_STRICT": "0"}):
                b = rtp.VucBridge(tx_capture=tx)
                self.assertEqual([cid for cid, _ in b.poll_tx()], [0x364, 0x268])
                self.assertEqual(b.flagged_count, 1)


if __name__ == "__main__":
    unittest.main()
