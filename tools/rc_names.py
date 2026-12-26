"""Disambiguate imported lowercase names from Korean keyboard cells."""
from build_v11g import TARGET as V11G
from find_gba_lz77_asset import decompress_lz77_stream
from halfspace_retired_owners import checked_writes, manifest, sha
from issue29_npc import DRAW, ROM, assemble
from strict_compact_font import validate_thumb
from strict_packed_tree import unpack_tree
from strict_unit_codec import decode_parts

CALL = 0x8021A
PROMPT, TILE = 0x34E974, 0x370640
FIRST, SECOND = 0x353DDC, 0x36FC40
MENU, SUMMARY = 0x36ED24, 0x351578
DIRECT = {0xEDB6: "name_menu_call", 0xF3CE: "name_status_call", 0x12C64: "name_save_call"}
REPLACE = PROMPT + 42
SCAN, RESERVE, ALLOC = 0x371558, 0x36B270, 0x34ECF0
CHECK = SUMMARY + 44
PRIVATE, COLOR, COMMIT = 0x34E620, SCAN + 84, TILE + 70


def menu_code():
    # These three direct calls pass the name in r1. Capture the starting
    # cursor before drawing because the formatter advances the descriptor.
    code = assemble(f"""
        push {{r3-r7,lr}}
        movs r4,r1
        ldrb r5,[r0,#4]
        ldrb r6,[r0,#5]
        bl {ROM + DRAW}
        cmp r5,#26
        bhi done
        cmp r6,#19
        bhi done
        ldr r0,palette
        ldrb r0,[r0]
        cmp r0,#0
        bne done
        ldr r0,profile
        ldr r0,[r0]
        ldr r1,active
        cmp r0,r1
        bne done
        cmp r4,r0
        beq ready
        adds r0,#60
        cmp r4,r0
        beq ready
        subs r0,#60
        bl {ROM + SUMMARY}
        cmp r0,#0
        beq done
        movs r4,r0
    ready:
        lsls r6,r6,#5
        adds r6,r6,r5
        lsls r6,r6,#1
        ldr r0,shadow
        adds r6,r6,r0
        movs r5,r4
        adds r5,#19
        bl {ROM + REPLACE}
    done:
        pop {{r3-r7,pc}}
        .balign 4,0
    profile: .word 0x02003ff8
    palette: .word 0x0300145a
    shadow: .word 0x03000058
    active: .word 0x02003160
    """, MENU)
    validate_thumb(code, 4)
    return code


def summary_code():
    # The save preview holds compact names only. Require the active profile
    # block and an exact bounded name match before borrowing its full form.
    code = assemble(f"""
        ldr r1,summary
        cmp r4,r1
        beq compare
        adds r1,#19
        cmp r4,r1
        bne bad
        adds r0,#60
    compare:
        movs r1,#0
    loop:
        ldrb r2,[r4,r1]
        ldrb r3,[r0,r1]
        cmp r2,r3
        bne bad
        cmp r2,#0
        beq done
        adds r1,#1
        cmp r1,#19
        blo loop
    bad:
        movs r0,#0
    done:
        bx lr
        .balign 4,0
    summary: .word 0x02003124
    """, SUMMARY)
    validate_thumb(code, 1)
    return code


def prompt_code():
    # The original %l%s call receives either profile from 092CC. The Korean
    # keyboard reuses a-z as Hangul, but commits 95xx rather than 8281..829A.
    # Only touch an exact match in the fixed eight-cell shadow at (1, 13).
    code = assemble(f"""
        push {{r3-r7,lr}}
        movs r4,r2
        bl {ROM + DRAW}
        ldr r0,profile
        ldr r0,[r0]
        cmp r4,r0
        beq ready
        adds r0,#60
        cmp r4,r0
        bne done
    ready:
        ldr r0,palette
        ldrb r0,[r0]
        cmp r0,#11
        bne done
        movs r5,r4
        adds r5,#19
        ldr r6,shadow
        bl replace
    done:
        pop {{r3-r7,pc}}
    replace:
        movs r3,#0
        push {{r3-r5,lr}}
        movs r7,#6
    loop:
        ldrb r0,[r4]
        cmp r0,#127
        bne ascii
        movs r0,r4
        adds r4,#2
        bl {ROM + PRIVATE}
        b next
    ascii:
        cmp r0,#32
        blo finish
        cmp r0,#126
        bhi finish
        subs r0,#97
        cmp r0,#25
        bhi next
        ldrb r1,[r5]
        cmp r1,#130
        bne next
        ldrb r1,[r5,#1]
        subs r1,#129
        cmp r1,r0
        bne next
        bl {ROM + TILE}
    next:
        adds r4,#1
        adds r5,#2
        adds r6,#2
        subs r7,#1
        bne loop
    finish:
        pop {{r3-r5,pc}}
        .balign 4,0
    profile: .word 0x02003ff8
    palette: .word 0x0300145a
    shadow: .word 0x0300039a
    """, PROMPT)
    validate_thumb(code, 3)
    at = REPLACE - PROMPT
    header = assemble(f"""bl {ROM + REPLACE}
        pop {{r3-r7,pc}}
        movs r3,#0
        push {{r3-r5,lr}}
        movs r7,#6""", REPLACE - 6)
    if (code[at-6:at+6] != header
            or code[at+64:at+66] != assemble("pop {r3-r5,pc}", REPLACE+64)):
        raise ValueError("Name loop entry or stack frame changed")
    return code


