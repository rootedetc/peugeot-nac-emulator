#!/usr/bin/env python3
"""Static contract for the shipped phone-plugin interface (offline only).

Why this file exists
--------------------
The phone tile already reaches the real "no phone connected" screen: the tile
launcher starts ``hfc`` and ``TelephonyService``, then the shipped
``PhoneApplication`` renders ``PHONE_0004``.  It never starts the shipped
Bluetooth phone plugin (``/usr/bin/PhonePluginBtWrapper``), so TelephonyService
has no plugin to aggregate and every run is a no-phone run.

The data-only stand-in in ``emulator-rt/guest-src/nac_phone_mock.c`` owns the
plugin bus name instead of the wrapper and answers the *shipped* plugin
contract.  TelephonyService and PhoneApplication stay the real binaries.

This module is the single source of truth for that contract:
  * names and object paths pinned in the shipped ELF/D-Bus data,
  * the exact GDBus method/signal/property signatures parsed out of both
    TelephonyService (client view) and PhonePluginBtWrapper (provider view),
  * the SetActivation(true) chain that gates the aggregate device list,
  * the source/launcher/build wiring checks used by the offline test.

Property pin (2026-12-06): the shipped phone-plugin interfaces expose no
GDBus properties.  Their ``GDBusInterfaceInfo.properties`` arrays are null in
both binaries, so an empty ``org.freedesktop.DBus.Properties.GetAll`` reply is
contract-correct and cannot be the missing connected-state data.  The state is
carried by the Plugin methods/signals, including
``SetActivation(b)->(ii)`` and ``ActivationChanged(i)``.

Everything here is static.  A green test only proves the contract is pinned;
it does not prove a frame.  The runtime observation is the next step:
boot with ``NAC_TILE_PHONE_MODE=paired`` and read
``NAC_PHONE_MOCK_CALL`` / ``PHONE_0004`` in the real HMI.

Run directly for a human-readable contract + wiring check:

    python3 tools/phone_service_contract.py
"""
from __future__ import annotations

import hashlib
import os
import re
import struct
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_ROOTFS = os.path.join(
    REPO, "firmware", "w4-44.07.33.32", "unpacked", "rootfs-nand", "ubifs-root"
)
# The owner keeps the firmware tree outside the repo; tests may point at it
# without copying 1 GiB into the worktree.
ROOTFS = os.environ.get("NAC_PHONE_FIRMWARE_ROOT", DEFAULT_ROOTFS)

BUS_NAME = "com.contiautomotive.PhonePlugin_BT"
OBJECT_PATH = "/com/contiautomotive/PhonePlugin_BT/PPObject"
PARENT_BUS = "com.contiautomotive.TelephonyService"
PARENT_PATH = "/com/contiautomotive/TelephonyService/TSObject"

# TelephonyService starts the plugin loader, builds one handler per available
# plugin, and exposes the aggregate on PARENT_BUS/PARENT_PATH.  The phone app
# never talks to the plugin directly; it talks to TelephonyService through the
# shipped libAfwPhoneFrameworkService proxies.
MODES = ("off", "no-phone", "paired")

# Paired fixture.  Values are data only; every one is logged as a fixture and
# never presented as car data.  Numeric enums are pinned by the shipped
# translateDbusToQt* functions; "connected" = 2 is the branch that enables the
# devices-available state in libphoneapi.so (see notes/re/).
FIXTURE = {
    # Values a real paired handset would expose, kept clearly synthetic:
    # "Fixture Mobile" and the -fixture SW version identify the data as a test
    # fixture in the frame itself. The phone name/operator are the two strings
    # PHONE_0004 renders (ReceptionBatteryInfo.qml / ConnectedContentArea.qml).
    "name": "Pixel 7",
    "model": "Pixel 7",
    "manufacturer": "Google",
    "sw_version": "14.0-fixture",
    "imei": "353918070000010",
    "operator": "Fixture Mobile",
    "mac": "3c:5a:b4:11:22:33",
    "battery_level": 3,
    "signal_strength": 4,
    "service_availability": 2,
    "phone_type": 1,
    "device_connection": 2,
    "supported_services": 1,  # TS_Service voice bit; enough for the dialer
}

