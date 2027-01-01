"""Package checks for plugin.json, skills frontmatter, script paths, and standalone rules."""

import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_SKILLS = {
    "swarm",
    "board",
    "team",
    "agent-board",
}
USER_ONLY_SKILLS = {
    "swarm",
    "team",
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
# Written so that the pattern does not match its own source, and this file is scanned like any other.
BYPASS_RE = re.compile(
    r"(?<![\w-])--?(?:no-verify|no-gpg-sign|yes|auto-approve|yolo|(?:allow-)?dangerously-[a-z-]+)\b|bypass[P]ermissions"
)
SCRIPT_RE = re.compile(r"\.\./[^\s`'\"{}]+\.py")
INDEX_RE = re.compile(r"^\|([^\s:|]+):\{([^}]*)\}", re.M)
INDEXED = (
    "hooks", "core", "skills/swarm", "skills/board", "skills/team",
    "skills/agent-board", "tests", "docs", ".github/workflows",
)


def repo_files(root: Path) -> list[Path]:
    """What git tracks or would track. Ignored files, such as a local board, are not part of the plugin."""
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                         capture_output=True, text=True, check=True).stdout
    paths = (root / name for name in sorted(set(out.split("\0"))) if name)
    return [p for p in paths if p.is_symlink() or p.is_file()]


def scan_problems(root: Path) -> list[str]:
    """Symlinks, and text that offers to skip an approval, in any file of the repository."""
    found = []
    for path in repo_files(root):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            found.append(f"{name}: symlink")
        elif m := BYPASS_RE.search(path.read_text(encoding="utf-8", errors="replace")):
            found.append(f"{name}: {m.group()}")
    return found


