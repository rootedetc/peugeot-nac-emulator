"""Offline tests for the opt-in stock radio mock (brsCore D-Bus replacement)."""
from __future__ import annotations

import os
import re
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RADIO_HOOK = ROOT / "emulator-rt/guest/stock-overlay/scripts/mocks/30-radio-audio.sh"
RADIO_SRC = ROOT / "emulator-rt/guest-src/nac_radio_mock.c"
RADIO_BUILD = ROOT / "emulator-rt/guest-src/build_nac_radio_mock.sh"
LAUNCHER = ROOT / "run-native-qemu.sh"
REPORT = ROOT / "emulator-rt/guest/stock-overlay/report.sh"
RADIO_UNIT = ROOT / "emulator-rt/guest/stock-overlay/run/systemd/system/nac-mock-radio.service"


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
        for script in (RADIO_HOOK, RADIO_BUILD, LAUNCHER, REPORT):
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
        # Stock-only mode starts libNacRadioMock.so, optionally starts the
        # shipped RadioApp unit, then returns before the diagnostic
        # RadioApp/AudioApp stream-port launch.
        idx_skip = text.index('echo NAC_MOCK_AUDIO_SKIPPED reason=stock-systemd-owned')
        idx_pa = text.index('NAC_MOCK_AUDIO_PULSE_START')
        idx_mock = text.index('NAC_MOCK_RADIO_START pid=$radio_pid')
        idx_radio_app = text.index(
            'NAC_STOCK_RADIO_APP_START unit=ovip-sys-radio-app.service mode=optional')
        idx_diag_apps = text.index('NAC_MOCK_RADIO_AUDIO_APPS_OFF')
        self.assertLess(idx_skip, idx_pa)
        self.assertLess(idx_pa, idx_mock)
        self.assertLess(idx_mock, idx_radio_app)
        self.assertLess(idx_radio_app, idx_diag_apps)
        self.assertIn("systemctl --no-block start ovip-sys-radio-app.service", text)
        self.assertIn("NAC_STOCK_RADIO_APP_WAIT", text)
        self.assertIn("ovip-sys-hmi-uifwkappprocess.service", text)
        self.assertIn("nac-broker.service", text)
        wait_at = text.index("NAC_STOCK_RADIO_APP_WAIT")
        start_at = text.index("systemctl --no-block start ovip-sys-radio-app.service")
        self.assertLess(wait_at, start_at)

    def test_radio_mock_markers_are_teed_to_console_not_log_only(self) -> None:
        text = RADIO_HOOK.read_text(encoding="utf-8")
        self.assertNotIn(
            'sleep 100000 >"$NAC_RA_WORK/radio-mock.log" 2>&1',
            text,
            "radio mock stderr must not be hidden solely in radio-mock.log",
        )
        self.assertIn('| /bin/busybox tee "$radio_log"', text)
        self.assertIn("nac_radio_publish_markers", text)
        self.assertIn("NAC_MOCK_RADIO_SERVICE_READY", text)
        self.assertIn("NAC_MOCK_RADIO_PRESETS", text)
        self.assertIn("NAC_MOCK_RADIO_CMD", text)
        self.assertIn("NAC_MOCK_RADIO_MARKERS_VISIBLE", text)

    def test_report_captures_radio_ready_presets_and_cmd_lines(self) -> None:
        text = REPORT.read_text(encoding="utf-8")
        self.assertIn("mock_line nac-mock-radio.service NAC_MOCK_RADIO_SERVICE_READY", text)
        self.assertIn("mock_line nac-mock-radio.service NAC_MOCK_RADIO_PRESETS", text)
        self.assertIn("mock_line nac-mock-radio.service NAC_MOCK_RADIO_CMD", text)
        self.assertIn("/tmp/nac-radio-audio/radio-mock.log", text)
        unit = RADIO_UNIT.read_text(encoding="utf-8")
        self.assertIn("StandardOutput=tty", unit)
        launcher = LAUNCHER.read_text(encoding="utf-8")
        self.assertIn("zz-radio-mock-journal.conf", launcher)
        self.assertIn("StandardOutput=journal+console", launcher)
        self.assertIn("StandardError=journal+console", launcher)
        self.assertIn("NAC_FULLOS_RADIO_APP_JOURNAL_BEGIN", text)
        self.assertIn("journalctl -u ovip-sys-radio-app.service", text)
        self.assertIn("NAC_FULLOS_RADIO_APP unit=ovip-sys-radio-app.service", text)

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

    def test_radio_mock_cli_alias_sets_the_env_flag(self) -> None:
        res = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-ui", "--headless", "--radio-mock",
             "--print-config"],
            capture_output=True, text=True,
            env={k: v for k, v in os.environ.items()
                 if k != "NAC_STOCK_RADIO_MOCK"},
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("radio_mock=1", res.stdout)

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
                self.assertIn(
                    "nac-full/run/systemd/system/nac-mock-radio.service.d/"
                    "zz-radio-mock-journal.conf",
                    listing,
                )
                self.assertIn(
                    "nac-full/run/systemd/system/ovip-sys-radio-app.service.d/"
                    "zz-nac-stock-radio-tcg.conf",
                    listing,
                )
                self.assertIn(
                    "nac-full/run/systemd/system/ovip-sys-radio-app.service.d/"
                    "zz-mesa-wayland.conf",
                    listing,
                )

    def test_wire_protocol_frames_and_preset_state_machine(self) -> None:
        cc = shutil.which("cc")
        if not cc:
            self.skipTest("host C compiler unavailable")
        harness = r"""
#include <stdio.h>
#include <stdint.h>
#define NAC_RADIO_MOCK_HOST_TEST 1
#include "nac_radio_mock.c"

static void dump(const char *tag, const unsigned char *buf, int len) {
    int i;
    printf("%s %d ", tag, len);
    for (i = 0; i < len; i++) printf("%02x", buf[i]);
    putchar('\n');
}

int main(void) {
    unsigned char buf[512];
    int n;
    nac_radio_state_reset();

    { unsigned char c[] = {0x06,0,0,0, 0xD0,0x0E,0,0,0,0}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("COUNT", buf, n); }
    { unsigned char c[] = {0xD0,0x0E,0x00,0x01,0x01}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("COUNT_DAB", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0x05}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("BANDS", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0x0A}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("RANGE", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0x0C}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("RDS", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0xA1}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("STATE", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD1,0x04}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("DIAGQ", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0xAB}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("TUNE_AB", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0x42}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("PRESETS", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0x23}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("STATIONS", buf, n); }
    { unsigned char c[] = {0x02,0,0,0, 0xD0,0x60}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("RT", buf, n); }
    { unsigned char c[] = {0xD0,0x40,0x00,0x05,0x00,0x00,0x00,0x17,0x01}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("PRESET_RANGE_40", buf, n); }
    { unsigned char c[] = {0xD0,0x0A,0x00,0x02,0x00,0x01}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("RANGE_RAW", buf, n); }
    { unsigned char c[] = {0x05,0,0,0, 0xD0,0x45, 0x00,0x02, 0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("RECALL2", buf, n); }
    { unsigned char c[] = {0x06,0,0,0, 0xD0,0x12, 0x00,0x01,0x8B,0xCE}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("TUNE_CUSTOM", buf, n); }
    { unsigned char c[] = {0x05,0,0,0, 0xD0,0x15, 0x00,0x04, 0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("TUNE_UID4", buf, n); }
    { unsigned char c[] = {0x06,0,0,0, 0xD0,0x44, 0x00,0x00, 0x00,0x03}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("STORE0_UID3", buf, n); }
    { unsigned char c[] = {0xD0,0x32,0x00,0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("ANN_32", buf, n); }
    { unsigned char c[] = {0xD0,0x2F,0x00,0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("ANN_2F", buf, n); }
    { unsigned char c[] = {0xD0,0x41,0x00,0x06,0x01,0x00,0x04,0x03,0x02,0x01}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("AUTOSTORE_CFG_41", buf, n); }
    { unsigned char c[] = {0xD0,0x77,0x00,0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("UNIMPL_D0", buf, n); }
    { unsigned char c[] = {0xD1,0x11,0x00,0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("UNIMPL_D1", buf, n); }
    { unsigned char c[] = {0xD0,0x03,0x00,0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("AREA_03", buf, n); }
    { unsigned char c[] = {0xD0,0x54,0x00,0x00}; n = build_response(c, sizeof(c), buf, sizeof(buf)); dump("USERCFG_54", buf, n); }
    printf("MASK_20 %d\n", nac_radio_followup_mask(0xD0, 0x20));
    printf("MASK_23 %d\n", nac_radio_followup_mask(0xD0, 0x23));
    printf("MASK_40 %d\n", nac_radio_followup_mask(0xD0, 0x40));
    printf("MASK_42 %d\n", nac_radio_followup_mask(0xD0, 0x42));
    printf("MASK_44 %d\n", nac_radio_followup_mask(0xD0, 0x44));
    printf("MASK_B0 %d\n", nac_radio_followup_mask(0xD0, 0xB0));
    {
        int i;
        printf("INIT_OPS ");
        for (i = 0; i < (int)sizeof(k_init_fm_ops); i++)
            printf("%02x", k_init_fm_ops[i]);
        putchar('\n');
    }
    n = build_list_progress(buf, sizeof(buf)); dump("PROG", buf, n);
    n = build_list_info(buf, sizeof(buf)); dump("LINFO", buf, n);
    n = build_preset_list_info(buf, sizeof(buf)); dump("PLINFO", buf, n);
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            driver = Path(tmp) / "harness.c"
            exe = Path(tmp) / "harness"
            driver.write_text(harness, encoding="utf-8")
            comp = subprocess.run(
                [cc, "-Wall", "-Wextra", "-I", str(RADIO_SRC.parent), str(driver), "-o", str(exe)],
                capture_output=True, text=True,
            )
            self.assertEqual(comp.returncode, 0, comp.stderr)
            run = subprocess.run([str(exe)], capture_output=True, text=True, check=True)
            frames = {}
            masks = {}
            for line in run.stdout.strip().splitlines():
                parts = line.split()
                if parts[0].startswith("MASK_"):
                    masks[parts[0]] = int(parts[1])
                    continue
                if parts[0] == "INIT_OPS":
                    init_ops = list(bytes.fromhex(parts[1]))
                    continue
                tag, length_s = parts[0], parts[1]
                hx = parts[2] if len(parts) > 2 else ""
                raw = bytes.fromhex(hx)
                self.assertEqual(len(raw), int(length_s), tag)
                frames[tag] = raw

        def read_name(buf: bytes, off: int) -> tuple[str, int]:
            _flags, nlen = struct.unpack_from(">HB", buf, off)
            off += 3
            return buf[off : off + nlen].decode("utf-8"), off + nlen

        def parse_tune(buf: bytes) -> dict:
            hdr, op, pad, flags, uid, band, freq, pi, dab = struct.unpack_from(">BBHIHBIIB", buf, 0)
            ps, off = read_name(buf, struct.calcsize(">BBHIHBIIB"))
            # CDBusSerializer::tunerTuneInformation (0x25020..0x250a8) reads
            # 0x57 (pty), 0x58, 0x59 (rds), 0x5a #1 (audio ann), 0x5a #2
            # (audio type), 0x5b (signal quality), 0x5c = 7 bytes.
            pty, b58, rds, audio_ann, audio, sig, b5c = struct.unpack_from(">BBBBBBB", buf, off)
            off += 7
            n2, off = read_name(buf, off)
            ann, preset_idx = struct.unpack_from(">HH", buf, off)
            off += 4
            n3, off = read_name(buf, off)
            b5d, b5e, u66, b5f, has_rt, u6a = struct.unpack_from(">BBHBHH", buf, off)
            self.assertEqual(off + 9, len(buf))
            return {
                "hdr": hdr, "op": op, "flags": flags, "uid": uid, "band": band,
                "freq": freq, "pi": pi, "ps": ps, "pty": pty, "rds": rds,
                "audio_ann": audio_ann, "audio": audio, "sig": sig,
                "preset_idx": preset_idx, "has_rt": has_rt,
            }

        def parse_list(buf: bytes, is_preset: bool) -> list[dict]:
            hdr, op, _pad = struct.unpack_from(">BBH", buf, 0)
            off = 4
            if is_preset:
                _skip, count, first, last = struct.unpack_from(">HHHH", buf, off)
                off += 8
                self.assertEqual((first, last), (0, count - 1))
            else:
                ltype, _cur, _skip, count = struct.unpack_from(">BHHH", buf, off)
                off += 7
                self.assertEqual(ltype, 1)  # LIST_FM
            items = []
            for _ in range(count):
                slot, uid, band, freq, pi, _u8a, _b7a = struct.unpack_from(">HHBIIHB", buf, off)
                off += 16
                n1, off = read_name(buf, off)
                n2, off = read_name(buf, off)
                pty, _ann_t, _b7d, rds_flags, _ann_m = struct.unpack_from(">BBBHH", buf, off)
                off += 7
                items.append({
                    "slot": slot, "uid": uid, "band": band, "freq": freq,
                    "pi": pi, "n1": n1, "n2": n2, "pty": pty, "rds_flags": rds_flags,
                })
            self.assertEqual(off, len(buf))
            return items

        # Exact initDeserializeHash / initDeserializeHashExtended opcodes (req + 1)
        self.assertEqual(frames["COUNT"][:6], bytes([0xE0, 0x0F, 0, 0, 0, 1]))
        self.assertEqual(frames["COUNT_DAB"][:6], bytes([0xE0, 0x0F, 0, 0, 1, 0]))
        self.assertEqual(frames["BANDS"][:7], bytes([0xE0, 0x06, 0, 0, 0, 1, 0]))
        self.assertEqual(frames["RDS"][:5], bytes([0xE0, 0x0D, 0, 0, 0x0A]))
        self.assertEqual(frames["STATE"][:5], bytes([0xE0, 0xA2, 0, 0, 0]))
        self.assertEqual(frames["DIAGQ"][:2], bytes([0xE1, 0x05]))
        self.assertEqual(len(frames["DIAGQ"]), 24)
        self.assertEqual(frames["PROG"], bytes([0xE0, 0x22, 0, 0, 100, 1]))
        self.assertEqual(frames["LINFO"], bytes([0xE0, 0x25, 0, 0, 1, 0, 0, 0, 5, 6, 3, 0]))
        self.assertEqual(frames["PLINFO"], bytes([0xE0, 0x47, 0, 0]))

        # FM band range: 87500..108000 kHz, step 100
        self.assertEqual(
            struct.unpack(">BBHHIIBB", frames["RANGE"]),
            (0xE0, 0x0B, 0, 0x0001, 87500, 108000, 100, 100),
        )
        # Raw (unwrapped) ay payload from dbus_message_iter_recurse()
        self.assertEqual(frames["RANGE_RAW"], frames["RANGE"])
        # No bogus band=0 / ERDSStatus=0xFF 0xE0 0x33 frame on announcement queries
        self.assertEqual(frames["ANN_32"], b"")
        self.assertEqual(frames["ANN_2F"], b"")
        # 0x41 (serializeAndSendAutostoreConfiguration @ 0x27dc0) has no 0x42
        # deserializer in initDeserializeHash; unimplemented opcodes must not
        # emit bogus 40-byte all-zero frames.
        self.assertEqual(frames["AUTOSTORE_CFG_41"], b"")
        self.assertEqual(frames["UNIMPL_D0"], b"")
        self.assertEqual(frames["UNIMPL_D1"], b"")
        # Live Slot 4 v4 commands: 0x03 -> 0x04 (6 B), 0x54 -> 0x55 (12 B),
        # 0x40 range select -> 0x43 (246 B).
        self.assertEqual(frames["AREA_03"], bytes([0xE0, 0x04, 0, 0, 0, 0]))
        self.assertEqual(frames["USERCFG_54"], bytes([0xE0, 0x55, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1]))
        pr40 = parse_list(frames["PRESET_RANGE_40"], is_preset=True)
        self.assertEqual(len(frames["PRESET_RANGE_40"]), 246)
        self.assertEqual(len(pr40), 6)
        # 0x23 (QUERY) must NOT re-emit 0x25 (prevents sltListUpdated ping-pong loop)
        # 0x42 (GET) must NOT re-emit 0x47 (prevents sltPresetListChanged ping-pong loop)
        self.assertEqual(masks["MASK_20"], 0x03)
        self.assertEqual(masks["MASK_23"], 0x01)
        self.assertEqual(masks["MASK_40"], 0x04)
        self.assertEqual(masks["MASK_42"], 0x00)
        self.assertEqual(masks["MASK_44"], 0x04)
        self.assertEqual(masks["MASK_B0"], 0x10)
        # Initial FM state MUST emit 0x13 -> 0x06 -> 0x0B:
        # - 0x13 before 0x06 so CManualTuningModule::mCurrentBand is FM (3),
        #   not -1, when sltAvailableBandsChanged (0x665bc -> 0x78304) runs.
        # - 0x06 before 0x0B so SearchModule::mMap has the FM BandIncrementor*
        #   when sltBandRangeChanged (0x6402c -> 0x781f4) calls setLimits().
        self.assertIn(0x13, init_ops)
        self.assertIn(0x06, init_ops)
        self.assertIn(0x0B, init_ops)
        self.assertLess(init_ops.index(0x13), init_ops.index(0x06))
        self.assertLess(init_ops.index(0x06), init_ops.index(0x0B))

        # Tune info via 0xAB -> 0xAC (NameInfo UTF-8, BAND_FM_ST=3, freq in kHz)
        self.assertEqual(len(frames["TUNE_AB"]), 56)
        t0 = parse_tune(frames["TUNE_AB"])
        self.assertEqual((t0["hdr"], t0["op"], t0["band"]), (0xE0, 0xAC, 3))
        self.assertEqual((t0["uid"], t0["freq"], t0["ps"], t0["preset_idx"]), (1, 87800, "F.INTER", 0))
        self.assertEqual((t0["audio_ann"], t0["audio"], t0["sig"], t0["has_rt"]), (0, 1, 80, 1))
        self.assertTrue(t0["flags"] & 0x01)    # UID/active station valid
        self.assertTrue(t0["flags"] & 0x20)    # station PS valid
        self.assertTrue(t0["flags"] & 0x4000)  # preset index valid

        # RadioText (0xE0 0x61)
        self.assertEqual(frames["RT"][:6], bytes([0xE0, 0x61, 0, 0, 0, 2]))
        rt_len = struct.unpack_from(">H", frames["RT"], 6)[0]
        self.assertEqual(frames["RT"][8 : 8 + rt_len].decode("utf-8"), "France Inter 87.8 MHz")

        # Preset list (0xE0 0x43) and FM station list (0xE0 0x24)
        presets = parse_list(frames["PRESETS"], is_preset=True)
        stations = parse_list(frames["STATIONS"], is_preset=False)
        self.assertEqual(frames["PRESETS"][:2], bytes([0xE0, 0x43]))
        self.assertEqual(frames["STATIONS"][:2], bytes([0xE0, 0x24]))
        self.assertEqual(len(presets), 6)
        self.assertEqual(len(stations), 6)
        self.assertEqual([p["n2"] for p in presets], ["F.INTER", "NRJ", "RTL", "EUROPE 1", "FIP", "F.INFO"])
        self.assertEqual([p["freq"] for p in presets], [87800, 100300, 104300, 104700, 105100, 105500])
        self.assertTrue(all(p["band"] == 3 and p["rds_flags"] == 0x0002 for p in presets))

        # Stateful recall/tune/store
        r2 = parse_tune(frames["RECALL2"])
        self.assertEqual((r2["op"], r2["uid"], r2["freq"], r2["ps"], r2["preset_idx"]), (0x13, 3, 104300, "RTL", 2))
        tc = parse_tune(frames["TUNE_CUSTOM"])
        self.assertEqual((tc["op"], tc["freq"], tc["ps"]), (0x13, 101326, ""))
        self.assertFalse(tc["flags"] & 0x4000)
        tu = parse_tune(frames["TUNE_UID4"])
        self.assertEqual((tu["op"], tu["uid"], tu["freq"], tu["ps"], tu["preset_idx"]), (0x13, 4, 104700, "EUROPE 1", 3))
        stored = parse_list(frames["STORE0_UID3"], is_preset=True)
        self.assertEqual((stored[0]["slot"], stored[0]["uid"], stored[0]["n2"]), (0, 3, "RTL"))

    def test_shipped_radio_app_unit_is_wayland_notify_with_120s_watchdog(self) -> None:
        assets = _assets_root()
        if assets is None:
            self.skipTest("NAC_ASSETS firmware tree absent")
        unit = (
            assets
            / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
            / "lib/systemd/system/ovip-sys-radio-app.service"
        )
        self.assertTrue(unit.is_file(), unit)
        text = unit.read_text(encoding="utf-8", errors="replace")
        self.assertIn("ExecStart=/usr/bin/ovip/Radio/RadioApp -platform wayland", text)
        self.assertIn("Type=notify", text)
        self.assertIn("WatchdogSec=120s", text)
        self.assertIn("TimeoutSec=120s", text)
        self.assertIn("Requires=wayland.service ovip-sys-hmi-uifwkmasterprocess.service", text)

    def test_radio_app_dropins_are_opt_in_and_default_stage_stays_clean(self) -> None:
        stage = (ROOT / "emulator-rt/guest/stock-overlay/stage.sh").read_text(encoding="utf-8")
        mock_at = stage.index("NAC_FULLOS_STAGE_RADIO_MOCK enabled=1")
        tcg_at = stage.index("ovip-sys-radio-app.service.d/zz-nac-stock-radio-tcg.conf")
        self.assertLess(stage.index("with-radio-mock"), tcg_at)
        self.assertLess(tcg_at, mock_at)
        # The six carousel apps keep their own drop-in loop; RadioApp is extra.
        self.assertNotIn(
            "ovip-sys-radio-app ovip-sys-hmi-settings",
            stage,
        )
        gal = (ROOT / "tools/build_gal_shim_overlay.py").read_text(encoding="utf-8")
        self.assertIn("RADIO_APP_UNIT = 'ovip-sys-radio-app.service'", gal)
        self.assertIn("radio_mock = os.environ.get('NAC_STOCK_RADIO_MOCK') == '1'", gal)
        self.assertNotIn("RADIO_APP_UNIT", gal.split("HMI_APP_UNITS = (", 1)[1].split(")", 1)[0])

    def test_gal_overlay_adds_radio_app_mesa_only_when_mock_enabled(self) -> None:
        sys_path_tools = str(ROOT / "tools")
        if sys_path_tools not in __import__("sys").path:
            __import__("sys").path.insert(0, sys_path_tools)
        import build_gal_shim_overlay as gal  # noqa: WPS433

        self.assertNotIn(gal.RADIO_APP_UNIT, gal.HMI_APP_UNITS)
        env_off = dict(os.environ)
        env_off.pop("NAC_STOCK_RADIO_MOCK", None)
        env_on = dict(os.environ, NAC_STOCK_RADIO_MOCK="1")
        # Discovery unions firmware units when present; the static default set
        # itself must stay the six carousel apps so a shallow checkout without
        # NAC_STOCK_RADIO_MOCK=1 cannot grow a RadioApp drop-in.
        self.assertEqual(
            gal.HMI_APP_UNITS,
            (
                gal.SETTINGS_UNIT,
                "ovip-sys-media-app.service",
                "ovip-sys-veh-drive-app.service",
                "ovip-sys-conn-phone-app.service",
                "ovip-sys-conn-internet-app.service",
                "ovip-sys-veh-climate.service",
            ),
        )
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty-rootfs"
            empty.mkdir()
            from unittest.mock import patch
            with patch.dict(os.environ, {"NAC_GAL_ROOTFS": str(empty), **{k: env_off[k] for k in env_off if k != "NAC_GAL_ROOTFS"}}, clear=False):
                os.environ.pop("NAC_STOCK_RADIO_MOCK", None)
                discovered = gal.discover_mesa_wayland_client_units()
            self.assertNotIn(gal.RADIO_APP_UNIT, discovered)
            with patch.dict(os.environ, {"NAC_GAL_ROOTFS": str(empty), "NAC_STOCK_RADIO_MOCK": "1"}):
                discovered_on = gal.discover_mesa_wayland_client_units()
            # Discovery itself stays independent of the mock flag; packing adds
            # RadioApp only when NAC_STOCK_RADIO_MOCK=1.
            self.assertNotIn(gal.RADIO_APP_UNIT, discovered_on)
        launcher = LAUNCHER.read_text(encoding="utf-8")
        self.assertIn("ovip-sys-radio-app.service.d/zz-mesa-wayland.conf", launcher)
        self.assertIn("ovip-sys-radio-app.service.d/zz-nac-stock-radio-tcg.conf", launcher)

    def test_radio_app_dropin_waits_for_broker_uiap_and_sets_hmi_env(self) -> None:
        stage = (ROOT / "emulator-rt/guest/stock-overlay/stage.sh").read_text(encoding="utf-8")
        launcher = LAUNCHER.read_text(encoding="utf-8")
        patterns = {
            "stage.sh": (
                r"ovip-sys-radio-app\.service\.d/zz-nac-stock-radio-tcg\.conf\n"
                r"(.*?)\nEOF"
            ),
            "run-native-qemu.sh": (
                r"ovip-sys-radio-app\.service\.d/zz-nac-stock-radio-tcg\.conf"
                r"\" <<'EOF'\n(.*?)\nEOF"
            ),
        }
        for label, text in (("stage.sh", stage), ("run-native-qemu.sh", launcher)):
            m = re.search(patterns[label], text, re.S)
            self.assertIsNotNone(m, f"missing radio-app TCG drop-in in {label}")
            body = m.group(1)
            self.assertIn(
                "After=nac-mock-radio.service wayland.service "
                "ovip-sys-hmi-uifwkmasterprocess.service "
                "ovip-sys-hmi-uifwkappprocess.service nac-broker.service",
                body,
            )
            self.assertIn("Wants=nac-mock-radio.service nac-broker.service ovip-sys-hmi-uifwkappprocess.service", body)
            self.assertIn("Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1", body)
            self.assertIn(
                "Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket",
                body,
            )
            self.assertIn("StandardOutput=journal+console", body)
            self.assertIn("StandardError=journal+console", body)

    def test_shipped_list_status_opcodes_match_mock_frames(self) -> None:
        assets = _assets_root()
        if assets is None:
            self.skipTest("NAC_ASSETS firmware tree absent")
        plugin = (
            assets
            / "firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root"
            / "usr/lib/ovip/AppFwk/Domains/libRadioServicesPlugin.so"
        )
        self.assertTrue(plugin.is_file(), plugin)
        digest = __import__("hashlib").sha256(plugin.read_bytes()).hexdigest()
        self.assertEqual(
            digest,
            "10932e64d58807c35faa292ea10c1fd68ecf62a4abd64e79f7c3beea90275ab8",
        )
        src = RADIO_SRC.read_text(encoding="utf-8")
        # Status opcodes are request+1 and were recovered from
        # CDBusSerializer::initDeserializeHash (0x29ae0):
        #   0x22 tunerListBuildProgessIndication @ 0x22d9c
        #   0x24 tunerStationListStatus          @ 0x2956c
        #   0x25 tunerListInformation            @ 0x22e10
        self.assertIn("put_header(f, cap, 0xE0, 0x22)", src)
        self.assertIn("put_header(f, cap, 0xE0, 0x24)", src)
        self.assertIn("put_header(f, cap, 0xE0, 0x25)", src)
        self.assertIn("o = put_u8(f, o, cap, 100);", src)
        self.assertIn("o = put_u8(f, o, cap, LIST_FM);", src)

    def test_dbus_ay_argument_recurses_before_get_fixed_array(self) -> None:
        src = RADIO_SRC.read_text(encoding="utf-8")
        self.assertIn("dbus_message_iter_get_element_type(&it) == DBUS_TYPE_BYTE", src)
        self.assertIn("dbus_message_iter_recurse(&it, &sub);", src)
        self.assertIn("dbus_message_iter_get_fixed_array(&sub, &p, &n);", src)
        self.assertNotIn("dbus_message_iter_get_fixed_array(&it, &p, &n);", src)

    def test_radio_crash_trace_is_strictly_opt_in_and_chains_preload(self) -> None:
        res_bad = subprocess.run(
            ["sh", str(LAUNCHER), "--stock-os", "--headless", "--print-config"],
            capture_output=True, text=True,
            env=dict(os.environ, NAC_RADIO_CRASH_TRACE="yes"),
        )
        self.assertEqual(res_bad.returncode, 2)
        self.assertIn("NAC_RADIO_CRASH_TRACE must be 0 or 1", res_bad.stderr)

        trace_src = (ROOT / "emulator-rt/guest-src/nac_radio_crash_trace.c").read_text(encoding="utf-8")
        self.assertIn('getenv("NAC_RADIO_CRASH_TRACE")', trace_src)
        self.assertIn("SA_SIGINFO_FLAG | SA_ONSTACK_FLAG", trace_src)
        self.assertIn("_ZN5uifwk5utils17installBacktracerEv", trace_src)
        self.assertIn("NAC_RADIO_CRASH_TRACE armed=1 pid=", trace_src)

        launcher = LAUNCHER.read_text(encoding="utf-8")
        self.assertIn("zzz-nac-radio-crash-trace.conf", launcher)
        self.assertIn(
            "LD_PRELOAD=/tmp/nac/libNacRadioCrashTrace.so:/tmp/nac/libNacWaylandEgl.so",
            launcher,
        )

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
                NAC_RADIO_CRASH_TRACE="1",
                NAC_STOCK_VUC_PERSIST="0",
                TMPDIR=tmp,
            )
            res = subprocess.run(
                ["sh", str(LAUNCHER), "--stock-os", "--headless", "--prepare-only"],
                capture_output=True, text=True, env=env, timeout=180,
            )
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            m = re.search(r"NAC_STOCK_RADIO_MOCK_OVERLAY cpio=(\S+)", res.stdout)
            self.assertIsNotNone(m)
            cpio_gz = Path(m.group(1))
            if cpio_gz.is_file():
                gz = subprocess.run(["gzip", "-dc", str(cpio_gz)], capture_output=True)
                listing = subprocess.run(
                    ["cpio", "-it"], input=gz.stdout, capture_output=True,
                ).stdout.decode("utf-8", "replace")
                self.assertIn("nac-full/helpers/libNacRadioCrashTrace.so", listing)
                self.assertIn(
                    "nac-full/run/systemd/system/ovip-sys-radio-app.service.d/"
                    "zzz-nac-radio-crash-trace.conf",
                    listing,
                )



if __name__ == "__main__":
    unittest.main()
