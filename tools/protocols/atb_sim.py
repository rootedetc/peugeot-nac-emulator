# SPDX-License-Identifier: MIT
"""Clean-room helpers for the Peugeot/NAC TelematicBoxManagerSvc (ATB).

The module models the offline protocol surface only: MQTT topics, cellular
signal-bar thresholds, usb0 MAC handling, the 192.168.193.1/2 DHCP link, and
the USB product IDs used by the ATB identity. It performs no network, USB or
filesystem changes.
"""

from __future__ import annotations

import ipaddress
import re
import secrets

# MQTT topic schema spoken between the NAC HMI and the ATB service.
TOPIC_LOCATION = "atb/location"
TOPIC_TELCO_STATUS = "atb/telco/status"
TOPIC_STATE = "atb/state"
TOPIC_HMI_REQ = "atb/hmi_req"
TOPIC_BTEL_SMS = "atb/btel_sms"
TOPIC_TELCO_CON_REQ = "btel/telco/con_req"
TOPIC_HMI_ACK = "btel/hmi_ack"

TOPICS = {
    "location": TOPIC_LOCATION,
    "telco_status": TOPIC_TELCO_STATUS,
    "state": TOPIC_STATE,
    "hmi_req": TOPIC_HMI_REQ,
    "btel_sms": TOPIC_BTEL_SMS,
    "telco_con_req": TOPIC_TELCO_CON_REQ,
    "hmi_ack": TOPIC_HMI_ACK,
}
# Descriptive aliases for callers that treat the schema as a named constant.
TOPIC_SCHEMA = TOPICS
MQTT_TOPICS = TOPICS
ALL_TOPICS = tuple(TOPICS.values())

# usb0 point-to-point link: ATB side is .1 (DHCP server), NAC side is .2.
USB0_SERVER_IP = "192.168.193.1"
USB0_CLIENT_IP = "192.168.193.2"
USB0_NETMASK = "255.255.255.0"
USB0_NETWORK = "192.168.193.0/24"

# Reference table of ATB USB product IDs (keys are lowercase 4-digit hex).
USB_PRODUCT_IDS = {
    "0201": "telematic-box product 0x0201",
    "0102": "telematic-box product 0x0102",
    "0103": "telematic-box product 0x0103",
    "ffff": "telematic-box product 0xffff",
}

_MAC_RE = re.compile(r"^(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")
_IFACE_RE = re.compile(r"^[A-Za-z0-9_.:-]{1,15}$")


def signal_bars(percent: int) -> int:
    """Map a 0..100 cellular signal percentage to 0..4 bars.

    Thresholds: 0 -> 0, 1-25 -> 1, 26-50 -> 2, 51-75 -> 3, 76-100 -> 4.
    """
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("signal percentage must be an int")
    if not 0 <= percent <= 100:
        raise ValueError("signal percentage must be between 0 and 100")
    if percent == 0:
        return 0
    if percent <= 25:
        return 1
    if percent <= 50:
        return 2
    if percent <= 75:
        return 3
    return 4


def signal_bars_from_percent(percent: int) -> int:
    """Alias for :func:`signal_bars`."""
    return signal_bars(percent)


def generate_usb0_mac(rng=None) -> str:
    """Return a random unicast, locally administered usb0 MAC address.

    ``rng`` may be any object with ``getrandbits(48)`` (for deterministic
    tests); otherwise the system CSPRNG is used.
    """
    source = rng if rng is not None else secrets.SystemRandom()
    value = source.getrandbits(48) & ((1 << 48) - 1)
    first = (value >> 40) & 0xFF
    # Clear the multicast bit (bit 0) and set the locally administered bit
    # (bit 1), preserving the remaining prefix.
    first = (first & 0xFE) | 0x02
    value = (first << 40) | (value & 0xFFFFFFFFFF)
    octets = [(value >> shift) & 0xFF for shift in range(40, -1, -8)]
    return ":".join(f"{octet:02x}" for octet in octets)


