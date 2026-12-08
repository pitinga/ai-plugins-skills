"""Validate the monorepo's plugin identities and contained references."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for package in sorted((ROOT / "plugins").iterdir()):
    if not package.is_dir():
        continue
    manifest = json.loads((package / "plugin.json").read_text(encoding="utf-8"))
    assert manifest["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert manifest["name"] == package.name
    assert re.fullmatch(r"\d+\.\d+\.\d+", manifest["version"])
    interface = manifest["extensions"]["com.openai"]["interface"]
    assert len(interface["shortDescription"]) <= 30
    assert "email" not in manifest.get("author", {})
    for key in ("logo", "composerIcon"):
        path = (package / interface[key]).resolve()
        assert path.is_relative_to(package.resolve()) and path.is_file()
    overlay = package / ".codex-plugin" / "plugin.json"
    if overlay.exists():
        legacy = json.loads(overlay.read_text(encoding="utf-8"))
        assert legacy["name"] == manifest["name"]
        assert legacy["version"] == manifest["version"]
        assert "email" not in legacy.get("author", {})
    skills = list((package / "skills").glob("*/SKILL.md"))
    assert skills, f"No skills in {package}"
    for skill in skills:
        content = skill.read_text(encoding="utf-8")
        assert content.startswith("---\n")
        header = content.split("---", 2)[1]
        assert re.search(r"^name:\s*" + re.escape(skill.parent.name) + r"\s*$", header, re.M)
        assert re.search(r"^description:\s*\S", header, re.M)
    print(f"Validated {manifest['name']} {manifest['version']}")