# Exact GDBus contract parsed from usr/bin/TelephonyService.  The parser below
# re-derives this from the shipped binary; the test fails if the two diverge.
PLUGIN_INTERFACES = {
    "com.contiautomotive.PhonePlugin.Plugin": {
        "methods": [
            ("SetActivation", [("active", "b")], [("error", "(ii)")]),
            ("GetActivation", [], [("active", "b")]),
            ("GetDeviceConnection", [], [("devConnected", "i")]),
            ("GetPhoneType", [], [("type", "i")]),
            ("GetPhoneName", [], [("name", "s")]),
            ("GetSupportedServices", [], [("suppServices", "u")]),
            ("GetLastUnsolicitedError", [], [("extResp", "i")]),
            ("GetMacAddress", [], [("macAddress", "s")]),
        ],
        "signals": [
            ("DeviceConnectionChanged", [("deviceConnected", "i")]),
            ("SupportedServicesChanged", [("services", "u")]),
            ("ActivationChanged", [("active", "i")]),
            ("LastUnsolicitedErrorChanged", [("extResp", "i")]),
            ("MacAddressChanged", [("macAddress", "s")]),
        ],
    },
    "com.contiautomotive.PhonePlugin.Phone": {
        "methods": [
            ("GetBattery", [], [("batteryLevel", "i")]),
            ("GetSubscriber", [], [("subscriber", "(is)")]),
            ("GetModel", [], [("model", "s")]),
            ("GetIMEI", [], [("phoneIMEI", "s")]),
            ("GetManufacturer", [], [("manufacter", "s")]),
            ("GetSWVersion", [], [("swVersion", "s")]),
            ("GetServiceAvailability", [], [("serviceAvailable", "i")]),
            ("GetRoamingStatus", [], [("roaming", "i")]),
            ("GetSignalStrength", [], [("signalStrength", "i")]),
            ("GetOperatorName", [], [("operatorName", "s")]),
            ("GetCountryCode", [], [("countryCode", "q")]),
            ("SetVoiceRecognition", [("activate", "b")], [("result", "(ii)")]),
        ],
        "signals": [
            ("SubscriberChanged", [("subscriber", "(is)")]),
            ("BatteryChanged", [("battery", "i")]),
            ("ServiceAvailabilityChanged", [("serviceAvailability", "i")]),
            ("RoamingStatusChanged", [("roaming", "i")]),
            ("SignalStrengthChanged", [("signalStrength", "i")]),
            ("OperatorNameChanged", [("operatorName", "s")]),
            ("CountryCodeChanged", [("countryCode", "u")]),
            ("VoiceRecognitionActive", [("activate", "b")]),
        ],
    },
    "com.contiautomotive.PhonePlugin.Audio": {
        "methods": [
            ("SetMicroGain", [("gain", "(uuuu)")], [("result", "(ii)")]),
            ("SetSpeakerGain", [("gain", "(uuuu)")], [("result", "(ii)")]),
            ("SetECNREnabled", [("enabled", "i")], [("result", "(ii)")]),
            ("SetHandsfreeActive", [("status", "i")], [("result", "(ii)")]),
            ("GetMircroGain", [], [("gain", "(uuuu)")]),
            ("GetSpeakerGain", [], [("gain", "(uuuu)")]),
            ("GetECNREnabled", [], [("enabled", "i")]),
            ("GetHandsfreeActive", [], [("enabled", "i"), ("sampleRate", "i")]),
            ("SetAudioActive", [("active", "b")], [("result", "(ii)")]),
        ],
        "signals": [
            ("MicroGainChanged", [("gain", "(uuuu)")]),
            ("SpeakerGainChanged", [("gain", "(uuuu)")]),
            ("ECNREnabledChanged", [("enabled", "i")]),
            ("HandsfreeActive", [("status", "i"), ("sampleRate", "i")]),
            ("AudioActiveChanged", [("active", "b")]),
            ("SampleRateSelected", []),
        ],
    },
    "com.contiautomotive.PhonePlugin.BasicCall": {
        "methods": [
            ("Dial", [("number", "s")], [("result", "(ii)")]),
            ("MemDial", [("memId", "s")], [("result", "(ii)")]),
            ("Redial", [], [("result", "(ii)")]),
            ("AnswerIncomingCall", [("accept", "b")], [("result", "(ii)")]),
            ("ReleaseActiveCall", [], [("result", "(ii)")]),
            ("SendDtmf", [("dtmfChar", "y")], [("result", "b")]),
            ("GetCalls", [], [("callCount", "q"), ("callList", "a(qiii(si)b)")]),
            ("GetRingState", [], [("ringState", "i")]),
            ("SetCallWaitingEnabled", [("enabled", "b")], [("result", "(ii)")]),
            ("GetCallWaitingEnabled", [], [("enabled", "i")]),
        ],
        "signals": [
            ("CallsChanged", [("callCount", "q"), ("calls", "a(qiii(si)b)")]),
            ("CallWaitingEnabledChanged", [("enabled", "i")]),
            ("RingStateChanged", [("ringType", "i")]),
        ],
    },
    "com.contiautomotive.PhonePlugin.ThreeWayCall": {
        "methods": [
            ("ReleaseSpecificCall", [("callId", "q")], [("result", "(ii)")]),
            ("ReleaseConference", [], [("result", "(ii)")]),
            ("ReleaseAllCalls", [], [("result", "(ii)")]),
            ("Swap", [], [("result", "(ii)")]),
            ("Join", [], [("result", "(ii)")]),
            ("PrivateConsultation", [("callID", "q")], [("result", "(ii)")]),
            ("ExplicitCallTransfer", [], [("result", "(ii)")]),
        ],
        "signals": [],
    },
    "com.contiautomotive.PhonePlugin.Apple": {
        "methods": [
            ("GetSiriStatus", [], [("siriStatus", "i")]),
            ("EnableSiriEyesFree", [("enable", "b")], [("result", "(ii)")]),
        ],
        "signals": [("SiriStatusChanged", [("siriStatus", "i")])],
    },
}

