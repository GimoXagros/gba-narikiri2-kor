"""Apply the v1.2 cumulative BPS to the verified Japanese AN9J image."""
import argparse
from hashlib import sha256
from pathlib import Path

from bps import apply_bps
from v09c_io import atomic_write_new


SIZE = 0x800000
SOURCE = "a92c0f6dbb5c013b47b7178e23d81663e3952a10df7b1f68967ebf7bb3b98eb7"
PATCH = "1058ee76a3c066a59869e89c5b9119f2b05e8911349e77644af3ed2fbf49113e"
TARGET = "00321594e0893ee9f9111e160b78970f27110259ac92fd4c1accd9543544c090"
PATCH_SIZE = 385486
PATCH_NAME = "Xagros_Narikiri2_KOR_v1.2.bps"


def verified(data, length, digest, label):
    if len(data) != length or sha256(data).hexdigest() != digest:
        raise ValueError(f"{label} size or SHA-256 differs")
    return data


def apply(source, patch, output):
    original = verified(source.read_bytes(), SIZE, SOURCE, "Japanese AN9J source ROM")
    delta = verified(patch.read_bytes(), PATCH_SIZE, PATCH, "v1.2 patch")
    target = verified(apply_bps(original, delta), SIZE, TARGET, "Patched ROM")
    atomic_write_new(output, target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("--patch", type=Path, default=Path(__file__).with_name(PATCH_NAME))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    apply(args.rom, args.patch, args.output)
    print(f"{TARGET}  {args.output.name}")


if __name__ == "__main__":
    main()
