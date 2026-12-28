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


def _signed_u32(n):
    return n - 2**32 if n >= 2**31 else n


def _parse_gal2d_kv(record):
    fields = dict(re.findall(r"(\w+)=(\d+)\b", record))
    hex_fields = dict(re.findall(r"(\w+)=(0x[0-9a-fA-F]+)\b", record))
    return fields, hex_fields


def layer(lines, spec):
    number = spec["line"]
    if not 1 <= number <= len(lines):
        raise ValueError(f"invalid line {number}")
    _, marker, record = lines[number - 1].partition("NAC_GAL2D_LAYER ")
    if not marker:
        raise ValueError(f"no layer on line {number}")
    fields, _ = _parse_gal2d_kv(record)
    dx, dy, dw, dh, sw, sh, opacity, skip = (
        int(fields[k]) for k in "dx dy dw dh sw sh opacity skip".split()
    )
    visible = (spec.get("visible", True) and not skip and byte(opacity) > 0
               and 0 < min(dw, dh, sw, sh) and max(dw, dh, sw, sh) < 2**31)
    return dict(line=number, surface=spec["surface"], z=spec["z"],
                rect=[_signed_u32(dx), _signed_u32(dy), dw, dh], source_size=[sw, sh],
                visible=visible, opacity=opacity, skipped=bool(skip),
                opaque=spec.get("opaque", False), threshold=byte(spec.get("threshold", 0)))


def parse_gal2d_layer_trace(lines):
    """Parse NAC_GAL2D_LAYER trace lines into structured layers with anomalies."""
    layers = []
    opt_int_keys = ("alpha", "src_nz", "dst_nz", "dst_fb", "src_syn", "dst_syn",
                    "src_w", "src_h", "src_own", "src", "dst")
    for i, line in enumerate(lines, 1):
        _, marker, record = line.partition("NAC_GAL2D_LAYER ")
        if not marker:
            continue
        fields, hex_fields = _parse_gal2d_kv(record)
        required = ("dx", "dy", "dw", "dh", "sw", "sh", "opacity", "skip")
        if any(k not in fields for k in required):
            continue
        dx, dy, dw, dh, sw, sh, opacity, skip = (int(fields[k]) for k in required)
        anomalies = []
        if skip:
            anomalies.append("skip=1")
        if opacity == 0:
            anomalies.append("opacity=0")
        if "src_nz" in fields and int(fields["src_nz"]) == 0:
            anomalies.append("src_nz=0")
        if dw <= 0 or dh <= 0 or dw >= 2**31 or dh >= 2**31:
            anomalies.append("zero_dest")
        if sw <= 0 or sh <= 0 or sw >= 2**31 or sh >= 2**31:
            anomalies.append("zero_src")
        visible = (not skip and 0 < opacity <= 255
                   and 0 < min(dw, dh, sw, sh) and max(dw, dh, sw, sh) < 2**31)
        entry = dict(
            line=i,
            z=len(layers),
            rect=[_signed_u32(dx), _signed_u32(dy), dw, dh],
            source_size=[sw, sh],
            opacity=opacity,
            skipped=bool(skip),
            visible=visible,
            anomalies=anomalies,
        )
        for key in opt_int_keys:
            if key in fields:
                entry[key] = int(fields[key])
        for key in ("src_phys", "dst_phys"):
            if key in hex_fields:
                entry[key] = hex_fields[key]
        layers.append(entry)
    return layers


_WL_TOUCH_DOWN = re.compile(
    r"wl_touch@(\d+)\.down\(\s*\d+,\s*\d+,\s*wl_surface@(\d+),\s*(-?\d+),"
    r"\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)"
)
_WL_TOUCH_MOTION = re.compile(
    r"wl_touch@(\d+)\.motion\(\s*\d+,\s*(-?\d+),\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)"
)
_WL_TOUCH_UP = re.compile(r"wl_touch@(\d+)\.up\(\s*\d+,\s*\d+,\s*(-?\d+)")
_WL_TOUCH_CANCEL = re.compile(r"wl_touch@(\d+)\.cancel\(")


