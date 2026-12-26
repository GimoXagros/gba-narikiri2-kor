"""Disambiguate imported lowercase names from Korean keyboard cells."""
from build_v11g import TARGET as V11G
from find_gba_lz77_asset import decompress_lz77_stream
from halfspace_retired_owners import checked_writes, manifest, sha
from issue29_npc import DRAW, ROM, assemble
from strict_compact_font import validate_thumb
from strict_packed_tree import unpack_tree
from strict_unit_codec import decode_parts

CALL = 0x8021A
# Fixed (1,13) speaker box. These callers pass %s or %l%s and a name in r2.
SPEAKERS = (
    0xB786, 0xBB1E, 0x82120, 0x82146, 0x8222A, 0x886A2, 0x886CE, 0x8878E,
    0x887BA, 0x88820, 0x8884E, 0x8B43C, 0x9D74A, 0x9E68A, 0x9F5D8, 0x9FB84,
    0x9FE40, 0x9FEE4, 0x9FF00, 0x9FF1A, 0x9FF3A, 0x9FF54, 0x9FF6E, 0x9FF8E,
    0x9FFB8, 0x9FFEA, 0xA016E, 0xA041A, 0xA1B6C, 0xA3CF4,
)
EVENT, SPEAKER = 0x98930, 0x9A42C
PROMPT, TILE = 0x34E974, 0x370640
FIRST, SECOND = 0x353DDC, 0x36FC40
DIRECT_STAGE, SPILL = 0x34D9C0, 0x34F018
MENU, SUMMARY = 0x36ED24, 0x351578
DIRECT = {0xEDB6: "name_menu_call", 0xF3CE: "name_status_call",
          0x12C64: "name_save_call", 0x13B46: "name_skill_call"}
REFRESH, REDRAW = 0xF060, MENU + 88
REPLACE = PROMPT + 42
SCAN, RESERVE, ALLOC = 0x371558, 0x36B270, 0x34ECF0
CHECK = SUMMARY + 44
PRIVATE, COLOR, COMMIT = 0x34E620, 0x36F810, TILE + 70
MATCH, COPY = 0x36D57A, SCAN + 88
STAGE, GATE, PACK = 0x35A734, 0x34EB10, 0x36FD88


def menu_code():
    # Direct calls pass the name in r1. Capture the starting
    # cursor before drawing because the formatter advances the descriptor.
    code = assemble(f"""
        push {{r3-r7,lr}}
        push {{r0-r3}}
        movs r4,r1
        ldrb r5,[r0,#4]
        ldrb r6,[r0,#5]
    validate:
        ldrb r1,[r0,#7]
        cmp r1,#13
        bne done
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
        subs r1,r4,r0
        beq ready
        cmp r1,#60
        beq ready
        bl {ROM + SUMMARY}
        cmp r0,#0
        beq done
        movs r4,r0
    ready:
        pop {{r0-r3}}
        bl {ROM + DIRECT_STAGE}
        pop {{r3-r7,pc}}
    done:
        pop {{r0-r3}}
        bl {ROM + DRAW}
        pop {{r3-r7,pc}}
        .balign 4,0
    profile: .word 0x02003ff8
    palette: .word 0x0300145a
    active: .word 0x02003160
    redraw:
        push {{r3-r7,lr}}
        push {{r0-r3}}
        movs r4,r2
        ldrb r5,[r0]
        ldrb r6,[r0,#1]
        adds r6,#1
        b validate
    """, MENU)
    # %l%s takes r2 and resets the cursor to the next row of the box.
    split = REDRAW - MENU
    if len(code) != split + 14:
        raise ValueError("Party refresh entry moved")
    validate_thumb(code[:split], 3)
    validate_thumb(code[split:], 0)
    return code


