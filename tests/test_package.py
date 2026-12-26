"""Package checks for plugin.json, skills frontmatter, script paths, and standalone rules."""

import json
import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SKILLS = {
    "solve",
    "demo",
    "approve",
    "change",
    "say",
    "diff",
    "apply",
    "discard",
    "cancel",
    "status",
    "show",
    "board",
    "team",
    "doctor",
    "capabilities",
    "stats",
    "retro",
    "answer",
    "learn",
    "reply",
    "dashboard",
    "watch",
}
USER_ONLY_SKILLS = {
    "solve",
    "demo",
    "approve",
    "change",
    "apply",
    "discard",
    "cancel",
    # say posts as the user, whose words the agents treat as requirements; team changes who is paid to work.
    "say",
    "reply",
    "team",
    "answer",
    # a kept lesson is an instruction to every agent from then on
    "learn",
    # the page can approve and apply, so opening it is the user's call
    "dashboard",
}
PLUGIN_KEYS = {
    "$schema",
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
}
FORBIDDEN_FLAGS = ("--no-verify", "--yes", "--auto-approve", "--dangerously-")
SCRIPT_REF_RE = re.compile(r"(\.\./[^\s`'\"]+\.py)")


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---\n"):
        raise AssertionError("missing YAML frontmatter opening")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise AssertionError("missing YAML frontmatter closing")
    meta: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise AssertionError(f"invalid frontmatter line: {line!r}")
        meta[key.strip()] = value.strip()
    return meta


class PackageTest(unittest.TestCase):
    def test_plugin_json_schema_and_limits(self) -> None:
        manifest = json.loads((REPO_ROOT / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(set(manifest.keys()), PLUGIN_KEYS)
        self.assertEqual(manifest["$schema"], "https://antigravity.google/schemas/v1/plugin.json")
        self.assertEqual(manifest["name"], "swarm-bridge")
        self.assertEqual(manifest["displayName"], "Swarm Bridge")
        self.assertEqual(manifest["version"], "0.1.0")
        desc_len = len(manifest["description"])
        self.assertGreaterEqual(desc_len, 120, f"description too short: {desc_len}")
        self.assertLessEqual(desc_len, 160, f"description too long: {desc_len}")
        self.assertEqual(manifest["logo"], "assets/logo.svg")
        self.assertTrue((REPO_ROOT / manifest["logo"]).is_file())
        self.assertIsInstance(manifest["suggestedPrompts"], list)
        self.assertLessEqual(len(manifest["suggestedPrompts"]), 3)
        self.assertEqual(manifest["author"], {"name": "rb1whitney", "url": "https://github.com/rb1whitney"})
        self.assertEqual(manifest["homepage"], "https://github.com/rb1whitney/agy-swarm-bridge")
        self.assertEqual(manifest["repository"], "https://github.com/rb1whitney/agy-swarm-bridge")
        self.assertEqual(manifest["license"], "Apache-2.0")
        self.assertIsInstance(manifest["keywords"], list)
        self.assertTrue(all(isinstance(k, str) and k for k in manifest["keywords"]))

    def test_logo_is_square_svg(self) -> None:
        svg = (REPO_ROOT / "assets" / "logo.svg").read_text(encoding="utf-8")
        m = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
        self.assertIsNotNone(m, "logo.svg missing square viewBox")
        self.assertEqual(m.group(1), m.group(2))

    def test_skills_set_and_frontmatter(self) -> None:
        skills_dir = REPO_ROOT / "skills"
        found = {p.name for p in skills_dir.iterdir() if p.is_dir()}
        self.assertNotIn("swarm", found)
        self.assertEqual(found, EXPECTED_SKILLS)

        for name in sorted(EXPECTED_SKILLS):
            with self.subTest(skill=name):
                skill_file = skills_dir / name / "SKILL.md"
                self.assertTrue(skill_file.is_file(), f"missing {skill_file}")
                text = skill_file.read_text(encoding="utf-8")
                meta = parse_frontmatter(text)
                self.assertEqual(meta.get("name"), name)
                self.assertTrue(meta.get("description"))
                if name in USER_ONLY_SKILLS:
                    self.assertEqual(meta.get("disable-model-invocation"), "true")
                else:
                    self.assertNotEqual(meta.get("disable-model-invocation"), "true")

                for ref in SCRIPT_REF_RE.findall(text):
                    target = (skill_file.parent / ref).resolve()
                    self.assertTrue(target.is_relative_to(REPO_ROOT), f"{name}: {ref} escapes repo")
                    self.assertTrue(target.is_file(), f"{name}: {ref} does not exist")

    def test_documented_commands_are_the_ones_in_the_menu(self) -> None:
        """agy lists a plugin's skills as /<plugin>:<skill>; a name without the prefix is not a command."""
        short = re.compile(r"(?<![\w/.:-])/(" + "|".join(sorted(EXPECTED_SKILLS)) + r")\b")
        full = re.compile(r"/swarm-bridge:([a-z-]+)(?![a-z{-])")
        docs = [REPO_ROOT / "README.md", REPO_ROOT / "plugin.json", *REPO_ROOT.glob("docs/*.md"),
                *REPO_ROOT.glob("skills/*/SKILL.md"), *REPO_ROOT.glob("hooks/*.py"), *REPO_ROOT.glob("core/*.py")]
        for path in docs:
            with self.subTest(file=str(path.relative_to(REPO_ROOT))):
                text = path.read_text(encoding="utf-8")
                self.assertEqual(short.findall(text), [])
                self.assertLessEqual(set(full.findall(text)), EXPECTED_SKILLS)
        listed = set(re.findall(r"^\| `/swarm-bridge:([a-z-]+)", docs[0].read_text(encoding="utf-8"), re.M))
        self.assertEqual(listed, EXPECTED_SKILLS)

    def test_solve_change_say_use_stdin(self) -> None:
        for name in ("solve", "change", "say"):
            with self.subTest(skill=name):
                text = (REPO_ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn(" -", text)
                self.assertIn("stdin", text.lower())

    def test_background_commands_wait_and_stop(self) -> None:
        for name in ("solve", "demo", "approve", "change"):
            with self.subTest(skill=name):
                text = (REPO_ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("--background --host agy", text)
                self.assertIn("watch --window", text)
                self.assertNotIn("wait <topic>", text)  # waiting would block agy; the view does it

    def test_no_symlinks_and_no_forbidden_flags(self) -> None:
        for path in REPO_ROOT.rglob("*"):
            if ".git" in path.parts:
                continue
            self.assertFalse(path.is_symlink(), f"unexpected symlink: {path}")
            if not path.is_file() or "core" in path.parts or path.name == "test_package.py":
                continue
            if path.suffix in (".md", ".py", ".json", ".svg"):
                text = path.read_text(encoding="utf-8")
                for flag in FORBIDDEN_FLAGS:
                    self.assertNotIn(flag, text, f"forbidden flag {flag} found in {path}")


if __name__ == "__main__":
    unittest.main()
