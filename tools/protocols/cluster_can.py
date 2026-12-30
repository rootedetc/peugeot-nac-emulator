"""Stateless Wave 2 cluster decoders. Feed complete, reassembled USDT bodies."""


def _text(data):
    text = data[:90].split(b"\0", 1)[0].decode("utf8", "replace")
    return "".join(c for c in text if c.isprintable()).strip()


def decode_audio(data):
    if not data or data[0] >> 4 > 4:
        raise ValueError("unknown audio source")
    source = data[0] >> 4
    if len(data) < (4, 2, 6, 1, 7)[source]:
        raise ValueError("truncated 328 export")
    kind = (data[0] >> 1) & 7
    muted = bool(data[0] & 1)
    if source == 0:
        band = data[1] & 7
        freq = int.from_bytes(data[2:4], "big") & 2047
        khz = None
        if freq != 2047:
            if band in (0, 1):
                khz = 50000 + 50 * freq
            elif band == 5:
                khz = freq
        return dict(source="radio", muted=muted, band=band, frequency_khz=khz,
                    dab_channel=freq if band == 3 and freq != 2047 else None,
                    preset=data[2] >> 4 or None, seeking=bool(data[1] & 128),
                    traffic=bool(data[1] & 8), station=_text(data[4:]))
    if source == 1:
        return dict(source="phone", calls=(data[1] >> 2) & 3,
                    active_call=data[1] & 3, caller=_text(data[2:]))
    if source == 2:
        track, total = (int.from_bytes(data[i:i+2], "big") for i in (2, 4))
        return dict(source="media", muted=muted, kind=kind,
                    track=None if track in (0, 65535) else track,
                    total=None if total in (0, 65535) else total, title=_text(data[6:]))
    if source == 3:
        return dict(source="clear")
    return dict(source="projection", muted=muted, title=_text(data[7:]),
                kind={5: "MirrorLink", 6: "CarPlay", 7: "Android Auto"}.get(kind, kind))


def _meters(code):
    if code == 8191:
        return None
    if code < 10:
        return code * 10
    if code < 16:
        return 100 + (code - 10) * 50
    if code < 29:
        return 400 + (code - 16) * 200
    return (code - 26) * 1000


def decode(can_id, data):
    if can_id == 0x328:
        return decode_audio(data)
    if len(data) != 8:
        raise ValueError("expected eight bytes")
    a, b, c, d, e, f, g, h = data
    if can_id == 0x169:
        active = bool(a & 128)
        arrival = (d & 63) * 256 + e
        hour, minute = (g & 7) * 4 + (h >> 6), h & 63
        return dict(active=active, calculating=bool(a & 64), altitude=(b & 63)*256+c,
                    arrival_flag=bool(d & 128), time_icon=bool(d & 64),
                    picto=a & 63 if active and a & 63 != 63 else None,
                    arrival_km=arrival if active and arrival != 16383 else None,
                    distance_m=_meters(f * 32 + (g >> 3)) if active else None,
                    eta=(hour, minute) if active and hour < 24 and minute < 60 else None)
    if can_id == 0x1E9:
        return dict(limit_kmh=a if 1 <= a <= 250 else None, advised=b,
                    authorized=bool(c & 8), radar=c >> 4, radar2=d >> 2,
                    traffic_time=e, traffic_distance=f)
    if can_id == 0x129:
        return dict(country=data[:3].decode("ascii", "replace"), intersection=d,
                    radar_distance=e, limit_type=f >> 7, driving_side=(f >> 6) & 1,
                    route_form=(f >> 2) & 15, built_up=f & 3,
                    lanes=g >> 5, opposite_lanes=(g >> 3) & 3)
    raise ValueError("unsupported cluster ID")
