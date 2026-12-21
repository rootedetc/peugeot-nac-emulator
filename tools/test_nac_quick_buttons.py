import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from nac_quick_buttons import (BUTTON_COMMANDS, send_button, show_window,
                               target_text, tooltip_text)
from native_vuc_rtp import (VUC_KEY_WIRE, VUC_KEY_CHANNEL, decode,
                            home_key_frame, key_press_frame, queue_text)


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
            for label, command in BUTTON_COMMANDS.items():
                if command is None:
                    with self.subTest(label=label), self.assertRaises(ValueError):
                        send_button(path, label)
            self.assertFalse(path.exists())

    def test_missing_run_directory_is_not_recreated(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "ended-run" / "nac-vuc-inject.hex"
            with self.assertRaises(ValueError):
                send_button(path, "HOME")
            self.assertFalse(path.parent.exists())


class WireMappingTest(unittest.TestCase):
    """Only captured payloads may be wired; the window must say so."""

    def test_home_is_the_only_enabled_control(self):
        enabled = {label: command for label, command in BUTTON_COMMANDS.items()
                   if command is not None}
        self.assertEqual(enabled, {"HOME": "HOME"})
        # ... and the enabled command is backed by a captured payload key.
        self.assertEqual(set(enabled.values()), set(VUC_KEY_WIRE))
        self.assertEqual(list(VUC_KEY_WIRE), ["HOME"])

    def test_home_payload_is_the_captured_five_bytes(self):
        channel, payload, evidence = VUC_KEY_WIRE["HOME"]
        self.assertEqual(channel, VUC_KEY_CHANNEL)
        self.assertEqual(payload, bytes.fromhex("05 01 24 05 01"))
        self.assertIn("home-emit-2026-12-04", evidence)

    def test_key_press_frame_is_the_home_frame(self):
        for seq in (0, 1, 31):
            self.assertEqual(key_press_frame(seq, "HOME"), home_key_frame(seq))
        with self.assertRaises(ValueError):
            key_press_frame(0, "Back")
        with self.assertRaises(ValueError):
            key_press_frame(0, "05 01 24 05 01")
        with self.assertRaises(ValueError):
            key_press_frame(32, "HOME")

    def test_disabled_tooltips_state_the_evidence_gap(self):
        for label, command in BUTTON_COMMANDS.items():
            if command is not None:
                continue
            text = tooltip_text(label)
            with self.subTest(label=label):
                self.assertIn("No captured VUC key frame", text)
                # never presented as a working control
                self.assertNotIn("Wired:", text)
        home = tooltip_text("HOME")
        self.assertIn("channel 5", home)
        self.assertIn("05 01 24 05 01", home)
        self.assertIn("Wired:", home)
        # the menu tiles say why they are not VUC keys at all
        self.assertIn("not a /dev/vuc_key press", tooltip_text("Media"))
        self.assertIn("uid 0x45", tooltip_text("Back"))
        self.assertIn("static remote-control", tooltip_text("Previous track"))
        self.assertIn("Previous track", tooltip_text("Next track"))

    def test_unknown_button_is_refused(self):
        with self.assertRaises(ValueError) as ctx:
            send_button(None, "Idle", dry_run=True)
        self.assertIn("Unknown control", str(ctx.exception))


class FakeWidget:
    """Minimal stand-in for a Tk widget: records options and bindings."""

    def __init__(self, master=None, **options):
        self.master = master
        self.options = dict(options)
        self.children = []
        self.bound = {}
        self.destroyed = False
        if master is not None and hasattr(master, "children"):
            master.children.append(self)

    def pack(self, **kwargs):
        self.pack_options = kwargs

    def grid(self, **kwargs):
        self.grid_options = kwargs

    def bind(self, sequence, func):
        self.bound[sequence] = func

    def configure(self, **kwargs):
        self.options.update(kwargs)

    def destroy(self):
        self.destroyed = True

    def overrideredirect(self, _flag):
        pass

    def geometry(self, _spec):
        pass

    def title(self, text):
        self.title_text = text

    def mainloop(self):
        self.mainloop_called = True


class FakeTk(FakeWidget):
    """Module-shaped stand-in: tk.Frame/Label/Button/Toplevel/StringVar."""

    Frame = Label = Button = Toplevel = FakeWidget
    DISABLED = "disabled"

    class StringVar:
        def __init__(self, value=None):
            self.value = value

        def get(self):
            return self.value

        def set(self, value):
            self.value = value


class WindowTest(unittest.TestCase):
    """The window itself, without a display: states, tooltips, press results."""

    def build(self, directory, home_counter=None):
        queue = Path(directory) / "nac-vuc-inject.hex"
        root = FakeTk()
        show_window(FakeTk, root, queue, home_counter)
        panel = root.children[0]
        buttons = {w.options["text"]: w for w in panel.children
                   if w.options.get("text") in BUTTON_COMMANDS}
        return queue, root, panel, buttons

    def test_only_home_is_enabled_and_every_button_explains_itself(self):
        with tempfile.TemporaryDirectory() as directory:
            _, root, _, buttons = self.build(directory)
            self.assertEqual(list(buttons), list(BUTTON_COMMANDS))
            for label, widget in buttons.items():
                with self.subTest(label=label):
                    self.assertIn("<Enter>", widget.bound)
                    self.assertIn("<Leave>", widget.bound)
                    disabled = widget.options.get("state") == FakeTk.DISABLED
                    self.assertEqual(disabled, BUTTON_COMMANDS[label] is None)

    def test_status_label_sits_below_every_button_row(self):
        with tempfile.TemporaryDirectory() as directory:
            _, _, panel, buttons = self.build(directory)
            label = panel.children[-1]
            self.assertIn("textvariable", label.options)
            last_row = max(w.grid_options["row"] for w in buttons.values())
            self.assertGreater(label.grid_options["row"], last_row)
            self.assertEqual(label.grid_options["columnspan"], 7)

    def test_hover_shows_the_per_control_reason(self):
        import types
        with tempfile.TemporaryDirectory() as directory:
            _, root, _, buttons = self.build(directory)
            event = types.SimpleNamespace(x_root=0, y_root=0)
            buttons["Climate"].bound["<Enter>"](event)
            tip = root.children[-1]
            text = tip.children[0].options["text"]
            self.assertIn("No captured VUC key frame", text)
            self.assertIn("not a /dev/vuc_key press", text)
            buttons["Climate"].bound["<Leave>"]()
            self.assertTrue(tip.destroyed)
            buttons["HOME"].bound["<Enter>"](event)
            self.assertIn("05 01 24 05 01",
                          root.children[-1].children[0].options["text"])

    def test_press_queues_the_verified_home_frame_and_reports_it(self):
        with tempfile.TemporaryDirectory() as directory:
            queue, _, panel, buttons = self.build(directory)
            status = panel.children[-1].options["textvariable"]
            buttons["HOME"].options["command"]()
            frame = home_key_frame(0)
            self.assertEqual(queue.read_text(), queue_text([frame]))
            self.assertIn(frame.hex(), status.get())

    def test_disabled_press_never_touches_the_queue(self):
        with tempfile.TemporaryDirectory() as directory:
            queue, _, panel, buttons = self.build(directory)
            status = panel.children[-1].options["textvariable"]
            buttons["Media"].options["command"]()
            self.assertFalse(queue.exists())
            self.assertIn("No captured VUC key frame", status.get())

    def test_counter_target_reports_the_increment(self):
        with tempfile.TemporaryDirectory() as directory:
            counter = Path(directory) / "nac-vuc-home.count"
            counter.write_text("0\n")
            queue, root, panel, buttons = self.build(directory, counter)
            status = panel.children[-1].options["textvariable"]
            buttons["HOME"].options["command"]()
            self.assertEqual(counter.read_text(), "1\n")
            self.assertIn("counter 1", status.get())
            self.assertFalse(queue.exists())
            self.assertIn(str(counter), root.title_text)


class TargetTextTest(unittest.TestCase):
    def test_title_names_what_is_wired(self):
        self.assertEqual(target_text(Path("/q/vuc.hex"), None),
                         "VUC queue /q/vuc.hex")
        self.assertEqual(target_text(None, Path("/q/home.count")),
                         "HOME counter /q/home.count")
        self.assertEqual(target_text(Path("/q/vuc.hex"), Path("/q/home.count")),
                         "HOME counter /q/home.count + VUC queue /q/vuc.hex")
        self.assertEqual(target_text(None, None), "no target")


class KeyCommandTest(unittest.TestCase):

    def test_key_by_name_equals_home(self):
        from native_vuc_rtp import encode_command
        named = decode(encode_command("key HOME"))
        self.assertEqual(named, (0, VUC_KEY_WIRE["HOME"][1]))
        self.assertEqual(encode_command("key HOME"),
                         encode_command("home"))

    def test_key_by_hex_is_unchanged(self):
        from native_vuc_rtp import encode_command
        self.assertEqual(encode_command("key 05 01 24 05 01"),
                         encode_command("home"))
        with self.assertRaises(ValueError):
            encode_command("key 06 01")
        with self.assertRaises(ValueError):
            encode_command("key")
