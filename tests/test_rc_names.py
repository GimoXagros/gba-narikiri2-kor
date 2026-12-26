"""Profile display regression. The CPU tests need a private NARIKIRI2_V11G_ROM."""
import os
from pathlib import Path
import struct
import unittest

from test_issue32_shop import arm, setup
from build_issue24_25 import integrate
from find_gba_lz77_asset import decompress_lz77_stream
from rc_names import CALL, DIRECT, ROM, masks, overlay


class NameOverlayTests(unittest.TestCase):
    def test_mask_order_and_palette(self):
        row = bytes.fromhex('0f f0 00 ff')
        font = bytes(81 * 32) + row * (26 * 8)
        self.assertEqual(masks(font), bytes([0b11001001]) * 208)
        with self.assertRaises(ValueError):
            masks(font[:-1] + b'\x01')

    def test_wrong_baseline_does_not_patch(self):
        with self.assertRaises(ValueError):
            overlay(bytes(0x800000))


@unittest.skipUnless(os.getenv('NARIKIRI2_V11G_ROM'), 'Requires private v1.1g')
class PromptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = Path(os.environ['NARIKIRI2_V11G_ROM']).read_bytes()
        cls.image, _ = integrate(base, [overlay(base)])
        cls.font, _ = decompress_lz77_stream(base, 0x37D9E0, 8192)

    def draw(self, compact, full, offset=0, pressure=False, *, call=CALL,
             root=0x02003160, summary=None, live=(), pending=(), scroll=0, future=None):
        cpu = setup(self.image)
        cpu.mem_write(0x02003FF8, struct.pack('<I', root))
        profile = 0x02003160 + offset
        record = compact.ljust(19, b'\0') + full.ljust(13, b'\0')
        cpu.mem_write(profile, record)
        if future:
            cpu.mem_write(0x02003160 + 60, future[0])
            cpu.mem_write(0x02003124 + 19, future[1])
        x, y = (1, 13) if call == CALL else (9, 5)
        argument = profile
        if call == 0x12C64:
            x, y = 4, 2 + 2 * (offset // 60)
            argument = 0x02003124 + (offset // 60) * 19
            cpu.mem_write(argument, (summary or compact).ljust(19, b'\0'))
        cpu.mem_write(0x0300145A, bytes([11 if call == CALL else 0]))
        cpu.mem_write(0x03000018, b'\x0c\x1f')
        cpu.mem_write(0x03003358, bytes([scroll]))
        cpu.mem_write(0x02010600, bytes([x, y, x + 8, y + 1, x, y, 2, 13]))
        shadow = 0x03000058 + 64 * y + 2 * x
        cpu.mem_write(shadow, b'\x10\xd0' * 8)
        if pressure:
            cpu.mem_write(0x0600F800, struct.pack('<72H', *range(376, 448)))
            if pressure == 'exhausted':
                cpu.mem_write(0x0600F890, struct.pack('<22H', *range(490, 512)))
        for end, entries in ((0x0600FD40, live), (0x03000558, pending)):
            if entries:
                cpu.mem_write(end - 2 * len(entries),
                              struct.pack('<' + 'H' * len(entries), *(0xFC00 | t for t in entries)))
        protected = {t: cpu.mem_read(0x0600C000 + 32 * t, 32) for t in (*live, *pending)}
        for reg, value in ((arm.UC_ARM_REG_R0, 0x02010600),
                           (arm.UC_ARM_REG_R1, 0x08304DEC if call == CALL else argument),
                           (arm.UC_ARM_REG_R2, profile),
                           (arm.UC_ARM_REG_SP, 0x03007E00)):
            cpu.reg_write(reg, value)
        cpu.emu_start((ROM + call) | 1, ROM + call + 4, count=500_000)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), ROM + call + 4)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_SP), 0x03007E00)
        self.assertEqual(cpu.mem_read(profile, 32), record)
        for t, original in protected.items():
            self.assertEqual(cpu.mem_read(0x0600C000 + 32 * t, 32), original)
        words = struct.unpack('<8H', cpu.mem_read(shadow, 16))
        self.assertTrue(all(w & 0xFC00 == 0xD000 for w in words), words)
        return cpu, [w & 1023 for w in words]

    def test_menu_status_and_summary_preserve_palette_and_available_tiles(self):
        for call in DIRECT:
            for offset in (0, 60):
                with self.subTest(call=hex(call), offset=offset):
                    cpu, tiles = self.draw(b'az', 'ａｚ'.encode('cp932'), offset, True, call=call)
                    for i, index in enumerate((81, 106)):
                        self.assertIn(tiles[i], range(192, 240))
                        self.assertEqual(cpu.mem_read(0x0600C000 + tiles[i] * 32, 32),
                                         self.font[index * 32:(index + 1) * 32])
                    self.assertEqual(self.draw(b'a', b'\x95\x51', offset, call=call)[1][0], 81)
                    cpu, tiles = self.draw(b'a', b'\x82\x81', offset, 'exhausted', call=call)
                    self.assertEqual(cpu.mem_read(0x0600C000 + 32 * tiles[0], 32),
                                     self.font[81 * 32:82 * 32])

    def test_live_and_pending_tiles_and_scroll_boundary(self):
        for site in (*DIRECT, CALL):
            for busy in (0, 32, 42):
                with self.subTest(site=site, busy=busy):
                    cpu, tiles = self.draw(b'abcdef', 'ａｂｃｄｅｆ'.encode('cp932'),
                                           pressure='exhausted', call=site, scroll=8,
                                           live=range(192, 192 + busy, 2),
                                           pending=range(193, 192 + busy, 2))
                    self.assertEqual(tiles[:6], list(range(192 + busy, 198 + busy)))
                    for index, tile in enumerate(tiles[:6], 81):
                        original = self.font[index * 32:(index + 1) * 32]
                        bg = 0xbb if site == CALL else 0
                        self.assertEqual(cpu.mem_read(0x0600C000 + tile * 32, 32),
                                         bytes(b | bg for b in original))
            for options in (dict(scroll=9), dict(pressure='exhausted', pending=range(192, 240))):
                self.assertEqual(self.draw(b'a', b'\x82\x81', call=site, **options)[1][0], 81)

    def test_scan_skips_pinned_last_row_and_pending_last_cell(self):
        for bank in (416, 192, 224):
            pending = [bank + 1]
            if bank == 224:
                pending = list(range(192, 224)) + pending
            _, tiles = self.draw(b'az', 'ａｚ'.encode('cp932'), pressure=bank != 416,
                                 live=[bank], pending=pending, scroll=8)
            self.assertEqual(tiles[:2], [bank + 2, bank + 3])

    def test_save_preview_reserves_future_legacy_cells(self):
        # These codes in the other record may be rendered after our name.
        future = (b'\x12\xb1\xd1', b'\x12\xb0\xb2\xd0')
        for busy, expected in ((0, [195, 196]), (32, [226, 227])):
            _, tiles = self.draw(b'az', 'ａｚ'.encode('cp932'), pressure='exhausted',
                                 future=future, pending=range(192, 192 + busy))
            self.assertEqual(tiles[:2], expected)

    def test_private_korean_and_literal_question_mark_under_pressure(self):
        parts = [(b'\x7f\x0d\x16', b'\x92\x89'), (b'?', b'\x81\x48'),
                 (b'az', b'\x82\x81\x82\x9a'), (b'\x7f\x05\x03', b'\x8c\x5e')]
        for call in (*DIRECT, CALL):
            for order in (parts, parts[::-1]):
                name, full = (b''.join(seq) for seq in zip(*order))
                normal, expected = self.draw(name, full, call=call)
                for busy in (0, 32):
                    cpu, actual = self.draw(name, full, call=call, pressure='exhausted',
                                            pending=range(192, 192 + busy))
                    for a, b in zip(actual[:5], expected[:5]):
                        if b == 47:
                            self.assertEqual(a, 47)
                        else:
                            self.assertIn(a, range(192 + busy, 240))
                            self.assertEqual(cpu.mem_read(0x0600C000 + a * 32, 32),
                                             normal.mem_read(0x0600C000 + b * 32, 32))

    def test_summary_without_matching_active_profile_is_not_converted(self):
        for root in (0, 0x02003124, 0xFFFFFFFF):
            self.assertEqual(self.draw(b'a', b'\x82\x81', call=0x12C64, root=root)[1][0], 81)
        self.assertEqual(self.draw(b'a', b'\x82\x81', call=0x12C64, summary=b'ab')[1][:2], [81, 82])

    def test_all_lowercase_glyphs_both_profiles_and_full_cache(self):
        for offset in (0, 60):
            for text in ('Kyari', 'Jack', 'abcdef', 'ghijkl', 'mnopqr', 'stuvwx', 'yz'):
                with self.subTest(offset=offset, text=text):
                    full = ''.join(chr(ord(c) + 0xFEE0) for c in text).encode('cp932')
                    pressure = 'exhausted' if text.islower() else False
                    cpu, tiles = self.draw(text.encode(), full, offset, pressure)
                    self.assertEqual(tiles[len(text):], [16] * (8 - len(text)))
                    for c, tile in zip(text, tiles):
                        index = ord(c) - 16
                        if c.isupper():
                            self.assertEqual(tile, index)
                            continue
                        if pressure:
                            self.assertIn(tile, range(192, 240))
                        raw = self.font[index * 32:(index + 1) * 32]
                        self.assertEqual(cpu.mem_read(0x0600C000 + tile * 32, 32),
                                         bytes(b | 0xBB for b in raw))

    def test_korean_keyboard_and_unrelated_records_are_not_latin(self):
        compact = b'abcdef'
        native = list(range(81, 87))
        table = 0xCADA4 + (ord('a') - 32) * 2
        korean = self.image[table:table + 12]
        self.assertEqual(korean, b''.join(bytes((0x95, x)) for x in native))
        self.assertEqual(self.draw(compact, korean)[1][:6], native)
        full = 'ａｂｃｄｅｆ'.encode('cp932')
        self.assertEqual(self.draw(compact, full, offset=120)[1][:6], native)
        self.assertEqual(self.draw(compact, full[::-1])[1][:6], native)

    def test_mixed_private_and_legacy_cells(self):
        # 캐로 uses two three-byte compact tokens and two full-width pairs.
        compact = bytes.fromhex('7f0d167f0503')
        full = bytes.fromhex('92898c5e')
        before, korean = self.draw(compact, full)
        after, mixed = self.draw(compact + b'az', full + 'ａｚ'.encode('cp932'))
        for i in (0, 1):
            self.assertEqual(before.mem_read(0x0600C000 + korean[i] * 32, 32),
                             after.mem_read(0x0600C000 + mixed[i] * 32, 32))
        for pos, index in ((2, 81), (3, 106)):
            raw = self.font[index * 32:(index + 1) * 32]
            self.assertEqual(after.mem_read(0x0600C000 + mixed[pos] * 32, 32),
                             bytes(b | 0xBB for b in raw))


if __name__ == '__main__':
    unittest.main()
