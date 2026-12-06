"""Restore five direct field nameplates that bypassed the translation inventory.

The three short labels fit native compact glyphs in their original slots. For
the other two, keep the original starts and decode the existing packed book
into a bounded caller stack buffer. Only their two BL instructions change.
"""
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import struct

from apply_japanese_patch_v11d import TARGET as V11D
from halfspace_retired_owners import manifest
from issue25_names import _compact_native
from strict_compact_font import validate_thumb
from strict_packed_tree import unpack_tree
from strict_unit_codec import decode_parts, encode_parts

ROM = 0x08000000
GLYPHS = Path(__file__).resolve().parents[1] / 'config/private_glyph_order.json'
HELPER = 0x35A6D8
DRAW = 0x1DDC
UNIT = 0x37E1F0
GEOMETRY_GATE = 0x36C790
HALFSPACE_DRAW = 0x2264
SLOT = 12
BOOKS = {'compact': (0xBC6CC, 3696), 'extra': (0xC3604, 2400)}


@dataclass(frozen=True)
class Nameplate:
    title: str
    start: int
    literal: int
    call: int
    previous: str
    book: str = ''


NAMES = (
    Nameplate('행상인', 0x307A10, 0x82AD4, 0x82ACA, '12b7deaeb3bcaeb3c6dd1200'),
    Nameplate('가디언', 0x31214C, 0x85DFC, 0x85DC0, 'b6deb0c3dea8b1dd00000000'),
    Nameplate('탑의 파수꾼', 0x31224C, 0x88708, 0x88670, '12c4b3c9cadeddc6dd120000', 'extra'),
    Nameplate('정보상', 0x312958, 0x8C094, 0x8C08A, '12bcdeaeb3ceb3d412000000'),
    Nameplate('파수꾼 도적', 0x312A08, 0x8C438, 0x8C412, '12d0cad812bcb0cc00000000', 'compact'),
)


def assemble(source, offset):
    from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB
    return bytes(Ks(KS_ARCH_ARM, KS_MODE_THUMB).asm(source, addr=ROM + offset)[0])


def helper():
    # r0 is the original window descriptor and r1 the original slot.
    # The strings contain only five glyphs and one interior word space.
    # Reuse the ordinary four-pixel compositor in its supported geometry
    # and the original synchronous formatter everywhere else.
    source = f"""
        adr r2,compact
        b shared
        adr r2,extra
    shared:
        push {{r4,lr}}
        sub sp,#40
        movs r4,r0
        movs r0,r1
        ldmia r2!,{{r1,r3}}
        str r1,[sp]
        str r3,[sp,#4]
        movs r1,#1
        str r1,[sp,#8]
        str r1,[sp,#12]
        movs r1,#{SLOT}
        add r2,sp,#16
        movs r3,#24
        bl {ROM + UNIT}
        cmp r0,#0
        beq done
        movs r0,r4
        bl {ROM + GEOMETRY_GATE}
        cmp r0,#0
        beq fallback
        movs r2,r1
        movs r0,r4
        add r1,sp,#16
        bl {ROM + HALFSPACE_DRAW}
        b done
    fallback:
        movs r0,r4
        add r1,sp,#16
        bl {ROM + DRAW}
    done:
        add sp,#40
        pop {{r4,pc}}
        .balign 4,0
    compact: .word {ROM + BOOKS['compact'][0]}, {BOOKS['compact'][1]}
    extra: .word {ROM + BOOKS['extra'][0]}, {BOOKS['extra'][1]}
    """
    payload = assemble(source, HELPER)
    validate_thumb(payload, 4)
    return payload


def fix_npc_names(base):
    if len(base) != 0x800000 or sha256(base).hexdigest() != V11D:
        raise ValueError('NPC labels require the exact replacement v1.1d')
    glyphs = json.loads(GLYPHS.read_text(encoding='utf-8'))['glyphs']
    original_owner = next(o for o in manifest()['owners'] if o['reclaim_start'] == HELPER)
    end = original_owner['reclaim_end']
    prefix = base[original_owner['start']:HELPER]
    data = helper()
    if (sha256(base[HELPER:end]).hexdigest() != original_owner['suffix_before_sha256']
            or sha256(prefix).hexdigest() != original_owner['prefix_sha256']
            or len(data) > end - HELPER):
        raise ValueError('NPC adapter must fit the verified inactive suffix')
    # Verify the end marker still decodes before the adapter even under the
    # current full-text book, which was rebalanced for issue 25.
    full_book = unpack_tree(base[0xBA26C:0xBC6CC])
    _, consumed = decode_parts(prefix[:original_owner['encoded_used']], full_book, 283, 1, 1)
    if consumed != original_owner['encoded_used']:
        raise ValueError('Live dialogue stream overlaps the NPC adapter')
    result = bytearray(base)
    writes = []

    def write(owner, offset, payload):
        end = offset + len(payload)
        if result[offset:end] != base[offset:end]:
            raise ValueError('NPC writers overlap')
        writes.append(dict(owner=owner, offset=offset, end=end,
                           before_sha256=sha256(base[offset:end]).hexdigest(),
                           after_sha256=sha256(payload).hexdigest()))
        result[offset:end] = payload

    write('field_nameplate_decoder', HELPER, data)
    for name in NAMES:
        if (base[name.start:name.start + SLOT] != bytes.fromhex(name.previous)
                or struct.unpack_from('<I', base, name.literal)[0] != ROM + name.start
                or base[name.call:name.call + 4] != assemble(f'bl {ROM + DRAW}', name.call)):
            raise ValueError(f'Unexpected source or consumer for {name.title}')
        raw = _compact_native(name.title, glyphs)
        payload = raw + b'\0'
        if name.book:
            start, size = BOOKS[name.book]
            book = unpack_tree(base[start:start + size])
            payload = encode_parts([raw], 'compact', book)
            decoded, used = decode_parts(payload, book, 24, 1, 1)
            if decoded != raw + b'\0' or used != len(payload):
                raise ValueError(f'Nameplate encoding mismatch for {name.title}')
            entry = HELPER + (4 if name.book == 'extra' else 0)
            write('field_nameplate_call', name.call, assemble(f'bl {ROM + entry}', name.call))
        if len(payload) > SLOT:
            raise ValueError(f'Nameplate exceeds original slot for {name.title}')
        write('field_nameplate_text', name.start, payload)
    return bytes(result), writes
