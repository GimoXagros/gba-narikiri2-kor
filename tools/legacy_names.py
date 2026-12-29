"""Keep the full name's character identity when drawing short player names."""
import struct

import rc_names as rc
from find_gba_lz77_asset import decompress_lz77_stream
from issue29_npc import ROM, assemble

HUD, WALK = 0x3541C4, 0x372124
TAILS = (
    (HUD, 0x35423B, "D07095:007F234C", 0x354150),
    (WALK, 0x37219A, "D08015:007F9390", 0x3720D0),
    (0x3702A8, 0x370319, "D07795:007F7F4C", 0x37022C),
    (0x36F984, 0x36F9D8, "D07814:007F8160", 0x36F938),
    (0x305358, 0x305390, "D06421:00738060", 0x305308),
    (0x30A6DC, 0x30A71C, "D06927:00738D28", 0x30A6A0),
    (0x358324, 0x358364, "D04803:003580DC", 0x3582F4),
    (0x359A0C, 0x359A4C, "D04736:00357EC4", 0x3599D4),
    (0x35FB2C, 0x35FB6C, "D05056:0035AC80", 0x35FAF4),
    (0x365FC0, 0x366000, "D05460:00364AF4", 0x365F90),
    (0x36B170, 0x36B1B0, "D07658:007F5D04", 0x36B140),
    (0x36CD98, 0x36CDD8, "D07912:007F8C18", 0x36CD48),
    (0x370E4C, 0x370E8C, "D07766:007F7C20", 0x370E1C),
    (0x3711D8, 0x371218, "D07757:007F7B24", 0x3711AC),
    (0x307228, 0x307269, "D06478:007383D8", 0x3071E4),
    (0x307E4C, 0x307E8D, "D06601:007387C8", 0x307E1C),
    (0x3083F8, 0x308439, "D06586:00738750", 0x3083C0),
    (0x3105A0, 0x3105E1, "D06986:00738EEC", 0x310560),
    (0x310D04, 0x310D45, "D07008:00739024", 0x310CBC),
    (0x3129C4, 0x312A05, "D07071:007BFAA0", 0x312988),
    (0x34D624, 0x34D665, "D07454:007F498C", 0x34D5E4),
    (0x3716B4, 0x371722, "D07964:007F9178", 0x37164C),
    (0x36D138, 0x36D19C, "D07904:007F8B38", 0x36D0EC),
    (0x34EA18, 0x34EA47, "D07389:007F4304", 0x34E9F0),
    (0x352C04, 0x352C62, "D07166:007F2A20", 0x352BBC),
    (0x3543D4, 0x35442F, "D07089:007F22FC", 0x35438C),
)
KANA, TABLE, INIT = (row[0] for row in TAILS[2:5])
BANKS = tuple(row[0] for row in TAILS[5:21])
ACTOR, EXPAND, EXTENDED, REUSE, GEAR = (row[0] for row in TAILS[21:])
STORE = 0xC5A1E
PRESCAN = rc.DIRECT_STAGE + 2
MENU_SCAN = rc.ALLOC + 30


def hud():
    # 1B0F8 records the profile index at actor+B6, independent of party order.
    # The name at actor+13C is only a copy, sometimes a tagged reference.
    return assemble(f"""
        push {{r3-r7,lr}}
        movs r4,r1
        subs r4,#134
        ldrb r4,[r4]
        ldrb r5,[r0,#4]
        ldrb r6,[r0,#5]
        bl {ROM+0x1ac8}
        cmp r4,#1
        bhi done
        cmp r5,#24
        bhi done
        cmp r6,#16
        bne done
        ldr r1,profile
        ldr r7,[r1]
        ldr r2,active
        cmp r7,r2
        bne done
        ldr r0,base
        ldrh r2,[r0,#8]
        ldr r3,layout
        cmp r2,r3
        bne done
        ldrb r2,[r0]
        movs r3,#7
        ands r2,r3
        cmp r2,#1
        bne done
        adds r0,#60
        ldmia r0!,{{r1,r2,r3}}
        ldr r6,live
        cmp r1,r6
        bne done
        ldr r6,font
        cmp r2,r6
        bne done
        cmp r3,#0
        bne done
        ldr r6,row
        lsls r5,r5,#1
        bl {ROM+INIT}
    done:
        pop {{r3-r7,pc}}
        .balign 4,0
    profile: .word 0x02003ff8
    active: .word 0x02003160
    base: .word 0x03000010
    layout: .word 0x1f0c
    live: .word 0x0600f800
    font: .word 0x0600c000
    row: .word 0x03000458
    """, HUD)


