"""Catalogue integrity checks for the active Figma skills collection."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from validate_skills import FIGMA_SKILLS_ROOT, validate  # noqa: E402


class SkillsCatalogTests(unittest.TestCase):
    def test_catalogue_validates(self) -> None:
        errors = validate()
        self.assertEqual(errors, [], msg="\n".join(errors))

    def test_every_skill_dir_has_skill_md(self) -> None:
        skill_dirs = sorted(p for p in FIGMA_SKILLS_ROOT.iterdir() if p.is_dir())
        self.assertGreater(len(skill_dirs), 0)
        for skill_dir in skill_dirs:
            self.assertTrue(
                (skill_dir / "SKILL.md").is_file(),
                msg=f"Missing SKILL.md in {skill_dir.name}",
            )
            self.assertFalse(
                (skill_dir / "SKILLS.md").exists(),
                msg=f"Legacy SKILLS.md must not exist in {skill_dir.name}",
            )


if __name__ == "__main__":
    unittest.main()
