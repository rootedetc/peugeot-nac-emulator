#!/usr/bin/env python3
"""Separate Tk control window for the native emulator's VUC input.

Only controls with a *captured* ``/dev/vuc_key`` payload are live. Today that
is HOME alone; every other button stays disabled and its tooltip says exactly
why (see EVIDENCE). The HMI command numbers in
``notes/home-bar-2026-11-28.md`` §2 are what the shipped client receives after
the master has matched its registration — they are not VUC wire payloads.
"""

import argparse
from functools import partial
import os
from pathlib import Path

from native_vuc_rtp import VUC_KEY_WIRE, increment_home_counter, queue_command


EVIDENCE = {
    "HOME": (
        "Captured channel {channel} (/dev/vuc_key) payload {payload} — the "
        "record the QEMU peer clocks for one HOME press (logged as "
        "frame=0501240501). Evidence: {reference}. Wired: VM HOME counter, or "
        "the VUC queue when no counter is given."
    ),
    "Back": (
        "No captured VUC key frame. Only a static client registration exists "
        "(decomp/libHMIInternalApplication.c: input 0xf/0, hnetFlux 0x15, "
        "pressType 0x10, display contexts 2/9/4 → output HMI command 0, "
        "uid 0x45). A client-side output is not a channel-5 payload."
    ),
    "Previous track": (
        "No captured VUC key frame. The decompiled clients only show static "
        "remote-control registrations (libCarPlayHMILib: hnetFlux 0x7b, 0x93, "
        "0x7c, 0xe, 0x27, 0x31, 0x26, 0x25 …) — registration values, never "
        "captured /dev/vuc_key bytes."
    ),
    "Next track": (
        "No captured VUC key frame. Same evidence gap as 'Previous track': "
        "static remote-control hnetFlux registrations, no channel-5 payload."
    ),
}
# Menu tiles (Media … Settings) are stock-app launches, not VUC keys: they
# reach the HMI as D-Bus/HMI commands after the master dispatches a registered
# line, so a VUC key payload for them cannot be derived from this repo.
TILE_REASON = (
    "No captured VUC key frame. The stock path is the app launcher "
    "(nac-tile-apps.sh start <tile>), not a /dev/vuc_key press; the HMI "
    "command numbers in notes/home-bar-2026-11-28.md §2 are client-side "
    "outputs, not wire bytes."
)
DEFAULT_REASON = (
    "No captured VUC key frame. No /dev/vuc_key payload for this control "
    "exists in the repo's RE notes or captures."
)
VERIFIED_REASON = (
    "Captured channel {channel} (/dev/vuc_key) payload {payload} — "
    "{reference}. Wired: VUC queue."
)
GRID_COLUMNS = 7

# label -> injection command, or None when the control has no verified wire
# mapping. The enabled commands ARE the keys of native_vuc_rtp.VUC_KEY_WIRE,
# so HOME is the only entry backed by a captured payload.
BUTTON_COMMANDS = {
    "Media": None,
    "Climate": None,
    "Navigation": None,
    "Driving functions": None,
    "Phone": None,
    "Applications": None,
    "Settings": None,
    "Recirculation": None,
    "Fan off": None,
    "A/C max": None,
    "Hazard": None,
    "Lock": None,
    "Front defrost": None,
    "Rear defrost": None,
    "HOME": "HOME",
    "Back": None,
    "Previous track": None,
    "Next track": None,
}


def _assert_wire_backing():
    """A live command must name a captured payload; fail loudly if not."""
    for label, command in BUTTON_COMMANDS.items():
        if command is not None and command not in VUC_KEY_WIRE:
            raise AssertionError(
                "%r is enabled but %r is not in native_vuc_rtp.VUC_KEY_WIRE"
                % (label, command))


_assert_wire_backing()


def tooltip_text(label):
    """Exact tooltip for a control: the evidence, or the reason it is off."""
    command = BUTTON_COMMANDS.get(label)
    if command in VUC_KEY_WIRE:
        channel, payload, reference = VUC_KEY_WIRE[command]
        return EVIDENCE.get(label, VERIFIED_REASON).format(
            channel=channel, payload=payload.hex(" "), reference=reference)
    if label in ("Media", "Climate", "Navigation", "Driving functions",
                 "Phone", "Applications", "Settings"):
        return TILE_REASON
    return EVIDENCE.get(label, DEFAULT_REASON)


def send_button(path, label, *, home_counter=None, dry_run=False):
    try:
        command = BUTTON_COMMANDS[label]
    except KeyError:
        raise ValueError("Unknown control %r." % (label,)) from None
    if command is None:
        raise ValueError(tooltip_text(label))
    # A named capture (VUC_KEY_WIRE) is encoded by key_press_frame as
    # `key <NAME>`; no payload byte ever comes from this window.
    if command == "HOME" and home_counter is not None and not dry_run:
        return increment_home_counter(home_counter)
    if path is None and not dry_run:
        raise ValueError("Provide the VM HOME counter or VUC queue path.")
    if not dry_run and (not path.parent.is_dir()
                        or (path.exists() and not path.is_file())):
        raise ValueError("The VM queue directory or file is unavailable.")
    return queue_command(path, "key " + command, dry_run=dry_run)


def target_text(path, home_counter):
    """What the window drives, so the operator never guesses the lane."""
    parts = []
    if home_counter is not None:
        parts.append(f"HOME counter {home_counter}")
    if path is not None:
        parts.append(f"VUC queue {path}")
    return " + ".join(parts) if parts else "no target"


def show_window(tk, root, path, home_counter=None):
    root.title("NAC quick buttons — " + target_text(path, home_counter))
    panel = tk.Frame(root, padx=10, pady=10)
    panel.pack()
    status = tk.StringVar(value="Ready")
    tooltip = None

    def hide_tip(_event=None):
        nonlocal tooltip
        if tooltip is not None:
            tooltip.destroy()
            tooltip = None

    def show_tip(event, label):
        nonlocal tooltip
        hide_tip()
        tooltip = tk.Toplevel(root)
        tooltip.overrideredirect(True)
        tooltip.geometry(f"+{event.x_root + 10}+{event.y_root + 16}")
        tk.Label(tooltip, text=tooltip_text(label), relief="solid", justify="left",
                 wraplength=380, borderwidth=1, padx=5, pady=3).pack()

    def press(label):
        try:
            result = send_button(path, label, home_counter=home_counter)
        except (OSError, ValueError) as exc:
            status.set(f"Queue error: {exc}")
        else:
            if isinstance(result, int):
                status.set(f"{label} counter {result} "
                           "(one channel-5 press per increment)")
            else:
                status.set(f"{label} queued frame={result.hex()}")

    def hover(label):
        return partial(show_tip, label=label)

    for index, (label, command) in enumerate(BUTTON_COMMANDS.items()):
        row, column = divmod(index, GRID_COLUMNS)
        button = tk.Button(panel, text=label, command=partial(press, label))
        button.grid(row=row, column=column, padx=2, pady=2, sticky="ew")
        if command is None:
            button.configure(state=tk.DISABLED)
        button.bind("<Enter>", hover(label))
        button.bind("<Leave>", hide_tip)

    rows = max(1, (len(BUTTON_COMMANDS) + GRID_COLUMNS - 1) // GRID_COLUMNS)
    tk.Label(panel, textvariable=status, anchor="w", wraplength=430).grid(
        row=rows, column=0, columnspan=GRID_COLUMNS, sticky="ew", pady=(8, 0)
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