def direct_stage_code():
    # Avoid two allocation passes for private glyphs under pressure.
    # The outer entry saves r4-r7, leaving three words here for scratch.
    # CHECK returns r0=0/Z on success. Only REFRESH has a ROM format in r1.
    code = assemble(f"""
        push {{r0-r6,lr}}
        bl {ROM + CHECK}
        bne raw
        ldr r1,scroll
        ldrb r1,[r1]
        cmp r1,#8
        bhi raw
        movs r7,r5
        movs r5,#208
        lsls r5,r5,#1
        bl {ROM + SCAN}
        movs r5,r7
        movs r1,#16
    count:
        subs r2,r0,#1
        ands r0,r2
        beq raw
        subs r1,#1
        bne count
        add r7,sp,#16
        movs r0,r4
        movs r1,#0
    loop:
        ldrb r2,[r0]
        cmp r2,#0
        beq finish
        cmp r1,#6
        bhs raw
        cmp r2,#127
        bne ascii
        push {{r0,r1}}
        bl 0x080c5800
        adds r2,r0,#1
        pop {{r0,r1}}
        beq raw
        adds r0,#2
        movs r2,#63
        b emit
    ascii:
        cmp r2,#37
        beq raw
        cmp r2,#32
        blo raw
        cmp r2,#126
        bhi raw
    emit:
        strb r2,[r7,r1]
        adds r0,#1
        adds r1,#1
        b loop
    finish:
        strb r2,[r7,r1]
        ldr r0,[sp,#4]
        lsrs r0,#26
        beq direct
        str r7,[sp,#8]
        b raw
    direct:
        str r7,[sp,#4]
    raw:
        pop {{r0-r3}}
        bl {ROM + DRAW}
        lsls r6,r6,#5
        adds r6,r6,r5
        lsls r6,r6,#1
        ldr r0,shadow
        adds r6,r6,r0
        movs r5,r4
        adds r5,#19
        bl {ROM + REPLACE}
        pop {{r1-r3,pc}}
        .balign 4,0
    scroll: .word 0x03003358
    shadow: .word 0x03000058
    """, DIRECT_STAGE)
    validate_thumb(code, 2)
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


def stage_code():
    # Format into the same cells, deferring private glyphs to the single
    # pinned allocation pass. The first two stack words hold the short copy.
    code = assemble(f"""
        push {{r0-r2,lr}}
        movs r5,r0
        movs r6,r1
        bl {ROM + GATE}
        cmp r0,#0
        bne draw
        mov r7,sp
        movs r0,r4
        bl {ROM + PACK}
    draw:
        movs r2,r7
        movs r0,r5
        movs r1,r6
        bl {ROM + DRAW}
        pop {{r0-r2,pc}}
    """, STAGE)
    validate_thumb(code, 0)
    return code


def gate_code():
    code = assemble(f"""
        push {{r4,lr}}
        movs r7,r4
        bl {ROM + CHECK}
        cmp r0,#0
        bne done
        ldr r1,profile
        ldr r1,[r1]
        subs r0,r4,r1
        beq matched
        cmp r0,#60
        bne done
    matched:
        ldr r0,scroll
        ldrb r0,[r0]
        cmp r0,#8
        bhi done
        ldr r0,palette
        ldrb r0,[r0]
        subs r0,#11
    done:
        pop {{r4,pc}}
        .balign 4,0
    profile: .word 0x02003ff8
    scroll: .word 0x03003358
    palette: .word 0x0300145a
    """, GATE)
    validate_thumb(code, 3)
    return code


def pack_code():
    # One disposable cell per 7F triple. REPLACE reads the untouched
    # profile to distinguish them from literal question marks.
    code = assemble("""
        movs r1,#0
    loop:
        ldrb r3,[r0]
        cmp r3,#127
        bne normal
        adds r0,#2
        movs r3,#63
    normal:
        strb r3,[r7,r1]
        cmp r3,#0
        beq done
        subs r3,#32
        cmp r3,#94
        bhi raw
        adds r0,#1
        adds r1,#1
        cmp r1,#6
        bls loop
    raw:
        movs r7,r4
    done:
        bx lr
    """, PACK)
    validate_thumb(code, 0)
    return code


def speaker_code():
    # Both ID paths use the game's signed ID lookup at 092CC. Pass the
    # resolved name as data so a literal percent cannot become a format.
    event = assemble("""
        movs r0,#28
        ldrsb r1,[r4,r0]
        movs r0,r5
        bl 0x0809a41c
        b 0x08098940
    """, EVENT)
    speaker = assemble(f"""
        movs r2,r0
        movs r0,r5
        adr r1,fmt
        bl {ROM + PROMPT}
        pop {{r4,r5,pc}}
    fmt: .word 0x7325
    """, SPEAKER)
    validate_thumb(event, 0)
    validate_thumb(speaker, 1)
    return event, speaker


