"""Reduce redundant list bitmap scans and unroll the shop's 32-byte tile copy."""
from build_issue32 import HELPER, assemble, require, row_helper, sha
from build_v11g import TARGET as V11G
from issue_menu_v4t import SCAN_START


def apply(rom: bytearray):
    # The batch scanner is copied to IWRAM. Keep its local branch relative
    # and the native scanner (also used by the reserve path) untouched.
    require(len(rom) == 0x800000, "Expected 8 MiB")
    require(sha(rom[SCAN_START:SCAN_START+98]) ==
            "f06bbda8d17ba63c8332b5fd52d770f470505fd482845999c61e65fb2389f62a",
            "Unexpected batch scanner")
    old = row_helper()
    require(rom[HELPER:HELPER+len(old)] == old, "Unexpected shop row helper")

    # The preceding LSL #23 kept the OR of eight low nine-bit IDs.
    # Every valid ID is <512, so their OR is an upper bound. R5 = first << 22.
    scan = SCAN_START + 16
    check = assemble(f"""
        lsrs r3,r3,#1
        cmp r3,r5
        blo {0x08000000 + SCAN_START + 92}
    """, scan)
    # Keep the attributes in r0. Two immediate subtractions free one
    # halfword for the 3+3+2 word copy. The existing literal pool stays put.
    row = HELPER + 0x2A
    copy = assemble("""
        subs r0,r0,r1
        subs r1,#188
        subs r1,#188
        cmp r1,#72
        bhs next
        adds r0,r0,r6
        strh r0,[r4]
        lsls r1,r1,#5
        ldr r0,[pc,#0x28]
        adds r0,r0,r1
        lsls r1,r6,#5
        ldr r2,[pc,#0x24]
        adds r1,r1,r2
        ldmia r0!,{r2,r3,r5}
        stmia r1!,{r2,r3,r5}
        ldmia r0!,{r2,r3,r5}
        stmia r1!,{r2,r3,r5}
        ldmia r0!,{r2,r3}
        stmia r1!,{r2,r3}
    next:
    """, row)
    require(len(check) == 6 and len(copy) == 38, "Unexpected Thumb size")
    records = []
    for owner, at, data in (("batch_tile_filter", scan, check), ("shop_row_copy", row, copy)):
        end = at + len(data)
        records.append(dict(owner=owner, offset=at, end=end,
                            before_sha256=sha(rom[at:end]), after_sha256=sha(data)))
        rom[at:end] = data
    return records


def overlay(base: bytes):
    require(sha(base) == V11G, "Expected released v1.1g")
    rom = bytearray(base)
    records = apply(rom)
    return bytes(rom), records