def init():
    # Reuse the mask renderer with its bank/bitmap pair at SP.
    # Effects DMA at 4F428 owns 384..447. Pin live, pending and legacy
    # references in the keyboard bank instead. Keep each HP palette.
    # TILE+12 is the checked v1.2 renderer just past the palette-D guard.
    return assemble(f"""
        push {{r0-r2,lr}}
        adds r6,r6,r5
        movs r3,#60
        muls r4,r3
        adds r4,r4,r7
        movs r5,#192
        bl {ROM+rc.RESERVE}
        str r5,[sp]
        str r0,[sp,#4]
        movs r5,r4
        adds r5,#19
        ldr r0,entry
        bx r0
        .balign 4,0
    entry: .word {ROM+WALK+1}
    """, INIT)


def walk():
    return assemble(f"""
        movs r7,#6
    loop:
        ldrb r0,[r4]
        cmp r0,#0
        beq done
        cmp r0,#127
        bne plain
        adds r4,#2
        b next
    plain:
        ldr r1,[sp,#4]
        adds r1,#1
        beq done
        ldrb r2,[r6,#1]
        cmp r2,#192
        beq valid
        cmp r2,#240
        bne done
    valid:
        str r2,[sp,#8]
        subs r0,#97
        cmp r0,#25
        bhi other
        ldrb r1,[r5]
        cmp r1,#130
        bne next
        ldrb r1,[r5,#1]
        subs r1,#129
        cmp r1,r0
        bne next
        ldrb r1,[r6]
        subs r1,#81
        cmp r1,r0
        bne next
        bl {ROM+rc.TILE+12}
        b palette
    other:
        adds r0,#97
        cmp r0,#18
        beq legacy
        cmp r0,#160
        blo next
    legacy:
        bl {ROM+KANA}
        cmp r0,#0
        beq done
        bmi loop
    palette:
        ldrh r1,[r6]
        lsls r1,r1,#20
        lsrs r1,r1,#20
        ldr r2,[sp,#8]
        lsls r2,r2,#8
        orrs r1,r2
        strh r1,[r6]
    next:
        adds r4,#1
        adds r5,#2
        adds r6,#2
        subs r7,#1
        bne loop
    done:
        pop {{r0-r2,pc}}
    """, WALK)


def extended():
    # REPLACE enters here only outside printable ASCII, after private triples.
    return assemble(f"""
        cmp r0,#0
        beq {ROM+rc.REPLACE+64}
        bl {ROM+KANA}
        cmp r0,#0
        beq {ROM+rc.REPLACE+64}
        bmi {ROM+rc.REPLACE+6}
        b {ROM+rc.REPLACE+54}
    """, EXTENDED)


def kana():
    # 12 changes script without taking a cell. DE/DF share the preceding
    # cell. Keep the full-width cursor aligned to catch Latin letters after
    # either. Reject repeated shifts or a shift before a private triple,
    # so a logical character can never consume more than three bytes.
    return assemble(f"""
        cmp r0,#18
        bne normal
        lsls r1,r7,#1
        adds r1,r1,r5
        subs r1,#13
        cmp r4,r1
        bhs stop
        ldrb r1,[r4,#1]
        cmp r1,#18
        beq stop
        cmp r1,#127
        beq stop
        adds r4,#1
        movs r0,#0
        mvns r0,r0
        bx lr
    normal:
        subs r0,#160
        cmp r0,#61
        bhi stop
        ldrb r1,[r4,#1]
        subs r1,#222
        cmp r1,#1
        bhi full
        adds r4,#1
    full:
        ldrb r1,[r5]
        subs r1,#129
        cmp r1,#2
        bhi skip
        ldrh r1,[r6]
        lsls r1,r1,#20
        lsrs r1,r1,#20
        subs r1,#112
        subs r2,r1,r0
        beq match
        cmp r2,#64
        bne skip
    match:
        push {{r4-r6,lr}}
        sub sp,#32
        lsrs r0,r1,#3
        lsls r0,r0,#2
        ldr r2,banks
        ldr r4,[r2,r0]
        movs r0,#7
        ands r1,r0
        lsls r1,r1,#3
        adds r4,r4,r1
        ldr r0,expand
        bx r0
    stop:
        movs r0,#0
        bx lr
    skip:
        movs r0,#1
        bx lr
        .balign 4,0
    banks: .word {ROM+TABLE}
    expand: .word {ROM+EXPAND+1}
    """, KANA)


