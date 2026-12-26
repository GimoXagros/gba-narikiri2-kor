"""Build a private preflight image from the pinned Japanese ROM and v1.1g BPS."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import rc_jp
import rc_names
import rc_perf
from bps import apply_bps, create_bps
from build_issue24_25 import integrate, sha, verify_pointers
from build_v11b import INPUTS, JP, checked_read, require
from build_v11g import TARGET as V11G
from strict_default_names import unpack_name
from strict_packed_tree import unpack_tree
from strict_unit_codec import decode_parts

PATCH = "48ad8ae53892d6b086887add570a89d8f0d7e388fa6a358605d0498121d25ef2"
TARGET = "73212b6a2c94f4f0ec28881f3bf1abe04b80bf52c68aaad7005635bfe939ce82"
STEM = "Xagros_Narikiri2_KOR_stable-test"


def readback(before, after, rows, link, components):
    """Compare the released streams, including every shared selection and its EOS."""
    segs = {s["name"]: s for s in link["layout"]["segments"]}
    books = {}
    for key in ("compact", "full", "extra"):
        seg = segs[key + "_book"]
        span = slice(seg["new"], seg["new"] + seg["size"])
        require(before[span] == after[span], "Changed dictionary")
        books[key] = unpack_tree(after[span])
    extra = {r["storage"] for r in components["extra_ui"]["rows"] if not r["existing_binding"]}
    fixed = variants = 0
    starts = set()
    for row in rows:
        start = int(row["original_start"], 16)
        starts.add(start)
        span = slice(start, start + row["original_slot_bytes"])
        key = row["binding_id"]
        if row["category"] == "fixed_name":
            count = (row["native_bytes"] - 1) // 3
            require(unpack_name(before[span], count) == unpack_name(after[span], count), key)
            fixed += 1
            continue
        kind = "full" if row["category"] == "full_text" else "compact"
        if int(row["pointer_storage"], 16) in extra:
            kind = "extra"
        sel = int(row["variant_selection"])
        variants += sel != 1
        args = (books[kind], 283 if kind == "full" else 288, 1 if sel == 1 else 4, sel)
        old, used = decode_parts(before[span], *args, allow_suffix=True)
        new, length = decode_parts(after[span], *args, allow_suffix=True)
        require(old == new and used == length and before[start:start+used] == after[start:start+used],
                "Changed text or stream end at " + key)
    require(len(rows) == 10371 and fixed == 2, "Incomplete readback")
    return dict(streams=len(rows)-fixed, fixed_names=fixed, variant_rows=variants,
                starts=len(starts), changed=0)


def build(inputs, patch, out):
    require(not out.exists(), "Use a new output directory")
    jp = checked_read(inputs / "Japanese.gba", JP)
    base = apply_bps(jp, checked_read(patch, PATCH))
    require(sha(base) == V11G and len(jp) == len(base) == 0x800000, "Wrong baseline")
    rows = json.loads(checked_read(inputs / "reviewed-dialogue-data.json", INPUTS["corpus"]))["rows"]
    link = json.loads(checked_read(inputs / "LINK.json", INPUTS["link"]))
    components = json.loads(checked_read(inputs / "BUILD.json", INPUTS["components"]))
    # Allow these two additional post-EOS tails only with a single known
    # owner, an unaltered Japanese suffix and the original slot boundaries.
    for lo, hi, owner, origin in (
        (rc_names.DIRECT_STAGE, 0x34DA57, "D07443:007F4868", 0x34D934),
        (rc_names.SPILL, 0x34F091, "D07378:007F4144", 0x34EFC0),
    ):
        overlap = [r for r in rows if (start := int(r["original_start"], 16)) < hi
                   and start + r["original_slot_bytes"] > lo]
        require(len(overlap) == 1 and overlap[0]["binding_id"] == owner
                and overlap[0]["category"] == "full_text" and int(overlap[0]["variant_selection"]) == 1
                and int(overlap[0]["original_start"], 16) == origin
                and overlap[0]["original_slot_bytes"] == hi - origin and jp[lo:hi] == base[lo:hi],
                "Unexpected owner for " + owner)
    image, writes = integrate(base, [mod.overlay(base) for mod in (rc_perf, rc_jp, rc_names)])
    require(sha(image) == TARGET and len(image) == len(jp), "Candidate drift")
    with TemporaryDirectory(dir=out.parent) as tmp:
        stage = Path(tmp) / "output"
        stage.mkdir()
        rom, bps = (stage / (STEM + ext) for ext in (".gba", ".bps"))
        rom.write_bytes(image)
        bps.write_bytes(create_bps(jp, image))
        result = apply_bps(jp, bps.read_bytes())
        require(result == rom.read_bytes() == image, "Cumulative patch mismatch")
        verify_pointers(jp, result, rows)
        report = dict(source_sha256=JP, baseline_sha256=V11G, rom_sha256=TARGET,
                      bytes=len(result), patch_sha256=sha(bps.read_bytes()), patch_bytes=bps.stat().st_size,
                      pointer_rows=len(rows), pointer_and_start_mismatches=0,
                      readback=readback(base, result, rows, link, components), writes=writes)
        (stage / "BUILD_RESULT.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
        stage.rename(out)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "patch", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    print(build(**vars(parser.parse_args()))["rom_sha256"])
