#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Dependency-free CarPlay D-Bus focus responder and state machine (offline).

The responder models the generic video/audio/navigation focus-response pattern
used during headless CarPlay RTSP/AirPlay bring-up:

* focus requests become ``setVideoFocus`` / ``setAudioFocus`` /
  ``setNavigationFocus`` D-Bus method calls with signature ``sii`` and
  arguments ``(device, mapped_value, flag)``; a request value of 4 maps to 3
  for audio and navigation, matching the generic focus-response helper;
* a small state machine tracks the active focus value/device per kind and
  emits a shaped D-Bus message for each transition;
* it also understands inbound ``set<Kind>Focus`` D-Bus METHOD_CALLs and returns
  shaped METHOD_RETURN or ERROR messages without touching a real bus.

Everything here is pure Python standard library and offline: no sockets, no
subprocesses, no hardcoded binary offsets, and no MFi/FairPlay authentication.
At an authentication boundary (iAP2 AUTH_REQUIRED, RTSP_AUTH_REQUIRED, or an
RTSP 401/403/407 response from harness probe evidence) the responder stops
cleanly: it freezes its state and refuses further focus changes instead of
fabricating a successful authentication.  Honest scope: vehicle_tested=false,
installable=false, installability_verified=false.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass
from enum import Enum
from typing import Any, Mapping

FOCUS_KINDS = ("Video", "Audio", "Navigation")
_KIND_ALIASES = {
    "video": "Video",
    "v": "Video",
    "audio": "Audio",
    "a": "Audio",
    "navigation": "Navigation",
    "nav": "Navigation",
    "n": "Navigation",
}
FOCUS_METHODS = {kind: "set%sFocus" % kind for kind in FOCUS_KINDS}
_METHOD_KINDS = {method: kind for kind, method in FOCUS_METHODS.items()}
FOCUS_SIGNATURE = "sii"
FOCUS_FLAG = 1
FOCUS_MAX_VALUE = 4
FOCUS_REQUEST = 4
FOCUS_MAPPED_NON_VIDEO = 3

DEFAULT_DEVICE = "carplay"
DEFAULT_DESTINATION = "com.ovip.carplay.CarPlayQtService"
DEFAULT_PATH = "/com/ovip/carplay/CarPlayQtService"
DEFAULT_INTERFACE = "com.ovip.carplay.CarPlayFocus"

AUTH_ERROR_NAME = "com.ovip.carplay.Focus.Error.AuthenticationRequired"
INVALID_ARGS_ERROR_NAME = "org.freedesktop.DBus.Error.InvalidArgs"
UNKNOWN_METHOD_ERROR_NAME = "org.freedesktop.DBus.Error.UnknownMethod"
STOPPED_ERROR_NAME = "org.freedesktop.DBus.Error.Disconnected"

_MEMBER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_DOTTED_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)+$")
_UNIQUE_RE = re.compile(r"^:[A-Za-z0-9_.]+$")
_PATH_RE = re.compile(r"^/(?:[A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*)?$")
_RTSP_STATUS_RE = re.compile(r"^\s*RTSP/\d\.\d\s+(\d{3})\b", re.MULTILINE)
_SUPPORTED_SIGNATURE = frozenset("siub")
_MESSAGE_TYPES = frozenset(
    ("method_call", "method_return", "signal", "error")
)


class FocusError(ValueError):
    """Invalid focus kind, value, device or D-Bus argument."""


class AuthBoundaryError(PermissionError):
    """Focus work stopped at an authentication boundary (no fake auth)."""


class ResponderStoppedError(RuntimeError):
    """The responder was explicitly stopped and refuses focus updates."""


class FocusPhase(str, Enum):
    """Lifecycle of the offline focus responder."""

    READY = "ready"
    AUTH_REQUIRED = "auth_required"
    STOPPED = "stopped"


def _normalise_kind(kind):
    if not isinstance(kind, str):
        raise FocusError("focus kind must be a string")
    normalised = _KIND_ALIASES.get(kind.strip().lower())
    if normalised is None:
        raise FocusError("unknown focus kind %r (expected Video, Audio or "
                         "Navigation)" % (kind,))
    return normalised