def indexed(text: str) -> dict[str, set[str]]:
    """The guide's index: each folder with the files listed for it."""
    return {folder: set(names.split(",")) for folder, names in INDEX_RE.findall(text)}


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

                for ref in SCRIPT_RE.findall(text):
                    target = (skill_file.parent / ref).resolve()
                    self.assertTrue(target.is_relative_to(REPO_ROOT), f"{name}: {ref} escapes repo")
                    self.assertTrue(target.is_file(), f"{name}: {ref} does not exist")

    def test_documented_commands_are_the_ones_in_the_menu(self) -> None:
        """agy lists a plugin's skills as /<plugin>:<skill>; a name without the prefix is not a command."""
        short = re.compile(r"(?<![\w/.:~-])/(" + "|".join(sorted(EXPECTED_SKILLS)) + r")(?!-)\b")
        full = re.compile(r"/swarm-bridge:([a-z-]+)(?![a-z{-])")
        docs = [REPO_ROOT / "README.md", REPO_ROOT / "plugin.json", *REPO_ROOT.glob("docs/*.md"),
                *REPO_ROOT.glob("skills/*/SKILL.md"), *REPO_ROOT.glob("hooks/*.py")]
        for path in docs:
            with self.subTest(file=str(path.relative_to(REPO_ROOT))):
                text = path.read_text(encoding="utf-8")
                self.assertEqual(short.findall(text), [])
                self.assertLessEqual(set(full.findall(text)), EXPECTED_SKILLS)
        listed = set(re.findall(r"^\| `/swarm-bridge:([a-z-]+)", docs[0].read_text(encoding="utf-8"), re.M))
        self.assertEqual(listed, EXPECTED_SKILLS)

    def test_solve_change_say_use_stdin(self) -> None:
        text = (REPO_ROOT / "skills" / "swarm" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(" -", text)
        self.assertIn("stdin", text.lower())
        self.assertIn("lesson", text.lower())
        self.assertIn("learn <topic> -", text)
        self.assertNotIn("learn <topic> <words>", text)

        team_text = (REPO_ROOT / "skills" / "team" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("learn <topic> -", team_text)
        self.assertIn("stdin", team_text.lower())
        self.assertNotIn("learn <topic> <words>", team_text)

    def test_swarm_checks_the_project_before_the_team(self) -> None:
        text = (REPO_ROOT / "skills" / "swarm" / "SKILL.md").read_text(encoding="utf-8")
        flow = text[text.index("## Flow A"):text.index("## Flow B")]
        self.assertLess(flow.index("rev-parse --verify HEAD"), flow.index("team list"))
        for needed in ("--in <folder>", "--repo <folder>", "Keep the problem text"):
            self.assertIn(needed, flow)

    def test_interactive_skills_use_ask_question(self) -> None:
        for name in ("swarm", "team"):
            with self.subTest(skill=name):
                text = (REPO_ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
                self.assertIn("ask_question", text)
        board = (REPO_ROOT / "skills" / "board" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("render.py", board)
        self.assertNotIn("watch --window", board)
        self.assertNotIn("dashboard", board)
        self.assertNotIn("ask_question", board)

    def test_report_and_lesson_flows_in_skills_and_docs(self) -> None:
        swarm_md = (REPO_ROOT / "skills" / "swarm" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("See report", swarm_md)
        self.assertIn("learn", swarm_md)
        self.assertIn("dismiss", swarm_md)
        for choice in ("Keep", "Edit", "Dismiss"):
            self.assertIn(choice, swarm_md)

        board_md = (REPO_ROOT / "skills" / "board" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("report", board_md)

        team_md = (REPO_ROOT / "skills" / "team" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("learn <topic>", team_md)
        self.assertIn("dismiss <topic>", team_md)
        self.assertIn("user", team_md.lower())

        for doc in (
            REPO_ROOT / "README.md",
            REPO_ROOT / "docs" / "how-it-works.md",
            REPO_ROOT / "docs" / "usage.md",
            REPO_ROOT / "CHANGELOG.md",
        ):
            with self.subTest(doc=str(doc.relative_to(REPO_ROOT))):
                text = doc.read_text(encoding="utf-8")
                self.assertIn("dismiss", text)
                if doc.name != "usage.md":
                    self.assertIn("report", text)

    def test_board_is_read_only_and_swarm_handles_say_flags_demo_and_links(self) -> None:
        board_md = (REPO_ROOT / "skills" / "board" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("render.py --read-only", board_md)
        cmd_tail = board_md[board_md.index("render.py --read-only"):]
        self.assertLess(cmd_tail.index("--read-only"), cmd_tail.index(" board "))
        self.assertNotIn("say <msg>", board_md)
        self.assertNotIn("inline replies", board_md.lower())

        swarm_md = (REPO_ROOT / "skills" / "swarm" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("board <topic> say -", swarm_md)
        self.assertIn("--check", swarm_md)
        self.assertIn("--no-check", swarm_md)
        self.assertIn("--anyway", swarm_md)
        self.assertIn("links", swarm_md.lower())

        readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        self.assertNotIn("say <msg>", readme)
        self.assertNotIn("except for `say`", readme)

        usage = (REPO_ROOT / "docs" / "usage.md").read_text(encoding="utf-8")
        self.assertNotIn("/swarm-bridge:board 1 say", usage)

    def test_agent_board_skill_exposes_rich_board_and_proof_ledger(self) -> None:
        text = (REPO_ROOT / "skills" / "agent-board" / "SKILL.md").read_text(encoding="utf-8")
        for required in (
            "../../core/comm.py",
            "../../core/proof.py",
            "../../core/render.py",
            "../../core/swarm.py",
            "lead claim",
            "roster",
            "wait",
            "bridge-native",
            "untrusted input",
            "AGENT_COMM_ROOT",
            "sig_status",
            "`valid`",
            "`nokey`",
            "`unsigned`",
            "`invalid`",
            "board.key",
        ):
            self.assertIn(required, text)
        self.assertRegex(text, r"`lead show`[^\n]*exits `0`")

    def test_guide_index_matches_the_files(self) -> None:
        self.assertFalse((REPO_ROOT / "AGENTS.md").exists())
        guide = (REPO_ROOT / "docs" / "agents.md").read_text(encoding="utf-8")
        for part in ("retrieval-led reasoning", "[Skills Index]", "[Repo Index]", "agy plugin validate --strict ."):
            self.assertIn(part, guide)
        listed = indexed(guide)
        for folder in INDEXED:
            with self.subTest(folder=folder):
                there = {p.name for p in repo_files(REPO_ROOT) if p.parent == REPO_ROOT / folder}
                self.assertEqual(listed.get(folder), there)
        self.assertEqual({f for f in listed if f.startswith("skills/")},
                         {p.parent.relative_to(REPO_ROOT).as_posix() for p in REPO_ROOT.glob("skills/*/SKILL.md")})

    def test_no_symlinks_and_no_forbidden_flags(self) -> None:
        names = {p.relative_to(REPO_ROOT).as_posix() for p in repo_files(REPO_ROOT)}
        self.assertLessEqual({"plugin.json", "hooks/inbox.py", "CHANGELOG.md", ".github/workflows/ci.yml",
                              "core/swarm.py", "tests/test_package.py", "skills/agent-board/SKILL.md",
                              "docs/agents.md"}, names)
        self.assertEqual(scan_problems(REPO_ROOT), [])

    def test_the_scan_finds_planted_faults_even_under_a_core_parent_dir(self) -> None:
        planted = {"hooks/a.py": "no-verify", "ci.yml": "dangerously-skip-permissions", "CHANGELOG.md": "yes",
                   "core/b.py": "no-gpg-sign", "c.json": "yolo"}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "core" / "repo"
            root.mkdir(parents=True)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            for name, flag in planted.items():
                (root / name).parent.mkdir(exist_ok=True)
                (root / name).write_text(f"run --{flag} now\n", encoding="utf-8")
            (root / "main.tf.md").write_text("terraform apply -" + "auto-approve\n", encoding="utf-8")
            (root / "fine.md").write_text("say yes, or --yesterday, or a-yes; no approval-skipping\n", encoding="utf-8")
            (root / "file-link").symlink_to("fine.md")
            found = scan_problems(root)
        self.assertEqual({f.split(":")[0] for f in found}, {*planted, "main.tf.md", "file-link"})


if __name__ == "__main__":
    unittest.main()
