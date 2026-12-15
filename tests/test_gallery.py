"""Protect both README galleries against stale links and invalid demo clips."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "pawify" / "scripts"))
import pawify

PETS = ("dio", "golden-retriever", "rabbit", "red-panda")


class Gallery(unittest.TestCase):
    def test_examples_are_complete(self):
        for pet in PETS:
            folder = ROOT / "examples" / pet
            if pet == "dio":
                self.assertFalse((folder / "reference.jpg").exists())
            else:
                pawify.check_square(folder / "sheet.png", sheet=True)
            for key in pawify.STATES:
                with self.subTest(pet=pet, key=key):
                    size, frames = (288, 144) if pet == "dio" else (224, 96)
                    pawify.validate_clip(folder / f"{key}.mp4", size, frames)
                    gif = pawify.probe(folder / f"{key}.gif")
                    self.assertEqual(gif["codec_name"], "gif")
                    self.assertAlmostEqual(float(gif["duration"]), 5, places=1)

    def test_readmes_link_every_loop(self):
        for name in ("README.md", "README.zh-CN.md"):
            md = (ROOT / name).read_text(encoding="utf-8")
            paths = re.findall(r'(?:href|src)="(examples/[^"]+)"', md)
            for path in paths:
                self.assertTrue((ROOT / path).is_file(), path)
            for pet in PETS:
                for key in pawify.STATES:
                    for ext in ("gif", "mp4"):
                        self.assertIn(f"examples/{pet}/{key}.{ext}", paths)


if __name__ == "__main__":
    unittest.main()
