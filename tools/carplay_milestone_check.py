#!/usr/bin/env python3
"""Offline CarPlay protocol milestone verifier.

Ingests a CarPlay session log (`.log`/`.txt`) or JSON bundle (`.json`) and
reports separate, strict enum statuses (`pass` / `absent` / `inconclusive`) for
each real CarPlay bring-up milestone.

This tool is strictly offline and conservative:
- It always emits ``vehicle_tested=False`` and ``installable=False``.
- It emits ``real_iphone_verified=False`` unless an explicit real-iPhone
  evidence flag is present and no mock/simulated indicators contradict it.
- It never conflates mocked services with a real phone session.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

STATUS_PASS = "pass"
STATUS_ABSENT = "absent"
STATUS_INCONCLUSIVE = "inconclusive"
VALID_STATUSES = (STATUS_PASS, STATUS_ABSENT, STATUS_INCONCLUSIVE)

MILESTONES: tuple[str, ...] = (
    "service_owned",
    "iap2_transport",
    "ncm_gadget",
    "mdns_discovery",
    "rtsp_handshake",
    "mfi_auth",
    "video_first_frame",
    "audio_active",
    "touch_roundtrip",
)

_MOCK_PATTERNS = (
    re.compile(r"\bphone_mock\b", re.IGNORECASE),
    re.compile(r"\bmock(?:ed|ing)?\s+(?:iphone|carplay|mfi|iap2|service)\b", re.IGNORECASE),
    re.compile(r"\bsimulat(?:ed|or)\s+(?:iphone|carplay|phone)\b", re.IGNORECASE),
    re.compile(r"\bfake[-_ ]?(?:iphone|mfi|iap2)\b", re.IGNORECASE),
)

_MISSING_PATTERNS: dict[str, tuple[re.Pattern[str], ...]] = {
    "service_owned": (
        re.compile(r"CarPlayQtService.*(?:owner\s*=\s*0|not\s+owned|absent)", re.IGNORECASE),
    ),
    "iap2_transport": (
        re.compile(r"\biap2\b.*(?:not\s+found|absent|failed|disabled|missing)", re.IGNORECASE),
    ),
    "ncm_gadget": (
        re.compile(r"\b(?:usb[-_ ]?ncm|g_ncm|ncm\s+gadget)\b.*(?:not\s+found|absent|missing|failed)", re.IGNORECASE),
    ),
    "mdns_discovery": (
        re.compile(r"(?:mdnsd|_carplay-ctrl\._tcp|_airplay\._tcp).*(?:absent|failed|not\s+advertis|timeout|no\s+response)", re.IGNORECASE),
    ),
    "rtsp_handshake": (
        re.compile(r"\brtsp\b.*(?:failed|refused|timeout|404|403|error)", re.IGNORECASE),
    ),
    "mfi_auth": (
        re.compile(r"\bmfi\b.*(?:missing|absent|failed|no\s+(?:chip|coprocessor|auth)|unavailable|error)", re.IGNORECASE),
        re.compile(r"\bauthentication\s+coprocessor\b.*(?:missing|absent|not\s+found|error)", re.IGNORECASE),
    ),
    "video_first_frame": (
        re.compile(r"(?:first\s+frame|video\s+stream|h\.?264).*(?:missing|absent|timeout|none|failed)", re.IGNORECASE),
    ),
    "audio_active": (
        re.compile(r"\baudio\b.*(?:inactive|absent|failed|no\s+audio|muted)", re.IGNORECASE),
    ),
    "touch_roundtrip": (
        re.compile(r"\btouch\b.*(?:failed|timeout|absent|unresponsive|no\s+roundtrip)", re.IGNORECASE),
    ),
}

_PASS_PATTERNS: dict[str, tuple[re.Pattern[str], ...]] = {
    "service_owned": (
        re.compile(
            r"(?:CarPlayQtService[^\n]*owner\s*=\s*1|\bCPS3_PID\b[^\n]*\bmain=([1-9]\d*)\b[^\n]*\bowner=\1\b)",
            re.IGNORECASE,
        ),
        re.compile(
            r"(?:\bNAC_CARPLAY_DIPO_DONE\b[^\n]*\bok=1\b|\bDIPO\b[^\n]*(?:seed[^\n]*\b01\b|=\s*0x?01\b|\b01\b))",
            re.IGNORECASE,
        ),
    ),
    "iap2_transport": (
        re.compile(r"\biap2\b[^\n]*(?:connected|ready|started|session\s+active|link\s+up|ok)", re.IGNORECASE),
    ),
    "ncm_gadget": (
        re.compile(r"\b(?:usb[-_ ]?ncm|g_ncm|ncm\s+gadget|usb0)\b[^\n]*(?:up|bound|ready|configured|active)", re.IGNORECASE),
    ),
    "mdns_discovery": (
        re.compile(r"_carplay-ctrl\._tcp", re.IGNORECASE),
        re.compile(r"_airplay\._tcp", re.IGNORECASE),
    ),
    "rtsp_handshake": (
        re.compile(r"\bRTSP/1\.0\s+200\s+OK\b", re.IGNORECASE),
        re.compile(r"\b(?:SETUP|RECORD|GET\s+/info)\b[^\n]*(?:200\s+OK|ok|success)", re.IGNORECASE),
    ),
    "mfi_auth": (
        re.compile(r"\bmfi\b[^\n]*(?:auth(?:enticated|[\s_-]*ok|[\s_-]*pass|[\s_-]*success)|challenge[\s_-]*verified|signed)", re.IGNORECASE),
        re.compile(r"\bauth-setup\b[^\n]*(?:200\s+OK|success|verified)", re.IGNORECASE),
    ),
    "video_first_frame": (
        re.compile(r"(?:video|h\.?264|carplay)[^\n]*(?:first[-_\s]frame|idr\s+decoded|frame\s+rendered|frame_count\s*=\s*[1-9])", re.IGNORECASE),
    ),
    "audio_active": (
        re.compile(r"\bcarplay\b[^\n]*\baudio\b[^\n]*(?:active|streaming|playing|started|running)", re.IGNORECASE),
        re.compile(r"\baudio\b[^\n]*\bcarplay\b[^\n]*(?:active|streaming|playing|started|running)", re.IGNORECASE),
        re.compile(r"\bcarplay[-_ ]?audio\b[^\n]*(?:active|streaming|playing|started|running)", re.IGNORECASE),
    ),
    "touch_roundtrip": (
        re.compile(r"\btouch\b[^\n]*(?:roundtrip|acked|delivered|received\s+by\s+phone|injected.*ok)", re.IGNORECASE),
    ),
}


def _collect_text_from_bundle(data: dict[str, Any]) -> str:
    parts: list[str] = []
    for key in ("log", "logs", "console_log", "stdout", "stderr", "notes", "evidence"):
        val = data.get(key)
        if isinstance(val, str):
            parts.append(val)
        elif isinstance(val, list):
            parts.extend(str(item) for item in val)
    return "\n".join(parts)


def _detect_mock(text: str, bundle: dict[str, Any] | None) -> bool:
    if bundle:
        if bundle.get("mock") is True or bundle.get("mocked") is True:
            return True
        if bundle.get("simulated") is True:
            return True
        source = str(bundle.get("source", "")).lower()
        if any(tok in source for tok in ("mock", "simulat", "fake")):
            return True
    return any(pat.search(text) for pat in _MOCK_PATTERNS)


def _normalize_status(value: Any) -> str | None:
    if isinstance(value, str):
        v = value.strip().lower()
        if v in VALID_STATUSES:
            return v
    return None


def verify_session(
    text: str = "",
    bundle: dict[str, Any] | None = None,
    *,
    real_iphone_evidence_flag: bool = False,
) -> dict[str, Any]:
    """Evaluate CarPlay milestones from raw log text and/or a JSON bundle."""
    bundle = bundle if isinstance(bundle, dict) else None
    combined_text = "\n".join(
        p for p in (text, _collect_text_from_bundle(bundle) if bundle else "") if p
    )
    mock_detected = _detect_mock(combined_text, bundle)
    warnings: list[str] = []

    carplay_baseline = (
        bundle.get("carplay_baseline")
        if bundle and isinstance(bundle.get("carplay_baseline"), dict)
        else None
    )
    if (
        not combined_text.strip()
        and not (bundle and isinstance(bundle.get("milestones"), dict))
        and carplay_baseline is None
    ):
        warnings.append("empty input: no log text or milestone entries provided")

    if mock_detected:
        warnings.append("mock/simulated indicators detected; cannot verify real iPhone session")

    structured = bundle.get("milestones") if bundle and isinstance(bundle.get("milestones"), dict) else {}
    statuses: dict[str, str] = {}

    for name in MILESTONES:
        explicit = _normalize_status(structured.get(name))
        if explicit is not None:
            statuses[name] = explicit
            continue

        if name == "service_owned" and carplay_baseline is not None and not combined_text.strip():
            owner_info = carplay_baseline.get("owner") if isinstance(carplay_baseline.get("owner"), dict) else {}
            dipo_info = carplay_baseline.get("dipo_pcl") if isinstance(carplay_baseline.get("dipo_pcl"), dict) else {}
            has_owner = bool(
                carplay_baseline.get("carplay_service_owner") == "1"
                or owner_info.get("match") is True
            )
            has_dipo = bool(dipo_info.get("ok") is True)
            if has_owner and has_dipo:
                statuses[name] = STATUS_PASS
            elif has_owner or has_dipo:
                statuses[name] = STATUS_INCONCLUSIVE
            else:
                statuses[name] = STATUS_ABSENT
            continue

        if not combined_text.strip():
            statuses[name] = STATUS_INCONCLUSIVE
            continue

        hit_missing = any(p.search(combined_text) for p in _MISSING_PATTERNS[name])
        if name == "service_owned":
            has_owner = bool(_PASS_PATTERNS[name][0].search(combined_text))
            has_dipo = bool(_PASS_PATTERNS[name][1].search(combined_text))
            if hit_missing:
                statuses[name] = STATUS_ABSENT
            elif has_owner and has_dipo:
                statuses[name] = STATUS_PASS
            elif has_owner or has_dipo:
                statuses[name] = STATUS_INCONCLUSIVE
            else:
                statuses[name] = STATUS_ABSENT
            continue

        if name == "mdns_discovery":
            has_ctrl = bool(_PASS_PATTERNS[name][0].search(combined_text))
            has_airplay = bool(_PASS_PATTERNS[name][1].search(combined_text))
            if hit_missing and not (has_ctrl or has_airplay):
                statuses[name] = STATUS_ABSENT
            elif has_ctrl and has_airplay:
                statuses[name] = STATUS_PASS
            elif has_ctrl or has_airplay:
                statuses[name] = STATUS_INCONCLUSIVE
            else:
                statuses[name] = STATUS_ABSENT
            continue

        hit_pass = any(p.search(combined_text) for p in _PASS_PATTERNS[name])
        if hit_missing and not hit_pass:
            statuses[name] = STATUS_ABSENT
        elif hit_pass and hit_missing:
            statuses[name] = STATUS_INCONCLUSIVE
        elif hit_pass:
            statuses[name] = STATUS_PASS
        else:
            statuses[name] = STATUS_ABSENT

    explicit_real_flag = bool(real_iphone_evidence_flag) or bool(
        bundle and bundle.get("real_iphone_evidence") is True
    )
    if mock_detected:
        real_iphone_verified = False
    else:
        real_iphone_verified = bool(
            explicit_real_flag
            and statuses["mfi_auth"] == STATUS_PASS
            and statuses["video_first_frame"] == STATUS_PASS
        )
        if explicit_real_flag and not real_iphone_verified:
            warnings.append(
                "real_iphone_evidence flag present, but mfi_auth and video_first_frame are not both pass"
            )

    return {
        "schema_version": 1,
        "milestones": statuses,
        "mock_detected": mock_detected,
        "real_iphone_evidence_flag": explicit_real_flag,
        "real_iphone_verified": real_iphone_verified,
        "vehicle_tested": False,
        "installable": False,
        "warnings": warnings,
    }


def load_input(path: Path) -> tuple[str, dict[str, Any] | None]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    if path.suffix.lower() == ".json":
        parsed = json.loads(raw)
        if not isinstance(parsed, dict):
            raise ValueError("JSON bundle root must be an object")
        return "", parsed
    return raw, None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline CarPlay protocol milestone verifier")
    parser.add_argument("input", type=Path, help="Path to CarPlay session log (.log/.txt) or JSON bundle (.json)")
    parser.add_argument(
        "--real-iphone-evidence",
        action="store_true",
        help="Declare explicit real-iPhone evidence (still requires mfi_auth=pass, video_first_frame=pass, and no mocks)",
    )
    parser.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    args = parser.parse_args(argv)

    if not args.input.exists():
        result = {
            "schema_version": 1,
            "error": f"input file not found: {args.input}",
            "milestones": {m: STATUS_INCONCLUSIVE for m in MILESTONES},
            "mock_detected": False,
            "real_iphone_evidence_flag": bool(args.real_iphone_evidence),
            "real_iphone_verified": False,
            "vehicle_tested": False,
            "installable": False,
            "warnings": ["missing input file"],
        }
        print(json.dumps(result, indent=2 if args.pretty else None))
        return 2

    try:
        text, bundle = load_input(args.input)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        result = {
            "schema_version": 1,
            "error": f"malformed input: {exc}",
            "milestones": {m: STATUS_INCONCLUSIVE for m in MILESTONES},
            "mock_detected": False,
            "real_iphone_evidence_flag": bool(args.real_iphone_evidence),
            "real_iphone_verified": False,
            "vehicle_tested": False,
            "installable": False,
            "warnings": ["malformed input"],
        }
        print(json.dumps(result, indent=2 if args.pretty else None))
        return 2

    result = verify_session(
        text=text,
        bundle=bundle,
        real_iphone_evidence_flag=args.real_iphone_evidence,
    )
    print(json.dumps(result, indent=2 if args.pretty else None))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