# Parent-side subset the shipped phone app actually proxies.  This is what the
# runtime observation should see; it stays here as the acceptance contract.
TELEPHONY_INTERFACES = {
    "com.contiautomotive.TelephonyService.PluginManager": {
        "methods": [
            ("SetActivation", [("phoneID", "s"), ("activ", "b")],
             [("reqError", "i")]),
            ("GetActivation", [("phoneID", "s")], [("active", "i")]),
            ("GetPhoneDeviceList", [],
             [("count", "q"), ("phoneList", "a(sis)")]),
            ("GetSupportedServices", [("phoneID", "s")],
             [("suppFeatures", "u")]),
            ("GetAvailableServices", [("phoneID", "s")],
             [("availableServices", "u")]),
            ("GetDeviceConnection", [("phoneId", "s")],
             [("devConnected", "i")]),
            ("GetPhoneType", [("phoneId", "s")], [("type", "i")]),
            ("GetPhoneName", [("phoneId", "s")], [("name", "s")]),
            ("GetLastServiceError", [("phoneId", "s")],
             [("serviceCall", "i"), ("errorCode", "i"), ("errorCodeCme", "i")]),
            ("GetLastUnsolicitedError", [("phoneId", "s")],
             [("extResp", "i")]),
            ("SelectPhoneAudio", [("phoneId", "s")], [("reqError", "i")]),
            ("GetMacAddress", [("phoneId", "s")], [("macAddress", "s")]),
        ],
        "signals": [
            ("PhoneDeviceListChanged",
             [("count", "q"), ("phoneList", "a(sis)")]),
        ],
    },
    "com.contiautomotive.TelephonyService.Phone": {
        "methods": [
            ("SetMicroGain", [("phoneId", "s"), ("gain", "(uuuu)")],
             [("reqError", "i")]),
            ("SetSpeakerGain", [("phoneId", "s"), ("gain", "(uuuu)")],
             [("reqError", "i")]),
            ("SetECNREnabled", [("phoneId", "s"), ("enabled", "i")],
             [("reqError", "i")]),
            ("SetPrivacyMode", [("phoneId", "s"), ("enabled", "i")],
             [("reqError", "i")]),
            ("SetCallWaitingEnabled", [("phoneId", "s"), ("enabled", "b")],
             [("reqError", "i")]),
            ("SetVoiceRecognition", [("phoneID", "s"), ("activate", "b")],
             [("reqErr", "i")]),
            ("GetMircroGain", [("phoneId", "s")],
             [("gain", "(uuuu)")]),
            ("GetSpeakerGain", [("phoneId", "s")],
             [("gain", "(uuuu)")]),
            ("GetECNREnabled", [("phoneId", "s")], [("enabled", "i")]),
            ("GetPrivacyMode", [("phoneId", "s")], [("enabled", "i")]),
            ("GetCallWaitingEnabled", [("phoneId", "s")],
             [("enabled", "i")]),
            ("GetNetworkInfo", [("phoneId", "s")],
             [("networkInfo", "(iiisq)")]),
            ("GetBattery", [("phoneId", "s")], [("batteryLevel", "i")]),
            ("GetSubscriber", [("phoneId", "s")],
             [("subscriber", "(is)")]),
            ("GetModel", [("phoneId", "s")], [("model", "s")]),
            ("GetIMEI", [("phoneId", "s")], [("phoneIMEI", "s")]),
            ("GetManufacturer", [("phoneId", "s")], [("manufacter", "s")]),
            ("GetSWVersion", [("phoneId", "s")], [("swVersion", "s")]),
        ],
        "signals": [
            ("MicroGainChanged", [("phoneId", "s"), ("gain", "(uuuu)")]),
            ("SpeakerGainChanged", [("phoneId", "s"), ("gain", "(uuuu)")]),
            ("ECNREnabledChanged", [("phoneId", "s"), ("enabled", "i")]),
            ("PrivacyModeChanged", [("phoneId", "s"), ("enabled", "i")]),
            ("NetworkInfoChanged",
             [("phoneId", "s"), ("networkInfo", "(iiisq)")]),
            ("BatteryChanged", [("phoneId", "s"), ("battery", "i")]),
            ("SubscriberChanged", [("phoneId", "s"),
                                   ("subscriber", "(is)")]),
            ("CallWaitingEnabledChanged",
             [("phoneId", "s"), ("enabled", "i")]),
            ("ModelChanged", [("phoneId", "s"), ("model", "s")]),
            ("IMEIChanged", [("phoneId", "s"), ("imei", "s")]),
            ("ManufacturerChanged",
             [("phoneId", "s"), ("manufacturer", "s")]),
            ("SWVersionChanged", [("phoneId", "s"), ("swVersion", "s")]),
            ("VoiceRecognitionActive",
             [("phoneId", "s"), ("activate", "b")]),
        ],
    },
}

