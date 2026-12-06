"""Build the v1.1e Japanese-source BPS from the released v1.1d image."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from apply_japanese_patch_v11d import TARGET as V11D
from bps import apply_bps, create_bps
from build_issue24_25 import integrate, sha, verify_pointers
from build_v11b import INPUTS, JP, checked_read, require
from issue29_status import apply_status_alignment


def build(japanese, baseline, corpus, out):
    from issue29_npc import fix_npc_names

    original = checked_read(japanese, JP)
    before = checked_read(baseline, V11D)
    rows = json.loads(checked_read(corpus, INPUTS["corpus"]))["rows"]
    require(len(original) == len(before) == 0x800000, "Unexpected ROM size")
    image, writes = integrate(before, [fix_npc_names(before), apply_status_alignment(before)])
    require(len(image) == len(before), "ROM size changed")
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
        prefix = "Xagros_Narikiri2_KOR_v1.1e"
        (package / (prefix + ".gba")).write_bytes(image)
        (package / (prefix + ".bps")).write_bytes(delta)
        (package / "BUILD_RESULT.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        package.rename(out)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for option in ("japanese", "v11d", "corpus", "out"):
        cli.add_argument("--" + option, required=True, type=Path)
    args = cli.parse_args()
    print(build(args.japanese, args.v11d, args.corpus, args.out)["rom_sha256"])
