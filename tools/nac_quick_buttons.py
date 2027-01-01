#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Separate Tk control window for the native emulator's VUC input."""

import argparse
from functools import partial
import os
from pathlib import Path

from native_vuc_rtp import (BSI_CONTROLS, VUC_CONTROLS, VUC_FMUX_KEYS, discover_slot_vuc_paths,
                            key_event_values,
                            fmux_key_payload, increment_home_counter,
                            parse_slot_number, queue_command)
from qemu_slots import MAX_SLOT


# Verified faceplate FMUX key codes: the stock `EHnetFlux` enum values from
# libHmiCommon.so (44.07.33.32) plus the wire frame layout proved on the wire
# for HOME (`05 01 <hnetFlux> 05 01` on channel 5, press type 5 = short press).
# Controls without a verified key code stay disabled.
BUTTON_COMMANDS = {
    "Media": "fmux media",
    "Climate": "fmux climate",
    "Climate options": "fmux climate_options",
    "Navigation": "fmux nav",
    "Driving functions": "fmux drive",
    "Phone": "fmux phone",
    "Applications": "fmux web",
    "Settings": "fmux config",
    "Recirculation": None,
    "Fan off": None,
    "A/C max": None,
    "Hazard": None,
    "Lock": None,
    "Front defrost": None,
    "Rear defrost": None,
    "HOME": "home",
    "Volume up": "fmux volume_up",
    "Volume down": "fmux volume_down",
    "Mute": None,
    "Back": None,
    "Previous track": None,
    "Next track": None,
}
# Adapted control table: DrumSlayers/psa-nac-emulator, cockpit/keys.py,
# GPL-3.0-or-later. Long threshold and physical routing are assumed.
EXTRA_KEYS = {
    "Media": "media", "Climate": "climate", "Navigation": "nav",
    "Driving functions": "drive", "Phone": "phone", "Applications": "web",
    "Settings": "config", "Climate options": "climate_options",
    "Amplify": "amplify", "Volume knob press": "volume", "Voice": "voice",
    "Wheel volume +": "wheel_vol_up", "Wheel volume -": "wheel_vol_down",
    "Mute": "wheel_mute", "Source": "src", "Wheel phone": "wheel_phone",
    "Wheel knob press": "wheel", "List": "list",
    "Previous track": "seek_prev", "Next track": "seek_next",
}
ROTARY_BUTTONS = {
    "Volume knob +": ("volume", 1), "Volume knob -": ("volume", -1),
    "Wheel knob up": ("wheel", 1), "Wheel knob down": ("wheel", -1),
}
BSI_BUTTONS = {
    "Stop & Start off": "stop_start", "Front defrost": "defrost_front",
    "Recirculation": "recirc", "Rear defrost": "defrost_rear",
    "Climate off": "clim_off", "Hazard": "hazard",
}
for _label, _key in EXTRA_KEYS.items():
    if BUTTON_COMMANDS.get(_label) is None:
        BUTTON_COMMANDS[_label] = "event %s 0" % _key
for _label, (_key, _steps) in ROTARY_BUTTONS.items():
    BUTTON_COMMANDS[_label] = "rotary %s %d" % (_key, _steps)
for _label in BSI_BUTTONS:
    BUTTON_COMMANDS[_label] = None
# Wave 2 release boundaries (kept stable for tests/test_nactwin_reference.py).
# Note: DrumSlayers/psa-nac-emulator v0.2.0 uses 0.8 s / 5 s / 10 s as assumed
# thresholds when holding keys for engineering menu access.
LONG_PRESS_MS, VERY_LONG_PRESS_MS, VERY_VERY_LONG_PRESS_MS = 2000, 4000, 8000
ENGINEERING_MENU_CONFIG = {
    "pcl_key": "ERG_OVIP_DTR_BTEL_ENGINEERING_MODE_000",
    "value": 1,
    "triggers": {"media": "very_long", "drive": "very_very_long"},
}


def key_hold_schedule(key):
    """Return ``[(delay_ms, (event_bytes...)), ...]`` fired while holding ``key``."""
    if key == "voice":
        return [(LONG_PRESS_MS, (0x0f,))]
    if key.startswith("seek_"):
        return [(LONG_PRESS_MS, (0x02,))]
    return [
        (LONG_PRESS_MS, (0x0d,)),
        (VERY_LONG_PRESS_MS, (0x07,)),
        (VERY_VERY_LONG_PRESS_MS, (0x08,)),
    ]