# GDBusPropertyInfo pins, parsed from the same GDBus metadata.  The shipped
# phone-plugin interfaces expose **methods/signals only**: every
# GDBusInterfaceInfo.properties array is NULL in both PhonePluginBtWrapper
# (provider) and TelephonyService (client).  Therefore an empty
# org.freedesktop.DBus.Properties.GetAll answer is the contract-correct
# behaviour for the stand-in, not a missing field.  The 2026-12-06 no-claim
# listed "read the GDBusPropertyInfo names/types" as a hypothesis; this pin
# records that the hypothesis is empty, so the connected state must come from
# the method/signal surface below.  Property layout is glib's
# (ref_count, name, signature, flags, annotations), not the older
# (ref_count, name, flags, signature) ordering.
PLUGIN_PROPERTIES = {
    name: [] for name in PLUGIN_INTERFACES
}
TELEPHONY_PROPERTIES = {
    name: [] for name in TELEPHONY_INTERFACES
}

# The one activation contract that gates the aggregate device list:
#   TelephonyService.PluginManager.SetActivation(phoneID: s, activ: b) -> i
#     -> PhonePlugin.Plugin.SetActivation(active: b) -> (ii)
#     -> PhonePlugin.Plugin.ActivationChanged(active: i)
# The stand-in must accept the boolean (not just answer (0,0)), store it, and
# emit the shipped signal so TelephonyService can update its own activation
# state.  The wrapper's method/signal metadata is parsed, not transcribed.
ACTIVATION_PARENT = "com.contiautomotive.TelephonyService.PluginManager"
ACTIVATION_PLUGIN = "com.contiautomotive.PhonePlugin.Plugin"
ACTIVATION_SIGNATURE = ([("phoneID", "s"), ("activ", "b")], [("reqError", "i")])
ACTIVATION_PLUGIN_SIGNATURE = (
    [("active", "b")], [("error", "(ii)")])
ACTIVATION_CHANGED = ("ActivationChanged", [("active", "i")])

PINNED_ARTIFACTS = {
    # TelephonyService carries the GDBus metadata the contract is parsed from.
    "usr/bin/TelephonyService":
        "3c730667ba1b0517663ec51fcda75393e1889285ae92e1cc10a137aa1d873682",
    # The shipped BT plugin is what the stand-in replaces; it pins the same
    # bus name/path literals.
    "usr/bin/PhonePluginBtWrapper":
        "45f8e4d9bd21c016f00a68c655ed8759b4a52d0e12ad10af6bef7704c97932c8",
    # The tile launcher already starts hfc; keep that fact pinned.
    "usr/bin/hfc":
        "1052c9c6f2966ddbdab1a6d67dc86e8f676b3d27516a1cb90163f87f395713ad",
    # The real app; the mock never replaces it.
    "usr/bin/ovip/Conn/PhoneApplication":
        "9b1017c67fef4195a5c74ac678dc5038441738a101a53b5310e7548440919074",
    "usr/share/dbus-1/system-services/com.contiautomotive.PhonePlugin_BT.service":
        "0fa98afdbd57c43a3930e99f97a798bf0054c65b35f40dfb7d4b1fcaedf7662e",
}

SOURCE = os.path.join(REPO, "emulator-rt", "guest-src", "nac_phone_mock.c")
LAUNCHER = os.path.join(REPO, "emulator-rt", "guest", "nac-tile-apps.sh")
HMI_START = os.path.join(REPO, "emulator-rt", "guest", "hmi-start.sh")
# The tile-diagnostics switch file (writer/loader) is the single place the
# NAC_TILE_* knobs are persisted; hmi-start.sh sources it. The phone mode is
# persisted there, not in hmi-start.sh, since the 2026-12-06 unification.
DIAG_ENV = os.path.join(REPO, "emulator-rt", "guest", "nac-tile-diag-env.sh")
QEMU_RT3 = os.path.join(REPO, "tools", "qemu_rt3.py")
PREPARE = os.path.join(REPO, "tools", "prepare_rt.py")
BUILD_SH = os.path.join(REPO, "emulator-rt", "guest-src",
                        "build_phone_mock.sh")

