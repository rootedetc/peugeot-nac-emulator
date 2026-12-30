"""Wave 2 offline CAN reference. Absolute bit offsets count from the MSB."""
# Equipment (361), current (260), requested (15B). Final two bytes differ
# between directions. Never echo a snapshot directly as a request.
SETTINGS = {
    "cornering_lights": (3, 21, 21),
    "driver_only_unlock": (14, 17, 17),
    "hands_free_tailgate": (37, 55, 53),
    "powered_tailgate": (12, 35, 35),
    "hands_free_lock": (39, 50, 54),
    "rear_wiper": (9, 34, 34),
    "mirror_dip": (21, 45, 45),
    "follow_me_home": (10, 24, 24),
    "welcome_lights": (2, 28, 28),
    "ambient_lights": (5, 23, 23),
    "attention_alert": (40, 51, 55),
    "speed_advisor": (36, 54, 52),
}
ASYMMETRIC = frozenset(k for k, (_, rx, tx) in SETTINGS.items() if rx != tx)
# Wave 4 cockpit/can-table.txt labels 350 CSS_SUSPENSION_STATUS. These
# Wave 2 raw climate codes must only be selected explicitly.
CLIMATE = {
    0x350: {"ac": (4, 2), "profile": (6, 2), "mono": (25, 1),
            "left": (27, 5), "right": (35, 5), "intake": (41, 3),
            "fan": (44, 4), "driver": (48, 4), "passenger": (52, 4)},
    0x3D0: {"rear": (30, 2)},  # 1 on, 2 off, 0 unchanged
}


def _layout(can_id):
    if can_id in CLIMATE:
        return CLIMATE[can_id]
    column = (0x361, 0x260, 0x15B).index(can_id)
    return {"available": (0 if column == 0 else 13, 1),
            **{name: (row[column], 1) for name, row in SETTINGS.items()}}


def encode(can_id, **fields):
    """Build a synthetic fixture. Unspecified fields default to zero."""
    layout = _layout(can_id)
    if "available" in layout:
        fields.setdefault("available", 1)
    word = 0
    for name, value in fields.items():
        offset, width = layout[name]
        if not 0 <= value < 1 << width:
            raise ValueError(name)
        word |= value << (64 - offset - width)
    return word.to_bytes(8, "big")


def decode(can_id, data):
    if len(data) != 8:
        raise ValueError("expected eight bytes")
    if can_id == 0x0F6:
        return {"outside_c": data[6] / 2 - 40}
    word = int.from_bytes(data, "big")
    fields = {name: (word >> (64 - offset - width)) & ((1 << width) - 1)
              for name, (offset, width) in _layout(can_id).items()}
    if not fields.get("available", True):
        return {"available": 0}
    return fields


# Names only. A matching name says nothing about the encoding of its value.
GROUPS = {
    "vehicle": ("BTEL", "HDC", "ADML", "IHM"),
    "driving": ("AAS", "VISOPARK", "LKA"),
    "climate": ("CLIM", "ION", "PPS"),
    "navigation": ("NAV",),
    "audio": ("AUDIO", "AUDIO2", "RADIO", "RADIO_NUM"),
    "connectivity": ("BT", "WIFI", "ANDROID", "BTA", "INTERNET"),
    "display": ("ECRAN_PRINCIPAL", "ECRAN_SECONDAIRE", "LVDS", "LUM"),
}


def cross_check(wave4_names):
    """Index selected Wave 2 zone names by group and presence in a supplied index."""
    names = set(wave4_names)
    return {group: {name: name in names for name in
                    ("ERG_OVIP_SSW_TELECODING_FCT_" + key for key in keys)}
            for group, keys in GROUPS.items()}
