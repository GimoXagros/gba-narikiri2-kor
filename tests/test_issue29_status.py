"""Verify the issue 29 stat-column overlay using a synthetic compact text book."""
import hashlib
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import issue29_status as status
from strict_packed_tree import pack_tree
from strict_unit_codec import build_book, decode, encode_parts


class StatusAlignmentTest(unittest.TestCase):
    def setUp(self):
        self.base = bytearray(b'\xff' * 0x800000)
        originals = [status.INT_LABEL + b' ' * pad + suffix for _, _, pad, suffix, _ in status.INT_ROWS]
        self.book = build_book(originals, 'compact')
        packed = pack_tree(self.book)
        start = status.EXTRA_BOOK[0]
        self.base[start:start + len(packed)] = packed
        rows = []
        for (binding, offset, pad, suffix, _), original in zip(status.INT_ROWS, originals, strict=True):
            encoded = encode_parts([original], 'compact', self.book)
            struct.pack_into('<I', self.base, binding, 0x08000000 + offset)
            self.base[offset:offset + len(encoded)] = encoded
            rows.append((binding, offset, pad, suffix, encoded.hex()))
        self.rows = rows
        book_guard = (start, len(packed), hashlib.sha256(packed).hexdigest())
        self.enterContext(patch.object(status, 'EXTRA_BOOK', book_guard))
        self.enterContext(patch.object(status, 'INT_ROWS', tuple(rows)))

    def test_all_five_rows_keep_the_native_format_and_neighboring_bytes(self):
        output, records = status.apply_status_alignment(bytes(self.base))
        self.assertEqual(len(output), 0x800000)
        self.assertEqual(len(records), 5)
        restored = bytearray(output)
        for row, record in zip(self.rows, records, strict=True):
            binding, offset, padding, suffix, previous = row
            end = record['end']
            raw, consumed = decode(output[offset:end], self.book, 32)
            self.assertEqual(end - offset, consumed)
            self.assertEqual(raw, status.INT_LABEL + b' ' * (padding - 1) + suffix + b'\0')
            self.assertEqual(struct.unpack_from('<I', output, binding)[0], 0x08000000 + offset)
            self.assertLessEqual(end - offset, len(bytes.fromhex(previous)))
            neighbor_pad = padding - 2
            # Both fixed digit fields and the hidden question marks end at
            # the same column for adjacent three-glyph labels and INT.
            for value in (0, 9, 10, 99, 100, 999, 1000, 9999, 10000):
                field = suffix % value if suffix.startswith(b'%') else suffix
                self.assertEqual(2 + padding - 1 + len(field), 3 + neighbor_pad + len(field))
            restored[offset:end] = self.base[offset:end]
        self.assertEqual(restored, self.base)

    def test_changed_pointer_and_stream_are_rejected(self):
        binding, offset, *_ = self.rows[-1]
        for address in (binding, offset, status.EXTRA_BOOK[0]):
            with self.subTest(address=address):
                corrupt = self.base.copy()
                corrupt[address] ^= 1
                with self.assertRaises(ValueError):
                    status.apply_status_alignment(bytes(corrupt))
