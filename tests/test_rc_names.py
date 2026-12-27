"""Profile display regression. The CPU tests need a private NARIKIRI2_V11G_ROM."""
import os
from pathlib import Path
import struct
import unittest

from test_issue32_shop import arm, setup
from build_issue24_25 import integrate
from find_gba_lz77_asset import decompress_lz77_stream
from rc_names import CALL, DIRECT, EVENT, REFRESH, ROM, SPEAKERS, masks, overlay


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
             root=0x02003160, summary=None, live=(), pending=(), scroll=0, future=None, visible_tiles=None,
             previews=None, stock_calls=None, first=None):
        cpu = setup(self.image)
        cpu.mem_write(0x02003FF8, struct.pack('<I', root))
        profile = 0x02003160 + offset
        record = compact.ljust(19, b'\0') + full.ljust(13, b'\0')
        cpu.mem_write(profile, record)
        if first:
            cpu.mem_write(0x02003160, first)
        if previews:
            cpu.mem_write(0x02003124, previews)
        if future:
            cpu.mem_write(0x02003160 + 60, future[0])
            cpu.mem_write(0x02003124 + 19, future[1])
        speaker = call in (CALL, EVENT) or call in SPEAKERS
        x, y = (1, 13) if speaker else (9, 5)
        argument = profile
        if call == 0x12C64:
            x, y = 4, 2 + 2 * (offset // 60)
            argument = 0x02003124 + (offset // 60) * 19
            cpu.mem_write(argument, (summary or compact).ljust(19, b'\0'))
        cpu.mem_write(0x0300145A, bytes([11 if speaker else 0]))
        cpu.mem_write(0x03000018, b'\x0c\x1f')
        cpu.mem_write(0x03003358, bytes([scroll]))
        cpu.mem_write(0x02010600, bytes([x, y, x + 8, y + 1, x, y, 2, 13]))
        if call == REFRESH:
            argument = 0x082C38B8  # %l%s resets the cursor before printing r2.
            cpu.mem_write(0x02010600, bytes([x, y - 1, x + 6, y + 1, x + 6, y, 1, 13]))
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
        for t, data in (visible_tiles or {}).items():
            self.assertIn(t, live)
            cpu.mem_write(0x0600C000 + t * 32, data)
        protected = {t: cpu.mem_read(0x0600C000 + 32 * t, 32) for t in (*live, *pending)}
        for reg, value in ((arm.UC_ARM_REG_R0, 0x02010600),
                           (arm.UC_ARM_REG_R1, 0x08304DEC if speaker else argument),
                           (arm.UC_ARM_REG_R2, profile),
                           (arm.UC_ARM_REG_SP, 0x03007E00)):
            cpu.reg_write(reg, value)
        if stock_calls is not None:
            from unicorn import UC_HOOK_CODE
            cpu.hook_add(UC_HOOK_CODE, lambda c, pc, size, user: stock_calls.append(pc),
                         begin=0x080C5BA8, end=0x080C5BA8)
        stop = ROM + call + 4
        if call == EVENT:
            cpu.mem_write(0x02010608, bytes([58 + offset // 60]))
            cpu.reg_write(arm.UC_ARM_REG_R4, 0x02010600 - 20)
            cpu.reg_write(arm.UC_ARM_REG_R5, 0x02010600)
            stop = ROM + 0x98940
        saved = [cpu.reg_read(arm.UC_ARM_REG_R4 + i) for i in range(8)]
        cpu.emu_start((ROM + call) | 1, stop, count=500_000)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), stop)
        self.assertEqual([cpu.reg_read(arm.UC_ARM_REG_R4 + i) for i in range(8)], saved)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_SP), 0x03007E00)
        self.assertEqual(cpu.mem_read(profile, 32), record)
        for t, original in protected.items():
            self.assertEqual(cpu.mem_read(0x0600C000 + 32 * t, 32), original)
        words = struct.unpack('<8H', cpu.mem_read(shadow, 16))
        self.assertTrue(all(w & 0xFC00 == 0xD000 for w in words), words)
        return cpu, [w & 1023 for w in words]

    def test_party_refresh_and_skill_header(self):
        for call in (REFRESH, 0x13B46):
            for offset in (0, 60):
                for pressure in (False, 'exhausted'):
                    with self.subTest(call=hex(call), offset=offset, pressure=pressure):
                        for name, full in ((b'Jack', 'Ｊａｃｋ'.encode('cp932')),
                                           (b'Kyari', 'Ｋｙａｒｉ'.encode('cp932')),
                                           (b'a', b'\x95\x51')):
                            def pixels(site):
                                cpu, tiles = self.draw(name, full, offset, pressure, call=site)
                                return [cpu.mem_read(0x0600C000 + 32 * t, 32) for t in tiles[:len(name)]]
                            self.assertEqual(pixels(call), pixels(0xEDB6))

    def test_speaker_calls_preserve_both_alphabets(self):
        self.assertEqual(len(set(SPEAKERS)), 30)
        for call in (*SPEAKERS, EVENT):
            with self.subTest(call=hex(call)):
                cpu, tiles = self.draw(b'a', b'\x82\x81', 60, call=call)
                self.assertEqual(cpu.mem_read(0x0600C000 + 32 * tiles[0], 32),
                                 bytes(b | 0xbb for b in self.font[81 * 32:82 * 32]))
                self.assertEqual(self.draw(b'a', b'\x95\x51', call=call)[1][0], 81)

    def test_menu_status_and_summary_preserve_palette_and_available_tiles(self):
        for call in DIRECT:
            for offset in (0, 60):
                with self.subTest(call=hex(call), offset=offset):
                    cpu, tiles = self.draw(b'az', 'ａｚ'.encode('cp932'), offset, True, call=call)
                    for i, index in enumerate((81, 106)):
                        self.assertIn(tiles[i], range(160, 176))
                        self.assertEqual(cpu.mem_read(0x0600C000 + tiles[i] * 32, 32),
                                         self.font[index * 32:(index + 1) * 32])
                    self.assertEqual(self.draw(b'a', b'\x95\x51', offset, call=call)[1][0], 81)
                    cpu, tiles = self.draw(b'a', b'\x82\x81', offset, 'exhausted', call=call)
                    self.assertEqual(cpu.mem_read(0x0600C000 + 32 * tiles[0], 32),
                                     self.font[81 * 32:82 * 32])

    def test_live_and_pending_tiles_and_scroll_boundary(self):
        for site in (*DIRECT, REFRESH, CALL):
            for busy in (0, 10, 11, 16, 26, 27, 32, 48, 58, 64, 74):
                with self.subTest(site=site, busy=busy):
                    cpu, tiles = self.draw(b'abcdef', 'ａｂｃｄｅｆ'.encode('cp932'),
                                           pressure='exhausted', call=site, scroll=8,
                                           live=range(160, 160 + busy, 2),
                                           pending=range(161, 160 + busy, 2))
                    self.assertEqual(tiles[:6], list(range(160 + busy, 166 + busy)))
                    for index, tile in enumerate(tiles[:6], 81):
                        original = self.font[index * 32:(index + 1) * 32]
                        bg = 0xbb if site == CALL else 0
                        self.assertEqual(cpu.mem_read(0x0600C000 + tile * 32, 32),
                                         bytes(b | bg for b in original))
            for options in (dict(scroll=9), dict(pressure='exhausted', pending=range(81, 240))):
                self.assertEqual(self.draw(b'a', b'\x82\x81', call=site, **options)[1][0], 81)

    def test_scan_skips_pinned_last_row_and_pending_last_cell(self):
        for bank in (416, 160, 176, 192, 224):
            pending = ([] if bank == 416 else list(range(160, bank))) + [bank + 1]
            _, tiles = self.draw(b'az', 'ａｚ'.encode('cp932'), pressure=bank != 416,
                                 live=[bank], pending=pending, scroll=8)
            self.assertEqual(tiles[:2], [bank + 2, bank + 3])

    def test_save_preview_reserves_future_legacy_cells(self):
        # These codes in the other record may be rendered after our name.
        future = (b'\x12\xa1\xb1\xd1', b'\x12\xa0\xa2\xb0\xb2\xd0')
        for busy, expected in ((0, [162, 163]), (16, [179, 180]),
                               (32, [195, 196]), (64, [226, 227])):
            _, tiles = self.draw(b'az', 'ａｚ'.encode('cp932'), pressure='exhausted',
                                 future=future, pending=range(160, 160 + busy))
            self.assertEqual(tiles[:2], expected)

    def test_private_korean_and_literal_question_mark_under_pressure(self):
        parts = [(b'\x7f\x0d\x16', b'\x92\x89'), (b'?', b'\x81\x48'),
                 (b'az', b'\x82\x81\x82\x9a'), (b'\x7f\x05\x03', b'\x8c\x5e')]
        for call in (*DIRECT, REFRESH, CALL):
            for order in (parts, parts[::-1]):
                name, full = (b''.join(seq) for seq in zip(*order))
                normal, expected = self.draw(name, full, call=call)
                for busy in (0, 16, 32, 48, 64):
                    cpu, actual = self.draw(name, full, call=call, pressure='exhausted',
                                            pending=range(160, 160 + busy))
                    for a, b in zip(actual[:5], expected[:5]):
                        if b == 47:
                            self.assertEqual(a, 47)
                        else:
                            self.assertIn(a, range(160 + busy, 240))
                            self.assertEqual(cpu.mem_read(0x0600C000 + a * 32, 32),
                                             normal.mem_read(0x0600C000 + b * 32, 32))

    def test_full_142_preserves_real_question_mark_and_mixed_order(self):
        compact = bytes.fromhex("7f0d16") + b"a?bc" + bytes.fromhex("7f0503")
        full = bytes.fromhex("9289") + "ａ？ｂｃ".encode("cp932") + bytes.fromhex("8c5e")
        for site in (*DIRECT, REFRESH, CALL):
            for offset in (0, 60):
                with self.subTest(site=site, offset=offset):
                    ref, normal = self.draw(compact, full, offset, call=site)
                    cpu, pinned = self.draw(compact, full, offset, "exhausted", call=site,
                                            pending=range(192, 240))
                    self.assertEqual(pinned[2], 47)
                    for i in (0, 1, 3, 4, 5):
                        self.assertIn(pinned[i], range(160, 176))
                        self.assertEqual(cpu.mem_read(0x0600C000 + pinned[i]*32, 32),
                                         ref.mem_read(0x0600C000 + normal[i]*32, 32))

    def test_two_names_with_142_map_pins_and_six_legacy_reservations(self):
        # First name in six live cells. A different save summary occupies
        # six more cells which must survive the following name draw.
        first = (176, 183, 184, 185, 186, 187)
        legacy = b"".join(bytes((0x12, b, 0x12)) for b in range(0xA1, 0xA7))
        old = {t: bytes([t]) * 32 for t in first}
        for site in (0xEDB6, 0xF3CE, CALL):
            cpu, ids = self.draw(b"ghijkl", "ｇｈｉｊｋｌ".encode("cp932"), pressure="exhausted",
                                 call=site, live=first, visible_tiles=old, pending=range(192, 240),
                                 future=(b"", legacy))
            self.assertEqual(cpu.mem_read(0x02003124 + 19, 18), legacy)
            self.assertEqual(cpu.mem_read(0x0600C000 + 177*32, 6*32), bytes(6*32))
            for index, tile in enumerate(ids[:6], 87):
                raw = self.font[index*32:(index+1)*32]
                bg = 0xBB if site == CALL else 0
                self.assertEqual(cpu.mem_read(0x0600C000 + tile * 32, 32),
                                 bytes(b | bg for b in raw))

    def test_twelve_legacy_codes_keep_both_aliases_and_six_live_letters(self):
        # 94 + 48 in the maps, 24 distinct references in the two previews.
        # The first six letters occupy six of the remaining eight RC6 slots.
        first = [172, 173, 174, 175, 236, 237]
        legacy = [*range(160, 172), *range(224, 236)]
        for shift in (b"", b"\x12"):
            previews = b"".join((shift + bytes(range(b, b + 6))).ljust(19, b"\0")
                                for b in (0xD0, 0xD6))
            for site in (0xEDB6, 0xF3CE, CALL):
                cpu, ids = self.draw(b"ghijkl", "ｇｈｉｊｋｌ".encode("cp932"), call=site,
                                     pressure="exhausted", live=first, pending=range(176, 224),
                                     previews=previews, visible_tiles={t: bytes([t])*32 for t in first})
                self.assertEqual(cpu.mem_read(0x02003124, 38), previews)
                for tile in legacy:
                    self.assertEqual(cpu.mem_read(0x0600C000 + tile * 32, 32), bytes(32))
                for index, tile in enumerate(ids[:6], 87):
                    raw = self.font[index*32:(index+1)*32]
                    bg = 0xBB if site == CALL else 0
                    self.assertEqual(cpu.mem_read(0x0600C000 + tile * 32, 32),
                                     bytes(b | bg for b in raw))

    def test_pressure_through_full_pool_with_previous_pair(self):
        # Keep the old bank order through 202. From 203 we need the keyboard.
        # Render both names and keep the first one visible to the second.
        for site in (*DIRECT, REFRESH, CALL):
            for occupied in range(179, 215):
                pending = list(range(144, 240))[:occupied-94]
                live = list(range(120, 120 + max(0, occupied - 190)))
                written = {}
                for raw in (b"opqrst", b"uvwxyz"):
                    full = "".join(chr(b + 0xFEE0) for b in raw).encode("cp932")
                    cpu, ids = self.draw(raw, full, call=site, pressure="exhausted",
                                         live=live, pending=pending, visible_tiles=written)
                    for tile, letter in zip(ids, raw):
                        self.assertIn(tile, range(120 if occupied <= 202 else 81, 240))
                        self.assertNotIn(tile, pending)
                        self.assertNotIn(tile, live)
                        start = (letter - 16) * 32
                        expected = bytes(b | (0xBB if site == CALL else 0)
                                         for b in self.font[start:start+32])
                        self.assertEqual(cpu.mem_read(0x0600C000 + 32*tile, 32), expected)
                        written[tile] = expected
                        live.append(tile)
                self.assertEqual(len(written), 12)

    def test_direct_private_glyphs_skip_failed_stock_allocations(self):
        compact = bytes.fromhex("7f0d167f0503") * 3
        full = bytes.fromhex("92898c5e") * 3
        for site in DIRECT:
            normal, busy = [], []
            ref, tiles = self.draw(compact, full, call=site, stock_calls=normal)
            cpu, ids = self.draw(compact, full, call=site, pressure="exhausted",
                                 pending=range(144, 240), stock_calls=busy)
            self.assertTrue(normal)
            self.assertEqual(busy, [])
            self.assertEqual(ids[6:], [16, 16])
            for old, new in zip(tiles[:6], ids[:6]):
                self.assertEqual(cpu.mem_read(0x0600C000 + 32 * new, 32),
                                 ref.mem_read(0x0600C000 + 32 * old, 32))

    def test_last_bank_skips_both_maps_and_future_keyboard_cells(self):
        for b in range(0xA8, 0xD0):
            tile = b - 48
            busy = [t for t in range(160, 240) if t != b + 16]
            live = [t for t in range(120, 160) if t != tile][:37]
            expected = sorted(set(range(120, 160)) - {tile} - set(live))
            cpu, ids = self.draw(b"ab", "ａｂ".encode("cp932"), pressure="exhausted",
                                 live=live, pending=busy, future=(bytes([b]), b""))
            self.assertEqual(ids[:2], expected)
            for reserved in (tile, b + 16):
                self.assertEqual(cpu.mem_read(0x0600C000 + reserved * 32, 32), bytes(32))

    def test_both_legacy_modes_are_pinned_before_drawing_second_name(self):
        # D0..DF select 160..175, or 224..239 when the shift flag is set.
        for b in range(0xD0, 0xE0):
            for expected in (b - 48, b + 16):
                with self.subTest(code=b, reserved=expected):
                    pending = list(range(160, expected))
                    if expected == 239:
                        # Leave one earlier slot so we can request a second.
                        pending.remove(238)
                    _, ids = self.draw(b"ab", "ａｂ".encode("cp932"), pressure="exhausted",
                                       pending=pending, future=(bytes([b]), b""))
                    self.assertNotIn(expected, ids[:2])

    def test_repeat_with_previous_names_still_visible(self):
        compact = b"ab" + bytes.fromhex("7f0d167f0503") + b"cd"
        full = "ａｂ".encode("cp932") + bytes.fromhex("92898c5e") + "ｃｄ".encode("cp932")
        for site in (*DIRECT, REFRESH, CALL):
            ref, normal = self.draw(compact, full, call=site)
            for first in (120, 128, 144, 160, 168, 176, 192, 200, 208, 224):
                # 94 stock + 104 reserve pins. Twelve additional cells are
                # the two outgoing names. Four free cells alone cannot fit six.
                live = range(first, first + 12)
                pending = sorted(set(range(120, 240)) - set(range(first, first + 16)))
                glyphs = [bytes(ref.mem_read(0x0600C000 + i * 32, 32)) for i in normal[:6]]
                cpu, ids = self.draw(compact, full, pressure="exhausted", call=site,
                                     live=live, pending=pending,
                                     visible_tiles=dict(zip(live, glyphs)))
                self.assertTrue(set(ids[:6]).intersection(live))
                for i, data in enumerate(glyphs):
                    self.assertEqual(cpu.mem_read(0x0600C000 + 32 * ids[i], 32), data)

    def test_saturated_pair_borrows_only_idle_keyboard_cells(self):
        # All 214 normal tiles are busy. Leave exactly 12 spill cells after
        # both maps, the current names, and two future save names.
        previews = b'mnopqr'.ljust(19, b'\0') + bytes(range(0xA0, 0xA6)).ljust(19, b'\0')
        protected = set(range(81, 99)) | set(range(112, 118))
        for site in (*DIRECT, REFRESH, CALL):
            pending = [*range(120, 240), 99, 100]
            # A preview updates its own summary. Keep its previous cells live.
            if site == 0x12C64:
                pending.extend([*range(93, 99), *range(112, 118)])
            live = [101]
            written = {}
            for name in (b'abcdef', b'ghijkl'):
                full = ''.join(chr(0xFEE0 + b) for b in name).encode('cp932')
                cpu, ids = self.draw(name, full, 60 if written else 0, 'exhausted', call=site,
                                     first=b'abcdef' if written else None, previews=previews,
                                     future=(b'ghijkl', previews[19:]), live=live, pending=pending,
                                     visible_tiles=written)
                for b, tile in zip(name, ids):
                    self.assertIn(tile, set(range(81, 120)) - protected - set(live) - set(pending))
                    glyph = bytes(cpu.mem_read(0x0600C000 + 32 * tile, 32))
                    start = (b - 16) * 32
                    self.assertEqual(glyph, bytes(x | (0xbb if site == CALL else 0)
                                                  for x in self.font[start:start+32]))
                    written[tile] = glyph
                    live.append(tile)
            self.assertEqual(len(written), 12)

    def test_redraw_reuses_only_a_complete_match(self):
        # Simulate a still-visible previous frame. Reject an almost identical
        # tile at every possible word offset before accepting the next one.
        from rc_names import MATCH
        for end in (122, 130, 146, 162, 176, 192, 208, 224, 240):
            cpu = setup(self.image)
            original = bytes(range(32))
            cpu.mem_write(0x02010000, original)
            for i in range(8):
                wrong = bytearray(original)
                wrong[i * 4] ^= 1
                cpu.mem_write(0x0600C000 + (end - 2) * 32, original + bytes(wrong))
                for reg, value in ((arm.UC_ARM_REG_R1, 0x0600C000),
                                   (arm.UC_ARM_REG_R2, 240),
                                   (arm.UC_ARM_REG_R4, 0x02010000),
                                   (arm.UC_ARM_REG_LR, ROM + CALL + 1)):
                    cpu.reg_write(reg, value)
                cpu.emu_start((ROM + MATCH) | 1, ROM + CALL, count=5000)
                self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), ROM + CALL)
                self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_R0), end - 2)
                self.assertFalse(cpu.reg_read(arm.UC_ARM_REG_CPSR) & (1 << 30))

    def test_six_triples_fit_without_modifying_profile_or_other_columns(self):
        compact = bytes.fromhex("7f0d167f0503") * 3
        full = bytes.fromhex("92898c5e") * 3
        ref, normal = self.draw(compact, full, call=0xEDB6)
        for pending in (range(192, 240), range(176, 224), range(160, 208)):
            cpu, ids = self.draw(compact, full, pressure="exhausted", pending=pending)
            self.assertEqual(ids[6:], [16, 16])
            for i in range(6):
                expected = ref.mem_read(0x0600C000 + 32 * normal[i], 32)
                self.assertEqual(cpu.mem_read(0x0600C000 + 32 * ids[i], 32),
                                 bytes(b | 0xBB for b in expected))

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
                            self.assertIn(tile, range(160, 176))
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
