"""Exercise the two replacement Thumb instructions without a game ROM."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R7

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import rc_jp
from build_issue24_25 import apply_manifest, sha


class CostumeTPTest(unittest.TestCase):
    def test_ratio_and_write_scope(self):
        site = 0x7604
        base = bytearray(0x800000)
        base[site:site+4] = bytes.fromhex("40000130")
        with patch.object(rc_jp, "V11G", sha(base)):
            output, records = rc_jp.overlay(bytes(base))
        apply_manifest(base, output, records)
        self.assertEqual([(r["offset"], r["end"]) for r in records], [(site, site+4)])
        self.assertEqual(len(output), len(base))
        cpu = Uc(UC_ARCH_ARM, UC_MODE_THUMB)
        cpu.mem_map(0x7000, 0x1000)
        cpu.mem_write(site, output[site:site+4])
        for old, new in ((999, 487), (487, 999), (999, 999), (2, 1), (1, 999), (999, 0)):
            for current in range(old + 1):
                cpu.reg_write(UC_ARM_REG_R0, (2*current + 1)*new)
                cpu.reg_write(UC_ARM_REG_R1, new)
                cpu.reg_write(UC_ARM_REG_R7, old)
                cpu.emu_start(site | 1, site+4, count=2)
                self.assertEqual(cpu.reg_read(UC_ARM_REG_R1), new)
                self.assertEqual(cpu.reg_read(UC_ARM_REG_R7), old)
                q, remainder = divmod(current*new, old)
                self.assertEqual(cpu.reg_read(UC_ARM_REG_R0) // (2*old), q + (2*remainder >= old))

    def test_reject_changed_code_and_wrong_base(self):
        base = bytes(0x800000)
        with self.assertRaisesRegex(ValueError, "v1.1g"):
            rc_jp.overlay(base)
        with patch.object(rc_jp, "V11G", sha(base)):
            with self.assertRaisesRegex(ValueError, "TP instructions"):
                rc_jp.overlay(base)