def normalize_mac(mac: str) -> str:
    """Validate MAC syntax and return lowercase colon-separated octets."""
    if not isinstance(mac, str) or not _MAC_RE.match(mac):
        raise ValueError(f"invalid MAC address: {mac!r}")
    return mac.lower()


def is_locally_administered_mac(mac: str) -> bool:
    """Return True when *mac* is syntactically valid and locally administered."""
    try:
        normalized = normalize_mac(mac)
    except ValueError:
        return False
    return bool(int(normalized[:2], 16) & 0x02)


def validate_usb0_mac(mac: str) -> str:
    """Validate a usb0 MAC and return it normalized.

    A usb0 address must be a syntactically valid unicast MAC with the locally
    administered bit set (first octet bit 1 set, bit 0 clear).
    """
    normalized = normalize_mac(mac)
    first = int(normalized[:2], 16)
    if first & 0x01:
        raise ValueError("usb0 MAC must be unicast (multicast bit is set)")
    if not first & 0x02:
        raise ValueError("usb0 MAC must be locally administered")
    return normalized


def is_valid_usb0_mac(mac: str) -> bool:
    """Boolean form of :func:`validate_usb0_mac`."""
    try:
        validate_usb0_mac(mac)
    except (ValueError, TypeError):
        return False
    return True


def build_dhcp_config(
    interface: str = "usb0",
    server_ip: str = USB0_SERVER_IP,
    client_ip: str = USB0_CLIENT_IP,
    netmask: str = USB0_NETMASK,
    lease_time: str = "12h",
) -> str:
    """Build a dnsmasq DHCP configuration for the 192.168.193.1/2 usb0 link.

    The ATB side (``server_ip``, default .1) serves a single fixed lease to
    the NAC (``client_ip``, default .2), with itself as router and DNS server.
    """
    if not isinstance(interface, str) or not _IFACE_RE.match(interface):
        raise ValueError(f"invalid interface name: {interface!r}")
    try:
        server = ipaddress.IPv4Address(server_ip)
        client = ipaddress.IPv4Address(client_ip)
        network = ipaddress.IPv4Network(f"{server}/{netmask}", strict=False)
    except (ipaddress.AddressValueError, ipaddress.NetmaskValueError) as exc:
        raise ValueError(str(exc)) from exc
    if server == client:
        raise ValueError("server and client addresses must differ")
    if client not in network:
        raise ValueError(f"{client} is not in {network}")
    if client in (network.network_address, network.broadcast_address):
        raise ValueError(f"{client} is a network or broadcast address")
    if not isinstance(lease_time, str) or not lease_time.strip():
        raise ValueError("lease_time must be a non-empty string")
    return (
        f"interface={interface}\n"
        "bind-interfaces\n"
        "dhcp-authoritative\n"
        f"dhcp-range={client},{client},{network.netmask},{lease_time}\n"
        f"dhcp-option=option:router,{server}\n"
        f"dhcp-option=option:dns-server,{server}\n"
    )


def normalize_usb_product_id(value: int | str) -> str:
    """Return a lowercase 4-digit hex USB product ID."""
    if isinstance(value, bool):
        raise ValueError("invalid USB product ID")
    if isinstance(value, int):
        if not 0 <= value <= 0xFFFF:
            raise ValueError("USB product ID must fit in 16 bits")
        return f"{value:04x}"
    if isinstance(value, str):
        text = value.strip().lower()
        if text.startswith("0x"):
            text = text[2:]
        if not re.fullmatch(r"[0-9a-f]{1,4}", text):
            raise ValueError(f"invalid USB product ID: {value!r}")
        return text.zfill(4)
    raise TypeError("USB product ID must be an int or str")


def is_known_usb_product_id(value: int | str) -> bool:
    """Return True when *value* is one of the ATB USB product IDs."""
    try:
        return normalize_usb_product_id(value) in USB_PRODUCT_IDS
    except (ValueError, TypeError):
        return False