def key_release_codes(key, fired_stages):
    """Return the release event code(s) after ``fired_stages`` hold timers ran."""
    if fired_stages <= 0:
        return key_event_values(key, "short")[1:]
    if fired_stages == 1:
        return () if key == "voice" else key_event_values(key, "long")[-1:]
    return (0x09,)  # RELEASE after VLP (0x07) or VVLP (0x08)

# Keyboard shortcuts for the Tk window. Unverified keys keep a shortcut so the
# status line can explain why the control is disabled.
BUTTON_SHORTCUTS = {
    "Media": ("m",),
    "Climate": ("c",),
    "Climate options": ("o",),
    "Navigation": ("n",),
    "Driving functions": ("d",),
    "Phone": ("p",),
    "Applications": ("a",),
    "Settings": ("s",),
    "HOME": ("h", "Home", "Return"),
    "Volume up": ("plus", "equal", "Up"),
    "Volume down": ("minus", "Down"),
    "Mute": ("u",),
    "Back": ("BackSpace",),
}
UNKNOWN_MAPPING = "No verified VUC key frame for this control."
QUEUE_REQUIRED = "Provide the running VM's VUC queue path for non-HOME keys."
FMUX_BUTTONS = tuple(
    label for label, command in BUTTON_COMMANDS.items()
    if command is not None and (command.startswith("fmux ") or command == "home")
)
POLL_MS = 500
WINDOW_TITLE = "NAC quick buttons"
WINDOW_BANNER = "NAC faceplate keys (VUC channel 5)"
WINDOW_HINT = (
    "HOME opens the carousel. Grey buttons have no verified VUC frame. "
    "Keyboard: H/Home HOME, M Media, C Climate, O Climate options, N Nav, "
    "D Drive/Vehicle, P Phone, A Apps, S Settings, +/- volume. "
    "Hold a key for a long press (2 s, Wave 2 reference). Status shows queue size."
)


def shortcut_label(label):
    keys = BUTTON_SHORTCUTS.get(label)
    if not keys:
        return label
    shown = keys[0]
    if shown == "plus":
        shown = "+"
    elif shown == "minus":
        shown = "-"
    return "%s (%s)" % (label, shown)


def tip_for(label):
    command = BUTTON_COMMANDS.get(label)
    keys = BUTTON_SHORTCUTS.get(label)
    shortcut = ""
    if keys:
        shortcut = " Shortcut: %s." % ", ".join(keys)
    if label in BSI_BUTTONS:
        return "BSI-only: requires a car control callback; no VUC frame." + shortcut
    if label in EXTRA_KEYS and command.startswith("event "):
        return ("VUC EHnetFlux 0x%02x. Hold for long press (2 s, Wave 2 reference); "
                "physical mapping and device routing unverified.%s" %
                (VUC_CONTROLS[EXTRA_KEYS[label]], shortcut))
    if label in ROTARY_BUTTONS:
        return "VUC rotary: one notch; steering direction assumed." + shortcut
    if command is None:
        return UNKNOWN_MAPPING + shortcut
    if command == "home":
        name = "menu"
    else:
        name = command.split()[1]
    flux = VUC_FMUX_KEYS[name]
    tip = "VUC key frame %s (EHnetFlux 0x%02x). Hold for long press (2 s, Wave 2 reference)." % (
        fmux_key_payload(name).hex(" "), flux)
    trigger = ENGINEERING_MENU_CONFIG["triggers"].get(name)
    if trigger is not None:
        tip += " Hold for %s press to open engineering menu (requires %s=01)." % (
            trigger.replace("_", " "), ENGINEERING_MENU_CONFIG["pcl_key"])
    return tip + shortcut


def button_enabled(label, *, path=None, home_counter=None, bsi_callback=None):
    """Whether the Tk control can send this label with the given paths."""
    command = BUTTON_COMMANDS.get(label)
    if label in BSI_BUTTONS:
        return bsi_callback is not None
    if command is None:
        return False
    if command == "home":
        return home_counter is not None or path is not None
    return path is not None


def read_home_counter(home_counter):
    if home_counter is None:
        return None
    try:
        return int(Path(home_counter).read_text().strip())
    except (OSError, ValueError):
        return None


def queue_bytes(path):
    if path is None:
        return None
    try:
        return Path(path).stat().st_size if Path(path).exists() else 0
    except OSError:
        return None


