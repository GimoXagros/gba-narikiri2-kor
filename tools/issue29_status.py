"""Align the INT column in the five fixed-width compact stat tables (issue 29)."""
from hashlib import sha256
import struct

from strict_packed_tree import unpack_tree
from strict_unit_codec import decode, encode_parts

# The base builder validates the complete v1.1d image. These local guards also
# allow disjoint overlays to run first while rejecting a moved or stale slot.
EXTRA_BOOK = (0x0C3604, 2400, 'e4d18086fa3b065d40b87d9a2a7b5aea78ce354a1157dacc33c2a52b21291959')
INT_LABEL = bytes.fromhex('7f0c147f041e')
# (binding offset, original text offset, literal space count, suffix, encoded v1.1d prefix).
INT_ROWS = (
    (0x14628, 0x2C4614, 6, b'%4d\n', 'b65000acef22c0'),  # party status
    (0x18AB8, 0x2C4CE0, 6, b'%4d\n', 'b65000acef22c0'),  # costume book gains
    (0x197F8, 0x2C607C, 6, b'%5d\n', 'b65000afa7c8b0'),  # bestiary, known
    (0x19888, 0x2C6104, 6, b'?????\n', 'b650004924924a2c'),  # bestiary, unknown
    (0xA51B8, 0x373844, 3, b'%4d\n', 'b6502b3bc8b0'),  # link costume exchange
)


def apply_status_alignment(image: bytes) -> tuple[bytes, list[dict]]:
    """Shorten existing encoded streams in-place without consuming slot suffix bytes."""
    if len(image) != 0x800000:
        raise ValueError('Expected 8 MiB ROM')
    start, size, expected_sha = EXTRA_BOOK
    packed = image[start:start + size]
    if sha256(packed).hexdigest() != expected_sha:
        raise ValueError('Unexpected stat text codebook')
    book = unpack_tree(packed)
    out = bytearray(image)
    records = []
    for binding, offset, padding, suffix, expected_hex in INT_ROWS:
        if struct.unpack_from('<I', image, binding)[0] != 0x08000000 + offset:
            raise ValueError(f'Stat pointer changed at {binding:#x}')
        before = bytes.fromhex(expected_hex)
        end = offset + len(before)
        if image[offset:end] != before:
            raise ValueError(f'Stat stream differs at {offset:#x}')
        original = INT_LABEL + b' ' * padding + suffix
        if decode(before, book, 32) != (original + b'\0', len(before)):
            raise ValueError(f'Unexpected decoded stat template at {offset:#x}')
        # One Hangul glyph and one column padding space both occupy 8 px.
        # INT is one glyph shorter than the adjacent three-glyph labels.
        corrected = INT_LABEL + b' ' * (padding - 1) + suffix
        encoded = encode_parts([corrected], 'compact', book)
        if len(encoded) > len(before) or decode(encoded, book, 32) != (corrected + b'\0', len(encoded)):
            raise ValueError(f'Stat re-encoding did not fit or roundtrip at {offset:#x}')
        next_end = offset + len(encoded)
        out[offset:next_end] = encoded
        records.append(dict(owner='status_int_column', binding=binding, offset=offset,
                            end=next_end, before_sha256=sha256(image[offset:next_end]).hexdigest(),
                            after_sha256=sha256(encoded).hexdigest()))
    return bytes(out), records