def parse_wayland_touch_trace(lines):
    """Parse WAYLAND_DEBUG=server wl_touch events from console lines."""
    events = []
    for i, line in enumerate(lines, 1):
        if m := _WL_TOUCH_DOWN.search(line):
            events.append(dict(
                line=i, event="down", touch=int(m[1]), surface=int(m[2]),
                finger=int(m[3]), x=float(m[4]), y=float(m[5]),
            ))
        elif m := _WL_TOUCH_MOTION.search(line):
            events.append(dict(
                line=i, event="motion", touch=int(m[1]),
                finger=int(m[2]), x=float(m[3]), y=float(m[4]),
            ))
        elif m := _WL_TOUCH_UP.search(line):
            events.append(dict(
                line=i, event="up", touch=int(m[1]), finger=int(m[2]),
            ))
        elif m := _WL_TOUCH_CANCEL.search(line):
            events.append(dict(line=i, event="cancel", touch=int(m[1])))
    return events


def diagnose_point(layers, x, y):
    """Predict hit owner at (x, y) without fabricating missing alpha pixels."""
    checks = []
    for item in reversed(sorted(layers, key=lambda s: s["z"])):
        left, top, w, h = item["rect"]
        if not item["visible"] or not (left <= x < left + w and top <= y < top + h):
            continue
        sw, sh = item["source_size"]
        u, v = (x - left) * sw // w, (y - top) * sh // h
        check = dict(line=item["line"], z=item["z"], pixel=[u, v],
                     alpha_enable=item.get("alpha"), anomalies=list(item.get("anomalies", [])))
        checks.append(check)
        if item.get("opaque") or item.get("alpha") == 0:
            return dict(point=[x, y], status="hit", owner=item.get("surface", f"line:{item['line']}"),
                        reason="opaque_layer", checks=checks)
        return dict(point=[x, y], status="unknown", owner=None,
                    reason="missing_alpha", checks=checks)
    return dict(point=[x, y], status="miss", owner=None, reason="no_visible_layer", checks=checks)


def analyze_log(lines, points=()):
    """Analyze raw console log lines for GAL2D layer anomalies and Wayland touches."""
    layers = parse_gal2d_layer_trace(lines)
    touch_events = parse_wayland_touch_trace(lines)
    anomalies = [
        dict(line=item["line"], z=item["z"], anomalies=item["anomalies"])
        for item in layers if item["anomalies"]
    ]
    return dict(
        layers=layers,
        visible_layers=[item for item in layers if item["visible"]],
        hidden_layers=[item for item in layers if not item["visible"]],
        anomalies=anomalies,
        touch_events=touch_events,
        points=[diagnose_point(layers, x, y) for x, y in points],
    )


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


def _parse_point(text):
    parts = text.split(",")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError(f"expected X,Y, got {text!r}")
    try:
        return int(parts[0].strip()), int(parts[1].strip())
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"expected integer X,Y, got {text!r}") from exc


def _format_report(report):
    out = [
        f"layers: total={len(report['layers'])} "
        f"visible={len(report['visible_layers'])} "
        f"hidden={len(report['hidden_layers'])}"
    ]
    for item in report["layers"]:
        state = "vis" if item["visible"] else "hid"
        anom = f" anomalies={','.join(item['anomalies'])}" if item["anomalies"] else ""
        out.append(f"  z={item['z']} line={item['line']} [{state}] rect={item['rect']} "
                   f"opacity={item['opacity']} src_nz={item.get('src_nz')}{anom}")
    out.append(f"touch_events: {len(report['touch_events'])}")
    for ev in report["touch_events"]:
        out.append(f"  line={ev['line']} {ev['event']} touch={ev['touch']} "
                   f"finger={ev.get('finger')} x={ev.get('x')} y={ev.get('y')}")
    if report["points"]:
        out.append("points:")
        for pt in report["points"]:
            out.append(f"  ({pt['point'][0]},{pt['point'][1]}): {pt['status']} "
                       f"owner={pt['owner']} reason={pt['reason']}")
    return "\n".join(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--log", type=Path, help="console log with NAC_GAL2D_LAYER / wl_touch traces")
    parser.add_argument("--point", action="append", default=[], type=_parse_point,
                        help="diagnose screen coordinate X,Y (repeatable)")
    parser.add_argument("--json", action="store_true", help="emit JSON output")
    parser.add_argument("console", nargs="?", type=Path)
    parser.add_argument("scene", nargs="?", type=Path)
    args = parser.parse_args()
    if args.log is not None:
        report = analyze_log(args.log.read_text(errors="replace").splitlines(), args.point)
        print(json.dumps(report, indent=2) if args.json else _format_report(report))
    elif args.console is not None and args.scene is not None:
        print(json.dumps(analyze(args.console.read_text(errors="replace").splitlines(),
                                 json.loads(args.scene.read_text())), indent=2))
    else:
        parser.error("provide --log PATH or positional console.log scene.json")