def lane_feedback(path=None, home_counter=None):
    """Live HOME-counter and inject-queue sizes for the status line."""
    parts = []
    if home_counter is not None:
        count = read_home_counter(home_counter)
        if count is None:
            parts.append("HOME counter unavailable")
        else:
            parts.append("HOME counter %d" % count)
    if path is not None:
        size = queue_bytes(path)
        if size is None:
            parts.append("queue unavailable")
        else:
            parts.append("queue %d B" % size)
    return " · ".join(parts) if parts else "Ready"


def send_button(path, label, *, home_counter=None, dry_run=False, bsi_callback=None):
    """Send a button, or call bsi_callback(command) for a BSI-only control.

    Commands are stop_start, defrost, recirc, rear_defrost, off and hazard.
    The callback owns vehicle state changes; hazard means toggle both indicators.
    """
    if label in BSI_BUTTONS:
        if bsi_callback is None:
            raise ValueError("BSI control requires a car control callback")
        if not dry_run:
            return bsi_callback(BSI_CONTROLS[BSI_BUTTONS[label]])
        return None
    command = BUTTON_COMMANDS[label]
    if command is None:
        raise ValueError(UNKNOWN_MAPPING)
    if label in EXTRA_KEYS and command.startswith("event "):
        from native_vuc_rtp import InjectQueue, control_frames
        if path is None and not dry_run:
            raise ValueError(QUEUE_REQUIRED)
        if not dry_run and (not path.parent.is_dir() or (path.exists() and not path.is_file())):
            raise ValueError("The VM queue directory or file is unavailable.")
        packets = control_frames(EXTRA_KEYS[label], "short")
        if not dry_run:
            InjectQueue(path).send_frames(packets)
        return packets
    if command == "home" and home_counter is not None and not dry_run:
        return increment_home_counter(home_counter)
    if path is None and not dry_run:
        if command == "home":
            raise ValueError("Provide the VM HOME counter or VUC queue path.")
        raise ValueError(QUEUE_REQUIRED)
    if not dry_run and (not path.parent.is_dir()
                        or (path.exists() and not path.is_file())):
        raise ValueError("The VM queue directory or file is unavailable.")
    return queue_command(path, command, dry_run=dry_run)


def tk_unavailable_hint():
    if os.uname().sysname == "Darwin":
        return ("Tk is unavailable. On macOS, try /usr/bin/python3 "
                "(Homebrew python3 often lacks _tkinter).")
    return ("Tk is unavailable. On Linux, install python3-tk "
            "(Debian/Ubuntu) or python3-tkinter.")


def python_for_tk():
    """Interpreter that typically has Tk on this platform."""
    if os.uname().sysname == "Darwin":
        return "/usr/bin/python3"
    return "python3"


def quick_button_command(home_counter="PATH", queue="PATH", slot=None):
    if slot is not None:
        return ("%s tools/nac_quick_buttons.py --slot %s"
                % (python_for_tk(), slot))
    return ("%s tools/nac_quick_buttons.py --home-counter %s --queue %s"
            % (python_for_tk(), home_counter, queue))


def session_hint(path=None, home_counter=None):
    """Explain which controls can send with the given launcher paths."""
    verified = len(FMUX_BUTTONS)
    if path is not None and home_counter is not None:
        return "HOME and the %d verified FMUX keys are ready." % verified
    if home_counter is not None:
        return "HOME is ready. Pass --queue for Media, Climate and the other FMUX keys."
    if path is not None:
        return "Queue is ready. Pass --home-counter so HOME uses the native counter."
    return "Provide --slot, --home-counter, or the running VM's VUC queue path."


def resolve_session_paths(*, slot=None, queue=None, home_counter=None):
    """Resolve queue and HOME-counter paths, optionally from a live slot."""
    path = Path(queue).absolute() if queue is not None else None
    counter = Path(home_counter) if home_counter is not None else None
    discovered = None
    if slot is not None:
        discovered = discover_slot_vuc_paths(slot)
        if path is None and discovered["queue"] is not None:
            path = Path(discovered["queue"]).absolute()
        if counter is None and discovered["home_counter"] is not None:
            counter = Path(discovered["home_counter"])
    return path, counter, discovered


