#!/usr/bin/env python3
"""Prepare QEMU boot images from the decrypted 44.07.33.32 SWL (mirrors mxtpasontop/psa_NAC-emulator prepare.py)."""
import struct, sys, zlib, shutil
from pathlib import Path

ROOT = Path("/Users/marko/Documents/peugeot")
sys.path.insert(0, str(ROOT / "repos/psa_NAC-emulator/tools"))
from dtb import headless  # noqa: E402
from dissect.util.compression import lzo  # noqa: E402

BASE = ROOT / "firmware/w4-44.07.33.32"
AUTO = BASE / "extract/SWL/001315031692686757/Firmware/AUTO"
IMG = BASE / "emulator/images"
IMG.mkdir(parents=True, exist_ok=True)


def lzop(data):
    if not data.startswith(bytes.fromhex("894c5a4f000d0a1a0a")):
        raise ValueError("not lzop")
    pos = 9
    def number(n):
        nonlocal pos
        v = int.from_bytes(data[pos:pos+n], "big"); pos += n
        return v
    version = number(2); number(2); number(2)
    method = number(1)
    if version >= 0x940:
        number(1)
    flags = number(4)
    if flags & 0x800:
        number(4)
    number(4); number(4)
    if version >= 0x940:
        number(4)
    name_len = number(1); pos += name_len
    header_end = pos
    checksum = number(4)
    check = zlib.crc32 if flags & 0x1000 else zlib.adler32
    assert check(data[9:header_end]) & 0xffffffff == checksum, "lzop hdr crc"
    if flags & 0x40:
        extra_len = number(4); pos += extra_len; number(4)
    out = bytearray()
    while (size := number(4)):
        packed = number(4)
        sums = {}
        for mask, name in [(1, "adler_data"), (0x100, "crc_data")]:
            if flags & mask:
                sums[name] = number(4)
        if packed < size:
            for mask, name in [(2, "adler_packed"), (0x200, "crc_packed")]:
                if flags & mask:
                    sums[name] = number(4)
        chunk = data[pos:pos+packed]; pos += packed
        dec = lzo.decompress(chunk, header=False, buflen=size) if packed < size else chunk
        assert len(dec) == size
        for name, expected in sums.items():
            value = chunk if name.endswith("packed") else dec
            c = zlib.adler32 if name.startswith("adler") else zlib.crc32
            assert c(value) & 0xffffffff == expected, f"lzop {name}"
        out.extend(dec)
    return bytes(out)


def unpack_nbx(path):
    data = path.read_bytes()
    entries = []
    for at in (0x40, 0x80):
        load, end, offset = struct.unpack_from("<QQQ", data, at)
        name = data[at+24:at+56].split(b"\0")[0].decode("ascii", "replace")
        size = end - load
        entries.append(dict(name=name, offset=offset, size=size, load=hex(load),
                            payload=data[offset:offset+size]))
    return entries


def main():
    # main kernel (eMMC variant) -> zImage + vmlinux + config
    for e in unpack_nbx(AUTO / "1010102/NAC_EU/EMMC/kernel-emmc.nbx"):
        print("kernel-emmc.nbx entry:", e["name"], e["size"], "load", e["load"])
        if e["name"] == "kernel (compressed)":
            payload = e["payload"]
            assert payload[0x24:0x28] == bytes.fromhex("18286f01"), "not arm zImage"
            (IMG / "zImage").write_bytes(payload)
            at = 0
            while (at := payload.find(bytes.fromhex("894c5a4f000d0a1a0a"), at)) >= 0:
                try:
                    kernel = lzop(payload[at:])
                except Exception:
                    at += 1; continue
                (IMG / "kernel.bin").write_bytes(kernel)
                kat = kernel.find(b"IKCFG_ST")
                if kat >= 0:
                    (IMG / "kernel.config").write_bytes(zlib.decompressobj(31).decompress(kernel[kat+8:]))
                print("kernel.bin:", len(kernel), "bytes; IKCFG found" if kat >= 0 else "no IKCFG")
                break
        elif "initramfs" in e["name"].lower() or "earlyaudio" in e["name"].lower():
            try:
                (IMG / (e["name"].replace(" ", "_") + ".cpio")).write_bytes(lzop(e["payload"]))
                print("initramfs entry ->", e["name"], len(e["payload"]))
            except Exception as ex:
                print("initramfs lzop failed:", ex)
    # swl kernel -> earlyaudio cpio
    for e in unpack_nbx(AUTO / "1010101/NAC_EU/EMMC/swl-kernel-emmc.nbx"):
        print("swl-kernel-emmc entry:", e["name"], e["size"])
        if e["name"].startswith("earlyaudio"):
            (IMG / "earlyaudio.cpio").write_bytes(lzop(e["payload"]))
            print("earlyaudio.cpio:", len(e["payload"]))
    # bootloader -> board dtb (headless)
    boot = (AUTO / "1010107/NAC/HW2021_HD/bl-ovip-hd-2021-601.nbx").read_bytes()
    at = 0
    while (at := boot.find(bytes.fromhex("d00dfeed"), at)) >= 0:
        if at + 40 <= len(boot):
            header = struct.unpack_from(">10I", boot, at)
            if 40 < header[1] <= len(boot) - at and header[5] == 17:
                board = boot[at:at+header[1]]
                (IMG / "board-orig.dtb").write_bytes(board)
                (IMG / "board-headless.dtb").write_bytes(headless(board))
                print(f"board dtb at 0x{at:x}, {header[1]} bytes -> board-headless.dtb")
                break
        at += 1
    # eMMC rootfs -> power-of-two SD image
    src = AUTO / "1010103/NAC_EU/EMMC/rootfs-emmc.fsn"
    card = IMG / "rootfs-sd.img"
    with src.open("rb") as f, card.open("wb") as t:
        shutil.copyfileobj(f, t)
        t.truncate(1 << (t.tell() - 1).bit_length())
    print("rootfs-sd.img:", card.stat().st_size)
    print("DONE", sorted(p.name for p in IMG.iterdir()))


if __name__ == "__main__":
    main()