def prompt_code():
    # The original %l%s call receives either profile from 092CC. The Korean
    # keyboard reuses a-z as Hangul, but commits 95xx rather than 8281..829A.
    # Only touch an exact match in the fixed eight-cell shadow at (1, 13).
    code = assemble(f"""
        push {{r3-r7,lr}}
        movs r4,r2
        bl {ROM + STAGE}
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
    validate_thumb(code, 0)
    return code


def scan_code():
    # All banks are aligned to 32. An OR lacking a required bit rules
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
    complete:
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
        adds r2,r6,#1
        beq complete
    next:
        subs r1,#1
        bne rows
        bx lr
        .balign 4,0
    pending: .word 0x03000058
    live: .word 0x0600f800
    """, SCAN)
    validate_thumb(code, 2)
    if SCAN + len(code) != COPY:
        raise ValueError("Name scan extent changed")
    # COPY returns directly through the saved ALLOC frame.
    copy = assemble("""
        adds r1,r1,r2
        ldmia r4!,{r2,r3,r5,r6}
        stmia r1!,{r2,r3,r5,r6}
        ldmia r4!,{r2,r3,r5,r6}
        stmia r1!,{r2,r3,r5,r6}
        pop {r4-r6,pc}
    """, COPY)
    validate_thumb(copy, 0)
    return code + copy


def match_code():
    # After all reserves fill, a previous frame may already contain
    # this glyph. Reuse only exact 32-byte matches. Z signals exhaustion.
    code = assemble("""
    tile:
        subs r2,#1
        lsls r0,r2,#5
        adds r0,r0,r1
        movs r3,#28
    word:
        ldr r6,[r4,r3]
        ldr r5,[r0,r3]
        cmp r6,r5
        bne miss
        subs r3,#4
        bpl word
        movs r0,r2
        bx lr
    miss:
        cmp r2,#81
        bne tile
        bx lr
    """, MATCH)
    validate_thumb(code, 0)
    return code


