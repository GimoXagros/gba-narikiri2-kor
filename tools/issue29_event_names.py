"""Translate the three indexed event speakers in their original 8-byte slots.

The two field calls share the compact decoder installed by issue29_npc.
The v1.1e image pins the helper, the compact codebook and its font.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
import struct

from apply_japanese_patch_v11e import TARGET as V11E
from issue25_names import _compact_native
from issue29_npc import BOOKS, DRAW, GLYPHS, HELPER, ROM, assemble
from strict_packed_tree import unpack_tree
from strict_unit_codec import decode_parts, encode_parts


@dataclass(frozen=True)
class EventSpeaker:
    title: str
    slot: int
    previous: str


TABLE = 0x73809C
CALLS = (0x80144, 0x80256)
SPEAKERS = (
    EventSpeaker('셀시우스', 0x3055BC, 'bed9bcb3bd000000'),
    EventSpeaker('다오스', 0x3055B4, 'c0deb5bd00000000'),
    EventSpeaker('왈큐레', 0x3055AC, 'dcd9b7adb0da0000'),
)


def fix_event_names(base: bytes) -> tuple[bytes, list[dict]]:
    if len(base) != 0x800000 or sha256(base).hexdigest() != V11E:
        raise ValueError('Event name overlay requires the verified v1.1e')
    book_at, book_size = BOOKS['compact']
    tree = unpack_tree(base[book_at:book_at + book_size])
    glyphs = json.loads(GLYPHS.read_text(encoding='utf-8'))['glyphs']
    changes = []
    for index, speaker in enumerate(SPEAKERS):
        slot = speaker.slot
        source = bytes.fromhex(speaker.previous)
        pointer, = struct.unpack_from('<I', base, TABLE + 4 * index)
        if pointer != ROM + slot or base[slot:slot + len(source)] != source:
            raise ValueError(f'Unexpected event name pointer or slot for {speaker.title}')
        native = _compact_native(speaker.title, glyphs)
        packed = encode_parts([native], 'compact', tree)
        if len(packed) > len(source) or decode_parts(packed, tree, 24, 1, 1) != (native + b'\0', len(packed)):
            raise ValueError(f'Event name cannot be decoded within its slot: {speaker.title}')
        changes.append(('event_name_text', slot, packed))

    for call in CALLS:
        if base[call:call + 4] != assemble(f'bl {ROM + DRAW}', call):
            raise ValueError(f'Unexpected event formatter call at {call:#x}')
        changes.append(('event_name_call', call, assemble(f'bl {ROM + HELPER}', call)))

    image = bytearray(base)
    records = []
    for owner, offset, data in changes:
        end = offset + len(data)
        records.append(dict(owner=owner, offset=offset, end=end,
                            before_sha256=sha256(base[offset:end]).hexdigest(),
                            after_sha256=sha256(data).hexdigest()))
        image[offset:end] = data
    return bytes(image), records
