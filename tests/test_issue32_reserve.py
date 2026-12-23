"""Exhaust the real compact caches with NARIKIRI2_V11F_ROM (local only)."""
import os
from pathlib import Path
import struct
import unittest

from test_issue32_shop import RETURN, arm, setup
from build_issue32 import integrate, overlay, sha
from build_v11g import TARGET, cache_overlay

MAP, SHADOW, TILES = 0x0600F800, 0x03000058, 0x0600C000
SOURCE, CONTEXT = 0x02001000, 0x02001100


@unittest.skipUnless(os.getenv("NARIKIRI2_V11F_ROM"), "needs verified v1.1f")
class ReserveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = Path(os.environ["NARIKIRI2_V11F_ROM"]).read_bytes()
        cls.image, _ = integrate(base, [overlay(base), cache_overlay(base)])
        if sha(cls.image) != TARGET:
            raise ValueError("Unexpected ROM")

    def allocate(self, entry, source):
        cpu = self.cpu
        cpu.mem_write(SOURCE, source)
        cpu.reg_write(arm.UC_ARM_REG_R0, SOURCE)
        cpu.reg_write(arm.UC_ARM_REG_R8, CONTEXT)
        cpu.reg_write(arm.UC_ARM_REG_SP, 0x03007E00)
        cpu.reg_write(arm.UC_ARM_REG_LR, RETURN | 1)
        regs = list(range(arm.UC_ARM_REG_R4, arm.UC_ARM_REG_R11 + 1))
        saved = list(map(cpu.reg_read, regs))
        cpu.emu_start(entry | 1, RETURN, count=100000)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), RETURN)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_SP), 0x03007E00)
        self.assertEqual(list(map(cpu.reg_read, regs)), saved)
        return cpu.reg_read(arm.UC_ARM_REG_R0)

    def test_pin_both_maps_full_match_release_and_bounds(self):
        for entry in (0x080C5BA8, 0x083631C4):
            for mode, first, count in ((0, 376, 72), (1, 320, 64)):
                self.cpu = cpu = setup(self.image)
                cpu.mem_write(0x03000010, struct.pack("<H", 0x1760 | mode))
                cpu.mem_write(0x03000018, b"\x0c\x1f")
                cpu.mem_write(0x0300145A, bytes([11 * mode]))
                for i in range(count):
                    cpu.mem_write([MAP, SHADOW][i % 2] + i*2, struct.pack("<H", 0xd000 + first + i))
                stable = cpu.mem_read(TILES, 0x3D40)
                for i in range(22):
                    # Same prefilter word, different last word.
                    data = b"\xff"*28 + struct.pack("<I", i)
                    self.assertEqual(self.allocate(entry, data), 490+i)
                    cpu.mem_write([MAP, SHADOW][i % 2] + (639-i)*2, struct.pack("<H", 0xbc00 + 490+i))
                    self.assertEqual(self.allocate(entry, data), 490+i)
                    self.assertEqual(cpu.mem_read(TILES + 32*(490+i), 32), data)
                before = cpu.mem_read(TILES, 0x4100)
                self.assertEqual(self.allocate(entry, b"q"*32), 47)
                self.assertEqual(cpu.mem_read(TILES, 0x4100), before)
                cpu.mem_write(SHADOW + (639-17)*2, bytes(2))
                cpu.mem_write(0x03003358, b"\x09")
                self.assertEqual(self.allocate(entry, b"q"*32), 47)
                cpu.mem_write(0x03003358, b"\x08")
                cpu.mem_write(MAP + 671*2, struct.pack("<H", 507))
                self.assertEqual(self.allocate(entry, b"q"*32), 47)
                cpu.mem_write(MAP + 671*2, bytes(2))
                cpu.mem_write(0x03003358, b"\x02")
                self.assertEqual(self.allocate(entry, b"q"*32), 507)
                self.assertEqual(cpu.mem_read(TILES, 0x3800), stable[:0x3800])
                self.assertEqual(cpu.mem_read(0x0600FD00, 64), stable[-64:])
                self.assertEqual(cpu.mem_read(0x06010000, 256), bytes(256))


if __name__ == "__main__":
    unittest.main()
