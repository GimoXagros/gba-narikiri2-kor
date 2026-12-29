"""Private English-name compatibility candidate built from the public v1.2 BPS."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import legacy_names as names
from bps import apply_bps, create_bps
from build_issue24_25 import apply_manifest, sha, verify_pointers
from build_stable_candidate import TARGET as BASE, readback
from build_v11b import INPUTS, JP, checked_read, require
from issue29_npc import DRAW, ROM, assemble
from strict_compact_font import validate_thumb
from strict_packed_tree import unpack_tree
from strict_unit_codec import decode_parts

PATCH = "03c0f8001499de4798f44f2b8227c947fabea82c25a1add2ac16ccb7bb9d1a3d"
PRE_CURSOR = "27ebfe5b1c3a2842fb322996c7e63f9850536ebe393b585e377816a27593852b"
TARGET = "00321594e0893ee9f9111e160b78970f27110259ac92fd4c1accd9543544c090"
STEM = "Xagros_Narikiri2_KOR_name-fix2"


def overlay(base):
    require(sha(base) == BASE and len(base) == 0x800000, "Expected an unchanged v1.2 image")
    image, records = bytearray(base), []
    tails = {start: (end, key) for start, end, key, _ in names.TAILS}
    words = {names.HUD: 7, names.WALK: 0, names.EXTENDED: 0, names.KANA: 2,
             names.INIT: 1, names.ACTOR: 2, names.REUSE: 4, names.GEAR: 2}
    guards = {names.rc.REPLACE+24: "blo", names.rc.REPLACE+28: "bhi"}
    for at, data in names.patches(base):
        end = at + len(data)
        if at == names.MENU_SCAN:
            require(sha(image) == PRE_CURSOR, "Previous name fix changed")
            require(base[0x11E38:0x11E44] == bytes.fromhex("e83d2c08 f03d2c08 fc3d2c08"),
                    "Unexpected equipment layout pointers")
        if at in tails:
            bound, key = tails[at]
            require(at % 4 == 0 and end <= bound, "Outside " + key)
            if at == names.EXPAND:
                require(len(names.expand()) == 64, "Unexpected expansion entry")
                validate_thumb(data[:64], 4)
                validate_thumb(data[64:], 1)
            elif at in words:
                validate_thumb(data, words[at])
            else:
                require(len(data) == 64, "Unexpected mask or pointer block")
        elif at in (names.FIRST_LABEL, names.SECOND_LABEL):
            key = "equipment_label_%05x" % at
            move = "mov r9,r1" if at == names.FIRST_LABEL else "mov r1,r9"
            require(base[at:end] == assemble(f"{move}; bl {ROM+DRAW}", at), "Wrong label caller")
            validate_thumb(data, 0)
        elif at in guards:
            key = "name_range_%05x" % at
            before = assemble(f"{guards[at]} {ROM+names.rc.REPLACE+64}", at)
            require(base[at:end] == before, "Previous name range guard missing")
        else:
            key = "name_call_%05x" % at
            dest = {names.BATTLE: 0x1AC8, names.STORE: 0xC5A2C,
                    names.PRESCAN: names.rc.CHECK, names.MENU_SCAN: names.rc.SCAN}.get(at, DRAW)
            require(base[at:end] == assemble(f"bl {ROM+dest}", at), "Unexpected caller " + key)
        image[at:end] = data
        records.append(dict(owner=key, offset=at, end=end, before_sha256=sha(base[at:end]),
                            after_sha256=sha(data)))
    apply_manifest(base, image, records)
    require(sha(image) == TARGET, "Unexpected candidate bytes")
    return bytes(image), records


def check_tails(jp, base, rows):
    tree = unpack_tree(base[0xBA26C:0xBC6CC])
    result = []
    for lo, hi, key, origin in names.TAILS:
        owners = [r for r in rows if (s := int(r["original_start"], 16)) < hi
                  and s + r["original_slot_bytes"] > lo]
        require(len(owners) == 1 and owners[0]["binding_id"] == key
                and int(owners[0]["original_start"], 16) == origin
                and origin + owners[0]["original_slot_bytes"] == hi
                and owners[0]["category"] == "full_text" and int(owners[0]["variant_selection"]) == 1
                and jp[lo:hi] == base[lo:hi], "Unexpected slot " + key)
        _, used = decode_parts(base[origin:lo], tree, 283, 1, 1, allow_suffix=True)
        require(origin + used + 4 <= lo, "Missing decoder margin in " + key)
        result.append(dict(binding=key, stream_end=origin+used, code=lo, slot_end=hi))
    return result


def build(inputs, patch, out):
    require(not out.exists(), "Use a fresh output directory")
    jp = checked_read(inputs / "Japanese.gba", JP)
    base = apply_bps(jp, checked_read(patch, PATCH))
    rows = json.loads(checked_read(inputs / "reviewed-dialogue-data.json", INPUTS["corpus"]))["rows"]
    link = json.loads(checked_read(inputs / "LINK.json", INPUTS["link"]))
    components = json.loads(checked_read(inputs / "BUILD.json", INPUTS["components"]))
    extra = {r["storage"] for r in components["extra_ui"]["rows"] if not r["existing_binding"]}
    owners = {row[2] for row in names.TAILS}
    require(not any(int(r["pointer_storage"], 16) in extra and r["binding_id"] in owners for r in rows),
            "Unexpected extra UI dictionary in a name slot")
    tails = check_tails(jp, base, rows)
    image, records = overlay(base)
    verify_pointers(jp, image, rows)
    counts = readback(base, image, rows, link, components)
    with TemporaryDirectory(dir=out.parent) as temp:
        stage = Path(temp) / "candidate"
        stage.mkdir()
        rom, bps = (stage / (STEM + ext) for ext in (".gba", ".bps"))
        rom.write_bytes(image)
        bps.write_bytes(create_bps(jp, image))
        require(apply_bps(jp, bps.read_bytes()) == rom.read_bytes() == image, "Reapplication failed")
        report = dict(status="LOCAL_CANDIDATE", source_sha256=JP, baseline_sha256=BASE,
                      rom_sha256=TARGET, bytes=len(image), patch_sha256=sha(bps.read_bytes()),
                      pointer_rows=len(rows), pointer_and_start_mismatches=0, readback=counts,
                      verified_tails=tails, writes=records)
        (stage / "BUILD_RESULT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
        stage.rename(out)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "patch", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    print(build(**vars(parser.parse_args()))["rom_sha256"])