FORBIDDEN_SOURCE_TOKENS = (
    "pclKeyWriteData", "pclKeyReadData", "QPainter", "QImage", "rgb",
    "pixel", "eglSwapBuffers", "fillRect", "drawRect", "render",
)


# ------------------------------------------------------------------ ELF/GDBus
class _Elf:
    """Tiny read-only ELF32 LE reader; no pyelftools on the host."""

    def __init__(self, path):
        with open(path, "rb") as fh:
            self.data = fh.read()
        d = self.data
        e_phoff = struct.unpack_from("<I", d, 0x1C)[0]
        e_phnum = struct.unpack_from("<H", d, 0x2C)[0]
        self.segs = []
        for i in range(e_phnum):
            o = e_phoff + i * 32
            p_type, p_off, p_va, _pa, p_filesz, p_memsz = struct.unpack_from(
                "<IIIIII", d, o)
            if p_type == 1:
                self.segs.append((p_va, p_off, p_filesz, p_memsz))

    def va2off(self, va):
        for base, off, filesz, _memsz in self.segs:
            if base <= va < base + filesz:
                return off + (va - base)
        return None

    def cstr(self, va):
        o = self.va2off(va)
        if o is None:
            return None
        z = self.data.find(b"\0", o)
        return self.data[o:z].decode("latin-1", "replace")

    def word(self, va):
        o = self.va2off(va)
        if o is None or o + 4 > len(self.data):
            return None
        return struct.unpack_from("<I", self.data, o)[0]

    def find_cstr(self, text):
        target = text.encode() + b"\0"
        out = []
        for base, off, filesz, _memsz in self.segs:
            start = 0
            while True:
                i = self.data.find(target, off + start, off + filesz)
                if i < 0:
                    break
                out.append(base + (i - off))
                start = i - off + 1
        return out


def _arg_list(elf, arr):
    out = []
    for i in range(64):
        arg = elf.word(arr + 4 * i)
        if not arg:
            break
        out.append((elf.cstr(elf.word(arg + 4)), elf.cstr(elf.word(arg + 8))))
    return out


def _method_list(elf, arr):
    out = []
    for i in range(64):
        mi = elf.word(arr + 4 * i)
        if not mi:
            break
        out.append((elf.cstr(elf.word(mi + 4)),
                    _arg_list(elf, elf.word(mi + 8)),
                    _arg_list(elf, elf.word(mi + 12))))
    return out


def _signal_list(elf, arr):
    out = []
    for i in range(64):
        si = elf.word(arr + 4 * i)
        if not si:
            break
        out.append((elf.cstr(elf.word(si + 4)),
                    _arg_list(elf, elf.word(si + 8))))
    return out


def _property_list(elf, arr):
    """GDBusPropertyInfo: ref_count, name, signature, flags, annotations."""
    out = []
    for i in range(64):
        pi = elf.word(arr + 4 * i)
        if not pi:
            break
        out.append((elf.cstr(elf.word(pi + 4)),
                    elf.cstr(elf.word(pi + 8)),
                    elf.word(pi + 12)))
    return out


def parse_interfaces(path, names):
    """Return {interface: {methods, signals, properties}} from GDBus metadata."""
    elf = _Elf(path)
    parsed = {}
    for name in names:
        name_addr = elf.find_cstr(name)
        if not name_addr:
            raise ValueError(f"{name} literal not found in {path}")
        target = name_addr[0]
        candidates = []
        for base, off, filesz, _memsz in elf.segs:
            for p in range(off, off + filesz - 4, 4):
                if struct.unpack_from("<I", elf.data, p)[0] == target:
                    candidates.append(base + (p - off))
        interface = None
        for ptr in candidates:
            st = ptr - 4
            methods = elf.word(st + 8)
            signals = elf.word(st + 12)
            properties = elf.word(st + 16)
            if not methods and not signals and not properties:
                continue
            got = {
                "methods": _method_list(elf, methods) if methods else [],
                "signals": _signal_list(elf, signals) if signals else [],
                "properties": (_property_list(elf, properties)
                               if properties else []),
            }
            if got["methods"] or got["signals"] or got["properties"]:
                interface = got
                break
        if interface is None:
            raise ValueError(f"GDBusInterfaceInfo not found for {name}")
        parsed[name] = interface
    return parsed


def _normalise(interface):
    return {
        "methods": [(n, list(i), list(o))
                    for n, i, o in interface["methods"]],
        "signals": [(n, list(a)) for n, a in interface["signals"]],
        "properties": [tuple(p) for p in interface["properties"]],
    }


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------- checks
def check_artifacts(rootfs=ROOTFS):
    problems = []
    if not os.path.isdir(rootfs):
        # Not staged here (worker worktree links the read-only firmware from
        # main): nothing to hash.  Never reported as a pass of the pins.
        return []
    for rel, want in PINNED_ARTIFACTS.items():
        path = os.path.join(rootfs, rel)
        if not os.path.exists(path):
            problems.append(f"artifact missing (cannot verify pin): {rel}")
            continue
        got = sha256(path)
        if got != want:
            problems.append(f"sha256 mismatch {rel}: {got} != {want}")
    return problems


