import os
import tempfile
import unittest
from pathlib import Path

from nac_quick_buttons import (BUTTON_COMMANDS, BUTTON_SHORTCUTS, FMUX_BUTTONS,
                               QUEUE_REQUIRED, UNKNOWN_MAPPING, WINDOW_BANNER,
                               WINDOW_HINT, WINDOW_TITLE, button_enabled,
                               lane_feedback, python_for_tk,
                               quick_button_command, resolve_session_paths,
                               send_button, session_hint, shortcut_label,
                               tip_for, tk_unavailable_hint)
from native_vuc_rtp import (VUC_FMUX_KEYS, discover_slot_vuc_paths,
                            encode_command, fmux_key_frame, home_key_frame,
                            parse_environ_blob, parse_slot_number,
                            paths_from_qemu_argv, queue_text)


class QuickButtonsTest(unittest.TestCase):
    def test_home_dry_run_and_queue(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            frame = home_key_frame(0)
            self.assertEqual(send_button(path, "HOME", dry_run=True), frame)
            self.assertFalse(path.exists())
            self.assertEqual(send_button(path, "HOME"), frame)
            self.assertEqual(path.read_text(), queue_text([frame]))

    def test_home_counter_takes_precedence(self):
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            queue = Path(directory) / "nac-vuc-inject.hex"
            counter.write_text("3\n")
            self.assertEqual(send_button(queue, "HOME", home_counter=counter), 4)
            self.assertEqual(counter.read_text(), "4\n")
            self.assertFalse(queue.exists())

    def test_disabled_controls_never_write(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            disabled = [label for label, cmd in BUTTON_COMMANDS.items()
                        if cmd is None]
            self.assertIn("Recirculation", disabled)
            self.assertIn("Back", disabled)
            for label, command in BUTTON_COMMANDS.items():
                if command is None:
                    with self.subTest(label=label), self.assertRaises(ValueError):
                        send_button(path, label)
            self.assertFalse(path.exists())

    def test_verified_fmux_buttons_queue_their_frames(self):
        expected = {
            "Media": "media",
            "Climate": "climate",
            "Navigation": "nav",
            "Driving functions": "drive",
            "Phone": "phone",
            "Applications": "web",
            "Settings": "config",
            "Climate options": "climate_options",
            "Volume up": "volume_up",
            "Volume down": "volume_down",
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nac-vuc-inject.hex"
            for index, (label, key) in enumerate(expected.items()):
                with self.subTest(label=label):
                    frame = send_button(path, label)
                    self.assertEqual(frame,
                                     fmux_key_frame(0, VUC_FMUX_KEYS[key]))
                    self.assertEqual(frame[4:9],
                                     b"\x05\x01" + bytes([VUC_FMUX_KEYS[key]])
                                     + b"\x05\x01")
            lines = path.read_text().splitlines()
            self.assertEqual(len(lines), len(expected))
            self.assertEqual(lines[0], encode_command("fmux media").hex())

    def test_non_home_requires_a_queue_path(self):
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            with self.assertRaises(ValueError) as ctx:
                send_button(None, "Media", home_counter=counter)
            self.assertIn("queue path", str(ctx.exception))
            self.assertEqual(counter.read_text(), "0\n")

    def test_tooltips_are_accurate(self):
        self.assertIn(UNKNOWN_MAPPING, tip_for("Back"))
        self.assertIn("0x1b", tip_for("Mute"))
        self.assertIn("05 01 03 05 01", tip_for("Media"))
        self.assertIn("0x03", tip_for("Media"))
        self.assertIn("05 01 24 05 01", tip_for("HOME"))
        self.assertIn("05 01 22 05 01", tip_for("Climate options"))
        self.assertIn("Shortcut:", tip_for("HOME"))
        self.assertIn("ERG_OVIP_DTR_BTEL_ENGINEERING_MODE_000", tip_for("Media"))
        self.assertIn("ERG_OVIP_DTR_BTEL_ENGINEERING_MODE_000", tip_for("Driving functions"))

    def test_very_long_press_schedule_and_release_codes(self):
        from nac_quick_buttons import (ENGINEERING_MENU_CONFIG,
                                       LONG_PRESS_MS, VERY_LONG_PRESS_MS,
                                       VERY_VERY_LONG_PRESS_MS,
                                       key_hold_schedule, key_release_codes)
        from native_vuc_rtp import key_event_values
        self.assertEqual(key_event_values("media", "very_long"), (0, 0x0d, 0x07, 0x09))
        self.assertEqual(key_event_values("drive", "very_very_long"), (0, 0x0d, 0x07, 0x08, 0x09))
        with self.assertRaises(ValueError):
            key_event_values("voice", "very_long")
        with self.assertRaises(ValueError):
            key_event_values("seek_next", "very_very_long")
        self.assertEqual(
            key_hold_schedule("media"),
            [(LONG_PRESS_MS, (0x0d,)),
             (VERY_LONG_PRESS_MS, (0x07,)),
             (VERY_VERY_LONG_PRESS_MS, (0x08,))],
        )
        self.assertEqual(key_release_codes("media", 0), (5,))
        self.assertEqual(key_release_codes("media", 1), (6,))
        self.assertEqual(key_release_codes("media", 2), (0x09,))
        self.assertEqual(key_release_codes("media", 3), (0x09,))
        self.assertEqual(key_hold_schedule("voice"), [(LONG_PRESS_MS, (0x0f,))])
        self.assertEqual(key_release_codes("voice", 1), ())
        self.assertEqual(ENGINEERING_MENU_CONFIG["value"], 1)

    def test_missing_run_directory_is_not_recreated(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ended-run" / "nac-vuc-inject.hex"
            with self.assertRaises(ValueError):
                send_button(path, "HOME")
            self.assertFalse(path.parent.exists())

    def test_verified_fmux_buttons_are_enabled_with_a_queue(self):
        self.assertEqual(len(FMUX_BUTTONS), 11)
        self.assertEqual(
            FMUX_BUTTONS,
            ("Media", "Climate", "Climate options", "Navigation",
             "Driving functions", "Phone", "Applications", "Settings", "HOME",
             "Volume up", "Volume down"))
        self.assertEqual(BUTTON_COMMANDS["Mute"], "event wheel_mute 0")
        self.assertNotIn("mute", VUC_FMUX_KEYS)
        with tempfile.TemporaryDirectory() as directory:
            queue = Path(directory) / "nac-vuc-inject.hex"
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            for label in FMUX_BUTTONS:
                with self.subTest(label=label):
                    self.assertTrue(button_enabled(
                        label, path=queue, home_counter=counter))
            self.assertFalse(button_enabled("Back", path=queue,
                                            home_counter=counter))

    def test_home_only_session_disables_non_home_fmux(self):
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            self.assertTrue(button_enabled("HOME", home_counter=counter))
            self.assertFalse(button_enabled("Media", home_counter=counter))
            self.assertIn("queue path", QUEUE_REQUIRED)

    def test_live_counter_and_queue_feedback(self):
        with tempfile.TemporaryDirectory() as directory:
            queue = Path(directory) / "nac-vuc-inject.hex"
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("3\n")
            queue.write_text("aaaa\n")
            text = lane_feedback(queue, counter)
            self.assertIn("HOME counter 3", text)
            self.assertIn("queue 5 B", text)
            send_button(queue, "HOME", home_counter=counter)
            self.assertIn("HOME counter 4", lane_feedback(queue, counter))
            send_button(queue, "Media")
            self.assertGreater(queue.stat().st_size, 5)
            self.assertIn("queue ", lane_feedback(queue, counter))

    def test_tk_hint_covers_macos_and_linux(self):
        hint = tk_unavailable_hint()
        if os.uname().sysname == "Darwin":
            self.assertIn("/usr/bin/python3", hint)
        else:
            self.assertIn("python3-tk", hint)

    def test_window_copy_is_shared_across_platforms(self):
        self.assertEqual(WINDOW_TITLE, "NAC quick buttons")
        self.assertIn("VUC channel 5", WINDOW_BANNER)
        self.assertIn("HOME opens the carousel", WINDOW_HINT)
        self.assertIn("Grey buttons", WINDOW_HINT)
        self.assertIn("Keyboard:", WINDOW_HINT)
        command = quick_button_command("/tmp/home.count", "/tmp/inject.hex")
        slot_command = quick_button_command(slot=2)
        self.assertIn("tools/nac_quick_buttons.py", command)
        self.assertIn("--home-counter /tmp/home.count", command)
        self.assertIn("--queue /tmp/inject.hex", command)
        self.assertIn("--slot 2", slot_command)
        if os.uname().sysname == "Darwin":
            self.assertEqual(python_for_tk(), "/usr/bin/python3")
            self.assertTrue(command.startswith("/usr/bin/python3 "))
        else:
            self.assertEqual(python_for_tk(), "python3")
            self.assertTrue(command.startswith("python3 "))

    def test_session_hint_names_missing_paths(self):
        self.assertIn("HOME and the 11 verified FMUX keys",
                      session_hint(path="/tmp/q", home_counter="/tmp/h"))
        self.assertIn("Pass --queue", session_hint(home_counter="/tmp/h"))
        self.assertIn("Pass --home-counter", session_hint(path="/tmp/q"))
        self.assertIn("--slot", session_hint())

    def test_headless_linux_refuses_before_importing_tk(self):
        from unittest.mock import patch
        import nac_quick_buttons as qb
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            env = {k: v for k, v in os.environ.items()
                   if k not in ("DISPLAY", "WAYLAND_DISPLAY")}
            fake = os.uname_result(("Linux", "host", "0", "0", "x86_64"))
            with patch.object(qb.os, "uname", return_value=fake), \
                    patch.dict(os.environ, env, clear=True), \
                    patch("sys.stderr"):
                with self.assertRaises(SystemExit) as raised:
                    qb.main(["--home-counter", str(counter)])
            self.assertNotEqual(raised.exception.code, 0)

    def test_shortcuts_cover_verified_and_disabled_keys(self):
        for label in FMUX_BUTTONS:
            self.assertIn(label, BUTTON_SHORTCUTS)
        self.assertIn("Mute", BUTTON_SHORTCUTS)
        self.assertEqual(shortcut_label("HOME"), "HOME (h)")
        self.assertEqual(shortcut_label("Volume up"), "Volume up (+)")
        self.assertEqual(shortcut_label("Mute"), "Mute (u)")

    def test_slot_number_is_strict(self):
        self.assertEqual(parse_slot_number(2), 2)
        self.assertEqual(parse_slot_number("10"), 10)
        for bad in (0, 11, "x", "02", ""):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_slot_number(bad)

    def test_slot_discovery_reads_qemu_environ_and_dtb_fallback(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock_base = str(root / "gate.lock")
            lock = Path(lock_base + ".slot2")
            lock.mkdir()
            lock.joinpath("pid").write_text("%d\n" % os.getpid())
            run = root / "nac-native.TESTSLOT"
            run.mkdir()
            queue = run / "nac-vuc-inject.hex"
            home = run / "nac-vuc-home.count"
            home.write_text("0\n")
            qemu_pid = os.getpid() + 100000
            table = {
                os.getpid(): (1, "qemu_gate.sh"),
                qemu_pid: (os.getpid(),
                           "qemu-system-arm -dtb %s/board.dtb" % run),
            }

            def environ_qemu(pid):
                if pid == qemu_pid:
                    return {
                        "NAC_QEMU_SLOT": "2",
                        "NAC_VUC_INJECT_PATH": str(queue),
                        "NAC_VUC_HOME_TRIGGER_PATH": str(home),
                    }
                return {}

            found = discover_slot_vuc_paths(
                2, gate=lock_base, table=table, environ_fn=environ_qemu,
                lock_pid=os.getpid())
            self.assertEqual(found["queue"], queue)
            self.assertEqual(found["home_counter"], home)
            self.assertEqual(found["source"], "qemu-environ")

            path, counter, discovered = resolve_session_paths(slot=None,
                                                              queue=queue,
                                                              home_counter=home)
            self.assertEqual(path, queue.absolute())
            self.assertEqual(counter, home)
            self.assertIsNone(discovered)

            def environ_empty(_pid):
                return {}

            fallback = discover_slot_vuc_paths(
                2, gate=lock_base, table=table, environ_fn=environ_empty,
                lock_pid=os.getpid())
            self.assertEqual(fallback["home_counter"], home)
            self.assertEqual(fallback["source"], "qemu-dtb")

    def test_slot_discovery_fails_closed_when_slot_is_idle(self):
        with tempfile.TemporaryDirectory() as directory:
            lock_base = str(Path(directory) / "gate.lock")
            with self.assertRaises(ValueError) as ctx:
                discover_slot_vuc_paths(3, gate=lock_base, table={},
                                        lock_pid=None)
            self.assertIn("slot 3 is not running", str(ctx.exception))

    def test_macos_ps_eww_environ_parser(self):
        blob = ("qemu-system-arm -dtb /tmp/x/board.dtb "
                "NAC_QEMU_SLOT=4 NAC_VUC_INJECT_PATH=/tmp/x/nac-vuc-inject.hex "
                "NAC_VUC_HOME_TRIGGER_PATH=/tmp/x/nac-vuc-home.count")
        env = parse_environ_blob(blob)
        self.assertEqual(env["NAC_QEMU_SLOT"], "4")
        self.assertEqual(env["NAC_VUC_INJECT_PATH"],
                         "/tmp/x/nac-vuc-inject.hex")
        linux = parse_environ_blob(
            b"NAC_VUC_INJECT_PATH=/tmp/q\0NAC_VUC_HOME_TRIGGER_PATH=/tmp/h\0")
        self.assertEqual(linux["NAC_VUC_HOME_TRIGGER_PATH"], "/tmp/h")
        queue, home = paths_from_qemu_argv(
            "qemu-system-arm -M sabrelite -dtb /no/such/board.dtb")
        self.assertIsNone(home)

    def test_cli_slot_idle_exits_before_tk(self):
        from unittest.mock import patch
        import nac_quick_buttons as qb
        with tempfile.TemporaryDirectory() as directory:
            env = {k: v for k, v in os.environ.items()
                   if not k.startswith("NAC_VUC_")}
            env["NAC_QEMU_GATE"] = str(Path(directory) / "gate.lock")
            with patch.dict(os.environ, env, clear=True), patch("sys.stderr"):
                with self.assertRaises(SystemExit) as raised:
                    qb.main(["--slot", "1"])
            self.assertNotEqual(raised.exception.code, 0)

class PortedButtonsTest(unittest.TestCase):
    def test_all_controls_and_callback(self):
        import nac_quick_buttons as q
        import native_vuc_rtp as v
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'queue'
            for label, key in q.EXTRA_KEYS.items():
                self.assertTrue(q.button_enabled(label, path=path))
                self.assertIn('0x%02x' % v.VUC_CONTROLS[key], q.tip_for(label))
            for label in q.ROTARY_BUTTONS:
                self.assertTrue(q.button_enabled(label, path=path))
                self.assertEqual(v.decode(q.send_button(path, label))[1][1], 2)
            received = []
            for label, key in q.BSI_BUTTONS.items():
                self.assertFalse(q.button_enabled(label, path=path))
                self.assertTrue(q.button_enabled(label, bsi_callback=received.append))
                q.send_button(path, label, bsi_callback=received.append)
                self.assertEqual(received[-1], v.BSI_CONTROLS[key])
                self.assertIn('BSI-only', q.tip_for(label))
