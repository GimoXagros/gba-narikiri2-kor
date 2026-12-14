"""Replay an edited-room fixture from the recorded ordinary save in a fresh core."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from libretro_probe import Probe


def replay(core, rom, save, scene, out):
    inputs = Path(__file__).resolve().parents[1] / "verification/issue29-room-inputs.json"
    fixture = json.loads(inputs.read_bytes())
    for path, expected in ((core, fixture["core_sha256"]), (save, fixture["save_sha256"])):
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Unexpected replay input: {path.name}")
    probe = Probe(core, rom, out, save)
    try:
        for stage in fixture["routes"][scene]:
            for op in fixture["stages"][stage]:
                if isinstance(op, list):
                    frames, *buttons = op
                    probe.execute(dict(op="frames", count=frames, buttons=buttons))
                else:
                    probe.execute(dict(op="write_ram", test_fixture_only=True, **op))
        probe.execute(dict(op="screenshot", name=scene + ".png"))
    finally:
        probe.execute(dict(op="close"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", choices=("guardian", "merchant", "bandit", "celsius", "dhaos", "valkyrie"))
    for name in ("core", "rom", "save", "out"):
        parser.add_argument("--" + name, required=True, type=Path)
    replay(**vars(parser.parse_args()))