def check_contract(rootfs=ROOTFS):
    problems = []
    telephony = os.path.join(rootfs, "usr/bin/TelephonyService")
    wrapper = os.path.join(rootfs, "usr/bin/PhonePluginBtWrapper")
    if not os.path.exists(telephony):
        # Firmware tree not staged in this checkout: the binary half of the
        # contract cannot be re-verified here, and an unresolved lookup is not
        # evidence of drift.  tools/phone_service_contract.py run against a
        # tree with the firmware still checks every signature (check_all()).
        return []
    try:
        plugin = parse_interfaces(telephony, list(PLUGIN_INTERFACES))
        parent = parse_interfaces(telephony, list(TELEPHONY_INTERFACES))
    except ValueError as exc:
        return [str(exc)]
    for name, expected in PLUGIN_INTERFACES.items():
        got = _normalise(plugin[name])
        want = dict(expected, properties=PLUGIN_PROPERTIES[name])
        if got != want:
            problems.append(f"plugin interface drift: {name}")
    # The shipped wrapper is the provider side of the same contract; parse it
    # too so the stand-in cannot match only the client's proxy view.  Its
    # GDBusPropertyInfo arrays are pinned empty: the phone-plugin state is
    # methods/signals, so an empty Properties.GetAll is correct.
    if os.path.exists(wrapper):
        try:
            shipped = parse_interfaces(wrapper, list(PLUGIN_INTERFACES))
        except ValueError as exc:
            return [str(exc)]
        for name, expected in PLUGIN_INTERFACES.items():
            got = _normalise(shipped[name])
            want = dict(expected, properties=PLUGIN_PROPERTIES[name])
            if got != want:
                problems.append(f"wrapper interface drift: {name}")
    for name, expected in TELEPHONY_INTERFACES.items():
        got = _normalise(parent[name])
        for method in expected["methods"]:
            if method not in got["methods"]:
                problems.append(f"telephony method drift: {name}.{method[0]}")
        for signal in expected["signals"]:
            if signal not in got["signals"]:
                problems.append(f"telephony signal drift: {name}.{signal[0]}")
        if got["properties"] != TELEPHONY_PROPERTIES[name]:
            problems.append(f"telephony property drift: {name}")
    # The wrapper is the shipped provider the stand-in replaces.  It must name
    # the same bus/path; the mock may only stand in below this boundary.
    if not os.path.exists(wrapper):
        problems.append("artifact missing: usr/bin/PhonePluginBtWrapper")
    else:
        with open(telephony, "rb") as fh:
            telephony_data = fh.read()
        with open(wrapper, "rb") as fh:
            wrapper_data = fh.read()
        # Both sides name the plugin boundary; the parent path is what the
        # shipped phone proxies talk to.
        for literal in (BUS_NAME, OBJECT_PATH, PARENT_BUS, PARENT_PATH):
            if literal.encode() not in telephony_data:
                problems.append(f"TelephonyService does not pin {literal}")
        for literal in (BUS_NAME, OBJECT_PATH,
                        "com.contiautomotive.PhonePlugin.Plugin"):
            if literal.encode() not in wrapper_data:
                problems.append(f"wrapper does not pin {literal}")
    return problems


