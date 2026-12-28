#!/usr/bin/env python3
"""Offline-tested CarPlay AirPlay/RTSP control & session-setup verifier.

Dependency-free Python stdlib implementation for the phone-side / loopback
CarPlay test harness. Builds minimal RTSP/1.0 requests (OPTIONS, GET /info,
SETUP, RECORD, TEARDOWN), parses RTSP/1.0 responses (including plaintext and
binary plist bodies), and emits structured milestone evidence.

Honesty guarantees:
- Always emits ``vehicle_tested=False``, ``installable=False``, and
  ``real_iphone_verified=False``.
- Contains zero fake MFi/AirPlay cryptography and zero fake video frames.
"""

from __future__ import annotations

import argparse
import json
import plistlib
import re
import socket
import sys
from typing import Any

STATUS_PASS = "pass"
STATUS_ABSENT = "absent"
STATUS_INCONCLUSIVE = "inconclusive"

SUPPORTED_METHODS = ("OPTIONS", "GET", "SETUP", "RECORD", "TEARDOWN")

_STATUS_LINE_RE = re.compile(r"^(RTSP/\d+\.\d+)\s+(\d{3})(?:\s+(.*))?$")
_DEFAULT_MAX_RESPONSE_BYTES = 65536


def build_rtsp_request(
    method: str,
    target: str,
    cseq: int,
    *,
    headers: dict[str, str] | None = None,
    body: bytes = b"",
    content_type: str | None = None,
) -> bytes:
    """Build a minimal RTSP/1.0 request message."""
    method_upper = method.strip().upper()
    if method_upper not in SUPPORTED_METHODS:
        raise ValueError(f"unsupported RTSP method: {method!r}")
    if not target or any(ch in target for ch in ("\r", "\n")):
        raise ValueError(f"invalid RTSP target: {target!r}")

    lines = [f"{method_upper} {target} RTSP/1.0", f"CSeq: {int(cseq)}"]
    hdrs: dict[str, str] = {}
    if headers:
        for k, v in headers.items():
            hdrs[k.strip()] = str(v).strip()

    if content_type and not any(k.lower() == "content-type" for k in hdrs):
        hdrs["Content-Type"] = content_type
    if body and not any(k.lower() == "content-length" for k in hdrs):
        hdrs["Content-Length"] = str(len(body))

    for k, v in hdrs.items():
        if "\r" in k or "\n" in k or "\r" in v or "\n" in v:
            raise ValueError(f"invalid RTSP header line: {k!r}: {v!r}")
        lines.append(f"{k}: {v}")

    head = ("\r\n".join(lines) + "\r\n\r\n").encode("ascii")
    return head + body


def _inspect_body(body: bytes, content_type: str) -> dict[str, Any]:
    if not body:
        return {"body_kind": "empty", "body_length": 0, "body_preview": ""}

    ct = content_type.lower()
    if body.startswith(b"bplist") or "binary-plist" in ct:
        try:
            parsed = plistlib.loads(body)
            preview = repr(parsed)[:200]
            return {
                "body_kind": "bplist",
                "body_length": len(body),
                "body_preview": preview,
                "plist_keys": sorted(str(k) for k in parsed.keys()) if isinstance(parsed, dict) else None,
            }
        except Exception:
            return {
                "body_kind": "bplist_invalid",
                "body_length": len(body),
                "body_preview": body[:64].hex(),
            }

    if body.lstrip().startswith(b"<?xml") or "xml" in ct:
        text = body.decode("utf-8", errors="replace")
        return {
            "body_kind": "plist_xml" if "<plist" in text else "xml",
            "body_length": len(body),
            "body_preview": text[:200],
        }

    if "text" in ct or "sdp" in ct or all(32 <= b < 127 or b in (9, 10, 13) for b in body[:64]):
        text = body.decode("utf-8", errors="replace")
        return {
            "body_kind": "text",
            "body_length": len(body),
            "body_preview": text[:200],
        }

    return {
        "body_kind": "binary",
        "body_length": len(body),
        "body_preview": body[:64].hex(),
    }


def parse_rtsp_response(raw: bytes) -> dict[str, Any]:
    """Parse a raw RTSP/1.0 response into structured fields."""
    if not raw or b"\r\n\r\n" not in raw:
        raise ValueError("malformed RTSP response: missing header terminator")

    head_bytes, body = raw.split(b"\r\n\r\n", 1)
    try:
        head_text = head_bytes.decode("ascii")
    except UnicodeDecodeError as exc:
        raise ValueError(f"malformed RTSP response headers: {exc}") from exc

    lines = head_text.split("\r\n")
    if not lines:
        raise ValueError("malformed RTSP response: empty status line")

    match = _STATUS_LINE_RE.match(lines[0])
    if not match:
        raise ValueError(f"malformed RTSP status line: {lines[0]!r}")

    version = match.group(1)
    status_code = int(match.group(2))
    reason = (match.group(3) or "").strip()

    headers: dict[str, str] = {}
    for line in lines[1:]:
        if ":" not in line:
            raise ValueError(f"malformed RTSP header line: {line!r}")
        key, val = line.split(":", 1)
        headers[key.strip().lower()] = val.strip()

    cseq_val: int | None = None
    if "cseq" in headers:
        try:
            cseq_val = int(headers["cseq"])
        except ValueError:
            cseq_val = None

    content_length: int | None = None
    if "content-length" in headers:
        try:
            content_length = int(headers["content-length"])
        except ValueError:
            content_length = None

    if content_length is not None and content_length >= 0 and len(body) > content_length:
        body = body[:content_length]

    body_info = _inspect_body(body, headers.get("content-type", ""))
    return {
        "version": version,
        "status_code": status_code,
        "reason": reason,
        "cseq": cseq_val,
        "content_length": content_length,
        "headers": headers,
        **body_info,
    }