def tile_code():
    # Expand the original masks using the current background.
    code = assemble(f"""
        ldr r1,lower_a
        adds r1,r1,r0
        ldrh r2,[r6]
        cmp r1,r2
        beq matched
        bx lr
    matched:
        push {{r4-r6,lr}}
        sub sp,#32
        ldr r1,first
        cmp r0,#13
        blo begin
        subs r0,#13
        ldr r1,second
    begin:
        lsls r0,r0,#3
        adds r4,r1,r0
        mov r5,sp
        ldr r3,palette
        ldrb r3,[r3]
        movs r6,#8
    row:
        ldrb r0,[r4]
        adds r4,#1
        lsls r0,r0,#24
        movs r1,#8
        movs r2,#0
    pixel:
        lsls r2,r2,#4
        lsls r0,r0,#1
        bcc background
        adds r2,#15
        b pixel_done
    background:
        adds r2,r2,r3
    pixel_done:
        subs r1,#1
        bne pixel
        stmia r5!,{{r2}}
        subs r6,#1
        bne row
        mov r0,sp
        bl {ROM + ALLOC}
        add sp,#32
        pop {{r4-r6}}
        cmp r0,#47
        ble done
        ldr r1,lower_a
        subs r1,#81
        adds r0,r0,r1
        strh r0,[r6]
    done:
        pop {{pc}}
        .balign 4,0
    first: .word {ROM + FIRST}
    second: .word {ROM + SECOND}
    lower_a: .word 0xd051
    palette: .word 0x0300145a
    """, TILE)
    validate_thumb(code, 4)
    if code[COMMIT-TILE:COMMIT-TILE+6] != assemble(f"mov r0,sp\nbl {ROM + ALLOC}", COMMIT):
        raise ValueError("Unexpected shared tile frame")
    return code


def private_code():
    # At saturation the stock compact path leaves '?' for a 7F token.
    # Only retry that cell, never a literal '?' or an already valid glyph.
    code = assemble(f"""
        push {{r4-r6,lr}}
        ldrh r1,[r6]
        ldr r2,question
        cmp r1,r2
        bne done
        bl 0x080c5800
        adds r1,r0,#1
        beq done
        lsls r0,r0,#5
        ldr r1,font
        adds r0,r0,r1
        ldr r1,palette
        ldrb r1,[r1]
        ldr r2,spread
        muls r2,r1
        sub sp,#32
        mov r1,sp
        bl {ROM + COLOR}
    done:
        pop {{r4-r6,pc}}
        .balign 4,0
    question: .word 0xd02f
    font: .word 0x080c6254
    palette: .word 0x0300145a
    spread: .word 0x11111111
    """, PRIVATE)
    validate_thumb(code, 4)
    return code


def color_code():
    # Same frame as tile_code. Tail-call its common allocation and return.
    code = assemble(f"""
        movs r4,#8
    row:
        ldmia r0!,{{r3}}
        orrs r3,r2
        stmia r1!,{{r3}}
        subs r4,#1
        bne row
        bl {ROM + COMMIT}
    """, COLOR)
    return code