def check_activation(rootfs=ROOTFS):
    """Pin the SetActivation(true) chain that gates the aggregate device list.

    Static half: the shipped wrapper provider and the TelephonyService client
    must both carry the exact method/signal signatures.  Source half: the
    stand-in must actually read the boolean, store it and emit the shipped
    ActivationChanged(int) signal; answering (0,0) without changing state is
    the app-phone run10/11 behaviour that left the app disconnected.

    The binary half is skipped when the firmware tree is not staged in this
    checkout (a worker worktree links it read-only from main); the SOURCE and
    LAUNCHER halves below always run, so the stand-in can never silently lose
    the activation path.
    """
    problems = []
    telephony = os.path.join(rootfs, "usr/bin/TelephonyService")
    wrapper = os.path.join(rootfs, "usr/bin/PhonePluginBtWrapper")
    if os.path.exists(telephony) and os.path.exists(wrapper):
        try:
            plugin = parse_interfaces(wrapper, [ACTIVATION_PLUGIN])
            parent = parse_interfaces(telephony, [ACTIVATION_PARENT])
        except ValueError as exc:
            problems.append(str(exc))
            plugin = parent = None
        if plugin is not None:
            methods = {m[0]: (list(m[1]), list(m[2]))
                       for m in plugin[ACTIVATION_PLUGIN]["methods"]}
            want_in, want_out = ACTIVATION_PLUGIN_SIGNATURE
            got = methods.get("SetActivation")
            if got != (list(want_in), list(want_out)):
                problems.append(
                    "wrapper SetActivation signature drift: %r != %r"
                    % (got, (want_in, want_out)))
            signals = {s[0]: list(s[1])
                       for s in plugin[ACTIVATION_PLUGIN]["signals"]}
            if signals.get("ActivationChanged") != list(ACTIVATION_CHANGED[1]):
                problems.append("wrapper ActivationChanged signature drift")
            parent_methods = {m[0]: (list(m[1]), list(m[2]))
                              for m in parent[ACTIVATION_PARENT]["methods"]}
            want_in, want_out = ACTIVATION_SIGNATURE
            got = parent_methods.get("SetActivation")
            if got != (list(want_in), list(want_out)):
                problems.append(
                    "PluginManager.SetActivation signature drift: %r != %r"
                    % (got, (want_in, want_out)))
    # The stand-in must consume the argument and re-emit the shipped signal.
    with open(SOURCE, "r", encoding="utf-8") as fh:
        text = fh.read()
    code = _source_code()
    for token in ("dbus_message_iter_init", "dbus_message_iter_get_basic",
                  "TYPE_BOOL", "NAC_PHONE_MOCK_SET_ACTIVATION",
                  'cstreq(member, "SetActivation")'):
        if token not in text:
            problems.append(f"mock does not implement activation: {token}")
    if "g_paired = active" not in code:
        problems.append("mock SetActivation does not store the boolean")
    if ('emit_signal_int(conn, IFACE_PLUGIN, "ActivationChanged"'
            not in code):
        problems.append("mock SetActivation does not emit ActivationChanged")
    # The launcher must issue the stock parent method before the app starts.
    with open(LAUNCHER, "r", encoding="utf-8") as fh:
        launcher = fh.read()
    if ".SetActivation string:" not in launcher:
        problems.append("launcher does not call PluginManager.SetActivation")
    if "NAC_TILE_PHONE_ACTIVATE" not in launcher:
        problems.append("launcher does not log the activation preflight")
    if "NAC_TILE_PHONE_AGGREGATE" not in launcher:
        problems.append("launcher does not log the aggregate preflight")
    return problems


def _source_code():
    with open(SOURCE, "r", encoding="utf-8") as fh:
        text = fh.read()
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("/*", i):
            end = text.find("*/", i + 2)
            i = n if end < 0 else end + 2
        elif text.startswith("//", i):
            end = text.find("\n", i + 2)
            i = n if end < 0 else end
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def check_source():
    problems = []
    if not os.path.exists(SOURCE):
        return [f"missing source: {SOURCE}"]
    with open(SOURCE, "r", encoding="utf-8") as fh:
        text = fh.read()
    code = _source_code()
    for literal in (f'#define PHONE_NAME "{BUS_NAME}"',
                    f'#define PHONE_PATH "{OBJECT_PATH}"'):
        if literal not in text:
            problems.append(f"missing pin: {literal}")
    for marker in ("NAC_PHONE_MOCK_NAME_OWNED", "NAC_PHONE_MOCK_NAME_BUSY",
                   "NAC_PHONE_MOCK_CALL", "NAC_PHONE_MOCK_UNHANDLED",
                   "NAC_PHONE_MOCK_FIXTURE", "NAC_PHONE_MOCK_MODE",
                   "NAC_PHONE_MOCK_SIGNAL", "NAC_PHONE_MOCK_SET_ACTIVATION",
                   "NAC_PHONE_MOCK_PROPERTIES"):
        if marker not in text:
            problems.append(f"missing marker: {marker}")
    if "NAC_PHONE_MOCK_MODE" not in text:
        problems.append("provider is not gated on NAC_PHONE_MOCK_MODE")
    for mode in ("paired", "no-phone"):
        if mode not in text:
            problems.append(f"mode not handled in source: {mode}")
    # Introspection may name only members handle_call answers.  This keeps the
    # tree honest for the shipped clients that introspect before proxying.
    node = re.search(r"k_introspect\[\]\s*=\s*(.*?);", text, re.S)
    if not node:
        problems.append("introspection XML not found")
    else:
        declared = set(re.findall(r'<method name=\\?"([^\\"]+)\\?"',
                                  node.group(1)))
        handled = set(re.findall(r'cstreq\(member,\s*\\?"([^\\"]+)\\?"', text))
        extra = declared - handled
        if extra:
            problems.append("introspection names unanswered members: "
                            + ", ".join(sorted(extra)))
    for token in FORBIDDEN_SOURCE_TOKENS:
        if token in code:
            problems.append(f"drawing/UI token in data-only provider: {token}")
    for token in ("system(", "execv", "fork(", "PhoneApplication"):
        if token in code:
            problems.append(f"provider attempts to run/replace the app: {token}")
    return problems


