"""Exercise the field script's real nameplate call, formatter, cache and VRAM.

Set NARIKIRI2_V11D_ROM to the verified private baseline. NARIKIRI2_ISSUE29_ROM
optionally selects an integrated candidate. No BIOS, ROM or save is shipped.
"""
import json
import os
import re
from pathlib import Path
import struct
import sys
import unittest

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import (
    UC_ARM_REG_CPSR, UC_ARM_REG_PC, UC_ARM_REG_R0,
    UC_ARM_REG_R1, UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6,
    UC_ARM_REG_R7, UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10,
    UC_ARM_REG_R11, UC_ARM_REG_SP,
)

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from halfspace_compact import compose
from issue29_npc import fix_npc_names, GLYPHS, NAMES, ROM, helper


def run_plate(image, name, clear, fallback=False, guard_neighbors=True):
    """Execute from the field's BL and stop at that instruction's return PC."""
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for at, size in ((ROM, 0x800000), (0x02000000, 0x40000),
                     (0x03000000, 0x8000), (0x06000000, 0x20000)):
        cpu.mem_map(at, size)
    cpu.mem_write(ROM, image)
    cpu.mem_write(0x0300004c, struct.pack('<III', 0x0600f800, 0x0600c000, 0))
    cpu.mem_write(0x03000010, struct.pack('<H', 0x100))
    cpu.mem_write(0x0300145a, bytes([clear]))
    cpu.mem_write(0x03000058, b'\x07\0' * 640)
    window = 0x02000100
    cpu.mem_write(window, bytes((2, 1, 33 if fallback else 15, 8, 2, 1, 1, 13)))
    stack = 0x03007e00
    canary = b'\xa5' * 32
    cpu.mem_write(stack, canary)
    stored = (UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
              UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11)
    for reg in stored:
        cpu.reg_write(reg, 0x12340000 + reg)
    pointer = struct.unpack_from('<I', image, name.literal)[0]
    cpu.reg_write(UC_ARM_REG_CPSR, 0x3f)
    cpu.reg_write(UC_ARM_REG_SP, stack)
    cpu.reg_write(UC_ARM_REG_R0, window)
    cpu.reg_write(UC_ARM_REG_R1, pointer)
    end = ROM + name.call + 4
    cpu.emu_start(ROM + name.call + 1, end, count=400000)
    if cpu.reg_read(UC_ARM_REG_PC) != end:
        raise AssertionError('Field call failed to return')
    if (cpu.reg_read(UC_ARM_REG_SP) != stack or bytes(cpu.mem_read(stack, 32)) != canary
            or any(cpu.reg_read(r) != 0x12340000 + r for r in stored)):
        raise AssertionError('Field call corrupted its caller')
    x = cpu.mem_read(window + 4, 1)[0]
    words = struct.unpack('<640H', bytes(cpu.mem_read(0x03000058, 1280)))
    if guard_neighbors and any(v != 7 for i, v in enumerate(words) if not 34 <= i < 32 + x):
        raise AssertionError('Field call modified neighboring cells')
    return [bytes(cpu.mem_read(0x0600c000 + (v & 1023) * 32, 32)) for v in words[34:32+x]]


class NameplateTests(unittest.TestCase):
    @unittest.skipUnless(os.environ.get('NARIKIRI2_V11D_ROM'), 'Private baseline required')
    def test_all_immediate_kana_nameplate_literals_in_field_code(self):
        baseline = Path(os.environ['NARIKIRI2_V11D_ROM']).read_bytes()
        result = set()
        for call in range(0x7D000, 0x99000, 2):
            hi, lo = struct.unpack_from('<HH', baseline, call)
            if hi & 0xf800 != 0xf000 or lo & 0xf800 != 0xf800:
                continue
            delta = (hi & 2047) << 12 | (lo & 2047) << 1
            if call + 4 + (delta ^ 0x400000) - 0x400000 != 0x1ddc:
                continue
            # Field handlers load a fixed name into r1 immediately before
            # BL, sometimes with one intervening instruction to set up r0.
            for load in (call-2, call-4):
                op, = struct.unpack_from('<H', baseline, load)
                if op >> 8 != 0x49:
                    continue
                literal = ((load + 4) & ~3) + (op & 255) * 4
                start = struct.unpack_from('<I', baseline, literal)[0] - ROM
                if not 0 <= start < len(baseline):
                    continue
                end = baseline.find(b'\0', start, start+32)
                if end > start and re.fullmatch(rb'[\x12\xa1-\xdf ]{2,}', baseline[start:end]):
                    result.add((call, literal, start))
                break
        self.assertEqual(result, {(n.call, n.literal, n.start) for n in NAMES})
        for plate in NAMES:
            for offset in range(1, 12):
                self.assertEqual(baseline.find(struct.pack('<I', ROM + plate.start + offset)), -1)

    def test_assembler_fits_reviewed_suffix(self):
        self.assertLessEqual(len(helper()), 126)

    @unittest.skipUnless(os.environ.get('NARIKIRI2_V11D_ROM'), 'Private baseline required')
    def test_all_field_calls_render_the_named_tiles_and_preserve_neighbors(self):
        baseline = Path(os.environ['NARIKIRI2_V11D_ROM']).read_bytes()
        image, writes = fix_npc_names(baseline)
        if requested := os.environ.get('NARIKIRI2_ISSUE29_ROM'):
            integrated = Path(requested).read_bytes()
            for row in writes:
                start, end = row['offset'], row['end']
                self.assertEqual(integrated[start:end], image[start:end])
            image = integrated
        glyphs = json.loads(GLYPHS.read_text(encoding='utf8'))['glyphs']
        for plate in NAMES:
            for clear in (0, 11):
                with self.subTest(name=plate.title, background=clear):
                    tiles, advances = [], []
                    for c in plate.title:
                        if c == ' ':
                            tile, advance = bytes(32), 4
                        else:
                            at = 0xC6254 + glyphs.index(c) * 32
                            tile, advance = baseline[at:at+32], 8
                        if clear:
                            tile = bytes(b | 0xbb for b in tile)
                        tiles.append(tile)
                        advances.append(advance)
                    expected = compose(tiles, advances, clear)[0]
                    self.assertNotEqual(run_plate(baseline, plate, clear, guard_neighbors=False), expected)
                    self.assertEqual(run_plate(image, plate, clear), expected)
                    if plate.book:
                        # A deliberately unsupported geometry exercises the old
                        # synchronous renderer with the same owned RAM name.
                        fallback_tiles = run_plate(image, plate, clear, fallback=True)
                        for index, char in enumerate(plate.title):
                            if char != ' ':
                                self.assertEqual(fallback_tiles[index], tiles[index])


if __name__ == '__main__':
    unittest.main()