def reserve_code():
    # Only after 416..447 are busy. Pin possible %h/0x12 references
    # in both records and previews, including names drawn later.
    # Leave two pairs of six-cell names at 120..143 for a full transition.
    # A0..DF can refer to either byte+16 or byte-48. Never reserve ASCII
    # (notably p..z) or the 7F token as if it were a shifted legacy glyph.
    # Outside the bank the second shift is 32..111 or negative (low
    # byte >= 144), so register LSL returns zero without another branch.
    # Return the actual aligned bank in r5 alongside its bitmap in r0.
    code = assemble(f"""
        push {{r3,r4,r6,lr}}
        cmp r5,#224
        bls bank
        movs r5,#96
    bank:
        ldr r0,player
        ldr r1,[r0]
        ldr r0,summary
        movs r6,#0
        movs r4,#38
        bl pin
        movs r0,r1
        bl profile
        adds r0,#41
        bl profile
        mvns r0,r4
        lsrs r0,r0,#8
        cmp r5,#96
        beq mask
        cmp r5,#224
        bne marked
        lsls r0,r0,#16
    mask:
        orrs r6,r0
    marked:
        movs r0,r6
        bl {ROM + SCAN}
        pop {{r3,r4,r6,pc}}
    profile:
        movs r4,#19
    pin:
        ldrb r2,[r0]
        cmp r2,#160
        blo skip
        adds r2,#16
        subs r2,r2,r5
        cmp r2,#32
        blo mark
        subs r2,#64
    mark:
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


def spill_code():
    # The keyboard loader restores its font on entry. Borrow only unreferenced
    # cells between visits. A name can use ASCII/Korean keys (b-16) or unshifted
    # kana (b-48) without going through ALLOC. Protect even the other player
    # and preview that have not been drawn yet, as well as both tilemaps.
    # Mask 120..127 and 64..80 out of the two aligned scans. Z clear returns
    # a free bank to ALLOC. Z set returns the original allocator's result.
    code = assemble(f"""
        push {{r4,lr}}
        movs r5,#96
        movs r6,#255
        lsls r6,r6,#24
    bank:
        ldr r0,summary
        movs r1,#38
        bl pin
        ldr r0,profile
        ldr r0,[r0]
        movs r1,#19
        bl pin
        adds r0,#41
        movs r1,#19
        bl pin
        movs r0,r6
        bl {ROM + SCAN}
        adds r1,r0,#1
        bne done
        cmp r5,#64
        beq exhausted
        movs r5,#64
        lsrs r6,r0,#15
        b bank
    exhausted:
        ldr r0,[sp]
        bl 0x080c5ba8
        cmp r0,r0
    done:
        pop {{r4,pc}}
    pin:
        ldrb r2,[r0]
        cmp r2,#160
        bhs kana
        cmp r2,#127
        bhs skip
        subs r2,#16
        b mark
    kana:
        subs r2,#48
    mark:
        subs r2,r2,r5
        movs r3,#1
        lsls r3,r2
        orrs r6,r3
    skip:
        adds r0,#1
        subs r1,#1
        bne pin
        bx lr
        .balign 4,0
    summary: .word 0x02003124
    profile: .word 0x02003ff8
    """, SPILL)
    validate_thumb(code, 2)
    return code


def alloc_code():
    # replace saves a bank and its bitmap in the first two stack words.
    # Two 16-byte saves and the 32-byte local tile put them at +64/+68.
    # RESERVE wraps 256 to 96. Only after exact matching fails, try the
    # keyboard subset. Exhausting a borrowed bank rechecks the regular tail.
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
        cmp r5,#128
        beq full
        cmp r5,#224
        bls extend
        movs r5,#128
    extend:
        adds r5,#32
        bl {ROM + RESERVE}
        b choose
    full:
        str r5,[sp,#64]
        str r0,[sp,#68]
        movs r2,#240
        ldr r1,tiles
        bl {ROM + MATCH}
        bne done
        bl {ROM + SPILL}
        bne choose
        b done
    found:
        orrs r0,r1
        str r5,[sp,#64]
        str r0,[sp,#68]
        movs r0,r2
        lsls r1,r2,#5
        ldr r2,tiles
        bl {ROM + COPY}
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
    # ALLOC branches on the returned Z flag. Both exits set it from r0.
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
    if (base[0xF0C8:0xF0CC] != (0x082C38B8).to_bytes(4, 'little')
            or base[0x2C38B8:0x2C38BD] != b'%l%s\0'):
        raise ValueError("Party refresh format changed")
    if base[CALL:CALL+4] != assemble(f"bl {ROM + DRAW}", CALL):
        raise ValueError("Unexpected battle prompt formatter")
    font, used = decompress_lz77_stream(base, 0x37D9E0, 8192)
    if used != 1997 or sha(font) != "e79230933ff0d03283e36f304db4f647fc453f39c443e1b4ee7124fd8a45f074":
        raise ValueError("Unrecognized staff font")
    letters = masks(font)
    book = unpack_tree(base[0xBA26C:0xBC6CC])
    owners = {o["reclaim_start"]: o for o in manifest()["owners"]}
    # D07443 is still a live full-text slot. Only its aligned post-EOS
    # tail in the pinned v1.1g image belongs to this overlay.
    if DIRECT_STAGE in owners:
        raise ValueError("Duplicate direct stage owner")
    owners[DIRECT_STAGE] = dict(
        start=0x34D934, storage=0x7F4868, encoded_used=137, reclaim_end=0x34DA57,
        prefix_sha256="a7b62a046a60649d3c966e0ff9d0c0055d04144563dfd70eb02a64aaf25d466e",
        suffix_before_sha256="32aa1e5bc7f186fd63d8cf4891ae04ed23e1a68b2334e29107196a8cf28476af")
    if SPILL in owners:
        raise ValueError("Duplicate keyboard spill owner")
    owners[SPILL] = dict(
        start=0x34EFC0, storage=0x7F4144, encoded_used=85, reclaim_end=0x34F091,
        prefix_sha256="00d8e6e70eb3405eaf5e8762b210c8908a17796d9fcdd4e4ac6b7e77176d7d31",
        suffix_before_sha256="5be58a4a0a06a2da724803e2578b152d5ad6d06a6843e013bd0e2991d2efca5b")
    # Protect the existing compact setup, NPC helper, wrap and getter.
    tails = {
        MATCH: (0x36D538, "6d8706ff86841baa264eb1326c1a2289965ed26abf32df90ac4a1b14e362fd55",
                "d18395bb328961520a2a0fd914a27f2bdcea543d98418138ce8c2ecd762b4a4d"),
        COLOR: (0x36F7C4, "0963c638cb778a54c8bea9977c2063092c3876b99b7dcbd75639695897fee753",
                "5faab82975f97dcb640a4f9e072fa8290383e387aaca930993849855c2c907c5"),
        PRIVATE: (0x34E5F8, "d8372357172de5abb746ecc09a097c5a3b7f810e4379f4725b862c331a56046c",
                  "7fda2d76afd2b9909ea24fd7e321f354734526c108b5c60d3c5a23e3463bb2da"),
        STAGE: (0x35A6D8, "faf00a8ce495d466e88896bdfe0afab29392d831ed7896da6ee4b1b6f81ab5d4",
                "3650350692e53dfe28595f4368b2547030658ca66bd2126d7ab699a34ab5bbf1"),
        GATE: (0x34EAC0, "16edd37c4c240b12240b53f67b17e814d0ffa739ab2b6aa6a5fd848a1d3a1c86",
               "3314a1d8bd965ae2e0ce1d3d2f8d088416ff3603bf1892c603fac3751011e928"),
        PACK: (0x36FD24, "96b3a8696f13d06e4782274e6f9e29f8ccc2f58ea6ff570f995424bc42fbf0a5",
               "1951db8e0acc555739fd9fb3dc15b9e46bdbb70bf4221789348f98994a04fa59"),
    }
    event, speaker = speaker_code()
    expected = {EVENT: bytes.fromhex('1c20205670f7cafc011c281c'),
                SPEAKER: bytes.fromhex('011c281c67f7d4fc30bc01bc00470000')}
    image, records = bytearray(base), []
    for name, at, data in (
        ("name_prompt", PROMPT, prompt_code()),
        ("name_stage", STAGE, stage_code()),
        ("name_gate", GATE, gate_code()),
        ("name_pack", PACK, pack_code()),
        ("name_tile", TILE, tile_code()),
        ("name_a_m", FIRST, letters[:104]),
        ("name_n_z", SECOND, letters[104:]),
        ("name_direct", MENU, menu_code()),
        ("name_direct_stage", DIRECT_STAGE, direct_stage_code()),
        ("name_summary", SUMMARY, summary_code() + check_code()),
        ("name_alloc", ALLOC, alloc_code()),
        ("name_keyboard_spill", SPILL, spill_code()),
        ("name_scan", SCAN, scan_code()),
        ("name_color", COLOR, color_code()),
        ("name_match", MATCH, match_code()),
        ("name_private", PRIVATE, private_code()),
        ("name_reserve", RESERVE, reserve_code()),
        *((owner, site, assemble(f"bl {ROM + MENU}", site)) for site, owner in DIRECT.items()),
        ("name_item_refresh", REFRESH, assemble(f"bl {ROM + REDRAW}", REFRESH)),
        ("name_call", CALL, assemble(f"bl {ROM + PROMPT}", CALL)),
        *((f"name_speaker_{at:05x}", at, assemble(f"bl {ROM + PROMPT}", at)) for at in SPEAKERS),
        ("name_event_id", EVENT, event),
        ("name_speaker_id", SPEAKER, speaker),
    ):
        end = at + len(data)
        if at in expected:
            if base[at:end] != expected[at]:
                raise ValueError("Unexpected speaker lookup or epilogue")
        elif at in DIRECT or at == REFRESH or at in SPEAKERS:
            if base[at:end] != assemble(f"bl {ROM + DRAW}", at):
                raise ValueError("Unexpected direct formatter")
        elif at != CALL:
            boundary = tails[at][0] if at in tails else at
            owner = owners[boundary]
            if at in tails:
                _, prior, free = tails[at]
                if sha(base[boundary:at]) != prior:
                    raise ValueError("Unexpected preceding helper for " + name)
                owner = dict(owner, suffix_before_sha256=free)
            if at == PACK:
                owner = dict(owner, prefix_sha256=
                             "ea2ca7330e3319eec24e6d47fbd220029d8644de475e927759e13aea576ca94b")
            if at == ALLOC:
                # D07385 grew by one byte before v1.1g. Its EOS now ends
                # exactly at the original aligned suffix boundary.
                owner = dict(owner, encoded_used=96, prefix_sha256=
                             "8aa28c5d36fb4429aa714d6e30daa1530c88e370af2a04613d5046d90cb6c63f")
            approved = checked_writes([dict(start=at, end=end)])
            if at in (DIRECT_STAGE, SPILL):
                if approved or at % 4 or end % 2 or not at < end <= owner["reclaim_end"]:
                    raise ValueError("Invalid name helper extent")
            elif approved != [(at, end)]:
                raise ValueError("Unregistered suffix for " + name)
            start, ptr = owner["start"], owner["storage"]
            prefix = base[start:boundary]
            _, used = decode_parts(prefix, book, 283, 1, 1, allow_suffix=True)
            if (base[ptr:ptr+4] != (ROM + start).to_bytes(4, "little")
                    or sha(prefix) != owner["prefix_sha256"] or used != owner["encoded_used"]
                    or sha(base[at:owner["reclaim_end"]]) != owner["suffix_before_sha256"]):
                raise ValueError("Unsafe dialogue suffix for " + name)
        image[at:end] = data
        records.append(dict(owner=name, offset=at, end=end,
                            before_sha256=sha(base[at:end]), after_sha256=sha(data)))
    return bytes(image), records