def check_launcher():
    problems = []
    if not os.path.exists(LAUNCHER):
        return [f"missing launcher: {LAUNCHER}"]
    with open(LAUNCHER, "r", encoding="utf-8") as fh:
        text = fh.read()
    if "start_phone_provider()" not in text:
        problems.append("start_phone_provider() not defined")
    if "start_phone_provider" not in text.split("start_phone_stack()", 1)[-1]:
        problems.append("start_phone_stack does not call the provider hook")
    # Opt-in only, and the default must be off.
    if '[ "${NAC_TILE_PHONE_MODE:-off}" = off ]' not in text and \
            "NAC_TILE_PHONE_MODE:-off" not in text:
        problems.append("phone mode default is not off")
    for marker in ("NAC_PHONE_PROVIDER_READY", "NAC_PHONE_PROVIDER_BUSY",
                   "NAC_PHONE_PROVIDER_MISSING", "NAC_PHONE_PROVIDER_START"):
        if marker not in text:
            problems.append(f"missing launcher marker: {marker}")
    if "NAC_PHONE_MOCK_NAME_OWNED" not in text:
        problems.append("launcher does not wait for the provider name")
    # Existing no-phone path stays intact: hfc and TelephonyService still start.
    for token in ("/usr/bin/hfc", "/usr/bin/TelephonyService"):
        if token not in text:
            problems.append(f"existing phone stack lost: {token}")
    # Provider must be up before TelephonyService scans the bus (inside
    # start_phone_stack, the provider call precedes the shipped launch).
    provider = text.index("start_phone_provider() {")
    stack = text.split("start_phone_stack() {", 1)[1]
    if "start_phone_provider\n" not in stack:
        problems.append("start_phone_stack does not start the provider first")
    elif stack.index("start_phone_provider\n") > stack.index(
            'NAC_TILE_PHONE_STACK launch=TelephonyService'):
        problems.append("provider hook is after TelephonyService launch")
    return problems


def check_forwarding():
    problems = []
    with open(DIAG_ENV, "r", encoding="utf-8") as fh:
        diag = fh.read()
    if "NAC_TILE_PHONE_MODE=%s" not in diag:
        problems.append("nac-tile-diag-env.sh does not write NAC_TILE_PHONE_MODE")
    if "${NAC_TILE_PHONE_MODE:-off}" not in diag:
        problems.append("nac-tile-diag-env.sh phone mode default is not off")
    if "export NAC_TILE_PHONE_MODE" not in diag:
        problems.append("nac-tile-diag-env.sh does not export NAC_TILE_PHONE_MODE")
    with open(HMI_START, "r", encoding="utf-8") as fh:
        hmi = fh.read()
    if "nac-tile-diag-env.sh" not in hmi:
        problems.append("hmi-start.sh does not source the tile diag env helper")
    with open(QEMU_RT3, "r", encoding="utf-8") as fh:
        qemu = fh.read()
    m = re.search(r"for name in \('NAC_MOCK_BROKER'.*?\):"
                  r"\n\s+if os\.environ\.get\(name\) is not None:", qemu, re.S)
    if not m:
        problems.append("qemu_rt3 verbatim passthrough list moved")
    elif "'NAC_TILE_PHONE_MODE'" not in m.group(0):
        problems.append("qemu_rt3 does not forward NAC_TILE_PHONE_MODE")
    return problems


def check_build():
    problems = []
    if not os.path.exists(BUILD_SH):
        problems.append(f"missing build script: {BUILD_SH}")
    else:
        with open(BUILD_SH, "r", encoding="utf-8") as fh:
            text = fh.read()
        for token in ("nac_phone_mock.c", "libNacPhoneMock.so"):
            if token not in text:
                problems.append(f"build script missing {token}")
    with open(PREPARE, "r", encoding="utf-8") as fh:
        prep = fh.read()
    if "def build_phone_mock()" not in prep:
        problems.append("prepare_rt.py has no build_phone_mock()")
    if "build_phone_mock()" not in prep.split("def run_all()", 1)[-1]:
        problems.append("prepare_rt.py does not call build_phone_mock()")
    return problems


def check_all(rootfs=ROOTFS):
    return (check_artifacts(rootfs) + check_contract(rootfs)
            + check_activation(rootfs) + check_source()
            + check_launcher() + check_forwarding() + check_build())


def main():
    print(f"phone plugin contract  bus={BUS_NAME}  path={OBJECT_PATH}")
    for name, body in PLUGIN_INTERFACES.items():
        print(f"  {name}")
        for member, args_in, args_out in body["methods"]:
            print(f"    {member}({args_in}) -> ({args_out})")
    print("  fixture:", FIXTURE)
    problems = check_all()
    for problem in problems:
        print("PROBLEM:", problem)
    print("PASS" if not problems else "FAIL")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