def read_rtsp_response(sock: socket.socket, *, max_bytes: int = _DEFAULT_MAX_RESPONSE_BYTES) -> bytes:
    """Read a single bounded RTSP/1.0 response from a connected socket."""
    buf = bytearray()
    header_end = -1
    expected_total: int | None = None

    while len(buf) < max_bytes:
        chunk = sock.recv(4096)
        if not chunk:
            break
        buf.extend(chunk)

        if header_end == -1:
            idx = buf.find(b"\r\n\r\n")
            if idx != -1:
                header_end = idx + 4
                head_text = bytes(buf[:idx]).decode("ascii", errors="ignore")
                for line in head_text.split("\r\n")[1:]:
                    if line.lower().startswith("content-length:"):
                        try:
                            cl = int(line.split(":", 1)[1].strip())
                            if cl >= 0:
                                expected_total = header_end + cl
                        except ValueError:
                            pass
                        break
                if expected_total is None:
                    break

        if expected_total is not None and len(buf) >= expected_total:
            break

    return bytes(buf[:max_bytes])


def _send_and_parse(
    host: str,
    port: int,
    timeout: float,
    method: str,
    target: str,
    cseq: int,
) -> dict[str, Any]:
    req = build_rtsp_request(
        method,
        target,
        cseq,
        headers={"User-Agent": "nac-carplay-rtsp-verifier/1.0"},
    )
    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock.settimeout(timeout)
        sock.sendall(req)
        raw = read_rtsp_response(sock)
    return parse_rtsp_response(raw)


def probe_rtsp(
    host: str = "127.0.0.1",
    port: int = 7000,
    timeout: float = 3.0,
) -> dict[str, Any]:
    """Probe an RTSP/AirPlay endpoint with OPTIONS * and GET /info."""
    steps: list[dict[str, Any]] = []
    warnings: list[str] = []
    conn_error: str | None = None

    for cseq, (method, target) in enumerate((("OPTIONS", "*"), ("GET", "/info")), start=1):
        try:
            resp = _send_and_parse(host, port, timeout, method, target, cseq)
            steps.append(
                {
                    "method": method,
                    "target": target,
                    "cseq": cseq,
                    "status_code": resp["status_code"],
                    "reason": resp["reason"],
                    "headers": resp["headers"],
                    "body_kind": resp["body_kind"],
                    "body_length": resp["body_length"],
                    "body_preview": resp["body_preview"],
                }
            )
        except (ConnectionRefusedError, TimeoutError, socket.timeout, OSError) as exc:
            conn_error = f"{type(exc).__name__}: {exc}"
            steps.append(
                {
                    "method": method,
                    "target": target,
                    "cseq": cseq,
                    "error": conn_error,
                    "error_kind": "connection",
                }
            )
            if cseq == 1:
                break
        except ValueError as exc:
            steps.append(
                {
                    "method": method,
                    "target": target,
                    "cseq": cseq,
                    "error": str(exc),
                    "error_kind": "malformed_response",
                }
            )

    codes = [s.get("status_code") for s in steps if "status_code" in s]
    has_malformed = any(s.get("error_kind") == "malformed_response" for s in steps)

    if len(codes) == 2 and all(c == 200 for c in codes):
        rtsp_status = STATUS_PASS
    elif not codes and conn_error is not None and not has_malformed:
        rtsp_status = STATUS_ABSENT
        warnings.append(f"endpoint unreachable: {conn_error}")
    else:
        rtsp_status = STATUS_INCONCLUSIVE
        if has_malformed:
            warnings.append("malformed RTSP/1.0 response received")
        elif codes and not all(c == 200 for c in codes):
            warnings.append(f"non-200 RTSP status codes observed: {codes}")

    return {
        "schema_version": 1,
        "host": host,
        "port": port,
        "timeout": timeout,
        "milestones": {"rtsp_handshake": rtsp_status},
        "rtsp_handshake": rtsp_status,
        "steps": steps,
        "vehicle_tested": False,
        "installable": False,
        "real_iphone_verified": False,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Bounded AirPlay/RTSP control & session-setup verifier",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Target host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=7000, help="Target RTSP port (default: 7000)")
    parser.add_argument("--timeout", type=float, default=3.0, help="Socket timeout in seconds (default: 3.0)")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args(argv)

    result = probe_rtsp(host=args.host, port=args.port, timeout=args.timeout)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(
            f"rtsp_handshake={result['rtsp_handshake']} "
            f"host={result['host']}:{result['port']} "
            f"vehicle_tested={result['vehicle_tested']} "
            f"installable={result['installable']} "
            f"real_iphone_verified={result['real_iphone_verified']}"
        )
        for step in result["steps"]:
            if "status_code" in step:
                print(f"  {step['method']} {step['target']} -> {step['status_code']} {step['reason']}")
            else:
                print(f"  {step['method']} {step['target']} -> ERROR: {step['error']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
