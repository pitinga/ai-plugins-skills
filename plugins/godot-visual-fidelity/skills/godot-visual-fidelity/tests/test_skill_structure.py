import re
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]


class SkillStructureTest(unittest.TestCase):
    def setUp(self):
        self.text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")

    def test_frontmatter(self):
        self.assertTrue(self.text.startswith("---\n"))
        header = self.text.split("---", 2)[1]
        self.assertRegex(header, r"(?m)^name:\s*godot-visual-fidelity\s*$")
        match = re.search(r"(?m)^description:\s*(\S.*)$", header)
        self.assertIsNotNone(match)
        self.assertNotIn(": ", match.group(1))

    def test_relative_links_resolve(self):
        links = re.findall(r"\]\((references/[^)]+)\)", self.text)
        self.assertTrue(links)
        for link in links:
            self.assertTrue((SKILL_DIR / link).is_file(), link)

    def test_gates_and_sections(self):
        for number in range(1, 9):
            self.assertIn(f"### Gate {number} ", self.text)
        for section in ("## Status vocabulary", "## Severity and defaults", "## Optional profile: mobile / CI", "## Red flags"):
            self.assertIn(section, self.text)

    def test_review_contract_verdicts(self):
        review = (SKILL_DIR / "references" / "review-contract.md").read_text(encoding="utf-8")
        for verdict in ("VERDICT: PASS", "VERDICT: FAIL", "VERDICT: NOT VERIFIED"):
            self.assertIn(verdict, review)


if __name__ == "__main__":
    unittest.main()
