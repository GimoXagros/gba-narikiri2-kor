"""Build v1.1g from v1.1f, retaining the separate shop-row fix."""
from build_issue32 import (emit, main, overlay, ROM, V11F, assemble, checked_writes, decode_parts, manifest,
                           require, sha, unpack_tree, validate_thumb)

SPILL = 0x36CB78


def spill_code():
    # Both exhausted paths own the same 20-byte frame and r4 source.
    # BG0 32x32, char block 3, map 31, VOFS=0..8: keep row 20 free too.
    # The costume shop later scrolls by two pixels without clearing VRAM.
    # Match the complete tile before looking for a free slot in both maps.
    # Over budget or scrolled farther, use tile 47 instead of waiting forever.
    code = assemble("""
        ldr r0,cnt
        ldrh r1,[r0]
        ldr r2,layout
        cmp r1,r2
        bne full
        ldr r0,scroll
        ldrb r0,[r0]
        cmp r0,#8
        bhi full
        ldr r1,[r4,#12]
        ldr r5,tiles
        movs r2,#22
        lsls r0,r2,#22
        mov r12,r0
    match:
        ldr r7,[r5,#12]
        cmp r1,r7
        bne skip
        bl 0x080c5d0e
    skip:
        adds r5,#32
        subs r2,#1
        bne match
        str r2,[sp]
        movs r5,#245
        lsls r5,#1
        str r5,[sp,#12]
        lsls r5,#22
        ldr r0,cnt
        adds r0,#64
        movs r1,#160
        lsls r1,#2
        bl 0x080c5d4a
        ldr r0,map
        movs r1,#168
        lsls r1,#2
        bl 0x080c5d4a
        ldr r0,[sp]
        movs r6,#0
    scan:
        lsrs r0,#1
        bcc copy
        adds r6,#1
        cmp r6,#22
        blo scan
    full:
        movs r0,#47
        bl 0x080c5cf4
    copy:
        bl 0x080c5cd2
        .balign 4,0
        cnt: .word 0x03000018
        layout: .word 0x1f0c
        scroll: .word 0x03003358
        tiles: .word 0x0600fd40
        map: .word 0x0600f800
    """, SPILL)
    validate_thumb(code, 5)
    return code

def cache_overlay(base):
    require(len(base) == 0x800000 and sha(base) == V11F, "Expected v1.1f")
    info = next(o for o in manifest()["owners"] if o["reclaim_start"] == SPILL)
    prefix = base[info["start"]:SPILL]
    require(sha(prefix) == info["prefix_sha256"] and
            sha(base[SPILL:info["reclaim_end"]]) == info["suffix_before_sha256"],
            "Unexpected dialogue or occupied suffix")
    _, used = decode_parts(prefix, unpack_tree(base[0xBA26C:0xBC6CC]), 283, 1, 1)
    require(used == info["encoded_used"] == len(prefix), "Unsafe dialogue boundary")
    code = spill_code()
    end = SPILL + len(code)
    require(checked_writes([dict(start=SPILL, end=end)]) == [(SPILL, end)], "Unsafe spill storage")
    image, writes = bytearray(base), []

    def put(label, at, old, new):
        end = at + len(new)
        require(base[at:end] == old, label)
        image[at:end] = new
        writes.append(dict(owner=label, offset=at, end=end,
                           before_sha256=sha(old), after_sha256=sha(new)))

    put("tile_reserve", SPILL, base[SPILL:end], code)
    put("single_exhaustion", 0xC5CD0, bytes.fromhex("7ce7"), assemble("b 0x080c5e22", 0xC5CD0))
    for site, old in ((0xC5E22, "c046c046"), (0x35D2AA, "0020c043")):
        put("reserve_call", site, bytes.fromhex(old), assemble(f"bl {ROM + SPILL}", site))
    # Match the v1.1d renamed jobs in the alternate selector's packed descriptors.
    for offset, old, new in ((0xC545C, 5, 4), (0xC54F6, 16, 17), (0xC54FE, 13, 14),
                             (0xC4F36, 188, 189), (0xC4F4E, 188, 189)):
        put("job_selector", offset, bytes([old]), bytes([new]))
    return bytes(image), writes

TARGET = "f10e4fb0b4b58e4b9c657deb56d897e47746b6569ef38a906889d560c100f5a0"


def build(japanese, baseline, corpus, out):
    return emit(japanese, baseline, corpus, out, [overlay, cache_overlay], TARGET,
                "Xagros_Narikiri2_KOR_v1.1g")


if __name__ == "__main__":
    main(build)
