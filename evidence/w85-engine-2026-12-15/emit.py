"""Offline ARM instruction experiment. Run with unicorn 2.1.4 and stock libGAL.so."""

import hashlib
import struct
import sys
from pathlib import Path
from unicorn import (
    Uc,
    UC_ARCH_ARM,
    UC_MODE_ARM,
    UC_HOOK_CODE,
    UC_HOOK_MEM_READ,
    UC_HOOK_MEM_WRITE,
)
from unicorn.arm_const import (
    UC_ARM_REG_R0 as R,
    UC_ARM_REG_PC as PC,
    UC_ARM_REG_SP as SP,
    UC_ARM_REG_LR as LR,
)

binary = Path(sys.argv[1]).read_bytes()
assert (
    hashlib.sha256(binary).hexdigest()
    == "3bc05cc3ab043eedc6047ac7a599a681eec9b580b13f5e99ee47a77504f4af71"
)
base, engine, hw, sp, buf = 0x36240000, 0x110000, 0x120000, 0x180000, 0x150000


def trial(clip, sub):
    m = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    m.mem_map(base, 0x400000)
    m.mem_write(base, binary)
    m.mem_map(0x100000, 0x100000)

    def put(addr, *words):
        m.mem_write(addr, struct.pack("<%dI" % len(words), *words))

    def read(addr, n):
        return struct.unpack("<%dI" % n, m.mem_read(addr, n * 4))

    def run(start, end, *args):
        m.reg_write(SP, sp)
        m.reg_write(LR, end)
        for i, v in enumerate(args):
            m.reg_write(R + i, v)
        m.emu_start(start, end, count=5000)
        assert m.reg_read(PC) == end

    put(buf, *clip)
    run(0x36254760, 0x190000, engine, buf)
    slots = [engine + 0x25B8, engine + 0x434]
    assert all(read(a, 4) == clip for a in slots)
    accesses, writes, skipped = [], [], []

    def watch(m, op, addr, size, value, data):
        if any(addr < a + 16 and addr + size > a for a in slots):
            accesses.append(hex(m.reg_read(PC)))

    def hook(m, pc, size, data):
        ins = read(pc, 1)[0]
        if ins >> 24 != 0xEB:
            return
        dest = pc + 8 + ((ins & 0x7FFFFF) - (ins & 0x800000)) * 4
        if dest == 0x3624D9DC:
            put(read(m.reg_read(SP), 1)[0], buf + 4096)
            put(buf + 4096 + 0x48, buf + 8192)
        if dest >= 0x36250000 and dest not in (0x3628F984, 0x3628FA88, 0x3628FAA8):
            return
        if dest == 0x3628F984:
            writes.append(
                (hex(m.reg_read(R + 1)), read(m.reg_read(R + 3), m.reg_read(R + 2)))
            )
        elif dest == 0x3628FA88:
            writes.append((hex(m.reg_read(R + 1)), (m.reg_read(R + 2),)))
        else:
            skipped.append(hex(dest))
        m.reg_write(R, 0)
        m.reg_write(PC, pc + 4)

    m.hook_add(UC_HOOK_MEM_READ | UC_HOOK_MEM_WRITE, watch)
    m.hook_add(UC_HOOK_CODE, hook)
    m.reg_write(R + 4, hw)
    m.reg_write(R + 5, engine + 32)
    run(0x362A57A4, 0x362A57B4)

    def packed(rect):
        x, y, z, t = rect
        return (x | (y << 16), z | (t << 16))

    assert len(accesses) == 4 and writes == [("0x1260", packed(clip))]
    print("ordinary", clip, writes)
    accesses.clear()
    writes.clear()
    put(buf + 32, 320, 720, 1600, 1440)
    put(buf + 64, *sub)
    put(sp + 0x114, buf + 32, buf + 64)
    run(0x36289B1C, 0x36289BD0)
    rect = sp + 0xC8
    put(buf + 768 + 16, buf + 2048)
    put(buf + 128 + 16, buf + 2048)
    put(hw + 0x2B04, 1)
    put(hw + 0x1AC, 1, 1)
    put(buf + 256 + 8, 211, 1)
    put(buf + 640 + 8, 212, 1)
    put(sp, buf + 128, buf + 256, buf + 384, buf + 512, buf + 640, rect, 0)
    run(0x36288D64, 0x190000, hw, engine + 32, 2, buf + 768)
    expected = tuple(v + o for v, o in zip(sub, (320, 720, 320, 720)))
    assert not accesses and m.reg_read(R) == 0
    assert read(rect, 4) == expected
    assert [w for a, w in writes if a == "0x12a8"] == [packed(expected)]
    assert not any(a in ("0x1260", "0x1264") for a, w in writes)
    assert set(skipped) == {"0x3624dc58", "0x3624d9dc", "0x3628faa8"}
    assert all(read(a, 4) == clip for a in slots)
    print(
        "filter", expected, "0x12a8", packed(expected), "clip accesses", len(accesses)
    )
    return writes


for sub in [(0, 0, 960, 720), (16, 20, 1280, 720)]:
    variants = [
        trial(clip, sub)
        for clip in [(0, 0, 1920, 720), (500, 800, 550, 850), (0, 720, 1920, 1440)]
    ]
    assert variants[0] == variants[1] == variants[2]