def _validate_value(value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise FocusError("focus value must be an integer 0..%d" % FOCUS_MAX_VALUE)
    if not 0 <= value <= FOCUS_MAX_VALUE:
        raise FocusError("focus value must be in 0..%d" % FOCUS_MAX_VALUE)
    return value


def _validate_device(device):
    if not isinstance(device, str) or not device or "\x00" in device:
        raise FocusError("focus device must be a non-empty string without NUL")
    try:
        device.encode("utf-8")
    except UnicodeEncodeError:
        raise FocusError("focus device must be valid UTF-8") from None
    return device


def map_focus_value(kind, value):
    """Map a generic focus request value (4 -> 3 for audio/navigation)."""
    normalised = _normalise_kind(kind)
    value = _validate_value(value)
    if normalised != "Video" and value == FOCUS_REQUEST:
        return FOCUS_MAPPED_NON_VIDEO
    return value


def focus_reply(kind, value, device):
    """Return ``(method, signature, args)`` for one generic focus reply.

    Matches the generic focus-response pattern: ``set<Kind>Focus`` with
    signature ``sii`` and arguments ``(device, mapped, 1)``.
    """
    normalised = _normalise_kind(kind)
    device = _validate_device(device)
    mapped = map_focus_value(normalised, value)
    return FOCUS_METHODS[normalised], FOCUS_SIGNATURE, (device, mapped, FOCUS_FLAG)


def _align(offset, alignment=4):
    remainder = offset % alignment
    return offset if remainder == 0 else offset + alignment - remainder


def validate_signature(signature):
    """Validate a signature consisting of the supported basic types only."""
    if not isinstance(signature, str):
        raise FocusError("D-Bus signature must be a string")
    for char in signature:
        if char not in _SUPPORTED_SIGNATURE:
            raise FocusError("unsupported D-Bus signature character %r" % char)
    return signature


def encode_body(signature, body):
    """Encode basic-type D-Bus body arguments (little-endian, aligned to 4)."""
    validate_signature(signature)
    body = tuple(body)
    if len(body) != len(signature):
        raise FocusError("body length %d does not match signature %r"
                         % (len(body), signature))
    out = bytearray()
    for char, value in zip(signature, body):
        padding = _align(len(out)) - len(out)
        out.extend(b"\x00" * padding)
        if char == "s":
            if not isinstance(value, str) or "\x00" in value:
                raise FocusError("D-Bus string argument must be a NUL-free string")
            try:
                encoded = value.encode("utf-8")
            except UnicodeEncodeError:
                raise FocusError("D-Bus string argument must be valid UTF-8") from None
            out.extend(struct.pack("<I", len(encoded)))
            out.extend(encoded)
            out.append(0)
        elif char == "i":
            if isinstance(value, bool) or not isinstance(value, int):
                raise FocusError("D-Bus int32 argument must be an integer")
            try:
                out.extend(struct.pack("<i", value))
            except struct.error:
                raise FocusError("D-Bus int32 argument out of range") from None
        elif char == "u":
            if isinstance(value, bool) or not isinstance(value, int):
                raise FocusError("D-Bus uint32 argument must be an integer")
            try:
                out.extend(struct.pack("<I", value))
            except struct.error:
                raise FocusError("D-Bus uint32 argument out of range") from None
        elif char == "b":
            if not isinstance(value, (bool, int)) or value not in (0, 1, False, True):
                raise FocusError("D-Bus boolean argument must be True/False or 0/1")
            out.extend(struct.pack("<I", 1 if value else 0))
    return bytes(out)


def decode_body(signature, data):
    """Decode a body produced by :func:`encode_body`; reject trailing bytes."""
    validate_signature(signature)
    data = bytes(data)
    offset = 0
    args = []
    for char in signature:
        offset = _align(offset)
        if offset > len(data):
            raise FocusError("truncated D-Bus body")
        if char == "s":
            if offset + 4 > len(data):
                raise FocusError("truncated D-Bus string length")
            length = struct.unpack_from("<I", data, offset)[0]
            offset += 4
            end = offset + length
            if end + 1 > len(data) or data[end] != 0:
                raise FocusError("truncated or unterminated D-Bus string")
            try:
                args.append(data[offset:end].decode("utf-8"))
            except UnicodeDecodeError:
                raise FocusError("invalid UTF-8 in D-Bus string") from None
            offset = end + 1
        elif char == "i":
            if offset + 4 > len(data):
                raise FocusError("truncated D-Bus int32")
            args.append(struct.unpack_from("<i", data, offset)[0])
            offset += 4
        elif char == "u":
            if offset + 4 > len(data):
                raise FocusError("truncated D-Bus uint32")
            args.append(struct.unpack_from("<I", data, offset)[0])
            offset += 4
        elif char == "b":
            if offset + 4 > len(data):
                raise FocusError("truncated D-Bus boolean")
            raw = struct.unpack_from("<I", data, offset)[0]
            if raw not in (0, 1):
                raise FocusError("invalid D-Bus boolean value")
            args.append(bool(raw))
            offset += 4
    if offset != len(data):
        raise FocusError("trailing bytes in D-Bus body")
    return tuple(args)


def _validate_dotted(value, what):
    if value is None:
        return None
    if not isinstance(value, str) or not _DOTTED_RE.match(value):
        raise FocusError("%s must be a dotted D-Bus name" % what)
    return value


def _validate_destination(value):
    if value is None:
        return None
    if isinstance(value, str) and (_DOTTED_RE.match(value) or _UNIQUE_RE.match(value)):
        return value
    raise FocusError("D-Bus destination must be a bus or unique name")


def _validate_path(value):
    if value is None:
        return None
    if not isinstance(value, str) or not _PATH_RE.match(value):
        raise FocusError("D-Bus object path is invalid")
    return value


@dataclass(frozen=True)
class DBusMessage:
    """A shaped D-Bus message; no bus connection is implied or opened."""

    message_type: str
    member: str = ""
    signature: str = ""
    body: tuple[Any, ...] = ()
    destination: str | None = None
    path: str | None = None
    interface: str | None = None
    error_name: str | None = None

    def __post_init__(self):
        if self.message_type not in _MESSAGE_TYPES:
            raise FocusError("unknown D-Bus message type %r" % self.message_type)
        if self.message_type in ("method_call", "signal"):
            if not isinstance(self.member, str) or not _MEMBER_RE.match(self.member):
                raise FocusError("D-Bus member must be a valid identifier")
        elif self.member and (not isinstance(self.member, str)
                              or not _MEMBER_RE.match(self.member)):
            raise FocusError("D-Bus member must be empty or a valid identifier")
        if self.message_type == "error":
            if not isinstance(self.error_name, str) or not _DOTTED_RE.match(self.error_name):
                raise FocusError("D-Bus error message requires a dotted error_name")
        elif self.error_name is not None:
            raise FocusError("error_name is only valid on error messages")
        _validate_destination(self.destination)
        _validate_path(self.path)
        _validate_dotted(self.interface, "interface")
        validate_signature(self.signature)
        body = tuple(self.body)
        if len(body) != len(self.signature):
            raise FocusError("body length does not match signature")
        # Validate/encode each argument once here so malformed messages cannot
        # be constructed at all.
        encode_body(self.signature, body)
        object.__setattr__(self, "body", body)

    def encode_body(self):
        return encode_body(self.signature, self.body)

    def to_dict(self):
        return {
            "message_type": self.message_type,
            "member": self.member,
            "signature": self.signature,
            "body": list(self.body),
            "destination": self.destination,
            "path": self.path,
            "interface": self.interface,
            "error_name": self.error_name,
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, Mapping):
            raise FocusError("D-Bus message description must be a mapping")
        return cls(
            message_type=data["message_type"],
            member=data.get("member", ""),
            signature=data.get("signature", ""),
            body=tuple(data.get("body", ())),
            destination=data.get("destination"),
            path=data.get("path"),
            interface=data.get("interface"),
            error_name=data.get("error_name"),
        )


def shape_method_call(member, signature, body, *,
                      destination=DEFAULT_DESTINATION, path=DEFAULT_PATH,
                      interface=DEFAULT_INTERFACE):
    return DBusMessage(
        "method_call", member=member, signature=signature, body=tuple(body),
        destination=destination, path=path, interface=interface)


def shape_focus_call(kind, value, device=DEFAULT_DEVICE, *,
                     destination=DEFAULT_DESTINATION, path=DEFAULT_PATH,
                     interface=DEFAULT_INTERFACE):
    """Shape the outbound ``set<Kind>Focus`` D-Bus METHOD_CALL for a request."""
    method, signature, args = focus_reply(kind, value, device)
    return shape_method_call(method, signature, args, destination=destination,
                             path=path, interface=interface)


def shape_method_return(*, destination=None, interface=None):
    return DBusMessage("method_return", destination=destination,
                       interface=interface)


def shape_error(error_name, text="", *, destination=None, interface=None):
    if text:
        return DBusMessage("error", signature="s", body=(str(text),),
                           destination=destination, interface=interface,
                           error_name=error_name)
    return DBusMessage("error", destination=destination, interface=interface,
                       error_name=error_name)


def shape_signal(member, signature, body, *, path=DEFAULT_PATH,
                 interface=DEFAULT_INTERFACE):
    return DBusMessage("signal", member=member, signature=signature,
                       body=tuple(body), path=path, interface=interface)


def dbus_send_argv(message, *, bus="--system"):
    """Return ``dbus-send`` argv for a shaped METHOD_CALL (offline planning)."""
    if not isinstance(message, DBusMessage) or message.message_type != "method_call":
        raise FocusError("only shaped method_call messages map to dbus-send")
    if not message.destination or not message.path or not message.interface:
        raise FocusError("method_call needs destination, path and interface")
    argv = [bus, "--print-reply", "--dest=%s" % message.destination,
            message.path, "%s.%s" % (message.interface, message.member)]
    for char, value in zip(message.signature, message.body):
        if char in ("s", "i"):
            kind = "string" if char == "s" else "int32"
            argv.append("%s:%s" % (kind, value))
        elif char == "u":
            argv.append("uint32:%s" % value)
        elif char == "b":
            argv.append("boolean:%s" % ("true" if value else "false"))
    return argv


@dataclass(frozen=True)
class FocusTransition:
    """One accepted focus request and the resulting shaped D-Bus message."""

    kind: str
    requested: int
    mapped: int
    device: str
    previous_value: int
    previous_device: str | None
    current_value: int
    current_device: str | None
    active: bool
    changed: bool
    message: DBusMessage

    def to_dict(self):
        return {
            "kind": self.kind,
            "requested": self.requested,
            "mapped": self.mapped,
            "device": self.device,
            "previous_value": self.previous_value,
            "previous_device": self.previous_device,
            "current_value": self.current_value,
            "current_device": self.current_device,
            "active": self.active,
            "changed": self.changed,
            "message": self.message.to_dict(),
        }


@dataclass
class _FocusSlot:
    value: int = 0
    device: str | None = None
    requested: int | None = None
    active: bool = False

    def as_dict(self):
        return {
            "value": self.value,
            "device": self.device,
            "requested": self.requested,
            "active": self.active,
        }


def _stage_name(owner):
    name = getattr(owner, "name", None)
    return name if isinstance(name, str) else (None if owner is None else str(owner))


def classify_harness_probe(probe):
    """Classify probe_live/harness evidence without touching the network.

    Accepts a probe dict, a JSON string or raw ``probe.txt`` text.  Returns a
    dict with ``reachable``, ``status_code``, ``auth_required`` and ``reason``.
    RTSP 401/403/407 (or a ``WWW-Authenticate`` header) is an auth boundary;
    a 2xx RTSP status is merely reachable and never implies authentication.
    """
    status_code = None
    auth_required = False
    reachable = False
    raw = []
    reason = "no-rtsp-evidence"

    if isinstance(probe, (bytes, bytearray)):
        probe = bytes(probe).decode("utf-8", "replace")
    if isinstance(probe, str):
        text = probe.strip()
        if text.startswith(("{", "[")):
            import json
            try:
                parsed = json.loads(text)
            except ValueError:
                parsed = None
            if isinstance(parsed, Mapping):
                return classify_harness_probe(parsed)
        raw.append(text)
        match = _RTSP_STATUS_RE.search(text)
        if match:
            status_code = int(match.group(1))
        if "www-authenticate" in text.lower():
            auth_required = True
        if status_code is not None:
            reachable = True
            auth_required = auth_required or status_code in (401, 403, 407)
            reason = "rtsp-auth-required" if auth_required else (
                "rtsp-reachable" if 200 <= status_code < 300 else "rtsp-status")
        elif text:
            reason = "no-rtsp-evidence"
    elif isinstance(probe, Mapping):
        rtsp = probe.get("rtsp")
        source = rtsp if isinstance(rtsp, Mapping) else probe
        if isinstance(source, Mapping):
            status = source.get("info_status")
            if isinstance(status, str):
                raw.append(status)
                match = _RTSP_STATUS_RE.search(status)
                if match:
                    status_code = int(match.group(1))
            elif isinstance(status, int) and not isinstance(status, bool):
                status_code = status
            raw_response = source.get("raw_response")
            if isinstance(raw_response, str):
                raw.append(raw_response)
                if "www-authenticate" in raw_response.lower():
                    auth_required = True
            if status_code is None:
                for line in "\n".join(raw).splitlines():
                    match = _RTSP_STATUS_RE.search(line)
                    if match:
                        status_code = int(match.group(1))
                        break
            responded = source.get("responded")
            if responded:
                reachable = True
            if status_code is not None:
                reachable = True
                auth_required = auth_required or status_code in (401, 403, 407)
                reason = "rtsp-auth-required" if auth_required else (
                    "rtsp-reachable" if 200 <= status_code < 300 else "rtsp-status")
            elif raw_response is None and source.get("error"):
                reason = "probe-error"
            if auth_required:
                reason = "rtsp-auth-required"
    else:
        reason = "invalid-probe-evidence"

    if auth_required:
        reason = "rtsp-auth-required"
    return {
        "reachable": reachable,
        "status_code": status_code,
        "auth_required": auth_required,
        "reason": reason,
    }


class FocusResponder:
    """State machine for CarPlay video/audio/navigation focus coordination."""

    def __init__(self, *, device=DEFAULT_DEVICE,
                 destination=DEFAULT_DESTINATION, path=DEFAULT_PATH,
                 interface=DEFAULT_INTERFACE):
        self.device = _validate_device(device)
        self.destination = _validate_destination(destination)
        self.path = _validate_path(path)
        self.interface = _validate_dotted(interface, "interface")
        self.phase = FocusPhase.READY
        self.stop_reason = None
        self.phone_stage = None
        self.phone_network = None
        self.harness_outcome = None
        self._phone = None
        self._slots = {kind: _FocusSlot() for kind in FOCUS_KINDS}
        self.history = []

    # -- lifecycle / auth boundary -------------------------------------
    @property
    def is_blocked(self):
        return self.phase is not FocusPhase.READY

    def _check_ready(self):
        if self.phase is FocusPhase.AUTH_REQUIRED:
            raise AuthBoundaryError(
                self.stop_reason or "authentication requires a real peer")
        if self.phase is FocusPhase.STOPPED:
            raise ResponderStoppedError(
                self.stop_reason or "focus responder is stopped")

    def stop_at_auth_boundary(self, reason="authentication requires a real peer"):
        """Freeze the responder at an auth boundary; never fake credentials."""
        if self.phase is FocusPhase.READY:
            self.phase = FocusPhase.AUTH_REQUIRED
            self.stop_reason = str(reason) or "authentication requires a real peer"
        return self.phase

    def stop(self, reason="focus responder stopped"):
        if self.phase is not FocusPhase.STOPPED:
            self.phase = FocusPhase.STOPPED
            self.stop_reason = str(reason)
        return self.phase

    def sync_from_phone(self, phone):
        """Mirror phone_sim milestones; stop cleanly at any auth boundary."""
        stage = _stage_name(getattr(phone, "stage", None))
        network = _stage_name(getattr(phone, "network", None))
        self.phone_stage = stage
        self.phone_network = network
        if stage == "AUTH_REQUIRED":
            self.stop_at_auth_boundary("iAP2 authentication requires a real peer")
        elif network == "RTSP_AUTH_REQUIRED":
            self.stop_at_auth_boundary("RTSP authentication requires a real peer")
        return self.phase

    def bind_phone(self, phone):
        """Attach to a carplay_phone_sim.Phone (observer hook when present)."""
        self._phone = phone
        attach = getattr(phone, "attach_responder", None)
        if callable(attach):
            attach(self)
        else:
            self.sync_from_phone(phone)
        return self

    # -- focus transitions ---------------------------------------------
    def transition(self, kind, value, device=None):
        """Apply one focus request and return its :class:`FocusTransition`."""
        self._check_ready()
        normalised = _normalise_kind(kind)
        value = _validate_value(value)
        device = self.device if device is None else _validate_device(device)
        mapped = map_focus_value(normalised, value)
        slot = self._slots[normalised]
        previous_value, previous_device = slot.value, slot.device
        active = mapped != 0
        current_device = device if active else None
        changed = (previous_value != mapped) or (previous_device != current_device)
        slot.value = mapped
        slot.requested = value
        slot.device = current_device
        slot.active = active
        message = shape_focus_call(
            normalised, value, device, destination=self.destination,
            path=self.path, interface=self.interface)
        result = FocusTransition(
            kind=normalised, requested=value, mapped=mapped, device=device,
            previous_value=previous_value, previous_device=previous_device,
            current_value=mapped, current_device=current_device,
            active=active, changed=changed, message=message)
        self.history.append(result)
        return result

    def request(self, kind, value, device=None):
        """Apply a focus request and return the shaped D-Bus METHOD_CALL."""
        return self.transition(kind, value, device).message

    respond = request
    handle = request

    def release(self, kind, device=None):
        """Release focus for one kind (value 0) and return the shaped call."""
        return self.request(kind, 0, device)

    def current(self, kind):
        """Return a copy of the focus slot dict for one kind."""
        return self._slots[_normalise_kind(kind)].as_dict()

    def snapshot(self):
        return {
            "phase": self.phase.value,
            "blocked": self.is_blocked,
            "reason": self.stop_reason,
            "device": self.device,
            "destination": self.destination,
            "path": self.path,
            "interface": self.interface,
            "phone_stage": self.phone_stage,
            "phone_network": self.phone_network,
            "harness_outcome": self.harness_outcome,
            "focus": {kind: self._slots[kind].as_dict()
                      for kind in FOCUS_KINDS},
            "transitions": len(self.history),
        }

    # -- inbound D-Bus METHOD_CALL handling ----------------------------
    def handle_call(self, message):
        """Handle an inbound ``set<Kind>Focus`` call; return a D-Bus reply.

        Malformed calls get a shaped D-Bus ERROR.  At an auth boundary the
        call gets an AuthenticationRequired ERROR and state stays frozen; no
        method return is ever fabricated there.
        """
        if isinstance(message, Mapping):
            try:
                message = DBusMessage.from_dict(message)
            except (KeyError, FocusError) as exc:
                return shape_error(INVALID_ARGS_ERROR_NAME, str(exc))
        if not isinstance(message, DBusMessage):
            return shape_error(INVALID_ARGS_ERROR_NAME,
                               "expected a shaped D-Bus message")
        if message.message_type != "method_call":
            return shape_error(INVALID_ARGS_ERROR_NAME,
                               "expected a D-Bus METHOD_CALL")
        if self.interface and message.interface not in (None, self.interface):
            return shape_error(UNKNOWN_METHOD_ERROR_NAME,
                               "unknown focus interface %s" % message.interface)
        kind = _METHOD_KINDS.get(message.member)
        if kind is None:
            return shape_error(UNKNOWN_METHOD_ERROR_NAME,
                               "unknown focus method %s" % message.member)
        if message.signature != FOCUS_SIGNATURE or len(message.body) != 3:
            return shape_error(INVALID_ARGS_ERROR_NAME,
                               "set%sFocus expects signature sii" % kind)
        device, value, _flag = message.body
        try:
            self.transition(kind, value, device)
        except AuthBoundaryError as exc:
            return shape_error(AUTH_ERROR_NAME, str(exc))
        except ResponderStoppedError as exc:
            return shape_error(STOPPED_ERROR_NAME, str(exc))
        except FocusError as exc:
            return shape_error(INVALID_ARGS_ERROR_NAME, str(exc))
        return shape_method_return()

    handle_message = handle_call

    # -- harness evidence integration ----------------------------------
    def apply_harness_probe(self, probe):
        """Apply probe_live/harness evidence; stop on RTSP auth responses."""
        outcome = classify_harness_probe(probe)
        self.harness_outcome = outcome
        if outcome["auth_required"]:
            self.stop_at_auth_boundary("RTSP authentication requires a real peer")
        return outcome


def bind_phone(phone, responder=None):
    """Create (or reuse) a responder bound to a phone_sim Phone instance."""
    responder = FocusResponder() if responder is None else responder
    return responder.bind_phone(phone)


def responder_from_harness_probe(probe, *, device=DEFAULT_DEVICE):
    """Create a responder already synchronized with harness probe evidence."""
    responder = FocusResponder(device=device)
    outcome = responder.apply_harness_probe(probe)
    return responder, outcome


def main(argv=None):
    """Offline smoke CLI: show the state machine without opening any bus."""
    import argparse
    import json
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kind", choices=("Video", "Audio", "Navigation"),
                        default="Video")
    parser.add_argument("--value", type=int, default=FOCUS_REQUEST)
    parser.add_argument("--device", default=DEFAULT_DEVICE)
    parser.add_argument("--probe", help="optional probe_live JSON/text file")
    args = parser.parse_args(argv)
    responder = FocusResponder(device=args.device)
    if args.probe:
        with open(args.probe, "r", encoding="utf-8") as handle:
            responder.apply_harness_probe(handle.read())
    output = {"state": responder.snapshot()}
    if not responder.is_blocked:
        output["call"] = responder.request(args.kind, args.value).to_dict()
    print(json.dumps(output, indent=2))
    return 0 if not responder.is_blocked else 3


if __name__ == "__main__":
    raise SystemExit(main())
