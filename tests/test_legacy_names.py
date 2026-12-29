"""Run the patched call sites with a private NARIKIRI2_V12_ROM."""
import os
import struct
import unittest
from pathlib import Path

from unicorn import UC_HOOK_CODE

from test_issue32_shop import RETURN, arm, setup
import legacy_names as names
from build_legacy_names import overlay
from find_gba_lz77_asset import decompress_lz77_stream
from issue29_npc import ROM


class BuildTests(unittest.TestCase):
    def test_unpinned_input_is_rejected(self):
        with self.assertRaises(ValueError):
            overlay(bytes(0x800000))

    def test_extents(self):
        self.assertEqual(len(names.BANKS), 16)
        ends = {start: end for start, end, *_ in names.TAILS}
        self.assertEqual(len(ends), len(names.TAILS))
        for key, code in ((names.HUD, names.hud()), (names.WALK, names.walk()),
                          (names.KANA, names.kana()), (names.EXTENDED, names.extended()),
                          (names.INIT, names.init()), (names.ACTOR, names.actor_store()),
                          (names.REUSE, names.equipment_reuse()), (names.GEAR, names.equipment_labels()),
                          (names.EXPAND, names.expand()+names.prescan())):
            self.assertLessEqual(key+len(code), ends[key])
        for start in (*names.BANKS, names.TABLE):
            self.assertLessEqual(start+64, ends[start])


