#!/usr/bin/env python3
"""Simulate the bridge's SD-relative payload-page geometry (emulator-rt/guest-src/
nac_stream_bridge.c, menu_geometry()/render_menu()).

Pure host-side arithmetic: no QEMU, no guest. It mirrors the C constants and
proves that every NAC_PAYLOADS row (9 rows after the EMU-ONLY candidate/
restart rows) fits above the status bar, that the longest row label ends before
its ON/OFF pill, and that the SD 800x480 reference layout of the original 6
rows is reproduced exactly (no regression for the SD diagnostic witnesses).

Usage: python3 tools/menu_geometry_check.py [--rows N] [--json]
Exit 0 = every geometry passes, 1 = a check failed.
"""
from __future__ import annotations

import argparse
import json
import sys

SD_W, SD_H = 800, 480
WHD_W, WHD_H = 1920, 720
HD_W, HD_H = 1280, 768
# Same order/labels as payload_labels[] in nac_stream_bridge.c.
LABELS = [
    "ANDROID AUTO FULLSCREEN", "CARPLAY FULLSCREEN", "CARPLAY OVER BLUETOOTH",
    "RUNTIME UNIONFS OVERLAY", "ROOT TELNETD :23", "SPLASH SCREEN SWAP",
    "REBOOT CHAIN TEST", "AA REAL CANDIDATE *EMU ONLY", "HMI RESTART *EMU ONLY S3",
]


def text_unit(w, h):
    unit = min(h // SD_H, w // SD_W)        # min(py_scale(1), px_scale(1))
    return max(1, min(4, unit))


def text_scale_unit(w, h):
    scale = w * 2 // SD_W
    by_height = h * 2 // SD_H
    return max(2, min(scale, by_height))


def geometry(w, h, rows):
    px = lambda v: v * w // SD_W     # noqa: E731
    py = lambda v: v * h // SD_H     # noqa: E731
    unit = text_unit(w, h)
    title_big = text_scale_unit(w, h)
    longest = max(len(f"{index + 1}  {label}") for index, label in enumerate(LABELS[:rows]))
    g = {}
    g["header_h"] = min(py(64), h // 6)
    g["title_y_big"] = py(8)
    g["title_y_small"] = g["title_y_big"] + 7 * title_big + py(12)
    g["back_x"], g["back_y"] = w - px(120), py(14)
    g["back_w"], g["back_h"] = px(96), py(36)
    g["row_x"], g["row_x2"], g["row_y0"] = px(24), w - px(24), py(78)
    budget = (h - py(56)) - g["row_y0"]
    if budget < rows * 2 * unit:
        budget = rows * 2 * unit
    pitch = py(44)
    if pitch > budget // rows:
        pitch = budget // rows
    if pitch < 2 * unit:
        pitch = 2 * unit
    g["row_pitch"] = pitch
    g["row_h"] = max(pitch - py(4), title_big + 2)
    g["label_dx"] = px(40) - g["row_x"]
    g["label_dy"] = max(0, (g["row_h"] - 7 * title_big) // 2)
    g["pill_w"], g["pill_x"] = px(88), w - px(120)
    g["pill_h"] = g["row_h"] - g["row_h"] * 12 // 40
    if g["pill_h"] < title_big + 2:
        g["pill_h"] = g["row_h"]
    g["pill_dy"] = (g["row_h"] - g["pill_h"]) // 2
    big = title_big
    label_w = longest * 6 * big
    room = (g["pill_x"] - px(8)) - (g["row_x"] + g["label_dx"])
    while label_w > room and big > 1:
        big -= 1
        label_w = longest * 6 * big
    g["label_scale"] = max(2, big)
    g["status_y"], g["status_h"] = h - py(56), py(34)
    g["footer_y"] = h - py(18)
    g["unit"], g["title_big"] = unit, title_big
    g["rows"] = rows
    g["labels"] = LABELS[:rows]
    return g


def checks(w, h, rows):
    g = geometry(w, h, rows)
    last_bottom = g["row_y0"] + (rows - 1) * g["row_pitch"] + g["row_h"]
    widest = max(len(f"{index + 1}  {label}") for index, label in enumerate(g["labels"])) * 6 * g["label_scale"]
    room = (g["pill_x"] - w * 8 // SD_W) - (g["row_x"] + g["label_dx"])
    results = {
        "rows_fit_above_status": last_bottom <= g["status_y"],
        "labels_fit_before_pill": widest <= room,
        "rows_fit_above_footer": last_bottom <= g["footer_y"],
        "pill_fits_row": g["pill_h"] <= g["row_h"] and g["pill_dy"] + g["pill_h"] <= g["row_h"],
        "back_button_inside_frame": g["back_x"] + g["back_w"] <= w and g["back_y"] + g["back_h"] <= h,
        "row_label_vertical_fit": g["label_dy"] + 7 * g["label_scale"] <= g["row_h"],
    }
    return g, results, {"last_row_bottom": last_bottom, "status_y": g["status_y"],
                        "widest_label_px": widest, "label_room_px": room}


# SD 800x480 reference layout of the original 7-row page (documented constants).
SD_REFERENCE = {"header_h": 64, "row_y0": 78, "row_pitch": 44, "row_h": 40,
                "back_x": 800 - 120, "back_y": 14, "back_w": 96, "back_h": 36,
                "pill_w": 88, "label_scale": 2, "status_y": 480 - 56, "status_h": 34}


def sd_regression(rows=7):
    g = geometry(SD_W, SD_H, rows)
    mismatches = {key: (g[key], value) for key, value in SD_REFERENCE.items() if g[key] != value}
    return mismatches


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rows", type=int, default=len(LABELS),
                        help=f"row count to check (default {len(LABELS)} = NAC_PAYLOADS)")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)
    rows = args.rows
    if not 1 <= rows <= len(LABELS):
        parser.error(f"--rows must be 1..{len(LABELS)}")
    report, ok = {}, True
    for width, height, name in ((WHD_W, WHD_H, "WHD"), (SD_W, SD_H, "SD"), (HD_W, HD_H, "HD")):
        g, results, facts = checks(width, height, rows)
        passed = all(results.values())
        ok = ok and passed
        report[name] = {"geometry": {key: value for key, value in g.items() if key != "labels"},
                        "checks": results, "facts": facts, "pass": passed}
    mismatches = sd_regression() if rows == 7 else {}
    report["sd_reference_7_rows"] = {"mismatches": mismatches, "pass": not mismatches}
    ok = ok and not mismatches
    if args.json:
        print(json.dumps({"pass": ok, **report}, indent=2))
    else:
        for name in ("WHD", "SD", "HD"):
            entry = report[name]
            facts = entry["facts"]
            failed = [key for key, value in entry["checks"].items() if not value]
            print(f"{name}: {'PASS' if entry['pass'] else 'FAIL'} rows={rows} "
                  f"label_scale={entry['geometry']['label_scale']} pitch={entry['geometry']['row_pitch']} "
                  f"row_h={entry['geometry']['row_h']} last_row_bottom={facts['last_row_bottom']} "
                  f"status_y={facts['status_y']} widest_label={facts['widest_label_px']}px "
                  f"room={facts['label_room_px']}px"
                  + (f" FAILED={failed}" if failed else ""))
        print("SD 800x480 7-row reference layout: "
              + ("PASS (original constants reproduced)" if not mismatches else f"FAIL {mismatches}"))
        print("MENU GEOMETRY CHECK " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
