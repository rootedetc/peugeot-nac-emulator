#!/usr/bin/env python3
"""Brand and powertrain PCL telecoding presets for PSA NAC Wave 4.

Pure-stdlib lookup and resolution helper for ``make_rct_fixture.py`` and
vehicle-configuration tests. Every emitted PCL key was verified present
(size 1 byte) in the shipped ``OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv``
(44.07.33.32).

Provenance:
  * Brand codes (0..7 -> universe names) and powertrain energy codes (0..8)
    follow the published ``libSystemConfiguration.so`` / PyPSADiag mapping
    summarized in DrumSlayers/psa-nac-emulator v0.2.0 (``docs/CARS.md``).
  * Key names verified locally in
    ``usr/share/ovip/Si/OIP_PSA_NAC_WAVE2_ERG_EmbRegistryIDs.csv``.
  * Note: non-Peugeot skins/artwork are only rendered if the corresponding
    universe asset pack is present in the owner's dump.
"""
import argparse
import json
from dataclasses import dataclass

KEY_BRAND = "ERG_OVIP_DME_BTEL_DAT_DG_BRAND_CFG_000"
KEY_CARLINE = "ERG_OVIP_E3W_BTEL_DAT_DG_CARLINE_002"
KEY_ENERGY = "ERG_OVIP_D32_BTEL_TYPE_ENERGIE_000"
KEY_HYBRID_PRESENT = "ERG_OVIP_DLZ_BTEL_ATT_DG_HY_PRESENT_000"
KEY_THERMIC_ENGINE = "ERG_OVIP_BTEL_DAT_DG_HY_MTH_000_1"
KEY_BEV = "ERG_OVIP_BTEL_DAT_DG_BEV_000_1"
KEY_REAR_ELECTRIC_MOTOR = "ERG_OVIP_BTEL_DAT_DG_HY_MELAR_000_1"
KEY_ELECTRIC_MOTOR = "ERG_OVIP_BTEL_ELECTRICAL_MOTOR_000_1"
KEY_ENGINEERING_MODE = "ERG_OVIP_DTR_BTEL_ENGINEERING_MODE_000"

ALL_KEYS = (
    KEY_BRAND,
    KEY_CARLINE,
    KEY_ENERGY,
    KEY_HYBRID_PRESENT,
    KEY_THERMIC_ENGINE,
    KEY_BEV,
    KEY_REAR_ELECTRIC_MOTOR,
    KEY_ELECTRIC_MOTOR,
    KEY_ENGINEERING_MODE,
)


@dataclass(frozen=True)
class BrandPreset:
    code: int
    label: str
    universe: str


@dataclass(frozen=True)
class PowertrainPreset:
    energy: int
    label: str
    hybrid_pages: int
    thermic: int
    bev: int
    rear_motor: int
    electric_motor: int


BRANDS = {
    "peugeot": BrandPreset(0, "Peugeot", "Pixel"),
    "citroen": BrandPreset(1, "Citroen", "Essentiel"),
    "ds": BrandPreset(2, "DS", "Hypnose"),
    "toyota": BrandPreset(3, "Toyota", "Toyota"),
    "opel": BrandPreset(4, "Opel", "GM"),
    "vauxhall": BrandPreset(5, "Vauxhall", "GM"),
    "holden": BrandPreset(6, "Holden", "none"),
    "fiat": BrandPreset(7, "Fiat", "Fiat"),
}

