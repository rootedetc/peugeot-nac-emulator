#!/usr/bin/env python3
"""Separate Tk control window for the native emulator's VUC input."""

import argparse
from functools import partial
import os
from pathlib import Path

from native_vuc_rtp import (VUC_FMUX_KEYS, fmux_key_payload,
                            increment_home_counter, queue_command)


# Verified faceplate FMUX key codes: the stock `EHnetFlux` enum values from
# libHmiCommon.so (44.07.33.32) plus the wire frame layout proved on the wire
# for HOME (`05 01 <hnetFlux> 05 01` on channel 5, press type 5 = short press).
# Controls without a verified key code stay disabled.
BUTTON_COMMANDS = {
    "Media": "fmux media",
    "Climate": "fmux climate",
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
    "Back": None,
    "Previous track": None,
    "Next track": None,
}
UNKNOWN_MAPPING = "No verified VUC key frame for this control."


def tip_for(label):
    command = BUTTON_COMMANDS.get(label)
    if command is None:
        return UNKNOWN_MAPPING
    if command == "home":
        name = "menu"
    else:
        name = command.split()[1]
    flux = VUC_FMUX_KEYS[name]
    return "VUC key frame %s (EHnetFlux 0x%02x)" % (
        fmux_key_payload(name).hex(" "), flux)


def send_button(path, label, *, home_counter=None, dry_run=False):
    command = BUTTON_COMMANDS[label]
    if command is None:
        raise ValueError(UNKNOWN_MAPPING)
    if command == "home" and home_counter is not None and not dry_run:
        return increment_home_counter(home_counter)
    if path is None and not dry_run:
        if command == "home":
            raise ValueError("Provide the VM HOME counter or VUC queue path.")
        raise ValueError("Provide the running VM's VUC queue path for non-HOME keys.")
    if not dry_run and (not path.parent.is_dir()
                        or (path.exists() and not path.is_file())):
        raise ValueError("The VM queue directory or file is unavailable.")
    return queue_command(path, command, dry_run=dry_run)


def show_window(tk, root, path, home_counter=None):
    root.title("NAC quick buttons")
    panel = tk.Frame(root, padx=10, pady=10)
    panel.pack()
    status = tk.StringVar(value="Ready")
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
        tk.Label(tooltip, text=tip_for(label), relief="solid",
                 borderwidth=1, padx=5, pady=3).pack()

    def press(label):
        try:
            send_button(path, label, home_counter=home_counter)
        except (OSError, ValueError) as exc:
            status.set(f"Queue error: {exc}")
        else:
            status.set(f"{label} queued")

    for index, (label, command) in enumerate(BUTTON_COMMANDS.items()):
        row, column = divmod(index, 7)
        button = tk.Button(panel, text=label, command=partial(press, label))
        button.grid(row=row, column=column, padx=2, pady=2, sticky="ew")
        button.bind("<Enter>", partial(show_tip, label))
        button.bind("<Leave>", hide_tip)
        if command is None:
            button.configure(state=tk.DISABLED)

    tk.Label(panel, textvariable=status, anchor="w", wraplength=430).grid(
        row=row + 1, column=0, columnspan=7, sticky="ew", pady=(8, 0)
    )
    root.mainloop()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queue", nargs="?", type=Path,
                        default=os.environ.get("NAC_VUC_INJECT_PATH")
                        or os.environ.get("NAC_VUC_INJECT"),
                        help="file from the launcher's NAC_VUC_INJECT path= line")
    parser.add_argument("--home-counter", type=Path,
                        default=os.environ.get("NAC_VUC_HOME_TRIGGER_PATH"),
                        help="file from the launcher's NAC_VUC_HOME path= line")
    args = parser.parse_args(argv)
    if args.queue is None and args.home_counter is None:
        parser.error("provide --home-counter or the running VM's VUC queue path")
    path = args.queue.absolute() if args.queue is not None else None
    if args.home_counter is not None and not args.home_counter.is_file():
        parser.error("the VM HOME counter file is unavailable")
    if path is not None and (not path.parent.is_dir()
                             or (path.exists() and not path.is_file())):
        parser.error("the VM queue directory or file is unavailable")
    try:
        import tkinter as tk
    except ImportError:
        parser.error("Tk is unavailable. On macOS, try /usr/bin/python3.")
    try:
        root = tk.Tk()
    except tk.TclError as exc:
        parser.error(f"could not open the Tk window: {exc}")
    show_window(tk, root, path, args.home_counter)


if __name__ == "__main__":
    main()