def scan_code():
    # Both banks are aligned to 32. An OR lacking a required bit rules
    # out the entire group, even if map entries carry palette/flip bits.
    code = assemble(f"""
        push {{r4-r7,lr}}
        movs r6,r0
        ldr r0,pending
        movs r1,#80
        bl rows
        ldr r0,live
        movs r1,#84
        bl rows
        movs r0,r6
        pop {{r4-r7,pc}}
    rows:
        ldmia r0!,{{r2,r3,r4,r7}}
        orrs r3,r2
        orrs r3,r4
        orrs r3,r7
        lsrs r2,r3,#16
        orrs r3,r2
        ands r3,r5
        cmp r3,r5
        bne next
        subs r0,#16
        movs r4,#8
    cell:
        ldrh r2,[r0]
        lsls r2,r2,#22
        lsrs r2,r2,#22
        subs r2,r2,r5
        cmp r2,#32
        bhs skip
        movs r3,#1
        lsls r3,r2
        orrs r6,r3
    skip:
        adds r0,#2
        subs r4,#1
        bne cell
    next:
        subs r1,#1
        bne rows
        bx lr
        .balign 4,0
    pending: .word 0x03000058
    live: .word 0x0600f800
    """, SCAN)
    validate_thumb(code, 2)
    if SCAN + len(code) != COLOR:
        raise ValueError("Name scan extent changed")
    return code + color_code()


def reserve_code():
    # Only after 416..447 are busy. Pin possible %h/0x12 references
    # in both records and previews, including names drawn later.
    # 224..239 are usable in the second word. Never borrow 240..255.
    code = assemble(f"""
        push {{r4-r6,lr}}
        ldr r0,player
        ldr r1,[r0]
        ldr r0,summary
        movs r6,#0
        movs r4,#38
        bl pin
        movs r0,r1
        movs r4,#19
        bl pin
        adds r0,#41
        movs r4,#19
        bl pin
        cmp r5,#224
        bne marked
        movs r0,#0
        mvns r0,r0
        lsls r0,r0,#16
        orrs r6,r0
    marked:
        movs r0,r6
        bl {ROM + SCAN}
        pop {{r4-r6,pc}}
    pin:
        ldrb r2,[r0]
        adds r2,#16
        subs r2,r2,r5
        cmp r2,#32
        bhs skip
        movs r3,#1
        lsls r3,r2
        orrs r6,r3
    skip:
        adds r0,#1
        subs r4,#1
        bne pin
        bx lr
        .balign 4,0
    player: .word 0x02003ff8
    summary: .word 0x02003124
    """, RESERVE)
    validate_thumb(code, 2)
    return code


def alloc_code():
    # replace saves a bank and its bitmap in the first two stack words.
    # Two 16-byte saves and the 32-byte local tile put them at +64/+68.
    # Only fall back to the per-glyph allocator after all three scans.
    code = assemble(f"""
        push {{r4-r6,lr}}
        movs r4,r0
        ldr r5,[sp,#64]
        ldr r0,[sp,#68]
        cmp r5,#0
        bne choose
        ldr r1,scroll
        ldrb r1,[r1]
        cmp r1,#8
        bhi fail
        movs r5,#208
        lsls r5,r5,#1
        bl {ROM + CHECK}
        cmp r0,#0
        bne fail
        bl {ROM + SCAN}
    choose:
        movs r1,#1
        movs r2,r5
    loop:
        tst r0,r1
        beq found
        adds r2,#1
        lsls r1,r1,#1
        bne loop
        cmp r5,#224
        blo extend
        bhi emergency
        movs r0,r4
        bl 0x080c5ba8
        b done
    emergency:
        movs r5,#160
    extend:
        adds r5,#32
        bl {ROM + RESERVE}
        b choose
    found:
        orrs r0,r1
        str r5,[sp,#64]
        str r0,[sp,#68]
        movs r0,r2
        lsls r1,r2,#5
        ldr r2,tiles
        adds r1,r1,r2
        movs r2,#8
    copy:
        ldmia r4!,{{r3}}
        stmia r1!,{{r3}}
        subs r2,#1
        bne copy
        b done
    fail:
        movs r0,#47
    done:
        pop {{r4-r6,pc}}
        .balign 4,0
    scroll: .word 0x03003358
    tiles: .word 0x0600c000
    """, ALLOC)
    validate_thumb(code, 2)
    return code