def show_window(tk, root, path, home_counter=None, bsi_callback=None):
    root.title(WINDOW_TITLE)
    root.minsize(760, 320)
    panel = tk.Frame(root, padx=10, pady=10)
    panel.pack(fill="both", expand=True)
    tk.Label(panel, text=WINDOW_BANNER, anchor="w",
             font=("TkDefaultFont", 12, "bold")).grid(
        row=0, column=0, columnspan=7, sticky="ew")
    tk.Label(panel, text=WINDOW_HINT, anchor="w", wraplength=720,
             justify="left").grid(
        row=1, column=0, columnspan=7, sticky="ew", pady=(0, 4))
    session = tk.StringVar(value=session_hint(path, home_counter))
    tk.Label(panel, textvariable=session, anchor="w", wraplength=720,
             justify="left").grid(
        row=2, column=0, columnspan=7, sticky="ew", pady=(0, 8))
    status = tk.StringVar(value=lane_feedback(path, home_counter))
    tooltip = None

    def hide_tip(_event=None):
        nonlocal tooltip
        if tooltip is not None:
            tooltip.destroy()
            tooltip = None

    def show_tip(label, event):
        nonlocal tooltip
        hide_tip()
        tooltip = tk.Toplevel(root)
        tooltip.overrideredirect(True)
        tooltip.geometry(f"+{event.x_root + 10}+{event.y_root + 16}")
        text = tip_for(label)
        if not button_enabled(label, path=path, home_counter=home_counter, bsi_callback=bsi_callback):
            if BUTTON_COMMANDS.get(label) not in (None, "home"):
                text = QUEUE_REQUIRED
        tk.Label(tooltip, text=text, relief="solid",
                 borderwidth=1, padx=5, pady=3).pack()

    def refresh_status(prefix=None):
        live = lane_feedback(path, home_counter)
        status.set("%s — %s" % (prefix, live) if prefix else live)

    def poll_lane():
        current = status.get()
        # Keep a just-reported send/error prefix until the next press; the
        # live suffix still tracks the counter and queue.
        prefix = None
        if " — " in current:
            prefix = current.split(" — ", 1)[0]
        refresh_status(prefix)
        root.after(POLL_MS, poll_lane)

    def press(label):
        if not button_enabled(label, path=path, home_counter=home_counter, bsi_callback=bsi_callback):
            if BUTTON_COMMANDS.get(label) is None:
                refresh_status("%s disabled: %s" % (label, UNKNOWN_MAPPING))
            elif BUTTON_COMMANDS.get(label) != "home":
                refresh_status("%s disabled: %s" % (label, QUEUE_REQUIRED))
            else:
                refresh_status("HOME disabled: provide --home-counter or --queue")
            return
        try:
            send_button(path, label, home_counter=home_counter, bsi_callback=bsi_callback)
        except (OSError, ValueError) as exc:
            refresh_status("Queue error: %s" % exc)
        else:
            refresh_status("%s queued" % label)

    # Send press immediately, staged hold codes (LPW / VLP / VVLP) while held,
    # and the matching release code (SP / LP / RELEASE) on release.
    held = {}

    def send_event(label, value):
        queue_command(path, "event %s %d" % (EXTRA_KEYS[label], value))

    def key_down(label, _event):
        if label in held or path is None:
            return "break"
        key = EXTRA_KEYS[label]
        try:
            send_event(label, 0)
        except (OSError, ValueError) as exc:
            refresh_status("Queue error: %s" % exc)
            return "break"
        schedule = key_hold_schedule(key)
        state = {"fired": 0, "timers": []}
        held[label] = state

        def make_stage_cb(stage_index, values, stage_name):
            def _fire():
                if held.get(label) is not state:
                    return
                state["fired"] = stage_index + 1
                try:
                    for value in values:
                        send_event(label, value)
                    refresh_status("%s %s queued" % (label, stage_name))
                except (OSError, ValueError) as exc:
                    refresh_status("Queue error: %s" % exc)
            return _fire

        stage_names = ("long press", "very long press", "very very long press")
        for idx, (delay_ms, values) in enumerate(schedule):
            timer = root.after(delay_ms, make_stage_cb(idx, values, stage_names[idx]))
            state["timers"].append(timer)
        return "break"

    def key_up(label, _event):
        if label not in held:
            return "break"
        state = held.pop(label)
        for timer in state["timers"]:
            root.after_cancel(timer)
        tail = key_release_codes(EXTRA_KEYS[label], state["fired"])
        try:
            for value in tail:
                send_event(label, value)
            refresh_status("%s released" % label)
        except (OSError, ValueError) as exc:
            refresh_status("Queue error: %s" % exc)
        return "break"

    last_row = 2
    columns = 7
    for index, (label, command) in enumerate(BUTTON_COMMANDS.items()):
        row, column = divmod(index, columns)
        row += 3
        last_row = row
        button = tk.Button(panel, text=shortcut_label(label),
                           command=partial(press, label),
                           width=16)
        button.grid(row=row, column=column, padx=2, pady=2, sticky="ew")
        if label in EXTRA_KEYS:
            button.bind("<ButtonPress-1>", partial(key_down, label))
            button.bind("<ButtonRelease-1>", partial(key_up, label))
        button.bind("<Enter>", partial(show_tip, label))
        button.bind("<Leave>", hide_tip)
        if not button_enabled(label, path=path, home_counter=home_counter, bsi_callback=bsi_callback):
            button.configure(state=tk.DISABLED)
        panel.grid_columnconfigure(column, weight=1)

    def on_shortcut(label, _event=None):
        if label in EXTRA_KEYS:
            key_down(label, _event)
            key_up(label, _event)
            return "break"
        press(label)
        return "break"

    for label, keys in BUTTON_SHORTCUTS.items():
        for key in keys:
            root.bind("<%s>" % key, partial(on_shortcut, label))
            if len(key) == 1:
                root.bind("<Key-%s>" % key, partial(on_shortcut, label))
                root.bind("<Key-%s>" % key.upper(), partial(on_shortcut, label))

    tk.Label(panel, textvariable=status, anchor="w", wraplength=720,
             justify="left").grid(
        row=last_row + 1, column=0, columnspan=columns, sticky="ew", pady=(8, 0)
    )
    root.protocol("WM_DELETE_WINDOW", root.destroy)
    root.after(POLL_MS, poll_lane)
    root.mainloop()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=("macOS: /usr/bin/python3 tools/nac_quick_buttons.py --slot N  "
                "Linux: python3 tools/nac_quick_buttons.py --slot N "
                "(install python3-tk). Same labels and status line on both. "
                "--slot N discovers the live guest paths on both platforms. "
                "HOME opens the carousel; grey buttons have no verified VUC frame."))
    parser.add_argument("queue", nargs="?", type=Path,
                        help="file from the launcher's NAC_VUC_INJECT path= line")
    parser.add_argument("--queue", dest="queue_opt", type=Path,
                        help="same as the positional VUC queue path")
    parser.add_argument("--home-counter", type=Path,
                        help="file from the launcher's NAC_VUC_HOME path= line")
    parser.add_argument("--slot", type=int, metavar="N",
                        help="discover the live slot 1..%d VUC paths "
                             "(macOS and Linux)" % MAX_SLOT)
    args = parser.parse_args(argv)
    queue = args.queue_opt if args.queue_opt is not None else args.queue
    home_counter_arg = args.home_counter
    if args.slot is None:
        if queue is None:
            env_queue = (os.environ.get("NAC_VUC_INJECT_PATH")
                         or os.environ.get("NAC_VUC_INJECT"))
            queue = Path(env_queue) if env_queue else None
        if home_counter_arg is None:
            env_home = os.environ.get("NAC_VUC_HOME_TRIGGER_PATH")
            home_counter_arg = Path(env_home) if env_home else None
    if args.slot is not None:
        try:
            parse_slot_number(args.slot)
        except ValueError as exc:
            parser.error(str(exc))
    if queue is None and home_counter_arg is None and args.slot is None:
        parser.error("provide --slot, --home-counter, or the running VM's VUC queue path")
    try:
        path, home_counter, _discovered = resolve_session_paths(
            slot=args.slot, queue=queue, home_counter=home_counter_arg)
    except ValueError as exc:
        parser.error(str(exc))
    if path is None and home_counter is None:
        parser.error("slot %s did not expose a HOME counter or VUC queue path"
                     % args.slot)
    if home_counter is not None and not home_counter.is_file():
        parser.error("the VM HOME counter file is unavailable")
    if path is not None and (not path.parent.is_dir()
                             or (path.exists() and not path.is_file())):
        parser.error("the VM queue directory or file is unavailable")
    if os.uname().sysname == "Linux" and not (
            os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        parser.error("no DISPLAY or WAYLAND_DISPLAY: the Tk window needs a "
                     "Linux graphical session")
    try:
        import tkinter as tk
    except ImportError:
        parser.error(tk_unavailable_hint())
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        parser.error(f"could not open the Tk window: {exc}")
    show_window(tk, root, path, home_counter)


if __name__ == "__main__":
    main()