def actor_store():
    # C5A18's party-only thunk passes BA14D in r3. The native copy has
    # ten bytes available for a name, but a profile permits 18 plus NUL.
    # Use the existing tagged RAM reference for long native names too.
    return assemble(f"""
        ldr r2,active
        subs r2,r1,r2
        beq profile
        cmp r2,#60
        bne native
    profile:
        push {{r4,lr}}
        movs r2,#0
    scan:
        ldrb r4,[r1,r2]
        cmp r4,#0
        beq found
        adds r2,#1
        cmp r2,#19
        blo scan
        movs r4,#63
        strh r4,[r0]
        pop {{r4,pc}}
    found:
        cmp r2,#10
        blo store
        ldr r3,tagged
    store:
        pop {{r4}}
        pop {{r2}}
        mov lr,r2
    native:
        bx r3
        .balign 4,0
    active: .word 0x02003160
    tagged: .word 0x080ba1d5
    """, ACTOR)


def expand():
    # Expand four pixels at a time with the existing 16-entry 4bpp table.
    # Keep the allocator's stack layout and join the original commit path.
    return assemble(f"""
        mov r5,sp
        ldr r3,palette
        ldrb r3,[r3]
        ldr r0,spread
        muls r3,r0
        ldr r6,lookup
        movs r2,#8
    row:
        ldrb r0,[r4]
        adds r4,#1
        lsls r1,r0,#28
        lsrs r1,r1,#27
        ldrh r1,[r6,r1]
        orrs r1,r3
        strh r1,[r5]
        lsrs r0,r0,#4
        lsls r0,r0,#1
        ldrh r0,[r6,r0]
        orrs r0,r3
        strh r0,[r5,#2]
        adds r5,#4
        subs r2,#1
        bne row
        ldr r0,commit
        bx r0
        .balign 4,0
    palette: .word 0x0300145a
    spread: .word 0x1111
    lookup: .word 0x08002244
    commit: .word {ROM+rc.COMMIT+1}
    """, EXPAND)


def prescan():
    # The staging pass is only useful for private triples. The subsequent
    # real allocation still checks both maps before every name.
    return assemble(f"""
        movs r2,#0
    loop:
        ldrb r1,[r4,r2]
        cmp r1,#127
        beq original
        cmp r1,#0
        beq raw
        adds r2,#1
        cmp r2,#19
        blo loop
    raw:
        movs r0,#1
        bx lr
    original:
        ldr r3,check
        bx r3
        .balign 4,0
    check: .word {ROM+rc.CHECK+1}
    """, EXPAND+64)


