#!/usr/bin/env python3
"""Separate Tk control window for the native emulator's VUC input."""

import argparse
from functools import partial
import os
from pathlib import Path

from native_vuc_rtp import (VUC_FMUX_KEYS, discover_slot_vuc_paths,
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
    label for label, command in BUTTON_COMMANDS.items() if command is not None
)
POLL_MS = 500
WINDOW_TITLE = "NAC quick buttons"
WINDOW_BANNER = "NAC faceplate keys (VUC channel 5)"
WINDOW_HINT = (
    "HOME opens the carousel. Grey buttons have no verified VUC frame. "
    "Keyboard: H/Home HOME, M Media, C Climate, O Climate options, N Nav, "
    "D Drive/Vehicle, P Phone, A Apps, S Settings, +/- volume. "
    "Status shows the live HOME counter and inject-queue size."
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
    if command is None:
        return UNKNOWN_MAPPING + shortcut
    if command == "home":
        name = "menu"
    else:
        name = command.split()[1]
    flux = VUC_FMUX_KEYS[name]
    return "VUC key frame %s (EHnetFlux 0x%02x).%s" % (
        fmux_key_payload(name).hex(" "), flux, shortcut)


def button_enabled(label, *, path=None, home_counter=None):
    """Whether the Tk control can send this label with the given paths."""
    command = BUTTON_COMMANDS.get(label)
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


def send_button(path, label, *, home_counter=None, dry_run=False):
    command = BUTTON_COMMANDS[label]
    if command is None:
        raise ValueError(UNKNOWN_MAPPING)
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


def show_window(tk, root, path, home_counter=None):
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
        if not button_enabled(label, path=path, home_counter=home_counter):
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
        if not button_enabled(label, path=path, home_counter=home_counter):
            if BUTTON_COMMANDS.get(label) is None:
                refresh_status("%s disabled: %s" % (label, UNKNOWN_MAPPING))
            elif BUTTON_COMMANDS.get(label) != "home":
                refresh_status("%s disabled: %s" % (label, QUEUE_REQUIRED))
            else:
                refresh_status("HOME disabled: provide --home-counter or --queue")
            return
        try:
            send_button(path, label, home_counter=home_counter)
        except (OSError, ValueError) as exc:
            refresh_status("Queue error: %s" % exc)
        else:
            refresh_status("%s queued" % label)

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
        button.bind("<Enter>", partial(show_tip, label))
        button.bind("<Leave>", hide_tip)
        if not button_enabled(label, path=path, home_counter=home_counter):
            button.configure(state=tk.DISABLED)
        panel.grid_columnconfigure(column, weight=1)

    def on_shortcut(label, _event=None):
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
                "HOME opens the carousel; grey buttons have no verified VUC frame. "
                "vehicle_tested=false installable=false "
                "installability_verified=false"))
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
