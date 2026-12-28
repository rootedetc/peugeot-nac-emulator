"""Offline stock trace analysis: python3 tools/compositor_pick.py console.log scene.json

Select one stack explicitly (blits can span frames and intermediate targets).
Example scene, using 1-based console line numbers of NAC_GAL2D_LAYER records:
{"layers":[{"line":12,"surface":"clientA/7","z":1,"opaque":true},
           {"line":15,"surface":"clientB/8","z":2,"threshold":10,
            "samples":{"0,0":11},"visible":true}],
 "events":[["down",0,0],["move",10,10],["up"]]}

Samples are 8-bit alpha at source-rectangle-relative pixel coordinates.
Supply effective z and visibility including parent state, in bottom-to-top
order for ties. Predictions assume a static scene and one finger. Server
WAYLAND_DEBUG down records are separate observations across the entire log:
object IDs are client-local and cannot establish a GAL-to-client mapping.
"""
import argparse
import json
import re
from pathlib import Path


def byte(value):
    if type(value) is not int or not 0 <= value <= 255:
        raise ValueError(f"expected byte, got {value!r}")
    return value


def layer(lines, spec):
    number = spec["line"]
    if not 1 <= number <= len(lines):
        raise ValueError(f"invalid line {number}")
    _, marker, record = lines[number - 1].partition("NAC_GAL2D_LAYER ")
    if not marker:
        raise ValueError(f"no layer on line {number}")
    fields = dict(re.findall(r"(\w+)=(\d+)\b", record))
    dx, dy, dw, dh, sw, sh, opacity, skip = (
        int(fields[k]) for k in "dx dy dw dh sw sh opacity skip".split()
    )
    # The guest prints signed destination offsets as uint32.
    def signed(n):
        return n - 2**32 if n >= 2**31 else n

    visible = (spec.get("visible", True) and not skip and byte(opacity) > 0
               and 0 < min(dw, dh, sw, sh) and max(dw, dh, sw, sh) < 2**31)
    return dict(line=number, surface=spec["surface"], z=spec["z"],
                rect=[signed(dx), signed(dy), dw, dh], source_size=[sw, sh],
                visible=visible, opacity=opacity, skipped=bool(skip),
                opaque=spec.get("opaque", False), threshold=byte(spec.get("threshold", 0)))


def pick(stack, samples, x, y):
    checks = []
    for item in reversed(stack):
        left, top, w, h = item["rect"]
        if not item["visible"] or not (left <= x < left+w and top <= y < top+h):
            continue
        sw, sh = item["source_size"]
        u, v = (x-left)*sw//w, (y-top)*sh//h
        check = dict(line=item["line"], pixel=[u, v])
        checks.append(check)
        if not item["opaque"]:
            alpha = samples[item["line"]].get(f"{u},{v}")
            check.update(alpha=alpha, threshold=item["threshold"])
            if alpha is None:
                return "unknown", None, checks
            if byte(alpha) <= item["threshold"]:
                continue
        return "hit", item["surface"], checks
    return "miss", None, checks


def analyze(lines, scene):
    stack = sorted((layer(lines, s) for s in scene["layers"]), key=lambda s: s["z"])
    samples = {s["line"]: s.get("samples", {}) for s in scene["layers"]}
    if len(samples) != len(stack):
        raise ValueError("duplicate layer line")
    predictions = []
    status, owner = "idle", None
    for event, *coords in scene["events"]:
        checks = []
        if event == "down":
            if status in ("idle", "miss"):
                status, owner, checks = pick(stack, samples, *coords)
        elif event not in ("move", "up", "cancel"):
            raise ValueError(f"unknown event {event}")
        predictions.append(dict(event=event, status=status, owner=owner, checks=checks))
        if event in ("up", "cancel"):
            status, owner = "idle", None

    down = re.compile(r'wl_touch@(\d+)\.down\(\s*\d+,\s*\d+,\s*wl_surface@(\d+),\s*(-?\d+),')
    observed = [dict(line=i, touch=int(m[1]), surface=int(m[2]), finger=int(m[3]))
                for i, line in enumerate(lines, 1) if (m := down.search(line))]
    return dict(stack_bottom_to_top=stack, predicted=predictions, observed_down=observed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("console", type=Path)
    parser.add_argument("scene", type=Path)
    args = parser.parse_args()
    print(json.dumps(analyze(args.console.read_text(errors="replace").splitlines(),
                             json.loads(args.scene.read_text())), indent=2))
