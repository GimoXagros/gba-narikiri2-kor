"""ROM-private CPU regression for both field lookups and their exact name tiles.

Set NARIKIRI2_V11E_ROM for the source and optionally NARIKIRI2_EVENT_ROM for an
integrated image to check. The test never writes either file.
"""
import json
import os
from pathlib import Path
import struct
import sys
import unittest

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_HOOK_CODE, UC_HOOK_MEM_READ
from unicorn import arm_const as arm

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from issue29_event_names import SPEAKERS, TABLE, fix_event_names
from issue29_npc import GLYPHS, ROM


# The common event routine computes r6 = event_id * 4, then copies r6 to r10
# before the second lookup. Each case starts at the actual table address load.
PATHS = ((0x8013c, 0x80144, arm.UC_ARM_REG_R6),
         (0x8024e, 0x80256, arm.UC_ARM_REG_R10))


def exercise(image, index, path, clear, fallback=False):
    start, call, index_reg = path
    cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
    for at, size in ((ROM, 0x800000), (0x02000000, 0x40000),
                     (0x03000000, 0x8000), (0x06000000, 0x20000)):
        cpu.mem_map(at, size)
    cpu.mem_write(ROM, image)
    cpu.mem_write(0x0300004c, struct.pack('<III', 0x0600f800, 0x0600c000, 0))
    cpu.mem_write(0x03000010, struct.pack('<H', 0x100))
    cpu.mem_write(0x0300145a, bytes([clear]))
    cpu.mem_write(0x03000058, b'\x07\0' * 640)
    stack = 0x03007d00
    descriptor = bytes((2, 1, 33 if fallback else 15, 8, 2, 1, 1, 13))
    cpu.mem_write(stack, descriptor + bytes([0xa5]) * 32)
    saved = {getattr(arm, f'UC_ARM_REG_R{i}'): 0x12340000 + i for i in range(4, 12)}
    saved[index_reg] = 4 * index
    cpu.reg_write(arm.UC_ARM_REG_CPSR, 0x3f)
    cpu.reg_write(arm.UC_ARM_REG_SP, stack)
    for reg, value in saved.items():
        cpu.reg_write(reg, value)
    args = []
    cpu.hook_add(UC_HOOK_CODE, lambda u, a, s, _: args.append(
        (u.reg_read(arm.UC_ARM_REG_R0), u.reg_read(arm.UC_ARM_REG_R1))),
        begin=ROM + call, end=ROM + call)
    reads = []
    slots_start = ROM + min(s.slot for s in SPEAKERS)
    slots_end = ROM + max(s.slot for s in SPEAKERS) + 8
    cpu.hook_add(UC_HOOK_MEM_READ, lambda u, a, p, s, v, _: reads.append((p, p + s)),
                 begin=slots_start - 8, end=slots_end + 7)
    stop = ROM + call + 4
    cpu.emu_start(ROM + start + 1, stop, count=400000)
    source = ROM + SPEAKERS[index].slot
    if args != [(stack, source)] or cpu.reg_read(arm.UC_ARM_REG_PC) != stop:
        raise AssertionError('Event lookup or nameplate return failed')
    if not reads or any(a < source or b > source + 8 for a, b in reads):
        raise AssertionError(f'Decoder read outside the selected eight-byte slot: {reads}')
    if (cpu.reg_read(arm.UC_ARM_REG_SP) != stack or
            bytes(cpu.mem_read(stack + 8, 32)) != bytes([0xa5]) * 32 or
            any(cpu.reg_read(reg) != value for reg, value in saved.items())):
        raise AssertionError('Event draw damaged caller state')
    end_x = cpu.mem_read(stack + 4, 1)[0]
    words = struct.unpack('<640H', cpu.mem_read(0x03000058, 1280))
    if any(v != 7 for i, v in enumerate(words) if not 34 <= i < 32 + end_x):
        raise AssertionError('Event draw modified neighboring tiles')
    return [bytes(cpu.mem_read(0x0600c000 + (v & 1023) * 32, 32)) for v in words[34:32+end_x]]


class EventNameTests(unittest.TestCase):
    def test_reject_wrong_revision(self):
        with self.assertRaises(ValueError):
            fix_event_names(b'')

    @unittest.skipUnless(os.environ.get('NARIKIRI2_V11E_ROM'), 'Private v1.1e required')
    def test_indexed_names_render_at_both_calls(self):
        baseline = Path(os.environ['NARIKIRI2_V11E_ROM']).read_bytes()
        combined, _ = fix_event_names(baseline)
        image = combined
        if requested := os.environ.get('NARIKIRI2_EVENT_ROM'):
            image = Path(requested).read_bytes()
            self.assertTrue(image == combined, "Candidate differs from verified overlay")
        self.assertEqual(image[TABLE:TABLE + 12], baseline[TABLE:TABLE + 12])
        glyphs = json.loads(GLYPHS.read_text(encoding='utf8'))['glyphs']
        for index, speaker in enumerate(SPEAKERS):
            self.assertEqual(baseline.count(struct.pack('<I', ROM + speaker.slot)), 1)
            for inner in range(1, 8):
                self.assertNotIn(struct.pack('<I', ROM + speaker.slot + inner), baseline)
            for path in PATHS:
                for clear in (0, 11):
                    expected = []
                    for char in speaker.title:
                        at = 0xc6254 + glyphs.index(char) * 32
                        expected.append(bytes(value | (clear * 17) for value in baseline[at:at+32]))
                    for fallback in (False, True):
                        with self.subTest(name=speaker.title, call=hex(path[1]), background=clear, fallback=fallback):
                            self.assertEqual(exercise(image, index, path, clear, fallback), expected)


if __name__ == '__main__':
    unittest.main()
