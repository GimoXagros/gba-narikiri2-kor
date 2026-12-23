"""Exercise the real nine-row shop renderer. Set NARIKIRI2_V11F_ROM to run."""
import os
from pathlib import Path
import struct
import sys
import unittest

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE
from unicorn import arm_const as arm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from build_issue32 import TARGET, overlay, sha

# Two consecutive pages in the regression save. Keep both visible and pending
# maps live, including the five compact cells outside the list.
PAGES = ([1, 2, 3, 4, 5, 6, 9, 14, 15], [16, 20, 21, 23, 25, 26, 28, 29, 30])
STOP = 0x080C5E50
RETURN = 0x0203FF00


def setup(image):
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for address, size in ((0x08000000, 0x800000), (0x02000000, 0x40000),
                          (0x03000000, 0x8000), (0x06000000, 0x18000)):
        cpu.mem_map(address, size)
    cpu.mem_write(0x08000000, image)
    def words(at, *values):
        cpu.mem_write(at, struct.pack('<' + 'I' * len(values), *values))
    words(0x0300004C, 0x0600F800, 0x0600C000, 0)
    words(0x03000010, 0x1760)
    words(0x02004008, 0x02010000)
    words(0x02010630, 0x02011000)
    words(0x020110C4, 0x02012000)
    words(0x02012000, 1)
    words(0x02003FF8, 0x02020000)
    cpu.mem_write(0x02020A2C, b'\x11' * 79)
    cpu.mem_write(0x02010600, bytes([2, 1, 16, 19, 2, 2, 1, 13]))
    words(0x02013000, 0x02010600, 0, 0, 0, 0, 0x08017EB1, 9 << 16, 9)
    # 리온 and 공격력 from the side panel in the first-page capture.
    for cell, tile, glyph in ((50, 394, 144), (51, 422, 298), (434, 424, 31),
                              (435, 415, 22), (436, 435, 122)):
        at = 0x0C6254 + 32*glyph
        cpu.mem_write(0x0600C000 + 32*tile, image[at:at+32])
        cpu.mem_write(0x03000058 + cell*2, struct.pack('<H', tile | 0xD000))
    cpu.hook_add(UC_HOOK_CODE, lambda u, *_: u.emu_stop(), begin=STOP, end=STOP)
    return cpu


def page(cpu, ids):
    cpu.mem_write(0x02011004, bytes(ids))
    cpu.reg_write(arm.UC_ARM_REG_R0, 0x02013000)
    cpu.reg_write(arm.UC_ARM_REG_LR, RETURN | 1)
    cpu.reg_write(arm.UC_ARM_REG_SP, 0x03007E00)
    cpu.emu_start(0x08004831, RETURN, count=1_000_000)
    return cpu.reg_read(arm.UC_ARM_REG_PC)


@unittest.skipUnless(os.getenv('NARIKIRI2_V11F_ROM'), 'Requires private v1.1f')
class TestShop(unittest.TestCase):
    def test_transition(self):
        base = Path(os.environ['NARIKIRI2_V11F_ROM']).read_bytes()
        fixed, _ = overlay(base)
        self.assertEqual(sha(fixed), TARGET)
        old, new = setup(base), setup(fixed)
        self.assertEqual(page(old, PAGES[0]), RETURN)
        old.mem_write(0x0600F800, bytes(old.mem_read(0x03000058, 1280)))
        self.assertEqual(page(old, PAGES[1]), STOP)

        for ids in (*PAGES, PAGES[0]):
            # Old renderer in isolation is the reference for each complete page.
            single = setup(base)
            self.assertEqual(page(single, ids), RETURN)
            self.assertEqual(page(new, ids), RETURN)
            self.assertEqual(new.reg_read(arm.UC_ARM_REG_SP), 0x03007E00)
            self.assertEqual(new.mem_read(0x03001458, 1), b'\x01')
            self.assertEqual(new.mem_read(0x03000558 + 90*32, 30*32), bytes(30*32))
            for row in range(9):
                address = 0x03000058 + (2 + 2*row)*64 + 6
                for column in range(10):
                    at = address + 2*column
                    ref = int.from_bytes(single.mem_read(at, 2), 'little')
                    got = int.from_bytes(new.mem_read(at, 2), 'little')
                    tile = ref & 1023
                    if 376 <= tile < 448:
                        cell = 10*row + column
                        self.assertEqual(got, (ref & ~1023) | (256 + cell))
                        self.assertEqual(new.mem_read(0x03000558 + cell*32, 32),
                                         single.mem_read(0x0600C000 + tile*32, 32))
                    else:
                        self.assertEqual(got, ref)
            new.mem_write(0x0600F800, bytes(new.mem_read(0x03000058, 1280)))
            new.mem_write(0x0600E000, bytes(new.mem_read(0x03000558, 3840)))
            new.mem_write(0x03001458, b'\0')


if __name__ == '__main__':
    unittest.main()