POWERTRAINS = {
    "petrol": PowertrainPreset(0, "Petrol", 0, 1, 0, 0, 0),
    "lpg": PowertrainPreset(1, "LPG", 0, 1, 0, 0, 0),
    "cng": PowertrainPreset(2, "CNG", 0, 1, 0, 0, 0),
    "diesel": PowertrainPreset(3, "Diesel", 0, 1, 0, 0, 0),
    "phev": PowertrainPreset(4, "Plug-in hybrid (FWD)", 1, 1, 0, 0, 1),
    "phev-4wd": PowertrainPreset(4, "Plug-in hybrid (AWD / rear motor)", 1, 1, 0, 1, 1),
    "flex": PowertrainPreset(5, "Flex fuel", 0, 1, 0, 0, 0),
    "diesel-hybrid": PowertrainPreset(6, "Diesel hybrid", 1, 1, 0, 0, 1),
    "electric": PowertrainPreset(7, "Battery electric", 1, 0, 1, 0, 1),
    "hydrogen": PowertrainPreset(8, "Hydrogen", 0, 0, 0, 0, 1),
}


def resolve_coding(spec, *, engineering_mode=False):
    """Resolve a ``brand[/powertrain]`` spec (or ``dump``) into ``{pcl_key: bytes}``.

    Examples: ``"dump"``, ``"peugeot"``, ``"ds/phev-4wd"``, ``"electric"``,
    ``"opel/electric"``. Order of slash-separated tokens does not matter.
    """
    text = (spec or "dump").strip().lower()
    out = {}
    if text not in ("", "dump"):
        brand = None
        powertrain = None
        for token in (part.strip() for part in text.split("/") if part.strip()):
            if token in BRANDS:
                if brand is not None:
                    raise ValueError(f"duplicate brand in preset spec: {spec!r}")
                brand = BRANDS[token]
            elif token in POWERTRAINS:
                if powertrain is not None:
                    raise ValueError(f"duplicate powertrain in preset spec: {spec!r}")
                powertrain = POWERTRAINS[token]
            else:
                raise ValueError(
                    f"unknown preset token {token!r} in {spec!r} "
                    f"(brands: {', '.join(sorted(BRANDS))}; "
                    f"powertrains: {', '.join(sorted(POWERTRAINS))})"
                )
        if brand is not None:
            out[KEY_BRAND] = bytes((brand.code,))
        if powertrain is not None:
            out[KEY_ENERGY] = bytes((powertrain.energy,))
            out[KEY_HYBRID_PRESENT] = bytes((powertrain.hybrid_pages,))
            out[KEY_THERMIC_ENGINE] = bytes((powertrain.thermic,))
            out[KEY_BEV] = bytes((powertrain.bev,))
            out[KEY_REAR_ELECTRIC_MOTOR] = bytes((powertrain.rear_motor,))
            out[KEY_ELECTRIC_MOTOR] = bytes((powertrain.electric_motor,))
    if engineering_mode:
        out[KEY_ENGINEERING_MODE] = b"\x01"
    return out


def format_coding_txt(rows):
    """Format ``{pcl_key: bytes}`` as tab-separated ``KEY\\tHEX`` lines."""
    return "".join(f"{key}\t{value.hex()}\n" for key, value in rows.items())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list available brands and powertrains")
    p_coding = sub.add_parser("coding", help="resolve a brand/powertrain spec to PCL keys")
    p_coding.add_argument("spec", help="e.g. dump, peugeot, ds/phev-4wd, opel/electric")
    p_coding.add_argument("--engineering-mode", action="store_true",
                          help=f"set {KEY_ENGINEERING_MODE}=01")
    p_coding.add_argument("--format", choices=("txt", "json"), default="txt")
    args = parser.parse_args(argv)

    if args.cmd == "list":
        data = {
            "brands": {k: {"code": v.code, "label": v.label, "universe": v.universe}
                       for k, v in BRANDS.items()},
            "powertrains": {k: {"energy": v.energy, "label": v.label,
                                "hybrid_pages": bool(v.hybrid_pages),
                                "bev": bool(v.bev),
                                "rear_motor": bool(v.rear_motor)}
                            for k, v in POWERTRAINS.items()},
        }
        print(json.dumps(data, indent=2))
        return 0

    rows = resolve_coding(args.spec, engineering_mode=args.engineering_mode)
    if args.format == "json":
        print(json.dumps({k: v.hex() for k, v in rows.items()}, indent=2))
    else:
        print(format_coding_txt(rows), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
