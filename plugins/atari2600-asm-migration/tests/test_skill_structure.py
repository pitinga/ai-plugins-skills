"""Repository-only structural tests; no emulator or external tools required."""
import json
import re
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
NAME = "atari2600-asm-migration"
SKILL = PACKAGE / "skills" / NAME


class SkillStructureTest(unittest.TestCase):
    def test_manifests(self):
        root = json.loads((PACKAGE / "plugin.json").read_text(encoding="utf-8"))
        legacy = json.loads((PACKAGE / ".codex-plugin/plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(root["name"], NAME)
        self.assertEqual(root["name"], legacy["name"])
        self.assertEqual(root["version"], legacy["version"])
        self.assertNotIn("email", root["author"])
        self.assertNotIn("email", legacy["author"])
        interface = root["extensions"]["com.openai"]["interface"]
        self.assertEqual(interface, legacy["interface"])
        self.assertLessEqual(len(interface["shortDescription"]), 30)
        for key in ("logo", "composerIcon"):
            path = (PACKAGE / interface[key]).resolve()
            self.assertTrue(path.is_relative_to(PACKAGE.resolve()))
            self.assertTrue(path.is_file())

    def test_workflow_and_references(self):
        body = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(body.startswith("---\n"))
        header = body.split("---", 2)[1]
        self.assertRegex(header, r"(?m)^name:\s*atari2600-asm-migration\s*$")
        self.assertRegex(header, r"(?m)^description:\s*\S")
        positions = [body.index(f"Fase {n} —") for n in range(1, 6)]
        self.assertEqual(positions, sorted(positions))
        links = re.findall(r"\]\((references/[^)]+)\)", body)
        self.assertEqual(set(links), {"references/hardware.md", "references/output-template.md", "references/sources.md", "references/validation.md"})
        for link in links:
            self.assertTrue((SKILL / link).is_file())

    def test_no_bundled_runtime(self):
        self.assertFalse((PACKAGE / "mcp.json").exists())
        self.assertFalse((PACKAGE / ".mcp.json").exists())
        for path in (PACKAGE / "skills").rglob("*"):
            if path.is_file():
                self.assertEqual(path.suffix, ".md", str(path))


if __name__ == "__main__":
    unittest.main()
