"""Build the v1.1f Japanese-source BPS from the released v1.1e image."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from apply_japanese_patch_v11e import TARGET as V11E
from bps import apply_bps, create_bps
from build_issue24_25 import integrate, sha, verify_pointers
from build_v11b import INPUTS, JP, checked_read, require
from issue29_event_names import fix_event_names


def build(japanese, baseline, corpus, out):
    original = checked_read(japanese, JP)
    before = checked_read(baseline, V11E)
    rows = json.loads(checked_read(corpus, INPUTS["corpus"]))["rows"]
    require(len(original) == len(before) == 0x800000, "Unexpected ROM size")
    image, writes = integrate(before, [fix_event_names(before)])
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
        prefix = "Xagros_Narikiri2_KOR_v1.1f"
        (package / (prefix + ".gba")).write_bytes(image)
        (package / (prefix + ".bps")).write_bytes(delta)
        (package / "BUILD_RESULT.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        package.rename(out)
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for option in ("japanese", "v11e", "corpus", "out"):
        cli.add_argument("--" + option, required=True, type=Path)
    args = cli.parse_args()
    print(build(args.japanese, args.v11e, args.corpus, args.out)["rom_sha256"])