def check_code():
    code = assemble("""
        ldr r0,base
        ldrh r1,[r0,#8]
        ldr r2,layout
        cmp r1,r2
        bne bad
        ldrb r1,[r0]
        lsls r1,r1,#29
        bne bad
        adds r0,#60
        ldmia r0!,{r1,r2,r3}
        ldr r0,live
        subs r1,r1,r0
        orrs r1,r3
        ldr r0,font
        subs r0,r2,r0
        orrs r0,r1
        bx lr
    bad:
        movs r0,#1
        bx lr
        .balign 4,0
    base: .word 0x03000010
    layout: .word 0x1f0c
    live: .word 0x0600f800
    font: .word 0x0600c000
    """, CHECK)
    validate_thumb(code, 4)
    return code


def masks(font):
    """Take 26 lower-case glyphs from the image's original staff font."""
    tiles = font[81 * 32:107 * 32]
    if len(tiles) != 26 * 32 or set(tiles) != {0, 15, 240, 255}:
        raise ValueError("Unexpected staff alphabet")
    return bytes(sum(((tiles[i + x // 2] >> (4 * (x % 2))) & 1) << x for x in range(8))
                 for i in range(0, len(tiles), 4))


def overlay(base: bytes) -> tuple[bytes, list[dict]]:
    if len(base) != 0x800000 or sha(base) != V11G:
        raise ValueError("Expected released v1.1g")
    if base[CALL:CALL+4] != assemble(f"bl {ROM + DRAW}", CALL):
        raise ValueError("Unexpected battle prompt formatter")
    font, used = decompress_lz77_stream(base, 0x37D9E0, 8192)
    if used != 1997 or sha(font) != "e79230933ff0d03283e36f304db4f647fc453f39c443e1b4ee7124fd8a45f074":
        raise ValueError("Unrecognized staff font")
    letters = masks(font)
    book = unpack_tree(base[0xBA26C:0xBC6CC])
    owners = {o["reclaim_start"]: o for o in manifest()["owners"]}
    image, records = bytearray(base), []
    for name, at, data in (
        ("name_prompt", PROMPT, prompt_code()),
        ("name_tile", TILE, tile_code()),
        ("name_a_m", FIRST, letters[:104]),
        ("name_n_z", SECOND, letters[104:]),
        ("name_direct", MENU, menu_code()),
        ("name_summary", SUMMARY, summary_code() + check_code()),
        ("name_alloc", ALLOC, alloc_code()),
        ("name_scan", SCAN, scan_code()),
        ("name_private", PRIVATE, private_code()),
        ("name_reserve", RESERVE, reserve_code()),
        *((owner, site, assemble(f"bl {ROM + MENU}", site)) for site, owner in DIRECT.items()),
        ("name_call", CALL, assemble(f"bl {ROM + PROMPT}", CALL)),
    ):
        end = at + len(data)
        if at in DIRECT:
            if base[at:end] != assemble(f"bl {ROM + DRAW}", at):
                raise ValueError("Unexpected direct formatter")
        elif at != CALL:
            boundary = 0x34E5F8 if at == PRIVATE else at
            owner = owners[boundary]
            if at == PRIVATE:
                # The prior compact setup returns at 34E61C. Preserve its entire extent.
                if sha(base[boundary:at]) != (
                        "d8372357172de5abb746ecc09a097c5a3b7f810e4379f4725b862c331a56046c"):
                    raise ValueError("Unexpected compact setup or spare bytes")
                owner = dict(owner, suffix_before_sha256=
                             "7fda2d76afd2b9909ea24fd7e321f354734526c108b5c60d3c5a23e3463bb2da")
            if at == ALLOC:
                # D07385 grew by one byte before v1.1g. Its EOS now ends
                # exactly at the original aligned suffix boundary.
                owner = dict(owner, encoded_used=96, prefix_sha256=
                             "8aa28c5d36fb4429aa714d6e30daa1530c88e370af2a04613d5046d90cb6c63f")
            start, ptr = owner["start"], owner["storage"]
            prefix = base[start:boundary]
            _, used = decode_parts(prefix, book, 283, 1, 1, allow_suffix=True)
            if (base[ptr:ptr+4] != (ROM + start).to_bytes(4, "little")
                    or sha(prefix) != owner["prefix_sha256"] or used != owner["encoded_used"]
                    or sha(base[at:owner["reclaim_end"]]) != owner["suffix_before_sha256"]
                    or checked_writes([dict(start=at, end=end)]) != [(at, end)]):
                raise ValueError("Unsafe dialogue suffix for " + name)
        image[at:end] = data
        records.append(dict(owner=name, offset=at, end=end,
                            before_sha256=sha(base[at:end]), after_sha256=sha(data)))
    return bytes(image), records
