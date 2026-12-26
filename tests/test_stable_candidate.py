import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from build_stable_candidate import STEM, TARGET, build, sha


class PreflightTests(unittest.TestCase):
    def test_existing_output_is_preserved(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            save = folder / (STEM + ".sav")
            save.write_bytes(b"saved")
            with self.assertRaisesRegex(ValueError, "new output"):
                build(folder, folder / "missing.bps", folder)
            self.assertEqual(save.read_bytes(), b"saved")

    @unittest.skipUnless(os.getenv("NARIKIRI2_RC_INPUTS") and os.getenv("NARIKIRI2_RC_PATCH"),
                         "Requires local Japanese inputs and v1.1g BPS")
    def test_private_roundtrip(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp) / "test"
            inputs = Path(os.environ["NARIKIRI2_RC_INPUTS"])
            patch = Path(os.environ["NARIKIRI2_RC_PATCH"])
            result = build(inputs, patch, out)
            self.assertEqual(sha((out / (STEM + ".gba")).read_bytes()), TARGET)
            self.assertEqual(result["readback"], dict(streams=10369, fixed_names=2,
                                                      variant_rows=14, starts=9433, changed=0))
            self.assertEqual(result["patch_sha256"],
                             "18e466f5c9514493aa7a0df311bdd222a6d4d9a021de7c3ebf9ad715cfd3e289")
