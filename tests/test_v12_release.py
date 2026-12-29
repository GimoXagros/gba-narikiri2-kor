"""Bind the public installer, verification summary and v1.2 replacement."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import apply_japanese_patch_v12 as patcher


class ReleaseTests(unittest.TestCase):
    def test_replacement_identity(self):
        info = json.loads((ROOT / "verification/v1.2.json").read_bytes())
        self.assertEqual((info["version"], info["candidate"]), ("v1.2", "name-fix2"))
        prior = json.loads((ROOT / "verification" / info["previous"]).read_bytes())
        self.assertEqual(info["baseline_sha256"], prior["rom_sha256"])
        self.assertEqual(prior["candidate"], "RC10")
        self.assertNotEqual(prior["rom_sha256"], info["rom_sha256"])
        self.assertEqual(info["readback"]["starts"], 9433)
        self.assertEqual(info["source_sha256"], patcher.SOURCE)
        self.assertEqual(info["patch_sha256"], patcher.PATCH)
        self.assertEqual(info["rom_sha256"], patcher.TARGET)
        self.assertEqual(info["patch_bytes"], patcher.PATCH_SIZE)
        self.assertEqual(info["bytes"], 8388608)
        self.assertEqual(info["pointer_rows"], 10371)
        self.assertEqual(info["pointer_and_start_mismatches"], 0)
        self.assertEqual(patcher.PATCH_NAME, "Xagros_Narikiri2_KOR_v1.2.bps")
        notes = (ROOT / "docs/V12_PACKAGE.md").read_text(encoding="utf-8")
        for value in (patcher.PATCH_NAME, patcher.SOURCE, patcher.PATCH, patcher.TARGET):
            self.assertIn(value, notes)
