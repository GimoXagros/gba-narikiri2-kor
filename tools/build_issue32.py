"""Build a local issue #32 candidate from Japanese AN9J and the released v1.1f."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from apply_japanese_patch_v11f import TARGET as V11F
from bps import apply_bps, create_bps
from build_issue24_25 import integrate, sha, verify_pointers
from build_v11b import INPUTS, JP, checked_read, require
from halfspace_retired_owners import checked_writes, manifest
from issue29_npc import DRAW, ROM, assemble
from strict_compact_font import validate_thumb
from strict_packed_tree import unpack_tree
from strict_unit_codec import decode_parts

CALL = 0x17F02
HELPER = 0x351648
TARGET = '41e686fd71a9d941db223c415762f867de0ccabe3e4d76ce9ff70f990c63326c'


def row_helper():
    # The change-material list owns BG0 with no large text. Stage its name
    # cells in 90 of the 120 full-text tiles. The game's normal transfer at
    # 08001EF8 publishes both shadows together. No writes to live VRAM.
    # r5 is the row descriptor at 08017F02. Only even Y=2..18 and X=3..12.
    code = assemble(f"""
        push {{r4-r7,lr}}
        bl {ROM + DRAW}
        ldrb r0,[r5,#5]
        subs r0,#2
        cmp r0,#16
        bhi done
        lsrs r1,r0,#1
        bcs done
        lsls r4,r0,#6
        ldr r2,map
        adds r4,r4,r2
        movs r2,#10
        muls r1,r2
        movs r6,#128
        lsls r6,r6,#1
        adds r6,r6,r1
        movs r7,#10
    loop:
        ldrh r0,[r4]
        lsls r1,r0,#22
        lsrs r1,r1,#22
        movs r2,#188
        lsls r2,r2,#1
        subs r3,r1,r2
        cmp r3,#72
        bhs next
        subs r0,r0,r1
        adds r0,r0,r6
        strh r0,[r4]
        lsls r3,r3,#5
        ldr r0,tiles
        adds r0,r0,r3
        lsls r1,r6,#5
        ldr r2,shadow
        adds r1,r1,r2
        movs r5,#4
    copy:
        ldmia r0!,{{r2,r3}}
        stmia r1!,{{r2,r3}}
        subs r5,#1
        bne copy
    next:
        adds r4,#2
        adds r6,#1
        subs r7,#1
        bne loop
        ldr r0,dirty
        movs r1,#1
        strb r1,[r0]
    done:
        pop {{r4-r7,pc}}
        .balign 4,0
        map: .word {0x03000058 + 2*(2*32+3)}
        tiles: .word 0x0600ef00
        shadow: .word {0x03000558 - 0x100*32}
        dirty: .word 0x03001458
    """, HELPER)
    validate_thumb(code, 4)
    return code


def overlay(base):
    require(len(base) == 0x800000 and sha(base) == V11F, "Expected released v1.1f")
    require(base[CALL:CALL+4] == assemble(f"bl {ROM + DRAW}", CALL), "Shop callback changed")
    owner = next(o for o in manifest()["owners"] if o["reclaim_start"] == HELPER)
    prefix = base[owner["start"]:HELPER]
    require(sha(prefix) == owner["prefix_sha256"] and
            sha(base[HELPER:owner["reclaim_end"]]) == owner["suffix_before_sha256"],
            "Unexpected dialogue or occupied suffix")
    _, used = decode_parts(prefix, unpack_tree(base[0xBA26C:0xBC6CC]), 283, 1, 1)
    require(used == owner["encoded_used"] == len(prefix), "Dialogue crosses code boundary")
    code = row_helper()
    end = HELPER + len(code)
    require(checked_writes([dict(start=HELPER, end=end)]) == [(HELPER, end)],
            "Shop helper outside verified suffix")
    result, records = bytearray(base), []
    for label, offset, data in (("shop_item_call", CALL, assemble(f"bl {ROM + HELPER}", CALL)),
                                ("shop_item_row", HELPER, code)):
        end = offset + len(data)
        result[offset:end] = data
        records.append(dict(owner=label, offset=offset, end=end,
                            before_sha256=sha(base[offset:end]), after_sha256=sha(data)))
    return bytes(result), records


def emit(japanese, baseline, corpus, out, overlays, target, prefix):
    original = checked_read(japanese, JP)
    before = checked_read(baseline, V11F)
    rows = json.loads(checked_read(corpus, INPUTS["corpus"]))["rows"]
    require(len(original) == len(before) == 0x800000, "Unexpected ROM size")
    image, writes = integrate(before, [patch(before) for patch in overlays])
    require(len(image) == len(before) and sha(image) == target, "Candidate differs")
    verify_pointers(original, image, rows)
    delta = create_bps(original, image)
    require(apply_bps(original, delta) == image, "Japanese BPS round trip differs")
    result = dict(source_sha256=sha(original), baseline_sha256=sha(before), rom_sha256=sha(image),
                  patch_sha256=sha(delta), bytes=len(image), patch_bytes=len(delta),
                  pointer_rows=len(rows), pointer_and_start_mismatches=0, writes=writes)
    require(not out.exists(), "Output directory already exists")
    with TemporaryDirectory(dir=out.parent) as tmp:
        package = Path(tmp) / "output"
        package.mkdir()
        (package / (prefix + ".gba")).write_bytes(image)
        (package / (prefix + ".bps")).write_bytes(delta)
        (package / "BUILD_RESULT.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        package.rename(out)
    return result


def build(japanese, baseline, corpus, out):
    return emit(japanese, baseline, corpus, out, [overlay], TARGET, "Xagros_Narikiri2_KOR_issue32_TEST01")


def main(builder):
    cli = argparse.ArgumentParser(description=__doc__)
    for option in ("japanese", "v11f", "corpus", "out"):
        cli.add_argument("--" + option, required=True, type=Path)
    args = cli.parse_args()
    print(builder(args.japanese, args.v11f, args.corpus, args.out)["rom_sha256"])


if __name__ == "__main__":
    main(build)