@unittest.skipUnless(os.getenv("NARIKIRI2_V12_ROM"), "Requires private v1.2")
class RendererTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = Path(os.environ["NARIKIRI2_V12_ROM"]).read_bytes()
        cls.image, _ = overlay(base)
        cls.font, _ = decompress_lz77_stream(base, 0x37D9E0, 8192)

    def draw(self, short, full, actor=0, color=12, site=names.BATTLE, mode=1, occupied=4, seed=None):
        cpu = setup(self.image)
        profile, copy, win = 0x02003160, 0x02011B44, 0x02010600
        speaker = site in names.SPEAKERS
        x, y = (1, 13) if speaker else (14, 16) if site == names.BATTLE else (11, 2)
        data = short.ljust(19, b"\0") + full.ljust(13, b"\0")
        source = profile + actor*60
        cpu.mem_write(0x02003FF8, struct.pack("<I", profile))
        cpu.mem_write(source, data)
        cpu.mem_write(copy-134, bytes([actor]))
        cpu.mem_write(copy, short+b"\0")
        cpu.mem_write(0x03000010, bytes([0x60 | (mode if site == names.BATTLE else 0)]))
        cpu.mem_write(0x03000018, b"\x0c\x1f")
        cpu.mem_write(0x0300145A, bytes([11 if speaker else 0]))
        cpu.mem_write(win, bytes([x, y-1, x+8, y+1, x, y, 1, color]))
        for k in range(occupied):
            end = 0x0600FD40 if k % 2 else 0x03000558
            cpu.mem_write(end-2*(k//2+1), struct.pack("<H", 0xFC00 | (192+k)))
        bank = 0x0600C000 + 192*32
        cpu.mem_write(bank, b"\x5a"*1024)
        if seed is not None:
            cpu.mem_write(0x0600C000+427*32, seed)
        arg = 0x083635C0 if speaker else copy if site == names.BATTLE else source
        for i, value in enumerate((win, arg, source)):
            cpu.reg_write(arm.UC_ARM_REG_R0+i, value)
        for i in range(8):
            cpu.reg_write(arm.UC_ARM_REG_R4+i, 0xBEEF00+i)
        cpu.reg_write(arm.UC_ARM_REG_SP, 0x03007E00)
        stop = ROM+site+4
        cpu.emu_start(ROM+site+1, stop, count=500000)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), stop)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_SP), 0x03007E00)
        self.assertEqual([cpu.reg_read(arm.UC_ARM_REG_R4+i) for i in range(8)],
                         [0xBEEF00+i for i in range(8)])
        self.assertEqual(cpu.mem_read(source, len(data)), data)
        self.assertEqual(cpu.mem_read(bank, 32*occupied), b"\x5a"*(32*occupied))
        words = struct.unpack("<6H", cpu.mem_read(0x03000058+64*y+2*x, 12))
        return cpu, words

    def test_profile_not_party_order_and_hp_palette(self):
        for actor in (0, 1):
            for color in (12, 15):
                for start in range(97, 123, 6):
                    s = bytes(range(start, min(start+6, 123)))
                    full = b"".join(bytes([130, ch+32]) for ch in s)
                    cpu, words = self.draw(s, full, actor, color)
                    for ch, word in zip(s, words):
                        self.assertEqual(word >> 12, color)
                        tile = word & 1023
                        self.assertIn(tile, range(196, 224))
                        self.assertEqual(cpu.mem_read(0x0600C000+32*tile, 32),
                                         self.font[(ch-16)*32:(ch-15)*32])

    def test_keyboard_guest_full_bank_and_wrong_mode(self):
        for full, options in ((b"\x95\x51", {}), (b"\x82\x81", {"actor": 2}),
                              (b"\x82\x81", {"occupied": 32}), (b"\x82\x81", {"mode": 0})):
            self.assertEqual(self.draw(b"a", full, **options)[1][0], 0xC051)

    def test_equipment_redraw_and_decode_failure(self):
        # Run both rows, including label setup and the native fallback.
        def redraw(force_failure):
            cpu = setup(self.image)
            profile, win, sp = 0x02003160, 0x02010600, 0x03007E00
            cpu.mem_write(0x02003FF8, struct.pack("<I", profile))
            cpu.mem_write(0x03000018, b"\x0c\x1f")
            cpu.mem_write(win, bytes([11, 1, 30, 13, 11, 2, 1, 13]))
            for i, (short, full) in enumerate((("ﾌﾘｵ", "フリオ"), ("ｷｬﾛ", "キャロ"))):
                cpu.mem_write(profile+60*i, short.encode("cp932").ljust(19, b"\0")
                              + full.encode("cp932")+b"\0")
            for i in range(8):
                cpu.reg_write(arm.UC_ARM_REG_R4+i, 0xFACE00+i)
            cpu.reg_write(arm.UC_ARM_REG_SP, sp)
            cpu.reg_write(arm.UC_ARM_REG_LR, RETURN | 1)
            labels = []

            def observe(uc, pc, size, user):
                if pc == ROM+names.GEAR+26 and force_failure:
                    uc.reg_write(arm.UC_ARM_REG_R0, 0)
                if pc == ROM+names.GEAR+36:
                    labels.append(uc.reg_read(arm.UC_ARM_REG_R9))

            cpu.hook_add(UC_HOOK_CODE, observe, begin=ROM+names.GEAR+26, end=ROM+names.GEAR+36)
            cpu.emu_start(ROM+0x11D29, RETURN, count=1000000)
            self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), RETURN)
            self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_SP), sp)
            self.assertEqual([cpu.reg_read(arm.UC_ARM_REG_R4+i) for i in range(8)],
                             [0xFACE00+i for i in range(8)])
            self.assertEqual(labels, [0x082C3DF0 if force_failure else sp-48]*2)
            for y, short in ((2, "ﾌﾘｵ"), (8, "ｷｬﾛ")):
                row = struct.unpack("<3H", cpu.mem_read(0x03000058+64*y+22, 6))
                for tile, ch in zip(row, short.encode("cp932")):
                    src = (ch-48)*32
                    self.assertEqual(cpu.mem_read(0x0600C000+32*(tile & 1023), 32),
                                     self.font[src:src+32])
            return cpu.mem_read(win, 8), cpu.mem_read(0x03000058, 1280), cpu.mem_read(0x0600C000, 14336)

        self.assertEqual(redraw(False), redraw(True))

    def test_reuse_needs_a_complete_match(self):
        src = (0xCC-48)*32
        tile = self.font[src:src+32]
        for changed in (None, *range(32)):
            seed = bytearray(tile)
            if changed is not None:
                seed[changed] ^= 1
            cpu, words = self.draw(b"\xcc", "フ".encode("cp932"), color=13, actor=1,
                                   site=names.DIRECT[1], seed=bytes(seed))
            self.assertEqual(words[0], 0xD000 | (427 if changed is None else 416))
            self.assertEqual(cpu.mem_read(0x0600C000+427*32, 32), seed)

    def test_bounded_actor_copy(self):
        actor, root = 0x02011624, 0x02003160
        for who in (0, 1):
            for length in range(20):
                cpu = setup(self.image)
                source = root + who*60
                cpu.mem_write(0x02003FF8, struct.pack("<I", root))
                # The converter can emit 3 bytes per cell. Also probe missing NUL.
                name = (b"\x12\xb6\xde"*7)[:length]
                data = name.ljust(19, b"\0") + b"\x83K"*6 + b"\0"
                cpu.mem_write(source, data)
                cpu.mem_write(actor+0x13C, b"\xa5"*40)
                for i, value in enumerate((actor, source, 0x02016000)):
                    cpu.reg_write(arm.UC_ARM_REG_R0+i, value)
                cpu.reg_write(arm.UC_ARM_REG_SP, 0x03007E00)
                cpu.emu_start(ROM+0x1D745, ROM+0x1D766, count=100000)
                self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), ROM+0x1D766)
                expected = name+b"\0"
                if length >= 10:
                    expected = struct.pack("<IIH", 0x444E007F, source, 0)
                if length == 19:
                    expected = b"?\0"
                self.assertEqual(cpu.mem_read(actor+0x13C, 40), expected.ljust(40, b"\xa5"))
                self.assertEqual(cpu.mem_read(source, 32), data)

    def test_shift_and_combining_marks_do_not_hide_later_letters(self):
        for site in (names.BATTLE, *names.DIRECT, *names.SPEAKERS):
            tone = 12 if site == names.BATTLE else 13
            bg = 0xBB if site in names.SPEAKERS else 0
            for short, full, kana in ((b"\x12\xb1\x12a", "あａ", 193),
                                      (b"\xb6\xdea", "ガａ", 134), (b"\xca\xdfz", "パｚ", 154)):
                cpu, words = self.draw(short, full.encode("cp932"), color=tone, site=site)
                for ref, word in zip((kana, short[-1]-16), words):
                    self.assertEqual(word >> 12, tone)
                    self.assertEqual(cpu.mem_read(0x0600C000+32*(word & 1023), 32),
                                     bytes(b | bg for b in self.font[32*ref:32*(ref+1)]))
