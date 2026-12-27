"""Execute both Thumb paths on synthetic maps without a ROM or save."""
from pathlib import Path
import struct
import sys
import unittest

from unicorn import Uc, UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_THUMB
from unicorn.arm_const import (UC_ARM_REG_LR, UC_ARM_REG_PC, UC_ARM_REG_R0,
                               UC_ARM_REG_R1, UC_ARM_REG_R4, UC_ARM_REG_R5,
                               UC_ARM_REG_R12, UC_ARM_REG_SP)

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from build_issue24_25 import apply_manifest
from build_issue32 import DRAW, HELPER, ROM, assemble, row_helper
from issue_menu_v4t import ADDS, SCAN_START
from rc_perf import apply, overlay


class ListPerformanceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.before = bytearray(0x800000)
        source = (ROOT / "asm/strict_perf_tile_first_home_prefilter_balanced.s").read_text()
        native = assemble(source, 0xC5BA8)
        start = 0xC5D4A - 0xC5BA8
        cls.before[SCAN_START:SCAN_START+98] = native[start:start+98]
        for at in ADDS:
            cls.before[at:at+2] = assemble("adds r3,r3,r4", at)
        cls.before[HELPER:HELPER+112] = row_helper()
        cls.after = cls.before.copy()
        records = apply(cls.after)
        apply_manifest(cls.before, cls.after, records)

    def test_reject_unexpected_input_before_writing(self):
        with self.assertRaises(ValueError):
            overlay(bytes(self.before))
        for at in (SCAN_START, HELPER+110):
            bad = self.before.copy()
            bad[at] ^= 1
            original = bad.copy()
            with self.assertRaises(ValueError):
                apply(bad)
            self.assertEqual(bad, original)

    def run_code(self, cpu, pc):
        stop = ROM + 0x100
        cpu.reg_write(UC_ARM_REG_LR, stop | 1)
        cpu.reg_write(UC_ARM_REG_SP, 0x03007F00)
        steps = 0
        def count(*_):
            nonlocal steps
            steps += 1
        cpu.hook_add(UC_HOOK_CODE, count)
        cpu.emu_start(pc | 1, stop, count=30000)
        self.assertEqual(cpu.reg_read(UC_ARM_REG_PC), stop)
        self.assertEqual(cpu.reg_read(UC_ARM_REG_SP), 0x03007F00)
        return steps

    def test_copied_scanner_bitmap_and_cost(self):
        # Exercise all 10-bit indices with attributes and the shop's 320..345 rows.
        for first, size in ((320, 64), (376, 72)):
            for ids in (list(range(1024)), list(range(320, 346)) * 4):
                expected = sum(1 << (t-first) for t in set(ids) if first <= t < first+size)
                costs = []
                for image in (self.before, self.after):
                    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
                    cpu.mem_map(0x03000000, 0x8000)
                    cpu.mem_write(0x03005000, bytes(image[SCAN_START:SCAN_START+98]))
                    cpu.mem_write(0x03000058, struct.pack(f"<{len(ids)}H", *(t | 0xFC00 for t in ids)))
                    cpu.reg_write(UC_ARM_REG_R0, 0x03000058)
                    cpu.reg_write(UC_ARM_REG_R1, len(ids))
                    cpu.reg_write(UC_ARM_REG_R4, 0x03004000)
                    cpu.reg_write(UC_ARM_REG_R5, first << 22)
                    cpu.reg_write(UC_ARM_REG_R12, size << 22)
                    costs.append(self.run_code(cpu, 0x03005000))
                    self.assertEqual(cpu.mem_read(0x03004000, 16), expected.to_bytes(16, "little"))
                self.assertLessEqual(costs[1], costs[0])
                if first == 376 and len(ids) == 104:
                    self.assertLess(costs[1], costs[0] // 2)

    def test_shop_copy_pixels_attributes_and_cost(self):
        cells = [0xFC00 | t for t in (375, 376, 377, 402, 431, 445, 446, 447, 448, 490)]
        tiles = bytes(i for i in range(72) for _ in range(32))
        for y in (0, 2, 3, 18, 20):
            outputs, costs = [], []
            for image in (self.before, self.after):
                cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
                cpu.mem_map(ROM, 0x352000)
                cpu.mem_map(0x03000000, 0x8000)
                cpu.mem_map(0x06000000, 0x10000)
                cpu.mem_write(ROM + HELPER, bytes(image[HELPER:HELPER+112]))
                cpu.mem_write(ROM + DRAW, assemble("bx lr", DRAW))
                cpu.mem_write(0x0600EF00, tiles)
                cpu.mem_write(0x03000058 + 64*y + 6, struct.pack("<10H", *cells))
                cpu.mem_write(0x03003005, bytes([y]))
                cpu.reg_write(UC_ARM_REG_R5, 0x03003000)
                costs.append(self.run_code(cpu, ROM + HELPER))
                outputs.append(cpu.mem_read(0x03000000, 0x2000))
                self.assertEqual(cpu.reg_read(UC_ARM_REG_R5), 0x03003000)
            self.assertEqual(*outputs)
            self.assertEqual(outputs[1][0x1458], int(y in (2, 18)))
            if y in (2, 18):
                self.assertLess(costs[1], costs[0])