def kana_banks(base):
    # The staff font embedded in v1.2 still contains the original name glyphs.
    font, _ = decompress_lz77_stream(base, 0x37D9E0, 8192)
    pixels = font[112*32:240*32]
    if len(pixels) != 4096 or set(pixels) != {0, 15, 240, 255}:
        raise ValueError("Unexpected kana tile data")
    masks = bytes(sum(((pixels[i+x//2] >> (x%2*4)) & 1) << x for x in range(8))
                  for i in range(0, len(pixels), 4))
    yield TABLE, struct.pack("<16I", *(ROM+x for x in BANKS))
    for i, at in enumerate(BANKS):
        yield at, masks[i*64:i*64+64]


# Each speaker window takes a single %s or %l%s at (1,13). The existing
# renderer verifies the active profile before interpreting any player bytes.
DIRECT = (0x11D5C, 0x11DD4, 0x1A79A)
SPEAKERS = (
    0x80040, 0x826D0, 0x827EC, 0x8285E, 0x82970, 0x82AE4, 0x82CAC, 0x83698,
    0x9EAF8, 0x9EBA6, 0x9EE24, 0xA006C, 0xA15D2, 0xA1792, 0xA17FC, 0xA32D4, 0xA39C2,
)
BATTLE = 0x22324


def equipment_reuse():
    # The top row competes with item icons. Probe only the lower row,
    # before a bank is allocated and after CHECK validates the layout.
    # ALLOC + tile scratch + saved tile regs + REPLACE = 80 bytes.
    # Read the outer return PC only after identifying DIRECT_STAGE.
    # Its remaining 16 bytes and MENU's 24 put the caller at SP+116.
    return assemble(f"""
        ldr r1,[sp,#76]
        ldr r2,direct
        cmp r1,r2
        bne miss
        ldr r1,[sp,#116]
        ldr r2,gear
        cmp r1,r2
        bne miss
        ldr r1,tiles
        movs r2,r5
    slot:
        movs r3,#28
    word:
        ldr r0,[r1,r3]
        ldr r6,[r4,r3]
        cmp r0,r6
        bne advance
        subs r3,#4
        bpl word
        movs r0,r2
        pop {{r4-r6,pc}}
    advance:
        adds r1,#32
        adds r2,#1
        subs r0,r2,r5
        cmp r0,#12
        blo slot
    miss:
        movs r0,#0
        ldr r1,scan
        bx r1
        .balign 4,0
    direct: .word {ROM+rc.DIRECT_STAGE+136+1}
    gear: .word {ROM+DIRECT[1]+4+1}
    tiles: .word {0x0600C000+416*32}
    scan: .word {ROM+rc.SCAN+1}
    """, REUSE)


# The two raw layout controls and the shared compressed label in 0x11D28.
LAYOUT = (0x11D68, 0x11DB0, 0x11DE0)
FIRST_LABEL, SECOND_LABEL = 0x11D8A, 0x11E00


def equipment_labels():
    # Only the fixed raw controls use the native formatter. Keep its varargs.
    # Decode the common label once inside the caller's frame. r9 stays the
    # original ROM address on failure, so both rows fall back to DRAW.
    return assemble("""
        push {r1-r3,lr}
        mov r2,sp
        bl 0x0836d2e4
        add sp,#12
        pop {pc}
    first:
        mov r9,r1
        push {r0,lr}
        movs r0,r1
        add r1,sp,#8
        movs r2,#16
        bl 0x0836f7c4
        cmp r0,#0
        beq restore
        mov r9,r0
    restore:
        pop {r0,r3}
        mov lr,r3
    second:
        mov r1,r9
        mov r3,sp
        cmp r3,r1
        bne fallback
        ldr r3,draw
        bx r3
    fallback:
        ldr r3,fmt
        bx r3
        .balign 4,0
    draw: .word 0x080c5a3d
    fmt: .word 0x08001ddd
    """, GEAR)


def patches(base):
    yield BATTLE, assemble(f"bl {ROM+HUD}", BATTLE)
    for sites, dest in ((DIRECT, rc.MENU), (SPEAKERS, rc.PROMPT)):
        for site in sites:
            yield site, assemble(f"bl {ROM+dest}", site)
    yield STORE, assemble(f"bl {ROM+ACTOR}", STORE)
    yield ACTOR, actor_store()
    yield PRESCAN, assemble(f"bl {ROM+EXPAND+64}", PRESCAN)
    yield EXPAND, expand() + prescan()
    yield HUD, hud()
    yield WALK, walk()
    yield INIT, init()
    yield EXTENDED, extended()
    yield KANA, kana()
    for site, op in ((rc.REPLACE+24, "blo"), (rc.REPLACE+28, "bhi")):
        yield site, assemble(f"{op} {ROM+EXTENDED}", site)
    yield from kana_banks(base)
    # COMMIT pins each read-only match in the pending map before the next scan.
    yield MENU_SCAN, assemble(f"bl {ROM+REUSE}", MENU_SCAN)
    yield REUSE, equipment_reuse()
    yield GEAR, equipment_labels()
    # 0x11D28 saves r9, has no early returns and does not address SP here.
    yield FIRST_LABEL, assemble(f"sub sp,#16; bl {ROM+GEAR+12}", FIRST_LABEL)
    yield SECOND_LABEL, assemble(f"bl {ROM+GEAR+36}; add sp,#16", SECOND_LABEL)
    for site in LAYOUT:
        yield site, assemble(f"bl {ROM+GEAR}", site)
